__artifacts_v2__ = {
    "qcrilManualProvisioning": {
        "name": "Qualcomm RIL - Manual Provisioning",
        "description": "SIM card identifiers and stored manual provisioning preferences in Qualcomm radio databases",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The Qualcomm radio interface layer (RIL) stores a SIM card identifier (ICCID) and "
                 "USER_PREF in qcril_manual_prov_table. The meaning of the code is unknown. A row cannot "
                 "establish when the card was used or who set the preference. Each vendor/radio folder "
                 "with qcril.db is read separately. A row from the sibling qcril_backup.db is included "
                 "unless its ICCID and USER_PREF match a live row. If USER_PREF is missing, the report "
                 "leaves it blank and logs the missing column. On hickman_a13 the three rows matched "
                 "the backup. The table was empty on pixel3_a11 and pixel3_a12.",
        "paths": ('*/vendor/radio/qcril.db*', '*/vendor/radio/qcril_backup.db*'),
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
    "radioIccidFile": {
        "name": "Radio - ICCID File",
        "description": "Slot number and stored fields from Android vendor radio ICCID files",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The slot number comes from the file name. On pixel3_a12 the first field without "
                 "the final f matched a SIM card identifier (icc_id) in telephony.db. The next two "
                 "fields matched mcc and mnc on that siminfo row. The report keeps the stored values. "
                 "Both files on hickman_a13 contained the literal text null in all three fields. "
                 "These files have no event time and do not show when a card was inserted. "
                 "Trailing NUL bytes are removed. Backslashes are doubled and non-ASCII bytes use "
                 "backslash escapes. If the text does not have three fields the report shows the "
                 "whole text in field 1 and logs the unexpected format.",
        "paths": ('*/vendor/radio/iccid_*',),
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

import os
import re
import sqlite3

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


def _radio_files(context):
    for path in unique_files(context):
        relative = context.get_relative_path(path).replace('\\', '/')
        if relative.split('/')[-3:-1] == ['vendor', 'radio']:
            yield path, relative


def _rows(path, relative):
    db = None
    try:
        db = open_sqlite_db_readonly(path)
        if db is None:
            logfunc(f'QCRIL: {relative} not read')
            return []
        columns = {row[1].upper() for row in db.execute('PRAGMA table_info(qcril_manual_prov_table)')}
        if not columns:
            logfunc(f'QCRIL: {relative} has no qcril_manual_prov_table')
            return []
        if 'ICCID' not in columns:
            logfunc(f'QCRIL: {relative} has no ICCID column')
            return []
        if 'USER_PREF' not in columns:
            logfunc(f'QCRIL: {relative} has no USER_PREF column')
            return list(db.execute('SELECT ICCID FROM qcril_manual_prov_table'))
        return list(db.execute('SELECT ICCID, USER_PREF FROM qcril_manual_prov_table'))
    except (OSError, sqlite3.Error) as ex:
        logfunc(f'QCRIL: {relative} not read: {type(ex).__name__}')
        return []
    finally:
        if db is not None:
            db.close()


@artifact_processor
def qcrilManualProvisioning(context):
    files = dict(_radio_files(context))
    data_list, sources = [], []
    for path in files:
        if os.path.basename(path) != 'qcril.db':
            continue
        live = set()
        backup = os.path.join(os.path.dirname(path), 'qcril_backup.db')
        for db_path in (path, backup):
            if db_path not in files:
                continue
            before = len(data_list)
            for row in _rows(db_path, files[db_path]):
                # Only compare rows when both stored fields are present.
                if db_path == path and len(row) == 2:
                    live.add(row)
                elif row in live:
                    continue
                data_list.append((row[0], row[1] if len(row) == 2 else '', files[db_path]))
            if len(data_list) > before:
                sources.append(db_path)
    data_headers = ('ICCID', 'USER_PREF (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


def parse_iccid(raw):
    text = raw.rstrip(b'\0').replace(b'\\', b'\\\\').decode('ascii', 'backslashreplace')
    parts = text.split(',')
    return (tuple(parts), True) if len(parts) == 3 else ((text, '', ''), False)


@artifact_processor
def radioIccidFile(context):
    data_list, sources = [], []
    for path, relative in _radio_files(context):
        slot = re.fullmatch(r'iccid_([0-9]+)', os.path.basename(path))
        if not slot:
            continue
        try:
            with open(path, 'rb') as handle:
                raw = handle.read()
        except OSError as ex:
            logfunc(f'Radio - ICCID File: {relative} not read: {type(ex).__name__}')
            continue
        values, three = parse_iccid(raw)
        if not three:
            logfunc(f'Radio - ICCID File: {relative}: not three comma-separated fields, reported whole')
        sources.append(path)
        data_list.append((slot.group(1), *values, relative))
    data_headers = ('Slot (from file name)', 'ICCID (field 1, as stored)', 'Field 2 (as stored)',
                    'Field 3 (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(sources)
