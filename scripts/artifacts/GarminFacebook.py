__artifacts_v2__ = {
    "get_garminFB": {
        "name": "Garmin - Facebook Account",
        "description": "Facebook account profile and the account id and the token's refresh and expiry times cached in the Garmin Connect com.facebook shared_prefs XML. The access token value and the anonymous device GUID are not reported.",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "Reports the Facebook profile and token records cached in the Garmin Connect "
                 "com.facebook shared_prefs XML when present. Parses that XML only; no online lookup "
                 "is made. The "
                 "profile record (name, id and the other profile fields) and, from the token record, "
                 "the account user_id and the last_refresh, data_access_expiration_time and expires_at "
                 "times are reported; those three times are converted to UTC, read as milliseconds "
                 "when 13 digits long and as seconds otherwise. The cached access-token value itself "
                 "and the anonymousAppDeviceGUID are not reported. On the tested images the cached "
                 "profile and access-token records were not present in the files, so the artifact "
                 "produced no rows and the profile and token field mapping is implemented but not "
                 "exercised on these images.",
        "paths": ('*/com.garmin.android.apps.connectmobile/shared_prefs/com.facebook*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "activity",
        "sample_data": {
            "hickman_a13": "Android 13 | com.garmin.android.apps.connectmobile vc 6998 | 0 rows (cached profile and access-token records not present)",
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 0 rows (cached profile and access-token records not present)",
            "pixel3_a12": "Android 12 | com.garmin.android.apps.connectmobile vc 6255 | 0 rows (cached profile and access-token records not present)",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows (cached profile and access-token records not present)",
        },
    }
}

import datetime
import json
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.artifacts.storagePathViews import unique_files

_CACHED_TOKEN = "com.facebook.AccessTokenManager.CachedAccessToken"
_CACHED_PROFILE = "com.facebook.ProfileManager.CachedProfile"
_TS_KEYS = ("last_refresh", "data_access_expiration_time", "expires_at")
# From the token record keep the account id and the expiry/refresh times only, never the
# token value. user_id identifies the linked Facebook account when no profile is cached.
_TOKEN_KEEP = ("user_id",) + _TS_KEYS


def _fb_ts(value):
    try:
        v = int(value)
    except (ValueError, TypeError):
        return str(value)
    try:
        dt = (datetime.datetime.fromtimestamp(v / 1000, datetime.timezone.utc)
              if len(str(abs(v))) == 13
              else datetime.datetime.fromtimestamp(v, datetime.timezone.utc))
        return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    except (ValueError, OverflowError, OSError):
        return str(value)


def _s(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return value


@artifact_processor
def get_garminFB(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        source_paths.append(file_found)
        try:
            root = ET.parse(file_found).getroot()
        except (ET.ParseError, OSError, ValueError) as exc:
            logfunc(f'Garmin Facebook: could not parse {file_found}: {exc}')
            continue

        cached = {}
        for child in root:
            name = child.attrib.get("name")
            if name in (_CACHED_TOKEN, _CACHED_PROFILE):
                if "value" in child.attrib:
                    cached[name] = child.attrib["value"]
                elif child.text:
                    cached[name] = child.text

        # Token record: report only the expiry/refresh times, never the token value.
        token_raw = cached.get(_CACHED_TOKEN)
        if token_raw:
            try:
                token_obj = json.loads(token_raw)
            except (ValueError, TypeError):
                logfunc(f'Garmin Facebook: cached token in {file_found} is not JSON; not reported')
            else:
                for key in _TOKEN_KEEP:
                    if key in token_obj:
                        value = _fb_ts(token_obj[key]) if key in _TS_KEYS else _s(token_obj[key])
                        data_list.append((key, value))

        # Profile record: the linked account identity.
        profile_raw = cached.get(_CACHED_PROFILE)
        if profile_raw:
            try:
                profile = json.loads(profile_raw)
            except (ValueError, TypeError):
                logfunc(f'Garmin Facebook: cached profile in {file_found} is not JSON; not reported')
            else:
                for key, value in profile.items():
                    data_list.append((key, _s(value)))

    data_headers = ('Name', 'Value')
    return data_headers, data_list, '\n'.join(source_paths)
