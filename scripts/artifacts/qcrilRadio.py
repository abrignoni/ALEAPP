"""qcril.db, qcril_backup.db and qcril_prebuilt.db are SQLite stores of the Qualcomm RIL in /data/vendor/radio
(vendor code, not published in AOSP): no meaning beyond the table and column names is claimed and every code is
reported as stored. One row per row of qcril.db, plus each row of qcril_backup.db that qcril.db does not hold
(Database File names it; the backup is never repeated in full). In qcril_prebuilt.db says whether the same row (all
columns) is in the recovered qcril_prebuilt.db: yes, no (no exact match in that copy, which may not be the one the
build shipped), or that the copy lacks the
table, was not read, or is absent, or that the row was not compared when the file the row comes from or the copy lacks one of the columns. The
two other files are taken from the folder of qcril.db only. A qcril_backup.db whose folder has no readable qcril.db
table is reported in full, its rows marked so. Run on the public images (sample_data): pixel3_a11, pixel3_a12 and hickman_a13 hold the three databases and
the iccid files; the other four hold none. The other tables of qcril.db are not reported: on the three images the
ICCID and IMSI exception tables were empty and the properties table held the database version alone, and on
pixel3_a12 the qcril_emergency_source_* tables, a shipped emergency-number catalogue, equalled qcril_prebuilt.db.
Another device or modem build may differ.
"""

__artifacts_v2__ = {
    "qcrilManualProvisioning": {
        "name": "Qualcomm RIL - Manual Provisioning",
        "description": "SIM cards (ICCID) in the RIL manual provisioning table with the stored USER_PREF code",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Qualcomm RIL stores (vendor code, codes as stored; qcril.db compared with qcril_backup.db and "
                 "qcril_prebuilt.db, see the module docstring). qcril_manual_prov_table (ICCID primary key, "
                 "USER_PREF). A row records that the RIL kept a provisioning preference for that card; no published "
                 "source says what the USER_PREF values mean. siminfo (telephony.db, the telephony provider) lists "
                 "the SIM cards the platform saw; this table is written by the vendor RIL. Run on the public images "
                 "(sample_data): rows on hickman_a13 only, each with a 20-character ICCID and the same USER_PREF "
                 "in qcril.db and qcril_backup.db; the table is not in qcril_prebuilt.db there.",
        "paths": ('*/data/vendor/radio/qcril*.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "radio",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 3 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "qcrilOperatorType": {
        "name": "Qualcomm RIL - Operator Types",
        "description": "MCC and MNC pairs with the stored TYPE, marked when the row is not in the shipped copy",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Qualcomm RIL stores (vendor code, codes as stored; qcril.db compared with qcril_backup.db and "
                 "qcril_prebuilt.db, see the module docstring). qcril_operator_type_table (MCC, MNC primary key, "
                 "TYPE). A row whose In qcril_prebuilt.db is no has no exact match in the qcril_prebuilt.db "
                 "recovered with it, which is not proof that the build never shipped it; no published source "
                 "says what made the RIL write it. Run on the public images (sample_data): qcril_prebuilt.db held 3 "
                 "rows on each of the three images that have it, and qcril.db held those 3 plus 1 (pixel3_a12, "
                 "hickman_a13) or 2 (pixel3_a11); on pixel3_a12 the 3 shipped rows are the insert statements of "
                 "/vendor/radio/qcril_database/upgrade/0_initial.sql and none of the 15 upgrade scripts inserts the "
                 "other one.",
        "paths": ('*/data/vendor/radio/qcril*.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "radio",
        "sample_data": {
            "pixel3_a11": "Android 11 | 5 rows",
            "pixel3_a12": "Android 12 | 4 rows",
            "hickman_a13": "Android 13 | 4 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "radioIccidFile": {
        "name": "Radio - ICCID File",
        "description": "The iccid_<slot> files of /data/vendor/radio: the text they hold, with the slot from the "
                       "file name",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Device Information",
        "notes": "No published source documents the file. Run on the public images (sample_data): on pixel3_a11 "
                 "and pixel3_a12 one file, iccid_0, three comma-separated ASCII fields and a closing NUL; field 1 "
                 "is 20 characters, 19 digits and a final f, and on pixel3_a12 its digits without the f equal the "
                 "icc_id of a siminfo row of telephony.db (see siminfo), and fields 2 and 3 the mcc and mnc of that "
                 "row. So field 1 is labelled ICCID; fields 2 and 3 are kept as stored. On hickman_a13 iccid_0 and "
                 "iccid_1 hold the text null in the three fields, reported as stored. The slot is the number in the "
                 "file name. Only the closing NUL bytes are removed; spaces, line ends and a byte outside ASCII "
                 "(shown as a backslash escape) are kept as stored. A text that is not three fields is reported whole in field 1 and logged. The file holds "
                 "no time. The other files of the folder (copy_complete, db_check_done, prebuilt_db_support, "
                 "dummy_file) are not read: no published source says what they are. A second copy with identical "
                 "bytes is read once.",
        "paths": ('*/data/vendor/radio/iccid_*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "radio",
        "sample_data": {
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 2 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
}

import filecmp
import os
import re
import sqlite3

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

# key: (table, stored columns, headers)
_TABLES = {
    'qcrilManualProvisioning': ('qcril_manual_prov_table', ('ICCID', 'USER_PREF'),
                                ('ICCID', 'USER_PREF (as stored)')),
    'qcrilOperatorType': ('qcril_operator_type_table', ('MCC', 'MNC', 'TYPE'), ('MCC', 'MNC', 'TYPE (as stored)')),
}


def _found(context):
    return [str(file_found) for file_found in unique_files(context)]


def _same(path, other):
    """True when the two files have equal bytes; a file that cannot be compared counts as distinct."""
    try:
        return filecmp.cmp(path, other, shallow=False)
    except OSError:
        return False


def _distinct(paths):
    """The files among paths without one whose name and bytes equal a file already kept (a second root)."""
    kept = []
    for path in paths:
        if os.path.isfile(path) and not any(os.path.basename(k) == os.path.basename(path) and _same(path, k)
                                            for k in kept):
            kept.append(path)
    return kept


_UNREAD = 'not read'


def _rows(context, path, table, wanted, label):
    """(rows as tuples of wanted, columns the table lacks) of a database; None when the file or the table is
    absent, _UNREAD when the file could not be read (logged). A column the table lacks reads as NULL."""
    if not os.path.isfile(path):
        return None
    try:
        db = open_sqlite_db_readonly(path)
    except sqlite3.Error as ex:
        logfunc(f'{label}: {context.get_relative_path(path)} not read: {type(ex).__name__}')
        return _UNREAD
    if db is None:
        return _UNREAD
    try:
        have = {row[1].lower(): row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
        if not have:
            return None
        select = ', '.join(f'"{have[c.lower()]}"' if c.lower() in have else 'NULL' for c in wanted)
        return list(db.execute(f'SELECT {select} FROM "{table}"')), [c for c in wanted if c.lower() not in have]
    except sqlite3.Error as ex:
        logfunc(f'{label}: {context.get_relative_path(path)} not read: {type(ex).__name__}')
        return _UNREAD
    finally:
        db.close()


def _mark(row, prebuilt_path, prebuilt, lacking=()):
    """lacking: (file name, columns it lacks) of the file the row comes from; a row is compared only when
    neither it nor the shipped copy lacks a column."""
    if not os.path.isfile(prebuilt_path):
        return 'no qcril_prebuilt.db'
    if prebuilt is _UNREAD:
        return 'qcril_prebuilt.db not read'
    if prebuilt is None:
        return 'table absent from qcril_prebuilt.db'
    rows, missing = prebuilt
    lacks = [f'{name} lacks {", ".join(cols)}' for name, cols in (*lacking, ('qcril_prebuilt.db', missing)) if cols]
    if lacks:
        return f'not compared: {"; ".join(lacks)}'
    return 'yes' if row in rows else 'no'


def _table_rows(context, key):
    table, wanted, headers = _TABLES[key]
    label = __artifacts_v2__[key]['name']
    found = _found(context)
    folders = [os.path.dirname(p) for p in _distinct(f for f in found if os.path.basename(f) == 'qcril.db')]
    # a backup whose folder has no qcril.db is read on its own
    folders += [os.path.dirname(p) for p in _distinct(
        f for f in found if os.path.basename(f) == 'qcril_backup.db'
        and not os.path.isfile(os.path.join(os.path.dirname(f), 'qcril.db')))]
    data_list, sources = [], []
    for folder in folders:
        path, backup_path, prebuilt_path = (os.path.join(folder, name) for name in
                                            ('qcril.db', 'qcril_backup.db', 'qcril_prebuilt.db'))
        live = _rows(context, path, table, wanted, label)
        backup = _rows(context, backup_path, table, wanted, label)
        if live is None and os.path.isfile(path):
            logfunc(f'{label}: {context.get_relative_path(path)}: no table {table}')
        prebuilt = _rows(context, prebuilt_path, table, wanted, label)
        live_rows, live_missing = live if isinstance(live, tuple) else ([], [])
        backup_rows, backup_missing = backup if isinstance(backup, tuple) else ([], [])
        if not isinstance(live, tuple):
            note = 'qcril_backup.db (qcril.db table not read)'
            extra = backup_rows
        elif backup_missing or live_missing:
            lacks = [f'{name} lacks {", ".join(cols)}' for name, cols in
                     (('qcril_backup.db', backup_missing), ('qcril.db', live_missing)) if cols]
            note = f'qcril_backup.db (not compared: {"; ".join(lacks)})'
            extra = backup_rows
        else:
            note = 'qcril_backup.db (row not in qcril.db)'
            extra = [row for row in backup_rows if row not in live_rows]
        data_list += [row + ('qcril.db', _mark(row, prebuilt_path, prebuilt, (('qcril.db', live_missing),)))
                      for row in live_rows]
        data_list += [row + (note, _mark(row, prebuilt_path, prebuilt, (('qcril_backup.db', backup_missing),)))
                      for row in extra]
        sources += [path] if live_rows else []
        sources += [backup_path] if extra else []
        sources += [prebuilt_path] if (live_rows or extra) and isinstance(prebuilt, tuple) else []
    return headers + ('Database File', 'In qcril_prebuilt.db'), data_list, '\n'.join(sources)


@artifact_processor
def qcrilManualProvisioning(context):
    return _table_rows(context, 'qcrilManualProvisioning')


@artifact_processor
def qcrilOperatorType(context):
    return _table_rows(context, 'qcrilOperatorType')


def parse_iccid(raw):
    """((field 1, field 2, field 3), True) of an iccid_<slot> file; ((whole text, '', ''), False) when the text
    is not three comma-separated fields."""
    text = raw.rstrip(b'\0').decode('ascii', 'backslashreplace')
    parts = text.split(',')
    return (tuple(parts), True) if len(parts) == 3 else ((text, '', ''), False)


@artifact_processor
def radioIccidFile(context):
    label = 'Radio - ICCID File'
    data_list, sources = [], []
    for path in _distinct(f for f in _found(context) if re.fullmatch(r'iccid_[0-9]+', os.path.basename(f))):
        relative = context.get_relative_path(path)
        try:
            with open(path, 'rb') as handle:
                raw = handle.read()
        except OSError as ex:
            logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
            continue
        values, three = parse_iccid(raw)
        if not three:
            logfunc(f'{label}: {relative}: not three comma-separated fields, reported whole')
        sources.append(path)
        data_list.append((os.path.basename(path)[len('iccid_'):],) + values)
    data_headers = ('Slot (from file name)', 'ICCID (field 1, as stored)', 'Field 2 (as stored)',
                    'Field 3 (as stored)')
    return data_headers, data_list, '\n'.join(sources)
