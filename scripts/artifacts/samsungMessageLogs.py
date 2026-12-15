__artifacts_v2__ = {
    "get_samsung_message_logs": {
        "name": "Samsung Message Logs",
        "description": "Message log rows (SMS, MMS and RCS) that the Samsung contacts provider keeps in the calls table of "
                       "calllog.db beside the call log, with whether mmssms.db holds a row with the id and date each row "
                       "names",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-16",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the calls table in com.samsung.android.providers.contacts/databases/calllog.db "
                 "whose logtype is one of the six message log types: 200, 300, 250, 350, 1250 or 1300. The Call logs "
                 "artifact leaves these rows out. The logtype values are defined in Samsung's contacts provider. In "
                 "SamsungContactsProvider.apk from the system partition of sharon_a14 (Android 14, SHA-256 "
                 "28d3adc264d65bd3226a2d3f3e55af3e2a81ff94774050c70dee70bbf1e501a8, decompiled with jadx 1.5.6), "
                 "LogsColumn.Logs.LogTypeMessage lists those six as message log types, and SecCallLogApiSupport gives "
                 "a row inserted through content://logs/sms logtype 300, whatever logtype the caller gave, and one "
                 "inserted through content://logs/mms logtype 200. In the Samsung Messages base.apk installed under "
                 "data/app on the same image (com.samsung.android.messaging, SHA-256 "
                 "1f03c8b8a2b638fc396521ed265487c925357a17890cfd9538e9a7641cc9e37e, decompiled with jadx 1.5.6), "
                 "CallLogWrapper names 1250 the RCS chat log type and 1300 the RCS file transfer log type, and the "
                 "class that logs as LogHistoryUtil (pk.c in that output) inserts an RCS log row through "
                 "content://logs/sms with logtype 1250 or 1300, messageid set to the message's remote_db_id, and type "
                 "1 when message_box_type is 100 and 2 otherwise. Read together, an RCS row written that way is "
                 "stored with logtype 300, as an SMS row is. sharon_a14 itself held no RCS rows. That Samsung "
                 "Messages code writes 250 and 350 only to the firewall app's blocked_logs, and no writer of them "
                 "into calllog.db was found in the two APKs read; other apps were not read. On that provider build, "
                 "after CallLogProvider inserts a row into the calls table, it deletes the message log rows (all six "
                 "message log types counted together) beyond the 500 with the latest date. On a device running that "
                 "code that logged more than 500, the older rows are deleted from the calls table whether or not the "
                 "messages remain in mmssms.db. No image in sample_data held more than 500 of these rows, so this "
                 "limit is source-verified only. A query through content://call_log/calls returns only call log "
                 "types, so an app that reads the call log through that address does not see these rows. These code "
                 "facts are source-verified on that one Android 14 image. The provider and Samsung Messages code of "
                 "the other images in sample_data was not read; the samsung_a166u_a16_known_20261116 extraction does "
                 "not hold the provider's APK. Message Type comes from the telephony provider row the log row names. "
                 "A logtype 300 row is matched by messageid and date against the sms table of mmssms.db and against "
                 "the im and ft tables (date in milliseconds), and is labelled SMS, RCS chat or RCS file transfer by "
                 "the one table that holds a row with that id and date. A logtype 300 row that matches no table, or "
                 "more than one, is labelled 'SMS or RCS (not established)'. A logtype 200 row is matched against pdu "
                 "(date in seconds, times 1000) and labelled MMS. A 1250 row is matched against im and a 1300 row "
                 "against ft, and they are labelled RCS chat and RCS file transfer from the logtype. The telephony "
                 "provider code that defines im and ft was not read; they are taken as the RCS chat and file transfer "
                 "tables because Samsung Messages addresses RCS chat as content://im/chat and file transfer as "
                 "content://im/ft, the ft table carries file name, path and size columns, and the join below agrees. "
                 "A 250 or 350 row is labelled with its logtype as stored and is not matched. No calls table on the "
                 "Samsung images in sample_data held 250, 350, 1250 or 1300, so those branches are unexercised. The "
                 "RCS matching is data-proven: on falken_a326u_a13, 21 of the 36 logtype 300 rows matched an im row "
                 "with the same id and date and no sms row, and on all 21 sec_msg_id equalled the im row's "
                 "imdn_message_id; on cookbook_a11, 3 logtype 300 rows matched an im row and 1 an ft row. Earlier "
                 "versions of this artifact labelled every logtype 300 row SMS and reported these 25 rows as having "
                 "no provider row. Direction maps type 1 and 2 to Received and Sent; any other type is shown as "
                 "stored, and no row on the images checked had another type. For SMS, MMS and RCS rows written by "
                 "Samsung Messages, the code above sets type to 1 when message_box_type is 100 and 2 otherwise. For "
                 "SMS and MMS rows it is also data-proven by the join: on all 440 rows matched in sms or pdu, the "
                 "provider's sms.type or pdu.msg_box equalled type (1 or 2, which AOSP names inbox and sent: "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/provider/Telephony.java#L139-L157, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/provider/Telephony.java#L1477-L1487). "
                 "On the seven images with rows, 100 of the sharon_a13 rows are also in sharon_a14 (same _id, date "
                 "and messageid); counted once, 465 of 481 rows matched one provider row. By image: "
                 "samsung_a166u_a16_known_20261116 3 of 3, sharon_a14 324 of 324, sharon_a13 108 of 108, "
                 "galaxys10_a10 19 of 19, falken_a326u_a13 36 of 36, samsungs20_a13 9 of 10, cookbook_a11 66 of 81. "
                 "On the known-data image the 3 rows are the 2 SMS and 1 MMS sent from Samsung Messages; the 2 SMS "
                 "and 1 MMS sent the same day from Google Messages, before Samsung Messages was installed, added no "
                 "row. Which apps write these rows on other devices is not established. Telephony Provider Row says "
                 "whether mmssms.db of the same Android user holds a row with the id messageid names and the same "
                 "date in exactly one of the tables named above for the row's logtype (Matched), in more than one "
                 "(Same id and date in more than one table, naming them), in none (No provider row with this id and "
                 "date), whether no readable mmssms.db was found for that Android user (Not checked), or whether the "
                 "logtype has no table to match (Not checked, 250 and 350). The im and ft tables are read only where "
                 "mmssms.db has them. The credential-encrypted and device-encrypted copies of mmssms.db are read "
                 "together. The artifact does not say why a provider row is absent. An id alone is not treated as a "
                 "match: on falken_a326u_a13 12 rows named an sms id that held another date and matched an im row, "
                 "and on cookbook_a11 2 rows named an sms id that held another date and matched nothing and 1 matched "
                 "an ft row. Telephony Provider Row held Matched on all 324 rows of sharon_a14 and all 3 of the "
                 "known-data image, and no row on the images checked matched in more than one table. Date is "
                 "calls.date and Last Modified is calls.last_modified, both read as Unix milliseconds; Last Modified "
                 "was after Date on all 481 rows, and what updates it is not established. Number and Name are "
                 "calls.number and calls.name as stored; a NULL is shown blank. On the known-data image Direction "
                 "held Sent and Number and Name held one value on all 3 rows, one test thread. Content is "
                 "calls.m_content; on the images checked it held a value on every row labelled SMS, RCS chat or 'SMS "
                 "or RCS (not established)', and on none of the 32 MMS rows or the one RCS file transfer row. Subject "
                 "is calls.m_subject. Subject held a value on 9 of the 17 MMS rows of sharon_a14, and Subject had no "
                 "value on any row of the other images. Provider Message ID is messageid as stored (text on the "
                 "images seen). sec_msg_id (as stored) is calls.sec_msg_id. For an RCS row the Samsung Messages code "
                 "above writes the message's imdn_message_id there when its isSupportDeleteLogHistory check passes; "
                 "for other rows what it identifies is not established. The calls table has no sec_msg_id column on "
                 "cookbook_a11 and galaxys10_a10, so it is blank on their 81 and 19 rows. Log ID is calls._id. Only "
                 "the columns named above are read; among those not reported are the SIM and account columns "
                 "(subscription_id, subscription_component_name, sec_icc_id), geocoded_location, the read and new "
                 "flags, and the contact and number normalisation columns. The logs_group, memo (where present), "
                 "roaming, sec_duration, debug, properties and voicemail_status tables of calllog.db are not "
                 "reported. calllog_shadow.db in device-encrypted storage is not read; it held no calls rows on the "
                 "known-data image.",
        "paths": (
            '*/com.samsung.android.providers.contacts/databases/calllog.db*',
            '*/com.android.providers.telephony/databases/mmssms.db*',
        ),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "samsung_a166u_a16_known_20261116": "Android 16 | com.samsung.android.providers.contacts | 3 rows",
            "adams_ss135dl_a13": "Android 13 | com.samsung.android.providers.contacts | 0 rows",
            "anne_a15": "Android 15 | com.samsung.android.providers.contacts | 0 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.contacts | 81 rows",
            "falken_a326u_a13": "Android 13 | com.samsung.android.providers.contacts | 36 rows",
            "galaxys10_a10": "Android 10 | com.samsung.android.providers.contacts | 19 rows",
            "s20fe_a13": "Android 13 | com.samsung.android.providers.contacts | 0 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.contacts | 0 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.contacts | 10 rows",
            "sharon_a13": "Android 13 | com.samsung.android.providers.contacts | 108 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.contacts | 324 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Number",
                "textColumn": "Content",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Date",
                "senderColumn": "Number",
                "sentMessageStaticLabel": "Local User"
            }
        },
    }
}

import datetime
import os
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import canonical_path, unique_files

# LogsColumn.Logs.LogTypeMessage of the Samsung contacts provider: the message log types
MESSAGE_LOGTYPES = (200, 300, 250, 350, 1250, 1300)
# mmssms.db tables a row of each logtype is matched against, by id and date
_CANDIDATES = {300: ('sms', 'im', 'ft'), 200: ('pdu',), 1250: ('im',), 1300: ('ft',)}
_TABLE_KIND = {'sms': 'SMS', 'pdu': 'MMS', 'im': 'RCS chat', 'ft': 'RCS file transfer'}
# Message Type when no single provider row was matched
_UNMATCHED_KIND = {300: 'SMS or RCS (not established)', 200: 'MMS', 1250: 'RCS chat', 1300: 'RCS file transfer'}
_DIRECTIONS = {1: 'Received', 2: 'Sent'}
_LOG_COLUMNS = ('_id', 'logtype', 'type', 'date', 'last_modified', 'number', 'name', 'm_subject',
                'm_content', 'messageid', 'sec_msg_id')

_MATCHED = 'Matched (same id and date)'
_NO_ROW = 'No provider row with this id and date'
_NOT_CHECKED = 'Not checked (no readable mmssms.db for this Android user)'
_NO_TABLE = 'Not checked (no provider table known for this logtype)'


def _ms_to_utc(value):
    if not isinstance(value, int) or value <= 0:
        return ''
    try:
        return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _as_int(value):
    """messageid is stored as text on the images seen; the provider ids are integers."""
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    return None


def _user(context, file_found):
    """'<storage prefix>|<Android user>' of a file, or None outside a known storage layout."""
    key, _rank = canonical_path(context.get_relative_path(file_found))
    if '\x00' not in key:
        return None
    prefix, storage, _rest = key.split('\x00', 2)
    return f'{prefix}|{storage.split(":", 1)[-1]}'


def _select(db, table, wanted):
    present = {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
    columns = ', '.join(f'"{name}"' if name in present else f'NULL AS "{name}"' for name in wanted)
    return present, db.execute(f'SELECT {columns} FROM "{table}"').fetchall()


def _provider_ids(db_path):
    """{table: {_id: date ms}} for sms, pdu, and im and ft where present, of one mmssms.db, or None."""
    db = open_sqlite_db_readonly(db_path)
    if db is None:
        return None
    try:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        ids = {'sms': dict(db.execute('SELECT _id, date FROM sms').fetchall()),
               'pdu': {pid: date * 1000 for pid, date in db.execute('SELECT _id, date FROM pdu').fetchall()
                       if isinstance(date, int)}}
        for table in ('im', 'ft'):
            # RCS tables of Samsung's telephony provider; their date is in milliseconds
            ids[table] = dict(db.execute(f'SELECT _id, date FROM "{table}"').fetchall()) if table in tables else {}
        return ids
    except sqlite3.Error as ex:
        logfunc(f'Samsung Message Logs: provider rows not read from {db_path}: {ex}')
        return None
    finally:
        db.close()


def _match(logtype, message_id, date, provider):
    """(Message Type, Telephony Provider Row) of one log row."""
    candidates = _CANDIDATES.get(logtype)
    if candidates is None:
        return f'Logtype {logtype} (as stored)', _NO_TABLE
    unmatched = _UNMATCHED_KIND[logtype]
    if provider is None:
        return unmatched, _NOT_CHECKED
    if message_id is None or not isinstance(date, int):
        return unmatched, _NO_ROW
    found = [table for table in candidates if provider[table].get(message_id) == date]
    if len(found) == 1:
        return _TABLE_KIND[found[0]], _MATCHED
    if found:
        return unmatched, f'Same id and date in more than one table ({", ".join(found)})'
    return unmatched, _NO_ROW


@artifact_processor
def get_samsung_message_logs(context):
    files_found = [str(f) for f in unique_files(context) if not os.path.isdir(str(f))]

    providers = {}
    provider_paths = []
    for file_found in files_found:
        if not file_found.endswith('mmssms.db'):
            continue
        ids = _provider_ids(file_found)
        user = _user(context, file_found)
        if ids is None or user is None:
            continue
        provider_paths.append(file_found)
        merged = providers.setdefault(user, {table: {} for table in _TABLE_KIND})
        for table, table_ids in ids.items():
            merged[table].update(table_ids)

    data_list = []
    source_paths = []
    for file_found in files_found:
        if not file_found.endswith('calllog.db'):
            continue
        source_paths.append(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        db.row_factory = sqlite3.Row
        try:
            present, rows = _select(db, 'calls', _LOG_COLUMNS)
        except sqlite3.Error as ex:
            logfunc(f'Samsung Message Logs: could not read {file_found}: {ex}')
            rows, present = [], set()
        finally:
            db.close()
        if 'logtype' not in present:
            continue
        provider = providers.get(_user(context, file_found))
        for row in rows:
            if row['logtype'] not in MESSAGE_LOGTYPES:
                continue
            kind, status = _match(row['logtype'], _as_int(row['messageid']), row['date'], provider)
            data_list.append((
                _ms_to_utc(row['date']),
                _ms_to_utc(row['last_modified']),
                _DIRECTIONS.get(row['type'], row['type']),
                row['number'] or '',
                row['m_content'] or '',
                kind,
                row['name'] or '',
                row['m_subject'] or '',
                status,
                row['messageid'],
                row['sec_msg_id'] or '',
                row['_id'],
            ))

    data_list.sort(key=lambda r: (r[0] == '', str(r[0])))
    data_headers = (
        ('Date', 'datetime'), ('Last Modified', 'datetime'), 'Direction', ('Number', 'phonenumber'),
        'Content', 'Message Type', 'Name', 'Subject', 'Telephony Provider Row', 'Provider Message ID',
        'sec_msg_id (as stored)', 'Log ID',
    )
    return data_headers, data_list, '\n'.join(source_paths + provider_paths)
