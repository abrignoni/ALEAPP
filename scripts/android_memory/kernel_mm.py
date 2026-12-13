"""Process command lines, memory-mapped files (loaded libraries) and mounts from the kernel, without symbols.

Builds on a calibrated kernel_procs.Kernel. Offsets are found from the dump itself:
  task_struct -> mm        the pointer that equals the next one (mm == active_mm) for user tasks and leads to a
                           struct whose code/data/brk/stack/arg/env block has the shape of mm_struct's
  mm_struct -> pgd         page-aligned pointer to a table whose entries are valid table descriptors
  arguments                arg_start..arg_end of the process, read through its own page tables (arm64, 4 KiB
                           pages, 3 or 4 levels); the physical base of RAM is the one under which the most
                           command lines read as text
  mm_struct -> mmap        first vm_area_struct (vm_start, vm_end, vm_next) at offset 0 (kernels before 6.1)
  vm_area_struct           vm_mm (back pointer), vm_flags (VM_MAYREAD set), vm_file (a struct file with a path)
  struct mount -> devname  pointer to a device name ("/dev/block/...", "tmpfs", "proc"...)
Pages of a process that were swapped out (zram) or not in the dump cannot be read.
"""
import collections
import re
import struct

MASK = 0x0000fffffffff000
PHYS_BASES = (0x80000000, 0x40000000, 0x0, 0x880000000, 0x100000000, 0x8080000000)
SYSTEM = re.compile(r'^/(system|system_ext|vendor|product|odm|apex|dev|proc|sys|data/dalvik-cache|data/misc/apexdata|'
                    r'data/resource-cache|data/misc/shared_relro|linkerconfig|memfd:|anon_inode:|bionic|'
                    r'data/system/package_cache)(/|$)')
DEVNAME = re.compile(rb'^(/dev/[\w./:-]+|[a-z][\w-]{1,30}|/[\w./:-]+|[\w-]+:[\w./:-]+)$')
LIB_COLUMNS = ['path', 'kind', 'processes', 'process_count', 'mappings', 'executable']
MAP_COLUMNS = ['pid', 'process', 'uid', 'path', 'mappings', 'size_kb', 'permissions', 'first_address']
CMD_COLUMNS = ['pid', 'ppid', 'uid', 'comm', 'command_line', 'arguments_read']
MOUNT_COLUMNS = ['mount_point', 'device', 'fs_type', 'mount_namespaces', 'files_seen']


class MM:
    def __init__(self, k, log=print):
        self.k, self.m, self.log = k, k.m, log
        self.ok = False
        self.VMM = self.VFLAGS = self.VFILE = None
        try:
            self._calibrate()
            self.ok = True
        except (RuntimeError, IndexError, struct.error, TypeError, ValueError) as e:
            log('    process memory: offsets not found (%s)' % e)

    # ------------------------------------------------------------------ calibration
    def _argblock(self, mm):
        v = struct.unpack_from('<11Q', self.m, mm + self.ARG)
        return v if v[7] < v[8] == v[9] <= v[10] else None

    def _calibrate(self):
        k, m = self.k, self.m
        ts = k.tasks()
        self.tasks = ts
        cand = ts[-200:]
        sc = collections.Counter()
        for off in range(-k.TASKS, -k.TASKS + 320, 8):
            for c in cand:
                va = k.q(c, off)
                mm = k.v2f(va) if va and va == k.q(c, off + 8) else None
                if mm is None or va == k.base + k._f2v_linear(c + off):          # empty list points to itself  # pylint: disable=protected-access
                    continue
                for a in range(0, 1200, 8):
                    v = struct.unpack_from('<11Q', m, mm + a)
                    if all(0 < x < 1 << 48 for x in v) and v[0] < v[1] <= v[2] <= v[3] and v[4] <= v[5] \
                            and v[7] < v[8] == v[9] < v[10] and v[8] - v[7] < 1 << 17:
                        sc[(off, a)] += 1
                        break
        if not sc:
            raise RuntimeError('no mm_struct')
        (self.MM, self.ARG), _ = sc.most_common(1)[0]
        mms = [k.v2f(k.q(c, self.MM)) for c in cand]
        mms = [x for x in mms if x is not None][:80]
        sc = collections.Counter()
        for off in range(8, 256, 8):
            for mm in mms:
                v = k.q(mm, off)
                t = k.v2f(v) if v & 0xfff == 0 and v >> 48 == 0xffff else None
                if t is None:
                    continue
                nz = [e for e in struct.unpack_from('<512Q', m, t) if e]
                if nz and all(e & 3 == 3 for e in nz) and len(nz) < 128:
                    sc[off] += 1
        if not sc:
            raise RuntimeError('no pgd')
        self.PGD = sc.most_common(1)[0][0]
        best = None
        for po in PHYS_BASES:
            for levels in (3, 4):
                self.phys, self.levels = po, levels
                n = 0
                for c in cand[-120:]:
                    s = self.cmdline(c, limit=64)
                    if s and (s[:1].isalnum() or s[:1] == '/'):
                        n += 1
                if best is None or n > best[0]:  # pylint: disable=unsubscriptable-object
                    best = (n, po, levels)
        if best is None or best[0] < 5:
            raise RuntimeError('page tables could not be read')
        _, self.phys, self.levels = best
        self._calibrate_vma(mms)
        self.log('    process memory: mm -%d from comm, args +%d, pgd +%d, RAM physical base 0x%X, %d-level tables; '
                 'vma: mm +%s, flags +%s, file +%s' % (-self.MM, self.ARG, self.PGD, self.phys, self.levels,
                                                      self.VMM, self.VFLAGS, self.VFILE))

    def _calibrate_vma(self, mms):
        k = self.k
        vmas = []
        for mm in mms[:40]:
            vmas += [v for v in self._vmas_of(mm, 3000)]
        self.VMM = self.VFLAGS = self.VFILE = None
        if len(vmas) < 100:
            return
        sc = collections.Counter()
        for off in range(24, 200, 8):
            for v in vmas[:3000]:
                p = k.v2f(k.q(v, off))
                if p is not None and p in set(mms):
                    sc[off] += 1
        self.VMM = sc.most_common(1)[0][0] if sc else None
        sc = collections.Counter()
        for off in range(80, 280, 8):
            for v in vmas[:1500:3]:
                p = k.q(v, off)
                f = k.v2f(p) if p else None
                if f is None:
                    continue
                try:
                    pth = k.path(f)
                except (struct.error, TypeError, IndexError):
                    pth = None
                if pth and len(pth) > 4 and ('.so' in pth or '.apk' in pth or pth.startswith('/dev/')):
                    sc[off] += 1
        self.VFILE = sc.most_common(1)[0][0] if sc else None
        sc = collections.Counter()
        for off in range(32, (self.VFILE or 200), 8):
            vals = [k.q(v, off) for v in vmas[:3000]]
            if all(x < 1 << 40 for x in vals) and len({x & 7 for x in vals}) >= 3:
                n = sum(1 for x in vals if x & 0x10)
                if n > 0.9 * len(vals):
                    sc[off] = n
        self.VFLAGS = sc.most_common(1)[0][0] if sc else None

    # ------------------------------------------------------------------ user memory
    def _p2f(self, phys):
        return self.k.v2f(self.k.base + phys - self.phys)

    def u2f(self, pgd, va):
        """File offset of user virtual address va under page table pgd (file offset), or None."""
        t = pgd
        shifts = (30, 21, 12) if self.levels == 3 else (39, 30, 21, 12)
        for i, sh in enumerate(shifts):
            e = struct.unpack_from('<Q', self.m, t + ((va >> sh) & 511) * 8)[0]
            if not e & 1:
                return None
            if i < len(shifts) - 1 and not e & 2:                 # block mapping
                size = 1 << sh
                f = self._p2f((e & MASK) & ~(size - 1))
                return f + (va & (size - 1)) if f is not None else None
            t = self._p2f(e & MASK)
            if t is None:
                return None
        return t + (va & 0xfff)

    def read(self, pgd, va, n):
        """Bytes va..va+n of a process; None for pages not readable."""
        out = bytearray()
        while n > 0:
            f = self.u2f(pgd, va)
            take = min(n, 4096 - (va & 0xfff))
            if f is None:
                return bytes(out) if out else None
            out += self.m[f:f + take]
            va += take
            n -= take
        return bytes(out)

    def mm_of(self, c):
        return self.k.v2f(self.k.q(c, self.MM))

    def cmdline(self, c, limit=4096):
        mm = self.mm_of(c)
        if mm is None:
            return None
        v = self._argblock(mm)
        pgd = self.k.v2f(self.k.q(mm, self.PGD))
        if v is None or pgd is None:
            return None
        b = self.read(pgd, v[7], min(v[8] - v[7], limit))
        if not b:
            return None
        parts = [p for p in b.split(b'\0')]
        while parts and not parts[-1].strip(b' '):
            parts.pop()
        s = ' '.join(p.decode('utf-8', 'replace').rstrip(' ') for p in parts)
        return s if s.isprintable() else None

    def _vmas_of(self, mm, limit=20000):
        k = self.k
        v = k.v2f(k.q(mm, 0))
        last = 0
        for _ in range(limit):
            if v is None:
                return
            s, e = struct.unpack_from('<QQ', self.m, v)
            if not (last <= s < e < 1 << 48):
                return
            yield v
            last = e
            nxt = k.q(v, 16)
            v = k.v2f(nxt) if nxt else None

    # ------------------------------------------------------------------ outputs
    def collect(self):
        """(command line rows, library rows, mapped file rows, mount rows)."""
        k = self.k
        procs = {r['task_struct'] + k.COMM: r for r in k.processes()}
        cmd_rows, maps, files_by_mnt = [], collections.defaultdict(dict), collections.Counter()
        path_cache = {}
        seen_mm = set()
        for c in self.tasks:
            r = procs.get(c)
            if r is None:
                continue
            mm = self.mm_of(c)
            if mm is None or r['pid'] != r['tgid']:
                continue
            cl = self.cmdline(c)
            cmd_rows.append(dict(offset=c, pid=r['pid'], ppid=r['ppid'], uid=r['uid'], comm=r['comm'],
                                 command_line=cl or '', arguments_read='yes' if cl is not None else 'no'))
            if mm in seen_mm or self.VFILE is None:
                continue
            seen_mm.add(mm)
            name = cl.split(' ')[0] if cl else r['comm']
            for v in self._vmas_of(mm):
                fp = k.q(v, self.VFILE)
                if not fp:
                    continue
                f = k.v2f(fp)
                if f is None:
                    continue
                key = (k.q(f, k.MNT), k.q(f, k.DENTRY))
                if key not in path_cache:
                    try:
                        path_cache[key] = k.path_of(*key)
                    except (struct.error, TypeError, IndexError):
                        path_cache[key] = None
                    files_by_mnt[key[0]] += 1
                p = path_cache[key]
                if not p:
                    continue
                s, e = struct.unpack_from('<QQ', self.m, v)
                fl = k.q(v, self.VFLAGS) if self.VFLAGS is not None else 0
                perm = ('r' if fl & 1 else '-') + ('w' if fl & 2 else '-') + ('x' if fl & 4 else '-') + \
                       ('s' if fl & 8 else 'p')
                d = maps[(r['pid'], name, r['uid'])].setdefault(p, [0, 0, set(), s, v])   # v: first vm_area_struct
                d[0] += 1
                d[1] += (e - s) // 1024
                d[2].add(perm)
        libs = collections.defaultdict(lambda: [set(), 0, False, None])
        map_rows = []
        for (pid, name, uid), files in maps.items():
            for p, (n, kb, perms, first, vma) in files.items():
                lib = libs[p]
                lib[0].add('%s (%d)' % (name, pid))
                lib[1] += n
                lib[2] = lib[2] or any('x' in x for x in perms)
                lib[3] = vma if lib[3] is None else min(lib[3], vma)
                if not SYSTEM.match(p):
                    map_rows.append(dict(offset=vma, pid=pid, process=name, uid=uid, path=p, mappings=n, size_kb=kb,
                                         permissions=' '.join(sorted(perms)), first_address='0x%x' % first))
        lib_rows = []
        for p, (pr, n, x, vma) in sorted(libs.items()):
            kind = 'library' if re.search(r'\.so(\.\d+)*$', p) else 'app package' if p.endswith('.apk') else \
                'compiled code' if re.search(r'\.(odex|vdex|oat|art|dex)$', p) else 'device' if p.startswith('/dev/') \
                else 'font' if '/fonts/' in p else 'file'
            lib_rows.append(dict(offset=vma, path=p, kind=kind, processes=', '.join(sorted(pr))[:20000],
                                 process_count=len(pr), mappings=n, executable='yes' if x else ''))
        mounts = self._mounts(files_by_mnt)
        map_rows.sort(key=lambda r: (r['process'], r['pid'], r['path']))
        self.log('    process memory: %d command lines (%d read), %d mapped files in %d processes, %d mounts'
                 % (len(cmd_rows), sum(1 for r in cmd_rows if r['arguments_read'] == 'yes'), len(lib_rows),
                    len(maps), len(mounts)))
        return cmd_rows, lib_rows, map_rows, mounts

    def _mount_base(self, vm_va):
        k = self.k
        vm = k.v2f(vm_va)
        if vm is None:
            return None
        if k.mount_layout == 'samsung_bp_mount':
            return k.v2f(k.q(vm, k.BP))
        return k.v2f(vm_va - 32)

    def _mounts(self, files_by_mnt):
        k = self.k
        # also every open file's mount
        for c in self.tasks:
            try:
                for f in k._fds(c):  # pylint: disable=protected-access
                    files_by_mnt[k.q(f, k.MNT)] += 1
            except (struct.error, TypeError):
                continue
        bases = {vm: self._mount_base(vm) for vm in files_by_mnt}
        bases = {vm: b for vm, b in bases.items() if b is not None}
        sc = collections.Counter()
        for vm, b in bases.items():
            for off in range(32, 400, 8):
                s = k.cstr(k.deref(b, off), 128)
                if s and DEVNAME.match(s.encode('utf-8', 'replace')):
                    sc[off] += 1
        dev_off = sc.most_common(1)[0][0] if sc else None
        rows = {}
        for vm, b in bases.items():
            vmf = k.v2f(vm)
            try:
                root = k.q(vmf, 0)
                mp = k.path_of(vm, root)
            except (struct.error, TypeError, IndexError):
                continue
            dev = k.cstr(k.deref(b, dev_off), 256) if dev_off is not None else ''
            sb = k.deref(vmf, k.SB)
            t = k.deref(sb, k.STYPE) if sb is not None and k.STYPE is not None else None
            fs = k.cstr(k.deref(t, 0), 32) if t is not None else ''
            key = (mp, dev or '', fs or '')
            r = rows.setdefault(key, dict(offset=vmf, mount_point=mp, device=dev or '', fs_type=fs or '',
                                          mount_namespaces=0, files_seen=0))
            r['mount_namespaces'] += 1                  # the same mount copied into each namespace
            r['files_seen'] += files_by_mnt[vm]
        return sorted(rows.values(), key=lambda r: (r['mount_point'] or '', r['device']))
