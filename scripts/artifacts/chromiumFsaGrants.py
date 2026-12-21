__artifacts_v2__ = {
    "chromiumFsaUriGrants": {
        "name": "Chromium File Grants (urigrants.xml)",
        "description": "The persisted URI permission grants in /data/system/urigrants.xml whose receiving app is a "
                       "Chromium browser, with the scope of each grant (one URI, or a URI and everything below it) "
                       "and the provider and document path decoded from the URI.",
        "author": "Muhammad Umair Aslam, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A subset view of the URI Permission Grants artifact: only rows whose targetPkg is one of the Chromium "
                 "browser packages listed in this module (com.android.chrome, com.chrome.beta, com.chrome.dev, "
                 "com.chrome.canary, com.google.android.apps.chrome, org.chromium.chrome, com.microsoft.emmx, "
                 "com.brave.browser, com.opera.browser). Rows for other packages are not shown here; use URI Permission "
                 "Grants for them. The file is read as URI Permission Grants reads it (ABX or plain XML). 'Created' is "
                 "createdTime in UTC and, as that artifact states, is set each time the grant's persisted modes are "
                 "taken, so it can be later than the first consent; the grant history in the dumpsys artifact below "
                 "gives the add event. 'Scope' is the stored prefix value: prefix true is shown as 'URI and everything "
                 "below it', prefix false as 'One URI'. 'URI Form' is read from the URI path segments in the form the "
                 "Storage Access Framework documents (https://developer.android.com/guide/topics/providers/document-provider): "
                 "tree/<id>, tree/<id>/document/<id> or document/<id>; any other path is 'Other'. 'Provider' is the URI "
                 "authority and 'Document ID' the percent-decoded identifier from the URI. Evidence tier: the parsing is "
                 "source-documented; the pairing of prefix true with a tree URI and of prefix false with a document URI "
                 "was seen on a Samsung A05 (Android 15, Chrome 155) and on Android 14 and 15 emulators for four web apps "
                 "(Photopea, vscode.dev: one tree URI with prefix true; draw.io, Excalidraw: document URIs with prefix "
                 "false), and is not claimed for other devices. A row shows that Android holds a persisted grant for the "
                 "browser. It does not show which site or web app requested it, and a grant does not show that a file was "
                 "opened or changed.",
        "paths": ('*/system/urigrants.xml',),
        "output_types": "standard",
        "artifact_icon": "key",
    },
    "chromiumFsaLastPickedDirectory": {
        "name": "Chromium Last Picked Directory (File System Access)",
        "description": "Per-site entries in the file_system_last_picked_directory content setting of a Chromium "
                       "profile's Preferences: the site, the stored location the site last picked and the stored times.",
        "author": "Muhammad Umair Aslam, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads profile.content_settings.exceptions.file_system_last_picked_directory in <package>/app_*/Default/"
                 "Preferences, with the same profile handling as Chromium Site Permissions. Each row is one picker id of "
                 "one site pattern. 'Site' and 'Embedding Site' are the two patterns of the key as stored. 'Picker ID', "
                 "'Display Name', 'Path' and 'Path Type' are the stored keys display-name, path and path-type, shown as "
                 "stored; Path Type is not decoded because no source for its values was checked. 'Entry Time' is the "
                 "stored timestamp and 'Last Modified' the exception's last_modified, both microseconds since "
                 "1601-01-01 UTC and shown in UTC. Evidence tier: the key names and the time format are the ones read in "
                 "tested files; on one Samsung A05 profile (Chrome 155) the setting held one site and the stored Path was "
                 "the generic value content://com.android.externalstorage.documents/document with Display Name 'document' "
                 "rather than the picked file's name, so on that profile the entry names the site and the provider but not "
                 "the file. How the entry is written for other picker types or Chrome versions was not tested. Absence of "
                 "an entry is not evidence that no file was picked: Chrome keeps one entry per picker id and overwrites it "
                 "on a later pick, and the entry can be removed when site data is reset. The related read and write guard "
                 "settings (file_system_read_guard, file_system_write_guard) were empty in the tested profile and are not "
                 "reported.",
        "paths": ('*/app_*/Default/Preferences',),
        "output_types": "standard",
        "artifact_icon": "folder",
    },
    "chromiumFsaDumpsysPermissions": {
        "name": "Android URI Permission History (dumpsys)",
        "description": "The add and remove history from a saved capture of 'dumpsys activity permissions'.",
        "author": "Muhammad Umair Aslam, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads a text capture that the examiner saved from 'adb shell dumpsys activity permissions' (any file "
                 "whose name contains 'dumpsys' and whose text starts with the ACTIVITY MANAGER URI PERMISSIONS header; "
                 "UTF-8 and UTF-16 captures are both read, because PowerShell redirection writes UTF-16). One row is "
                 "one 'Uri Permission History' line: '+' (add) or '-' (remove), the UID, the URI, and for adds the "
                 "granting package. 'Time (device local, as printed)' is the text in the capture, which carries no "
                 "offset. 'Time (UTC, offset inferred)' is filled only when the capture also lists a live UriPermission "
                 "with a persistedCreate value that matches an add event for the same UID and URI to within 5 seconds: "
                 "the offset is the difference rounded to 15 minutes, and it is used only when every such match gives "
                 "the same offset. When no offset can be inferred, 'Time (UTC, offset inferred)' and 'Capture Offset Used "
                 "(seconds)' are blank on every row; in a capture from 15 December 2026 (Samsung A05, Android 15) both "
                 "columns were blank on all 17 rows because Chrome made the grant persistable 87 seconds after the add "
                 "event, so persistedCreate and the add time differ by more than 5 seconds. 'Receiving Package' is "
                 "taken from the live 'UID n holds' section when that UID appears there, and is blank otherwise. "
                 "Evidence tier: format read from captures of three phones (Samsung A05, Android 15, with the offset "
                 "+5 h from 2 matches in the capture of 9 December 2026; Samsung A06, Android 16; Xiaomi Redmi A3x, "
                 "Android 16, whose capture had no history section). The history is in memory, so it holds what the "
                 "system kept since it started and is not a complete record. On the A05 the history was empty after "
                 "a reboot in one observation; this was not repeated. The format of other Android versions was not "
                 "tested.",
        "paths": ('*dumpsys*',),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
    "chromiumFsaDumpsysLiveGrants": {
        "name": "Android Live URI Permissions of Chromium Browsers (dumpsys)",
        "description": "Grants that a Chromium browser held when 'dumpsys activity permissions' was saved, with the "
                       "persisted and persistable flags as stored.",
        "author": "Muhammad Umair Aslam, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads the same capture as Android URI Permission History (dumpsys). One row is one UriPermission "
                 "whose targetPkg is a Chromium browser package (Chrome, Brave, Edge and others in the module list). "
                 "Persistable and Persisted are the stored values from the 'mode=... persistable=... persisted=...' "
                 "line, shown as stored; a grant with persisted 0x0 has no persisted time and does not appear in "
                 "urigrants.xml in the images tested. Persisted Create is persistedCreate in milliseconds since "
                 "1970-01-01 UTC and is blank when the grant is not persisted. Scope is 'URI and everything below it' "
                 "when the capture shows [prefix], otherwise 'One URI'. URI Form, Provider and Document ID are decoded "
                 "from the URI as in Chromium File Grants (urigrants.xml). Evidence tier: format read from captures of "
                 "a Samsung A05 (Android 15), a Samsung A06 (Android 16) and a Xiaomi Redmi A3x (Android 16), shell "
                 "user. The A06 and A05 captures include the history section; the Redmi capture has none. A grant that "
                 "the user had already deleted the file for was still listed as persisted on the A06 (2026-12-20, one "
                 "run).",
        "paths": ('*dumpsys*',),
        "output_types": "standard",
        "artifact_icon": "folder",
    },
}

import datetime
import os
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit

from scripts.artifacts.chrome import get_browser_name
from scripts.artifacts.chromiumSitePermissions import _exceptions, _patterns, _profiles, _time
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import abxread, artifact_processor, checkabx, logfunc

_CHROMIUM_PACKAGES = ('com.android.chrome', 'com.chrome.beta', 'com.chrome.dev', 'com.chrome.canary',
                      'com.google.android.apps.chrome', 'org.chromium.chrome', 'com.microsoft.emmx',
                      'com.brave.browser', 'com.opera.browser')
# Intent.FLAG_GRANT_READ_URI_PERMISSION and FLAG_GRANT_WRITE_URI_PERMISSION, as in URI Permission Grants.
_MODES = ((1, 'Read'), (2, 'Write'))
_HEADER = 'ACTIVITY MANAGER URI PERMISSIONS'


def _utc_ms(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return ''
    if number <= 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(number / 1000, tz=datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _access(value):
    try:
        flags = int(value)
    except (TypeError, ValueError):
        return ''
    names = [name for bit, name in _MODES if flags & bit]
    if flags & ~3:
        names.append(f'other bits {flags & ~3:#x}')
    return ', '.join(names)


def _grant_file_root(path):
    try:
        if checkabx(path):
            return abxread(path, False).getroot()
        return ET.parse(path).getroot()
    except Exception as error:  # pylint: disable=broad-exception-caught
        logfunc(f'Chromium File Grants: could not read urigrants.xml: {type(error).__name__}')
        return None


def _split_uri(uri):
    """(URI Form, Provider, Document ID) read from a content URI's path segments."""
    parts = urlsplit(uri)
    segments = [segment for segment in parts.path.split('/') if segment]
    provider = parts.netloc
    if parts.scheme != 'content' or not segments:
        return 'Other', provider, ''
    if len(segments) == 2 and segments[0] == 'tree':
        return 'tree', provider, unquote(segments[1])
    if len(segments) == 4 and segments[0] == 'tree' and segments[2] == 'document':
        return 'tree and document', provider, unquote(segments[3])
    if len(segments) == 2 and segments[0] == 'document':
        return 'document', provider, unquote(segments[1])
    return 'Other', provider, ''


@artifact_processor
def chromiumFsaUriGrants(context):
    data_headers = (('Created', 'datetime'), 'Target Package', 'Browser', 'Scope', 'URI Form', 'Provider',
                    'Document ID', 'URI', 'Access', 'Mode Flags (as stored)', 'Prefix (as stored)')
    data_list, sources = [], []
    for file_found in unique_files(context):
        path = str(file_found)
        if os.path.basename(path) != 'urigrants.xml':
            continue
        root = _grant_file_root(path)
        if root is None:
            continue
        sources.append(path)
        for grant in root.iter('uri-grant'):
            attrs = dict(grant.attrib)
            target = attrs.get('targetPkg', '')
            if target not in _CHROMIUM_PACKAGES:
                continue
            uri = attrs.get('uri', '')
            form, provider, document = _split_uri(uri)
            prefix = attrs.get('prefix', '')
            scope = ('URI and everything below it' if prefix == 'true'
                     else 'One URI' if prefix == 'false' else '')
            data_list.append((_utc_ms(attrs.get('createdTime')), target, get_browser_name(f'/data/data/{target}/app_chrome/Default/Preferences'), scope, form,
                              provider, document, uri, _access(attrs.get('modeFlags')), attrs.get('modeFlags', ''),
                              prefix))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def chromiumFsaLastPickedDirectory(context):
    data_headers = (('Last Modified', 'datetime'), 'Site', 'Embedding Site', 'Picker ID (as stored)',
                    'Display Name (as stored)', 'Path (as stored)', 'Path Type (as stored)', ('Entry Time', 'datetime'),
                    'Browser', 'Android User')
    data_list, sources = [], []
    for path, settings, browser, user in _profiles(context, 'Chromium Last Picked Directory'):
        sources.append(path)
        for key, value in _exceptions(settings, 'file_system_last_picked_directory'):
            if not isinstance(value, dict):
                continue
            site, embedding = _patterns(key)
            entries = value.get('setting')
            if not isinstance(entries, dict):
                continue
            for picker_id, entry in entries.items():
                if not isinstance(entry, dict):
                    continue
                path_type = entry.get('path-type')
                data_list.append((_time(value.get('last_modified')), site, embedding, picker_id,
                                  entry.get('display-name', ''), entry.get('path', ''),
                                  '' if path_type is None else str(path_type), _time(entry.get('timestamp')),
                                  browser, user))
    return data_headers, data_list, '\n'.join(sources)


def _read_text(path):
    """The capture as text; UTF-16 (BOM or NUL bytes) and UTF-8 both read."""
    with open(path, 'rb') as handle:
        raw = handle.read()
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff') or b'\x00' in raw[:200]:
        return raw.decode('utf-16', 'replace')
    return raw.decode('utf-8', 'replace')


_UID_HOLDS = re.compile(r'^\s*\* UID (\d+) holds:')
_PERMISSION = re.compile(r'^\s*UriPermission\{\w+ (\S+) \[user (\d+)\]( \[prefix\])?\}')
_SOURCE = re.compile(r'sourcePkg=(\S+)')
_MODE_LINE = re.compile(r'mode=(0x[0-9a-fA-F]+) owned=(0x[0-9a-fA-F]+) global=(0x[0-9a-fA-F]+) '
                        r'persistable=(0x[0-9a-fA-F]+) persisted=(0x[0-9a-fA-F]+)')
_TARGET = re.compile(r'targetPkg=(\S+)')
_CREATE = re.compile(r'persistedCreate=(\d+)')
_HISTORY = re.compile(r'^\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3}): ([+-])(\d+)(?:<\d+>|\[\d+\])\s+(\S+) \[user (\d+)\]'
                      r'(?:<-(\S+))?')


def _parse_capture(text):
    """(history lines, live grants, uid->package) from a dumpsys activity permissions capture."""
    uid_package, live, history = {}, [], []
    uid, current = None, None
    in_history = False
    for line in text.replace('\r', '').split('\n'):
        if 'Uri Permission History' in line:
            in_history = True
            continue
        if in_history:
            match = _HISTORY.match(line)
            if match:
                stamp, sign, history_uid, uri, _, source = match.groups()
                history.append((stamp, sign, history_uid, uri, source or ''))
            continue
        match = _UID_HOLDS.match(line)
        if match:
            uid, current = match.group(1), None
            continue
        match = _PERMISSION.match(line)
        if match:
            current = {'uid': uid, 'uri': match.group(1), 'package': '', 'create': '', 'prefix': bool(match.group(3)),
                       'source': '', 'mode': '', 'owned': '', 'persistable': '', 'persisted': ''}
            live.append(current)
            continue
        if current is not None:
            target = _TARGET.search(line)
            if target:
                current['package'] = target.group(1)
                if uid is not None:
                    uid_package.setdefault(uid, target.group(1))
            source = _SOURCE.search(line)
            if source:
                current['source'] = source.group(1)
            modes = _MODE_LINE.search(line)
            if modes:
                current['mode'], current['owned'], _, current['persistable'], current['persisted'] = modes.groups()
            create = _CREATE.search(line)
            if create:
                current['create'] = create.group(1)
    return history, live, uid_package


def _infer_offset(history, live):
    """Offset in seconds of the device local time from UTC, or None; needs every match to agree."""
    offsets = set()
    for grant in live:
        if not grant['create']:
            continue
        created = datetime.datetime.fromtimestamp(int(grant['create']) / 1000, tz=datetime.timezone.utc)
        for stamp, sign, uid, uri, _ in history:
            if sign != '+' or uid != grant['uid'] or uri != grant['uri']:
                continue
            local = datetime.datetime.strptime(stamp, '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=datetime.timezone.utc)
            diff = (local - created).total_seconds()
            rounded = round(diff / 900) * 900
            if abs(diff - rounded) <= 5:
                offsets.add(rounded)
    return offsets.pop() if len(offsets) == 1 else None


@artifact_processor
def chromiumFsaDumpsysPermissions(context):
    data_headers = ('Time (device local, as printed)', ('Time (UTC, offset inferred)', 'datetime'), 'Event', 'UID',
                    'Receiving Package', 'Granting Package', 'URI', 'Capture Offset Used (seconds)')
    data_list, sources = [], []
    for file_found in unique_files(context):
        path = str(file_found)
        if os.path.isdir(path):
            continue
        try:
            text = _read_text(path)
        except OSError as error:
            logfunc(f'Android URI Permission History: could not read {os.path.basename(path)}: {type(error).__name__}')
            continue
        if _HEADER not in text[:2000]:
            continue
        sources.append(path)
        history, live, uid_package = _parse_capture(text)
        offset = _infer_offset(history, live)
        for stamp, sign, uid, uri, source in history:
            utc = ''
            if offset is not None:
                local = datetime.datetime.strptime(stamp, '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=datetime.timezone.utc)
                utc = local - datetime.timedelta(seconds=offset)
            data_list.append((stamp, utc, 'Add' if sign == '+' else 'Remove', uid, uid_package.get(uid, ''), source,
                              uri, '' if offset is None else str(offset)))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def chromiumFsaDumpsysLiveGrants(context):
    data_headers = (('Persisted Create (UTC)', 'datetime'), 'UID', 'Receiving Package', 'Granting Package', 'Scope',
                    'URI Form', 'Provider', 'Document ID', 'URI', 'Access', 'Persisted State',
                    'Persistable (as stored)', 'Persisted (as stored)')
    data_list, sources = [], []
    for file_found in unique_files(context):
        path = str(file_found)
        if os.path.isdir(path):
            continue
        try:
            text = _read_text(path)
        except OSError as error:
            logfunc(f'Android Live URI Permissions: could not read {os.path.basename(path)}: {type(error).__name__}')
            continue
        if _HEADER not in text[:2000]:
            continue
        sources.append(path)
        _, live, _ = _parse_capture(text)
        for grant in live:
            if grant['package'] not in _CHROMIUM_PACKAGES:
                continue
            form, provider, document_id = _split_uri(grant['uri'])
            try:
                mode_value = int(grant['mode'], 16)
                persisted_value = int(grant['persisted'], 16)
            except ValueError:
                mode_value, persisted_value = None, None
            access = '' if mode_value is None else _access(mode_value)
            state = '' if persisted_value is None else ('Persisted' if persisted_value else 'Not persisted')
            created = _utc_ms(grant['create']) if grant['create'] else ''
            data_list.append((created, grant['uid'], grant['package'], grant['source'],
                              'URI and everything below it' if grant['prefix'] else 'One URI', form, provider,
                              document_id, grant['uri'], access, state, grant['persistable'], grant['persisted']))
    return data_headers, data_list, '\n'.join(sources)
