"""Builds the synthetic LightSharedPreferences stores used by the facebookLightPrefs tests.

Every value is invented. The binary layout is the one the artifact decodes:

    header: version byte, uint32 big-endian entry count
    entry:  type byte, uint16 big-endian key length, UTF-8 key, typed value
            0 Boolean (1 byte), 1 Integer (4 bytes BE), 2 Long (8 bytes BE),
            3 Float (4 bytes BE), 4 Double (8 bytes BE),
            5 String (uint16 length + UTF-8), 6 String Set (uint32 count + strings)

Usage: python facebook_light_prefs_fixture.py <output folder>
Writes synthetic_light_prefs_dump.zip and prints its path.
"""
import struct
import sys
import zipfile
from pathlib import Path

TYPE_BOOLEAN = 0
TYPE_INTEGER = 1
TYPE_LONG = 2
TYPE_FLOAT = 3
TYPE_DOUBLE = 4
TYPE_STRING = 5
TYPE_STRING_SET = 6

FIXED_SIZES = {
    TYPE_BOOLEAN: 1,
    TYPE_INTEGER: 4,
    TYPE_LONG: 8,
    TYPE_FLOAT: 4,
    TYPE_DOUBLE: 8,
}


def build_store(entries, version=1):
    """Serialise [(type_id, key, value)] into a LightSharedPreferences store."""
    out = bytearray()
    out.append(version)
    out += struct.pack(">I", len(entries))
    for type_id, key, value in entries:
        key_bytes = key.encode("utf-8")
        out.append(type_id)
        out += struct.pack(">H", len(key_bytes))
        out += key_bytes
        if type_id == TYPE_BOOLEAN:
            out.append(1 if value else 0)
        elif type_id == TYPE_INTEGER:
            out += struct.pack(">i", value)
        elif type_id == TYPE_LONG:
            out += struct.pack(">q", value)
        elif type_id == TYPE_FLOAT:
            out += struct.pack(">f", value)
        elif type_id == TYPE_DOUBLE:
            out += struct.pack(">d", value)
        elif type_id == TYPE_STRING:
            raw = value.encode("utf-8")
            out += struct.pack(">H", len(raw))
            out += raw
        elif type_id == TYPE_STRING_SET:
            out += struct.pack(">I", len(value))
            for member in value:
                raw = member.encode("utf-8")
                out += struct.pack(">H", len(raw))
                out += raw
        else:
            raise ValueError("unsupported type %d" % type_id)
    return bytes(out)


def _profile_entries(uid, first_name, last_name, username, email, phone, year, month, day,
                     registration_time):
    return [
        (TYPE_BOOLEAN, "profile_picture_is_silhouette", False),
        (TYPE_STRING, "gender", "OTHER"),
        (TYPE_INTEGER, "birth_date_year", year),
        (TYPE_INTEGER, "birth_date_month", month),
        (TYPE_INTEGER, "birth_date_day", day),
        (TYPE_STRING, "uid", uid),
        (TYPE_STRING, "name", "%s %s" % (first_name, last_name)),
        (TYPE_STRING, "first_name", first_name),
        (TYPE_STRING, "last_name", last_name),
        (TYPE_STRING, "username", username),
        (TYPE_STRING_SET, "emails", [email]),
        (TYPE_STRING, "phones",
         '[{"phone_full_number":"%s","phone_display_number":"(100) 555-0100",'
         '"phone_is_verified":true,"phone_android_type":0}]' % phone),
        (TYPE_STRING, "account_status", "UNKNOWN"),
        (TYPE_LONG, "registration_time", registration_time),
        (TYPE_BOOLEAN, "is_verified", False),
        (TYPE_STRING, "data_source", "SyntheticFixture"),
        (TYPE_INTEGER, "user_friend_count", 0),
        (TYPE_INTEGER, "key_admined_page_count", 0),
    ]


FIRST_PROFILE = _profile_entries(
    "100000000000001", "Sample", "Account", "sample.account.1985",
    "sample.account@example.invalid", "+10055501000", 1985, 2, 3, 1700000000)

SECOND_PROFILE = _profile_entries(
    "100000000000002", "Second", "Sample", "second.sample", "second.sample@example.invalid",
    "+10055501001", 1990, 12, 31, 1700000100)

AUTHENTICATION = [
    (TYPE_STRING, "access_token", "EXAMPLE_ACCESS_TOKEN_NOT_A_REAL_CREDENTIAL"),
    (TYPE_STRING, "auth_token", "EXAMPLE_AUTH_TOKEN"),
    (TYPE_STRING, "session_cookies", "EXAMPLE_COOKIE"),
    (TYPE_STRING, "session_key", "EXAMPLE_SESSION_KEY_NOT_A_REAL_CREDENTIAL"),
    (TYPE_BOOLEAN, "is_logged_in", True),
    (TYPE_STRING, "user_id", "100000000000001"),
    (TYPE_INTEGER, "session_count", 2),
]

ACCOUNT_MANAGER = [
    (TYPE_BOOLEAN, "flag_true", True),
    (TYPE_BOOLEAN, "flag_false", False),
    (TYPE_INTEGER, "int_negative", -7),
    (TYPE_LONG, "long_millis", 1700000000123),
    (TYPE_FLOAT, "float_value", 1.5),
    (TYPE_DOUBLE, "double_value", 2.25),
    (TYPE_STRING, "text_value", "example text"),
    (TYPE_STRING, "unicode_value", "\u041f\u0440\u0438\u043c\u0435\u0440"),
    (TYPE_STRING_SET, "labels", ["alpha", "beta"]),
]

_KATANA = "synthetic_dump/data/data/com.facebook.katana/app_light_prefs/com.facebook.katana/"
_ORCA = "synthetic_dump/data/data/com.facebook.orca/app_light_prefs/com.facebook.orca/"
_LITE = ("synthetic_dump/data/user/10/com.facebook.lite/"
         "app_light_prefs/com.facebook.lite/")

MEMBERS = {
    _KATANA + "logged_in_100000000000001": build_store(FIRST_PROFILE),
    _ORCA + "logged_in_100000000000001": build_store(FIRST_PROFILE),
    _LITE + "logged_in_100000000000002": build_store(SECOND_PROFILE),
    _KATANA + "authentication": build_store(AUTHENTICATION),
    _KATANA + "account_manager": build_store(ACCOUNT_MANAGER),
}


def write_dump(output_dir):
    """Write the synthetic dump zip into output_dir and return its path."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "synthetic_light_prefs_dump.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in MEMBERS.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    return path


def main(output_dir):
    path = write_dump(output_dir)
    print("Wrote %s" % path)
    return path


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
