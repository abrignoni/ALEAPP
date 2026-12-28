"""Network connections from an Android RAM dump: the sockets each process had open.

Starting from the open-files list (struct file of every descriptor whose file system is sockfs):
    struct file -> private_data -> struct socket -> sk -> struct sock
struct sock begins with struct sock_common, whose first fields have kept one layout since Linux 3.x:
    +0  daddr (IPv4, network order)    +4  rcv_saddr (IPv4)
    +12 dport (network order)          +14 num (local port, host order)
    +16 family (u16)                   +18 state (u8)
Offsets that vary between kernels (private_data in struct file, sk in struct socket, the IPv6 address
pair in sock_common) are found by voting on the dump's own sockets:
    private_data: the field whose target (struct socket) has a field pointing back to the file;
    sk:           the struct socket field whose target (struct sock) points back to the socket;
    IPv6 pair:    for IPv6 sockets carrying IPv4-mapped addresses, the 32 bytes equal to
                  ::ffff:<daddr> followed by ::ffff:<rcv_saddr>.
socket.type (stream / datagram / raw) is the short at +4 of struct socket (checked by voting too).
"""
import collections
import ipaddress
import struct

FAMILY = {1: 'unix', 2: 'IPv4', 10: 'IPv6', 16: 'netlink', 17: 'packet', 31: 'bluetooth', 40: 'vsock', 42: 'qipcrtr'}
TYPE = {1: 'stream', 2: 'datagram', 3: 'raw', 5: 'seqpacket'}
TCP_STATE = {1: 'ESTABLISHED', 2: 'SYN_SENT', 3: 'SYN_RECV', 4: 'FIN_WAIT1', 5: 'FIN_WAIT2', 6: 'TIME_WAIT',
             7: 'CLOSE', 8: 'CLOSE_WAIT', 9: 'LAST_ACK', 10: 'LISTEN', 11: 'CLOSING', 12: 'NEW_SYN_RECV'}
COLUMNS = ['pid', 'process', 'fd', 'family', 'protocol', 'local_address', 'local_port', 'remote_address',
           'remote_port', 'state', 'uid', 'sock_offset_hex']


def _u16(m, o):
    return struct.unpack_from('<H', m, o)[0]


def calibrate(k, socket_files, log=print):
    """socket_files: dump offsets of struct file for sockfs descriptors. Returns a layout dict or None."""
    q, m = k.q, k.m
    sample = socket_files[:800]
    pv = collections.Counter()
    for f in sample:
        for po in range(8, 400, 8):
            s = k.v2f(q(f, po))
            if s is None:
                continue
            for bo in range(8, 64, 8):
                if k.v2f(q(s, bo)) == f:
                    pv[(po, bo)] += 1
    if not pv or pv.most_common(1)[0][1] < len(sample) // 3:
        log('    sockets: struct file -> struct socket not found')
        return None
    PD, _sfile = pv.most_common(1)[0][0]
    sv = collections.Counter()
    for f in sample:
        sva = q(f, PD)
        s = k.v2f(sva)
        if s is None:
            continue
        for so in range(8, 64, 8):
            skva = q(s, so)
            sk = k.v2f(skva)
            if sk is None or skva == sva:
                continue
            if _u16(m, sk + 16) not in FAMILY:
                continue
            for back in range(200, 1200, 8):
                if q(sk, back) == sva:
                    sv[(so, back)] += 1
                    break
    if not sv:
        log('    sockets: struct socket -> struct sock not found')
        return None
    SK, BACK = sv.most_common(1)[0][0]
    tv = collections.Counter(_u16(m, k.v2f(q(f, PD)) + 4) for f in sample if k.v2f(q(f, PD)) is not None)
    type_ok = sum(n for t, n in tv.items() if t in TYPE) > sum(tv.values()) * 0.9
    L = dict(PD=PD, SK=SK, BACK=BACK, TYPE=4 if type_ok else None, V6=None)
    # IPv6 address pair: vote on IPv6 sockets whose IPv4 fields are filled (IPv4-mapped connections)
    vv = collections.Counter()
    for f in socket_files:
        sk = _sock(k, L, f)
        if sk is None or _u16(m, sk + 16) != 10:
            continue
        d4, s4 = m[sk:sk + 4], m[sk + 4:sk + 8]
        if d4 == b'\0' * 4 or s4 == b'\0' * 4:
            continue
        want = b'\0' * 10 + b'\xff\xff' + d4 + b'\0' * 10 + b'\xff\xff' + s4
        for o in range(24, 160, 8):
            if m[sk + o:sk + o + 32] == want:
                vv[o] += 1
    if not vv:
        # No IPv4-mapped connection to vote with: vote for the offset whose local address (the second
        # 16 bytes) looks like an IPv6 address on most IPv6 sockets, and whose remote address is either
        # empty or an address too. A kernel pointer never passes (its high bytes are 0xff).
        for f in socket_files:
            sk = _sock(k, L, f)
            if sk is None or _u16(m, sk + 16) != 10:
                continue
            for o in range(24, 160, 8):
                d, s = m[sk + o:sk + o + 16], m[sk + o + 16:sk + o + 32]
                if _plausible_v6(s) and (d == b'\0' * 16 or _plausible_v6(d)):
                    vv[o] += 1
    if vv:
        L['V6'] = vv.most_common(1)[0][0]
    log('    sockets: file private_data +%(PD)d, socket sk +%(SK)d, sock->socket +%(BACK)d, '
        'socket type +%(TYPE)s, IPv6 addresses +%(V6)s' % L)
    return L


def _plausible_v6(b):
    """An IPv6 address as a socket holds it: global unicast (2000::/3), unique local (fc00::/7),
    link local (fe80::/10), loopback (::1), IPv4-mapped or NAT64 (64:ff9b::/96). Not all zero, and not a kernel pointer."""
    b = bytes(b)
    if b == b'\0' * 15 + b'\x01':
        return True
    if b[:10] == b'\0' * 10 and b[10:12] == b'\xff\xff' and b[12:] != b'\0' * 4:
        return True
    if b[:12] == b'\0\x64\xff\x9b' + b'\0' * 8 and b[12:] != b'\0' * 4:      # NAT64, used by IPv6-only mobile networks
        return True
    if b'\xff\xff\xff' in b:
        return False
    return 0x20 <= b[0] <= 0x3f or b[0] in (0xfc, 0xfd) or (b[0] == 0xfe and b[1] & 0xc0 == 0x80)


def _sock(k, L, f):
    s = k.v2f(k.q(f, L['PD']))
    if s is None:
        return None
    sk = k.v2f(k.q(s, L['SK']))
    if sk is None or k.q(sk, L['BACK']) != k.q(f, L['PD']):
        return None                                   # the sock must point back to this socket
    return sk


def _v6(b):
    a = ipaddress.IPv6Address(bytes(b))
    return str(a.ipv4_mapped) if a.ipv4_mapped else str(a)


def connections(k, files, log=print):
    """files: open_files rows (pid, comm, fd, fs_type, struct_file, uid optional). Returns rows."""
    socks = [f for f in files if f.get('fs_type') == 'sockfs' and f.get('struct_file')]
    if not socks:
        return []
    L = calibrate(k, [f['struct_file'] for f in socks], log)
    if L is None:
        return []
    m, rows, other = k.m, [], collections.Counter()
    for f in socks:
        sk = _sock(k, L, f['struct_file'])
        if sk is None:
            continue
        fam = _u16(m, sk + 16)
        if fam not in (2, 10):
            other[FAMILY.get(fam, str(fam))] += 1
            continue
        s = k.v2f(k.q(f['struct_file'], L['PD']))
        typ = TYPE.get(_u16(m, s + 4)) if L['TYPE'] is not None else None
        state = m[sk + 18]
        lport, rport = _u16(m, sk + 14), struct.unpack_from('>H', m, sk + 12)[0]
        if fam == 2:
            raddr, laddr = str(ipaddress.IPv4Address(bytes(m[sk:sk + 4]))), str(ipaddress.IPv4Address(bytes(m[sk + 4:sk + 8])))
        elif L['V6'] is None:
            raddr = laddr = ''                  # where this kernel keeps IPv6 addresses was not found: not known
        else:
            raddr, laddr = _v6(m[sk + L['V6']:sk + L['V6'] + 16]), _v6(m[sk + L['V6'] + 16:sk + L['V6'] + 32])
        proto = {'stream': 'TCP', 'datagram': 'UDP', 'raw': 'raw'}.get(typ, typ or '')
        rows.append(dict(offset=sk, pid=f['pid'], process=f.get('comm'), fd=f['fd'], family=FAMILY[fam],
                         protocol=proto, local_address=laddr, local_port=lport, remote_address=raddr,
                         remote_port=rport, state=TCP_STATE.get(state, state) if proto == 'TCP' else '',
                         uid=f.get('uid'), sock_offset_hex='0x%X' % sk))
    log('    sockets: %d IPv4/IPv6 sockets decoded; other families: %s'
        % (len(rows), ', '.join('%s %d' % kv for kv in other.most_common()) or 'none'))
    return rows
