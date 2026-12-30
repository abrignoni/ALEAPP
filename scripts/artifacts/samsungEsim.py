__artifacts_v2__ = {
    "get_samsung_euicc_log": {
        "name": "Samsung eSIM Service Log",
        "description": "Rows of the log tables Samsung's eSIM service (com.samsung.euicc) keeps in esimLogger.db: SIM "
                       "state changes per slot and other lines the service logs.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the decompiled EuiccService.apk (com.samsung.euicc) of sharon_a13 (database version 1) "
                 "and sharon_a14 (version 2). The code for version 3 was not available. Timestamp is SQLite's "
                 "CURRENT_TIMESTAMP at insert, which is UTC. Log Time is the device's local clock at the same "
                 "moment, as stored, with no year and no zone; databases of version 1 do not have it. Both follow "
                 "the device clock.\n"
                 "In that code, before each new ListEsimLogger line the service deletes rows past the newest 500 and "
                 "rows dated 7 or more days back, counted from midnight UTC. How ListNotificationLogger is trimmed "
                 "was not established: on anne_a15 it holds rows more than 10 days apart. The log is a short window, "
                 "so a missing event is not evidence that nothing happened. Rows stay until the next line is "
                 "written, so the window can end long before the extraction.\n"
                 "SIM State is the state named by Android's SIM_STATE_CHANGED broadcast, as stored. Card is EUICC "
                 "when the service took the slot's card to be an eSIM chip and UICC when it did not. Slot is the "
                 "broadcast's phone index, which newer lines call logicalSlotIndex; Log Data has the line in full, "
                 "with the physical slot and port where the line has them. A SIM state does not say who inserted or "
                 "removed a SIM, and LOADED does not mean a new SIM: samsung_a166u_a16_known_20261117 has 48 LOADED "
                 "lines and one SIM in Samsung Physical SIMs.\n"
                 "Lines of any other form are kept with those columns blank. In the code the service also logs "
                 "successful profile downloads, enables, disables and deletes, and errors. No line for a successful "
                 "one was seen on the tested images; samsung_a166u_a16_known_20261116 has one line for a failed "
                 "disable of a provisioning profile. A line can hold a push token or most of one, reported as "
                 "stored. In the code, a push line can also hold the event ID and server address of a pending "
                 "profile.\n"
                 "Table names the source table. ListNotificationLogger is only in databases of version 3, so what "
                 "makes the service write to it was not established. The paths also take esim_logs.db in the EFS "
                 "partition, which has the same two tables and was empty on both images that have it. Store is the "
                 "Android user, or EFS for that copy. Store held one value (0) on every row of the tested images, "
                 "and Table held one value on every image except anne_a15; Store stays to separate a second user's "
                 "copy.",
        "paths": ('*/com.samsung.euicc/databases/esimLogger.db*', '*/sec_efs/esim_logs.db*'),
        "output_types": "standard",
        "artifact_icon": "smartphone",
        "sample_data": {
            "anne_a15": "Android 15 | 200 rows",
            "galaxys10_a10": "Android 10 | 0 rows (file not present)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 340 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 501 rows",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 5 rows",
            "sharon_a13": "Android 13 | 5 rows",
            "sharon_a14": "Android 14 | 2 rows",
        },
    },
    "get_samsung_euicc_slot_state": {
        "name": "Samsung eSIM Service - Last SIM State per Slot",
        "description": "The last SIM state change Samsung's eSIM service (com.samsung.euicc) recorded for each slot, "
                       "with its date, from dumpstate.xml.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the decompiled EuiccService.apk (com.samsung.euicc) of sharon_a14 (Android 14). "
                 "The service overwrites one value per slot each time it handles a SIM state change, so a row is the "
                 "last change it recorded for that slot. The value is not trimmed by age, so it can be older than "
                 "every row of the Samsung eSIM Service Log. Local Time is the device's local clock, as stored, with "
                 "no zone, so it is text and is not converted. Slot is the number in the preference name, which is "
                 "the broadcast's phone index. Card and SIM State are as described in the Samsung eSIM Service Log.",
        "paths": ('*/com.samsung.euicc/shared_prefs/dumpstate.xml',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "smartphone",
        "sample_data": {
            "anne_a15": "Android 15 | 2 rows",
            "galaxys10_a10": "Android 10 | 0 rows (file not present)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 2 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 2 rows",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 1 row",
            "sharon_a13": "Android 13 | 2 rows",
            "sharon_a14": "Android 14 | 2 rows",
        },
    },
    "get_samsung_euicc_eid": {
        "name": "Samsung eSIM Chip ID (EID)",
        "description": "The EID (eSIM chip identifier) in the name of the NVM<EID>.xml preference file of Samsung's "
                       "eSIM service (com.samsung.euicc), with the chip firmware version stored in it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the decompiled EuiccService.apk (com.samsung.euicc) of sharon_a14 (Android 14). The "
                 "service names the file NVM followed by the card ID Android reports for the eSIM slot, which is the "
                 "EID, and stores the firmware version in it. Only names with 32 digits after NVM are reported. An "
                 "EID identifies the chip in the phone, not a subscriber or a plan, and a row does not mean an eSIM "
                 "profile was ever installed.",
        "paths": ('*/com.samsung.euicc/shared_prefs/NVM*.xml',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "cpu",
        "sample_data": {
            "anne_a15": "Android 15 | 1 row",
            "galaxys10_a10": "Android 10 | 0 rows (file not present)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 1 row",
            "samsung_a166u_a16_known_20261117": "Android 16 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 1 row",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | 1 row",
        },
    },
    "get_samsung_esim_profiles": {
        "name": "Samsung eSIM Profiles",
        "description": "Operational eSIM profiles in the list Samsung's SIM manager last stored, from the ESimProfile "
                       "table of sim_profile.db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the decompiled TelephonyUI.apk (com.samsung.android.app.telephonyui) of sharon_a14 "
                 "(Android 14). Last Updated is the device clock when the app last refreshed the profile list, not "
                 "when the profile was installed. At each refresh the app deletes the profiles missing from the list "
                 "it received. It also empties the table when that list is empty or the eSIM is reset, so an empty "
                 "table does not mean there was never an eSIM.\n"
                 "SIM Name is the name shown to the user and can be edited. Service Provider is the PLMN column: the "
                 "profile's service provider name at first, later the operator name the phone shows, or default "
                 "text. Phone Number or Default Text is the PROFNAME column. It is not the profile's name: the app "
                 "writes default text for a new row and later the phone number it has for the second SIM slot, or "
                 "default text when it has none. Enabled is Yes for 1 and No for 0.\n"
                 "The app keeps the file in /efs/sec_efs, outside the data partition, and moves an older copy there "
                 "from its own data folder. Store is EFS or the Android user of the older copy. The table was empty "
                 "or absent on every tested image, so the columns come from the code and were checked only on a "
                 "constructed database.",
        "paths": ('*/sec_efs/sim_profile.db*', '*/com.samsung.android.app.telephonyui/databases/sim_profile.db*'),
        "output_types": "standard",
        "artifact_icon": "smartphone",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows (ESimProfile is empty)",
            "galaxys10_a10": "Android 10 | 0 rows (ESimProfile is empty)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows (ESimProfile is empty)",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows (ESimProfile is empty)",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 0 rows (ESimProfile is empty)",
            "sharon_a13": "Android 13 | 0 rows (ESimProfile is empty)",
            "sharon_a14": "Android 14 | 0 rows (ESimProfile is empty)",
        },
    },
    "get_samsung_esim_transfers": {
        "name": "Samsung SIM Transfers",
        "description": "SIMs that Samsung's SIM manager recorded for a move to another phone or a conversion to an eSIM, "
                       "from the D2dTransferredSimInfo table of sim_profile.db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the decompiled TelephonyUI.apk (com.samsung.android.app.telephonyui) of sharon_a14 "
                 "(Android 14). For a move to another phone, the app writes the row on the old phone when the user "
                 "accepts the transfer. For a conversion, it writes the row on the phone that converts the SIM. "
                 "Transfer Type is Transfer to another phone for 0 or no value and Converted to eSIM for 1, the two "
                 "cases the code tests; another number is shown as stored.\n"
                 "Completed is the app's own flag, Yes for 1 and No for 0. The app also sets it after an incomplete "
                 "transfer and when the network rejects the SIM, so Yes does not prove the SIM worked on the "
                 "other phone.\n"
                 "ICCID is the SIM being moved or converted, and the app adds an F to one of 19 digits. New eSIM "
                 "ICCID is filled for a conversion. For a move, New Device Name is the name of the new phone and "
                 "Carrier is the SIM's display name, or the operator name when there is none; both can be default or "
                 "user-chosen text. Phone Number is formatted by the app and can be default text. The code read does "
                 "not fill New Device Serial. The table has no time column, so a row does not say when the transfer "
                 "happened.\n"
                 "The result code, the subscription data and the extra integer (which the code calls subId) are not "
                 "reported. The table was empty or absent on every tested image, so the columns come from the code "
                 "and were checked only on a constructed database.",
        "paths": ('*/sec_efs/sim_profile.db*', '*/com.samsung.android.app.telephonyui/databases/sim_profile.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "repeat",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows (D2dTransferredSimInfo is empty)",
            "galaxys10_a10": "Android 10 | 0 rows (sim_profile.db has no D2dTransferredSimInfo table)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows (sim_profile.db has no D2dTransferredSimInfo table)",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows (sim_profile.db has no D2dTransferredSimInfo table)",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 0 rows (D2dTransferredSimInfo is empty)",
            "sharon_a13": "Android 13 | 0 rows (sim_profile.db has no D2dTransferredSimInfo table)",
            "sharon_a14": "Android 14 | 0 rows (D2dTransferredSimInfo is empty)",
        },
    },
    "get_samsung_psim_info": {
        "name": "Samsung Physical SIMs",
        "description": "Physical SIMs recorded by Samsung's SIM manager, with ICCID, name and the update time and cause "
                       "the app stored, from psimInfo.db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The app that writes this file was not available in a version that has it, so the columns are read from "
                 "the data. Update Time and Cause are the updateTime and cause parts of the PSIM_EXTRA_DATA_STRING "
                 "column. Update Time has no zone, so it is text and is not converted. The only cause seen is New "
                 "pSIM Inserted; whether a later insertion of the same SIM updates the row was not established. "
                 "ICCID can end in F, as stored. If the text does not have those two parts, Cause holds all of it.",
        "paths": ('*/com.samsung.android.app.telephonyui/databases/psimInfo.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "smartphone",
        "sample_data": {
            "anne_a15": "Android 15 | 1 row",
            "galaxys10_a10": "Android 10 | 0 rows (file not present)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 1 row",
            "samsung_a166u_a16_known_20261117": "Android 16 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 0 rows (file not present)",
            "sharon_a13": "Android 13 | 0 rows (file not present)",
            "sharon_a14": "Android 14 | 0 rows (file not present)",
        },
    },
    "get_samsung_esim_downloads": {
        "name": "Samsung eSIM Downloads",
        "description": "eSIM profiles that Samsung's eSIM service (com.samsung.euicc) recorded as downloaded, from "
                       "downloaded_profile.db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the decompiled EuiccService.apk (com.samsung.euicc) of sharon_a14 (Android 14). "
                 "Timestamp is SQLite's CURRENT_TIMESTAMP when the row was added at the end of a download, in UTC. "
                 "The service deletes the row when it deletes the profile. Activation Code Stored says only whether "
                 "the row has an activation code: the code can be a credential for the plan, so its text is not "
                 "reported. The table was empty on the one tested image that has it, so the columns come from the "
                 "code and were checked only on a constructed database.",
        "paths": ('*/com.samsung.euicc/databases/downloaded_profile.db*',),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows (file not present)",
            "galaxys10_a10": "Android 10 | 0 rows (file not present)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows (file not present)",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 0 rows (downloaded_profiles is empty)",
            "sharon_a13": "Android 13 | 0 rows (file not present)",
            "sharon_a14": "Android 14 | 0 rows (file not present)",
        },
    },
    "get_samsung_esim_notifications": {
        "name": "Samsung eSIM Profile Notifications",
        "description": "Notices of eSIM profile installs, enables, disables and deletes that Samsung's eSIM service "
                       "(com.samsung.euicc) still held in notification.db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the decompiled EuiccService.apk (com.samsung.euicc) of sharon_a14 (Android 14). "
                 "Event is INSTALL, ENABLE, DISABLE or DELETE; any other operation is its raw code. Timestamp is SQLite's CURRENT_TIMESTAMP when "
                 "the row was added, in UTC, which need not be when the profile changed. Table is ListToSend (notices "
                 "for the server in Server Address) or ListToRemove, which has no address. The service deletes rows "
                 "from both, so an empty table does not mean no profile was installed or deleted. The notice body is not "
                 "reported. Both tables were empty on every tested image, so the columns come from the code and were "
                 "checked only on a constructed database.",
        "paths": ('*/com.samsung.euicc/databases/notification.db*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows (both tables are empty)",
            "galaxys10_a10": "Android 10 | 0 rows (file not present)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (file not present)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows (both tables are empty)",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows (both tables are empty)",
            "samsunga53_a14": "Android 14 | 0 rows (file not present)",
            "samsungs20_a13": "Android 13 | 0 rows (both tables are empty)",
            "sharon_a13": "Android 13 | 0 rows (both tables are empty)",
            "sharon_a14": "Android 14 | 0 rows (both tables are empty)",
        },
    },
}

import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import store_user, union_view_rows, unique_files
from scripts.ilapfuncs import (abxread, artifact_processor, checkabx, convert_human_ts_to_utc,
                               convert_unix_ts_to_utc, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns)

SIM_STATE = re.compile(r'\[(E?UICC)\] ?SIM_STATE_CHANGED\[(?:logicalSlotIndex: )?(-?\d+)[^\]]*\]: (\S+)\s*$')
SLOT_KEY = re.compile(r'slotIndex_(-?\d+)$')
EID_FILE = re.compile(r'NVM(\d{32})\.xml$')
PSIM_EXTRA = re.compile(r'\[updateTime: ([^,\]]+), cause: ([^\]]*)\]$')
TRANSFER_TYPES = {None: 'Transfer to another phone', 0: 'Transfer to another phone', 1: 'Converted to eSIM'}
YES_NO = {0: 'No', 1: 'Yes'}


def _store(relative_path):
    return 'EFS' if '/sec_efs/' in f'/{relative_path}'.replace('\\', '/') else store_user(relative_path)


def _files(context, pattern):
    """The matched files whose name fits pattern, with a second storage view only where it differs."""
    return [str(path) for path in unique_files(context, keep_differing_views=True)
            if re.fullmatch(pattern, str(path).replace('\\', '/').rsplit('/', 1)[-1])]


def _table_rows(context, name, table, query):
    """(store, row) of query for each database called name that has the table, rows two copies share once."""
    file_rows = {}
    for path in _files(context, name):
        if not does_table_exist_in_db(path, table):
            continue
        store = _store(context.get_relative_path(path))
        rows = []
        file_rows[path] = rows
        try:
            for row in get_sqlite_db_records(path, null_absent_columns(path, query)):
                rows.append((store, tuple(row)))
        except sqlite3.DatabaseError as error:
            logfunc(f'Stopped reading {table} in {context.get_relative_path(path)}: {error}')
    return union_view_rows(context, file_rows.items())


def _utc(value):
    try:
        return convert_human_ts_to_utc(value)
    except (TypeError, ValueError):
        logfunc('Samsung eSIM: a Timestamp value is not a date and is left blank')
        return ''


def _preferences(context, path):
    """{name: text} of the string entries of a shared preferences file."""
    try:
        root = abxread(path, False).getroot() if checkabx(path) else ET.parse(path).getroot()
    except (ET.ParseError, OSError, ValueError, EOFError, IndexError, KeyError, NotImplementedError) as error:
        logfunc(f'Could not read {context.get_relative_path(path)}: {type(error).__name__}')
        return None
    # abxread raises AbxDecodeError, a class defined inside the function, so it cannot be named here.
    except Exception as error:  # pylint: disable=broad-except
        if type(error).__name__ != 'AbxDecodeError':
            raise
        logfunc(f'Could not read {context.get_relative_path(path)}: {type(error).__name__}')
        return None
    return {entry.get('name', ''): entry.text or '' for entry in root.iter('string')}


def _state_parts(text):
    """(card, slot, state) of a SIM state line, blank for any other line."""
    match = SIM_STATE.match(text or '')
    return match.groups() if match else ('', '', '')


@artifact_processor
def get_samsung_euicc_log(context):
    headers = (('Timestamp', 'datetime'), 'Log Time (device local, as stored)', 'Card', 'Slot', 'SIM State', 'Log Data',
               'Table', 'Store')
    rows = []
    for table in ('ListEsimLogger', 'ListNotificationLogger'):
        query = f'SELECT Timestamp, LogTime, LogData FROM {table} ORDER BY _id'
        for store, (stamp, log_time, text) in _table_rows(context, r'esimLogger\.db|esim_logs\.db', table, query):
            rows.append((_utc(stamp), log_time, *_state_parts(text), text, table, store))
    return headers, rows, '\n'.join(_files(context, r'esimLogger\.db|esim_logs\.db'))


@artifact_processor
def get_samsung_euicc_slot_state(context):
    headers = ('Local Time (as stored)', 'Slot', 'Card', 'SIM State', 'Android User')
    file_rows = {}
    paths = _files(context, r'dumpstate\.xml')
    for path in paths:
        user = store_user(context.get_relative_path(path))
        rows = []
        for name, value in sorted((_preferences(context, path) or {}).items()):
            slot = SLOT_KEY.match(name)
            if slot:
                local_time, _tab, line = value.partition('\t')
                card, _slot, state = _state_parts(line)
                rows.append((local_time.strip(), slot.group(1), card, state or line, user))
        file_rows[path] = rows
    return headers, union_view_rows(context, file_rows.items()), '\n'.join(paths)


@artifact_processor
def get_samsung_euicc_eid(context):
    headers = ('EID', 'Chip Firmware Version', 'Android User')
    file_rows = {}
    paths = _files(context, EID_FILE.pattern)
    for path in paths:
        eid = EID_FILE.search(path).group(1)
        firmware = (_preferences(context, path) or {}).get('FIRMWARE_VERSION', '')
        file_rows[path] = [(eid, firmware, store_user(context.get_relative_path(path)))]
    return headers, union_view_rows(context, file_rows.items()), '\n'.join(paths)


@artifact_processor
def get_samsung_esim_profiles(context):
    headers = (('Last Updated', 'datetime'), 'ICCID', 'SIM Name', 'Phone Number or Default Text',
               'Service Provider', 'Enabled', 'Store')
    query = 'SELECT LAST_UPDATED, ICCID, NAME, PROFNAME, PLMN, ENABLE FROM ESimProfile'
    rows = [(convert_unix_ts_to_utc(updated), iccid, name, profile, provider, YES_NO.get(enabled, enabled), store)
            for store, (updated, iccid, name, profile, provider, enabled)
            in _table_rows(context, r'sim_profile\.db', 'ESimProfile', query)]
    return headers, rows, '\n'.join(_files(context, r'sim_profile\.db'))


@artifact_processor
def get_samsung_esim_transfers(context):
    headers = ('ICCID', 'Phone Number', 'Carrier', 'Transfer Type', 'Completed', 'New Device Name',
               'New Device Serial', 'New eSIM ICCID', 'Store')
    query = '''SELECT ICCID, PHONE_NUMBER, CARRIER_NAME, ODA_SUBSCRIPTION_TYPE, IS_TRANSFER_COMPLETED,
                      NEW_DEVICE_NAME, NEW_DEVICE_SERIAL, SUBSCRIPTION_EXTRA_DATA_STRING
               FROM D2dTransferredSimInfo'''
    rows = [(iccid, number, carrier, TRANSFER_TYPES.get(kind, kind), YES_NO.get(completed, completed), device, serial,
             new_iccid, store)
            for store, (iccid, number, carrier, kind, completed, device, serial, new_iccid)
            in _table_rows(context, r'sim_profile\.db', 'D2dTransferredSimInfo', query)]
    return headers, rows, '\n'.join(_files(context, r'sim_profile\.db'))


@artifact_processor
def get_samsung_psim_info(context):
    headers = ('Update Time (as stored)', 'Cause', 'ICCID', 'SIM Name', 'Android User')
    query = 'SELECT ICCID, SIM_NAME, PSIM_EXTRA_DATA_STRING FROM PsimInfo'
    rows = []
    for user, (iccid, name, extra) in _table_rows(context, r'psimInfo\.db', 'PsimInfo', query):
        known = PSIM_EXTRA.match(extra or '')
        update_time, cause = known.groups() if known else ('', extra)
        rows.append((update_time, cause, iccid, name, user))
    return headers, rows, '\n'.join(_files(context, r'psimInfo\.db'))


@artifact_processor
def get_samsung_esim_downloads(context):
    headers = (('Timestamp', 'datetime'), 'ICCID', 'Activation Code Stored', 'SM-DS Address', 'Android User')
    query = 'SELECT timestamp, iccid, activationCode, smdsAddress FROM downloaded_profiles ORDER BY id'
    rows = [(_utc(stamp), iccid, 'Yes' if code else 'No', address, user)
            for user, (stamp, iccid, code, address)
            in _table_rows(context, r'downloaded_profile\.db', 'downloaded_profiles', query)]
    return headers, rows, '\n'.join(_files(context, r'downloaded_profile\.db'))


@artifact_processor
def get_samsung_esim_notifications(context):
    headers = (('Timestamp', 'datetime'), 'Event', 'EID', 'Sequence Number', 'Server Address', 'Retry Count', 'Table',
               'Android User')
    rows = []
    for table, address in (('ListToSend', 'NotificationAddress'), ('ListToRemove', "''")):
        query = f'SELECT Timestamp, Event, Eid, SeqNumber, {address}, RetryCount FROM {table} ORDER BY _id'
        for user, (stamp, *values) in _table_rows(context, r'notification\.db', table, query):
            rows.append((_utc(stamp), *values, table, user))
    return headers, rows, '\n'.join(_files(context, r'notification\.db'))
