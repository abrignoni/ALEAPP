__artifacts_v2__ = {
    "googleHomeInfo": {
        "name": "Google Home - Home and Account",
        "description": "Reads the home record stored by the Google Home app: home name, address, "
                       "coordinates and time zone. Adds the account named in the home file's name and "
                       "two times from the app preferences. A row is written only when a home record "
                       "exists.",
        "author": "@AzkaAzkun",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": (
            "Sources: files/home_graph_<base64 account>.proto (the home record, field 2 of the "
            "message; a file without that field gives no row and is still listed as a source) and shared_prefs/com.google.android.apps.chromecast.app_preferences.xml and "
            "com.google.android.apps.chromecast.app_preferences_no_backup.xml. The home name, "
            "address, coordinates and time zone are reported as stored in the home record. "
            "No published schema was found for the file: the fields were identified from their "
            "content on the tested images. Home Record Time is field 5 of the address block, a "
            "13-digit value read as Unix milliseconds and shown as UTC; what it records is not "
            "established. Home Graph Last Refreshed is home_graph_last_refreshed_<account> and Third "
            "Party Agent Info File Created is THIRD_PARTY_AGENT_INFO_FILE_CREATION_TIMESTAMP_<account>, "
            "both 13-digit values on the tested images, read as Unix milliseconds and shown as UTC; "
            "what the app does at those times is not established. "
            "Account comes from the file name only, and is blank with Home Graph Last Refreshed, Third Party "
            "Agent Info File Created and Selected Home when the name is not strict unpadded base64url "
            "or does not decode as UTF-8. Every file name on the tested images decoded. "
            "Selected Home is Yes when current_home_id_<account> equals the Home ID, No when it names "
            "another home, and blank when the key is absent or either identifier is empty. Only Yes "
            "was seen on the tested images. "
            "Not reported: two lists in the same protobuf file (top-level fields 4 and 8), which look "
            "like room type and device type catalogues by content and are present on kevin_pocox7_a15, "
            "where the file holds no home record; and files/third_party_providers_<account>.proto, "
            "which this artifact does not open. "
            "Not covered: devices and named rooms. On hickman_a13, pixel3_a11, pixel3_a12 and "
            "russell_pixel6a_a13 the home record also holds one or two field 7 records, which look like "
            "devices by content and are not reported. "
            "Every tested file holds at most one home. A file that repeats field 2 gives one row per "
            "home, which is covered by a unit test and not by any tested image. "
            "Address, coordinates and time zone are blank on hickman_a13, where the address block is "
            "empty. Street, City, State, Postal Code and Country are blank where the record holds only "
            "the one-line address, as on pixel3_a11 and pixel3_a12. They are filled on "
            "russell_pixel6a_a13 only, where Street joins fields 11 and 6 of that block. "
            "An extraction can carry one copy of these files per Android user, and every copy is read. "
            "On the tested images only user 0 has a home file; a second user's row is covered by a "
            "unit test."
        ),
        "paths": (
            "*/com.google.android.apps.chromecast.app/files/home_graph_*.proto",
            "*/com.google.android.apps.chromecast.app/shared_prefs/com.google.android.apps.chromecast.app_preferences*.xml",
        ),
        "output_types": "all",
        "artifact_icon": "home",
        "sample_data": {
            "hickman_a13": "Android 13 | 1 row (no address)",
            "kevin_pocox7_a15": "Android 15 | 0 rows (the file holds no home record)",
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "russell_a14": "Android 14 | 0 rows (no home_graph file)",
            "russell_pixel6a_a13": "Android 13 | 1 row",
            "userb2_a13": "Android 13 | 0 rows (the file holds no home record)",
        },
    }
}

import base64
import os
import re
import xml.etree.ElementTree as ET

from google.protobuf.message import DecodeError

import scripts.blackboxprotobuf as blackboxprotobuf
from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc

# Only the path to the coordinates needs a hint: the two values are 64 bit floats, which the
# protobuf type guesser would otherwise read as integers.
_HOME_TYPEDEF = {
    "2": {"type": "message", "message_typedef": {
        "3": {"type": "message", "message_typedef": {
            "2": {"type": "message", "message_typedef": {
                "1": {"type": "double"},
                "2": {"type": "double"},
            }},
        }},
    }},
}

_HOME_GRAPH_PREFIX = "home_graph_"
_BASE64URL = re.compile(r"[A-Za-z0-9_-]+")
_PREF_FILES = (
    "com.google.android.apps.chromecast.app_preferences.xml",
    "com.google.android.apps.chromecast.app_preferences_no_backup.xml",
)


def _text(value):
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace")
    return "" if value is None else str(value)


def _account_from_filename(path):
    """The account encoded in home_graph_<unpadded base64url>.proto, or ''."""
    stem = os.path.basename(path)[len(_HOME_GRAPH_PREFIX):-len(".proto")]
    # urlsafe_b64decode drops characters outside the alphabet, so a malformed name could decode
    # to a real account; only names made wholly of base64url characters are decoded.
    if not _BASE64URL.fullmatch(stem):
        return ""
    try:
        return base64.b64decode(stem + "=" * (-len(stem) % 4), altchars=b"-_", validate=True).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return ""


def _read_prefs(path):
    values = {}
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as err:
        logfunc(f"Google Home - could not read {os.path.basename(path)}: {type(err).__name__}")
        return values
    for elem in root:
        name = elem.get("name")
        if name:
            values[name] = elem.get("value") if elem.get("value") is not None else (elem.text or "")
    return values


def _ts(value):
    try:
        return convert_unix_ts_to_utc(int(value)) if value else ""
    except (TypeError, ValueError):
        return ""


def _read_homes(path):
    """The fields of each home record in a home_graph proto; empty when there is none."""
    try:
        with open(path, "rb") as handle:
            message, _ = blackboxprotobuf.decode_message(handle.read(), _HOME_TYPEDEF)
    except (OSError, LookupError, ValueError, TypeError, DecodeError) as err:
        logfunc(f"Google Home - could not decode {os.path.basename(path)}: {type(err).__name__}")
        return []
    homes = message.get("2")
    if not isinstance(homes, list):
        homes = [homes]
    return [_home_fields(home) for home in homes if isinstance(home, dict)]


def _home_fields(home):
    location = home.get("3") if isinstance(home.get("3"), dict) else {}
    coords = location.get("2") if isinstance(location.get("2"), dict) else {}
    parts = location.get("7") if isinstance(location.get("7"), dict) else {}
    street = " ".join(p for p in (_text(parts.get("11")), _text(parts.get("6"))) if p)
    return {
        "home_id": _text(home.get("1")),
        "name": _text(home.get("2")),
        "address": _text(location.get("1")),
        "street": street,
        "city": _text(parts.get("5")),
        "state": _text(parts.get("3")),
        "postal": _text(parts.get("12")),
        "country": _text(parts.get("2")),
        "lat": coords.get("1", "") if isinstance(coords.get("1"), float) else "",
        "lon": coords.get("2", "") if isinstance(coords.get("2"), float) else "",
        "tz": _text(location.get("6")),
        "record_ts": location.get("5", ""),
    }


def _selected(selected_id, home_id):
    """Yes or No only when both identifiers are present; otherwise blank."""
    if not selected_id or not home_id:
        return ""
    return "Yes" if selected_id == home_id else "No"


@artifact_processor
def googleHomeInfo(context):
    data_headers = (
        ("Home Graph Last Refreshed", "datetime"), ("Home Record Time", "datetime"),
        ("Third Party Agent Info File Created", "datetime"), "Account", "Home ID", "Home Name", "Address",
        "Street", "City", "State", "Postal Code", "Country",
        ("Latitude", "latitude"), ("Longitude", "longitude"), "Time Zone", "Selected Home", "Android User",
    )
    data_list = []
    sources = []

    files = [str(f) for f in unique_files(context)]
    prefs_by_user = {}
    for path in files:
        if os.path.basename(path) in _PREF_FILES:
            user = android_user(context.get_relative_path(path))
            prefs_by_user.setdefault(user, {}).update(_read_prefs(path))
            sources.append(path)

    for path in files:
        name = os.path.basename(path)
        if not (name.startswith(_HOME_GRAPH_PREFIX) and name.endswith(".proto")):
            continue
        sources.append(path)
        user = android_user(context.get_relative_path(path))
        prefs = prefs_by_user.get(user, {})
        account = _account_from_filename(path)
        for home in _read_homes(path):
            selected = prefs.get(f"current_home_id_{account}")
            data_list.append((
                _ts(prefs.get(f"home_graph_last_refreshed_{account}")), _ts(home["record_ts"]),
                _ts(prefs.get(f"THIRD_PARTY_AGENT_INFO_FILE_CREATION_TIMESTAMP_{account}")),
                account, home["home_id"], home["name"], home["address"],
                home["street"], home["city"], home["state"], home["postal"], home["country"],
                home["lat"], home["lon"], home["tz"],
                _selected(selected, home["home_id"]),
                user,
            ))

    return data_headers, data_list, "\n".join(sources)
