__artifacts_v2__ = {
    "uri_permission_history_dumpsys": {
        "name": "Android URI Permission History (dumpsys)",
        "description": "The add and remove history of URI permissions from a saved 'dumpsys activity permissions' "
                       "capture: the time printed on each add or remove line, the UID, the URI and, for adds, the "
                       "source package.",
        "author": "Muhammad Umair Aslam, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Reads a text file that holds the output of 'adb shell dumpsys activity permissions', either "
                 "saved on its own or as one section of a longer dumpsys file (any .txt file whose path "
                 "contains 'dumpsys'). The section starts at the line that begins with ACTIVITY MANAGER URI "
                 "PERMISSIONS, wherever in the file that is, and ends at the first later non-blank line that "
                 "is not indented, because every line of the section except the header is indented in the "
                 "captures this was written from; a file with a different layout was not tested. A file is "
                 "read as UTF-16 when it starts with a byte order mark, and as UTF-8 otherwise. One row is one "
                 "'Uri Permission History' line: '+' (Add) or '-' (Remove), the UID, the URI, and for adds the "
                 "package named after '<-', shown as 'Source Package'. In AOSP that is the package whose "
                 "content provider serves the URI (sourcePkg, UriGrantsManagerService.java at "
                 "android-15.0.0_r1, L886), not necessarily the app that made the grant; in the test case the "
                 "name after '<-' was the sourcePkg on every Add line whose grant was still held. Remove lines "
                 "carry a number after the UID in square brackets, double quotes or braces; all three are "
                 "shown as Remove, and the difference is not decoded because no source for it was checked. A "
                 "line after the history heading in any other form is left out and counted in the log. 'Scope' "
                 "is 'URI and everything below it' when the line shows [prefix] after the URI, otherwise 'One "
                 "URI'; in the Samsung A05 test case 'Scope' was 'One URI' on all 19 rows, and other captures "
                 "from that phone hold both values. 'Time (device local, as printed)' is the text in the file, "
                 "which carries no time zone and is not converted. In the test case the last Add line and "
                 "createdTime of the same grant in urigrants.xml are 5 hours and 40 ms apart, so the printed "
                 "time was local time and not UTC. 'Receiving Package' is taken from the 'UID n holds' part of "
                 "the same section when grants listed for that UID all name one package, and is blank "
                 "otherwise. It is the package holding grants when the capture was taken, not one recorded in "
                 "the history line, and packages can share a UID. 'Source User' is the number in '[user n]' "
                 "after the URI, the source user of the grant (sourceUserId in AOSP's GrantUri.java, "
                 "android-15.0.0_r1), which can differ from the user of the receiving app; it was 0 on every "
                 "line of the test case. When rows come from more than one capture, a Source File column names "
                 "the file and, where one file holds several, the section. The history is not a complete "
                 "record: AOSP's UriGrantsManagerService at android-15.0.0_r1 and android-16.0.0_r1 prints no "
                 "such history, and no source for how long it is kept was checked. An Add time can be the time "
                 "of a boot and not of the original grant (see the reboots below). Evidence tier: the format "
                 "was read from captures of three phones (Samsung A05, Android 15; Samsung A06, Android 16; "
                 "Xiaomi Redmi A3x, Android 16, whose capture had no history section). On the A05 the entries "
                 "from before a reboot were gone after each of four reboots, and grants still held were listed "
                 "again as Add lines with the time of the boot. A whole-device dumpsys file with the section "
                 "deep inside it was tested here with a synthetic file built around one of those captures; the "
                 "ALEX backups the project maintainer ran had no history section. The format of other Android "
                 "versions was not tested.",
        "paths": ('*dumpsys*.txt',),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
    "uri_permissions_live_dumpsys": {
        "name": "Android Live URI Permissions (dumpsys)",
        "description": "The URI permissions listed in a saved 'dumpsys activity permissions' capture, whichever app "
                       "holds them, with the persisted and persistable flags as stored.",
        "author": "Muhammad Umair Aslam, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Reads the same section as Android URI Permission History (dumpsys), under the same rules for "
                 "finding it. One row is one UriPermission listed under 'UID n holds', for any app. 'Receiving "
                 "Package' is the targetPkg of that permission and 'Source Package' its sourcePkg, the package "
                 "whose content provider serves the URI and not necessarily the app that made the grant. "
                 "'Source User' and Source File are as in that artifact. 'Persistable (as stored)' and "
                 "'Persisted (as stored)' are the values from the 'mode=... persistable=... persisted=...' "
                 "line; 'Persisted State' reads 'Persisted' when the stored persisted value is not zero. A "
                 "permission with persisted 0x0 has no persisted time and is not written to urigrants.xml "
                 "(UriGrantsManagerService.java at android-15.0.0_r1, L1550). A UriPermission line that cannot "
                 "be read is left out and counted in the log. 'Persisted Create (UTC)' is persistedCreate in "
                 "milliseconds since 1970-01-01 UTC and is blank when the permission is not persisted; it is "
                 "set again each time the persisted permission is taken (UriPermission.java at "
                 "android-15.0.0_r1, L168-L170), and in the A05 test case it was 87 seconds later than "
                 "'Created' in the saved urigrants.xml. 'Scope' is 'URI and everything below it' when the "
                 "capture shows [prefix] after the URI, otherwise 'One URI'. 'URI Form', 'Provider' and "
                 "'Document ID' are read from the URI as in URI Permission Grants. Evidence tier: the format "
                 "was read from captures of a Samsung A05 (Android 15), a Samsung A06 (Android 16) and a "
                 "Xiaomi Redmi A3x (Android 16), taken as the shell user, and the ALEX backups in sample_data "
                 "hold the section inside a whole dumpsys file. In the A05 capture used for the test case, "
                 "'Scope' was 'One URI' on all 7 rows, 'Persistable (as stored)' and 'Persisted (as stored)' "
                 "were equal to each other on every row, 0x0 on 6 rows and 0x3 on 1, and 'Persisted Create "
                 "(UTC)' was filled on that 1 row. On the A06 a grant whose file the user had already deleted "
                 "was still listed as persisted (2026-12-20, one run). A row shows that the system held a "
                 "permission when the capture was taken. It does not show that the receiving app opened or "
                 "changed the file.",
        "paths": ('*dumpsys*.txt',),
        "output_types": "standard",
        "artifact_icon": "key",
        "sample_data": {
            "emu_a15_alex_prfs_empty_20261125": "Android 15 | ALEX PRFS | 5 rows",
            "emu_a15_alex_prfs_sms_20261125": "Android 15 | ALEX PRFS | 5 rows",
            "emu_a15_alex_prfs_fixed_20261125": "Android 15 | ALEX PRFS | 0 rows",
            "emu_a15_alex_prfs_rowsplit_20261125": "Android 15 | ALEX PRFS | 0 rows",
            "emu_a15_alex_prfs_nullcut_20261125": "Android 15 | ALEX PRFS | 0 rows",
        },
    },
}

import os
import re

from scripts.artifacts.storagePathViews import unique_files
from scripts.artifacts.uriPermissionGrants import _access, _utc_ms, split_uri
from scripts.ilapfuncs import artifact_processor, logfunc

_HEADER = 'ACTIVITY MANAGER URI PERMISSIONS'
_UID_HOLDS = re.compile(r'^\s*\* UID (\d+) holds:')
_PERMISSION = re.compile(r'^\s*UriPermission\{\w+ (.+?) \[user (\d+)\]( \[prefix\])?\}')
_SOURCE = re.compile(r'sourcePkg=(\S+)')
_MODE_LINE = re.compile(r'mode=(0x[0-9a-fA-F]+) owned=(0x[0-9a-fA-F]+) global=(0x[0-9a-fA-F]+) '
                        r'persistable=(0x[0-9a-fA-F]+) persisted=(0x[0-9a-fA-F]+)')
_TARGET = re.compile(r'targetPkg=(\S+)')
_CREATE = re.compile(r'persistedCreate=(\d+)')
_HISTORY = re.compile(r'^\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3}): ([+-])(\d+)(?:<\d+>|\[\d+\]|"\d+"|\{\d+\})\s+'
                      r'(.+?) \[user (\d+)\]( \[prefix\])?(?:<-(\S+))?\s*$')


def _encoding(path):
    """utf-16 when the file starts with its byte order mark, otherwise utf-8."""
    with open(path, 'rb') as handle:
        if handle.read(2) in (b'\xff\xfe', b'\xfe\xff'):
            return 'utf-16'
    return 'utf-8-sig'


def _sections(path):
    """The lines of each URI permissions section in the file, read one line at a time.

    A section starts at a line that begins with the header and ends at the first later
    non-blank line that is not indented.
    """
    section = None
    with open(path, 'r', encoding=_encoding(path), errors='replace', newline=None) as handle:
        for line in handle:
            text = line.rstrip('\r\n')
            if section is not None:
                if not text.strip() or text[:1].isspace():
                    section.append(text)
                    continue
                yield section
                section = None
            if text.strip('\ufeff \t').startswith(_HEADER):
                section = []
    if section is not None:
        yield section


def _parse_section(lines):
    """(history lines, live grants, uid->package) from the lines of one section.

    Packages can share a UID, so a UID whose grants name more than one package is left out.
    """
    uid_packages, live, history = {}, [], []
    uid, current = None, None
    in_history, unread, unread_grants = False, 0, 0
    for line in lines:
        if 'Uri Permission History' in line:
            in_history = True
            continue
        if in_history:
            match = _HISTORY.match(line)
            if match:
                stamp, sign, history_uid, uri, user, prefix, source = match.groups()
                history.append((stamp, sign, history_uid, uri, bool(prefix), source or '', user))
            elif line.strip():
                unread += 1
            continue
        match = _UID_HOLDS.match(line)
        if match:
            uid, current = match.group(1), None
            continue
        match = _PERMISSION.match(line)
        if match:
            current = {'uid': uid, 'uri': match.group(1), 'user': match.group(2), 'package': '', 'create': '',
                       'prefix': bool(match.group(3)), 'source': '', 'mode': '', 'persistable': '', 'persisted': ''}
            live.append(current)
            continue
        if line.lstrip().startswith('UriPermission{'):
            # Without this, the lines below it would be read into the grant before it.
            unread_grants, current = unread_grants + 1, None
            continue
        if current is not None:
            target = _TARGET.search(line)
            if target:
                current['package'] = target.group(1)
                if uid is not None:
                    uid_packages.setdefault(uid, set()).add(target.group(1))
            source = _SOURCE.search(line)
            if source:
                current['source'] = source.group(1)
            modes = _MODE_LINE.search(line)
            if modes:
                current['mode'], _, _, current['persistable'], current['persisted'] = modes.groups()
            create = _CREATE.search(line)
            if create:
                current['create'] = create.group(1)
    if unread_grants:
        logfunc(f'URI permissions dumpsys: {unread_grants} UriPermission line(s) in a form this module does not read '
                'were left out')
    if unread:
        logfunc(f'URI permissions dumpsys: {unread} history line(s) in a form this module does not read were left out')
    return history, live, {key: min(names) for key, names in uid_packages.items() if len(names) == 1}


def _captures(context, label):
    """[(path, capture name, history, live, uid->package)] for every section in the matched files.

    The capture name is the path in the extraction, with the section's number when the file holds several.
    """
    found = []
    for file_found in unique_files(context):
        path = str(file_found)
        if os.path.isdir(path):
            continue
        try:
            sections = list(_sections(path))
        except OSError as error:
            logfunc(f'{label}: could not read {os.path.basename(path)}: {type(error).__name__}')
            continue
        name = context.get_relative_path(path)
        for number, section in enumerate(sections, 1):
            capture = f'{name} (section {number})' if len(sections) > 1 else name
            found.append((path, capture) + _parse_section(section))
    return found


def _finish(headers, data_list, sources):
    """Add Source File only when the rows come from more than one capture."""
    if len({row[-1] for row in data_list}) > 1:
        headers = headers + ('Source File',)
    else:
        data_list = [row[:-1] for row in data_list]
    return headers, data_list, '\n'.join(sources)


def _scope(prefix):
    return 'URI and everything below it' if prefix else 'One URI'


@artifact_processor
def uri_permission_history_dumpsys(context):
    data_headers = ('Time (device local, as printed)', 'Event', 'UID', 'Receiving Package', 'Source Package',
                    'Source User', 'Scope', 'URI')
    data_list, sources = [], []
    for path, capture, history, _, uid_package in _captures(context, 'Android URI Permission History'):
        if path not in sources:
            sources.append(path)
        for stamp, sign, uid, uri, prefix, source, user in history:
            data_list.append((stamp, 'Add' if sign == '+' else 'Remove', uid, uid_package.get(uid, ''), source,
                              user, _scope(prefix), uri, capture))
    return _finish(data_headers, data_list, sources)


@artifact_processor
def uri_permissions_live_dumpsys(context):
    data_headers = ('UID', 'Receiving Package', 'Source Package', 'Source User',
                    ('Persisted Create (UTC)', 'datetime'), 'Scope', 'URI Form', 'Provider', 'Document ID', 'URI', 'Access', 'Persisted State',
                    'Persistable (as stored)', 'Persisted (as stored)')
    data_list, sources = [], []
    for path, capture, _, live, _ in _captures(context, 'Android Live URI Permissions'):
        if path not in sources:
            sources.append(path)
        for grant in live:
            form, provider, document_id = split_uri(grant['uri'])
            try:
                mode_value = int(grant['mode'], 16)
                persisted_value = int(grant['persisted'], 16)
            except ValueError:
                mode_value, persisted_value = None, None
            access = '' if mode_value is None else _access(mode_value)
            state = '' if persisted_value is None else ('Persisted' if persisted_value else 'Not persisted')
            created = _utc_ms(grant['create']) if grant['create'] else ''
            data_list.append((grant['uid'], grant['package'], grant['source'], grant['user'], created,
                              _scope(grant['prefix']), form, provider,
                              document_id, grant['uri'], access, state, grant['persistable'], grant['persisted'],
                              capture))
    return _finish(data_headers, data_list, sources)
