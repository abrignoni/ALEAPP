__artifacts_v2__ = {
    "googleHomeInfo": {
        "name": "Google Home - Home and Account",
        "description": "Reads the home record stored by the Google Home app: home name, address, "
                       "coordinates and time zone, with the signed-in account and refresh times "
                       "from the app preferences.",
        "author": "@AzkaAzkun",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": (
            "Sources: files/home_graph_<base64 account>.proto (the home record, field 2 of the "
            "message) and shared_prefs/com.google.android.apps.chromecast.app_preferences.xml and "
            "com.google.android.apps.chromecast.app_preferences_no_backup.xml. The home name, "
            "address, coordinates and time zone are reported as stored in the home record. "
            "Home Record Time is the millisecond value in field 5 of the address block; its "
            "meaning is not documented and it is shown as stored. Home Graph Last Refreshed and "
            "Third Party Agent Info Created come from the preference keys of those names. "
            "Selected Home is Yes when current_home_id_<account> equals the Home ID. "
            "Stores read but not reported: the room types and device types lists in the same "
            "protobuf file, and files/third_party_providers_<account>.proto. They list the "
            "room types, device types and partner services the app offers, so a row in them "
            "does not depend on anything having been set up in the home. "
            "Not covered: individual devices, named rooms and homes other than "
            "the selected one. The tested image holds one home and no device records. "
            "Tested on one extraction (Android 9, 2022); other app versions are unverified. "
            "An extraction can carry one copy of these files per Android user, and every copy is read."
        ),
        "paths": (
            "*/com.google.android.apps.chromecast.app/files/home_graph_*.proto",
            "*/com.google.android.apps.chromecast.app/shared_prefs/com.google.android.apps.chromecast.app_preferences*.xml",
        ),
        "output_types": "standard",
        "artifact_icon": "home",
        "sample_data": {
            "2022 CTF - Android-001": "Android 9 | 1 row | home record with name, address, "
                                      "coordinates, time zone and account; no device records",
        },
    }
}

import base64
import os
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
    try:
        return base64.urlsafe_b64decode(stem + "=" * (-len(stem) % 4)).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return ""


def _read_prefs(path):
    values = {}
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as err:
        logfunc(f"Google Home - could not read {os.path.basename(path)}: {err}")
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


def _read_home(path):
    """The fields of the home record in a home_graph proto, or None when there is none."""
    try:
        with open(path, "rb") as handle:
            message, _ = blackboxprotobuf.decode_message(handle.read(), _HOME_TYPEDEF)
    except (OSError, LookupError, ValueError, TypeError, DecodeError) as err:
        logfunc(f"Google Home - could not decode {os.path.basename(path)}: {err}")
        return None
    home = message.get("2")
    if not isinstance(home, dict):
        return None
    location = home.get("3") if isinstance(home.get("3"), dict) else {}
    coords = location.get("2") if isinstance(location.get("2"), dict) else {}
    parts = location.get("7") if isinstance(location.get("7"), dict) else {}
    owner = home.get("4") if isinstance(home.get("4"), dict) else {}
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
        "owner": _text(owner.get("1")),
    }


@artifact_processor
def googleHomeInfo(context):
    data_headers = (
        ("Home Record Time", "datetime"), "Account", "Home ID", "Home Name", "Address",
        "Street", "City", "State", "Postal Code", "Country", "Latitude", "Longitude",
        "Time Zone", "Selected Home", ("Home Graph Last Refreshed", "datetime"),
        ("Third Party Agent Info Created", "datetime"), "Android User", "Source File",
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
        home = _read_home(path)
        if home is None:
            continue
        sources.append(path)
        user = android_user(context.get_relative_path(path))
        prefs = prefs_by_user.get(user, {})
        account = _account_from_filename(path) or home["owner"]
        selected = prefs.get(f"current_home_id_{account}")
        data_list.append((
            _ts(home["record_ts"]), account, home["home_id"], home["name"], home["address"],
            home["street"], home["city"], home["state"], home["postal"], home["country"],
            home["lat"], home["lon"], home["tz"],
            "" if selected is None else ("Yes" if selected == home["home_id"] else "No"),
            _ts(prefs.get(f"home_graph_last_refreshed_{account}")),
            _ts(prefs.get(f"THIRD_PARTY_AGENT_INFO_FILE_CREATION_TIMESTAMP_{account}")),
            user, path,
        ))

    return data_headers, data_list, "\n".join(sources)
