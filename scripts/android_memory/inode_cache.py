"""Every file the kernel still has cached in RAM, open or not.

The page cache of open files is reached from processes' file tables (page_cache.rebuild). Files an
app has closed - settings XML, small JSON and state files that are read once and closed - stay
cached too, but only their inode leads to them. Each super block keeps a list of all its in-memory
inodes (super_block.s_inodes, linked through inode.i_sb_list); this module walks that list for every
mounted file system and returns the cached pages of each regular file, with its path.

Offsets are voted on the dump's own open files (whose inode, super block, dentry and full path are
already known):
    i_sb:       the inode field holding the super block address;
    i_sb_list:  the inode list_head whose next entry, minus the same offset, is another inode of the
                same super block;
    i_mapping:  the inode field holding the file's address_space (the one the file points to);
    i_dentry:   the inode hlist head pointing at the file's dentry + d_alias offset;
    i_mode:     the u16 at +0 of struct inode (S_IFREG = 0x8000).
A file's path is its dentry chain up to the file system root, prefixed with the mount point voted
from open files on the same super block.
"""
import collections
import struct

S_IFMT, S_IFREG = 0xF000, 0x8000


def _vote(c, need=3):
    return c.most_common(1)[0][0] if c and c.most_common(1)[0][1] >= need else None


def calibrate(k, open_files, log=print):
    q, PC = k.q, k.PC
    samples = []                                   # (inode va, inode fo, sb va, dentry va, mapping va, path)
    for f in open_files:
        fo, path = f.get('struct_file'), f.get('path')
        if not fo or not path or f.get('fs_type') not in ('ext4', 'f2fs'):
            continue
        iva = q(fo, PC['FI'])
        ino = k.v2f(iva)
        vm = k.v2f(q(fo, k.MNT))
        if ino is None or vm is None:
            continue
        samples.append((iva, ino, q(vm, k.SB), q(fo, k.DENTRY), q(fo, PC['FM']), path))
        if len(samples) >= 1500:
            break
    if not samples:
        return None
    sbv, mv, dv = collections.Counter(), collections.Counter(), collections.Counter()
    for iva, ino, sb, d, mp, _ in samples[:400]:
        for o in range(8, 128, 8):
            if q(ino, o) == sb:
                sbv[o] += 1
            if q(ino, o) == mp:
                mv[o] += 1
        for o in range(128, 800, 8):
            x = q(ino, o)
            if x and 0 < d + 256 - x <= 256 and (x - d) % 8 == 0:
                dv[(o, x - d)] += 1
    ISB, IMAP, ID = _vote(sbv), _vote(mv), _vote(dv)
    if ISB is None or IMAP is None or ID is None:
        log('    inode cache: inode layout not found')
        return None
    lv = collections.Counter()
    for iva, ino, sb, *_ in samples[:400]:
        for o in range(ISB + 8, 600, 8):
            nxt = q(ino, o)
            n = k.v2f(nxt - o) if nxt else None
            if n is not None and nxt - o != iva and q(n, ISB) == sb:
                lv[o] += 1
    ILIST = _vote(lv)
    if ILIST is None:
        log('    inode cache: super block inode list not found')
        return None
    L = dict(ISB=ISB, IMAP=IMAP, IDENTRY=ID[0], DALIAS=ID[1], ILIST=ILIST)
    # mount point of each super block: full path minus the path inside its file system
    pre = collections.defaultdict(collections.Counter)
    for iva, ino, sb, d, mp, path in samples:
        rel = _dpath(k, d)
        if rel and path.endswith(rel):
            pre[sb][path[:len(path) - len(rel)] if rel != '/' else path] += 1
    L['PREFIX'] = {sb: c.most_common(1)[0][0] for sb, c in pre.items()}
    L['SBS'] = sorted(set(s[2] for s in samples))
    log('    inode cache: i_sb +%(ISB)d, i_sb_list +%(ILIST)d, i_mapping +%(IMAP)d, i_dentry +%(IDENTRY)d '
        '(d_alias +%(DALIAS)d)' % L + ', %d file systems' % len(L['SBS']))
    return L


def _dpath(k, d):
    parts = []
    for _ in range(64):
        df = k.v2f(d)
        if df is None:
            return None
        par = k.q(df, k.DPARENT)
        if par == d:
            break
        parts.append(k.cstr(k.deref(df, k.DNAME)) or '?')
        d = par
    else:
        return None
    return '/' + '/'.join(reversed(parts))


def cached_files(k, open_files, log=print, max_inodes=2000000):
    """({path: (size, {page index: dump offset})}, {path: inode dump offset}) for every cached regular
    file with pages in RAM."""
    if not k.PC:
        return {}, {}
    L = calibrate(k, open_files, log)
    if L is None:
        return {}, {}
    q, m, PC = k.q, k.m, k.PC
    out, where, walked = {}, {}, 0
    for sb in L['SBS']:
        prefix = L['PREFIX'].get(sb, '').rstrip('/')
        start = None
        # find an entry of this super block's list: any sample inode of it
        for f in open_files:
            fo = f.get('struct_file')
            if fo and k.v2f(q(fo, k.MNT)) is not None and q(k.v2f(q(fo, k.MNT)), k.SB) == sb:
                start = q(fo, PC['FI']) + L['ILIST']
                break
        if start is None:
            continue
        cur, seen = start, set()
        while walked < max_inodes:
            nxt = q(k.v2f(cur), 0) if k.v2f(cur) is not None else None
            if nxt is None or nxt == start or nxt in seen:
                break
            seen.add(nxt)
            cur = nxt
            iva = nxt - L['ILIST']
            ino = k.v2f(iva)
            if ino is None or q(ino, L['ISB']) != sb:
                continue                            # the super block's own list head
            walked += 1
            if struct.unpack_from('<H', m, ino)[0] & S_IFMT != S_IFREG:
                continue
            size = q(ino, PC['ISIZE'])
            if not 0 < size < 1 << 34:
                continue
            a = k.v2f(q(ino, L['IMAP']))
            if a is None:
                continue
            pages = {}
            for idx, pva in k._tree(q(a, PC['HEAD'])):  # pylint: disable=protected-access
                if idx * 4096 < size:
                    fo = k.page_offset(pva)
                    if fo is not None:
                        pages[idx] = fo
            if not pages:
                continue
            al = q(ino, L['IDENTRY'])
            rel = _dpath(k, al - L['DALIAS']) if al else None
            path = prefix + rel if rel else '%s/<inode 0x%X>' % (prefix, iva)
            prev = out.get(path)
            if prev is None or len(pages) > len(prev[1]):
                out[path] = (size, pages)
                where[path] = ino
    log('    inode cache: %d inodes walked, %d regular files with pages in RAM, %d complete'
        % (walked, len(out), sum(1 for s, p in out.values() if len(p) == (s + 4095) // 4096)))
    return out, where
