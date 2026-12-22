__artifacts_v2__ = {
    "elementx_log_identifiers": {
        "name": "Element X - Identifiers in Logs",
        "description": "Parses the Matrix identifiers recorded in the Element X Android app's own log files.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": 'One row per distinct identifier per Android user, read from the app\'s own log files under cache/logs. Element X is a Matrix client whose stored data is encrypted (see the Activity in Logs artifact), but the log files it writes are plain text and they carry Matrix identifiers. Three kinds are reported, each recognised by the form Matrix defines for it: a User ID begins with @, a Room ID begins with !, and both are followed by the homeserver name, which is why the homeserver is broken out into its own column. A Device ID is read from the device_id="..." field the Rust SDK logs beside a user. Rows are aggregated over all of a user\'s log files, with First Seen, Last Seen and the number of regular-expression matches in them, rather than one row per log line; repeated occurrences of the same identifier on one physical line each increase the count; the log is mostly HTTP client debug output and enumerating it would bury these. The tested image held one log file, so several files were exercised only by tests. Timestamps are the ISO 8601 values at the start of each log line, which carry a Z suffix and are reported as UTC. A Room ID here is text in Matrix room id form found on a log line; what the client did with that room is not established by its presence. It is not the room\'s name, which is not in the log; the room\'s name, members and messages are in the encrypted stores. The log file name carries the date and hour it covers and these files sit in the cache directory, so the window they cover depends on what the device retained and is not a complete account history. On the tested device the log held the signed-in user, that account\'s device, and two room identifiers. Original artifact contribution: @AlexisBrignoni, Claude.',
        "paths": ('*/io.element.android.x/cache/logs/*.log',),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "emu_a15_oss_v3": "Android 15 | io.element.android.x vc 202608042 | 4 rows; one user, one device and two room identifiers",
            "emu_a15_oss_v7": "Android 15 | io.element.android.x vc 202608042 | 4 rows; one user, one device and two room identifiers",
            "emu_a15_oss_v9": "Android 15 | io.element.android.x vc 202608042 | 4 rows; one user, one device and two room identifiers",
        },
    },
    "elementx_activity": {
        "name": "Element X - Activity in Logs",
        "description": "Times the Element X Android app sent something to a room, marked a room as read, showed the user as typing, or joined, left or invited to a room, from the app's own log files.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per request the app logged under cache/logs, read from the request address in the log. "
                 "The Matrix SDK logs 'Sending request' as a request goes out "
                 "(https://github.com/matrix-org/matrix-rust-sdk/blob/0b5a3e131fd3ea1ab707f39b9e39266ac6842e96/crates/matrix-sdk/src/http_client/native.rs#L87) and 'Got response' when the server answers "
                 "(https://github.com/matrix-org/matrix-rust-sdk/blob/0b5a3e131fd3ea1ab707f39b9e39266ac6842e96/crates/matrix-sdk/src/http_client/mod.rs#L241). Timestamp is the first 'Sending request' line, or the answer when "
                 "that line is gone. Server Status is the HTTP status of the answer; blank means no answer is in the "
                 "logs, so the request may not have reached the server. Activity follows the Matrix specification's "
                 "request paths (https://github.com/matrix-org/matrix-spec/tree/a54c00c461d4d116d1e09355b7d37e7fef2d03c2/data/api/client-server). Event Type is the type in a send request. In an encrypted room it is "
                 "m.room.encrypted whatever was sent, so a row can be a message, a reaction or an edit, and the text "
                 "is not in the log. Event ID is the event a read marker or deletion names, or, for something sent, "
                 "the ID on the SDK's 'Sent event in room' line (https://github.com/matrix-org/matrix-rust-sdk/blob/0b5a3e131fd3ea1ab707f39b9e39266ac6842e96/crates/matrix-sdk/src/room/futures.rs#L288). A read marker is sent by "
                 "the app, so it shows the app treated the event as read, not that a person read it. The log "
                 "directory is a cache the app can clear, so a missing row is not evidence that nothing was sent. On "
                 "the tested image the rows are 1 send, 3 read markers and 1 typing notice; joins, leaves, invites and deletions "
                 "were not present, so those labels rest on the specification. The message stores under files/sessions and "
                 "cache are encrypted: on the tested image their identifiers are keyed hashes, their data is "
                 "ciphertext, and the key is held through the Android Keystore, so they are not reported. The app's "
                 "files/datastore preference files were not examined.",
        "paths": ('*/io.element.android.x/cache/logs/*.log',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "emu_a15_oss_v3": "Android 15 | io.element.android.x vc 202608042 | 5 rows",
            "emu_a15_oss_v7": "Android 15 | io.element.android.x vc 202608042 | 5 rows",
            "emu_a15_oss_v9": "Android 15 | io.element.android.x vc 202608042 | 5 rows",
        },
    }
}

import re
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import unquote

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files

# Matrix identifier grammar: a user id starts with @ and a room id with !, each
# followed by a localpart and ":<homeserver>".
USER_RE = re.compile(r'@[A-Za-z0-9._=/+-]+:[A-Za-z0-9.-]+')
ROOM_RE = re.compile(r'![A-Za-z0-9._=/+-]+:[A-Za-z0-9.-]+')
DEVICE_RE = re.compile(r'device_id="([A-Za-z0-9]+)"')
# Log lines begin with an ISO 8601 UTC timestamp carrying a Z suffix.
TS_RE = re.compile(r'^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(\.\d+)?Z')
REQUEST_RE = re.compile(r'request_id="(REQ-\d+)" method=(POST|PUT) uri="https?://[^"/]+(?:/[^"]*?)?/_matrix/client/[^/"]+/([^"?]+)')
STATUS_RE = re.compile(r'\bstatus=(\d+)')
SENT_RE = re.compile(r'transaction_id="([^"]+)".*?event_id="([^"]+)"')

RECEIPTS = {
    'm.read': 'Marked as read',
    'm.read.private': 'Marked as read (private)',
    'm.fully_read': 'Read marker moved',
}
ROOM_ACTIONS = {'join': 'Joined room', 'leave': 'Left room', 'invite': 'Invited someone'}


def _time(line):
    match = TS_RE.match(line)
    if not match:
        return ''
    try:
        whole = datetime.fromisoformat(match.group(1)).replace(tzinfo=timezone.utc)
    except ValueError:
        return ''
    return whole.replace(microsecond=int((match.group(2) or '.0')[1:7].ljust(6, '0')))


def _log_lines(context):
    """({(app folder): lines in log order}, paths read), each storage copy's extra lines included.

    Copies of one log under different storage paths can stop at different moments, so a line is
    kept as many times as the copy holding it most often holds it.
    """
    stores, sources = {}, []
    for path in sorted(unique_files(context, keep_differing_views=True),
                       key=lambda p: str(p).replace('\\', '/').rsplit('/', 1)[-1]):
        path = str(path)
        if not path.endswith('.log'):
            continue
        try:
            with open(path, 'r', encoding='utf-8', errors='replace') as handle:
                lines = handle.read().split('\n')
        except OSError as error:
            logfunc(f'Element X: could not read {context.get_relative_path(path)}: {error}')
            continue
        sources.append(path)
        relative = context.get_relative_path(path)
        key = canonical_path(relative)[0]
        folder, name = key.rsplit('/', 1)
        store = stores.setdefault(folder, {'user': android_user(relative), 'logs': {}})
        kept = store['logs'].setdefault(name, [])
        extra = Counter(lines)
        extra.subtract(Counter(kept))
        kept.extend(line for line in lines if _take(extra, line))
    return stores, sources


def _take(counts, line):
    counts[line] -= 1
    return counts[line] >= 0


def _split_id(identifier):
    localpart, _, homeserver = identifier.partition(':')
    return localpart, homeserver


@artifact_processor
def elementx_log_identifiers(context):
    data_list = []
    stores, sources = _log_lines(context)
    for store in stores.values():
        seen = {}
        for line in (line for lines in store['logs'].values() for line in lines):
            stamp = _time(line)
            found = [('User ID', m) for m in USER_RE.findall(line)]
            found += [('Room ID', m) for m in ROOM_RE.findall(line)]
            found += [('Device ID', m) for m in DEVICE_RE.findall(line)]
            for key in found:
                entry = seen.setdefault(key, [stamp, stamp, 0])
                if stamp and (not entry[0] or stamp < entry[0]):
                    entry[0] = stamp
                if stamp and (not entry[1] or stamp > entry[1]):
                    entry[1] = stamp
                entry[2] += 1
        for (kind, value), (first, last, count) in sorted(seen.items()):
            localpart, homeserver = _split_id(value) if kind != 'Device ID' else (value, '')
            data_list.append((first, last, kind, value, localpart, homeserver, count, store['user']))

    data_headers = (
        ('First Seen', 'datetime'), ('Last Seen', 'datetime'), 'Identifier Type',
        'Identifier', 'Local Part', 'Homeserver', 'Regex Match Count', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


def _activity(path, line):
    """(activity, room, event type, event id, transaction id) for a request path, or None."""
    parts = [unquote(part) for part in path.split('/')]
    if parts[0] == 'join' and len(parts) == 2:
        return 'Joined room', parts[1], '', '', ''
    if parts[0] != 'rooms' or len(parts) < 3:
        return None
    room, action, rest = parts[1], parts[2], parts[3:]
    if action == 'send' and len(rest) == 2:
        return 'Sent to room', room, rest[0], '', rest[1]
    if action == 'redact' and rest:
        return 'Deleted an event', room, '', rest[0], ''
    if action == 'receipt' and len(rest) == 2:
        return RECEIPTS.get(rest[0], f'Receipt {rest[0]}'), room, '', rest[1], ''
    if action == 'typing':
        stopped = 'typing_notice{typing=false' in line
        return 'Stopped typing' if stopped else 'Typing', room, '', '', ''
    if action in ROOM_ACTIONS and not rest:
        return ROOM_ACTIONS[action], room, '', '', ''
    return None


@artifact_processor
def elementx_activity(context):
    data_list = []
    stores, sources = _log_lines(context)
    for store in stores.values():
        lines = [(_time(line), line) for log in store['logs'].values() for line in log]
        # Copies of one log are joined line by line, so put the dated lines back in time order.
        lines = sorted((entry for entry in lines if entry[0]), key=lambda entry: entry[0])
        events = {}
        requests, waiting = [], {}
        for stamp, line in lines:
            if 'Sent event in room' in line:
                sent = SENT_RE.search(line)
                if sent:
                    events[sent.group(1)] = sent.group(2)
                continue
            starting = 'Sending request' in line
            if not starting and 'Got response' not in line:
                continue
            match = REQUEST_RE.search(line)
            activity = _activity(match.group(3), line) if match else None
            if not activity:
                continue
            key = (match.group(1), match.group(3))
            entry = waiting.get(key)
            if starting:
                if entry is None or re.search(r'num_attempt=1\b', line):
                    waiting[key] = [stamp, activity, '']
                    requests.append(waiting[key])
                continue
            if entry is None:
                entry = [stamp, activity, '']
                requests.append(entry)
            status = STATUS_RE.search(line)
            entry[2] = status.group(1) if status else ''
            waiting.pop(key, None)
        for stamp, (what, room, event_type, event_id, transaction), status in requests:
            data_list.append((stamp, what, room, event_type, event_id or events.get(transaction, ''),
                              status, store['user']))

    data_headers = (('Timestamp', 'datetime'), 'Activity', 'Room', 'Event Type', 'Event ID',
                    'Server Status', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
