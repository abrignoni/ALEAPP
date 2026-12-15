"""Kernel process list and open files from an arm64 Android RAM dump, without symbols.

Every structure offset is worked out from the dump itself:
  1. kthreadd's task_struct is found by its name; pid == tgid == 2 gives the pid offset.
  2. The tasks list is the pointer whose target holds a process name at the same distance;
     the dump's memory banks are chosen so that walking that list goes the furthest.
  3. Walking the list from kthreadd back to init_task (in the kernel image) gives the image mapping.
  4. real_parent, cred (uid), start times, files_struct, fdtable, file -> dentry -> name and the
     mount chain are each found by testing candidate offsets against what they must contain.
Rows carry the file offset of the task_struct name field (`offset`) so they can be checked.
"""
import collections, re, struct

LINEAR_BASES = (0xffffffc000000000, 0xffff800000000000, 0xffffff8000000000)
# (va offset start, end, file offset) per bank; tried in order, best walk wins.
# The high bank runs to the end of the dump (v2f rejects offsets past it), so any RAM size fits.
_REST = 1 << 40
BANK_LAYOUTS = [
    ('contiguous', [(0, _REST, 0)]),
    ('2G + high bank at +0x800000000', [(0, 0x80000000, 0), (0x800000000, 0x800000000 + _REST, 0x80000000)]),
    ('3G + high bank at +0x800000000', [(0, 0xC0000000, 0), (0x800000000, 0x800000000 + _REST, 0xC0000000)]),
    ('2G + high bank at +0x780000000', [(0, 0x80000000, 0), (0x780000000, 0x780000000 + _REST, 0x80000000)]),
]
FS_NAMES = {b'sockfs', b'pipefs', b'anon_inodefs', b'ext4', b'f2fs', b'proc', b'sysfs', b'tmpfs', b'devpts',
            b'selinuxfs', b'binder', b'debugfs', b'tracefs', b'configfs', b'cgroup', b'cgroup2', b'bpf',
            b'fuse', b'sdcardfs', b'vfat', b'exfat', b'rootfs', b'functionfs', b'pstore', b'ramfs', b'dmabuf',
            b'sync_file', b'esdfs', b'ecryptfs', b'nsfs'}


_ZERO_PAGE = bytes(4096)


def flipped_bits(m, step=128):
    """Share of the kernel addresses in a sample of pages that have one wrong bit among their top 24, which are all
    set in the address of most arm64 kernel objects. Under 0.01 on two of the test dumps; over 0.4 on one whose
    memory had decayed. Some kernels keep valid addresses with one of those bits clear, always the same one, while
    decay clears them all alike: the count is taken from the bit in the middle of the order, not from the sum.
    None when the sample holds too few addresses to tell."""
    good, clear = 0, dict.fromkeys((1 << i for i in range(24)), 0)
    for o in range(0, len(m) - 4095, 4096 * step):
        page = m[o:o + 4096]
        if page == _ZERO_PAGE:
            continue
        for w in struct.unpack('<512Q', page):
            if not w & 7:
                wrong = (w >> 40) ^ 0xFFFFFF
                if not wrong:
                    good += 1
                elif wrong in clear:
                    clear[wrong] += 1
    bad = 24 * sorted(clear.values())[12]
    return bad / (good + bad) if good + bad >= 1000 else None


class Kernel:
    def __init__(self, m, log=print):
        self.m, self.N, self.log = m, len(m), log
        self.base = None
        self.banks = None
        self.img = None
        # offsets and addresses found by calibrate()
        self.PID = self.TASKS = self.PARENT = self.COMM = self.CRED = self.UID = None
        self.START = self.RSTART = self.FILES = self.FDT = None
        self.DENTRY = self.DNAME = self.MNT = self.DPARENT = None
        self.mount_layout = self.BP = self.MVFS = self.SB = self.STYPE = None
        self.kthreadd = self.init = self.swapper = self.img_lo = self.img_hi = None
        self.PC = None

    # ---------------------------------------------------------------- address translation
    def v2f(self, p):
        if self.img is not None and self.img_lo <= p < self.img_hi:     # kernel image (any layout, KASLR)
            fo = p - self.img
            return fo if 0 <= fo < self.N - 8 else None
        q = p - self.base
        for s, e, fo in self.banks:
            if s <= q < e:
                r = fo + (q - s)
                return r if r < self.N - 8 else None
        return None

    def q(self, fo, o):
        return struct.unpack_from('<Q', self.m, fo + o)[0]

    def deref(self, fo, o):
        if fo is None:
            return None
        return self.v2f(self.q(fo, o))

    def name16(self, fo):
        s = self.m[fo:fo + 16].split(b'\0')[0]
        return s.decode('latin-1') if s and all(32 <= c < 127 for c in s) else None

    def cstr(self, fo, n=256):
        if fo is None:
            return None
        return self.m[fo:fo + n].split(b'\0')[0].decode('utf-8', 'replace')

    # ---------------------------------------------------------------- calibration
    def calibrate(self):
        m = self.m
        hits = [x.start() for x in re.finditer(re.escape(b'kthreadd\x00'), m) if x.start() % 8 == 0]
        best = None
        for h in hits:
            pid_off = next((k for k in range(8, 4000, 4)
                            if struct.unpack_from('<ii', m, h - k) == (2, 2)), None)
            if pid_off is None:
                continue
            for base in LINEAR_BASES:
                for lname, banks in BANK_LAYOUTS:
                    self.base, self.banks, self.img = base, banks, None
                    for k in range(pid_off + 8, pid_off + 1200, 8):     # tasks list lies before pid
                        n = self._walk_len(h, k, pid_off, limit=4000)
                        if best is None or n > best[0]:  # pylint: disable=unsubscriptable-object
                            best = (n, h, pid_off, k, base, banks, lname)
        if not best or best[0] < 20:
            raise RuntimeError('could not find the kernel task list')
        n, h, self.PID, self.TASKS, self.base, self.banks, lname = best
        self.kthreadd = h
        self.log('    task list: %d tasks after kthreadd, memory layout "%s"' % (n, lname))
        self.log('    offsets from comm: pid -%d, tasks -%d' % (self.PID, self.TASKS))
        self._find_image_and_init()
        self._find_rest()

    def _walk_len(self, h, K, P, limit):
        c, n = h, 0
        for _ in range(limit):
            fo = self.v2f(self.q(c, -K))
            if fo is None:
                return n
            c = fo + K
            if c == h:
                return n
            pid, tgid = struct.unpack_from('<ii', self.m, c - P)
            if not (0 < pid < 4194304 and pid == tgid and self.name16(c)):
                return n
            n += 1
        return n

    def _find_image_and_init(self):
        h, K = self.kthreadd, self.TASKS
        self.init = self.v2f(self.q(h, -K + 8)) + K                      # tasks.prev of kthreadd = init
        X = self.q(self.init, -K + 8)                                      # init.tasks.prev = &init_task.tasks
        lin_init_tasks = self.base + self._f2v_linear(self.init - K)
        for x in re.finditer(re.escape(b'swapper/0\x00'), self.m):
            s = x.start()
            if s % 8 == 0 and self.q(s, -K) == lin_init_tasks:
                self.img = X - (s - K)
                self.swapper = s
                va = X + K                                        # init_task's name, in the image
                self.img_lo, self.img_hi = va - (256 << 20), va + (256 << 20)
                self.log('    init_task at file 0x%X, kernel image offset 0x%X' % (s, self.img))
                return
        self.swapper = None
        self.log('    init_task not found (kernel image mapping unknown)')

    def _f2v_linear(self, fo):
        for s, e, f0 in self.banks:
            if f0 <= fo < f0 + (e - s):
                return s + (fo - f0)
        return fo

    def tasks(self):
        out, c = [], self.kthreadd
        if self.swapper is not None:
            out.append(self.swapper)
        out.append(self.init)
        seen = set()
        while c not in seen:
            seen.add(c)
            out.append(c)
            fo = self.v2f(self.q(c, -self.TASKS))
            if fo is None or fo + self.TASKS == self.swapper:
                break
            c = fo + self.TASKS
        return out

    def _find_rest(self):
        m, P = self.m, self.PID
        ts = self.tasks()
        bycomm = set(ts)
        user = [c for c in ts if struct.unpack_from('<i', m, c - P)[0] > 1000][-150:]   # newest: mostly apps
        # real_parent -> task base; comm sits at base + COMM
        sc = collections.Counter()
        for c in user:
            for R in range(P - 8, P - 80, -8):
                fo = self.v2f(self.q(c, -R))
                if fo is None:
                    continue
                for C in range(256, 8192, 8):
                    if fo + C in bycomm:
                        if fo + C != c:                  # group_leader points to itself; parent does not
                            sc[(R, C)] += 1
                        break
        (self.PARENT, self.COMM), _ = sc.most_common(1)[0]
        # cred: pointer just before comm; uid at +4 (app uids: user * 100000 + 10000..99999)
        sc = collections.Counter()
        for c in ts:
            for off in (8, 16, 24):
                fo = self.v2f(self.q(c, -off))
                if fo is None:
                    continue
                for u in range(4, 24, 4):
                    x = struct.unpack_from('<I', m, fo + u)[0]
                    if x < 1000 * 100000 and 10000 <= x % 100000 < 100000:       # app uid of any user
                        sc[(off, u)] += 1
        (self.CRED, self.UID), _ = sc.most_common(1)[0]
        # start times: two u64 just below cred block, non-decreasing in list order
        ordered = [c for c in ts[2:]]
        best = None
        for off in range(self.CRED + 8, self.CRED + 400, 8):
            vals = [self.q(c, -off) for c in ordered]
            if not all(v < 10 ** 16 for v in vals):
                continue
            inc = sum(1 for a, b in zip(vals, vals[1:]) if b >= a)
            if vals[-1] > 10 ** 9 and (best is None or inc > best[0] or (inc == best[0] and off > best[1])):  # pylint: disable=unsubscriptable-object
                best = (inc, off)
        self.START = best[1] if best else None          # monotonic (start_time)
        self.RSTART = self.START - 8 if self.START else None   # real_start_time follows start_time
        # files_struct: pointer after comm whose target has an empty wait list (self-pointers) then fdt
        sc = collections.Counter()
        for c in user:
            for off in range(16, 160, 8):
                fs = self.v2f(self.q(c, off))
                if fs is None:
                    continue
                for fdt_off in range(16, 72, 8):
                    fdt = self.deref(fs, fdt_off)
                    if fdt is None:
                        continue
                    mx = struct.unpack_from('<I', m, fdt)[0]
                    fda = self.deref(fdt, 8)
                    if mx in (64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384, 32768) and fda is not None:
                        sc[(off, fdt_off)] += 1
        (self.FILES, self.FDT), _ = sc.most_common(1)[0]
        # file -> dentry, dentry -> name
        sc = collections.Counter()
        for c in user[:30]:
            for f in self._fds(c, limit=64):
                for d_off in range(8, 64, 8):
                    d = self.deref(f, d_off)
                    if d is None:
                        continue
                    for n_off in range(24, 96, 8):
                        s = self.cstr(self.deref(d, n_off), 64)
                        if s and len(s) >= 3 and s.isprintable():
                            sc[(d_off, n_off)] += 1
        (self.DENTRY, self.DNAME), _ = sc.most_common(1)[0]
        self.MNT = self.DENTRY - 8                       # struct path { vfsmount *mnt; dentry *dentry; }
        self.DPARENT = 24
        self._find_mount_layout(user)
        self.log('    offsets from comm: parent -%d, cred -%d (uid +%d), start -%s, files +%d (fdt +%d)'
                 % (self.PARENT, self.CRED, self.UID, self.START, self.FILES, self.FDT))
        self.log('    file: dentry +%d, mnt +%d; dentry: name +%d; mount layout: %s'
                 % (self.DENTRY, self.MNT, self.DNAME, self.mount_layout))

    def _find_mount_layout(self, user):
        """Samsung kernels keep struct vfsmount apart from struct mount (back-pointer); others embed it."""
        user = [c for c in self.tasks() if self._fds(c, limit=4)][-60:]      # processes that have open files
        votes = collections.Counter()
        for c in user[:20]:
            for f in self._fds(c, limit=16):
                mnt = self.q(f, self.MNT)
                vm = self.v2f(mnt)
                if vm is None:
                    continue
                for bp_off in range(8, 256, 8):                # vfsmount -> struct mount (back-pointer)
                    bp = self.deref(vm, bp_off)
                    if bp is None:
                        continue
                    for back in range(0, 512, 8):              # struct mount -> vfsmount
                        if self.q(bp, back) == mnt:
                            votes[('samsung_bp_mount', bp_off, back)] += 1
                if self.v2f(self.q(vm, -16)) is not None:
                    votes[('embedded', 0, 0)] += 1
        best = votes.most_common(1)[0][0] if votes else ('embedded', 0, 0)
        self.mount_layout, self.BP, self.MVFS = best
        # superblock -> file_system_type -> name
        self.SB, self.STYPE = 8, None
        sc = collections.Counter()
        for c in user[:10]:
            for f in self._fds(c, limit=32):
                sb = self.deref(self.deref(f, self.MNT), self.SB)
                if sb is None:
                    continue
                for k in range(8, 512, 8):
                    t = self.deref(sb, k)
                    n = self.deref(t, 0) if t is not None else None
                    if n is not None and self.m[n:n + 16].split(b'\0')[0] in FS_NAMES:
                        sc[k] += 1
        self.STYPE = sc.most_common(1)[0][0] if sc else None

    # ---------------------------------------------------------------- per-task data
    def _fds(self, c, limit=None):
        fs = self.v2f(self.q(c, self.FILES))
        fdt = self.deref(fs, self.FDT)
        if fdt is None:
            return []
        mx = struct.unpack_from('<I', self.m, fdt)[0]
        fda = self.deref(fdt, 8)
        if fda is None or mx > 1 << 20:
            return []
        out = []
        for i in range(min(mx, limit or mx)):
            p = self.q(fda, i * 8)
            if p:
                f = self.v2f(p)
                if f is not None:
                    out.append(f)
        return out

    def open_files(self, c):
        fs = self.v2f(self.q(c, self.FILES))
        fdt = self.deref(fs, self.FDT)
        if fdt is None:
            return
        mx = struct.unpack_from('<I', self.m, fdt)[0]
        fda = self.deref(fdt, 8)
        if fda is None or mx > 1 << 20:
            return
        for i in range(mx):
            p = self.q(fda, i * 8)
            if not p:
                continue
            f = self.v2f(p)
            if f is None:
                yield i, None, None, None
                continue
            yield i, f, self.path(f), self.fstype(f)

    def fstype(self, f):
        if self.STYPE is None:
            return None
        sb = self.deref(self.deref(f, self.MNT), self.SB)
        t = self.deref(sb, self.STYPE)
        return self.cstr(self.deref(t, 0), 32) if t is not None else None

    def path(self, f):
        return self.path_of(self.q(f, self.MNT), self.q(f, self.DENTRY))

    def path_of(self, mnt, dent):
        """Path of a dentry (virtual address) on a vfsmount (virtual address)."""
        parts = []
        for _ in range(128):
            d, vm = self.v2f(dent), self.v2f(mnt)
            if d is None:
                return None
            root = self.q(vm, 0) if vm is not None else None
            if dent == root or self.q(d, self.DPARENT) == dent:
                if vm is None:
                    break
                if self.mount_layout == 'samsung_bp_mount':
                    bpv = self.q(vm, self.BP)
                    bp = self.v2f(bpv)
                    if bp is None:
                        break
                    parent, mp = self.q(bp, 16), self.q(bp, 24)
                    pm = self.v2f(parent)
                    if parent == bpv or pm is None:
                        break
                    dent, mnt = mp, self.q(pm, self.MVFS)
                else:
                    parent, mp = self.q(vm, -16), self.q(vm, -8)
                    if parent == mnt - 32 or self.v2f(parent) is None:
                        break
                    dent, mnt = mp, parent + 32
                continue
            parts.append(self.cstr(self.deref(d, self.DNAME)) or '?')
            dent = self.q(d, self.DPARENT)
        return '/' + '/'.join(reversed(parts))

    def processes(self):
        m, rows = self.m, []
        tlist = self.tasks()
        comm_of = {}
        for c in tlist:
            comm_of[c - self.COMM] = c
        for c in tlist:
            pid, tgid = struct.unpack_from('<ii', m, c - self.PID)
            par = self.v2f(self.q(c, -self.PARENT))
            pc = comm_of.get(par) if par is not None else None
            ppid = struct.unpack_from('<i', m, pc - self.PID)[0] if pc else None
            cred = self.v2f(self.q(c, -self.CRED))
            uid = struct.unpack_from('<I', m, cred + self.UID)[0] if cred is not None else None
            start = self.q(c, -self.START) if self.START else None
            rstart = self.q(c, -self.RSTART) if self.RSTART else None
            rows.append(dict(offset=c, pid=pid, tgid=tgid, ppid=ppid, uid=uid, comm=self.name16(c),
                             start_since_boot_s=round(start / 1e9, 3) if start is not None else None,
                             real_start_since_boot_s=round(rstart / 1e9, 3) if rstart is not None else None,
                             task_struct=c - self.COMM))
        names = {r['pid']: r['comm'] for r in rows}
        for r in rows:
            r['parent_comm'] = names.get(r['ppid'])
        return rows

    # ---------------------------------------------------------------- page cache (file contents)
    def calibrate_page_cache(self, file_objs):
        """Offsets for struct file -> inode / address_space, the page tree, struct page -> dump, i_size.

        Every offset is voted for on the dump's own open files:
          f_inode, f_mapping: address_space->host (its first field) points back to the file's inode,
                              and the inode holds a pointer to the same address_space (i_mapping);
          page tree root:     the address_space field that holds a tagged tree-node pointer;
          node slots:         a tree node's count byte equals its number of non-empty slots;
          struct page:        for open SQLite files, page 0 of the tree lands on a page-aligned
                              'SQLite format 3' header in the dump for one base and struct size;
          i_size:             the inode field equal to SQLite page size x page count.
        Sets self.PC (dict) or leaves it None when a step has no clear winner."""
        q, m = self.q, self.m
        self.PC = None
        files = file_objs[:600]
        v = collections.Counter()
        for fo in files:
            for fi in range(8, 64, 8):
                iva = q(fo, fi)
                ino = self.v2f(iva)
                if ino is None:
                    continue
                for fm in range(40, 400, 8):
                    ava = q(fo, fm)
                    a = self.v2f(ava)
                    if a is None or q(a, 0) != iva or not 0 < ava - iva < 1024:
                        continue
                    im = next((o for o in range(0, 512, 8) if q(ino, o) == ava), None)
                    if im is not None:
                        v[(fi, fm)] += 1
        if not v or v.most_common(1)[0][1] < len(files) // 3:
            self.log('    page cache: file -> address_space not found')
            return None
        FI, FM = v.most_common(1)[0][0]
        # The tree root holds a tagged pointer to the top node. Kernels 4.20+ (xarray) tag internal
        # nodes with 2; older radix trees (4.7-4.19) tag them with 1 and use 2 for shadow entries.
        # Both are tried and the node's own layout (shift a multiple of 6, count byte) decides.
        hv = collections.Counter()
        for fo in files:
            a = self.deref(fo, FM)
            if a is None:                                  # a pointer that leads nowhere: one bad file, not the end
                continue
            for ho in range(8, 40, 8):
                h = q(a, ho)
                if h and h & 3 in (1, 2):
                    n = self.v2f(h & ~3)
                    if n is not None and m[n] % 6 == 0 and m[n] <= 36 and m[n + 2]:
                        hv[(ho, h & 3)] += 1
        if not hv:
            self.log('    page cache: page tree root not found')
            return None
        HEAD, TAG = hv.most_common(1)[0][0]
        sv = collections.Counter()
        for fo in files:
            h = self._tree_head(fo, FM, HEAD)
            n = self.v2f(h & ~3) if h & 3 == TAG else None
            if n is None or m[n] % 6 or m[n] > 36 or not m[n + 2]:
                continue
            for so in range(16, 80, 8):
                if sum(1 for i in range(64) if q(n, so + 8 * i)) == m[n + 2]:
                    sv[so] += 1
        if not sv:
            self.log('    page cache: tree node layout not found')
            return None
        self.PC = dict(FI=FI, FM=FM, HEAD=HEAD, TAG=TAG, SLOTS=sv.most_common(1)[0][0], SZ=None, B=None,
                       ISIZE=None)
        heads = [x.start() for x in re.finditer(re.escape(b'SQLite format 3\x00'), m) if x.start() % 4096 == 0]
        bv = collections.Counter()
        p0s = []
        for fo in file_objs:
            p0 = dict(self._tree(self._tree_head(fo, FM, HEAD))).get(0)
            if p0 and p0 not in p0s:
                p0s.append(p0)
        for p0 in p0s[:400]:
            for o in heads:
                lin = self._f2v_linear(o) >> 12
                for sz in (64, 56, 72, 80):
                    bv[(sz, p0 - lin * sz)] += 1
        if not bv or bv.most_common(1)[0][1] < 3:
            self.log('    page cache: struct page mapping not found (no SQLite page 0 matched)')
            self.PC = None
            return None
        (self.PC['SZ'], self.PC['B']), nb = bv.most_common(1)[0]
        iv = collections.Counter()
        for fo in file_objs:
            pf = self.page_offset(dict(self._tree(self._tree_head(fo, FM, HEAD))).get(0))
            if pf is None or m[pf:pf + 16] != b'SQLite format 3\x00':
                continue
            ps = struct.unpack_from('>H', m, pf + 16)[0]
            size = (65536 if ps == 1 else ps) * struct.unpack_from('>I', m, pf + 28)[0]
            ino = self.deref(fo, FI)
            if ino is None:
                continue
            for o in range(0, 512, 8):
                if q(ino, o) == size:
                    iv[o] += 1
        if not iv:
            self.log('    page cache: inode size field not found')
            self.PC = None
            return None
        self.PC['ISIZE'] = iv.most_common(1)[0][0]
        self.log('    page cache: file inode +%(FI)d, mapping +%(FM)d, tree root +%(HEAD)d (node tag %(TAG)d), node slots +%(SLOTS)d, '
                 'struct page %(SZ)d bytes, i_size +%(ISIZE)d' % self.PC
                 + ' (%d SQLite page-0 matches)' % nb)
        return self.PC

    def _tree_head(self, f, mapping, head):
        """The page tree's root pointer of an open file, 0 (no pages) when its address_space is not in the dump."""
        a = self.deref(f, mapping)
        return 0 if a is None else self.q(a, head)

    def _tree(self, head, base=0, depth=0, acc=None):
        """(page index, struct page VA) for every page entry of an xarray / radix tree."""
        acc = [] if acc is None else acc
        if head & 3 == self.PC['TAG'] and head > 4096:   # internal node pointer
            n = self.v2f(head & ~3)
            if n is None or depth > 6:
                return acc
            shift = self.m[n]
            if shift % 6 or shift > 36:
                return acc
            for i in range(64):
                e = self.q(n, self.PC['SLOTS'] + 8 * i)
                if not e:
                    continue
                idx = base + (i << shift)
                if shift == 0:
                    if e & 3 == 0:                          # value / shadow entries are not pages
                        acc.append((idx, e))
                else:
                    self._tree(e, idx, depth + 1, acc)
        elif head and head & 3 == 0:                        # a single page at index 0
            acc.append((base, head))
        return acc

    def page_offset(self, page_va):
        """Dump offset of the 4 KiB page described by a struct page, or None."""
        if not page_va or not self.PC or self.PC['B'] is None:
            return None
        d = page_va - self.PC['B']
        if d < 0 or d % self.PC['SZ']:
            return None
        fo = self.v2f(self.base + ((d // self.PC['SZ']) << 12))
        return fo if fo is not None and fo + 4096 <= self.N else None

    def file_pages(self, f):
        """(inode VA, file size, {page index: dump offset}) for an open file, from the page cache."""
        PC = self.PC
        iva = self.q(f, PC['FI'])
        ino = self.v2f(iva)
        a = self.deref(f, PC['FM'])
        if ino is None or a is None:
            return iva, None, {}
        size = self.q(ino, PC['ISIZE'])
        if not 0 <= size < 1 << 40:
            return iva, None, {}
        n = (size + 4095) // 4096
        pages = {}
        for idx, pva in self._tree(self.q(a, PC['HEAD'])):
            fo = self.page_offset(pva)
            if fo is not None and idx < n:
                pages[idx] = fo
        return iva, size, pages


_ready = {}                      # the last dump's calibrated kernel, or why it could not be calibrated


def calibrated(m, log=print):
    """Kernel(m), calibrated once per dump: finding the process list, or that there is none, takes a while. The
    messages of the calibration go to each caller's log."""
    if _ready.get('dump') is not m:
        forget()
        lines = []
        k = Kernel(m, log=lines.append)
        why = None
        try:
            k.calibrate()
        except Exception as ex:  # pylint: disable=broad-exception-caught
            why = ex
        _ready.update(dump=m, kernel=k, lines=list(lines), why=why)
    for s in _ready['lines']:
        log(s)
    if _ready['why'] is not None:
        raise RuntimeError(str(_ready['why'])) from _ready['why']
    k = _ready['kernel']
    k.log = log
    return k


def forget():
    """Let go of the dump kept by calibrated()."""
    _ready.clear()
