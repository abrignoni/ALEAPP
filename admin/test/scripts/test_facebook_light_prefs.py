"""facebookLightPrefs decodes the binary LightSharedPreferences stores.

Every value and identifier in this test is invented.
"""
import pathlib
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import facebookLightPrefs as module  # noqa: E402  pylint: disable=wrong-import-position

T = module


def store(entries, version=1):
    out = bytearray([version])
    out += struct.pack(">I", len(entries))
    for type_id, key, value in entries:
        key_bytes = key.encode("utf-8")
        out.append(type_id)
        out += struct.pack(">H", len(key_bytes))
        out += key_bytes
        if type_id == T.TYPE_BOOLEAN:
            out.append(1 if value else 0)
        elif type_id == T.TYPE_INTEGER:
            out += struct.pack(">i", value)
        elif type_id == T.TYPE_LONG:
            out += struct.pack(">q", value)
        elif type_id == T.TYPE_FLOAT:
            out += struct.pack(">f", value)
        elif type_id == T.TYPE_DOUBLE:
            out += struct.pack(">d", value)
        elif type_id == T.TYPE_STRING:
            raw = value.encode("utf-8")
            out += struct.pack(">H", len(raw))
            out += raw
        elif type_id == T.TYPE_STRING_SET:
            out += struct.pack(">I", len(value))
            for member in value:
                raw = member.encode("utf-8")
                out += struct.pack(">H", len(raw))
                out += raw
        else:
            out += value
    return bytes(out)


def profile(uid, name, username, email, phone, year, month, day, registered):
    return [
        (T.TYPE_STRING, "uid", uid),
        (T.TYPE_STRING, "name", name),
        (T.TYPE_STRING, "first_name", name.split()[0]),
        (T.TYPE_STRING, "last_name", name.split()[1]),
        (T.TYPE_STRING, "username", username),
        (T.TYPE_STRING_SET, "emails", [email]),
        (T.TYPE_STRING, "phones",
         '[{"phone_full_number":"%s","phone_display_number":"(100) 555-0100"}]' % phone),
        (T.TYPE_STRING, "gender", "OTHER"),
        (T.TYPE_INTEGER, "birth_date_year", year),
        (T.TYPE_INTEGER, "birth_date_month", month),
        (T.TYPE_INTEGER, "birth_date_day", day),
        (T.TYPE_LONG, "registration_time", registered),
        (T.TYPE_BOOLEAN, "is_verified", True),
    ]


KATANA = "data/data/com.facebook.katana/app_light_prefs/com.facebook.katana/"
ORCA = "data/data/com.facebook.orca/app_light_prefs/com.facebook.orca/"
LITE = "data/user/10/com.facebook.lite/app_light_prefs/com.facebook.lite/"


def header_names(headers):
    return [header[0] if isinstance(header, tuple) else header for header in headers]


def run(function, stores):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder) / "report" / "data"
        files = []
        for relative, data in stores.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(data, str):
                path.write_text(data, encoding="utf-8")
            else:
                path.write_bytes(data)
            files.append(str(path))
        context = SimpleNamespace(
            get_files_found=lambda: files,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(root).as_posix())
        return function.__wrapped__(context)


class ProfileArtifact(unittest.TestCase):

    def stores(self):
        return {
            KATANA + "logged_in_1": store(profile(
                "1001", "Sample Account", "sample.account.1985", "sample@example.invalid",
                "+10055501000", 1985, 2, 3, 1700000000)),
            ORCA + "logged_in_1": store(profile(
                "1001", "Sample Account", "sample.account.1985", "sample@example.invalid",
                "+10055501000", 1985, 2, 3, 1700000000)),
            LITE + "logged_in_2": store(profile(
                "1002", "Second Sample", "second.sample", "second@example.invalid",
                "+10055501001", 1990, 12, 31, 0)),
            KATANA + "authentication": store([(T.TYPE_STRING, "access_token", "example")]),
        }

    def test_one_row_per_logged_in_store_with_user_and_app(self):
        headers, rows, source = run(module.facebookLightPrefsProfile, self.stores())
        self.assertEqual(len(rows), 3)
        names = header_names(headers)
        by_source = {row[-1]: dict(zip(names, row)) for row in rows}
        katana = by_source[KATANA + "logged_in_1"]
        self.assertEqual(katana["Date of Birth"], "1985-02-03")
        self.assertEqual(katana["Email"], "sample@example.invalid")
        self.assertEqual(katana["Phone"], "+10055501000")
        self.assertEqual(katana["App"], "com.facebook.katana")
        self.assertEqual(katana["Android User"], "0")
        self.assertEqual(katana["Registration Time"].isoformat(), "2023-11-14T22:13:20+00:00")
        self.assertEqual(katana["Friend Count (as stored)"], "")
        orca = by_source[ORCA + "logged_in_1"]
        self.assertEqual(orca["Date of Birth"], "1985-02-03")
        self.assertEqual(orca["App"], "com.facebook.orca")
        lite = by_source[LITE + "logged_in_2"]
        self.assertEqual(lite["Date of Birth"], "1990-12-31")
        self.assertEqual(lite["App"], "com.facebook.lite")
        self.assertEqual(lite["Android User"], "10")
        self.assertEqual(lite["Registration Time"], "")
        self.assertEqual(sorted(source.splitlines()),
                         sorted([KATANA + "logged_in_1", ORCA + "logged_in_1",
                                 LITE + "logged_in_2"]))

    def test_bad_dates_are_blank_not_guessed(self):
        stores = {
            KATANA + "logged_in_1": store([
                (T.TYPE_INTEGER, "birth_date_year", 1990),
                (T.TYPE_INTEGER, "birth_date_month", 2),
                (T.TYPE_INTEGER, "birth_date_day", 31)]),
            KATANA + "logged_in_2": store([
                (T.TYPE_INTEGER, "birth_date_year", 1990),
                (T.TYPE_INTEGER, "birth_date_month", 2)]),
            KATANA + "logged_in_3": store([
                (T.TYPE_STRING, "birth_date_year", "abc"),
                (T.TYPE_INTEGER, "birth_date_month", 2),
                (T.TYPE_INTEGER, "birth_date_day", 3)]),
            KATANA + "logged_in_4": store([
                (T.TYPE_INTEGER, "birth_date_year", 1899),
                (T.TYPE_INTEGER, "birth_date_month", 2),
                (T.TYPE_INTEGER, "birth_date_day", 3)]),
        }
        _headers, rows, _source = run(module.facebookLightPrefsProfile, stores)
        self.assertEqual([row[0] for row in rows], ["", "", "", ""])


class KeysArtifact(unittest.TestCase):

    def test_values_types_and_redaction(self):
        stores = {
            KATANA + "authentication": store([
                (T.TYPE_STRING, "access_token", "EXAMPLE_SECRET"),
                (T.TYPE_STRING, "password", "EXAMPLE_PASSWORD"),
                (T.TYPE_STRING, "session_key", "EXAMPLE_SESSION_KEY"),
                (T.TYPE_STRING, "user_id", "1001"),
                (T.TYPE_BOOLEAN, "flag_true", True),
                (T.TYPE_BOOLEAN, "flag_false", False),
                (T.TYPE_INTEGER, "int_negative", -7),
                (T.TYPE_LONG, "long_millis", 1700000000123),
                (T.TYPE_FLOAT, "float_value", 1.5),
                (T.TYPE_DOUBLE, "double_value", 2.25),
                (T.TYPE_STRING_SET, "labels", ["alpha", "beta"]),
            ]),
        }
        headers, rows, _source = run(module.facebookLightPrefsKeys, stores)
        names = header_names(headers)
        by_key = {row[3]: dict(zip(names, row)) for row in rows}
        self.assertEqual(by_key["access_token"]["Value"], "[redacted]")
        self.assertEqual(by_key["access_token"]["Type"], "String")
        self.assertEqual(by_key["access_token"]["Key"], "access_token")
        self.assertEqual(by_key["password"]["Value"], "[redacted]")
        self.assertEqual(by_key["session_key"]["Value"], "[redacted]")
        self.assertEqual(by_key["session_key"]["Type"], "String")
        self.assertEqual(by_key["user_id"]["Value"], "1001")
        self.assertEqual(by_key["flag_true"]["Value"], "True")
        self.assertEqual(by_key["flag_false"]["Value"], "False")
        self.assertEqual(by_key["int_negative"]["Value"], "-7")
        self.assertEqual(by_key["long_millis"]["Value"], "1700000000123")
        self.assertEqual(by_key["float_value"]["Type"], "Float")
        self.assertEqual(by_key["double_value"]["Type"], "Double")
        self.assertEqual(by_key["labels"]["Value"], "alpha; beta")
        self.assertEqual(by_key["labels"]["Type"], "String Set")
        self.assertEqual(by_key["user_id"]["Source File"],
                         KATANA + "authentication")
        self.assertEqual(by_key["user_id"]["App"], "com.facebook.katana")

    def test_user_from_data_mirror_path(self):
        relative = ("data_mirror/data_ce/ace/20/com.facebook.katana/"
                    "app_light_prefs/com.facebook.katana/account_manager")
        stores = {relative: store([(T.TYPE_STRING, "k", "v")])}
        _headers, rows, _source = run(module.facebookLightPrefsKeys, stores)
        self.assertEqual(rows[0][0], "20")


class MalformedStores(unittest.TestCase):

    def test_truncated_unsupported_and_non_store_files_are_skipped(self):
        good = store(profile("1001", "Sample Account", "sample", "sample@example.invalid",
                             "+10055501000", 1985, 2, 3, 1700000000))
        stores = {
            KATANA + "logged_in_short": b"\x01\x00",
            KATANA + "logged_in_empty": b"",
            KATANA + "logged_in_truncated_entry": store([(T.TYPE_STRING, "k", "value")])[:-2],
            KATANA + "logged_in_declares_more":
                b"\x01\x00\x00\x00\x02" + store([(T.TYPE_STRING, "k", "value")])[5:],
            KATANA + "logged_in_unsupported": store([(7, "k", b"\x00\x00")]),
            KATANA + "logged_in_good": good,
            KATANA + "not_a_store": b"\x01\x02\x03",
            "data/data/com.instagram.android/app_light_prefs/com.instagram.android/logged_in_1":
                store(profile("1003", "Other App", "other", "other@example.invalid",
                              "+10055501002", 1985, 2, 3, 1700000000)),
        }
        headers, rows, source = run(module.facebookLightPrefsProfile, stores)
        self.assertEqual(header_names(headers)[0], "Date of Birth")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "1985-02-03")
        self.assertEqual(source, KATANA + "logged_in_good")

        headers, rows, source = run(module.facebookLightPrefsKeys, stores)
        self.assertEqual(sorted(row[3] for row in rows),
                         ["birth_date_day", "birth_date_month", "birth_date_year",
                          "emails", "first_name", "gender", "is_verified", "last_name",
                          "name", "phones", "registration_time", "uid", "username"])
        self.assertEqual(source, KATANA + "logged_in_good")

    def test_trailing_bytes_do_not_hide_valid_entries(self):
        data = store([(T.TYPE_STRING, "k", "v")]) + b"\x00\x01"
        stores = {KATANA + "account_manager": data}
        _headers, rows, _source = run(module.facebookLightPrefsKeys, stores)
        self.assertEqual([(row[3], row[4], row[5]) for row in rows],
                         [("k", "v", "String")])

    def test_xml_shared_preferences_fallback(self):
        xml = """<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <string name="birth_date_year">1985</string>
    <int name="birth_date_month" value="2" />
    <int name="birth_date_day" value="3" />
    <boolean name="is_verified" value="true" />
    <set name="emails"><string>sample@example.invalid</string></set>
    <long name="registration_time" value="1700000000" />
</map>
"""
        stores = {KATANA + "logged_in_1": xml}
        headers, rows, source = run(module.facebookLightPrefsProfile, stores)
        by_header = dict(zip(header_names(headers), rows[0]))
        self.assertEqual(by_header["Date of Birth"], "1985-02-03")
        self.assertEqual(by_header["Email"], "sample@example.invalid")
        self.assertEqual(by_header["Registration Time"].isoformat(),
                         "2023-11-14T22:13:20+00:00")
        self.assertEqual(source, KATANA + "logged_in_1")

        headers, rows, _source = run(module.facebookLightPrefsKeys, stores)
        by_key = {row[3]: row for row in rows}
        self.assertEqual(by_key["is_verified"][4:6], ("True", "Boolean"))
        self.assertEqual(by_key["birth_date_month"][4:6], ("2", "Integer"))
        self.assertEqual(by_key["registration_time"][4:6], ("1700000000", "Long"))


if __name__ == "__main__":
    unittest.main()
