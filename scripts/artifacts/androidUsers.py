__artifacts_v2__ = {
    "android_users": {
        "name": "Android Users and Profiles",
        "description": "Android user/profile records and index-only observations under the system users folder, "
                       "with each one's name, type and creation time, and the lastLoggedIn and "
                       "lastEnteredForeground times the platform stored, as stored.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the user records the platform keeps under the system users folder: "
                 "the userlist.xml index and one <id>.xml file per user, each read as ABX binary "
                 "XML or plain XML according to the file's own header. User records are reported "
                 "first, followed by each index entry without a returned matching user record. "
                 "The glob reaches every .xml under that folder because a pattern segment also "
                 "crosses "
                 "path separators, so a file is used only when its name is a number and its root "
                 "element is a user record; anything else, including the per-user "
                 "package-restrictions.xml and settings_ssaid.xml, is skipped. The pattern is not "
                 "anchored on a data/ prefix, because a raw userdata partition image carries the "
                 "same folder without one.\n"
                 "Created, Last Logged In and Last Entered Foreground are Unix milliseconds and "
                 "are the created, lastLoggedIn and lastEnteredForeground attributes as stored. "
                 "Last Entered Foreground records when the device switched to this user, not app "
                 "usage: the platform sets it from setLastEnteredForegroundTimeToNow, called for "
                 "the user being switched to in onUserSwitching and for the system user in "
                 "onUserStarting. Reference: Android Open Source Project, "
                 "UserManagerService.java at android-14.0.0_r1, lines 699 to 733; the attribute "
                 "is not in that file at android-13.0.0_r1, and the column is blank where a "
                 "record carries no such attribute. In the same file onUserLoggedIn (lines 6268 "
                 "to 6281) sets lastLoggedIn to the current clock time, when that is past a "
                 "platform minimum, together with lastLoggedInFingerprint; which events call it "
                 "was not traced here, so Last Logged In is reported as stored. A value of 0 or "
                 "less in Created, Last Logged In or Last Entered Foreground is reported as "
                 "blank rather than as 1970. User Type and Flags are reported as "
                 "stored; the type string is the platform's own, such as a full secondary user "
                 "or a managed profile. User Name is blank where the record carries no name "
                 "element. User ID and Serial Number were identical on every tested image and "
                 "are both reported because the platform assigns them separately: a new user "
                 "takes the lowest id not in use, so a removed user's id can come back, while "
                 "the serial is taken from a counter the platform only increments and persists "
                 "as nextSerialNumber in userlist.xml. Reference: Android Open Source Project, "
                 "UserManagerService.java at android-14.0.0_r1, scanNextAvailableIdLocked (line "
                 "6315), mNextSerialNumber (lines 4341 and 4875), "
                 "https://android.googlesource.com/platform/frameworks/base/+/refs/tags/"
                 "android-14.0.0_r1/services/core/java/com/android/server/pm/"
                 "UserManagerService.java (read at that tag only). In Userlist is True when the "
                 "userlist index in the same physical and evidence-relative users folder names "
                 "the user, and a user file present "
                 "without an index entry is reported with In Userlist False. An id that "
                 "userlist.xml names without a returned matching user record has an index-only row, "
                 "with blank attributes. When rows come from more than one system users folder, Users Folder names "
                 "the folder each row came from; otherwise the folder is in the artifact's source list. Duplicate index entries are retained. "
                 "Record Status distinguishes these observations without claiming deletion or a person.\nA returned "
                 "user record with an id other than 0 describes an additional Android user or profile; an extraction can carry "
                 "that user's app storage under data/user/<id>, and the presence of the record "
                 "does not "
                 "establish who used it.",
        "paths": ('*/system/users/*.xml',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "adams_ss134dl_a03s_logical": "0 rows",
            "adams_ss135dl_a13": "Android 13 | 1 row",
            "anne_a15": "Android 15 | 1 row",
            "cookbook_a11": "Android 11 | 2 rows",
            "df020_mavic_pro_android": "0 rows",
            "emu_a15_oss_v1": "Android 15 | 2 rows",
            "falken_a326u_a13": "Android 13 | 1 row",
            "galaxys10_a10": "Android 10 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 1 row",
            "hc_pixel8pro_a17_ail": "Android 17 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 1 row",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 1 row",
            "pixel7a_a14": "Android 14 | 1 row",
            "russell_a14": "Android 14 | 2 rows",
            "russell_pixel6a_a13": "Android 13 | 2 rows",
            "s20fe_a13": "Android 13 | 1 row",
            "samsunga53_a14": "Android 14 | 1 row",
            "samsungs20_a13": "Android 13 | 2 rows",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | 1 row",
            "userb2_a13": "Android 13 | 1 row",
        },
    },
}

import os
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import abxread, artifact_processor, checkabx, convert_unix_ts_to_utc, logfunc


def _root(path):
    """The XML root, reading ABX binary XML or plain XML as the file requires."""
    if checkabx(path):
        return abxread(path, False).getroot()
    return ET.parse(path).getroot()


def _ms(value):
    """Unix milliseconds as an aware UTC datetime; 0 and empty are reported as blank."""
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        return ''
    if number <= 0:
        return ''
    return convert_unix_ts_to_utc(number)


def _child_text(element, tag):
    found = element.find(tag)
    if found is None:
        return ''
    return (found.text or '').strip()


def _scope(context, path):
    """Ownership requires both staged parent and uncanonicalized evidence parent."""
    return (os.path.dirname(os.path.abspath(path)),
            os.path.dirname(str(context.get_relative_path(path)).replace('\\', '/')))


@artifact_processor
def android_users(context):
    data_headers = (
        ('Created', 'datetime'),
        ('Last Logged In', 'datetime'),
        ('Last Entered Foreground', 'datetime'),
        'User ID',
        'User Name',
        'User Type (as stored)',
        'Serial Number',
        'Flags (as stored)',
        'Profile Badge (as stored)',
        'In Userlist',
        'Last Logged In Fingerprint',
        'Record Status',
    )
    data_list = []
    sources = []
    listed = {}
    index_entries = []
    returned = {}
    issues = {}
    user_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        scope = _scope(context, file_found)
        name = os.path.basename(file_found)
        parent = os.path.basename(os.path.dirname(file_found))
        if parent != 'users':
            continue
        if name == 'userlist.xml':
            try:
                root = _root(file_found)
            except Exception as error:  # pylint: disable=broad-except
                logfunc(f'Android Users: could not read {name}: {error}')
                continue
            if root.tag == 'users':
                for entry in root.findall('user'):
                    if entry.get('id'):
                        user_id = str(entry.get('id'))
                        listed.setdefault(scope, set()).add(user_id)
                        index_entries.append((scope, file_found, user_id))
                sources.append(file_found)
            else:
                logfunc(f'Android Users: non-users index root in {context.get_relative_path(file_found)}')
        elif name[:-4].isdigit() and name.endswith('.xml'):
            user_files.append(file_found)

    for file_found in sorted(user_files):
        scope = _scope(context, file_found)
        filename_id = os.path.basename(file_found)[:-4]
        try:
            root = _root(file_found)
        except Exception as error:  # pylint: disable=broad-except
            issues[(scope, filename_id)] = 'unreadable matched user file'
            logfunc(f'Android Users: could not read {context.get_relative_path(file_found)}: {error}')
            continue
        if root.tag != 'user':
            issues[(scope, filename_id)] = 'matched XML root is not user'
            logfunc(f'Android Users: non-user record root in {context.get_relative_path(file_found)}')
            continue
        user_id = str(root.get('id', os.path.basename(file_found)[:-4]))
        data_list.append((
            _ms(root.get('created')),
            _ms(root.get('lastLoggedIn')),
            _ms(root.get('lastEnteredForeground')),
            user_id,
            _child_text(root, 'name'),
            root.get('type', ''),
            root.get('serialNumber', ''),
            root.get('flags', ''),
            root.get('profileBadge', ''),
            user_id in listed.get(scope, set()),
            root.get('lastLoggedInFingerprint', ''),
            'User record',
            scope[1],
        ))
        sources.append(file_found)
        returned.setdefault(scope, set()).add(user_id)
        if user_id != filename_id:
            issues[(scope, filename_id)] = 'matched user record returned a different ID'

    for scope, index_path, user_id in index_entries:
        if user_id in returned.get(scope, set()):
            continue
        reason = issues.get((scope, user_id), 'no matched user file')
        status = f'Index entry without returned user record ({reason})'
        data_list.append(('', '', '', user_id, '', '', '', '', '', True, '',
                          status, scope[1]))
        logfunc(f'Android Users: index ID {user_id!r} in {context.get_relative_path(index_path)}: {reason}')

    # Name the users folder only when rows come from more than one; otherwise User ID
    # already separates the rows and the report's source list names the folder.
    if len({row[-1] for row in data_list}) > 1:
        data_headers += ('Users Folder',)
    else:
        data_list = [row[:-1] for row in data_list]
    return data_headers, data_list, '\n'.join(sources)
