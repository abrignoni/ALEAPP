"""File and folder names in the kernel's name cache (dentries), including names with no file behind them.

The kernel keeps a dentry for every name it has looked up recently, whether or not the file was open. A directory's
dentry lists its cached children (d_subdirs, linked through each child's d_child). Walking those lists from each
file system's root gives every cached name with its full path. A dentry whose inode pointer is empty is a
negative entry: the name was looked up, created or deleted, and no file exists under it any more (deleted
files, temporary files, or names an app checked for). Offsets are voted on the dump's own open files:
    d_inode     the dentry field equal to the open file's inode
    d_subdirs   the list head in a directory dentry whose entries, minus d_child, are dentries with that
                directory as parent
Only the file systems of open ext4 / f2fs files are walked (the /data and system partitions)."""
import collections
import struct

S_IFMT = 0xF000
KINDS = {0x8000: 'file', 0x4000: 'folder', 0xA000: 'symlink', 0x1000: 'fifo', 0xC000: 'socket', 0x2000: 'char device',
         0x6000: 'block device'}
COLUMNS = ['path', 'name', 'kind', 'size', 'in_page_cache', 'file_system']
MAX_DENTRIES = 3000000


def _vote(c, need=3):
    return c.most_common(1)[0][0] if c and c.most_common(1)[0][1] >= need else None


def names(k, open_files, L, cached_paths=(), log=print):
    """Rows for every cached name on the walked file systems."""
    if not L or not getattr(k, 'PC', None):
        return []
    q = k.q
    ds = []
    for f in open_files:
        fo = f.get('struct_file')
        if fo and f.get('fs_type') in ('ext4', 'f2fs'):
            ds.append((q(fo, k.DENTRY), q(fo, k.PC['FI']), q(k.v2f(q(fo, k.MNT)), k.SB) if k.v2f(q(fo, k.MNT)) else None))
        if len(ds) >= 1500:
            break
    iv = collections.Counter(o for d, i, _ in ds[:800] if k.v2f(d) is not None
                             for o in range(32, 128, 8) if q(k.v2f(d), o) == i)
    DINODE = _vote(iv)
    sc = collections.Counter()
    for d, _i, _s in ds[:300]:
        df = k.v2f(d)
        P = q(df, k.DPARENT) if df is not None else None
        Pf = k.v2f(P) if P else None
        if Pf is None:
            continue
        for S in range(64, 320, 8):
            x = q(Pf, S)
            for C in range(64, 320, 8):
                cf = k.v2f(x - C)
                if cf is not None and x - C != P and q(cf, k.DPARENT) == P:
                    sc[(S, C)] += 1
    SC = _vote(sc)
    if DINODE is None or SC is None:
        log('    name cache: dentry layout not found')
        return []
    SUB, CHILD = sorted(c for c, n in sc.items() if n == sc[SC])[0]       # d_subdirs.next before .prev
    # one root dentry per walked super block
    roots = {}
    for d, _i, sb in ds:
        if sb is None or sb in roots:
            continue
        for _ in range(256):
            df = k.v2f(d)
            if df is None:
                break
            par = q(df, k.DPARENT)
            if par == d:
                roots[sb] = d
                break
            d = par
    cached = set(cached_paths)
    rows, n = [], 0
    for sb, root in roots.items():
        prefix = L['PREFIX'].get(sb, '').rstrip('/')
        stack = [(root, prefix)]
        seen = {root}
        fsname = prefix or '/'
        while stack and n < MAX_DENTRIES:
            d, path = stack.pop()
            df = k.v2f(d)
            if df is None:
                continue
            head = d + SUB
            cur = q(df, SUB)
            for _ in range(200000):
                if cur == head or cur == 0:
                    break
                child = cur - CHILD
                cf = k.v2f(child)
                if cf is None or child in seen:
                    break
                seen.add(child)
                n += 1
                nm = k.cstr(k.deref(cf, k.DNAME), 256)
                if nm and nm.isprintable() and '/' not in nm:
                    p = path + '/' + nm
                    ino = q(cf, DINODE)
                    inof = k.v2f(ino) if ino else None
                    if not ino:
                        kind, size = 'no file (negative entry)', ''
                    elif inof is None:
                        kind, size = 'inode not in dump', ''
                    else:
                        mode = struct.unpack_from('<H', k.m, inof)[0] & S_IFMT
                        kind = KINDS.get(mode, 'other')
                        size = q(inof, k.PC['ISIZE']) if mode == 0x8000 else ''
                    rows.append(dict(offset=cf, path=p, name=nm, kind=kind, size=size,
                                     in_page_cache='yes' if p in cached else '', file_system=fsname))
                    if kind == 'folder':
                        stack.append((child, p))
                cur = q(cf, CHILD)
    neg = sum(1 for r in rows if r['kind'].startswith('no file'))
    log('    name cache: d_inode +%d, d_subdirs +%d, d_child +%d; %d names on %d file systems, %d with no file'
        % (DINODE, SUB, CHILD, len(rows), len(roots), neg))
    rows.sort(key=lambda r: r['path'])
    return rows
