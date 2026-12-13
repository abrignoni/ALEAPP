"""Notification settings, from /data/system/notification_policy.xml cached in RAM.

The notification manager keeps one file for the whole device (text XML up to Android 11, binary XML
from Android 12). It holds:
    <ranking>  one <package> per app the notification manager knows, with its channels
               (<channel>, Android 8+) and channel groups; a deleted channel is kept with
               deleted="true" (and del_time, Android 13+)
    <zen>      Do Not Disturb: what is allowed through, and the automatic rules (schedules, events)
    <enabled_listeners>, <enabled_assistants>, <dnd_apps>
               apps given notification access (can read every notification), the notification
               assistant, and apps given Do Not Disturb access; 'defaults' lists the device's
               default grants; user_set_services (Android 12+) lists entries whose access was set
               (on or off) after setup - kept here as 'not approved now' rows when access is off
    <snoozed-notifications>   notifications the user snoozed, with the time they come back
Two tables: one row per app channel, and one row per access grant, rule or delegate.
"""
import datetime

from . import prefs_xml

PATHS = ('/data/system/notification_policy.xml',)
CHANNEL_COLUMNS = ['user', 'package', 'uid', 'channel_id', 'channel_name', 'description', 'channel_group',
                   'importance', 'importance_set_by_app', 'blocked', 'user_changed', 'deleted', 'deleted_utc',
                   'sound', 'vibration', 'lights', 'show_badge', 'source']
ACCESS_COLUMNS = ['user', 'setting', 'app', 'component', 'enabled', 'device_default', 'detail', 'time_utc',
                  'source']
IMPORTANCE = {'-1000': 'unspecified', '0': 'none (blocked)', '1': 'min', '2': 'low', '3': 'default', '4': 'high',
              '5': 'max'}
# NotificationChannel.USER_LOCKED_*: fields the user changed in Settings
LOCKED = [(0x1, 'priority'), (0x2, 'lock screen visibility'), (0x4, 'importance'), (0x8, 'lights'),
          (0x10, 'vibration'), (0x20, 'sound'), (0x80, 'badge'), (0x100, 'bubbles')]
# the mask of the app itself is another one (AOSP android-13.0.0_r1 PreferencesHelper.LockableAppFields)
APP_LOCKED = ((0x1, 'importance'), (0x2, 'bubbles'))
ZEN = {'0': 'off', '1': 'priority only', '2': 'total silence', '3': 'alarms only'}
LISTS = {'enabled_listeners': 'Notification access (can read all notifications)',
         'enabled_assistants': 'Notification assistant',
         'dnd_apps': 'Do Not Disturb access'}


def _ms(v):
    try:
        n = int(v)
        return datetime.datetime.fromtimestamp(n / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S') \
            if n > 0 else ''
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _imp(v):
    return IMPORTANCE.get(v, v or '')


def _locked(v, bits=tuple(LOCKED)):
    try:
        n = int(v or 0)
    except ValueError:
        return v
    names = [s for bit, s in bits if n & bit]
    rest = n & ~sum(bit for bit, _s in bits)
    return ', '.join(names + (['other (0x%x)' % rest] if rest else []))


def _yes(v):
    return 'yes' if v == 'true' else ('no' if v == 'false' else '')


def _user_of(uid):
    try:
        return int(uid) // 100000
    except (TypeError, ValueError):
        return ''


def _load(m, cache, log):  # pylint: disable=unused-argument
    for path in PATHS:
        if path not in cache:
            continue
        size, pages = cache[path]
        if 0 not in pages:
            continue
        root = prefs_xml.parse_cached(m, size, pages)
        if root is not None and root.tag == 'notification-policy':
            complete = len(pages) == (size + 4095) // 4096
            return root, path, pages[0], complete
    return None, None, 0, False


def channels(m, cache, log=print):
    root, path, off, complete = _load(m, cache, log)
    rows = []
    if root is None:
        log('    notification channels: notification_policy.xml not in RAM')
        return rows
    src = path + ('' if complete else ' (pages missing)')
    for p in root.iter('package'):
        a = p.attrib
        uid, user = a.get('uid', ''), _user_of(a.get('uid'))
        app_blocked = a.get('importance') == '0'
        groups = {g.get('id'): g for g in p.iter('channelGroup')}
        chans = list(p.iter('channel'))
        base = dict(offset=off, user=user, package=a.get('name', ''), uid=uid, source=src)
        if not chans:
            rows.append(dict(base, channel_id='', channel_name='(no channels)',
                             importance=_imp(a.get('importance')), blocked='yes' if app_blocked else '',
                             user_changed=_locked(a.get('app_user_locked_fields'), APP_LOCKED), show_badge=_yes(a.get('show_badge'))))
            continue
        for c in chans:
            ca = c.attrib
            g = groups.get(ca.get('group'))
            blocked = app_blocked or ca.get('importance') == '0' or (g is not None and g.get('blocked') == 'true')
            vib = 'yes' if ca.get('vibration_enabled') == 'true' else ''
            if ca.get('vibration'):
                vib = 'pattern ' + ca['vibration']
            rows.append(dict(base, channel_id=ca.get('id', ''), channel_name=ca.get('name', ''),
                             description=ca.get('desc', ''),
                             channel_group=(g.get('name') or g.get('id')) if g is not None else ca.get('group', ''),
                             importance=_imp(ca.get('importance')), importance_set_by_app=_imp(ca.get('orig_imp')),
                             blocked='yes' if blocked else '', user_changed=_locked(ca.get('locked')),
                             deleted='yes' if ca.get('deleted') == 'true' else '', deleted_utc=_ms(ca.get('del_time')),
                             sound=ca.get('sound', ''), vibration=vib,
                             lights=('yes, color %s' % ca['light_color'] if ca.get('light_color') else 'yes')
                             if ca.get('lights') == 'true' else '',
                             show_badge=_yes(ca.get('show_badge'))))
    log('    notification channels: %d apps, %d rows (%d deleted, %d blocked)'
        % (sum(1 for _ in root.iter('package')), len(rows), sum(1 for r in rows if r.get('deleted')),
           sum(1 for r in rows if r.get('blocked'))))
    return rows


def access(m, cache, log=print):
    root, path, off, complete = _load(m, cache, log)
    rows = []
    if root is None:
        return rows
    src = path + ('' if complete else ' (pages missing)')

    def add(**kw):
        rows.append(dict(dict(offset=off, source=src), **kw))

    for tag, setting in LISTS.items():
        for lst in root.iter(tag):
            defaults = set(filter(None, (lst.get('defaults') or '').split(':')))
            approved, changed = {}, {}                       # user -> {item: list}, user -> set
            for sl in lst.iter('service_listing'):
                u = sl.get('user', '')
                which = 'primary' if sl.get('primary', 'true') == 'true' else 'secondary'
                for item in filter(None, (sl.get('approved') or '').split(':')):
                    approved.setdefault(u, {}).setdefault(item, []).append(which)
                changed.setdefault(u, set()).update(
                    filter(None, (sl.get('user_set_services') or sl.get('user_set') or '').split(':')))
            for u in sorted(set(approved) | set(changed)):
                for item, lists in approved.get(u, {}).items():
                    app, _s, comp = item.partition('/')
                    add(user=u, setting=setting, app=app, component=comp, enabled='yes',
                        device_default='yes' if item in defaults else '',
                        detail='approval list: %s' % ', '.join(lists))
                for item in sorted(changed.get(u, set()) - set(approved.get(u, {}))):
                    app, _s, comp = item.partition('/')
                    add(user=u, setting=setting, app=app, component=comp, enabled='no',
                        device_default='yes' if item in defaults else '',
                        detail='in user_set_services but not approved now (access was turned off, '
                               'or the app was removed)')
    for zen in root.iter('zen'):
        user = zen.get('user', '')
        al = zen.find('allow')
        if al is not None:
            add(user=user, setting='Do Not Disturb: allowed through', enabled='',
                detail=', '.join('%s=%s' % kv for kv in sorted(al.attrib.items())))
        for tag in ('manual', 'automatic'):
            for r in zen.iter(tag):
                a = r.attrib
                comp = a.get('component') or a.get('configActivity', '')
                rest = {k: v for k, v in a.items() if k not in ('ruleId', 'enabled', 'name', 'zen', 'pkg', 'component',
                                                                 'configActivity', 'creationTime', 'conditionId')}
                add(user=user, setting='Do Not Disturb rule' if tag == 'automatic' else 'Do Not Disturb (turned on manually)',
                    app=a.get('pkg') or comp.split('/')[0], component=comp,
                    enabled='yes' if tag == 'manual' else _yes(a.get('enabled')),
                    detail='; '.join(filter(None, ['name: %s' % a['name'] if a.get('name') else '',
                                                   'id: %s' % a['ruleId'] if a.get('ruleId') else '',
                                                   'mode: %s' % ZEN.get(a.get('zen'), a.get('zen')) if a.get('zen') else '',
                                                   'condition: %s' % a['conditionId'] if a.get('conditionId') else '',
                                                   ', '.join('%s=%s' % kv for kv in sorted(rest.items()))])),
                    time_utc=_ms(a.get('creationTime')))
    for sn in root.iter('snoozed-notifications'):
        for n in sn:
            a = n.attrib
            key = a.get('key', '')
            add(user=a.get('user-id', ''), setting='Snoozed notification',
                app=a.get('pkg') or (key.split('|')[1] if key.count('|') >= 2 else ''), detail='key: %s' % key if key else n.tag,
                time_utc=_ms(a.get('time')), enabled='',
                component='snoozed until' if n.tag == 'notification' and a.get('time') else '')
    for p in root.iter('package'):
        for d in p.iter('delegate'):
            add(user=_user_of(p.get('uid')), setting='Notification delegate', app=p.get('name', ''),
                component='', enabled='no' if d.get('enabled') == 'false' else 'yes',
                detail='%s may post notifications for this app (uid %s)' % (d.get('name', ''), d.get('uid', '')))
    log('    notification access: %d rows' % len(rows))
    return rows
