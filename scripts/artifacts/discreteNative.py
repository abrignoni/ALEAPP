__artifacts_v2__ = {
    "get_discreteNative": {
        "name": "App Camera, Microphone and Location Use",
        "description": "Times an app's use of the location, camera or microphone was recorded in the app ops discrete files, with the operation, the state the app was in and the duration when stored. Any other operation a file holds is reported too.",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2022-01-19",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from the files of system/appops/discrete, one row per entry (e "
                 "element). On the 19 tested images the operations were FINE_LOCATION, "
                 "COARSE_LOCATION, CAMERA, RECORD_AUDIO (the microphone), "
                 "PHONE_CALL_MICROPHONE and RECEIVE_SOUNDTRIGGER_AUDIO. AOSP's constant for "
                 "the last is OP_RECEIVE_AMBIENT_TRIGGER_AUDIO.\n"
                 "Operation is the AOSP name of the stored op number, or the number when the "
                 "table has no name for it. App State is the process state AOSP names for the "
                 "stored us value. AOSP describes TOP as the top foreground app, FOREGROUND as "
                 "a foreground app, BACKGROUND as a background app, CACHED as a cached app and "
                 "PERSISTENT as a foreground persistent app. Access Flag is the name of the "
                 "stored f value. SELF is an access the app made for itself, a PROXY name an "
                 "access the app made on behalf of another app, and a PROXIED name an access "
                 "another app made on this app's behalf. A value AOSP does not name is shown "
                 "as its number; no tested image held one. The names and references are in the "
                 "App Ops Recent Accesses artifact.\n"
                 "Android User is the UID divided by 100000 and rounded down, the range AOSP "
                 "gives each user. Timestamp is the note time (nt) in Unix milliseconds. "
                 "Duration is nd, in milliseconds, divided by 1000 and rounded to one decimal "
                 "place. It is blank when the entry has no nd.\n"
                 "The list is not a count of accesses. By default AOSP does not add a second "
                 "access in the same clock minute when the app, operation, attribution tag, "
                 "state, flag, attribution flags, chain id and rounded duration are all the "
                 "same, and it deletes files past an age limit. The attribution flags (af) and "
                 "chain id (ci) of an entry are not reported. Reference: AOSP, "
                 "DiscreteRegistry.java at android-15.0.0_r1, "
                 "https://android.googlesource.com/platform/frameworks/base/+/4e43ad12e1b211f15152e9c5b16b0fe88e6b93f3/services/core/java/com/android/server/appop/DiscreteRegistry.java#83",
        "paths": ('*/system/appops/discrete/**',),
        "output_types": "standard",
        "artifact_icon": "camera",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 3376 rows",
            "anne_a15": "Android 15 | 6098 rows",
            "emu_a15_oss_v6": "Android 15 | 63 rows",
            "emu_a15_oss_v7": "Android 15 | 137 rows",
            "emu_a15_oss_v9": "Android 15 | 156 rows",
            "falken_a326u_a13": "Android 13 | 4588 rows",
            "hickman_a13": "Android 13 | 6976 rows",
            "kevin_pocox7_a15": "Android 15 | 3939 rows",
            "pixel3_a12": "Android 12 | 910 rows",
            "pixel7a_a14": "Android 14 | 12214 rows",
            "russell_a14": "Android 14 | 684 rows",
            "russell_pixel6a_a13": "Android 13 | 6777 rows",
            "s20fe_a13": "Android 13 | 28 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 5952 rows",
            "samsunga53_a14": "Android 14 | 16 rows",
            "samsungs20_a13": "Android 13 | 296 rows",
            "sharon_a13": "Android 13 | 4070 rows",
            "sharon_a14": "Android 14 | 662 rows",
            "userb2_a13": "Android 13 | 20 rows",
        },
    }
}

import datetime
import os
import re
import xml.etree.ElementTree as ET

from scripts.artifacts.appOpsAccesses import OP_FLAGS
from scripts.artifacts.appOpsHistoryDb import PER_USER_RANGE, _flag_names, _op_name, _uid_state
from scripts.ilapfuncs import artifact_processor, abxread, checkabx, logfunc


def _user(uid):
    """The Android user of a uid: UserHandle.PER_USER_RANGE uids each."""
    try:
        return str(int(uid) // PER_USER_RANGE)
    except (TypeError, ValueError):
        return ''


def timestampcalc(timevalue):
    if timevalue in (None, ''):
        return ''
    return datetime.datetime.fromtimestamp(int(timevalue) / 1000, datetime.timezone.utc)


INVALID_XML_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
BARE_AMPERSAND = re.compile(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9A-Fa-f]+);)')


def _parse_xml(file_found):
    """Parse XML, recovering from invalid tokens / unescaped ampersands; empty element if unparseable."""
    try:
        return ET.parse(file_found).getroot()
    except ET.ParseError:
        with open(file_found, encoding='utf-8', errors='replace') as f:
            xml = BARE_AMPERSAND.sub('&amp;', INVALID_XML_CHARS.sub('', f.read()))
        try:
            return ET.fromstring(xml)
        except ET.ParseError as ex:
            logfunc(f'Skipping unparseable XML {file_found}: {ex}')
            return ET.Element('empty')


@artifact_processor
def get_discreteNative(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = []
    for file_found in files_found:
        file_found = str(file_found)

        if not os.path.isfile(file_found):
            continue

        source_paths.append(file_found)
        if (checkabx(file_found)):
            multi_root = False
            root = abxread(file_found, multi_root).getroot()
        else:
            root = _parse_xml(file_found)

        for uid in root:
            user = _user(uid.get('ui'))
            for package in uid:
                for operation in package:
                    code = operation.get('op', '')
                    name = _op_name(code) or code
                    for tag in operation:
                        for entry in tag:
                            duration = entry.get('nd')
                            data_list.append((
                                timestampcalc(entry.get('nt')), package.get('pn', ''), name,
                                _uid_state(entry.get('us')),
                                '' if duration is None else round(int(duration) / 1000, 1),
                                _flag_names(entry.get('f'), OP_FLAGS, '0'), tag.get('at', ''), user))

    data_headers = (('Timestamp', 'datetime'), 'Package Name', 'Operation', 'App State',
                    'Duration (Seconds)', 'Access Flag', 'Attribution Tag', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
