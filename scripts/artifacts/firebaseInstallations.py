__artifacts_v2__ = {
    "firebaseInstallations": {
        "name": "Firebase Installations",
        "description": "Firebase installation records kept by apps in PersistedInstallation JSON files",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-09",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 38 rows",
            "hickman_a13": "Android 13 | 85 rows",
            "pixel3_a11": "Android 11 | 41 rows",
            "pixel3_a12": "Android 12 | 74 rows",
            "pixel7a_a14": "Android 14 | 85 rows",
            "samsunga53_a14": "Android 14 | 62 rows",
            "userb2_a13": "Android 13 | 36 rows",
        },
        "notes": "One row per PersistedInstallation.<key>.json file; the duplicate storage views of one "
                 "file are read once and a second Android user's file adds its own row. Package is the "
                 "app folder holding the files folder of the file and Android User the user whose storage "
                 "holds it, both taken from the evidence path. Firebase App Name and Firebase App ID are "
                 "the two base64 parts of the file name decoded; the Firebase project number is the second "
                 "part of the App ID. Installation ID, Status, Registration Error and Expires In are the "
                 "Fid, Status, FisError and ExpiresInSecs keys as stored. Token Created is "
                 "TokenCreationEpochInSecs read as Unix seconds in UTC by the device clock; 0 is shown "
                 "blank, and a value that is not a number (a JSON true or false included) or is out of range is shown blank and logged. "
                 "Token Expires (server) is the exp claim of the AuthToken JWT, Unix seconds set by the "
                 "Firebase server; it is read only from a token of exactly three non-empty dot-separated "
                 "segments whose payload is base64url, and is blank otherwise. The AuthToken and RefreshToken values are not reported: they are "
                 "credentials of the app's Firebase installation, not of a user account, and the JWT "
                 "claims (appId, exp, fid, projectNumber) repeat the other columns. On the public images in "
                 "sample_data exp equalled TokenCreationEpochInSecs plus ExpiresInSecs within 4 seconds on "
                 "418 of the 419 rows with a token, so the gap between the two times is the difference between the JWT "
                 "expiry claim and the expiry computed from the stored device timestamp plus the duration; it "
                 "includes any delay between the server issuing the token and the SDK recording its creation "
                 "time, and is not a measure of the device clock alone. FisError was "
                 "held by the Status 4 files, which had no token, and by one Status 3 file with a token on "
                 "userb2_a13. A row is an installation record the app's Firebase SDK persisted, with or "
                 "without a token; Token Created is the stored creation time of the token when the file "
                 "holds one, not a time the app was opened or signed in to. The pattern is not anchored to one "
                 "package because the Firebase SDK writes the same file in each app that uses it. The "
                 "Garmin Connect copy is read like the others; GarminPersistent also reports the first "
                 "Garmin Connect file it finds. A file that cannot be read or is not a JSON object is "
                 "logged and gives no row (JSON nested too deeply to read included); the source paths list the files that gave a row.",
        "paths": ('*/PersistedInstallation.*.json',),
        "output_types": "standard",
        "artifact_icon": "key"
    },
}

import base64
import json

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc


def _b64(part):
    try:
        return base64.urlsafe_b64decode(part + '=' * (-len(part) % 4)).decode('utf-8')
    except (ValueError, UnicodeDecodeError):
        return part


def _utc(value):
    """Unix seconds as a UTC datetime; '' for 0 or a missing value; None when it cannot be converted."""
    if isinstance(value, bool):
        return None
    if value in (None, '', 0):
        return ''
    if not isinstance(value, (int, float)):
        return None
    try:
        return convert_unix_ts_to_utc(value)
    except (ValueError, OverflowError, OSError):
        return None


def _server_expiry(token):
    """The exp claim of the AuthToken JWT as a UTC datetime; '' when there is none or it cannot be read."""
    try:
        segments = token.split('.')
        if len(segments) != 3 or not all(segments):
            return ''
        # strict base64url: a segment that is not base64 (raw JSON, say) gives no expiry
        part = segments[1].replace('-', '+').replace('_', '/')
        exp = json.loads(base64.b64decode(part + '=' * (-len(part) % 4), validate=True).decode('utf-8')).get('exp')
    except (AttributeError, ValueError, RecursionError):
        return ''
    return _utc(exp) or ''


@artifact_processor
def firebaseInstallations(context):
    data_headers = (('Token Created', 'datetime'), 'Android User', ('Token Expires (server)', 'datetime'), 'Package',
                    'Firebase App Name', 'Firebase App ID', 'Installation ID', 'Status (as stored)',
                    'Registration Error', 'Expires In (seconds)')
    data_list, sources = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found).replace('\\', '/')
        parts = relative.split('/')
        name = parts[-1]
        package = parts[-3] if len(parts) >= 3 and parts[-2] == 'files' else ''
        try:
            with open(file_found, encoding='utf-8') as f:
                d = json.load(f)
        except (OSError, ValueError, UnicodeDecodeError, RecursionError) as ex:
            logfunc(f'Firebase Installations: {relative} not read: {type(ex).__name__}')
            continue
        if not isinstance(d, dict):
            logfunc(f'Firebase Installations: {relative} not read: not a JSON object')
            continue
        app_name, _, app_id = name[len('PersistedInstallation.'):-len('.json')].partition('+')
        created = _utc(d.get('TokenCreationEpochInSecs'))
        if created is None:
            logfunc(f'Firebase Installations: {relative}: TokenCreationEpochInSecs is not a usable Unix time')
            created = ''
        data_list.append((created, android_user(relative), _server_expiry(d.get('AuthToken', '')), package,
                          _b64(app_name), _b64(app_id), d.get('Fid', ''), d.get('Status', ''),
                          d.get('FisError', ''), d.get('ExpiresInSecs', '')))
        sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
