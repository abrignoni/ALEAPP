"""Artifact parsers for Android databases recovered from RAM.

Each artifact is declared once: which table names it comes from, which columns must be present
(so a look-alike table is not mistaken for it), and how each output field is derived.
Input is the output of schema_match.label_rows(); nothing is read from the dump here.
"""
import datetime, json, zlib

from . import pbuf
from .system_state import OPS as APPOP_NAMES

from .notes_records import _text as _blob_text

UTC = datetime.timezone.utc


def _iso(seconds):
    try:
        t = datetime.datetime.fromtimestamp(seconds, UTC)
        return t.strftime('%Y-%m-%d %H:%M:%S') + ('.%03d' % (t.microsecond // 1000) if t.microsecond >= 1000 else '')
    except (OverflowError, OSError, ValueError):
        return None


def ms(v):      return _iso(v / 1000) if isinstance(v, (int, float)) and v > 0 else None
def sec(v):     return _iso(v) if isinstance(v, (int, float)) and v > 0 else None
def webkit(v):  return _iso((v - 11644473600000000) / 1e6) if isinstance(v, (int, float)) and v > 0 else None


def coded(table):
    return lambda v: table.get(v, v) if v is not None else None


CALL_TYPES = {1: 'incoming', 2: 'outgoing', 3: 'missed', 4: 'voicemail', 5: 'rejected', 6: 'blocked',
              7: 'answered externally'}
CALL_TYPES_AS_MSG = {1: 'received', 2: 'sent'}
SMS_TYPES = {1: 'received', 2: 'sent', 3: 'draft', 4: 'outbox', 5: 'failed', 6: 'queued'}
FROM_ME = {0: 'received', 1: 'sent'}

# field spec: (output name, source column or tuple of alternatives, converter or None)

# Android UsageEvents.Event codes (AOSP); Samsung Digital Wellbeing stores the same codes
USAGE_EVENTS = {1: 'activity resumed', 2: 'activity paused', 5: 'configuration change', 7: 'user interaction',
                8: 'shortcut invoked', 10: 'notification seen', 11: 'standby bucket changed',
                12: 'notification interruption', 15: 'screen on (interactive)', 16: 'screen off (non-interactive)',
                17: 'keyguard (lock screen) shown', 18: 'keyguard (lock screen) hidden',
                19: 'foreground service start', 20: 'foreground service stop', 23: 'activity stopped',
                24: 'activity destroyed', 26: 'device shutdown', 27: 'device startup', 28: 'user unlocked',
                29: 'user stopped', 31: 'app component used'}


def usage_event(v):
    return '%s (%s)' % (USAGE_EVENTS[v], v) if v in USAGE_EVENTS else v


def wifi_ssid(v):
    """WifiConfiguration key: '"SSID"SECURITY'. Returns the SSID."""
    if isinstance(v, str) and v.startswith('"') and v.count('"') >= 2:
        return v[1:v.rindex('"')]
    return v


def wifi_security(v):
    if isinstance(v, str) and v.startswith('"') and v.count('"') >= 2:
        return v[v.rindex('"') + 1:]
    return None

NOTIFICATION_EVENTS = {1: 'posted', 2: 'clicked', 3: 'removed', 4: 'dismissed'}


DOWNLOAD_STATES = {0: 'in progress', 1: 'complete', 2: 'cancelled', 3: 'bug 140687', 4: 'interrupted'}
CHROMIUM_CORE = {0: 'link', 1: 'typed', 2: 'auto bookmark', 3: 'auto subframe', 4: 'manual subframe',
                 5: 'generated', 6: 'auto toplevel', 7: 'form submit', 8: 'reload', 9: 'keyword',
                 10: 'keyword generated'}


def chromium_transition(v):
    """Chromium page transition: core type (low byte) and qualifiers."""
    if not isinstance(v, int):
        return v
    out = [CHROMIUM_CORE.get(v & 0xff, str(v & 0xff))]
    for bit, name in ((0x00800000, 'blocked'), (0x01000000, 'forward/back'), (0x02000000, 'from address bar'),
                      (0x04000000, 'home page'), (0x08000000, 'from API'), (0x10000000, 'chain start'),
                      (0x20000000, 'chain end'), (0x40000000, 'client redirect'), (0x80000000, 'server redirect')):
        if v & bit:
            out.append(name)
    return ', '.join(out)


def _text(v):
    """Text stored as TEXT or as a BLOB of text (Samsung Notes keeps note text in BLOB columns)."""
    v = _raw(v) or v
    if isinstance(v, (bytes, bytearray)):
        return _blob_text(bytes(v))
    if isinstance(v, str) and v.startswith('<blob '):
        return None
    return v


# Android DownloadManager (downloads.db) status codes (Downloads.Impl.STATUS_*)
DM_STATUS = {190: 'pending', 192: 'running', 193: 'paused by app', 194: 'waiting to retry', 195: 'waiting for network',
             196: 'queued for Wi-Fi', 198: 'insufficient space', 199: 'device not found', 200: 'success',
             400: 'bad request', 406: 'not acceptable', 411: 'length required', 412: 'precondition failed',
             488: 'file already exists', 489: 'cannot resume', 490: 'cancelled', 491: 'unknown error',
             492: 'file error', 493: 'unhandled redirect', 494: 'unhandled HTTP code', 495: 'HTTP data error',
             496: 'HTTP exception', 497: 'too many redirects', 498: 'insufficient space', 499: 'device not found'}
# lock screen quality (DevicePolicyManager.PASSWORD_QUALITY_*), stored as lockscreen.password_type
LOCK_QUALITY = {0: 'none / swipe', 0x8000: 'weak biometric', 0x10000: 'pattern', 0x20000: 'PIN',
                0x30000: 'PIN (complex)', 0x40000: 'password (letters)', 0x50000: 'password (letters and digits)',
                0x60000: 'password (complex)', 0x80000: 'managed'}
LOCK_NOTES = {'lockscreen.password_type': 'lock type', 'lockscreen.password_type_alternate': 'backup lock type',
              'lockscreen.disabled': 'disabling the lock screen', 'lock_pattern_autolock': 'pattern lock',
              'lock_pattern_visible_pattern': 'making the pattern visible', 'lockscreen.lockoutattemptdeadline':
              'locked out until (ms)', 'lockscreen.password_salt': 'salt of the old password hash',
              'lockscreen.passwordhistory': 'hashes of earlier passwords', 'sp-handle': 'synthetic password handle',
              'lockscreen.profilechallenge': 'separate work profile lock', 'migrated': '',
              'lockscreen.power_button_instantly_locks': 'power button locking the phone',
              'lock_screen_owner_info': 'lock screen message', 'lock_screen_owner_info_enabled': 'showing the lock screen message',
              'lockscreen.options': '', 'lockscreen.enabledtrustagents': 'trust agents (Smart Lock)',
              'lock_screen_lock_after_timeout': 'lock after screen off (ms)'}
GMAIL_LABELS = {'^i': 'inbox', '^f': 'sent', '^r': 'draft', '^s': 'spam', '^k': 'trash', '^t': 'starred',
                '^io_im': 'important', '^u': 'unread', '^b': 'chat', '^all': 'all mail', '^smartlabel_promo': 'promotions',
                '^smartlabel_social': 'social', '^smartlabel_notification': 'updates', '^smartlabel_group': 'forums',
                '^smartlabel_personal': 'primary', '^sq_ig_i_personal': 'primary', '^p_mtunsub': '', '^unsub': ''}


def _raw(v):
    return getattr(v, 'raw', None)


def _from_db(source, pattern):
    """False when the row's source names a database file that is not the artifact's own (pattern matches
    the file name); True when it is, or when the file is not known (a loose page, or a file whose name was not
    in RAM: values decide)."""
    path = _db(source)
    if not isinstance(path, str) or not path.startswith('/') or '<inode' in path:
        return True
    name = _re.sub(r'(-wal|-journal|-shm)$', '', path.rsplit('/', 1)[-1])
    return _re.fullmatch(pattern, name) is not None


def _may_be_same_db(a, b):
    """False when two rows come from two known databases: the same row in two users' databases is two rows."""
    a, b = _known_db(a), _known_db(b)
    return a is None or b is None or a == b


def _db(source):
    """Database path of a row's source ('rebuilt file <path>', 'carved SQLite page of <path>', 'carved WAL frame of <path>' or
    'record carved ... layout of <path> ...'). A database's -wal or -journal file counts as the database itself, so
    rows read from its log join with rows read from the database. /data/user/0 is another name of /data/data, so a
    file seen under both names is one database."""
    if not isinstance(source, str):
        return source
    path = source
    if source.startswith('rebuilt file '):
        path = source[len('rebuilt file '):]
    else:
        x = _re.match(r'carved (?:SQLite page|WAL frame)(?: \([^)]*\))? of (.+)$', source)
        if x:
            path = x.group(1)
        else:
            i = source.find('layout of ')
            if i >= 0:
                rest = source[i + len('layout of '):]
                several = _re.match(r'(\d+) databases: ', rest)
                if several:                  # which database is not known: a label that names no file, one per set
                    return 'database not known (layout shared by %s databases, %08x)' % (
                        several.group(1), zlib.crc32(rest.encode('utf-8', 'replace')))
                path = rest.split(')', 1)[0].split(', ', 1)[0].strip()
    if not path.startswith('/'):
        return path
    return _re.sub(r'^/data/user/0/', '/data/data/', _re.sub(r'-(wal|journal)$', '', path))


_GM_CACHE = {}


def _gmail(v):
    """Gmail (bigTopDataDB) items.item_summary_proto: thread {1 id, 2 subject, 3 snippet, 4 ms}, then per message
    field 2 {1 id, 2 from {2 address, 3 name}, 3 ms, 4 labels, 8 Message-ID}."""
    b = _raw(v)
    if not b:
        return None
    if b in _GM_CACHE:
        return _GM_CACHE[b]
    try:
        tree = pbuf.decode(b)
    except ValueError:
        _GM_CACHE[b] = None
        return None
    one = lambda t, n: next((x for k, x in t if k == n), None) if isinstance(t, list) else None
    th = one(tree, 1)
    msgs = [x for k, x in tree if k == 2 and isinstance(x, list)]
    senders, labels, ids = [], [], []
    for mm in msgs:
        f = one(mm, 2)
        if isinstance(f, list):
            addr, name = one(f, 2), one(f, 3)
            who = ('%s <%s>' % (name, addr) if name and addr else addr or name)
            if who and who not in senders:
                senders.append(str(who))
        for k, x in mm:
            if k == 4 and isinstance(x, str):
                lab = GMAIL_LABELS.get(x, x if not x.startswith('^') else None)
                if lab and lab not in labels:
                    labels.append(lab)
        mid = one(mm, 8)
        if isinstance(mid, str):
            ids.append(mid)
    out = dict(subject=one(th, 2), snippet=one(th, 3), time=ms(one(th, 4)) if isinstance(one(th, 4), int) else None,
               senders='; '.join(senders), labels=', '.join(labels), messages=len(msgs) or None,
               message_ids=' '.join(ids))
    _GM_CACHE[b] = out
    return out


def gmail(part):
    return lambda v: (_gmail(v) or {}).get(part)


MMS_BOX = {1: 'received', 2: 'sent', 3: 'draft', 4: 'outbox', 5: 'failed'}
MMS_ADDR = {137: 'from', 151: 'to', 130: 'cc', 129: 'bcc'}
SAMSUNG_BOX = {100: 'received', 102: 'sent'}                 # checked against mmssms.db sms.type / pdu.msg_box
SAMSUNG_MSG_TYPE = {10: 'SMS', 12: 'MMS'}
BT_MAJOR = {0: 'misc', 1: 'computer', 2: 'phone', 3: 'network', 4: 'audio/video', 5: 'peripheral', 6: 'imaging',
            7: 'wearable', 8: 'toy', 9: 'health', 31: 'uncategorized'}


def bt_class(v):
    try:
        n = int(v)
    except (TypeError, ValueError):
        return v
    return '%s (%d)' % (BT_MAJOR.get((n >> 8) & 0x1F, 'major %d' % ((n >> 8) & 0x1F)), n)


def appop(v):
    try:
        i = int(v)
    except (TypeError, ValueError):
        return v
    return APPOP_NAMES[i] if 0 <= i < len(APPOP_NAMES) else 'op %d' % i


def yes_no(v):
    return 'yes' if v in (1, '1', True) else ('no' if v in (0, '0', False) else v)


def perm_group(v):
    return v.rsplit('.', 1)[-1] if isinstance(v, str) else v


# Android Keystore 2 (/data/misc/keystore/persistent.sqlite) and KeyMint tags (hardware/interfaces/security/keymint)
KS_DOMAIN = {0: 'app', 1: 'grant', 2: 'SELinux namespace', 3: 'blob', 4: 'key id'}
KS_KEY_TYPE = {0: 'client', 1: 'super (keystore internal)', 2: 'attestation'}
KS_STATE = {0: 'existing', 1: 'live', 2: 'unreferenced'}
KM_ALGORITHM = {1: 'RSA', 3: 'EC', 32: 'AES', 33: '3DES', 128: 'HMAC'}
KM_PURPOSE = {0: 'encrypt', 1: 'decrypt', 2: 'sign', 3: 'verify', 5: 'wrap key', 6: 'agree key', 7: 'attest key'}
KM_ORIGIN = {0: 'generated', 2: 'imported', 3: 'unknown', 4: 'securely imported'}
KM_ALGORITHM_TAG, KM_PURPOSE_TAG, KM_KEY_SIZE_TAG = 0x10000002, 0x20000001, 0x30000003
KM_NO_AUTH_TAG, KM_USER_SECURE_ID_TAG, KM_AUTH_TIMEOUT_TAG = 0x700001F7, 0xA00001F6, 0x300001F9
KM_UNLOCKED_DEVICE_TAG, KM_CREATION_TAG, KM_ORIGIN_TAG = 0x700001FD, 0x600002BD, 0x100002BE
KS_CREATION_META = 0                     # keymetadata tag of the creation date (keystore2 KeyMetaEntry)


def ks_tag(v):
    """keyparameter tags are stored signed (32-bit); return the unsigned KeyMint tag."""
    return v & 0xFFFFFFFF if isinstance(v, int) else v


def photo_kind(v):
    return {1: 'photo', 2: 'video', 3: 'animation'}.get(int(v) if isinstance(v, str) and v.isdigit() else v, v)


def install_request(*where):
    """A value of a Play Store install request (protobuf) by field numbers. The account (2.6) was the same as in
    the Play Store's localappstate.db for every request decoded on one dump. The text in 2.7 is the app's title in
    some of them and differs from that database's title in others, for a reason not looked into. What the two times
    (1 and 2.20, Unix ms) mark is not established."""
    def f(v):
        b = _raw(v)
        try:
            for n in where:
                b = next(x for k, _w, x in pbuf.fields(b) if k == n)
        except (StopIteration, TypeError, ValueError):
            return None
        if isinstance(b, int):
            return ms(b) if _ms_ok(b) else None
        return pbuf.text(b) or None
    return f


def play_protect(part):
    """Fields of a Play Protect verdict-cache record (protobuf): 1 = SHA-256 of the APK, 2 = time it was checked
    (ms); the other fields are given as stored."""
    def f(v):
        b = _raw(v)
        if not b:
            return None
        try:
            d = pbuf.decode(b)
        except Exception:                                  # noqa: BLE001  # pylint: disable=broad-exception-caught
            return None
        if part == 'time':
            return ms(next((x for n, x in d if n == 2 and isinstance(x, int)), None))
        if part == 'other':
            return ', '.join('%d=%s' % (n, x) for n, x in d if n not in (1, 2) and not isinstance(x, list)) or None
        return None
    return f


# Telegram file_to_path.db: FileLoader media directory types (TMessagesProj FileLoader.MEDIA_DIR_*)
TG_FILE_TYPE = {0: 'image', 1: 'audio', 2: 'video', 3: 'document', 4: 'cache'}
def tg_dialog(v):
    """Telegram dialog id, as the Android client encodes it (DrKLO/Telegram DialogObject.getPeerDialogId): a user is
    its user id (positive); a basic group and a channel or supergroup are minus their id, so the two cannot be told
    apart from the dialog id alone."""
    if not isinstance(v, int):
        return None
    return 'group or channel %d' % -v if v < 0 else 'user %d' % v


def authtoken_part(n):
    """accounts_ce.db authtokens.type is '<package>:<SHA-1 of the app's signing certificate>:<token type>'
    for tokens an app requested through Google Play services; other types are kept whole as the token type."""
    def f(v):
        if not isinstance(v, str):
            return None
        m = _re.match(r'^(?:EXP:)?([A-Za-z][\w.]*):([0-9a-f]{40}):(.*)$', v, _re.S)
        if not m:
            return v if n == 3 else None
        return m.group(n)
    return f


def badge_count(v):
    """Samsung badge provider: -1 = a dot without a number; 0 = no badge."""
    return 'dot (no number)' if v == -1 else v


def iso_or(v):
    """An ISO 8601 UTC time ('2025-11-03T20:40:53Z') in the form the other times use."""
    m = _re.match(r'^(\d{4}-\d\d-\d\d)T(\d\d:\d\d:\d\d)(\.\d+)?Z$', v) if isinstance(v, str) else None
    return '%s %s' % (m.group(1), m.group(2)) if m else (v if isinstance(v, str) and v else None)


def _int(v):
    """An integer stored as text (some apps keep times in TEXT columns)."""
    return int(v) if isinstance(v, str) and v.isdigit() else v


def uid_user(v):
    """Android UID -> (user, app id): UID = user * 100000 + app id."""
    v = _int(v)
    return divmod(v, 100000) if isinstance(v, int) and v >= 0 else (None, None)


def ms_dur(v):
    """A duration in milliseconds as h:mm:ss (empty when 0)."""
    v = _int(v)
    if not isinstance(v, (int, float)) or v <= 0:
        return None
    t = int(round(v / 1000))
    return '%d:%02d:%02d' % (t // 3600, t % 3600 // 60, t % 60)


def _sum_cols(suffix):
    """Sum of the columns ending in suffix (Samsung sec_batterystats_ext splits each measure by
    foreground/background and screen on/off/unknown: fg_on_, fg_off_, fg_un_, bg_on_ ...)."""
    def f(d):
        return sum(v for k, v in d.items() if k.endswith(suffix) and isinstance(v, (int, float))) or None
    return f


def overheat_part(n):
    """thermal_log OVERHEAT reason: '<uid>%%%<process>%%%<share>###' per process."""
    def f(v):
        if not isinstance(v, str):
            return None
        parts = [p.split('%%%') for p in v.split('###') if p.count('%%%') >= 2]
        if n == 'uid':
            return ', '.join(p[0] for p in parts) or None
        if n == 'process':
            return ', '.join('%s (%s%%)' % (p[1], p[2]) for p in parts) or None
        return None
    return f


def password_app(v):
    """Google Password Manager origin of an app: android://<signing certificate hash>@<package>/"""
    m = _re.match(r'^android://[^@]*@([^/]+)/?$', v) if isinstance(v, str) else None
    return m.group(1) if m else None


def password_site(v):
    return None if not isinstance(v, str) or v.startswith('android://') else v


# Gmail system label ids (bigTopDataDB label_counts.label_server_perm_id); other ids are user labels
GMAIL_LABELS = {'^i': 'Inbox', '^iim': 'Important', '^t': 'Starred', '^f': 'Sent', '^r': 'Drafts', '^s': 'Spam',
                '^k': 'Trash', '^all': 'All Mail', '^b': 'Chats', '^u': 'Unread', '^io_im': 'Important',
                '^smartlabel_personal': 'Primary', '^smartlabel_social': 'Social', '^smartlabel_promo': 'Promotions',
                '^smartlabel_notification': 'Updates', '^smartlabel_group': 'Forums', '^scheduled': 'Scheduled',
                '^snoozed': 'Snoozed', '^ss_sm': 'Snoozed', '^cob_sm_emailoutbox': 'Outbox'}


def cupa_time(v):
    """Samsung Smart Insights time 'M-D-YYYY HH:MM:SS' (no time zone stored) -> 'YYYY-MM-DD HH:MM:SS'."""
    try:
        return datetime.datetime.strptime(v, '%m-%d-%Y %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
    except (TypeError, ValueError):
        return v                                   # another form: shown as stored


CUPA_EVENT = (1, 2)                           # the event values seen; shown as stored (each app's 1 is followed by its 2)
RINGER_MODE = {0: 'silent', 1: 'vibrate', 2: 'normal'}           # android.media.AudioManager.RINGER_MODE_*


def icing_list(v):
    """Google contact index: several values in one column, separated by U+0085."""
    return '; '.join(x for x in v.split('\x85') if x) if isinstance(v, str) else v


def coord(limit, scale=1):
    """A latitude (limit 90) or longitude (limit 180) in degrees; scale: the stored unit (1e6 = millionths of a
    degree). None when it is 0 or -1 (no location stored) or out of range, so nothing false reaches the map."""
    def conv(v):
        try:
            x = float(v)
        except (TypeError, ValueError):
            return None
        if x in (0.0, -1.0):
            return None
        x = x / scale
        return x if -limit <= x <= limit else None
    return conv


def intent_app(v):
    """The app package of a launcher intent (component=<package>/<class>, or package=<package>)."""
    m = _re.search(r'(?:component=|package=)([A-Za-z0-9_.]+)', v) if isinstance(v, str) else None
    return m.group(1) if m else None


def launcher_place(v):
    """Launcher container: -100 home screen, -101 dock (hotseat), -102 a Samsung value, not documented, a positive number the
    folder it is in."""
    if v == -100:
        return 'home screen'
    if v == -101:
        return 'dock'
    if v == -102:
        return 'container -102 (Samsung, not documented)'
    return 'folder %s' % v if isinstance(v, int) and v > 0 else v


ARTIFACTS = [
    # Android's notification log (NotificationUsageStats.SQLiteLog): one row per post, click, remove or dismiss
    dict(name='notification_log', db=r'notification_log\.db',
         tables=('log',), need=('event_type', 'event_time_ms', 'key', 'pkg', 'nid'),
         fields=[('time_utc', 'event_time_ms', ms), ('event', 'event_type', coded(NOTIFICATION_EVENTS)),
                 ('app', 'pkg', None), ('user', 'event_user_id', None), ('notification_id', 'nid', None),
                 ('tag', 'tag', None), ('category', 'category', None), ('since_posted_ms', 'posttime_ms', None),
                 ('notification_when_utc', 'when_ms', ms), ('shown_ms', 'airtime_ms', None),
                 ('expanded_count', 'expansion_count', None), ('expanded_shown_ms', 'expansion_airtime_ms', None),
                 ('first_expanded_ms', 'first_expansion_time_ms', None), ('action_count', 'action_count', None),
                 ('importance', 'importance_final', None), ('noisy', 'noisy', None), ('muted', 'muted', None),
                 ('key', 'key', None)]),
    # Samsung Notes (sdoc.db): the notes table and its folders
    dict(name='samsung_notes_db', db=r'sdoc\.db',
         tables=('sdoc',), need=('UUID', 'title', 'filePath', 'createdAt'),
         fields=[('note_uuid', 'UUID', None), ('title', 'title', _text), ('text', 'strippedContent', _text),
                 ('content', 'content', _text), ('folder_uuid', 'categoryUUID', None), ('folder', None, None),
                 ('in_trash', None, None), ('deleted_flag', 'isDeleted', None), ('created_utc', 'createdAt', ms),
                 ('modified_utc', 'lastModifiedAt', ms), ('moved_to_trash_utc', 'recycle_bin_time_moved', ms),
                 ('file_path', 'filePath', None)]),
    dict(name='samsung_notes_folders', db=r'sdoc\.db',
         tables=('category_tree',), need=('UUID', 'displayName', 'createdAt'),
         fields=[('folder_uuid', 'UUID', None), ('name', 'displayName', None), ('parent_uuid', 'parentUUID', None),
                 ('created_utc', 'createdAt', ms), ('deleted_flag', 'isDeleted', None)]),
    dict(name='call_log', db=r'(calllog(_shadow)?|contacts2)\.db',
         tables=('calls', 'logs'), need=('number', 'date', 'type'),
         fields=[('time_utc', 'date', ms), ('number', 'number', None), ('name', 'name', None),
                 ('direction', 'type', coded(CALL_TYPES)), ('duration_s', 'duration', None),
                 ('own_number', 'phone_account_address', None), ('location', 'geocoded_location', None),
                 ('samsung_logtype', 'logtype', None), ('message_id', 'messageid', None)]),
    dict(name='samsung_message_log', db=r'(calllog(_shadow)?|contacts2)\.db',
         tables=('logs', 'calls'), need=('number', 'date', 'type', 'm_content'),
         fields=[('time_utc', 'date', ms), ('number', 'number', None), ('name', 'name', None),
                 ('direction', 'type', coded(CALL_TYPES_AS_MSG)), ('text_first_50_chars', 'm_content', None),
                 ('message_id', 'messageid', None), ('samsung_logtype', 'logtype', None)]),
    dict(name='sms', db=r'(mmssms|MDMNbuffertable|cloudmessagebuffertable)\.db',
         tables=('sms',), need=('address', 'date', 'body'),
         fields=[('time_utc', 'date', ms), ('sent_utc', 'date_sent', ms), ('address', 'address', None),
                 ('direction', 'type', coded(SMS_TYPES)), ('body', 'body', None), ('read', 'read', None),
                 ('thread_id', 'thread_id', None)]),
    dict(name='contacts', db=r'(contacts2|profile(_sa)?)\.db',
         tables=('raw_contacts',), need=('display_name',),
         fields=[('display_name', 'display_name', None), ('contact_id', 'contact_id', None),
                 ('account_id', 'account_id', None), ('deleted', 'deleted', None),
                 ('times_contacted', 'times_contacted', None), ('last_contacted_utc', 'last_time_contacted', ms)]),
    dict(name='contact_data', db=r'(contacts2|profile(_sa)?)\.db',
         tables=('data',), need=('raw_contact_id', 'mimetype_id', 'data1'),
         fields=[('raw_contact_id', 'raw_contact_id', None), ('mimetype_id', 'mimetype_id', None),
                 ('data1', 'data1', None), ('data2', 'data2', None), ('data3', 'data3', None),
                 ('data4', 'data4', None)]),
    dict(name='contact_mimetypes', db=r'(contacts2|profile(_sa)?)\.db',
         tables=('mimetypes',), need=('mimetype',),
         fields=[('mimetype', 'mimetype', None)]),
    dict(name='whatsapp_contacts', db=r'wa\.db',
         tables=('wa_contacts',), need=('jid',),
         fields=[('jid', 'jid', None), ('number', 'number', None), ('display_name', 'display_name', None),
                 ('wa_name', 'wa_name', None), ('status', 'status', None),
                 ('status_utc', 'status_timestamp', ms), ('is_whatsapp_user', 'is_whatsapp_user', None)]),
    dict(name='whatsapp_jids', db=r'msgstore\.db',
         tables=('jid',), need=('user', 'server', 'raw_string'),
         fields=[('raw_string', 'raw_string', None), ('user', 'user', None), ('server', 'server', None),
                 ('type', 'type', None)]),
    dict(name='whatsapp_chats', db=r'msgstore\.db',
         tables=('chat',), need=('jid_row_id',),
         fields=[('jid_row_id', 'jid_row_id', None), ('chat_jid', None, None), ('subject', 'subject', None),
                 ('created_utc', 'created_timestamp', ms), ('hidden', 'hidden', None),
                 ('last_message_row_id', 'last_message_row_id', None)]),
    dict(name='whatsapp_messages', db=r'msgstore\.db',
         tables=('messages',), need=('key_remote_jid', 'key_from_me', 'timestamp'),
         fields=[('time_utc', 'timestamp', ms), ('chat_jid', 'key_remote_jid', None),
                 ('direction', 'key_from_me', coded(FROM_ME)), ('text', 'data', None),
                 ('media_caption', 'media_caption', None), ('status', 'status', None)]),
    dict(name='whatsapp_messages', db=r'msgstore\.db',
         tables=('message',), need=('chat_row_id', 'from_me', 'timestamp'),
         fields=[('time_utc', 'timestamp', ms), ('chat_row_id', 'chat_row_id', None),
                 ('chat_jid', None, None), ('chat_subject', None, None),
                 ('direction', 'from_me', coded(FROM_ME)), ('text', 'text_data', None), ('status', 'status', None),
                 ('edited_utc', None, None)]),
    dict(name='viber_contacts', db=r'viber_messages',
         tables=('participants_info',), need=('number',),
         fields=[('number', 'number', None), ('display_name', 'display_name', None),
                 ('contact_name', 'contact_name', None), ('viber_name', 'viber_name', None)]),
    dict(name='viber_messages', db=r'viber_messages',
         tables=('messages',), need=('conversation_id', 'msg_date'),
         fields=[('time_utc', 'msg_date', ms), ('conversation_id', 'conversation_id', None),
                 ('direction', 'send_type', coded({0: 'received', 1: 'sent'})),
                 ('participant_id', 'participant_id', None), ('sender_number', None, None),
                 ('sender_name', None, None), ('body', 'body', None), ('description', 'description', None),
                 ('deleted', 'deleted', None)]),
    dict(name='viber_participants', db=r'viber_messages',
         tables=('participants',), need=('conversation_id', 'participant_info_id'),
         fields=[('conversation_id', 'conversation_id', None), ('participant_info_id', 'participant_info_id', None)]),
    dict(name='instagram_time_in_app', db=r'time_in_app_\d+\.db',
         tables=('intervals',), need=('start_walltime', 'end_walltime', 'start_event'),
         fields=[('start_utc', 'start_walltime', sec), ('end_utc', 'end_walltime', sec),
                 ('start_event', 'start_event', None), ('end_event', 'end_event', None),
                 ('start_uptime_s', 'start_uptime', None), ('end_uptime_s', 'end_uptime', None)]),
    dict(name='zello_history', db=r'db',
         tables=('items',), need=('ts', 'incoming', 'contact_name', 'codec', 'duration'),
         fields=[('time_utc', 'ts', ms), ('direction', 'incoming', coded({0: 'sent', 1: 'received'})),
                 ('type', 'type', None), ('contact_name', 'contact_name', None), ('author', 'author', None),
                 ('author_full_name', 'author_full_name', None), ('duration_ms', 'duration', None),
                 ('codec', 'codec', None), ('text', 'text', None), ('read', 'read', None), ('message_id', 'id', None)]),
    dict(name='evernote_notes', db=r'user.*Evernote\.db',
         tables=('notes',), need=('guid', 'notebook_guid', 'title', 'created', 'updated'),
         fields=[('created_utc', 'created', ms), ('updated_utc', 'updated', ms), ('title', 'title', None),
                 ('note_guid', 'guid', None), ('notebook_guid', 'notebook_guid', None), ('deleted', 'deleted', None),
                 ('author', 'author', None), ('note_source', 'source', None), ('source_url', 'source_url', None),
                 ('place_name', 'place_name', None), ('latitude', 'latitude', coord(90)), ('longitude', 'longitude', coord(180)),
                 ('content_length', 'content_length', None)]),
    dict(name='evernote_notebooks', db=r'user.*Evernote\.db',
         tables=('notebooks',), need=('guid', 'name', 'note_count', 'stack'),
         fields=[('notebook_guid', 'guid', None), ('name', 'name', None), ('stack', 'stack', None),
                 ('note_count', 'note_count', None), ('deleted', 'deleted', None)]),
    dict(name='evernote_attachments', db=r'user.*Evernote\.db',
         tables=('resources',), need=('guid', 'note_guid', 'mime', 'filename'),
         fields=[('note_guid', 'note_guid', None), ('filename', 'filename', None), ('mime', 'mime', None),
                 ('length', 'length', None), ('width', 'width', None), ('height', 'height', None),
                 ('camera_make', 'camera_make', None), ('camera_model', 'camera_model', None),
                 ('timestamp_utc', 'timestamp', ms), ('latitude', 'latitude', coord(90)), ('longitude', 'longitude', coord(180)),
                 ('source_url', 'source_url', None), ('attachment_guid', 'guid', None)]),
    dict(name='evernote_messages', db=r'user.*Evernote\.db',
         tables=('messages',), need=('message_thread_id', 'sender_id', 'sent_at', 'message_body'),
         fields=[('sent_utc', 'sent_at', ms), ('received_utc', 'received_at', ms), ('thread_id', 'message_thread_id', None),
                 ('sender_id', 'sender_id', None), ('sender', None, None), ('body', 'message_body', None),
                 ('message_id', 'message_id', None)]),
    dict(name='evernote_identities', db=r'user.*Evernote\.db',
         tables=('identities',), need=('identity_id', 'user_id', 'contact_id', 'contact_type'),
         fields=[('user_id', 'user_id', None), ('name', 'name', None), ('contact_id', 'contact_id', None),
                 ('contact_type', 'contact_type', None), ('blocked', 'blocked', None),
                 ('blocked_utc', 'blocked_timestamp', ms)]),
    dict(name='vault_media', db=r'ppv\.db',
         tables=('MediaFile',), need=('uid', 'album_id', 'file_path', 'thumbnail_path', 'encryption_key'),
         fields=[('created', 'creation_date', None), ('uid', 'uid', None), ('album_id', 'album_id', None),
                 ('album_name', None, None), ('vault_kind', None, None), ('file_path', 'file_path', None),
                 ('thumbnail_path', 'thumbnail_path', None), ('mime_type', 'mime_type', None),
                 ('image_width', 'image_width', None), ('image_height', 'image_height', None),
                 ('is_deleted', 'is_deleted', None), ('deleted_time', 'deleted_time', None),
                 ('trashed_date', 'trashed_date', None), ('is_favourite', 'is_favourite', None),
                 ('view_count', 'view_count', None), ('bucket_id', 'bucket_id', None),
                 ('legacy_file_path', 'legacy_file_path', None)]),
    dict(name='vault_albums', db=r'ppv\.db',
         tables=('Album',), need=('uid', 'name', 'kind', 'bucket_id', 'order_number'),
         fields=[('created', 'creation_date', None), ('uid', 'uid', None), ('name', 'name', None),
                 ('vault_kind', None, None), ('bucket_id', 'bucket_id', None), ('kind', 'kind', None),
                 ('is_deleted', 'is_deleted', None), ('deleted_time', 'deleted_time', None)]),
    dict(name='browser_history', db=r'History',
         tables=('urls',), need=('url', 'last_visit_time'),
         fields=[('last_visit_utc', 'last_visit_time', webkit), ('url', 'url', None), ('title', 'title', None),
                 ('visit_count', 'visit_count', None), ('typed_count', 'typed_count', None)]),
    dict(name='browser_visits', db=r'History',
         tables=('visits',), need=('url', 'visit_time'),
         fields=[('visit_utc', 'visit_time', webkit), ('url', None, None), ('title', None, None),
                 ('url_id', 'url', None), ('transition', 'transition', chromium_transition),
                 ('from_visit', 'from_visit', None), ('visit_duration_s', 'visit_duration', None)]),
    # Chromium (Chrome, Samsung Internet, Edge, app web views...): downloads, cookies, pages with a favicon
    dict(name='browser_downloads', db=r'History',
         tables=('downloads',), need=('target_path', 'start_time', 'total_bytes'),
         fields=[('start_utc', 'start_time', webkit), ('end_utc', 'end_time', webkit), ('target_path', 'target_path', None),
                 ('url', None, None), ('tab_url', 'tab_url', None), ('referrer', 'referrer', None),
                 ('mime_type', 'mime_type', None), ('received_bytes', 'received_bytes', None),
                 ('total_bytes', 'total_bytes', None), ('state', 'state', coded(DOWNLOAD_STATES)),
                 ('opened', 'opened', None), ('last_access_utc', 'last_access_time', webkit)]),
    dict(name='browser_download_urls', db=r'History',
         tables=('downloads_url_chains',), need=('id', 'chain_index', 'url'),
         fields=[('download_id', 'id', None), ('chain_index', 'chain_index', None), ('url', 'url', None)]),
    dict(name='browser_cookies', db=r'Cookies',
         tables=('cookies',), need=('host_key', 'name', 'creation_utc'),
         fields=[('created_utc', 'creation_utc', webkit), ('host', 'host_key', None), ('name', 'name', None),
                 ('value', 'value', None), ('path', 'path', None), ('expires_utc', 'expires_utc', webkit),
                 ('last_access_utc', 'last_access_utc', webkit), ('secure', 'is_secure', None),
                 ('http_only', 'is_httponly', None)]),
    dict(name='browser_favicon_pages', db=r'Favicons',
         tables=('icon_mapping',), need=('page_url', 'icon_id'),
         fields=[('page_url', 'page_url', None), ('icon_id', 'icon_id', None)]),
    dict(name='browser_search_terms', db=r'History',
         tables=('keyword_search_terms',), need=('term',),
         fields=[('term', 'term', None), ('url_id', 'url_id', None)]),
    # SIM cards the phone has seen (telephony.db siminfo): ICCID, number, carrier, IMSI
    dict(name='sim_info', db=r'telephony\.db',
         tables=('siminfo',), need=('icc_id', 'sim_id', 'display_name'),
         fields=[('iccid', 'icc_id', None), ('slot', 'sim_id', None), ('display_name', 'display_name', None),
                 ('carrier_name', 'carrier_name', None), ('number', 'number', None), ('imsi', 'imsi', None),
                 ('mcc', 'mcc', None), ('mnc', 'mnc', None), ('country', 'iso_country_code', None),
                 ('carrier_id', 'carrier_id', None), ('card_id', 'card_id', None), ('esim', 'is_embedded', None),
                 ('data_roaming', 'data_roaming', None)]),
    # Android DownloadManager (com.android.providers.downloads downloads.db): files apps and browsers downloaded
    dict(name='download_manager', db=r'downloads\.db',
         tables=('downloads',), need=('uri', '_data', 'lastmod', 'status'),
         fields=[('last_modified_utc', 'lastmod', ms), ('title', 'title', None), ('url', 'uri', None),
                 ('file_path', '_data', None), ('mime_type', 'mimetype', None), ('total_bytes', 'total_bytes', None),
                 ('current_bytes', 'current_bytes', None), ('status', 'status', coded(DM_STATUS)),
                 ('requested_by', 'notificationpackage', None), ('uid', 'uid', None), ('referer', 'referer', None),
                 ('description', 'description', None), ('deleted', 'deleted', None),
                 ('media_uri', 'mediaprovider_uri', None)]),
    # lock settings (/data/system/locksettings.db): lock type and options; never the PIN or password itself
    dict(name='lock_settings', db=r'locksettings\.db',
         tables=('locksettings',), need=('name', 'user', 'value'),
         fields=[('user', 'user', None), ('name', 'name', None), ('value', 'value', None), ('meaning', None, None)]),
    # Gmail (bigTopDataDB.<n>): one row per thread from its summary; attachments of messages
    dict(name='gmail_threads', db=r'bigTopDataDB\.-?\d+',
         tables=('items',), need=('server_perm_id', 'item_summary_proto'),
         fields=[('time_utc', 'item_summary_proto', gmail('time')), ('subject', 'item_summary_proto', gmail('subject')),
                 ('senders', 'item_summary_proto', gmail('senders')), ('snippet', 'item_summary_proto', gmail('snippet')),
                 ('labels', 'item_summary_proto', gmail('labels')), ('messages', 'item_summary_proto', gmail('messages')),
                 ('thread_id', 'server_perm_id', None), ('message_ids', 'item_summary_proto', gmail('message_ids')),
                 ('hidden', 'hidden', None)]),
    dict(name='gmail_messages', db=r'bigTopDataDB\.-?\d+',
         tables=('item_messages',), need=('server_perm_id', 'items_row_id'),
         fields=[('message_id', 'server_perm_id', None), ('items_row_id', 'items_row_id', None)]),
    dict(name='gmail_attachments', db=r'bigTopDataDB\.-?\d+',
         tables=('item_message_attachments',),
         need=('item_messages_row_id', 'attachment_file_name'),
         fields=[('synced_utc', 'message_synced_time_ms', ms), ('file_name', 'attachment_file_name', None),
                 ('subject', None, None), ('message_id', None, None), ('url', 'attachment_url', None),
                 ('message_row_id', 'item_messages_row_id', None), ('synced', 'is_synced', None)]),
    # Chromium (Chrome, Samsung Internet, app web views) Web Data: form entries and saved addresses
    dict(name='browser_autofill', db=r'Web Data',
         tables=('autofill',), need=('name', 'value', 'date_created', 'date_last_used', 'count'),
         fields=[('last_used_utc', 'date_last_used', sec), ('created_utc', 'date_created', sec), ('field', 'name', None),
                 ('value', 'value', None), ('times_used', 'count', None)]),
    dict(name='browser_autofill_profiles', db=r'Web Data',
         tables=('autofill_profiles',), need=('guid', 'street_address', 'city'),
         fields=[('modified_utc', 'date_modified', sec), ('last_used_utc', 'use_date', sec), ('name', None, None),
                 ('email', None, None), ('phone', None, None), ('company', 'company_name', None),
                 ('street_address', 'street_address', None), ('city', 'city', None), ('state', 'state', None),
                 ('zip', 'zipcode', None), ('country', 'country_code', None), ('times_used', 'use_count', None),
                 ('guid', 'guid', None)]),
    dict(name='browser_autofill_names', db=r'Web Data',
         tables=('autofill_profile_names',), need=('guid', 'first_name', 'last_name'),
         fields=[('guid', 'guid', None), ('first_name', 'first_name', None), ('last_name', 'last_name', None),
                 ('full_name', 'full_name', None)]),
    dict(name='browser_autofill_emails', db=r'Web Data',
         tables=('autofill_profile_emails',), need=('guid', 'email'),
         fields=[('guid', 'guid', None), ('email', 'email', None)]),
    dict(name='browser_autofill_phones', db=r'Web Data',
         tables=('autofill_profile_phones',), need=('guid', 'number'),
         fields=[('guid', 'guid', None), ('number', 'number', None)]),
    # MMS (mmssms.db pdu + addr): headers; the text and pictures are in the part table / files
    dict(name='mms', db=r'(mmssms|cloudmessagebuffertable)\.db',
         tables=('pdu',), need=('thread_id', 'date', 'msg_box', 'm_type'),
         fields=[('time_utc', 'date', sec), ('sent_utc', 'date_sent', sec), ('direction', 'msg_box', coded(MMS_BOX)),
                 ('from', None, None), ('to', None, None), ('subject', 'sub', None), ('content_type', 'ct_t', None),
                 ('size', 'm_size', None), ('read', 'read', yes_no), ('thread_id', 'thread_id', None),
                 ('message_id', 'm_id', None), ('sim_imsi', 'sim_imsi', None), ('created_by', 'creator', None),
                 ('content_location', 'ct_l', None)]),
    dict(name='mms_addresses', db=r'(mmssms|cloudmessagebuffertable)\.db',
         tables=('addr',), need=('msg_id', 'address', 'type', 'charset'),
         fields=[('msg_id', 'msg_id', None), ('address', 'address', None), ('kind', 'type', coded(MMS_ADDR))]),
    # Samsung Messages (com.samsung.android.messaging message_content.db): message list, recycle bin
    dict(name='samsung_messages', db=r'message_content\.db',
         tables=('messages',), need=('conversation_id', 'message_type', 'message_box_type', 'created_timestamp'),
         fields=[('time_utc', 'created_timestamp', ms), ('sent_utc', 'sent_timestamp', ms),
                 ('kind', 'message_type', coded(SAMSUNG_MSG_TYPE)), ('direction', 'message_box_type', coded(SAMSUNG_BOX)),
                 ('address', 'recipients', None), ('text', None, None), ('subject', 'subject', None),
                 ('read', 'is_read', yes_no), ('in_recycle_bin', 'is_bin', yes_no), ('moved_to_bin_utc', 'bin_timestamp', ms),
                 ('delivered_utc', 'delivered_timestamp', ms), ('conversation', None, None),
                 ('conversation_id', 'conversation_id', None), ('status', 'message_status', None),
                 ('spam', 'is_spam', yes_no), ('locked', 'is_locked', yes_no), ('favorite', 'is_favorite', yes_no),
                 ('secret', 'is_secret', yes_no), ('sim_imsi', 'sim_imsi', None), ('stored_as', 'remote_message_uri', None)]),
    dict(name='samsung_conversations', db=r'message_content\.db',
         tables=('conversations',), need=('smsmms_thread_id', 'sort_timestamp', 'snippet'),
         fields=[('name', 'name', None), ('snippet', 'snippet', None), ('message_count', 'message_count', None)]),
    # Samsung Privacy dashboard (com.samsung.android.privacydashboard permission_db): permission uses with times
    dict(name='privacy_dashboard', db=r'permission_db',
         tables=('permissionAccessInformations',),
         need=('PACKAGE_NAME', 'OPERATION_CODE', 'ACCESS_TIME', 'PERMISSION_GROUP_ID'),
         fields=[('time_utc', 'ACCESS_TIME', ms), ('app', 'PACKAGE_NAME', None),
                 ('permission_group', 'PERMISSION_GROUP_ID', perm_group), ('op', 'OPERATION_CODE', appop),
                 ('background', 'BACKGROUND', yes_no), ('proxy_app', 'PROXY_NAME', None),
                 ('attribution_tag', 'PROXY_ATTRIBUTION_TAG', None)]),
    # Google Play Store (com.android.vending): apps it installed or updated, the account's library, install queue
    dict(name='play_store_apps', db=r'localappstate\.db',
         tables=('appstate',), need=('package_name', 'auto_update', 'first_download_ms', 'account'),
         fields=[('first_download_utc', 'first_download_ms', ms), ('title', 'title', None), ('package', 'package_name', None),
                 ('account', 'account', None), ('install_requested_utc', 'install_request_timestamp_ms', ms),
                 ('last_update_utc', 'last_update_timestamp_ms', ms), ('install_reason', 'install_reason', None),
                 ('requested_by', 'requesting_package_name', None), ('referrer', 'referrer', None),
                 ('auto_update', 'auto_update', None), ('installer_state', 'installer_state', None)]),
    dict(name='play_store_library', db=r'library\.db',
         tables=('ownership',), need=('account', 'library_id', 'doc_id', 'doc_type'),
         fields=[('account', 'account', None), ('item', 'doc_id', None), ('doc_type', 'doc_type', coded({1: 'app'})),
                 ('purchase_utc', 'purchase_time', ms), ('library_id', 'library_id', None), ('offer_type', 'offer_type', None),
                 ('subscription_valid_until_utc', 'subs_valid_until_time', ms), ('auto_renewing', 'subs_auto_renewing', None),
                 ('preordered', 'preordered', None), ('shared_by_me', 'shared_by_me', None)]),
    dict(name='play_store_install_requests', db=r'install_queue\.db',
         tables=('install_requests',), need=('reason', 'pk', 'state', 'data'),
         fields=[('time_1_utc', 'data', install_request(1)), ('time_2_utc', 'data', install_request(2, 20)),
                 ('package', 'pk', None), ('title', 'data', install_request(2, 7)), ('reason', 'reason', None),
                 ('account', 'data', install_request(2, 6)), ('state', 'state', None)]),
    # Bluetooth devices the phone bonded with (Samsung: com.android.bluetooth bonddevice.db)
    dict(name='bluetooth_bonded', db=r'bonddevice\.db',
         tables=('bonddevice',), need=('address', 'name', 'bond_state', 'timestamp'),
         fields=[('time_utc', 'timestamp', ms), ('date_utc', 'date', ms), ('address', 'address', None), ('name', 'name', None),
                 ('device_class', 'cod', bt_class), ('bond_state', 'bond_state', None), ('link_type', 'linktype', None),
                 ('services', 'uuids', None)]),
    # Google Photos (com.google.android.apps.photos gphotos0.db): photos and videos on the phone, and those backed up
    dict(name='google_photos_local', db=r'gphotos-?\d*\.db',
         tables=('local_media',), need=('dedup_key', 'content_uri', 'utc_timestamp', 'filepath'),
         fields=[('taken_utc', 'utc_timestamp', ms), ('timezone_offset_h', 'timezone_offset', lambda v: v / 3600000 if isinstance(v, int) else v),
                 ('filename', 'filename', None), ('path', 'filepath', None), ('folder', 'folder_name', None),
                 ('kind', 'type', photo_kind), ('mime_type', 'mime_type', None), ('size', 'size_bytes', None),
                 ('width', 'width', None), ('height', 'height', None), ('latitude', 'latitude', coord(90)),
                 ('longitude', 'longitude', coord(180)), ('saved_by', 'owner_package_name', None),
                 ('in_camera_folder', 'in_camera_folder', yes_no), ('screenshot', 'is_screen_capture', yes_no),
                 ('hidden', 'is_hidden', yes_no), ('favorite', 'is_favorite', yes_no), ('edited', 'is_edited', yes_no),
                 ('trashed_utc', 'trash_timestamp', ms), ('purged_utc', 'purge_timestamp', ms),
                 ('added_utc', 'added_timestamp', ms), ('first_backup_utc', 'first_backup_timestamp', ms),
                 ('media_store_id', 'media_store_id', None), ('dedup_key', 'dedup_key', None)]),
    dict(name='google_photos_remote', db=r'gphotos-?\d*\.db',
         tables=('remote_media',), need=('dedup_key', 'remote_url', 'utc_timestamp'),
         fields=[('taken_utc', 'utc_timestamp', ms), ('timezone_offset_h', 'timezone_offset', lambda v: v / 3600000 if isinstance(v, int) else v),
                 ('filename', 'filename', None), ('kind', 'type', photo_kind), ('mime_type', 'mime_type', None),
                 ('size', 'size_bytes', None), ('width', 'width', None), ('height', 'height', None),
                 ('latitude', 'latitude', coord(90)), ('longitude', 'longitude', coord(180)),
                 ('inferred_latitude', 'inferred_latitude', coord(90)), ('inferred_longitude', 'inferred_longitude', coord(180)),
                 ('caption', 'caption', None), ('faces', 'face_count_value', lambda v: v if isinstance(v, int) and v >= 0 else None),
                 ('saved_by', 'owner_package_name', None), ('uploaded_utc', 'server_creation_timestamp', ms),
                 ('hidden', 'is_hidden', yes_no), ('favorite', 'is_favorite', yes_no), ('shared', 'is_shared', yes_no),
                 ('archived', 'is_archived', yes_no), ('trashed_utc', 'trash_timestamp', ms),
                 ('media_key', '@row', lambda d: d.get('remote_media_key') or d.get('media_key')),   # the key column's name differs by version
                 ('url', 'remote_url', None), ('dedup_key', 'dedup_key', None)]),
    # Android Keystore 2 (/data/misc/keystore/persistent.sqlite): keys apps created; properties from KeyMint tags
    dict(name='keystore_keys', db=r'persistent\.sqlite',
         tables=('keyentry',), need=('key_type', 'domain', 'namespace', 'alias', 'state'),
         fields=[('created_utc', None, None), ('creation_tag_utc', None, None), ('alias', 'alias', None), ('owner', 'domain', coded(KS_DOMAIN)),
                 ('uid_or_namespace', 'namespace', None), ('user', None, None), ('app_uid', None, None),
                 ('algorithm', None, None), ('key_size', None, None), ('purposes', None, None),
                 ('needs_user_auth', None, None), ('origin', None, None), ('key_type', 'key_type', coded(KS_KEY_TYPE)),
                 ('state', 'state', coded(KS_STATE)), ('key_id', 'id', None)]),
    dict(name='keystore_parameters', db=r'persistent\.sqlite',
         tables=('keyparameter',), need=('keyentryid', 'tag', 'data', 'security_level'),
         fields=[('key_id', 'keyentryid', None), ('tag', 'tag', ks_tag), ('value', 'data', None)]),
    dict(name='keystore_metadata', db=r'persistent\.sqlite',
         tables=('keymetadata',), need=('keyentryid', 'tag', 'data'),
         fields=[('key_id', 'keyentryid', None), ('tag', 'tag', None), ('value', 'data', None)]),
    # Google Play Protect (com.android.vending verify_apps.db): APKs it checked
    dict(name='play_protect', db=r'verify_apps\.db',
         tables=('package_verdict_cache',), need=('data', 'pk'),
         fields=[('checked_utc', 'data', play_protect('time')), ('apk_sha256', 'pk', None), ('app', None, None),
                 ('other_fields', 'data', play_protect('other'))]),
    # Samsung launcher badges (com.sec.android.provider.badge badge.db): unread counts shown on app icons
    dict(name='app_badges', db=r'badge\.db',
         tables=('apps',), need=('package', 'class', 'badgecount', 'hidden'),
         fields=[('package', 'package', None), ('activity', 'class', None), ('badge', 'badgecount', badge_count),
                 ('hidden', 'hidden', yes_no)]),
    # Samsung Weather (com.sec.android.daemonapp WeatherClock): places the weather app shows, with the last update
    dict(name='samsung_weather_locations', db=r'WeatherClock',
         tables=('TABLE_WEATHER_INFO',),
         need=('COL_WEATHER_KEY', 'COL_WEATHER_NAME', 'COL_WEATHER_UPDATE_TIME'),
         fields=[('updated_utc', 'COL_WEATHER_UPDATE_TIME', ms), ('observed_utc', 'COL_WEATHER_TIME', ms),
                 ('place', 'COL_WEATHER_NAME', None), ('state', 'COL_WEATHER_STATE', None),
                 ('country', 'COL_WEATHER_COUNTRY', None), ('latitude', 'COL_WEATHER_LATITUDE', coord(90)),
                 ('longitude', 'COL_WEATHER_LONGITUDE', coord(180)), ('time_zone', 'COL_WEATHER_TIMEZONE', None),
                 ('location_key', 'COL_WEATHER_KEY', None), ('weather', 'COL_WEATHER_WEATHER_TEXT', None),
                 ('temperature', 'COL_WEATHER_CURRENT_TEMP', None), ('forecast', 'COL_WEATHER_FORECAST_TEXT', None),
                 ('provider', 'COL_WEATHER_PROVIDER_NAME', None), ('order', 'COL_WEATHER_ORDER', None)]),
    # Facebook (com.facebook.katana ssus.<user id>.android_facebook_newsfeed_db): feed stories loaded on the phone
    dict(name='facebook_feed_stories', db=r'(ssus\.\d+\.)?android_facebook_newsfeed_db',
         tables=('home_stories',), need=('fetched_at', 'dedup_key', 'feed_type', 'seen_state'),
         fields=[('fetched_utc', 'fetched_at', lambda v: ms(_int(v))), ('ranked_utc', 'story_ranking_time', lambda v: sec(_int(v))), ('feed', 'feed_type', None),
                 ('row_type', 'row_type', None), ('story_type', 'story_type', None), ('seen', 'seen_state', yes_no),
                 ('media_count', None, None), ('media_urls', None, None), ('facebook_user_id', None, None),
                 ('story_id', 'story_id', None), ('cache_file', 'cache_tree_file_path', None),
                 ('dedup_key', 'dedup_key', None)]),
    dict(name='facebook_feed_media', db=r'(ssus\.\d+\.)?android_facebook_newsfeed_db',
         tables=('home_stories_media',), need=('dedup_key', 'media_type', 'media_id'),
         fields=[('dedup_key', 'dedup_key', None), ('media_type', 'media_type', None), ('url', 'media_id', None)]),
    # Boost Mobile (com.dish.wireless.boostone infinite-database): the carrier account's lines and orders
    dict(name='boost_lines', db=r'infinite-database',
         tables=('subscriptions',), need=('subscriptionId', 'msisdn', 'iccId', 'imei'),
         fields=[('activated_utc', 'planActivationDate', iso_or), ('phone_number', 'msisdn', None), ('status', 'status', None),
                 ('state', 'state', None), ('plan', 'name', None), ('plan_price', 'planPrice', None),
                 ('iccid', 'iccId', None), ('imei', 'imei', None), ('esim', 'isESim', yes_no),
                 ('network', 'simNetwork', None), ('zip_code', 'zipCode', None),
                 ('device', 'device_marketingName', None), ('own_device', 'device_isBYOD', yes_no),
                 ('disconnect_date', 'disconnectDate', None), ('order_id', 'orderId', None),
                 ('line_number', 'lineNumber', None), ('subscription_id', 'subscriptionId', None)]),
    dict(name='boost_orders', db=r'infinite-database',
         tables=('orders',), need=('id', 'status', 'billing_billToContactEmail', 'paymentLast4Digits'),
         fields=[('requested_utc', 'requestedStartDate', iso_or), ('order_id', 'id', None), ('status', 'status', None),
                 ('channel', 'channel', None), ('total', 'totalPrice', None), ('card_type', 'paymentCardType', None),
                 ('card_last_4', 'paymentLast4Digits', None), ('autopay', 'billing_autoPay', yes_no),
                 ('bill_to_first', 'billing_billToContactFirst', None), ('bill_to_last', 'billing_billToContactLast', None),
                 ('bill_to_email', 'billing_billToContactEmail', None), ('bill_to_phone', 'billing_billToContactPhone', None),
                 ('bill_to_address', 'billing_billToAddress1', None), ('bill_to_city', 'billing_billToCity', None),
                 ('bill_to_state', 'billing_billToState', None), ('bill_to_zip', 'billing_billToZip', None),
                 ('ship_to_first', 'shipping_shippingContactFirst', None), ('ship_to_last', 'shipping_shippingContactLast', None),
                 ('ship_to_address', 'shipping_shipToAddress1', None), ('ship_to_city', 'shipping_shipToCity', None),
                 ('ship_to_state', 'shipping_shipToState', None), ('ship_to_zip', 'shipping_shipToZip', None),
                 ('items', 'items', None)]),
    # Samsung Device Care (com.sec.android.sdhms sec_batterystats): one table per app, named by the app's UID,
    # one row per measuring period
    dict(name='samsung_app_battery', db=r'sec_batterystats',
         tables=(), table_patterns=(r'\d{4,}',),
         need=('app_condition', 'app_start_time', 'app_time', 'fg_time', 'bg_time'),
         fields=[('period_start_utc', 'app_start_time', ms), ('period_end_utc', 'app_time', ms),
                 ('uid', '@table', _int), ('user', '@table', lambda v: uid_user(v)[0]), ('app', None, None),
                 ('foreground', 'fg_time', ms_dur), ('background', 'bg_time', ms_dur), ('cpu', 'cpu_time', ms_dur),
                 ('audio', 'audio_time', ms_dur), ('camera', 'camera_time', ms_dur), ('gps', 'gps_time', ms_dur),
                 ('wifi_packets', 'wifi_packets', lambda v: v or None), ('mobile_packets', 'mobile_packets', lambda v: v or None),
                 ('killed', 'kill_count', lambda v: v or None), ('app_power', 'app_power', lambda v: v or None),
                 ('condition', 'app_condition', None), ('state', 'app_state', None),
                 ('foreground_ms', 'fg_time', None), ('background_ms', 'bg_time', None)]),
    # sec_batterystats_ext: one table per day, named by the day's start (ms), one row per app
    dict(name='samsung_app_daily', db=r'sec_batterystats_ext',
         tables=(), table_patterns=(r'1\d{12}',),
         need=('uid', 'fg_on_fg_time', 'fg_on_screen_time', 'bg_on_bg_time'),
         fields=[('day_start_utc', '@table', lambda v: ms(_int(v))), ('uid', 'uid', None),
                 ('user', 'uid', lambda v: uid_user(v)[0]), ('app', None, None),
                 ('screen_time', '@row', lambda d: ms_dur(_sum_cols('_screen_time')(d))),
                 ('foreground', '@row', lambda d: ms_dur(_sum_cols('_fg_time')(d))),
                 ('background', '@row', lambda d: ms_dur(_sum_cols('_bg_time')(d))),
                 ('cpu', '@row', lambda d: ms_dur(_sum_cols('_cpu_time')(d))),
                 ('audio', '@row', lambda d: ms_dur(_sum_cols('_audio_time')(d))),
                 ('gps', '@row', lambda d: ms_dur(_sum_cols('_gps_time')(d))),
                 ('wifi_data', '@row', _sum_cols('_wifi_data')), ('mobile_data', '@row', _sum_cols('_mobile_data')),
                 ('power', '@row', lambda d: round(_sum_cols('_on_power')(d) or 0, 3) or None),
                 ('screen_time_ms', '@row', _sum_cols('_screen_time'))]),
    dict(name='samsung_screen_periods', db=r'sec_batterystats(_ext)?',
         tables=('all',), need=('condition', 'start_time', 'time', 'screen_on_time', 'batterydelta'),
         fields=[('period_start_utc', 'start_time', ms), ('period_end_utc', 'time', ms),
                 ('screen_on', 'screen_on_time', ms_dur), ('screen_off', 'screen_off_time', ms_dur),
                 ('battery_delta', 'batterydelta', None), ('condition', 'condition', None), ('kind', None, lambda v: 'period')]),
    dict(name='samsung_screen_periods', db=r'sec_batterystats(_ext)?',
         tables=('BATTERYSTATS',), need=('start_time', 'end_time', 'screen_on_time', 'battery_delta'),
         fields=[('period_start_utc', 'start_time', ms), ('period_end_utc', 'end_time', ms),
                 ('screen_on', 'screen_on_time', ms_dur), ('screen_off', 'screen_off_time', ms_dur),
                 ('battery_delta', 'battery_delta', None), ('condition', None, None), ('kind', None, lambda v: 'day')]),
    # Samsung Device Care thermal_log: CPU use per process each minute, overheating and battery anomalies
    dict(name='samsung_process_cpu', db=r'thermal_log',
         tables=('CPUSTAT',), need=('start_time', 'end_time', 'process_name', 'uid', 'pid', 'process_usage'),
         fields=[('start_utc', 'start_time', ms), ('end_utc', 'end_time', ms), ('process', 'process_name', None),
                 ('uid', 'uid', None), ('user', 'uid', lambda v: uid_user(v)[0]), ('pid', 'pid', None),
                 ('cpu_ms', 'process_usage', None), ('all_processes_cpu_ms', 'cputime', None)]),
    dict(name='samsung_device_care_events', db=r'thermal_log|sec_batterystats_ext',
         tables=('OVERHEAT',), need=('start_time', 'end_time', 'overheat_type', 'overheat_reason'),
         fields=[('start_utc', 'start_time', ms), ('end_utc', 'end_time', ms), ('event', None, lambda v: 'overheating'),
                 ('type', 'overheat_type', None), ('uid', 'overheat_reason', overheat_part('uid')),
                 ('app', 'overheat_reason', overheat_part('process')), ('action', None, None)]),
    dict(name='samsung_device_care_events', db=r'thermal_log|sec_batterystats_ext',
         tables=('ANOMALY',), need=('detect_time', 'uid', 'package_name', 'anomaly_type'),
         fields=[('start_utc', 'detect_time', ms), ('end_utc', None, None), ('event', None, lambda v: 'battery anomaly'),
                 ('type', 'anomaly_type', None), ('uid', 'uid', None), ('app', 'package_name', None),
                 ('action', 'action_type', None)]),
    # WhatsApp msgstore.db: link previews, edits and channel (newsletter) messages, joined to their message
    dict(name='whatsapp_link_previews', db=r'msgstore\.db',
         tables=('message_text',), need=('message_row_id', 'url', 'page_title'),
         fields=[('time_utc', None, None), ('chat', None, None), ('direction', None, None), ('url', 'url', None),
                 ('page_title', 'page_title', None), ('description', 'description', None), ('message', None, None),
                 ('message_id', 'message_row_id', None)]),
    dict(name='whatsapp_edits', db=r'msgstore\.db',
         tables=('message_edit_info',), need=('message_row_id', 'original_key_id', 'edited_timestamp'),
         fields=[('edited_utc', 'edited_timestamp', ms),
                 ('original_key_id', 'original_key_id', None),
                 ('message_id', 'message_row_id', None)]),
    dict(name='whatsapp_channel_messages', db=r'msgstore\.db',
         tables=('newsletter_message',), need=('message_row_id', 'chat_row_id', 'server_message_id'),
         fields=[('time_utc', None, None), ('channel', None, None), ('text', None, None), ('views', 'view_count', None),
                 ('comments', 'comments_count', None), ('forwards', 'forwards_count', None),
                 ('server_message_id', 'server_message_id', None), ('chat_row_id', 'chat_row_id', None),
                 ('message_id', 'message_row_id', None)]),
    # Google Password Manager index (com.google.android.gms chromesync.data_store): sites and apps with a saved
    # password, and the user name; the password is not in this table
    dict(name='saved_password_sites', db=r'chromesync\.data_store',
         tables=('password_index',), need=('account', 'idx_origin', 'idx_signon_realm', 'idx_username'),
         fields=[('site', 'idx_origin', password_site), ('app', 'idx_origin', password_app), ('username', 'idx_username', None),
                 ('signon_realm', 'idx_signon_realm', None), ('google_account_id', 'account', None)]),
    # Google Play services app attestation (com.google.android.gms gass.db): installed APKs' SHA-256
    dict(name='app_digests', db=r'gass\.db',
         tables=('app_info',), need=('package_name', 'version_code', 'digest_sha256'),
         fields=[('package', 'package_name', None), ('version_code', 'version_code', None), ('apk_sha256', 'digest_sha256', None)]),
    # Snapchat (com.snapchat.android databases/journal.db): its index of cached media, by cache category
    dict(name='snapchat_cache_entries', db=r'journal\.db',
         tables=('journal_entry',),
         need=('journal_id', 'key', 'last_update_time', 'last_read_time', 'total_size'),
         fields=[('last_updated_utc', 'last_update_time', ms), ('last_read_utc', 'last_read_time', ms), ('category', None, None),
                 ('key', 'key', None), ('size', 'total_size', None), ('files', 'value_count', None), ('status', 'status', None),
                 ('cache_folder', None, None), ('journal_id', 'journal_id', None)]),
    dict(name='snapchat_cache_journals', db=r'journal\.db',
         tables=('journal',), need=('path', 'size', 'locked_size'),
         fields=[('path', 'path', None), ('size', 'size', None)]),
    # Google Messages (com.google.android.apps.messaging databases/bugle_db): messages, their text and attachment parts,
    # conversations. Direction: a message whose sender is the phone's own participant (self_id) was sent.
    dict(name='google_messages', db=r'bugle_db',
         tables=('messages',),
         need=('conversation_id', 'sender_id', 'sent_timestamp', 'received_timestamp', 'message_protocol', 'self_id'),
         fields=[('time_utc', 'received_timestamp', ms), ('sent_utc', 'sent_timestamp', ms), ('direction', None, None),
                 ('kind', None, None), ('number', 'sender_send_destination', None), ('conversation', None, None),
                 ('text', None, None), ('attachments', None, None), ('subject', 'mms_subject', None),
                 ('read', 'read', yes_no), ('seen', 'seen', yes_no), ('status', 'message_status', None),
                 ('protocol', 'message_protocol', None), ('stored_as', 'sms_message_uri', None),
                 ('conversation_id', 'conversation_id', None), ('sender_id', 'sender_id', None), ('self_id', 'self_id', None)]),
    dict(name='google_message_parts', db=r'bugle_db',
         tables=('parts',),
         need=('message_id', 'content_type', 'timestamp', 'conversation_id', 'uri'),
         fields=[('time_utc', 'timestamp', ms), ('message_id', 'message_id', None), ('conversation_id', 'conversation_id', None),
                 ('text', 'text', None), ('content_type', 'content_type', None), ('uri', 'uri', None),
                 ('file_name', 'file_name', None)]),
    dict(name='google_message_conversations', db=r'bugle_db',
         tables=('conversations',),
         need=('sms_thread_id', 'name', 'snippet_text', 'sort_timestamp', 'participant_normalized_destination'),
         fields=[('last_message_utc', 'sort_timestamp', ms), ('name', 'name', None),
                 ('number', 'participant_normalized_destination', None), ('snippet', 'snippet_text', None),
                 ('participants', 'participant_count', None), ('archived', 'archive_status', None),
                 ('last_read_utc', 'last_read_timestamp', ms), ('thread_id', 'sms_thread_id', None)]),
    # Samsung Messages (com.samsung.android.messaging message_content.db): the text and attachments of each message
    dict(name='samsung_message_parts', db=r'message_content\.db',
         tables=('parts',),
         need=('conversation_id', 'message_id', 'content_type', 'webpreview_url'),
         fields=[('message_id', 'message_id', None), ('conversation_id', 'conversation_id', None), ('text', 'text', None),
                 ('content_type', 'content_type', None), ('file_name', 'file_name', None), ('link', 'webpreview_url', None)]),
    # Samsung Smart Insights / device data (com.samsung.android.app.si DeviceData.db): apps opened and closed, with the
    # phone's state at that moment
    dict(name='samsung_app_usage_log', db=r'DeviceData(_core)?\.db',
         tables=('CUPADataTable',),
         need=('mTime', 'app_mAppEvent', 'app_mAppName', 'device_mBatteryLevel'),
         fields=[('time', 'mTime', cupa_time), ('event', 'app_mAppEvent', None), ('app', 'app_mAppName', None),
                 ('previous_app', None, None), ('second_previous_app', None, None), ('third_previous_app', None, None),
                 ('battery_percent', 'device_mBatteryLevel', None), ('screen_on', 'device_mScreenState', yes_no),
                 ('wifi_on', 'connectivity_mIsWifiON', yes_no), ('data_connected', 'connectivity_mIsDataConnected', yes_no),
                 ('airplane_mode', 'connectivity_mIsAirplaneMode', yes_no), ('ringer', 'device_mRingerMode', coded(RINGER_MODE)),
                 ('charging_type', 'device_mChargingType', None), ('activity', 'misc_mActivity', None),
                 ('latitude', 'location_mLatitude', coord(90)), ('longitude', 'location_mLongitude', coord(180)),
                 ('last_app_id', 'app_lastApp', _int), ('second_last_app_id', 'app_secondLastApp', _int),
                 ('third_last_app_id', 'app_thirdLastApp', _int)]),
    dict(name='samsung_si_apps', db_only=True, db=r'DeviceData(_core)?\.db',
         tables=('AppInfoTable',), need=('col_app_name', 'col_app_uid'),
         fields=[('app', 'col_app_name', None)]),
    # Samsung Gallery (com.samsung.cmh cmh.db): stories (albums the Gallery made or the user made) 
    dict(name='samsung_gallery_stories', db=r'cmh\.db',
         tables=('story',),
         need=('title', 'start_time', 'end_time', 'media_count', 'is_manual'),
         fields=[('start_utc', 'start_time', ms), ('end_utc', 'end_time', ms), ('title', 'title', None),
                 ('photos_and_videos', 'media_count', None), ('made_by_user', 'is_manual', yes_no), ('shared', 'is_shared', yes_no),
                 ('created_utc', 'creation_time', ms), ('modified_utc', 'modification_time', ms),
                 ('latitude', 'story_latitude', coord(90)), ('longitude', 'story_longitude', coord(180)), ('type', 'type', None)]),
    # Google contact search index (com.google.android.gms databases/icing_contacts.db): a copy of the contacts
    dict(name='google_contact_index', db=r'icing_contacts\.db',
         tables=('contacts',),
         need=('contact_id', 'lookup_key', 'display_name', 'phone_numbers', 'score'),
         fields=[('name', 'display_name', None), ('phone_numbers', 'phone_numbers', icing_list), ('emails', 'emails', icing_list),
                 ('nickname', 'nickname', None), ('organization', 'organization', None), ('address', 'postal_address', icing_list),
                 ('note', 'note', None), ('times_contacted', 'times_contacted', None), ('starred', 'starred', yes_no),
                 ('updated_utc', 'last_updated_timestamp', ms), ('contact_id', 'contact_id', None)]),
    dict(name='google_contact_index_values', db_only=True, db=r'icing_contacts\.db',
         tables=('phones', 'emails'),
         need=('contact_id', 'data_id', 'label', 'type', 'score'),
         fields=[('contact_id', 'contact_id', None), ('value', None, None), ('label', 'label', None), ('table', '@table', None),
                 ('row', '@row', None)]),
    # Samsung Modes and Routines (com.samsung.android.app.routines routine.db): routines with their conditions and actions
    dict(name='samsung_routines', db_only=True, db=r'routine\.db',
         tables=('routine',), need=('_uuid', 'is_running', 'name', 'tag'),
         fields=[('name', 'name', None), ('running', 'is_running', yes_no), ('kind', 'tag', None),
                 ('conditions', None, None), ('actions', None, None), ('manual', 'is_manual_routine', yes_no),
                 ('favorite', 'is_favorite_routine', yes_no), ('switched_utc', 'toggle_time', ms)]),
    dict(name='samsung_routine_parts', db_only=True, db=r'routine\.db',
         tables=('action_instance', 'condition_instance'),
         need=('_uuid', 'package', 'routine_id', 'valid_state'),
         fields=[('routine_id', 'routine_id', None), ('action', 'action_tag', None), ('condition', 'condition_tag', None),
                 ('parameters', 'intent_param', None), ('negative', 'is_negative', yes_no), ('time_utc', 'timestamp', ms),
                 ('table', '@table', None)]),
    # Samsung Cloud (com.samsung.android.scloud databases/sync_setting.db): what the phone syncs to Samsung Cloud
    dict(name='samsung_cloud_sync', db=r'sync_setting\.db', db_only=True, tables=('categories',),
         need=('name', 'authority', 'package_name', 'is_syncable', 'auto_sync'),
         fields=[('data', 'name', None), ('auto_sync', 'auto_sync', yes_no), ('syncable', 'is_syncable', yes_no),
                 ('app', 'package_name', None), ('authority', 'authority', None), ('network', 'network_option', None)]),
    dict(name='calendar_events', db=r'calendar\.db',
         tables=('Events',), need=('title', 'dtstart'),   # calendar: filled from the Calendars table
         fields=[('start_utc', 'dtstart', ms), ('end_utc', 'dtend', ms), ('title', 'title', None),
                 ('location', 'eventLocation', None), ('latitude', 'latitude', coord(90, 1e6)), ('longitude', 'longitude', coord(180, 1e6)),
                 ('description', 'description', None), ('calendar', None, None), ('calendar_account', None, None),
                 ('calendar_id', 'calendar_id', None)]),
    dict(name='launcher_shortcuts', db=r'launcher.*\.db',
         tables=('favorites',), need=('title', 'intent'),
         fields=[('title', 'title', None), ('app', 'intent', intent_app), ('placement', 'container', launcher_place),
                 ('screen', 'screen', None), ('cell_x', 'cellX', None), ('cell_y', 'cellY', None), ('intent', 'intent', None),
                 ('container', 'container', None)]),
    dict(name='android_accounts', db=r'accounts(_ce|_de)?\.db',
         tables=('accounts',), need=('name', 'type'),
         fields=[('account', 'name', None), ('account_type', 'type', None),
                 ('last_password_entry_utc', 'last_password_entry_time_millis_epoch', ms)]),
    dict(name='account_authtokens', db=r'accounts(_ce|_de)?\.db',
         tables=('authtokens',), need=('accounts_id', 'type', 'authtoken'),
         fields=[('account', None, None), ('account_type', None, None), ('app', 'type', authtoken_part(1)),
                 ('app_certificate_sha1', 'type', authtoken_part(2)), ('token_type', 'type', authtoken_part(3)),
                 ('kind', 'type', lambda v: 'expiry time' if isinstance(v, str) and v.startswith('EXP:') else 'token'),
                 ('expires_utc', '@row', lambda d: sec(int(d['authtoken'])) if str(d.get('type')).startswith('EXP:')
                  and str(d.get('authtoken')).isdigit() else None),
                 ('token', 'authtoken', None),
                 ('account_id', 'accounts_id', None)]),
    # Telegram (org.telegram.messenger files/file_to_path.db): where downloaded media were saved, and the chat
    dict(name='telegram_file_paths', db=r'file_to_path\.db',
         tables=('paths',), need=('document_id', 'dc_id', 'type', 'path'),
         fields=[('path', 'path', None), ('file_type', 'type', coded(TG_FILE_TYPE)), ('document_id', 'document_id', None),
                 ('data_center', 'dc_id', None), ('dialog_id', None, None), ('chat', None, None),
                 ('message_id', None, None), ('message_type', None, None)]),
    dict(name='telegram_file_dialogs', db=r'file_to_path\.db',
         tables=('paths_by_dialog_id',), need=('path', 'dialog_id', 'message_id', 'message_type'),
         fields=[('path', 'path', None), ('file_type', None, None), ('document_id', None, None), ('data_center', None, None),
                 ('dialog_id', 'dialog_id', None), ('chat', 'dialog_id', tg_dialog), ('message_id', 'message_id', None),
                 ('message_type', 'message_type', None)]),
    dict(name='wifi_networks', db=r'WifiConfigStore\.db',
         tables=('configs',), need=('CONFIG_KEY',),
         fields=[('ssid', 'CONFIG_KEY', wifi_ssid), ('security', 'CONFIG_KEY', wifi_security),
                 ('captive_portal', 'CAPTIVE_PORTAL', None), ('no_internet_expected', 'NO_INTERNET_ACCESS_EXPECTED', None),
                 ('disable_reason', 'NETWORK_DISABLE_REASON', None), ('network_score', 'NETWORK_SCORE', None)]),
    dict(name='wifi_locations', db=r'wifigeofence\.db',
         tables=('geofence_wifi',), need=('config_key', 'latitude_major', 'longitude_major'),
         fields=[('time_utc', 'time_major', ms), ('ssid', 'config_key', wifi_ssid), ('bssid', 'bssid', None),
                 ('latitude', 'latitude_major', coord(90)), ('longitude', 'longitude_major', coord(180)),
                 ('latest_time_utc', 'time', ms), ('latest_latitude', 'latitude', coord(90)),
                 ('latest_longitude', 'longitude', coord(180))]),
    dict(name='wifi_toggle_history', db=r'WifiHistory\.db',
         tables=('WifiHistory',), need=('package_name', 'enable_number'),
         fields=[('time_utc', 'time_stamp', ms), ('package', 'package_name', None),
                 ('times_enabled', 'enable_number', None), ('times_disabled', 'disable_number', None),
                 ('first_control_utc', 'first_control', ms)]),
    dict(name='app_usage_events', db=r'dwbCommon\.db',
         tables=('usageEvents',), need=('timeStamp', 'eventType'),
         fields=[('time_utc', 'timeStamp', ms), ('event', 'eventType', usage_event), ('package_id', 'pkgId', None),
                 ('class_name', 'className', None)]),
    dict(name='device_power_history', db=r'sec_batterystats_history',
         tables=('DEVICE_HISTORY',), need=('start_time', 'end_time', 'screen_on_time'),
         fields=[('start_utc', 'start_time', ms), ('end_utc', 'end_time', ms),
                 ('screen_on_ms', 'screen_on_time', None), ('screen_off_ms', 'screen_off_time', None),
                 ('screen_on_count', 'screen_on_count', None), ('all_power', 'all_power', None)]),
    dict(name='samsung_routines_history', db=r'routine\.db',
         tables=('routine_history',), need=('name', 'timestamp'),
         fields=[('time_utc', 'timestamp', ms), ('entry', 'name', None)]),
    dict(name='calendars', db=r'calendar\.db',
         tables=('Calendars',), need=('calendar_displayName', 'account_name'),
         fields=[('name', 'calendar_displayName', None), ('account', 'account_name', None),
                 ('account_type', 'account_type', None), ('owner', 'ownerAccount', None)]),
    dict(name='media_files', db=r'(external.*|internal|media|cmh)\.db',
         tables=('files',), need=('_data', 'date_added'),
         fields=[('added_utc', 'date_added', sec), ('modified_utc', 'date_modified', sec),
                 ('taken_utc', 'datetaken', ms), ('path', '_data', None), ('mime_type', 'mime_type', None),
                 ('size', '_size', None), ('latitude', 'latitude', coord(90)), ('longitude', 'longitude', coord(180))]),
]


import re as _re

_PHONE = _re.compile(r'^\+?[\d\-() ]{3,20}$')
_EPOCH_MS = (946684800000, 2208988800000)            # 2000-01-01 .. 2040-01-01


def _ms_ok(v):    return isinstance(v, int) and _EPOCH_MS[0] < v < _EPOCH_MS[1]
def _s_ok(v):     return isinstance(v, int) and _EPOCH_MS[0] // 1000 < v < _EPOCH_MS[1] // 1000
def _wk_ok(v):    return isinstance(v, int) and 12500000000000000 < v < 14000000000000000   # 1997..2044 µs since 1601
def _str(v):      return isinstance(v, str) and v != ''
def _phone(v):    return isinstance(v, str) and bool(_PHONE.match(v)) and sum(c.isdigit() for c in v) >= 3


# value checks per artifact: a row must look like the real thing, not just fit the column types
_UUID = _re.compile(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$')


def _uuid(v):
    return isinstance(v, str) and _UUID.match(v) is not None


VALIDATORS = {
    'sim_info': lambda d: isinstance(d.get('icc_id'), str) and d['icc_id'].isdigit() and 10 <= len(d['icc_id']) <= 22,
    'download_manager': lambda d: _ms_ok(d.get('lastmod')) and _str(d.get('uri')),
    'lock_settings': lambda d: _str(d.get('name')) and isinstance(d.get('user'), int)
                               and _re.match(r'^\d*(?:lock|remotelock|migrated|enable-|sp-|prev-sp-)', d['name']) is not None,
    'gmail_threads': lambda d: isinstance(d.get('server_perm_id'), str) and d['server_perm_id'].startswith('thread-')
                               and _gmail(d.get('item_summary_proto')) is not None,      # summary decoded
    'gmail_messages': lambda d: isinstance(d.get('server_perm_id'), str) and d['server_perm_id'].startswith('msg-'),
    'gmail_attachments': lambda d: isinstance(d.get('item_messages_row_id'), int) and _str(d.get('attachment_file_name')),
    'browser_autofill': lambda d: _str(d.get('name')) and isinstance(d.get('count'), int) and _s_ok(d.get('date_created')),
    'browser_autofill_profiles': lambda d: _uuid(d.get('guid')),
    'browser_autofill_names': lambda d: _uuid(d.get('guid')),
    'browser_autofill_emails': lambda d: _uuid(d.get('guid')) and isinstance(d.get('email'), str) and '@' in d['email'],
    'browser_autofill_phones': lambda d: _uuid(d.get('guid')) and isinstance(d.get('number'), str)
                                         and _re.match(r'^[+\d\s().-]{3,}$', d['number']) is not None,
    'mms': lambda d: _s_ok(d.get('date')) and d.get('msg_box') in MMS_BOX and isinstance(d.get('m_type'), int),
    'mms_addresses': lambda d: isinstance(d.get('msg_id'), int) and d.get('type') in MMS_ADDR and _str(d.get('address')),
    'samsung_messages': lambda d: _ms_ok(d.get('created_timestamp')) and isinstance(d.get('message_box_type'), int)
                                  and isinstance(d.get('conversation_id'), int),
    'samsung_conversations': lambda d: _ms_ok(d.get('sort_timestamp')),
    'privacy_dashboard': lambda d: _ms_ok(d.get('ACCESS_TIME')) and _str(d.get('PACKAGE_NAME'))
                                   and isinstance(d.get('OPERATION_CODE'), int),
    'play_store_apps': lambda d: _str(d.get('package_name')) and (d.get('first_download_ms') in (None, 0) or _ms_ok(d['first_download_ms'])),
    'play_store_library': lambda d: _str(d.get('doc_id')) and isinstance(d.get('doc_type'), int) and _str(d.get('account')),
    'play_store_install_requests': lambda d: isinstance(d.get('pk'), str)
                                             and _re.match(r'^[A-Za-z]\w*(\.\w+)+$', d['pk']) is not None
                                             and isinstance(d.get('state'), int) and 0 <= d['state'] < 100
                                             and isinstance(d.get('data'), str) and d['data'].startswith('<blob ')
                                             and (d.get('reason') is None or _re.match(r'^[a-z_]*$', str(d['reason'])) is not None),
    'bluetooth_bonded': lambda d: isinstance(d.get('address'), str) and _re.match(r'^[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}$', d['address']) is not None,
    'google_photos_local': lambda d: isinstance(d.get('content_uri'), str) and d['content_uri'].startswith('content://')
                                     and (d.get('utc_timestamp') in (None, 0) or _ms_ok(d['utc_timestamp'])),
    'google_photos_remote': lambda d: _str(d.get('dedup_key')) and (_str(d.get('remote_media_key')) or _str(d.get('media_key')))
                                      and (d.get('utc_timestamp') in (None, 0) or _ms_ok(d['utc_timestamp'])),
    'keystore_keys': lambda d: isinstance(d.get('id'), int) and d.get('domain') in KS_DOMAIN and isinstance(d.get('namespace'), int)
                               and d.get('key_type') in KS_KEY_TYPE and (d.get('alias') is None or _str(d.get('alias'))),
    'keystore_parameters': lambda d: isinstance(d.get('keyentryid'), int) and isinstance(d.get('tag'), int)
                                     and isinstance(d.get('security_level'), int),
    'keystore_metadata': lambda d: isinstance(d.get('keyentryid'), int) and isinstance(d.get('tag'), int),
    'play_protect': lambda d: isinstance(d.get('pk'), str) and _re.match(r'^[0-9a-f]{64}$', d['pk']) is not None
                              and _raw(d.get('data')) is not None and _raw(d['data'])[2:34].hex() == d['pk'],
    'account_authtokens': lambda d: isinstance(d.get('accounts_id'), int) and d['accounts_id'] > 0 and _str(d.get('type'))
                                    and _str(d.get('authtoken')) and d['authtoken'].isprintable() and ' ' not in d['authtoken']
                                    and (not d['type'].startswith('EXP:') or (d['authtoken'].isdigit() and _s_ok(int(d['authtoken'])))),
    'telegram_file_paths': lambda d: isinstance(d.get('document_id'), int) and isinstance(d.get('dc_id'), int)
                                     and isinstance(d.get('path'), str) and d['path'].startswith('/'),
    'telegram_file_dialogs': lambda d: isinstance(d.get('dialog_id'), int) and isinstance(d.get('path'), str)
                                       and d['path'].startswith('/') and isinstance(d.get('message_type'), int),
    'app_badges': lambda d: isinstance(d.get('package'), str) and _re.match(r'^[A-Za-z]\w*(\.\w+)+$', d['package']) is not None
                            and isinstance(d.get('badgecount'), int) and d.get('hidden') in (0, 1),
    'samsung_weather_locations': lambda d: _str(d.get('COL_WEATHER_KEY')) and _str(d.get('COL_WEATHER_NAME'))
                                           and _ms_ok(d.get('COL_WEATHER_UPDATE_TIME')),
    'facebook_feed_stories': lambda d: _ms_ok(_int(d.get('fetched_at'))) and _str(d.get('feed_type')) and d.get('seen_state') in (0, 1),
    'facebook_feed_media': lambda d: d.get('dedup_key') is not None and _str(d.get('media_type')) and _str(d.get('media_id')),
    'boost_lines': lambda d: _str(d.get('subscriptionId')) and isinstance(d.get('msisdn'), (str, int)) and str(d['msisdn']).isdigit(),
    'boost_orders': lambda d: _str(d.get('id')) and _str(d.get('status')),
    'samsung_app_battery': lambda d: _ms_ok(d.get('app_start_time')) and _ms_ok(d.get('app_time'))
                                     and isinstance(d.get('fg_time'), int) and _re.fullmatch(r'\d{4,}', d.get('@table') or '') is not None,
    'samsung_app_daily': lambda d: isinstance(d.get('uid'), int) and _ms_ok(_int(d.get('@table'))),
    'samsung_screen_periods': lambda d: _ms_ok(d.get('start_time')) and _ms_ok(d.get('time', d.get('end_time')))
                                        and d.get('time', d.get('end_time')) >= d['start_time'] and isinstance(d.get('screen_on_time'), int),
    'samsung_process_cpu': lambda d: _ms_ok(d.get('start_time')) and _str(d.get('process_name')) and isinstance(d.get('pid'), int),
    'samsung_device_care_events': lambda d: _ms_ok(d.get('start_time') or d.get('detect_time')),
    'whatsapp_link_previews': lambda d: isinstance(d.get('message_row_id'), int) and isinstance(d.get('url'), str) and '.' in d['url'],
    'whatsapp_edits': lambda d: isinstance(d.get('message_row_id'), int) and _ms_ok(d.get('edited_timestamp'))
                                and _re.fullmatch(r'[0-9A-Fa-f-]{12,}', str(d.get('original_key_id'))) is not None,
    'whatsapp_channel_messages': lambda d: isinstance(d.get('message_row_id'), int) and isinstance(d.get('chat_row_id'), int)
                                           and isinstance(d.get('server_message_id'), int),
    'saved_password_sites': lambda d: _str(d.get('idx_origin')) and isinstance(d.get('idx_username'), str),
    'app_digests': lambda d: isinstance(d.get('package_name'), str) and _re.match(r'^[A-Za-z]\w*(\.\w+)+$', d['package_name']) is not None
                             and isinstance(d.get('digest_sha256'), str) and _re.fullmatch(r'[0-9a-f]{64}', d['digest_sha256']) is not None,
    'snapchat_cache_entries': lambda d: isinstance(d.get('journal_id'), int) and _str(d.get('key'))
                                        and _ms_ok(d.get('last_update_time')) and isinstance(d.get('total_size'), int),
    'snapchat_cache_journals': lambda d: isinstance(d.get('path'), str) and '/file_manager/' in d['path'],
    'google_messages': lambda d: isinstance(d.get('conversation_id'), int)      # sender_id is NULL once its contact entry is deleted
                                 and isinstance(d['self_id'] if d.get('sender_id') is None else d['sender_id'], int)
                                 and (_ms_ok(d.get('received_timestamp')) or _ms_ok(d.get('sent_timestamp'))),
    'google_message_parts': lambda d: isinstance(d.get('message_id'), int) and _str(d.get('content_type'))
                                      and '/' in d['content_type'],
    'google_message_conversations': lambda d: isinstance(d.get('sms_thread_id'), int) and _ms_ok(d.get('sort_timestamp')),
    'samsung_message_parts': lambda d: isinstance(d.get('message_id'), int) and _str(d.get('content_type'))
                                       and '/' in d['content_type'],
    'samsung_app_usage_log': lambda d: cupa_time(d.get('mTime')) is not None and d.get('app_mAppEvent') in CUPA_EVENT
                                       and _str(d.get('app_mAppName')),
    'samsung_si_apps': lambda d: _str(d.get('col_app_name')) and str(d.get('col_app_uid')).isdigit(),
    'samsung_gallery_stories': lambda d: _str(d.get('title')) and _ms_ok(d.get('start_time'))
                                         and isinstance(d.get('media_count'), int),
    'google_contact_index': lambda d: isinstance(d.get('contact_id'), int) and _str(d.get('display_name')),
    'google_contact_index_values': lambda d: isinstance(d.get('contact_id'), int) and (
        _str(d.get('email')) and '@' in d['email'] if d.get('@table') == 'emails' else _str(d.get('phone')) and '@' not in d['phone']),
    'samsung_routines': lambda d: _str(d.get('name')) and isinstance(d.get('is_running'), int),
    'samsung_routine_parts': lambda d: isinstance(d.get('routine_id'), int)
                                       and (_str(d.get('action_tag')) or _str(d.get('condition_tag'))),
    'samsung_cloud_sync': lambda d: _str(d.get('name')) and _str(d.get('authority')) and d.get('auto_sync') in (0, 1, -1),
    'notification_log': lambda d: _ms_ok(d.get('event_time_ms')) and d.get('event_type') in NOTIFICATION_EVENTS
                                  and isinstance(d.get('pkg'), str) and isinstance(d.get('key'), str) and '|' in d['key'],
    'samsung_notes_db': lambda d: isinstance(d.get('UUID'), str) and isinstance(d.get('filePath'), str)
                                  and 'samsung.android.app.notes' in d['filePath'],
    'samsung_notes_folders': lambda d: isinstance(d.get('UUID'), str) and isinstance(d.get('displayName'), str),
    'call_log': lambda d: _ms_ok(d.get('date')) and d.get('type') in CALL_TYPES and isinstance(d.get('number'), str)
                          and d.get('m_content') is None and d.get('logtype') not in (300, 400, 500),
    'samsung_message_log': lambda d: _ms_ok(d.get('date')) and isinstance(d.get('number'), str)
                                     and (d.get('m_content') is not None or d.get('logtype') == 300),
    'sms': lambda d: _ms_ok(d.get('date')) and _str(d.get('address')),
    'contacts': lambda d: _str(d.get('display_name')),
    'contact_data': lambda d: isinstance(d.get('raw_contact_id'), int) and isinstance(d.get('mimetype_id'), int),
    'contact_mimetypes': lambda d: isinstance(d.get('mimetype'), str) and d['mimetype'].startswith('vnd.'),
    'whatsapp_contacts': lambda d: isinstance(d.get('jid'), str) and d['jid'].endswith(('@s.whatsapp.net', '@g.us', '@broadcast')),
    'whatsapp_messages': lambda d: _ms_ok(d.get('timestamp')),
    'whatsapp_jids': lambda d: isinstance(d.get('raw_string'), str) and isinstance(d.get('server'), str)
                               and d['server'] in d['raw_string'],
    'whatsapp_chats': lambda d: isinstance(d.get('jid_row_id'), int) and d.get('hidden') in (0, 1, None)
                                and (d.get('created_timestamp') is None or _ms_ok(d['created_timestamp'])),
    'viber_contacts': lambda d: _phone(d.get('number')),
    'viber_messages': lambda d: _ms_ok(d.get('msg_date')) and d.get('send_type') in (0, 1),
    'instagram_time_in_app': lambda d: _s_ok(d.get('start_walltime')) and _s_ok(d.get('end_walltime')),
    'zello_history': lambda d: _ms_ok(d.get('ts')) and d.get('incoming') in (0, 1),
    'evernote_notes': lambda d: _ms_ok(d.get('created')) and isinstance(d.get('guid'), str),
    'evernote_notebooks': lambda d: isinstance(d.get('guid'), str) and isinstance(d.get('name'), str),
    'evernote_attachments': lambda d: isinstance(d.get('note_guid'), str) and isinstance(d.get('mime'), str),
    'evernote_messages': lambda d: _ms_ok(d.get('sent_at')) and isinstance(d.get('message_thread_id'), int),
    'evernote_identities': lambda d: d.get('contact_type') is not None and d.get('contact_id') is not None,
    'vault_media': lambda d: isinstance(d.get('uid'), str) and isinstance(d.get('file_path'), str),
    'vault_albums': lambda d: isinstance(d.get('uid'), str) and isinstance(d.get('bucket_id'), str),
    'viber_participants': lambda d: isinstance(d.get('participant_info_id'), int),
    'browser_history': lambda d: isinstance(d.get('url'), str) and '://' in d['url'] and (_wk_ok(d.get('last_visit_time')) or d.get('last_visit_time') == 0),
    'browser_visits': lambda d: _wk_ok(d.get('visit_time')) and isinstance(d.get('url'), int),
    'browser_downloads': lambda d: _wk_ok(d.get('start_time')) and _str(d.get('target_path')),
    'browser_download_urls': lambda d: isinstance(d.get('id'), int) and isinstance(d.get('url'), str) and '://' in d['url'],
    'browser_cookies': lambda d: _wk_ok(d.get('creation_utc')) and _str(d.get('host_key')) and isinstance(d.get('name'), str),
    'browser_favicon_pages': lambda d: isinstance(d.get('page_url'), str) and '://' in d['page_url'],
    'browser_search_terms': lambda d: _str(d.get('term')) and isinstance(d.get('url_id'), int)
                                       and isinstance(d.get('normalized_term'), str)
                                       and d['normalized_term'] == d['term'].lower(),     # Chrome stores both
    'calendar_events': lambda d: _ms_ok(d.get('dtstart')) and _str(d.get('title')),
    'launcher_shortcuts': lambda d: _str(d.get('title')) and isinstance(d.get('intent'), str) and '#Intent' in d['intent'],
    'android_accounts': lambda d: _str(d.get('name')) and isinstance(d.get('type'), str)
                                  and _re.fullmatch(r'[A-Za-z]\w*(\.\w+)+', d['type']) is not None
                                  and 'account_name' not in d,
    'wifi_networks': lambda d: isinstance(d.get('CONFIG_KEY'), str) and d['CONFIG_KEY'].startswith('"'),
    'wifi_locations': lambda d: isinstance(d.get('latitude_major'), (int, float)) and -90 <= d['latitude_major'] <= 90
                                and isinstance(d.get('longitude_major'), (int, float)),
    'wifi_toggle_history': lambda d: _ms_ok(d.get('time_stamp')) and _str(d.get('package_name')),
    'app_usage_events': lambda d: _ms_ok(d.get('timeStamp')) and isinstance(d.get('eventType'), int) and 0 <= d['eventType'] < 256,
    'device_power_history': lambda d: _ms_ok(d.get('start_time')) and _ms_ok(d.get('end_time')),
    'samsung_routines_history': lambda d: _ms_ok(d.get('timestamp')) and _str(d.get('name'))
                                          and '[ACTION_BOOT_COMPLETED]' in d['name'],
    'calendars': lambda d: _str(d.get('calendar_displayName')),
    'media_files': lambda d: isinstance(d.get('_data'), str) and d['_data'].startswith('/') and _s_ok(d.get('date_added')),
}


def _matches(cands, ncols, source=''):
    """Artifact specs that fit any candidate table of a row, best-fitting candidate first.
    Required columns must lie inside the stored record (not only in a longer, later schema)."""
    for table, cols, alias in cands:
        for spec in ARTIFACTS:
            named = table in spec['tables'] or (
                # tables named after a value (a UID, a day): the name is the value only when the row was read from
                # its own database's b-tree; a page or record carved by layout fits every such table
                len(cands) == 1 and str(source).startswith('rebuilt file ') and any(_re.fullmatch(pat, table or '') for pat in spec.get('table_patterns', ())))
            if named and all(c in cols[:ncols] for c in spec['need']):
                yield spec, table, cols, alias


def parse(labelled):
    """labelled: output of schema_match.label_rows(). Returns {artifact_name: [rows]}.
    Every table a row fits is considered, so a small table that ties with look-alikes still parses."""
    out, seen, others, homes = {}, {}, {}, {}
    for r, _best, _cols, _alts, _alias, cands in labelled:
        for spec, table, cols, alias in _matches(cands, r['ncols'], r.get('source')):
            vals = dict(zip(cols, r['values']))
            vals['@table'] = table                       # a field source: the table's own name
            for name, flag in zip(cols, alias):          # INTEGER PRIMARY KEY lives in the rowid
                if flag:
                    vals[name] = r['rowid']
            if not VALIDATORS.get(spec['name'], lambda d: True)(vals):
                continue
            if not _from_db(r.get('source'), spec['db']):
                continue                                 # a page of another database that happens to fit the layout
            if spec.get('db_only') and not _known_db(r.get('source')):
                continue                                 # common table name: only rows known to come from the database
            alts =[t for t, *_ in cands if t != table][:5]
            row = dict(offset=r['offset'], source=r.get('source', 'carved SQLite page'),
                       source_table=table, rowid=r['rowid'],
                       other_possible_tables=', '.join(alts))
            for outname, src, conv in spec['fields']:
                v = (vals if src == '@row' else vals.get(src)) if src else None
                row[outname] = conv(v) if conv else v
            # a record carved by table layout has no rowid (it is stored outside the record): it is the
            # same record as an identical one with a rowid, but two rows with different rowids are not
            byrowid = {'rowid'} | {o for o, src, _c in spec['fields'] if src and src in
                                   {n for n, f in zip(cols, alias) if f}}
            key = (spec['name'],) + tuple((k, str(v)) for k, v in row.items()
                                          if k not in ('offset', 'other_possible_tables', 'source') and k not in byrowid)
            # Chromium keeps microseconds and times are shown to the millisecond: compare them as stored
            key += tuple(str(vals.get(src)) for _o, src, conv in spec['fields'] if conv in (ms, sec, webkit))
            # where the record's header is: a search by table layout gives that, a page gives the cell's start before it
            place = r['offset'] + r.get('lead', 0) if isinstance(r['offset'], int) else None
            more = {q: q for q in r.get('also_at', ())}  # other places a search by table layout found it
            held = next((x for x in seen.get(key, ()) if place in others[id(x)][1]), None) if r['rowid'] is None else None
            if held is not None:                         # the same bytes, already read from their page
                for q, o in more.items():
                    others[id(held)][1].setdefault(q, o)
                break
            # a row whose file is not known takes the database of the first known copy joined to it, so identical rows
            # of two users' databases never meet in it
            same = next((x for x in seen.get(key, ()) if _may_be_same_db(homes.get(id(x), x['source']), row['source'])
                         and (x['rowid'] is None or row['rowid'] is None or x['rowid'] == row['rowid'])), None)
            if same is not None:                         # same record found again in another copy
                if _known_db(row['source']) and not _known_db(homes.get(id(same), same['source'])):
                    homes[id(same)] = row['source']
                for q, o in [(place, row['offset'])] + list(more.items()):
                    others[id(same)][1].setdefault(q, o)
                if same['rowid'] is None and row['rowid'] is not None:
                    for k in byrowid:
                        same[k] = row[k]
                break
            others[id(row)] = (row, {**more, place: row['offset']})
            row['all_columns'] = json.dumps({k: v for k, v in vals.items() if v not in (None, '') and k != '@table'},
                                            ensure_ascii=False, default=str)[:4000]
            seen.setdefault(key, []).append(row)
            out.setdefault(spec['name'], []).append(row)
            break
    for row, places in others.values():          # Copies = distinct places in the dump the row was found
        row['other_offsets'] = _offsets_text({o for o in places.values() if o != row['offset']})
        row['copies'], row['_places'] = len(places), set(places)
    return out


OTHER_OFFSETS_MAX = 10


def _offsets_text(offs):
    """Dump offsets (hex) of the other copies of a row, lowest first, at most OTHER_OFFSETS_MAX."""
    offs = sorted(o for o in offs if isinstance(o, int))
    text = ', '.join('0x%X' % o for o in offs[:OTHER_OFFSETS_MAX])
    return (text + ' (+%d more)' % (len(offs) - OTHER_OFFSETS_MAX)) if len(offs) > OTHER_OFFSETS_MAX else text or None


def field_names(name):
    cols = []
    for spec in ARTIFACTS:
        if spec['name'] == name:
            cols += [f[0] for f in spec['fields'] if f[0] not in cols]
    return ['source', 'source_table', 'rowid'] + cols + ['copies', 'other_offsets', 'other_possible_tables', 'all_columns']


class _Lookup:
    """Join values by key, scoped to the database the row came from. For a row from a known database, the rows
    considered are those of the same database or, when it has none and no other known database has any, those whose
    database is not known; for a row whose database is not known, all rows. same_db: only rows of the same known
    database, and nothing for a row whose database is not known (a loose page could be any database's). A database's
    rebuilt rows go before older versions of them from its log. A value is given only when the rows considered all
    agree on it; otherwise None."""

    def __init__(self, rows, key, val, same_db=False):
        self.by, self.dbs, self.name, self.same_db = {}, set(), _known_db, same_db
        for r in rows:
            k = r.get(key)
            v = val(r) if callable(val) else r.get(val)
            if k is None or v is None:
                continue
            db = self.name(r.get('source'))
            if same_db and db is None:
                continue
            self.dbs.add(db)
            self.by.setdefault(k, {}).setdefault(db, {}).setdefault(str(r.get('source')).startswith('rebuilt file '), set()).add(v)

    def get(self, source, k):
        per = self.by.get(k)
        if not per:
            return None
        db = self.name(source)
        if self.same_db:
            v = per.get(db) if db is not None else None
            vals = (v.get(True) or v[False]) if v else ()
            return next(iter(vals)) if len(vals) == 1 else None
        best = {d: v.get(True) or v[False] for d, v in per.items()}
        if db is None:
            vals = set().union(*best.values())
        else:
            vals = best.get(db) or (best.get(None) if self.dbs <= {db, None} else None) or ()
        return next(iter(vals)) if len(vals) == 1 else None


def _known_db(source):
    """The database path of a source when it names one, else None. A record found by its table's layout in memory whose
    file is not known names only the database whose layout it fits, which is not where it was found: None."""
    if isinstance(source, str) and 'its file is not known' in source:
        return None
    p = _db(source)
    return _re.sub(r'(-wal|-journal)$', '', p) if isinstance(p, str) and p.startswith('/') else None


def _db_user(source):
    """The Android user whose storage holds the database a source names, or None."""
    x = _re.match(r'/data/(?:data|user(?:_de)?/(\d+))/', _known_db(source) or '')
    return int(x.group(1) or 0) if x else None


def known_db(source):
    """The database path a row's source names, or None (a loose page, or a layout several databases share)."""
    return _known_db(source)


OLDER = ('page replaced later', 'earlier WAL generation', 'commit not seen', 'not shown to be the current version')


def _current(rows, parent):
    """One version of each child row for a join, so that a parent never shows an old and a new value together as if both
    were current: rows of one known database, table and row id that point to the same parent (field parent) are versions
    of one row, kept once: the rebuilt database's version first, then one with no mark of an older or uncommitted version,
    else the first found. A row id reused for another parent after a delete is another row. Rows with no row id or no
    known database pass."""
    rank = lambda r: (not str(r.get('source') or '').startswith('rebuilt file '),
                      any(x in str(r.get('source') or '') for x in OLDER))
    out, seen = [], set()
    for r in sorted(rows, key=rank):
        db = _known_db(r.get('source'))
        if db is not None and r.get('rowid') is not None:
            key = (db, r.get('source_table'), r['rowid'], r.get(parent))
            if key in seen:
                continue
            seen.add(key)
        out.append(r)
    return out


def _scope(row):
    """Join scope of a row: the database it was read from, or, when that is not known (a loose page could be any
    database's), the row alone, so it joins with nothing."""
    return _known_db(row.get('source')) or ('loose', id(row))


def _part_versions(ps):
    """One version of each part for its message, and the other versions apart. A part row can be in RAM more than once
    with different values (an older copy in the -wal, a page not yet written back): the version read from the rebuilt
    database is kept with the message, else the first found; the rest are not joined to it, since a message made of
    two versions of one part never existed."""
    keep, other, chosen = [], [], {}
    for p in sorted(ps, key=lambda p: not str(p.get('source') or '').startswith('rebuilt file ')):
        if p.get('rowid') is None:
            keep.append(p)
            continue
        first = chosen.setdefault(p['rowid'], p)
        if first is p:
            keep.append(p)
        elif (p.get('text'), p.get('content_type'), p.get('file_name'), p.get('uri')) != \
                (first.get('text'), first.get('content_type'), first.get('file_name'), first.get('uri')):
            other.append(p)
    return keep, other


def _parts_to_messages(parsed, table, parts, conv_key, make):
    """Add the text and attachments of message parts to their messages (same known database, part.message_id = message
    rowid, and the same conversation when both name one). A part whose message was not recovered, or whose database is
    not known (a loose page could be any database's), becomes a row of its own, made by make(part); loose parts are
    grouped only with parts of the same message and conversation on the same page of memory. Another version of a part
    already joined (see _part_versions) becomes a row of its own too."""
    def key(p):
        db = _known_db(p['source'])
        return (db, p['message_id'], p.get(conv_key)) if db else (None, p['offset'] >> 12, p['message_id'], p.get(conv_key))

    def is_text(p):
        return p['text'] and str(p['content_type']).startswith('text/')

    def files_of(ps):
        return [p.get('file_name') or p.get('uri') or p['content_type'] for p in ps
                if not str(p['content_type']).startswith('text/')]

    def own_row(ps, version=False):
        p = ps[0]
        row = {k: None for k in field_names(table)}
        row.update(offset=p['offset'], source=p['source'], source_table='parts', copies=p.get('copies'),
                   other_offsets=p.get('other_offsets'), rowid=None)
        row.update(make(p))
        if version:                              # its message was recovered, with another version of this part
            row['stored_as'] = 'another version of part %s of message %s' % (p['rowid'], p['message_id'])
        row['text'] = '\n'.join(dict.fromkeys(x['text'] for x in ps if is_text(x))) or None
        if 'attachments' in row:
            row['attachments'] = '; '.join(dict.fromkeys(str(f) for f in files_of(ps))) or None
        if row['text'] or row.get('attachments'):
            parsed.setdefault(table, []).append(row)

    by_msg = {}
    for p in parts:
        by_msg.setdefault(key(p), []).append(p)
    used, others = set(), {}                     # the same part version can reach several versions of one message
    for m in parsed.get(table, []):
        db = _known_db(m['source'])
        if not db:
            continue
        ks = [k for k in ((db, m['rowid'], m.get(conv_key)), (db, m['rowid'], None)) if k in by_msg]
        if m.get(conv_key) is None:
            ks = [k for k in by_msg if k[0] == db and k[1] == m['rowid']]
        ps, other = _part_versions([p for k in dict.fromkeys(ks) for p in by_msg[k]])
        if not ps:
            continue
        used.update(ks)
        others.update((id(p), p) for p in other)
        text = [p['text'] for p in ps if is_text(p)]
        files = files_of(ps)
        if text and not m.get('text'):
            m['text'] = '\n'.join(dict.fromkeys(text))
        if files and 'attachments' in m:
            m['attachments'] = '; '.join(dict.fromkeys(str(f) for f in files))
    for k, ps in by_msg.items():
        if k in used:
            continue
        ps, other = _part_versions(ps)
        own_row(ps)
        for p in other:
            own_row([p])
    for p in others.values():
        own_row([p], version=True)

# Device owner's profile ("Me" card): contacts provider keeps it in profile.db (Samsung: profile_sa.db), with
# raw contact ids from ContactsContract.Profile.MIN_ID = Long.MAX_VALUE - Integer.MAX_VALUE upwards
PROFILE_MIN_ID = 9223372034707292160
PROFILE_DB = _re.compile(r'/profile(_sa)?\.db(-wal|-journal)?$')
CONTACT_TYPES = {                                   # ContactsContract.CommonDataKinds *.TYPE_* (data2)
    'phone': {1: 'home', 2: 'mobile', 3: 'work', 4: 'work fax', 5: 'home fax', 6: 'pager', 7: 'other', 12: 'main', 17: 'work mobile'},
    'email': {1: 'home', 2: 'work', 3: 'other', 4: 'mobile'},
    'contact_event': {1: 'anniversary', 2: 'other', 3: 'birthday'},
    'postal-address': {1: 'home', 2: 'work', 3: 'other'},
}


def _contact_type(kind, v):
    """The type of a phone, email, address or event (data2, often stored as text), by Android's numbers."""
    if kind not in CONTACT_TYPES:
        return None
    v = _int(v)
    return CONTACT_TYPES[kind].get(v, v)


def _owner_row(r, contact_id):
    return (isinstance(contact_id, int) and contact_id >= PROFILE_MIN_ID) or bool(PROFILE_DB.search(_known_db(r.get('source')) or ''))


def resolve(parsed):
    """Cross-table joins that make the output readable. Adds contact_details; fills Viber senders."""
    mt = _Lookup(parsed.get('contact_mimetypes', []), 'rowid', 'mimetype', same_db=True)
    # the owner's profile database keeps its own mimetype numbers
    prof_mt = _Lookup([m for m in parsed.get('contact_mimetypes', []) if PROFILE_DB.search(_known_db(m.get('source')) or '')],
                      'rowid', 'mimetype', same_db=True)
    names = _Lookup(parsed.get('contacts', []), 'rowid', 'display_name', same_db=True)
    details, owner = [], []
    for d in parsed.get('contact_data', []):
        is_owner = _owner_row(d, d['raw_contact_id'])
        mime = (prof_mt.get(d['source'], d['mimetype_id']) if is_owner else None) or mt.get(d['source'], d['mimetype_id'])
        kind = mime.rsplit('/', 1)[-1].replace('_v2', '') if mime else 'mimetype %s' % d['mimetype_id']
        details.append(dict(offset=d['offset'], contact=names.get(d['source'], d['raw_contact_id']),
                            raw_contact_id=d['raw_contact_id'], kind=kind,
                            value=d['data1'], label=d['data3'] if kind == 'phone' else d['data2'],
                            device_owner='yes' if is_owner else None, source=d['source'], copies=d['copies'],
                            other_offsets=d['other_offsets']))
        if is_owner and not kind.startswith(('photo', 'coreapp', 'group_membership', 'contact_event_status')):
            owner.append(dict(offset=d['offset'], name=names.get(d['source'], d['raw_contact_id']), kind=kind, value=d['data1'],
                              type=_contact_type(kind, d['data2']), custom_label=d['data3'] if kind in ('phone', 'email') else None,
                              raw_contact_id=d['raw_contact_id'], source=d['source'], copies=d['copies'],
                              other_offsets=d['other_offsets']))
    for c in parsed.get('contacts', []):
        # another user's profile can use the same id: only this database's rows show the name is already listed
        if _owner_row(c, c['rowid']) and not any(o['raw_contact_id'] == c['rowid'] and
                                                 _known_db(o['source']) == _known_db(c['source']) for o in owner):
            owner.append(dict(offset=c['offset'], name=c['display_name'], kind='name', value=c['display_name'], type=None,
                              custom_label=None, raw_contact_id=c['rowid'], source=c['source'], copies=c['copies'],
                              other_offsets=c['other_offsets']))
    details.sort(key=lambda r: (str(r['contact']), r['kind']))
    owner.sort(key=lambda r: (str(r['name']), r['kind'] != 'name', r['kind']))
    parsed['contact_details'] = details
    parsed['device_owner_profile'] = owner

    part = _Lookup(parsed.get('viber_participants', []), 'rowid', 'participant_info_id', same_db=True)
    info = _Lookup(parsed.get('viber_contacts', []), 'rowid',
                   lambda r: (r['number'], r['display_name'] or r['viber_name'] or r['contact_name']), same_db=True)
    for m in parsed.get('viber_messages', []):
        pi = info.get(m['source'], part.get(m['source'], m['participant_id']))
        if pi:
            m['sender_number'], m['sender_name'] = pi

    # Chromium: visits.url -> urls.id, downloads.id -> first URL of its chain, within the same database
    urls = _Lookup(parsed.get('browser_history', []), 'rowid', lambda u: (u['url'], u['title']), same_db=True)
    for v in parsed.get('browser_visits', []):
        v['url'], v['title'] = urls.get(v['source'], v['url_id']) or (None, None)
        if isinstance(v['visit_duration_s'], int):
            v['visit_duration_s'] = round(v['visit_duration_s'] / 1e6, 1)
    first = {}
    for c in parsed.get('browser_download_urls', []):
        k = _scope(c), c['download_id']
        first[k] = min(first.get(k, c['chain_index'] or 0), c['chain_index'] or 0)
    chain = _Lookup([c for c in parsed.get('browser_download_urls', [])
                     if (c['chain_index'] or 0) == first[_scope(c), c['download_id']]], 'download_id', 'url', same_db=True)
    for d in parsed.get('browser_downloads', []):
        d['url'] = chain.get(d['source'], d['rowid'])

    # MMS: addr.msg_id -> pdu._id (same database)
    who = {}
    for a in _current(parsed.get('mms_addresses', []), 'msg_id'):
        lst = who.setdefault((_scope(a), a['msg_id']), {}).setdefault(a['kind'], [])
        if a['address'] not in lst:
            lst.append(a['address'])
    for mm in parsed.get('mms', []):
        w = who.get((_scope(mm), mm['rowid']), {})
        mm['from'] = '; '.join(w.get('from', [])) or None
        mm['to'] = '; '.join(w.get('to', []) + w.get('cc', []) + w.get('bcc', [])) or None

    # Samsung Messages: text from the SMS row it points to (content://sms/<id>) in the same Android user's mmssms.db;
    # conversation name or snippet
    sms_by_id = {}
    for r in parsed.get('sms', []):
        if str(_known_db(r['source']) or '').rsplit('/', 1)[-1] == 'mmssms.db':
            sms_by_id.setdefault(_db_user(r['source']), []).append(r)
    sms_by_id = {u: _Lookup(rows, 'rowid', lambda r: (r.get('body'),)) for u, rows in sms_by_id.items()}
    conv = _Lookup(parsed.get('samsung_conversations', []), 'rowid', lambda c: c['name'] or c['snippet'], same_db=True)
    for mm in parsed.get('samsung_messages', []):
        uri = mm.get('stored_as') or ''
        if isinstance(uri, str) and uri.startswith('content://sms/') and uri[14:].isdigit():
            user = _db_user(mm['source'])
            found = {x.get(None, int(uri[14:])) for u, x in sms_by_id.items() if user is not None and u == user} - {None}
            if len(found) == 1:
                mm['text'] = found.pop()[0]
        mm['conversation'] = conv.get(mm['source'], mm['conversation_id']) or mm.get('conversation')
    # Samsung Messages: text and attachments from Samsung's own parts table (message_content.db), for messages with no
    # SMS row; parts whose message row was not recovered are listed on their own
    _parts_to_messages(parsed, 'samsung_messages', parsed.pop('samsung_message_parts', []), conv_key='conversation_id',
                       make=lambda p: dict(conversation_id=p['conversation_id'], kind=None,
                                           conversation=conv.get(p['source'], p['conversation_id']),
                                           stored_as='part of message %s (message row not recovered)' % p['message_id']))

    # Google Messages: direction, text and attachments, conversation name
    gconv = _Lookup(parsed.get('google_message_conversations', []), 'rowid', lambda c: (c['name'], c['number']), same_db=True)
    for g in parsed.get('google_messages', []):
        known = g['sender_id'] is not None and g['self_id'] is not None
        g['direction'] = ('sent' if g['sender_id'] == g['self_id'] else 'received') if known else None
        uri = str(g.get('stored_as') or '')
        g['kind'] = 'SMS' if uri.startswith('content://sms/') else 'MMS' if uri.startswith('content://mms/') else None
    _parts_to_messages(parsed, 'google_messages', parsed.pop('google_message_parts', []), conv_key='conversation_id',
                       make=lambda p: dict(time_utc=p['time_utc'], conversation_id=p['conversation_id'],
                                           stored_as='part of message %s (message row not recovered)' % p['message_id']))
    for g in parsed.get('google_messages', []):
        c = gconv.get(g['source'], g.get('conversation_id'))
        if c:
            name, number = c
            g['conversation'] = ' '.join(x for x in (name, '(%s)' % number if number and number != name else '') if x)

    # Keystore: key properties from KeyMint tags; creation date; owner user and app number
    params = {}
    for r in _current(parsed.get('keystore_parameters', []), 'key_id'):
        params.setdefault((_scope(r), r['key_id']), []).append((r['tag'], r['value']))
    meta = _Lookup([r for r in parsed.get('keystore_metadata', []) if r['tag'] == KS_CREATION_META and isinstance(r['value'], int)],
                   'key_id', 'value', same_db=True)
    for kk in parsed.get('keystore_keys', []):
        ps = params.get((_scope(kk), kk['key_id']), [])
        get = lambda t, ps=ps: [v for tg, v in ps if tg == t]
        alg = get(KM_ALGORITHM_TAG)
        kk['algorithm'] = KM_ALGORITHM.get(alg[0], alg[0]) if alg else None
        size = get(KM_KEY_SIZE_TAG)
        kk['key_size'] = size[0] if size else None
        kk['purposes'] = ', '.join(sorted({str(KM_PURPOSE.get(v, v)) for v in get(KM_PURPOSE_TAG)})) or None
        if get(KM_USER_SECURE_ID_TAG):
            t = get(KM_AUTH_TIMEOUT_TAG)
            kk['needs_user_auth'] = 'yes (lock screen or biometric%s)' % (', valid %s s' % t[0] if t else ', each use')
        elif get(KM_NO_AUTH_TAG):
            kk['needs_user_auth'] = 'no'
        if get(KM_UNLOCKED_DEVICE_TAG):
            kk['needs_user_auth'] = ((kk['needs_user_auth'] or '') + '; device must be unlocked').lstrip('; ')
        org = get(KM_ORIGIN_TAG)
        kk['origin'] = KM_ORIGIN.get(org[0], org[0]) if org else None
        # two creation dates: Keystore's own (keymetadata) and the key's KeyMint CREATION_DATETIME tag; they can differ
        kk['created_utc'] = ms(meta.get(kk['source'], kk['key_id']))
        tag = get(KM_CREATION_TAG)
        kk['creation_tag_utc'] = ms(tag[0]) if tag else None
        if kk['owner'] == 'app' and isinstance(kk['uid_or_namespace'], int):
            kk['user'], kk['app_uid'] = divmod(kk['uid_or_namespace'], 100000)

    # Calendar events: the calendar each belongs to (Calendars._id of the same database)
    cals = _Lookup(parsed.get('calendars', []), 'rowid', lambda c: (c['name'], c['account']), same_db=True)
    for e in parsed.get('calendar_events', []):
        e['calendar'], e['calendar_account'] = cals.get(e['source'], e['calendar_id']) or (None, None)

    # Samsung Routines logs Android's boot-completed broadcast, once per component: one row per restart
    boots = []
    for r in sorted(parsed.get('samsung_routines_history', []), key=lambda r: r['time_utc']):
        if boots and _seconds_apart(boots[-1]['time_utc'], r['time_utc']) <= 60:
            boots[-1]['hits'] += 1
            boots[-1]['other_offsets'] = ' '.join(x for x in (boots[-1]['other_offsets'], '0x%X' % r['offset']) if x)
        else:
            boots.append(dict(offset=r['offset'], time_utc=r['time_utc'], item='Android finished starting',
                              value='ACTION_BOOT_COMPLETED', meaning='boot-completed broadcast received by Samsung Routines',
                              evidence='Samsung Routines log (routine.db, routine_history), %s' % r['source'],
                              hits=1, other_offsets=r.get('other_offsets') or ''))
    parsed['boot_history'] = boots

    # auth tokens: the account each belongs to (accounts._id of the same database)
    accs = _Lookup(parsed.get('android_accounts', []), 'rowid', lambda a: (a['account'], a['account_type']), same_db=True)
    for t in parsed.get('account_authtokens', []):
        t['account'], t['account_type'] = accs.get(t['source'], t['account_id']) or (None, None)

    # Telegram: one row per saved file, with the chat and message it came from where the same file_to_path.db (there is
    # one for each account) records it
    tg_files = parsed.get('telegram_file_paths', [])
    by_path = {}
    for f in tg_files:
        by_path.setdefault((_scope(f), f['path']), f)
    for d in parsed.pop('telegram_file_dialogs', []):
        f = by_path.get((_scope(d), d['path']))
        if f is not None and f['dialog_id'] is None:
            f.update(dialog_id=d['dialog_id'], chat=d['chat'], message_id=d['message_id'], message_type=d['message_type'])
        elif f is None or f['dialog_id'] != d['dialog_id'] or f['message_id'] != d['message_id']:
            tg_files.append(d)
            by_path.setdefault((_scope(d), d['path']), d)
    parsed['telegram_file_paths'] = tg_files

    # Facebook feed: the photos of each story (home_stories_media, by dedup key); the account from the file name
    media = {}
    for x in _current(parsed.pop('facebook_feed_media', []), 'dedup_key'):
        media.setdefault((_scope(x), str(x['dedup_key'])), []).append(x['url'])
    for st in parsed.get('facebook_feed_stories', []):
        urls = list(dict.fromkeys(media.get((_scope(st), str(st['dedup_key'])), [])))
        st['media_count'] = len(urls) or None
        st['media_urls'] = '\n'.join(urls) or None
        u = _re.search(r'ssus\.(\d+)\.android_facebook_newsfeed_db', _known_db(st['source']) or '')
        st['facebook_user_id'] = u.group(1) if u else None

    # Snapchat cache: the category of each entry from its journal (journal.path names the cache folder)
    folders = _Lookup(parsed.pop('snapchat_cache_journals', []), 'rowid', 'path', same_db=True)
    for e in parsed.get('snapchat_cache_entries', []):
        f = folders.get(e['source'], e['journal_id'])
        e['cache_folder'] = f
        e['category'] = f.rsplit('/', 1)[-1] if f else (e['key'].split('.', 1)[1] if '.' in str(e['key']) else None)

    # Samsung Smart Insights: the previous apps' names from the app table of the same database
    si = _Lookup(parsed.pop('samsung_si_apps', []), 'rowid', 'app', same_db=True)
    for u in parsed.get('samsung_app_usage_log', []):
        for out, src in (('previous_app', 'last_app_id'), ('second_previous_app', 'second_last_app_id'),
                         ('third_previous_app', 'third_last_app_id')):
            u[out] = si.get(u['source'], u.get(src))

    # Google contact index: each phone and email with its label, from the phones and emails tables
    vals = {}
    for v in _current(parsed.pop('google_contact_index_values', []), 'contact_id'):
        kind = 'email' if v['table'] == 'emails' else 'phone'
        x = (v.get('row') or {}).get(kind)
        if not x:
            continue
        vals.setdefault((_scope(v), v['contact_id'], kind), []).append('%s (%s)' % (x, v['label']) if v['label'] else x)
    for c in parsed.get('google_contact_index', []):
        for kind, col in (('phone', 'phone_numbers'), ('email', 'emails')):
            got = vals.get((_scope(c), c['contact_id'], kind))
            if got:                                  # keep numbers or addresses of the contact row the details lack
                kept = [e for e in (c.get(col) or '').split('; ') if e and not any(g == e or g.startswith(e + ' (') for g in got)]
                c[col] = '; '.join(dict.fromkeys(got + kept))

    # Samsung Routines: conditions and actions of each routine
    rparts = {}
    for p in _current(parsed.pop('samsung_routine_parts', []), 'routine_id'):
        rparts.setdefault((_scope(p), p['routine_id'], 'action' if p['action'] else 'condition'), []).append(
            ('not ' if p['negative'] == 'yes' else '') + (p['action'] or p['condition']))
    for r in parsed.get('samsung_routines', []):
        for kind, col in (('condition', 'conditions'), ('action', 'actions')):
            r[col] = '; '.join(dict.fromkeys(rparts.get((_scope(r), r['rowid'], kind), []))) or None

    # lock settings: what the lock type value means
    for r in parsed.get('lock_settings', []):
        note = LOCK_NOTES.get(r['name'], '')
        if r['name'] in ('lockscreen.password_type', 'lockscreen.password_type_alternate'):
            try:
                note = '%s: %s' % (note, LOCK_QUALITY.get(int(r['value']), r['value']))
            except (TypeError, ValueError):
                pass
        r['meaning'] = note

    # Gmail: attachment -> item_messages row -> message id; items row -> thread subject (same database)
    gm_msgs = _Lookup(parsed.get('gmail_messages', []), 'rowid', lambda m: (m['message_id'], m['items_row_id']), same_db=True)
    threads = _Lookup(parsed.get('gmail_threads', []), 'rowid', 'subject', same_db=True)
    for a in parsed.get('gmail_attachments', []):
        msg = gm_msgs.get(a['source'], a['message_row_id'])
        if msg:
            a['message_id'], a['subject'] = msg[0], threads.get(a['source'], msg[1])

    # Chromium autofill: names, e-mails and phones of a saved address share its guid
    for kind, col in (('browser_autofill_names', 'name'), ('browser_autofill_emails', 'email'),
                      ('browser_autofill_phones', 'phone')):
        by = {}
        for r in _current(parsed.get(kind, []), 'guid'):
            v = r.get('full_name') or ' '.join(x for x in (r.get('first_name'), r.get('last_name')) if x) \
                if kind == 'browser_autofill_names' else r.get('email') if col == 'email' else r.get('number')
            if v:
                by.setdefault((_scope(r), r['guid']), []).append(v)
        for p in parsed.get('browser_autofill_profiles', []):
            p[col] = '; '.join(dict.fromkeys(by.get((_scope(p), p['guid']), []))) or None

    # Samsung Notes: sdoc.categoryUUID -> category_tree.UUID; trash folder or a recycle-bin time = in trash
    folders = _Lookup(parsed.get('samsung_notes_folders', []), 'folder_uuid', 'name', same_db=True)
    for n in parsed.get('samsung_notes_db', []):
        n['folder'] = folders.get(n['source'], n['folder_uuid']) or n['folder_uuid']
        n['in_trash'] = 'yes' if str(n['folder_uuid']).startswith('trash') or n['moved_to_trash_utc'] else 'no'
        if not n['text']:
            n['text'] = n['content']

    # Photo vault: MediaFile.album_id -> Album.uid; bucket 'albums_decoy' is the decoy (fake PIN) vault
    kind = lambda b: 'decoy vault' if b and 'decoy' in b else 'main vault' if b else None
    albums = _Lookup(parsed.get('vault_albums', []), 'uid', 'name', same_db=True)
    buckets = _Lookup(parsed.get('vault_albums', []), 'uid', 'bucket_id', same_db=True)
    for a in parsed.get('vault_albums', []):
        a['vault_kind'] = kind(a.get('bucket_id'))
    for v in parsed.get('vault_media', []):
        v['album_name'] = albums.get(v['source'], v['album_id'])
        v['vault_kind'] = kind(buckets.get(v['source'], v['album_id']) or v.get('bucket_id'))

    # Evernote: messages.sender_id -> identities.user_id
    who = _Lookup(parsed.get('evernote_identities', []), 'user_id', 'name', same_db=True)
    for m in parsed.get('evernote_messages', []):
        m['sender'] = who.get(m['source'], m['sender_id']) or who.get(m['source'], str(m['sender_id']))

    # WhatsApp (2022+ schema): message.chat_row_id -> chat._id -> chat.jid_row_id -> jid._id
    jids = _Lookup(parsed.get('whatsapp_jids', []), 'rowid', 'raw_string', same_db=True)
    for ch in parsed.get('whatsapp_chats', []):
        ch['chat_jid'] = jids.get(ch['source'], ch['jid_row_id'])
    chats = _Lookup(parsed.get('whatsapp_chats', []), 'rowid', lambda ch: (ch['chat_jid'], ch['subject']), same_db=True)
    for m in parsed.get('whatsapp_messages', []):
        if m.get('chat_row_id') is not None and not m.get('chat_jid'):
            c = chats.get(m['source'], m['chat_row_id'])   # only from the same msgstore.db, when its chat row is unambiguous
            if c:
                m['chat_jid'], m['chat_subject'] = c

    # WhatsApp link previews, edits and channel messages: the message (by its row id in the same msgstore.db)
    msgs = {}
    for m in parsed.get('whatsapp_messages', []):
        if m['rowid'] is not None:
            msgs.setdefault((_known_db(m['source']), m['rowid']), []).append(m)
    def one(x):
        if _known_db(x['source']) is None:                 # a loose page: which msgstore.db it belongs to is not known
            return None
        c = msgs.get((_known_db(x['source']), x['message_id']), [])
        return c[0] if len({(m['time_utc'], m['text']) for m in c}) == 1 else None
    for x in parsed.get('whatsapp_link_previews', []):
        m = one(x)
        if m:
            x.update(time_utc=m['time_utc'], chat=m.get('chat_subject') or m.get('chat_jid'), direction=m['direction'],
                     message=m['text'])
    for x in parsed.get('whatsapp_edits', []):
        m = one(x)
        if m:
            for same in msgs[(_known_db(x['source']), x['message_id'])]:
                same['edited_utc'] = max(x['edited_utc'], same.get('edited_utc') or '')
        else:                                    # the message row was not in RAM, or two versions of it differ
            row = {k: None for k in field_names('whatsapp_messages')}
            row.update(edited_utc=x['edited_utc'], offset=x['offset'], source=x['source'], copies=x['copies'],
                       other_offsets=x['other_offsets'], rowid=x['message_id'])
            parsed.setdefault('whatsapp_messages', []).append(row)
    for x in parsed.get('whatsapp_channel_messages', []):
        m = one(x)
        c = chats.get(x['source'], x['chat_row_id'])
        if c:
            jid, subject = c
            x['channel'] = subject or jid
        if m:
            x.update(time_utc=m['time_utc'], text=m['text'])

    # Play Protect: the app an APK hash belongs to, from Google Play services' app digests
    digests = {}
    for a in parsed.get('app_digests', []):
        digests.setdefault(a['apk_sha256'], set()).add('%s (version %s)' % (a['package'], a['version_code']))
    for v in parsed.get('play_protect', []):
        v['app'] = ', '.join(sorted(digests.get(v['apk_sha256'], ()))) or None

    # Samsung Device Care: name the app of each UID from the package names these databases hold themselves
    name_uids(parsed, uid_names_from(parsed))
    return parsed


def _seconds_apart(a, b):
    """Seconds between two of the 'YYYY-MM-DD HH:MM:SS[.mmm]' times this module writes."""
    return abs((datetime.datetime.fromisoformat(b) - datetime.datetime.fromisoformat(a)).total_seconds())


def uid_names_from(parsed):
    """UID -> package or process names, from rows that pair them (CPU log, battery anomalies, overheating)."""
    names = {}
    for r in parsed.get('samsung_process_cpu', []):
        if isinstance(r['uid'], int) and r['uid'] >= 10000:
            names.setdefault(r['uid'], set()).add(r['process'].split(':')[0])
    for r in parsed.get('samsung_device_care_events', []):
        for u, a in zip(str(r['uid'] or '').split(', '), _re.findall(r'([^,(]+) \(', r['app'] or '') or [r['app']]):
            if u.isdigit() and int(u) >= 10000 and a:
                names.setdefault(int(u), set()).add(a.strip().split(':')[0])
    return names


def uid_names_from_processes(processes, command_lines):
    """UID -> app package, from the kernel's process list: the command line, else the name Android gave the
    process when it started it, else the short name (comm) when not cut short (the kernel keeps 15 characters).
    processes: (uid, comm, full_name_from_am_proc_start); command_lines: (uid, command_line)."""
    names = {}
    def add(uid, n):
        n = (n or '').split('\x00')[0].split(' ')[0].split(':')[0].strip()
        if isinstance(uid, int) and uid % 100000 >= 10000 and _re.match(r'^[A-Za-z]\w*(\.\w+)+$', n):
            names.setdefault(uid, set()).add(n)
    for uid, line in command_lines:
        add(uid, line)
    for uid, comm, full in processes:
        if full:
            add(uid, full)
        elif comm and len(comm) < 15 and uid not in names:
            add(uid, comm)
    return names


def app_for_uid(names, uid):
    """The app of a UID from names {uid: {package}}; an app UID is also looked up without its user (an app
    has the same app id in every user). None when unknown."""
    uid = _int(uid)
    if not isinstance(uid, int):
        return None
    n = names.get(uid)
    if not n and uid % 100000 >= 10000:
        n = set().union(*[v for u, v in names.items() if isinstance(u, int) and u % 100000 == uid % 100000] or [set()])
    return ', '.join(sorted(n)) or None if n else None


def name_uids(parsed, names):
    """Fill the app column of the per-UID Samsung rows from names {uid: {package}}."""
    for t in ('samsung_app_battery', 'samsung_app_daily'):
        for r in parsed.get(t, []):
            if not r.get('app'):
                r['app'] = app_for_uid(names, r['uid'])


EXTRA_TABLES = {'boot_history': ['time_utc', 'item', 'value', 'meaning', 'evidence', 'hits', 'other_offsets'],
                'contact_details': ['contact', 'raw_contact_id', 'kind', 'value', 'label', 'device_owner', 'source', 'copies',
                                    'other_offsets'],
                'device_owner_profile': ['name', 'kind', 'value', 'type', 'custom_label', 'raw_contact_id', 'source', 'copies', 'other_offsets']}
