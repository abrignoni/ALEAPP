"""Installed apps and device users, from Android's package and user files cached in RAM.

    /data/system/packages.list                       one line per installed package: name, app uid, debuggable,
                                                     data folder, SELinux info (platform / privapp / untrusted,
                                                     targetSdkVersion), supplementary groups
    /data/system/packages.xml                        (when in RAM) code path, version, first install and last
                                                     update time, installer
    /data/system/users/<user>/package-restrictions.xml   per user: not installed for the user, stopped, never
                                                     launched, hidden, suspended, enabled state, install reason
    /data/system/users/<user>.xml, userlist.xml      device users: name, created, last logged in, flags
Files may be text XML or Android binary XML (Android 12+).
"""
import datetime
import re

from . import page_cache
from . import prefs_xml

RESTRICT = re.compile(r'^/data/system/users/(\d+)/package-restrictions\.xml$')
USERFILE = re.compile(r'^/data/system/users/(\d+)\.xml$')
DATA_DIR = re.compile(r'^(/data|/mnt/expand/[^/]+)/(data|user/0|user_de/0)/([^/]+)$')
ENABLED = {'0': 'default', '1': 'enabled', '2': 'disabled', '3': 'disabled by user', '4': 'disabled until used'}
INSTALL_REASON = {'0': 'unknown', '1': 'device policy', '2': 'device restore', '3': 'device setup', '4': 'user'}
COLUMNS = ['user', 'package', 'uid', 'kind', 'installed_for_user', 'enabled_state', 'stopped', 'never_launched',
           'hidden', 'suspended', 'install_reason', 'first_install_utc', 'last_update_utc', 'version', 'installer',
           'code_path', 'data_dir', 'debuggable', 'target_sdk', 'disabled_components', 'source']
USER_COLUMNS = ['user', 'name', 'created_utc', 'last_logged_in_utc', 'last_logged_in_build', 'flags', 'serial',
                'source']


def _ms(v, base=10):
    try:
        n = int(v, base)
        return datetime.datetime.fromtimestamp(n / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S') if n > 0 else ''
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _xml(m, cache, path):
    size, pages = cache[path]
    if 0 not in pages:
        return None
    return prefs_xml.parse_cached(m, size, pages)


def _source(cache, path):
    size, pages = cache[path]
    return path + ('' if len(pages) == (size + 4095) // 4096 else ' (pages missing)')


def _packages_list(m, cache):
    out = {}
    if '/data/system/packages.list' not in cache:
        return out
    size, pages = cache['/data/system/packages.list']
    text = page_cache.file_bytes(m, size, pages).decode('utf-8', 'replace')
    for line in text.splitlines():
        if '\0' in line:                                   # a page missing from RAM cuts this line
            continue
        f = line.split(' ')
        if len(f) < 5 or not re.match(r'^[\w.]+$', f[0]) or not f[1].isdigit():
            continue
        seinfo = f[4]
        sdk = re.search(r'targetSdkVersion=(\d+)', seinfo)
        cls = seinfo.split(':')[0]
        kind = 'third-party' if cls in ('untrusted', 'default') else 'system (%s)' % seinfo.split(':targetSdk')[0]
        # Android 10+: ... gids, profileable from shell, long version code, (flag), installer package
        version = f[7] if len(f) > 7 and f[7].isdigit() else ''
        installer = f[9] if len(f) > 9 and f[9] != 'null' else ''
        out[f[0]] = dict(uid=int(f[1]), debuggable=f[2] == '1', data_dir=f[3], kind=kind,
                         target_sdk=int(sdk.group(1)) if sdk else None, version=version, installer=installer)
    return out


def _first(cache, path):
    """Dump offset of the first page of the file that was in RAM."""
    pages = cache[path][1]
    return pages[min(pages)] if pages else 0


def _packages_xml(m, cache):
    out = {}
    # PackageManager reads packages-backup.xml when it exists (the copy kept while packages.xml is being rewritten), so it
    # comes first; packages.xml adds only packages the backup does not have
    for p in ('/data/system/packages-backup.xml', '/data/system/packages.xml'):
        if p not in cache:
            continue
        root = _xml(m, cache, p)
        if root is None:
            continue
        for e in root.iter('package'):
            a = e.attrib
            if 'name' in a and a['name'] not in out:
                out[a['name']] = dict(path=p, code_path=a.get('codePath', ''), version=a.get('version', ''),
                                      first_install_utc=_ms(a.get('it'), 16), last_update_utc=_ms(a.get('ut'), 16),
                                      installer=a.get('installer') or a.get('installInitiator', ''),
                                      uid=int(a['userId']) if a.get('userId', '').isdigit() else None)
    return out


def apps(m, cache, log=print):
    lst = _packages_list(m, cache)
    pxml = _packages_xml(m, cache)
    rows, seen = [], set()
    for path in sorted(cache):
        x = RESTRICT.match(path)
        if not x:
            continue
        root = _xml(m, cache, path)
        if root is None:
            continue
        user = int(x.group(1))
        off = _first(cache, path)
        for e in root.iter('pkg'):
            a = e.attrib
            name = a.get('name')
            if not name:
                continue
            seen.add((user, name))
            dis = [i.get('name', '') for d in e.iter('disabled-components') for i in d.iter('item')]
            rows.append(_row(user, name, a, lst.get(name, {}), pxml.get(name, {}), dis, off, _source(cache, path)))
    for name, info in sorted(lst.items()):                 # packages with no per-user restrictions file in RAM
        if not any(n == name for _u, n in seen):
            rows.append(_row(None, name, {}, info, pxml.get(name, {}), [],
                             _first(cache, '/data/system/packages.list'), _source(cache, '/data/system/packages.list')))
    for name, px in sorted(pxml.items()):                  # packages only packages.xml holds
        if name not in lst and not any(n == name for _u, n in seen):
            rows.append(_row(None, name, {}, {}, px, [], _first(cache, px['path']), _source(cache, px['path'])))
    log('    installed apps: %d packages in packages.list, %d per-user entries%s'
        % (len(lst), len(seen), ', packages.xml read' if pxml else ''))
    return rows


def _data_dir(path, user):
    """The app's data folder for user. packages.list holds the folder of user 0 (Settings.writePackageListLPrInternal);
    the one of another user has that user's number in its place (Environment.getDataUserCePackageDirectory and
    getDataUserDePackageDirectory). Empty when the path has another shape."""
    if not user:
        return path
    x = DATA_DIR.match(path)
    return '%s/%s/%d/%s' % (x.group(1), 'user_de' if x.group(2) == 'user_de/0' else 'user', user, x.group(3)) if x else ''


def _row(user, name, a, info, px, disabled, off, source):
    def flag(k):
        return 'yes' if a.get(k) == 'true' else ''
    uid = info.get('uid') or px.get('uid')                 # packages.list / packages.xml hold the app id (user 0)
    if isinstance(uid, int) and user:
        uid = user * 100000 + uid % 100000                   # the UID in that user: user * 100000 + app id
    return dict(offset=off, user=user, package=name, uid=uid, kind=info.get('kind', ''),
                installed_for_user='no' if a.get('inst') == 'false' else ('yes' if a else ''),
                enabled_state=ENABLED.get(a.get('enabled', '0'), a.get('enabled')) if a else '',
                stopped=flag('stopped'), never_launched=flag('nl'), hidden=flag('hidden'),
                suspended=flag('suspended'),
                install_reason=INSTALL_REASON.get(a.get('install-reason'), a.get('install-reason', '')),
                first_install_utc=_ms(a.get('first-install-time'), 16) or px.get('first_install_utc', ''),
                last_update_utc=px.get('last_update_utc', ''),
                version=px.get('version') or info.get('version', ''),
                installer=px.get('installer') or info.get('installer', ''), code_path=px.get('code_path', ''),
                data_dir=_data_dir(info.get('data_dir', ''), user), debuggable='yes' if info.get('debuggable') else '',
                target_sdk=info.get('target_sdk'), disabled_components=len(disabled) or '', source=source)


def users(m, cache, log=print):
    rows = []
    for path in sorted(cache):
        x = USERFILE.match(path)
        if not x:
            continue
        root = _xml(m, cache, path)
        if root is None or root.tag != 'user':
            continue
        a = root.attrib
        name = root.find('name')
        rows.append(dict(offset=_first(cache, path), user=int(x.group(1)),
                         name=name.text if name is not None else '', created_utc=_ms(a.get('created')),
                         last_logged_in_utc=_ms(a.get('lastLoggedIn')),
                         last_logged_in_build=a.get('lastLoggedInFingerprint', ''), flags=a.get('flags', ''),
                         serial=a.get('serialNumber', ''), source=_source(cache, path)))
    log('    device users: %d' % len(rows))
    return rows
