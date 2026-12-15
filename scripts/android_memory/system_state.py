"""Device and app state from Android system files cached in RAM (text XML, Android binary XML, or INI).

    /data/system/appops.xml                          app ops: per app and operation (camera, microphone,
                                                     location, contacts, ...) the mode (allowed / denied /
                                                     foreground only) and the last time it was used or refused
    /data/system/appops/discrete/<ms>[tl]            Android 12+: each recent use of a sensitive operation,
                                                     with its time and duration (kept for a few days)
    runtime-permissions.xml                          granted and denied runtime permissions per app, with flags
                                                     (set by the user, fixed, one-time, auto-revoked ...);
                                                     /data/system/users/<u>/ (Android 10 and older) or
                                                     /data/misc_de/<u>/apexdata/com.android.permission/ (11+)
    /data/misc/bluedroid/bt_config.conf (.bak)       Bluetooth adapter and paired / known devices
    /data/system/users/<u>/settings_<namespace>.xml  Android settings (global, system, secure, ssaid ...): value,
                                                     the app that last set it, default value
    /data/system/job/jobs.xml                        jobs apps have scheduled with JobScheduler: service,
                                                     constraints, period, last successful and failed run
    /data/system/device_policies.xml, device_owner_2.xml   device admin apps, their policies; device / profile owner
    WifiConfigStore.xml, WifiConfigStoreSoftAp.xml   saved Wi-Fi networks (with the app that added them), the
                                                     hotspot, and Passpoint providers
"""
import datetime
import re

from . import page_cache
from . import prefs_xml

# ------------------------------------------------------------------ helpers


def _ms(v):
    try:
        n = int(v)
        return datetime.datetime.fromtimestamp(n / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S') \
            if 0 < n < 4102444800000 else ''
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _complete(size, pages):
    return len(pages) == (size + 4095) // 4096


def _files(m, cache, pattern):
    """(path, root, offset, complete) of every matching XML file that parses."""
    for path in sorted(cache):
        x = re.search(pattern, path)
        if not x:
            continue
        size, pages = cache[path]
        if not pages or 0 not in pages:
            continue
        root = prefs_xml.parse_cached(m, size, pages)
        if root is not None:
            yield path, root, pages[0], _complete(size, pages), x


def _src(path, complete):
    return path + ('' if complete else ' (pages missing)')


def _flags(n, names):
    out = [s for bit, s in names if n & bit]
    rest = n & ~sum(bit for bit, _s in names)
    return ', '.join(out + (['0x%x' % rest] if rest else []))


# ------------------------------------------------------------------ app ops
# AppOpsManager op codes (append-only across Android versions)
OPS = ('COARSE_LOCATION FINE_LOCATION GPS VIBRATE READ_CONTACTS WRITE_CONTACTS READ_CALL_LOG WRITE_CALL_LOG '
       'READ_CALENDAR WRITE_CALENDAR WIFI_SCAN POST_NOTIFICATION NEIGHBORING_CELLS CALL_PHONE READ_SMS WRITE_SMS '
       'RECEIVE_SMS RECEIVE_EMERGENCY_BROADCAST RECEIVE_MMS RECEIVE_WAP_PUSH SEND_SMS READ_ICC_SMS WRITE_ICC_SMS '
       'WRITE_SETTINGS SYSTEM_ALERT_WINDOW ACCESS_NOTIFICATIONS CAMERA RECORD_AUDIO PLAY_AUDIO READ_CLIPBOARD '
       'WRITE_CLIPBOARD TAKE_MEDIA_BUTTONS TAKE_AUDIO_FOCUS AUDIO_MASTER_VOLUME AUDIO_VOICE_VOLUME '
       'AUDIO_RING_VOLUME AUDIO_MEDIA_VOLUME AUDIO_ALARM_VOLUME AUDIO_NOTIFICATION_VOLUME AUDIO_BLUETOOTH_VOLUME '
       'WAKE_LOCK MONITOR_LOCATION MONITOR_HIGH_POWER_LOCATION GET_USAGE_STATS MUTE_MICROPHONE TOAST_WINDOW '
       'PROJECT_MEDIA ACTIVATE_VPN WRITE_WALLPAPER ASSIST_STRUCTURE ASSIST_SCREENSHOT READ_PHONE_STATE '
       'ADD_VOICEMAIL USE_SIP PROCESS_OUTGOING_CALLS USE_FINGERPRINT BODY_SENSORS READ_CELL_BROADCASTS '
       'MOCK_LOCATION READ_EXTERNAL_STORAGE WRITE_EXTERNAL_STORAGE TURN_SCREEN_ON GET_ACCOUNTS '
       'RUN_IN_BACKGROUND AUDIO_ACCESSIBILITY_VOLUME READ_PHONE_NUMBERS REQUEST_INSTALL_PACKAGES '
       'PICTURE_IN_PICTURE INSTANT_APP_START_FOREGROUND ANSWER_PHONE_CALLS RUN_ANY_IN_BACKGROUND '
       'CHANGE_WIFI_STATE REQUEST_DELETE_PACKAGES BIND_ACCESSIBILITY_SERVICE ACCEPT_HANDOVER '
       'MANAGE_IPSEC_TUNNELS START_FOREGROUND BLUETOOTH_SCAN USE_BIOMETRIC ACTIVITY_RECOGNITION '
       'SMS_FINANCIAL_TRANSACTIONS READ_MEDIA_AUDIO WRITE_MEDIA_AUDIO READ_MEDIA_VIDEO WRITE_MEDIA_VIDEO '
       'READ_MEDIA_IMAGES WRITE_MEDIA_IMAGES LEGACY_STORAGE ACCESS_ACCESSIBILITY READ_DEVICE_IDENTIFIERS '
       'ACCESS_MEDIA_LOCATION QUERY_ALL_PACKAGES MANAGE_EXTERNAL_STORAGE INTERACT_ACROSS_PROFILES '
       'ACTIVATE_PLATFORM_VPN LOADER_USAGE_STATS DEPRECATED_1 AUTO_REVOKE_PERMISSIONS_IF_UNUSED '
       'AUTO_REVOKE_MANAGED_BY_INSTALLER NO_ISOLATED_STORAGE PHONE_CALL_MICROPHONE PHONE_CALL_CAMERA '
       'RECORD_AUDIO_HOTWORD MANAGE_ONGOING_CALLS MANAGE_CREDENTIALS USE_ICC_AUTH_WITH_DEVICE_IDENTIFIER '
       'RECORD_AUDIO_OUTPUT SCHEDULE_EXACT_ALARM FINE_LOCATION_SOURCE COARSE_LOCATION_SOURCE MANAGE_MEDIA '
       'BLUETOOTH_CONNECT UWB_RANGING ACTIVITY_RECOGNITION_SOURCE BLUETOOTH_ADVERTISE '
       'RECORD_INCOMING_PHONE_AUDIO NEARBY_WIFI_DEVICES ESTABLISH_VPN_SERVICE ESTABLISH_VPN_MANAGER '
       'ACCESS_RESTRICTED_SETTINGS RECEIVE_AMBIENT_TRIGGER_AUDIO RECEIVE_EXPLICIT_USER_INTERACTION_AUDIO '
       'RUN_USER_INITIATED_JOBS READ_MEDIA_VISUAL_USER_SELECTED SYSTEM_EXEMPT_FROM_SUSPENSION '
       'SYSTEM_EXEMPT_FROM_DISMISSIBLE_NOTIFICATIONS READ_WRITE_HEALTH_DATA FOREGROUND_SERVICE_SPECIAL_USE '
       'SYSTEM_EXEMPT_FROM_POWER_RESTRICTIONS SYSTEM_EXEMPT_FROM_HIBERNATION '
       'SYSTEM_EXEMPT_FROM_ACTIVITY_BG_START_RESTRICTION').split()
SENSITIVE = {'COARSE_LOCATION', 'FINE_LOCATION', 'GPS', 'MONITOR_LOCATION', 'MONITOR_HIGH_POWER_LOCATION', 'CAMERA',
             'RECORD_AUDIO', 'PHONE_CALL_MICROPHONE', 'PHONE_CALL_CAMERA', 'RECORD_AUDIO_HOTWORD', 'READ_CONTACTS',
             'READ_CALL_LOG', 'READ_SMS', 'SEND_SMS', 'READ_CALENDAR', 'READ_CLIPBOARD', 'BODY_SENSORS',
             'ACTIVITY_RECOGNITION', 'READ_MEDIA_IMAGES', 'READ_MEDIA_VIDEO', 'READ_MEDIA_AUDIO',
             'READ_EXTERNAL_STORAGE', 'ACCESS_MEDIA_LOCATION', 'GET_ACCOUNTS', 'PROJECT_MEDIA',
             'ACCESS_NOTIFICATIONS', 'GET_USAGE_STATS', 'BIND_ACCESSIBILITY_SERVICE', 'SYSTEM_ALERT_WINDOW',
             'REQUEST_INSTALL_PACKAGES', 'MANAGE_EXTERNAL_STORAGE', 'READ_PHONE_NUMBERS', 'READ_PHONE_STATE',
             'CALL_PHONE', 'READ_DEVICE_IDENTIFIERS', 'NEARBY_WIFI_DEVICES', 'BLUETOOTH_SCAN', 'BLUETOOTH_CONNECT'}
MODES = {'0': 'allowed', '1': 'ignored (denied)', '2': 'errored (denied)', '3': 'default', '4': 'foreground only'}
UID_STATE = {100: 'persistent', 200: 'top (on screen)', 300: 'foreground service (location)',
             400: 'foreground service', 500: 'foreground', 600: 'background', 700: 'cached'}
OP_FLAGS = [(1, 'self'), (2, 'trusted proxy'), (4, 'untrusted proxy'), (8, 'trusted proxied'),
            (16, 'untrusted proxied')]
APPOPS_COLUMNS = ['user', 'package', 'uid', 'op', 'sensitive', 'mode', 'last_access_utc', 'last_reject_utc',
                  'duration_s', 'uid_state', 'access_via', 'proxy_package', 'attribution_tag', 'source']
OPEVENT_COLUMNS = ['time_utc', 'duration_s', 'package', 'uid', 'user', 'op', 'sensitive', 'attribution_tag',
                   'uid_state', 'access_via', 'proxy_package', 'proxy_uid', 'source']


def _op(n):
    try:
        i = int(n)
    except (TypeError, ValueError):
        return n or ''
    return OPS[i] if 0 <= i < len(OPS) else 'op %d' % i


def _key(n):
    """appops 'st' key: Android 10 = uid state; Android 11+ = uid state << 31 | op flags."""
    try:
        k = int(n)
    except (TypeError, ValueError):
        return '', ''
    if k >= 1 << 31:
        st, fl = k >> 31, k & 0x7FFFFFFF
    else:
        st, fl = k, 0
    return UID_STATE.get(st, str(st)), _flags(fl, OP_FLAGS) if fl else ''


def _user(uid):
    try:
        return int(uid) // 100000
    except (TypeError, ValueError):
        return ''


def _dur(v, div=1000):
    try:
        n = int(v)
        return round(n / div, 3) if n > 0 else ''
    except (TypeError, ValueError):
        return ''


def app_ops(m, cache, log=print):
    rows = []
    for path, root, off, complete, _x in _files(m, cache, r'^/data/system/appops\.xml$'):
        if root.tag != 'app-ops':
            continue
        src = _src(path, complete)
        for u in root.findall('uid'):                      # per-uid modes (no package)
            for o in u.findall('op'):
                op = _op(o.get('n'))
                rows.append(dict(offset=off, user=_user(u.get('n')), package='', uid=u.get('n', ''), op=op,
                                 sensitive='yes' if op in SENSITIVE else '', mode=MODES.get(o.get('m'), o.get('m', '')),
                                 source=src + ' (uid mode)'))
        for p in root.findall('pkg'):
            pkg = p.get('n', '')
            for u in p.findall('uid'):
                uid = u.get('n', '')
                for o in u.findall('op'):
                    op = _op(o.get('n'))
                    base = dict(offset=off, user=_user(uid), package=pkg, uid=uid, op=op,
                                sensitive='yes' if op in SENSITIVE else '',
                                mode=MODES.get(o.get('m'), o.get('m', '')) if o.get('m') else 'not stored', source=src)
                    sts = o.findall('st')
                    if not sts:                            # Android 9 and older: times on the op itself
                        rows.append(dict(base, last_access_utc=_ms(o.get('t')), last_reject_utc=_ms(o.get('r')),
                                         duration_s=_dur(o.get('d')), proxy_package=o.get('pp', '')))
                        continue
                    for s in sts:
                        state, via = _key(s.get('n'))
                        rows.append(dict(base, last_access_utc=_ms(s.get('t')), last_reject_utc=_ms(s.get('r')),
                                         duration_s=_dur(s.get('d')), uid_state=state, access_via=via,
                                         proxy_package=s.get('pp', ''), attribution_tag=s.get('id', '')))
    log('    app ops: %d rows (%d with a last access time)' % (len(rows), sum(1 for r in rows if r.get('last_access_utc'))))
    return rows


def app_op_events(m, cache, log=print):
    rows = []
    for path, root, off, complete, _x in _files(m, cache, r'^/data/system/appops/discrete/\d+tl$'):
        if root.tag != 'h':
            continue
        src = _src(path, complete)
        for u in root.findall('u'):
            uid = u.get('ui', '')
            for p in u.findall('p'):
                for o in p.findall('o'):
                    op = _op(o.get('op'))
                    for a in o.findall('a'):
                        for e in a.findall('e'):
                            state = e.get('us')
                            try:
                                state = UID_STATE.get(int(state), state)
                            except (TypeError, ValueError):
                                pass
                            try:
                                via = _flags(int(e.get('f', 0)), OP_FLAGS)
                            except ValueError:
                                via = e.get('f', '')
                            rows.append(dict(offset=off, time_utc=_ms(e.get('nt')), duration_s=_dur(e.get('nd')),
                                             package=p.get('pn', ''), uid=uid, user=_user(uid), op=op,
                                             sensitive='yes' if op in SENSITIVE else '',
                                             attribution_tag=a.get('at', ''), uid_state=state or '', access_via=via,
                                             proxy_package=e.get('pp', ''), proxy_uid=e.get('pu', ''), source=src))
    rows.sort(key=lambda r: r['time_utc'])
    log('    app op events: %d' % len(rows))
    return rows


# ------------------------------------------------------------------ runtime permissions
PERM_FLAGS = [(1 << 0, 'user set'), (1 << 1, 'user fixed (do not ask again)'), (1 << 2, 'policy fixed'),
              (1 << 3, 'revoked compat'), (1 << 4, 'system fixed'), (1 << 5, 'granted by default'),
              (1 << 6, 'review required'), (1 << 7, 'revoke when requested'),
              (1 << 8, 'user sensitive when granted'), (1 << 9, 'user sensitive when denied'),
              (1 << 11, 'restriction installer exempt'), (1 << 12, 'restriction system exempt'),
              (1 << 13, 'restriction upgrade exempt'), (1 << 14, 'restriction applied'),
              (1 << 15, 'granted by role'), (1 << 16, 'one time'), (1 << 17, 'auto revoked (app unused)'),
              (1 << 19, 'selected location accuracy')]
PERMISSION_COLUMNS = ['user', 'package', 'permission', 'granted', 'decided_by', 'flags', 'source']
# AOSP runtime ("dangerous") permissions; other permissions are listed only when they carry a flag
DANGEROUS = set('android.permission.' + n for n in (
    'READ_CALENDAR WRITE_CALENDAR CAMERA READ_CONTACTS WRITE_CONTACTS GET_ACCOUNTS ACCESS_FINE_LOCATION '
    'ACCESS_COARSE_LOCATION ACCESS_BACKGROUND_LOCATION ACCESS_MEDIA_LOCATION RECORD_AUDIO READ_PHONE_STATE '
    'READ_PHONE_NUMBERS CALL_PHONE ANSWER_PHONE_CALLS READ_CALL_LOG WRITE_CALL_LOG ADD_VOICEMAIL USE_SIP '
    'PROCESS_OUTGOING_CALLS ACCEPT_HANDOVER BODY_SENSORS BODY_SENSORS_BACKGROUND ACTIVITY_RECOGNITION SEND_SMS '
    'RECEIVE_SMS READ_SMS RECEIVE_WAP_PUSH RECEIVE_MMS READ_CELL_BROADCASTS READ_EXTERNAL_STORAGE '
    'WRITE_EXTERNAL_STORAGE READ_MEDIA_AUDIO READ_MEDIA_VIDEO READ_MEDIA_IMAGES READ_MEDIA_VISUAL_USER_SELECTED '
    'BLUETOOTH_SCAN BLUETOOTH_CONNECT BLUETOOTH_ADVERTISE NEARBY_WIFI_DEVICES UWB_RANGING POST_NOTIFICATIONS'
).split())


def _decided(f, granted):
    if f & (1 << 17):
        return 'auto revoked (app unused)'
    if f & (1 << 16):
        return 'one time'
    if f & (1 << 2):
        return 'device policy'
    if f & (1 << 4):
        return 'system'
    if f & (1 << 15):
        return 'role'
    if f & 3:
        return 'user' + (' (do not ask again)' if f & 2 and not granted else '')
    if f & (1 << 5):
        return 'granted by default'
    return ''


def permissions(m, cache, log=print):
    rows = []
    pat = r'^/data/(?:system/users/(\d+)|misc_de/(\d+)/apexdata/com\.android\.permission)/runtime-permissions\.xml$'
    for path, root, off, complete, x in _files(m, cache, pat):
        if root.tag != 'runtime-permissions':
            continue
        user = x.group(1) or x.group(2)
        src = _src(path, complete)
        for p in root:
            if p.tag not in ('package', 'shared-user', 'pkg', 'shared-user'):
                continue
            name = p.get('name', '') + (' (shared user)' if p.tag == 'shared-user' else '')
            for q in p.iter('permission'):
                try:
                    f = int(q.get('flags', '0'), 16)
                except ValueError:
                    f = 0
                granted = q.get('granted', 'true') != 'false'
                if not f and q.get('name') not in DANGEROUS:
                    continue
                rows.append(dict(offset=off, user=int(user), package=name, permission=q.get('name', ''),
                                 granted='yes' if granted else 'no', decided_by=_decided(f, granted),
                                 flags=_flags(f, PERM_FLAGS), source=src))
    log('    runtime permissions: %d rows' % len(rows))
    return rows


# ------------------------------------------------------------------ Bluetooth
MAC = re.compile(r'^[0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5}$')
DEV_TYPE = {'1': 'classic (BR/EDR)', '2': 'low energy', '3': 'dual mode'}
BT_COLUMNS = ['kind', 'address', 'name', 'device_type', 'device_class', 'paired', 'timestamp_utc', 'manufacturer',
              'services', 'keys', 'other', 'in_files', 'source']
KEY_FIELD = re.compile(r'(?:Key|KEY|IRK|_IR$|_ER$|_DHK$|Salt)')     # link keys, LE keys and their key material


def _ini(text):
    sec, out = None, {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('[') and line.endswith(']'):
            sec = line[1:-1]
            out.setdefault(sec, {})
        elif '=' in line and sec is not None:
            k, _s, v = line.partition('=')
            out[sec][k.strip()] = v.strip()
    return out


def bluetooth(m, cache, log=print):
    found = {}                                             # address -> (row, files)
    # bt_config.conf before its backup bt_config.bak, so a device in both keeps the current file's values
    for path in sorted(cache, key=lambda p: (p.endswith('.bak'), p)):
        if not re.search(r'^/data/misc/bluedroid/bt_config\.(conf|bak)$', path):
            continue
        size, pages = cache[path]
        if not pages:
            continue
        data = page_cache.file_bytes(m, size, pages)
        text = data.split(b'\0', 1)[0].decode('utf-8', 'replace')
        src = _src(path, _complete(size, pages))
        sections = list(_ini(text).items())
        if b'\0' in data:                                  # read up to a page missing from RAM: the last section is cut
            sections = sections[:-1]
        for sec, kv in sections:
            if sec == 'Adapter':
                kind, addr = 'this phone (adapter)', kv.get('Address', '')
            elif MAC.match(sec):
                kind, addr = 'device', sec
            else:
                continue
            paired = any(k in kv for k in ('LinkKey', 'LE_KEY_PENC', 'LE_KEY_PID', 'LE_KEY_LENC'))
            ts = kv.get('Timestamp', '')
            keys = {k: v for k, v in kv.items() if KEY_FIELD.search(k)}
            other = {k: v for k, v in kv.items() if k not in keys and k not in (
                'Name', 'DevType', 'DevClass', 'Timestamp', 'Manufacturer', 'Service', 'Address')}
            row = dict(offset=pages.get(0, 0), kind=kind, address=addr, name=kv.get('Name', ''),
                       device_type=DEV_TYPE.get(kv.get('DevType'), kv.get('DevType', '')),
                       device_class=kv.get('DevClass', ''), paired='yes' if paired else ('' if kind != 'device' else 'no'),
                       timestamp_utc=_ms(int(ts) * 1000) if ts.isdigit() else '',
                       manufacturer=kv.get('Manufacturer', ''), services=kv.get('Service', '')[:1000],
                       keys='; '.join('%s=%s' % i for i in sorted(keys.items())),
                       other='; '.join('%s=%s' % i for i in sorted(other.items()))[:2000], source=src)
            key = (kind, addr)
            same = {k: v for k, v in row.items() if k not in ('offset', 'source')}
            if key in found and same == {k: v for k, v in found[key][0].items() if k not in ('offset', 'source')}:
                found[key][1].append(path.rsplit('/', 1)[-1])     # the same values in both files
            elif key in found:                                     # the backup holds another version: a row of its own
                found[(kind, addr, path)] = (row, [path.rsplit('/', 1)[-1]])
            else:
                found[key] = (row, [path.rsplit('/', 1)[-1]])
    rows = []
    for row, files in found.values():
        row['in_files'] = ', '.join(files)
        rows.append(row)
    log('    Bluetooth: %d devices, adapter %s' % (sum(1 for r in rows if r['kind'] == 'device'),
                                                   'found' if any(r['kind'] != 'device' for r in rows) else 'not found'))
    return rows


# ------------------------------------------------------------------ settings
SETTING_COLUMNS = ['user', 'namespace', 'name', 'value', 'value_as_time_utc', 'set_by_package', 'default_value',
                   'changed_from_default', 'id', 'note', 'source']
NOTES = {
    'device_name': 'device name', 'bluetooth_name': 'Bluetooth name', 'bluetooth_address': 'Bluetooth address',
    'android_id': 'Android ID', 'enabled_accessibility_services': 'accessibility services',
    'accessibility_enabled': 'accessibility', 'enabled_notification_listeners': 'notification access',
    'default_input_method': 'keyboard in use', 'enabled_input_methods': 'enabled keyboards',
    'sms_default_application': 'default SMS app', 'dialer_default_application': 'default phone app',
    'location_mode': 'location mode', 'location_providers_allowed': 'location providers',
    'install_non_market_apps': 'installing from unknown sources', 'adb_enabled': 'USB debugging',
    'development_settings_enabled': 'developer options', 'airplane_mode_on': 'airplane mode',
    'bluetooth_on': 'Bluetooth', 'wifi_on': 'Wi-Fi', 'mobile_data': 'mobile data',
    'screen_off_timeout': 'screen timeout (ms)', 'lock_screen_owner_info': 'lock screen message',
    'lock_screen_owner_info_enabled': 'showing the lock screen message', 'time_zone': 'time zone',
    'auto_time': 'automatic time', 'auto_time_zone': 'automatic time zone', 'skip_first_use_hints': '',
    'user_setup_complete': 'setup completion', 'device_provisioned': 'device provisioned',
    'boot_count': 'boot count', 'next_alarm_formatted': 'next alarm', 'voice_interaction_service': 'assistant',
    'assistant': 'assistant', 'mock_location': 'mock locations', 'stay_on_while_plugged_in': '',
    'package_verifier_enable': 'app verification', 'verifier_verify_adb_installs': '',
    'wifi_networks_available_notification_on': '', 'data_roaming': 'data roaming',
    'install_non_market_apps_by_user': '', 'lockscreen.disabled': 'disabling the lock screen',
    'screensaver_enabled': '', 'location_changer': '', 'zen_mode': 'Do Not Disturb',
    'selected_spell_checker': '', 'default_sms_app': 'default SMS app',
}


def settings(m, cache, log=print):
    rows = []
    for path, root, off, complete, x in _files(m, cache, r'^/data/system/users/(\d+)/settings_(\w+)\.xml$'):
        if root.tag != 'settings':
            continue
        user, ns = int(x.group(1)), x.group(2)
        src = _src(path, complete)
        for s in root.iter('setting'):
            a = s.attrib
            v, d = a.get('value'), a.get('defaultValue')
            name = a.get('name', '')
            rows.append(dict(offset=off, user=user, namespace=ns, name=name, value=v if v is not None else '',
                             value_as_time_utc=prefs_xml._as_time(v) if v and v.isdigit() else '',  # pylint: disable=protected-access
                             set_by_package=a.get('package', ''), default_value=d if d is not None else '',
                             changed_from_default='yes' if d is not None and v != d else '',
                             id=a.get('id', ''), note=NOTES.get(name, ''), source=src))
    log('    settings: %d values' % len(rows))
    return rows


# ------------------------------------------------------------------ scheduled jobs
JOB_COLUMNS = ['user', 'package', 'source_package', 'uid', 'job_id', 'service', 'tag', 'schedule', 'constraints',
               'last_successful_run_utc', 'last_failed_run_utc', 'priority', 'extras', 'source']


def _period(a):  # pylint: disable=unused-argument
    def s(v):
        try:
            n = int(v) / 1000
        except (TypeError, ValueError):
            return ''
        return '%dd' % (n // 86400) if n >= 86400 and n % 86400 == 0 else (
            '%dh' % (n // 3600) if n >= 3600 and n % 3600 == 0 else ('%dm' % (n // 60) if n >= 60 and n % 60 == 0
                                                                     else '%gs' % n))
    return s


def jobs(m, cache, log=print):
    rows = []
    for path, root, off, complete, _x in _files(m, cache, r'^/data/system/job/jobs\.xml$'):
        if root.tag != 'job-info':
            continue
        src = _src(path, complete)
        for j in root.findall('job'):
            a = j.attrib
            s = _period(a)
            per, one = j.find('periodic'), j.find('one-off')
            if per is not None:
                sched = 'every %s' % s(per.get('period')) + (' (flex %s)' % s(per.get('flex')) if per.get('flex') else '')
            elif one is not None:
                sched = 'one-off'
            else:
                sched = ''
            c = j.find('constraints')
            cons = ', '.join('%s=%s' % (k, v) if v not in ('true', '') else k
                             for k, v in sorted(c.attrib.items())) if c is not None else ''
            ex = j.find('extras')
            extras = '; '.join('%s=%s' % (e.get('name'), e.get('value') if e.get('value') is not None else (e.text or ''))
                               for e in ex.iter() if e.get('name')) if ex is not None else ''
            rows.append(dict(offset=off, user=a.get('sourceUserId', ''), package=a.get('package', ''),
                             source_package=a.get('sourcePackageName', ''), uid=a.get('uid', ''),
                             job_id=a.get('jobid', ''), service=a.get('class', ''), tag=a.get('sourceTag', ''),
                             schedule=sched, constraints=cons,
                             last_successful_run_utc=_ms(a.get('lastSuccessfulRunTime')),
                             last_failed_run_utc=_ms(a.get('lastFailedRunTime')), priority=a.get('priority', ''),
                             extras=extras[:2000], source=src))
    log('    scheduled jobs: %d' % len(rows))
    return rows


# ------------------------------------------------------------------ device admins / owners
ADMIN_POLICIES = [(1 << 0, 'limit password'), (1 << 1, 'watch login'), (1 << 2, 'reset password'),
                  (1 << 3, 'force lock'), (1 << 4, 'wipe data'), (1 << 5, 'set global proxy'),
                  (1 << 6, 'expire password'), (1 << 7, 'encrypted storage'), (1 << 8, 'disable camera'),
                  (1 << 9, 'disable keyguard features')]
ADMIN_COLUMNS = ['user', 'kind', 'package', 'component', 'policies', 'settings', 'source']


def device_admins(m, cache, log=print):
    rows = []
    pat = r'^/data/system(?:/users/(\d+))?/(device_policies|device_owner_2|device_owner|profile_owner)\.xml$'
    for path, root, off, complete, x in _files(m, cache, pat):
        user = int(x.group(1)) if x.group(1) else 0
        src = _src(path, complete)
        if x.group(2) == 'device_policies':
            top = {k: v for k, v in root.attrib.items()}
            for e in root:
                if e.tag == 'admin':
                    comp = e.get('name', '')
                    pol = e.find('policies')
                    try:
                        pflags = _flags(int(pol.get('flags')), ADMIN_POLICIES) if pol is not None else ''
                    except (TypeError, ValueError):
                        pflags = pol.get('flags', '') if pol is not None else ''
                    sets = ['%s=%s' % (c.tag, c.get('value')) for c in e if c.tag != 'policies' and c.get('value') is not None]
                    rows.append(dict(offset=off, user=user, kind='device admin', package=comp.split('/')[0],
                                     component=comp, policies=pflags, settings='; '.join(sets)[:3000], source=src))
                elif e.get('value') is not None:
                    top[e.tag] = e.get('value')
            if top:
                rows.append(dict(offset=off, user=user, kind='device policy settings', package='', component='',
                                 policies='', settings='; '.join('%s=%s' % i for i in sorted(top.items()))[:3000],
                                 source=src))
        else:
            for e in root.iter():
                if e.tag in ('device-owner', 'profile-owner'):
                    rows.append(dict(offset=off, user=int(e.get('userId', user)) if (e.get('userId') or '').isdigit() else user,
                                     kind=e.tag.replace('-', ' '), package=e.get('package', ''),
                                     component=e.get('component', ''),
                                     policies='', settings='; '.join('%s=%s' % i for i in sorted(e.attrib.items())
                                                                    if i[0] not in ('package', 'component')),
                                     source=src))
    log('    device admins: %d rows' % len(rows))
    return rows


# ------------------------------------------------------------------ Wi-Fi config store
KEY_MGMT = {0: 'NONE', 1: 'WPA_PSK', 2: 'WPA_EAP', 3: 'IEEE8021X', 4: 'WPA2_PSK', 5: 'OSEN', 6: 'FT_PSK',
            7: 'FT_EAP', 8: 'SAE', 9: 'OWE', 10: 'SUITE_B_192', 11: 'WPA_PSK_SHA256', 12: 'WPA_EAP_SHA256',
            13: 'WAPI_PSK', 14: 'WAPI_CERT', 15: 'FILS_SHA256', 16: 'FILS_SHA384', 17: 'DPP'}
WIFI_COLUMNS = ['kind', 'ssid', 'security', 'password', 'hidden', 'created_by', 'last_updated_by',
                'has_ever_connected', 'status', 'disable_reason', 'ip_assignment', 'proxy', 'randomized_mac',
                'other', 'source']


def _vals(e):
    """{name: value} of the typed children of a WifiConfigStore element."""
    out = {}
    for c in e:
        n = c.get('name')
        if not n:
            continue
        if c.tag == 'null':
            out[n] = ''
        elif c.get('value') is not None:
            out[n] = c.get('value')
        else:
            out[n] = (c.text or '').strip()
    return out


def _bits(hexstr):
    try:
        n = int.from_bytes(bytes.fromhex(hexstr), 'little')
    except ValueError:
        return hexstr
    return ', '.join(KEY_MGMT.get(i, str(i)) for i in range(n.bit_length()) if n >> i & 1)


def _unq(s):
    return s[1:-1] if len(s) >= 2 and s[0] == s[-1] == '"' else s


def wifi(m, cache, log=print):
    rows = []
    for path, root, off, complete, _x in _files(m, cache, r'/(WifiConfigStore\w*)\.xml$'):
        if root.tag != 'WifiConfigStoreData':
            continue
        src = _src(path, complete)
        for n in root.iter('Network'):
            w = n.find('WifiConfiguration')
            if w is None:
                continue
            c = _vals(w)
            st = _vals(n.find('NetworkStatus')) if n.find('NetworkStatus') is not None else {}
            ip = _vals(n.find('IpConfiguration')) if n.find('IpConfiguration') is not None else {}
            known = ('ConfigKey', 'SSID', 'PreSharedKey', 'HiddenSSID', 'CreatorName', 'CreatorUid',
                     'LastUpdateName', 'LastUpdateUid', 'AllowedKeyMgmt', 'RandomizedMacAddress', 'WEPKeys')
            other = {k: v for k, v in c.items() if k not in known and v not in ('', 'false', '0')
                     and not k.startswith(('Allowed', 'WEP'))}
            rows.append(dict(offset=off, kind='saved network', ssid=_unq(c.get('SSID', '')),
                             security=_bits(c.get('AllowedKeyMgmt', '')), password=_unq(c.get('PreSharedKey', '')),
                             hidden='yes' if c.get('HiddenSSID') == 'true' else '',
                             created_by='%s (uid %s)' % (c.get('CreatorName', ''), c.get('CreatorUid', ''))
                             if c.get('CreatorName') or c.get('CreatorUid') else '',
                             last_updated_by='%s (uid %s)' % (c.get('LastUpdateName', ''), c.get('LastUpdateUid', ''))
                             if c.get('LastUpdateName') or c.get('LastUpdateUid') else '',
                             has_ever_connected=st.get('HasEverConnected', ''), status=st.get('SelectionStatus', ''),
                             disable_reason=st.get('DisableReason', ''), ip_assignment=ip.get('IpAssignment', ''),
                             proxy=ip.get('ProxySettings', ''), randomized_mac=c.get('RandomizedMacAddress', ''),
                             other='; '.join('%s=%s' % i for i in sorted(other.items()))[:2000], source=src))
        for ap in root.iter('SoftAp'):
            c = _vals(ap)
            rows.append(dict(offset=off, kind='hotspot (this phone)', ssid=_unq(c.get('WifiSsid') or c.get('SSID', '')),
                             security={'0': 'open', '1': 'WPA2_PSK', '2': 'WPA3_SAE_TRANSITION', '3': 'WPA3_SAE'}.get(
                                 c.get('SecurityType'), c.get('SecurityType', '')),
                             password=c.get('Passphrase', ''), hidden='yes' if c.get('HiddenSSID') == 'true' else '',
                             other='; '.join('%s=%s' % i for i in sorted(c.items())
                                             if i[0] not in ('WifiSsid', 'SSID', 'Passphrase', 'SecurityType', 'HiddenSSID')
                                             and i[1] not in ('', 'false', '0', '-1'))[:2000], source=src))
        for pv in root.iter('Provider'):
            c = _vals(pv)
            hs = pv.find('.//HomeSP')
            h = _vals(hs) if hs is not None else {}
            rows.append(dict(offset=off, kind='Passpoint provider', ssid=h.get('FriendlyName', ''),
                             created_by='%s (uid %s)' % (c.get('PackageName', ''), c.get('CreatorUID', '')),
                             has_ever_connected=c.get('HasEverConnected', ''),
                             other='FQDN=%s' % h.get('FQDN', '') if h.get('FQDN') else '', source=src))
        for s in root.iter('Settings'):
            c = {d.get('name'): d.get('value') if d.get('value') is not None else (d.text or '').strip()
                 for d in s.iter() if d.get('name') and len(d) == 0}
            if c:
                rows.append(dict(offset=off, kind='Wi-Fi settings',
                                 other='; '.join('%s=%s' % i for i in sorted(c.items()))[:2000], source=src))
    log('    Wi-Fi config store: %d rows' % len(rows))
    return rows
