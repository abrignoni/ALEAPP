"""
Parses Facebook's LightSharedPreferences ("app_light_prefs") stores on Android.

Facebook's Android apps keep small key/value stores under
``<app data>/app_light_prefs/<package>/`` rather than only in the ordinary
``shared_prefs`` XML.  The files are a compact binary format, decoded here, and
include the signed-in user's profile: name, username, email, phone, gender and
the three components of the date of birth (birth_date_year, birth_date_month and
birth_date_day).

Two artifacts are defined:

* Facebook - Light Prefs User Profile
    One row per logged_in_* store, with the date of birth assembled from its
    three stored components.
* Facebook - Light Prefs Keys
    One row per key in every Facebook LightSharedPreferences store.  Values of
    credential-like keys are redacted; the key names and types are kept.

The format, as verified on the 2026 MSAB CTF Android image:

    header
        byte 0       version (1 on every store read)
        bytes 1..4   number of entries, uint32 big-endian
    entry, repeated count times
        byte 0       type
        bytes 1..2   key length, uint16 big-endian
        key          UTF-8
        value:
            0  Boolean     1 byte
            1  Integer     4 bytes, signed big-endian
            2  Long        8 bytes, signed big-endian
            3  Float       4 bytes, IEEE-754 big-endian
            4  Double      8 bytes, IEEE-754 big-endian
            5  String      2-byte big-endian length + UTF-8
            6  String Set  4-byte big-endian member count, then each string

Types 7 and above were not present on the tested stores and are refused rather
than guessed.  A truncated store (for example a *.tmp written while the app was
running) is logged and skipped.
"""

import datetime
import json
import struct

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

__artifacts_v2__ = {
    "facebookLightPrefsProfile": {
        "name": "Facebook - Light Prefs User Profile",
        "description": "The signed-in Facebook account recorded in the app's "
                       "app_light_prefs/logged_in_* store: Facebook ID, name, username, "
                       "email, phone, gender, date of birth and registration time.",
        "author": "Uliana Bulatova",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Source: app_light_prefs/<package>/logged_in_<id> of com.facebook.katana "
                 "(Facebook), com.facebook.orca (Messenger) and com.facebook.lite "
                 "(Facebook Lite). The files are binary LightSharedPreferences stores: a "
                 "version byte, a uint32 big-endian entry count, then entries of a type "
                 "byte, a uint16 big-endian key length, the UTF-8 key and a typed value. "
                 "Types 0 Boolean, 1 Integer, 2 Long, 3 Float, 4 Double, 5 String and "
                 "6 String Set were seen on the 2026 MSAB CTF Android image; types 7 and "
                 "above were not seen there and are refused, with the file logged and "
                 "skipped. Date of Birth is assembled from birth_date_year, "
                 "birth_date_month and birth_date_day. Those three keys hold no time and "
                 "no zone, so the result is a date (YYYY-MM-DD) and not a timestamp; it is "
                 "blank when a component is missing or the three do not form a real "
                 "calendar date. Registration Time is registration_time read as Unix "
                 "seconds. Email joins the members of the emails String Set with '; '. "
                 "Phone reads the phone_full_number values from the JSON array in phones "
                 "and falls back to the stored text when it is not that shape. The "
                 "profile picture URL is reported as text and is not fetched by the "
                 "report. A truncated logged_in_* file, such as a .tmp written while the "
                 "app was running, is logged and skipped with no row. The key names are "
                 "the app's own; their meanings are taken from the names and from the "
                 "values read beside them. When two packages hold the same account, each "
                 "package produces its own row. Android User was uniform on the tested "
                 "extraction because the stores were under the primary user; it is kept "
                 "because a multi-user extraction reports each user's copy separately.",
        "paths": ('*/app_light_prefs/com.facebook.katana/logged_in_*',
                  '*/app_light_prefs/com.facebook.orca/logged_in_*',
                  '*/app_light_prefs/com.facebook.lite/logged_in_*'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "2026MSABCTFAndroid": "Android 13 | 2 rows",
        },
    },
    "facebookLightPrefsKeys": {
        "name": "Facebook - Light Prefs Keys",
        "description": "Key/value pairs from the Facebook, Messenger and Facebook Lite "
                       "app_light_prefs LightSharedPreferences stores, with the value "
                       "type and the store each came from.",
        "author": "Uliana Bulatova",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Reads the files under app_light_prefs/com.facebook.katana, "
                 "com.facebook.orca and com.facebook.lite, including stores whose name "
                 "does not start with logged_in_. The binary layout is the same as "
                 "Facebook - Light Prefs User Profile; an ordinary Android "
                 "SharedPreferences XML file is also accepted as a fallback. Values are "
                 "shown as stored, except Boolean is shown as True or False, String Set "
                 "members are joined with '; ', and the value of a credential-like key "
                 "(access_token, auth_token, session_cookies, password, passwd, secret, "
                 "enc_key, cookie, private_key) is replaced with [redacted]. The key "
                 "name, its type and the source file are kept, so the presence of such a "
                 "key is still visible without copying its value into the report. A "
                 "truncated or unsupported store is logged and skipped. Values are not "
                 "interpreted here; the profile artifact reports the keys with a known "
                 "meaning. Android User was uniform on the tested extraction because all "
                 "stores were under the primary user; it is kept because a multi-user "
                 "extraction reports each user's copy separately.",
        "paths": ('*/app_light_prefs/com.facebook.katana/*',
                  '*/app_light_prefs/com.facebook.orca/*',
                  '*/app_light_prefs/com.facebook.lite/*'),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "2026MSABCTFAndroid": "Android 13 | 60 files, 6,329 rows",
        },
    },
}
# ---------------------------------------------------------------------------
# Format constants (identical to tools/light_prefs.py)
# ---------------------------------------------------------------------------

TYPE_BOOLEAN = 0
TYPE_INTEGER = 1
TYPE_LONG = 2
TYPE_FLOAT = 3
TYPE_DOUBLE = 4
TYPE_STRING = 5
TYPE_STRING_SET = 6

TYPE_NAMES = {
    TYPE_BOOLEAN: "Boolean",
    TYPE_INTEGER: "Integer",
    TYPE_LONG: "Long",
    TYPE_FLOAT: "Float",
    TYPE_DOUBLE: "Double",
    TYPE_STRING: "String",
    TYPE_STRING_SET: "String Set",
}

FIXED_VALUE_SIZES = {
    TYPE_BOOLEAN: 1,
    TYPE_INTEGER: 4,
    TYPE_LONG: 8,
    TYPE_FLOAT: 4,
    TYPE_DOUBLE: 8,
}

MAX_ENTRIES = 1_000_000
MAX_STRING_BYTES = 16 * 1024 * 1024
MAX_STRING_SET_MEMBERS = 100_000
MAX_FILE_BYTES = 32 * 1024 * 1024

UNIX_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)

SECRET_KEY_PARTS = (
    "access_token", "auth_token", "session_cookies", "session_key", "password",
    "passwd", "secret", "enc_key", "cookie", "private_key",
)

FB_APPS = ("com.facebook.katana", "com.facebook.orca", "com.facebook.lite")


class LightPrefsError(ValueError):
    """The bytes are not a decodable LightSharedPreferences store."""


# ---------------------------------------------------------------------------
# Binary reader
# ---------------------------------------------------------------------------

def _take(data, offset, size, what, index):
    end = offset + size
    if size < 0 or end > len(data):
        raise LightPrefsError(
            "entry %d: %s needs %d byte(s) at offset %d, only %d remain"
            % (index, what, size, offset, max(0, len(data) - offset)))
    return data[offset:end], end


def _read_text(data, offset, size, what, index):
    raw, offset = _take(data, offset, size, what, index)
    return raw.decode("utf-8", "replace"), offset


def decode_light_prefs(data):
    """Return (version, records, trailing_bytes); raise LightPrefsError on bad input."""
    if len(data) < 5:
        raise LightPrefsError("file is shorter than the 5-byte header")

    version = data[0]
    declared_entries = int.from_bytes(data[1:5], "big")
    if declared_entries > MAX_ENTRIES:
        raise LightPrefsError(
            "header declares %d entries, above the sanity limit of %d"
            % (declared_entries, MAX_ENTRIES))

    offset = 5
    records = []
    for index in range(declared_entries):
        type_byte, offset = _take(data, offset, 1, "type", index)
        type_id = type_byte[0]

        key_length_bytes, offset = _take(data, offset, 2, "key length", index)
        key_length = int.from_bytes(key_length_bytes, "big")
        if key_length > MAX_STRING_BYTES:
            raise LightPrefsError("entry %d: key length %d is implausible" % (index, key_length))
        key, offset = _read_text(data, offset, key_length, "key", index)

        type_name = TYPE_NAMES.get(type_id)
        if type_name is None:
            raise LightPrefsError("entry %d (%r): unsupported type %d at offset %d"
                                  % (index, key, type_id, offset - 3))

        if type_id in FIXED_VALUE_SIZES:
            raw, offset = _take(data, offset, FIXED_VALUE_SIZES[type_id],
                                "%s value" % type_name.lower(), index)
            if type_id == TYPE_BOOLEAN:
                value = bool(raw[0])
            elif type_id in (TYPE_INTEGER, TYPE_LONG):
                value = int.from_bytes(raw, "big", signed=True)
            elif type_id == TYPE_FLOAT:
                value = struct.unpack(">f", raw)[0]
            else:
                value = struct.unpack(">d", raw)[0]
        elif type_id == TYPE_STRING:
            length_bytes, offset = _take(data, offset, 2, "string length", index)
            length = int.from_bytes(length_bytes, "big")
            if length > MAX_STRING_BYTES:
                raise LightPrefsError("entry %d (%r): string length %d is implausible"
                                      % (index, key, length))
            value, offset = _read_text(data, offset, length, "string value", index)
        else:
            count_bytes, offset = _take(data, offset, 4, "string-set count", index)
            members = int.from_bytes(count_bytes, "big", signed=True)
            if members < 0 or members > MAX_STRING_SET_MEMBERS:
                raise LightPrefsError("entry %d (%r): string-set count %d is implausible"
                                      % (index, key, members))
            value = []
            for member_index in range(members):
                length_bytes, offset = _take(data, offset, 2,
                                             "string-set member length", index)
                length = int.from_bytes(length_bytes, "big")
                if length > MAX_STRING_BYTES:
                    raise LightPrefsError(
                        "entry %d (%r): string-set member %d length %d is implausible"
                        % (index, key, member_index, length))
                member, offset = _read_text(data, offset, length,
                                            "string-set member %d" % member_index, index)
                value.append(member)

        records.append((key, type_id, type_name, value))

    return version, records, len(data) - offset


def decode_xml_prefs(data):
    """Decode an ordinary Android SharedPreferences XML file into the same records."""
    import xml.etree.ElementTree as ET

    try:
        root = ET.fromstring(data)
    except ET.ParseError as error:
        raise LightPrefsError("not XML SharedPreferences: %s" % error) from error

    records = []
    for child in root:
        tag = child.tag
        key = child.attrib.get("name", "")
        if tag == "boolean":
            value = child.attrib.get("value", "").lower() == "true"
            type_id, type_name = TYPE_BOOLEAN, "Boolean"
        elif tag == "int":
            value = _int_or_text(child.attrib.get("value", "0"))
            type_id, type_name = TYPE_INTEGER, "Integer"
        elif tag == "long":
            value = _int_or_text(child.attrib.get("value", "0"))
            type_id, type_name = TYPE_LONG, "Long"
        elif tag == "float":
            value = _float_or_text(child.attrib.get("value", "0"))
            type_id, type_name = TYPE_FLOAT, "Float"
        elif tag == "set":
            value = [item.text or "" for item in child]
            type_id, type_name = TYPE_STRING_SET, "String Set"
        else:
            value = child.text or ""
            type_id, type_name = TYPE_STRING, "String"
        records.append((key, type_id, type_name, value))
    return 0, records, 0


def decode_store(data):
    if not data:
        raise LightPrefsError("empty file")
    if data.lstrip()[:1] == b"<":
        return decode_xml_prefs(data)
    return decode_light_prefs(data)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _int_or_text(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return value


def _float_or_text(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return value


def _relative(context, path):
    return str(context.get_relative_path(str(path))).replace("\\", "/")


def _app(relative_path):
    for segment in reversed(relative_path.split("/")):
        if segment in FB_APPS:
            return segment
    return ""


def _android_user(relative_path):
    parts = relative_path.split("/")
    for index, segment in enumerate(parts):
        if segment == "app_light_prefs":
            above = parts[:index]
            break
    else:
        return ""

    # data/data, data/user/N, userdata/data, userdata/user/N
    for index in range(len(above) - 1):
        if above[index] in ("data", "userdata"):
            if above[index + 1] == "data":
                return "0"
            if above[index + 1] == "user" and index + 2 < len(above) \
                    and above[index + 2].isdigit():
                return above[index + 2]
    # data_mirror/data_ce/<volume>/N
    for index in range(len(above) - 3):
        if above[index] == "data_mirror" and above[index + 1] == "data_ce" \
                and above[index + 3].isdigit():
            return above[index + 3]
    return ""


def _store_name(relative_path):
    return relative_path.rsplit("/", 1)[-1]


def _is_secret(key):
    lowered = key.lower()
    return any(part in lowered for part in SECRET_KEY_PARTS)


def _as_int(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().lstrip("-").isdigit():
        return int(value.strip())
    return None


def _display(value):
    if isinstance(value, list):
        return "; ".join(str(item) for item in value)
    if isinstance(value, bool):
        return "True" if value else "False"
    return str(value)


def _birthday(store):
    year = _as_int(store.get("birth_date_year"))
    month = _as_int(store.get("birth_date_month"))
    day = _as_int(store.get("birth_date_day"))
    if year is None or month is None or day is None:
        return ""
    if not (1900 <= year <= 2200 and 1 <= month <= 12 and 1 <= day <= 31):
        return ""
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return ""


def _registration_time(store):
    value = _as_int(store.get("registration_time"))
    if value is None or value <= 0:
        return ""
    return UNIX_EPOCH + datetime.timedelta(seconds=value)


def _emails(store):
    value = store.get("emails")
    if value is None:
        return ""
    if isinstance(value, list):
        return "; ".join(str(item) for item in value)
    return str(value)


def _phones(store):
    raw = store.get("phones")
    if raw is None:
        return ""
    text = str(raw)
    try:
        parsed = json.loads(text)
    except (TypeError, ValueError):
        return text
    if not isinstance(parsed, list):
        return text
    numbers = []
    for item in parsed:
        if isinstance(item, dict):
            number = item.get("phone_full_number") or item.get("phone_display_number")
            if number:
                numbers.append(str(number))
    return "; ".join(numbers) if numbers else text


def _read_store(path):
    with open(path, "rb") as handle:
        data = handle.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise LightPrefsError("file is larger than %d bytes" % MAX_FILE_BYTES)
    return decode_store(data)


def _matching_stores(context, profile_only):
    stores = []
    for path in unique_files(context):
        relative = _relative(context, path)
        if "/app_light_prefs/" not in relative:
            continue
        if _app(relative) not in FB_APPS:
            continue
        if profile_only and not _store_name(relative).startswith("logged_in_"):
            continue
        stores.append((path, relative))
    stores.sort(key=lambda item: item[1])
    return stores


def _store_dict(records):
    values = {}
    for key, _type_id, _type_name, value in records:
        values[key] = value
    return values


# ---------------------------------------------------------------------------
# Artifacts
# ---------------------------------------------------------------------------

@artifact_processor
def facebookLightPrefsProfile(context):
    rows = []
    sources = []
    for path, relative in _matching_stores(context, profile_only=True):
        label = relative
        try:
            _version, records, _trailing = _read_store(path)
        except (OSError, LightPrefsError) as error:
            logfunc("Facebook Light Prefs: %s: %s" % (label, error))
            continue
        sources.append(label)
        store = _store_dict(records)
        rows.append((
            _birthday(store),
            store.get("birth_date_year", ""),
            store.get("birth_date_month", ""),
            store.get("birth_date_day", ""),
            store.get("uid", ""),
            store.get("name", ""),
            store.get("first_name", ""),
            store.get("last_name", ""),
            store.get("username", ""),
            store.get("gender", ""),
            _emails(store),
            _phones(store),
            store.get("account_status", ""),
            _registration_time(store),
            store.get("is_verified", ""),
            store.get("data_source", ""),
            store.get("user_friend_count", ""),
            _app(relative),
            _android_user(relative),
            label,
        ))

    headers = (
        ("Date of Birth", "date"),
        "Birth Year (as stored)",
        "Birth Month (as stored)",
        "Birth Day (as stored)",
        "Facebook ID",
        "Name",
        "First Name",
        "Last Name",
        "Username",
        "Gender",
        "Email",
        "Phone",
        "Account Status",
        ("Registration Time", "datetime"),
        "Is Verified (as stored)",
        "Data Source (as stored)",
        "Friend Count (as stored)",
        "App",
        "Android User",
        "Source File",
    )
    return headers, rows, "\n".join(sources)


@artifact_processor
def facebookLightPrefsKeys(context):
    rows = []
    sources = []
    for path, relative in _matching_stores(context, profile_only=False):
        label = relative
        try:
            _version, records, trailing = _read_store(path)
        except (OSError, LightPrefsError) as error:
            logfunc("Facebook Light Prefs: %s: %s" % (label, error))
            continue
        if trailing:
            logfunc("Facebook Light Prefs: %s: %d trailing byte(s) after the declared entries"
                    % (label, trailing))
        sources.append(label)
        app = _app(relative)
        user = _android_user(relative)
        store_name = _store_name(relative)
        for key, _type_id, type_name, value in records:
            shown = "[redacted]" if _is_secret(key) else _display(value)
            rows.append((user, app, store_name, key, shown, type_name, label))

    headers = (
        "Android User",
        "App",
        "Store",
        "Key",
        "Value",
        "Type",
        "Source File",
    )
    return headers, rows, "\n".join(sources)
