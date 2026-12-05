__artifacts_v2__ = {
    "playProtectApks": {
        "name": "Play Protect - APK Records",
        "description": "APK records kept by the Play Store app verifier in verify_apps.db",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "One row per apk_info record. APK SHA-256 is the record's pk column (the SHA-256 of the "
                 "APK as hex; equal to the SHA-256 of the installed base.apk on the APKs checked); the "
                 "package_verdict_cache record with the same pk and the package_installation_state record "
                 "whose field 3 holds the same hash are joined to it. The other values are protobuf "
                 "fields read from the data blob; field positions are not documented and were assigned on "
                 "a private sample: apk_info 2 = package, 3 = version code "
                 "(equal to the versionCode in Graphics Stats on the packages checked), "
                 "4 = app label; package_installation_state 1 = package, 2 = Unix ms, 3 = SHA-256; "
                 "package_verdict_cache 1 = SHA-256, 2 = Unix ms, 3, 8 and 18 = integers shown as "
                 "stored, without a verdict meaning. Both times are shown to the second. What the two times mark is not established, so "
                 "they are named after their table; on the public images many preinstalled packages "
                 "carry 2009-01-01 00:00 UTC (2008-12-31 15:00 UTC on galaxys10_a10), so the "
                 "package_installation_state Time is not by itself a time of installation. The same "
                 "positions held on every public image in sample_data, and every "
                 "package_installation_state and package_verdict_cache record had an apk_info record "
                 "with the same SHA-256; a record without one is counted in the log. A blob that does "
                 "not decode keeps its row and is logged. Not read: client_verdict_cache (1 row on "
                 "galaxys10_a10), package_uninstallations and the six *_audit tables (no rows on the "
                 "images). Android User is the user whose storage holds the database; storage views of "
                 "one database that differ are each read and a row they share is reported once.",
        "paths": ('*/com.android.vending/databases/verify_apps.db',
                  '*/com.android.vending/databases/verify_apps.db-wal',
                  '*/com.android.vending/databases/verify_apps.db-shm',
                  '*/com.android.vending/databases/verify_apps.db-journal'),
        "output_types": "standard",
        "artifact_icon": "shield",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 450 rows",
            "hickman_a13": "Android 13 | 350 rows",
            "pixel3_a11": "Android 11 | 316 rows",
            "pixel3_a12": "Android 12 | 321 rows",
            "pixel7a_a14": "Android 14 | 368 rows",
            "samsunga53_a14": "Android 14 | 483 rows",
            "userb2_a13": "Android 13 | 299 rows",
        },
    },
    "playProtectInstallAttempts": {
        "name": "Play Protect - Installation Attempts",
        "description": "Rows of the installation_attempts table of the Play Store app verifier in verify_apps.db",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "One row per installation_attempts record. APK SHA-256 is the record's sha256 column. "
                 "Time is protobuf field 2 of the data blob read as Unix ms, shown to the second; fields 3, 4, 7 and 8 are "
                 "integers shown as stored, without an outcome meaning; the positions were assigned on a "
                 "private sample. Package and App Label come from the apk_info record with the same "
                 "SHA-256, when there is one (every attempt on the public images in sample_data had one). "
                 "A row records that the verifier logged an attempt for that APK; it does not by itself "
                 "show that the app was installed or kept. A blob that does not decode keeps its row and "
                 "is logged. Android User is the user whose storage holds the database.",
        "paths": ('*/com.android.vending/databases/verify_apps.db',
                  '*/com.android.vending/databases/verify_apps.db-wal',
                  '*/com.android.vending/databases/verify_apps.db-shm',
                  '*/com.android.vending/databases/verify_apps.db-journal'),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 15 rows",
            "hickman_a13": "Android 13 | 1 row",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 24 rows",
            "userb2_a13": "Android 13 | 1 row",
        },
    },
}


import struct

from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, decode_protobuf, get_sqlite_db_records,
                               logfunc)


def _text(value):
    return value.decode('utf-8', 'replace') if isinstance(value, bytes) else ('' if value is None else str(value))


def _hex(value):
    """A hash as pk and sha256 hold it: hex text; a protobuf bytes field is turned into hex."""
    return value.hex() if isinstance(value, bytes) else _text(value)


def _ms(value):
    return (convert_unix_ts_to_utc(value) or '') if isinstance(value, int) else ''


# Hashes, packages and labels forced to bytes, so none is ever guessed to be a nested message.
_B = {'type': 'bytes'}
_QUERIES = {
    'apk_info': ('SELECT pk, data FROM apk_info', {'1': _B, '2': _B, '4': _B}),
    'package_installation_state': ('SELECT pk, data FROM package_installation_state', {'1': _B, '3': _B}),
    'package_verdict_cache': ('SELECT pk, data FROM package_verdict_cache', {'1': _B}),
    'installation_attempts': ('SELECT sha256, data FROM installation_attempts', {'1': _B}),
}


def _databases(context):
    """(path, Android user, relative path, {table: [(plain key column, decoded blob or {})]}) per copy of
    verify_apps.db. A missing table gives no rows (get_sqlite_db_records logs it); a blob that does not
    decode keeps its row with an empty dict and is logged."""
    for path, user in user_files(context, 'verify_apps.db', keep_differing_views=True):
        relative = context.get_relative_path(path)
        tables = {}
        for table, (query, typedef) in _QUERIES.items():
            tables[table] = []
            for key, blob in get_sqlite_db_records(path, query):
                fields = {}
                try:
                    fields = decode_protobuf(bytes(blob), typedef)[0]
                except (ValueError, TypeError, KeyError, IndexError, struct.error, DecodeError) as ex:
                    logfunc(f'Play Protect: {table} blob not decoded in {relative} ({type(ex).__name__})')
                tables[table].append((key, fields))
        yield path, user, relative, tables


def _label(apk):
    label = apk.get('4')
    return _text(label) if isinstance(label, bytes) else ''


@artifact_processor
def playProtectApks(context):
    data_headers = (('package_installation_state Time', 'datetime'), ('package_verdict_cache Time', 'datetime'),
                    'Package', 'App Label', 'Version Code', ('APK SHA-256', 'hash'),
                    'Verdict Field 3 (as stored)', 'Verdict Field 8 (as stored)', 'Verdict Field 18 (as stored)',
                    'Android User')
    file_rows, sources = [], []
    for path, user, relative, t in _databases(context):
        apks = [(_hex(pk), m) for pk, m in t['apk_info']]
        known = {sha for sha, _ in apks}
        state = {_hex(m.get('3')): m for _, m in t['package_installation_state'] if m.get('3')}
        verdict = {_hex(pk): m for pk, m in t['package_verdict_cache'] if pk}
        orphans = len(set(state) - known) + len(set(verdict) - known)
        if orphans:
            logfunc(f'Play Protect - APK Records: {orphans} state or verdict records in {relative} '
                    'have no apk_info record and are not shown')
        rows = []
        for sha, m in apks:
            v = verdict.get(sha, {})
            st = state.get(sha, {})
            rows.append((_ms(st.get('2')), _ms(v.get('2')), _text(m.get('2')), _label(m),
                         _text(m.get('3')), sha, _text(v.get('3')), _text(v.get('8')), _text(v.get('18')), user))
        if rows:
            sources.append(path)
        file_rows.append((path, rows))
    return data_headers, union_view_rows(context, file_rows), '\n'.join(sources)


@artifact_processor
def playProtectInstallAttempts(context):
    data_headers = (('Time', 'datetime'), 'Package', 'App Label', ('APK SHA-256', 'hash'),
                    'Field 3 (as stored)', 'Field 4 (as stored)', 'Field 7 (as stored)', 'Field 8 (as stored)',
                    'Android User')
    file_rows, sources = [], []
    for path, user, _, t in _databases(context):
        apks = {_hex(pk): m for pk, m in t['apk_info'] if pk}
        rows = []
        for sha256, m in t['installation_attempts']:
            sha = _hex(sha256)
            apk = apks.get(sha, {}) if sha else {}
            rows.append((_ms(m.get('2')), _text(apk.get('2')), _label(apk), sha,
                         _text(m.get('3')), _text(m.get('4')), _text(m.get('7')), _text(m.get('8')), user))
        if rows:
            sources.append(path)
        file_rows.append((path, rows))
    return data_headers, union_view_rows(context, file_rows), '\n'.join(sources)
