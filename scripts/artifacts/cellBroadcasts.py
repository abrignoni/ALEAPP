__artifacts_v2__ = {
    "cellBroadcastAlerts": {
        "name": "Cell Broadcast Alerts",
        "description": (
            'Emergency and public alerts (Wireless Emergency Alerts, AMBER alerts, tests) the '
            'phone received over cell broadcast, with the time received, the message text, the '
            'alert type and the mobile network and cell the service recorded with the alert.'),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": (
            'Read from the cell_broadcasts table of cellbroadcasts.db, kept by the cell broadcast'
            ' service module (com.google.android.cellbroadcastservice or '
            'com.android.cellbroadcastservice). Column meanings are from AOSP '
            'Telephony.CellBroadcasts, except PLMN, LAC and cell ID, which follow the handler '
            'code described below. Received Time is received_time, when the device received the '
            "message (milliseconds since 1970), shown to the second. In AOSP's "
            'GsmCellBroadcastHandler (android11-release to main) the service reads the registered'
            " operator (PLMN) and a LAC (GSM, UMTS) or TAC (LTE, NR) and cell ID from the phone's"
            ' own telephony state when it handles the alert. It takes the first cell identity '
            'available from the circuit-switched registration, the packet-switched registration, '
            'then the list of all visible cells, and for NR the cell ID is the physical cell ID. '
            'The code does not tie the read to the SIM slot that received the alert. These values'
            ' come from the phone, not from the alert. This was read from AOSP source and not '
            'tested against a known location, and the cell can be a neighbouring one. LAC/TAC and'
            ' Cell ID are blank where the column is empty or holds -1. They were empty on 2 of '
            'the 79 rows, and PLMN was empty on 5, all on kevin_pocox7_a15. Alert Type is '
            'service_category, the 3GPP message identifier, named from AOSP SmsCbConstants; an '
            'identifier not in that list is shown as Unknown with its number, and Service '
            "Category (as stored) keeps the number. AOSP names the 'additional language' types as"
            ' the same alert classes for additional languages; on the images checked Language '
            'held en or es. Geographic Scope, Priority, CMAS Class, CMAS Severity, CMAS Urgency '
            'and CMAS Certainty are named from AOSP SmsCbMessage and SmsCbCmasInfo; for the four '
            'CMAS columns Unknown is the stored -1. Sent to Apps is message_broadcasted (whether '
            'the message was broadcast to the application) and Displayed is message_displayed '
            '(whether it was displayed to the user). In AOSP the alert app sets Displayed when it'
            ' accepts the alert for display, not when a person sees it. On the images checked '
            'every row with Displayed Yes, and no other, was also in the Cell Broadcast Alert '
            'History of Android user 0 with the same time, serial number and text. Of the 37 rows'
            ' with Displayed No, 9 were required monthly tests and 24 additional-language copies;'
            ' the other 4 were extreme or severe alerts. Location Check Time is '
            'location_check_time, when the device last checked its location for a geo-targeted '
            'alert; AOSP stores -1 for other alerts and that is blank here. Alert Area (as '
            "stored) is geometries, the alert's warning area (circles and polygons as text). On "
            'the 79 rows of the images checked Location Check Time was set on 35 and Alert Area '
            'on 44, and Location Check Time and Alert Area (as stored) were empty on the single '
            'row of russell_pixel6a_a13, as was Location Check Time on the single row of '
            'cookbook_a11. Geographic Scope held PLMN wide and Priority held Emergency on every '
            'row of every image. They are kept because they are what each alert declared about '
            'itself, and the standard allows other values (a cell or location-area scope, a '
            'normal or urgent priority) that these images did not hold. PLMN (MCC/MNC) held one '
            'value on every row of anne_a15, pixel7a_a14 and sharon_a14, Sent to Apps held Yes on'
            ' every row of anne_a15, kevin_pocox7_a15 and pixel7a_a14, and SIM Slot and '
            'Subscription ID held one value on every row of anne_a15, pixel7a_a14 and sharon_a14.'
            ' Every copy that reads differently is read. A rollback snapshot '
            '(misc_de/.../rollback) identical to the live database is left out. A row shared by '
            'two storage-path copies of one database is shown once; a rollback snapshot that '
            'differs from the live database is read in full, so its rows can repeat live rows. '
            'Not reported: format (3GPP on every row), dcs (1 or 4 on every row), '
            'etws_warning_type (empty), etws_is_primary (0), cmas_category and cmas_response_type'
            ' (-1 on every row) and maximum_wait_time. No cellbroadcasts.db was matched on '
            'galaxys10_a10, pixel3_a11, pixel3_a12, samsunga53_a14, samsungs20_a13 or userb2_a13.'
            ' Sources: PLMN, LAC and cell ID https://android.googlesource.com/platform/packages/m'
            'odules/CellBroadcastService/+/16ff738f4b4d8bfdffef4df4682230571caa67df/src/com/andro'
            'id/cellbroadcastservice/GsmCellBroadcastHandler.java#582 and https://android.googles'
            'ource.com/platform/packages/modules/CellBroadcastService/+/16ff738f4b4d8bfdffef4df46'
            '82230571caa67df/src/com/android/cellbroadcastservice/GsmCellBroadcastHandler.java#65'
            '2; Sent to Apps, Displayed and Location Check Time https://android.googlesource.com/'
            'platform/frameworks/base/+/1cdfff555f4a21f71ccc978290e2e212e2f8b168/core/java/androi'
            'd/provider/Telephony.java#3884 to #3902.'),
        "paths": ('*/com.google.android.cellbroadcastservice/databases/cellbroadcasts.db*',
                  '*/com.android.cellbroadcastservice/databases/cellbroadcasts.db*'),
        "output_types": "standard",
        "artifact_icon": "alert-triangle",
        "sample_data": {
            "anne_a15": "Android 15 | 9 rows",
            "cookbook_a11": "Android 11 | 1 row",
            "galaxys10_a10": "Android 10 | 0 rows (no file matched)",
            "kevin_pocox7_a15": "Android 15 | 22 rows",
            "pixel3_a11": "Android 11 | 0 rows (no file matched)",
            "pixel3_a12": "Android 12 | 0 rows (no file matched)",
            "pixel7a_a14": "Android 14 | 9 rows",
            "russell_a14": "Android 14 | 25 rows",
            "russell_pixel6a_a13": "Android 13 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows (no file matched)",
            "samsungs20_a13": "Android 13 | 0 rows (no file matched)",
            "sharon_a13": "Android 13 | 2 rows",
            "sharon_a14": "Android 14 | 10 rows",
            "userb2_a13": "Android 13 | 0 rows (no file matched)",
        },
    },
    "cellBroadcastAlertHistory": {
        "name": "Cell Broadcast Alert History",
        "description": (
            "The emergency alert history the phone's alert app (Cell Broadcast Receiver) keeps "
            'for each Android user: the alerts it accepted for display and whether each was '
            'marked read.'),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": (
            'Read from the broadcasts table of cell_broadcasts_v13.db, kept by the Cell Broadcast'
            ' Receiver app (com.google.android.cellbroadcastreceiver or '
            'com.android.cellbroadcastreceiver); on the images checked it was in each Android '
            "user's device encrypted storage. Delivery Time is date (milliseconds since 1970), "
            'shown to the second. Read is read: in AOSP the receiver sets it to 1 when the alert '
            'dialog is dismissed (CellBroadcastAlertDialog.dismiss), shown as Yes; it held 1 or '
            'was empty on the images checked and is blank when empty, which means the alert was '
            'not recorded as read. Alert Type is service_category named from AOSP SmsCbConstants,'
            ' as in Cell Broadcast Alerts. Android User is the user whose storage holds the '
            'database; it is blank for rows read from a rollback snapshot. On the images checked '
            'every row of user 0 was also in Cell Broadcast Alerts, with Displayed Yes, the same '
            'time, serial number and text, and russell_a14 and russell_pixel6a_a13 held a second '
            "history for user 10 whose rows were also in user 0's. That artifact also has the "
            "recorded network and cell. This one adds whether each user's copy was marked read. "
            'Read held Yes on every row of sharon_a14, Android User held 0 on every row of the '
            'images without a second user, and PLMN (MCC/MNC) held one value on every row of '
            'anne_a15, pixel7a_a14 and sharon_a14. Every copy that reads differently is read. A '
            'rollback snapshot identical to the live database is left out. A row shared by two '
            'storage-path copies is shown once. A snapshot that differs is read in full. Source '
            'for Read: https://android.googlesource.com/platform/packages/apps/CellBroadcastRecei'
            'ver/+/17f1a4acf0db7133581f006498a511266e58ee57/src/com/android/cellbroadcastreceiver'
            '/CellBroadcastAlertDialog.java#1111.'),
        "paths": ('*/com.google.android.cellbroadcastreceiver/databases/cell_broadcasts_v13.db*',
                  '*/com.android.cellbroadcastreceiver/databases/cell_broadcasts_v13.db*'),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "anne_a15": "Android 15 | 6 rows",
            "cookbook_a11": "Android 11 | 1 row",
            "galaxys10_a10": "Android 10 | 0 rows (no file matched)",
            "kevin_pocox7_a15": "Android 15 | 10 rows",
            "pixel3_a11": "Android 11 | 0 rows (no file matched)",
            "pixel3_a12": "Android 12 | 0 rows (table empty)",
            "pixel7a_a14": "Android 14 | 6 rows",
            "russell_a14": "Android 14 | 23 rows",
            "russell_pixel6a_a13": "Android 13 | 2 rows",
            "samsunga53_a14": "Android 14 | 0 rows (table empty)",
            "samsungs20_a13": "Android 13 | 0 rows (table empty)",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | 4 rows",
            "userb2_a13": "Android 13 | 0 rows (table empty)",
        },
    },
}

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_table_exist_in_db,
                               get_sqlite_db_records, is_sqlite_sidecar, logfunc)

# Message identifiers from AOSP SmsCbConstants (3GPP TS 23.041 section 9.4.1.2.2).
_ALERT_TYPES = {
    4352: 'ETWS earthquake warning',
    4353: 'ETWS tsunami warning',
    4354: 'ETWS earthquake and tsunami warning',
    4355: 'ETWS test message',
    4356: 'ETWS other emergency',
    4370: 'Presidential alert',
    4371: 'Extreme alert (immediate, observed)',
    4372: 'Extreme alert (immediate, likely)',
    4373: 'Extreme alert (expected, observed)',
    4374: 'Extreme alert (expected, likely)',
    4375: 'Severe alert (immediate, observed)',
    4376: 'Severe alert (immediate, likely)',
    4377: 'Severe alert (expected, observed)',
    4378: 'Severe alert (expected, likely)',
    4379: 'Child abduction emergency (AMBER alert)',
    4380: 'Required monthly test',
    4381: 'Exercise',
    4382: 'Operator defined',
    4383: 'Presidential alert (additional language)',
    4384: 'Extreme alert (immediate, observed; additional language)',
    4385: 'Extreme alert (immediate, likely; additional language)',
    4386: 'Extreme alert (expected, observed; additional language)',
    4387: 'Extreme alert (expected, likely; additional language)',
    4388: 'Severe alert (immediate, observed; additional language)',
    4389: 'Severe alert (immediate, likely; additional language)',
    4390: 'Severe alert (expected, observed; additional language)',
    4391: 'Severe alert (expected, likely; additional language)',
    4392: 'Child abduction emergency (AMBER alert; additional language)',
    4393: 'Required monthly test (additional language)',
    4394: 'Exercise (additional language)',
    4395: 'Operator defined (additional language)',
    4396: 'Public safety alert',
    4397: 'Public safety alert (additional language)',
    4398: 'State or local test',
    4399: 'State or local test (additional language)',
    4400: 'Geo-fencing trigger',
}

# SmsCbMessage.GEOGRAPHICAL_SCOPE_* and MESSAGE_PRIORITY_*.
_SCOPES = {0: 'Cell wide (immediate)', 1: 'PLMN wide', 2: 'Location area wide', 3: 'Cell wide'}
_PRIORITIES = {0: 'Normal', 1: 'Interactive', 2: 'Urgent', 3: 'Emergency'}
# SmsCbCmasInfo.CMAS_CLASS_*, CMAS_SEVERITY_*, CMAS_URGENCY_*, CMAS_CERTAINTY_*.
_CMAS_CLASSES = {0: 'Presidential level alert', 1: 'Extreme threat', 2: 'Severe threat',
                 3: 'Child abduction emergency', 4: 'Required monthly test', 5: 'CMAS exercise',
                 6: 'Operator defined use', -1: 'Unknown'}
_SEVERITY = {0: 'Extreme', 1: 'Severe', -1: 'Unknown'}
_URGENCY = {0: 'Immediate', 1: 'Expected', -1: 'Unknown'}
_CERTAINTY = {0: 'Observed', 1: 'Likely', -1: 'Unknown'}

_ALERTS = '''
SELECT received_time, body, service_category, language, plmn, lac, cid, geo_scope, priority,
       cmas_message_class, cmas_severity, cmas_urgency, cmas_certainty, message_broadcasted,
       message_displayed, location_check_time, geometries, slot_index, sub_id, serial_number
FROM cell_broadcasts
ORDER BY received_time, _id
'''

_HISTORY = '''
SELECT date, body, service_category, read, plmn, serial_number
FROM broadcasts
ORDER BY date, _id
'''


def _stores(context, name):
    for path in unique_files(context, keep_differing_views=True):
        if str(path).replace('\\', '/').rsplit('/', 1)[-1] == name and not is_sqlite_sidecar(path):
            yield path


def _time(value):
    return convert_unix_ts_to_utc(value) if isinstance(value, int) and value > 0 else ''


def _decoded(table, value):
    if value is None:
        return ''
    return table.get(value, f'Unknown ({value})')


def _flag(value):
    return {0: 'No', 1: 'Yes'}.get(value, '' if value is None else str(value))


def _cell(value):
    """LAC/TAC or cell ID as stored; -1 is the service's value for 'not available'."""
    return '' if value is None or value == -1 else value


def _stored(value):
    return '' if value is None else value


@artifact_processor
def cellBroadcastAlerts(context):
    per_copy, sources = [], []
    for db in _stores(context, 'cellbroadcasts.db'):
        if not does_table_exist_in_db(db, 'cell_broadcasts'):
            logfunc(f'Cell broadcasts: no cell_broadcasts table in {context.get_relative_path(db)}')
            continue
        sources.append(str(db))
        per_copy.append((db, [(
            _time(row[0]), _stored(row[1]), _decoded(_ALERT_TYPES, row[2]), _stored(row[2]),
            _stored(row[3]), _stored(row[4]), _cell(row[5]), _cell(row[6]),
            _decoded(_SCOPES, row[7]), _decoded(_PRIORITIES, row[8]),
            _decoded(_CMAS_CLASSES, row[9]), _decoded(_SEVERITY, row[10]),
            _decoded(_URGENCY, row[11]), _decoded(_CERTAINTY, row[12]), _flag(row[13]),
            _flag(row[14]), _time(row[15]), _stored(row[16]), _stored(row[17]), _stored(row[18]),
            _stored(row[19])) for row in get_sqlite_db_records(db, _ALERTS)]))
    data_list = union_view_rows(context, per_copy)
    headers = (('Received Time', 'datetime'), 'Message Body', 'Alert Type',
               ('Service Category (as stored)', 'number'), 'Language', 'PLMN (MCC/MNC)',
               ('LAC/TAC', 'number'), ('Cell ID', 'number'), 'Geographic Scope', 'Priority',
               'CMAS Class', 'CMAS Severity', 'CMAS Urgency', 'CMAS Certainty', 'Sent to Apps',
               'Displayed', ('Location Check Time', 'datetime'), 'Alert Area (as stored)',
               ('SIM Slot', 'number'), ('Subscription ID', 'number'), ('Serial Number', 'number'))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def cellBroadcastAlertHistory(context):
    per_copy, sources = [], []
    for db in _stores(context, 'cell_broadcasts_v13.db'):
        if not does_table_exist_in_db(db, 'broadcasts'):
            logfunc(f'Cell broadcasts: no broadcasts table in {context.get_relative_path(db)}')
            continue
        user = android_user(context.get_relative_path(db))
        sources.append(str(db))
        per_copy.append((db, [(
            _time(row[0]), _stored(row[1]), _decoded(_ALERT_TYPES, row[2]),
            'Yes' if row[3] == 1 else _stored(row[3]), user, _stored(row[4]), _stored(row[5]))
            for row in get_sqlite_db_records(db, _HISTORY)]))
    data_list = union_view_rows(context, per_copy)
    headers = (('Delivery Time', 'datetime'), 'Message Body', 'Alert Type', 'Read',
               'Android User', 'PLMN (MCC/MNC)', ('Serial Number', 'number'))
    return headers, data_list, '\n'.join(sources)
