__artifacts_v2__ = {
    "coverme_account": {
        "name": "CoverMe - Account",
        "description": "Account identifiers saved in the CoverMe profile",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "User ID and CoverMe ID are userId and kexinId from myProfile. Country ID is the stored value. "
                 "A profile alone cannot identify the person using the phone.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
        },
    },
    "coverme_private_numbers": {
        "name": "CoverMe - Private Numbers",
        "description": "Second-line numbers, expiry times and forwarding settings saved by CoverMe",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "gainTime and expireTime are Unix milliseconds from tb_private_number. The event that gainTime "
                 "marks is unknown. The status and flags are the stored numbers. A number can remain in the "
                 "database after expiry.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 2 rows",
        },
    },
    "coverme_calling_plans": {
        "name": "CoverMe - Calling Plans",
        "description": "Calling plan periods and the minutes and texts recorded for each number",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Start and End are startTime and endTime in Unix seconds from tb_private_trialcall. The "
                 "counters are the app's totals. The expiration field is stored text.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
        },
    },
    "coverme_private_calls": {
        "name": "CoverMe - Private Number Calls",
        "description": "Call times, lengths and country codes for the account's second line",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Call Time is call_time in Unix milliseconds from tb_private_history. Call End adds call_length "
                 "as milliseconds. The app's end event supported that unit on both samples. Call Type is the "
                 "stored number. The record does not establish that someone answered.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "pixel3_a12": "Android 12 | 2 rows",
            "hickman_a13": "Android 13 | 2 rows",
        },
    },
    "coverme_chats": {
        "name": "CoverMe - Chats",
        "description": "Chat identifiers and the number and span of stored messages in each chat",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Chat ID is groupId and Owner ID is groupOwnerId from chatgroup. The count and time range use "
                 "the message rows left after combining storage views of the same database. Message times have "
                 "no recorded time zone.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
        },
    },
    "coverme_messages": {
        "name": "CoverMe - Messages",
        "description": "Stored message times, direction and chat identifiers",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Time is the text in chatgroupmessage without a time zone. Lock Begin is lockBeginTime in Unix "
                 "seconds. Direction reads isSelf as 1 for outgoing and 0 for incoming. Chat ID is groupId from "
                 "chatgroup. Local Chat ID is chatGroupId on the message. The report shows message activity "
                 "only.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "message-square",
        "sample_data": {
            "pixel3_a12": "Android 12 | 15 rows",
            "hickman_a13": "Android 13 | 18 rows",
        },
    },
    "coverme_hidden_album": {
        "name": "CoverMe - Hidden Album",
        "description": "Media paths and item identifiers recorded in the hidden album",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Path is videoUrl for an item flagged as video and imageUrl otherwise. The app stores the path "
                 "in albumdata. A listed path does not establish that the file still exists. The report does not "
                 "open media.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
        },
    },
    "coverme_app_events": {
        "name": "CoverMe - Call and Chat Events",
        "description": "Call and chat activity labels and times recorded by CoverMe",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Time is the JSON time in dt_event_list in Unix milliseconds. Category, Event and Index are "
                 "stored fields. The reader selects call and messaging labels and omits access-related events. A "
                 "label does not establish that a call connected or a message arrived.",
        "paths": ('*/ws.coverme.im/databases/dt_event.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a12": "Android 12 | 12 rows",
            "hickman_a13": "Android 13 | 28 rows",
        },
    },
}

import re
import sqlite3
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import canonical_path, union_view_rows, user_files
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, logfunc, null_absent_columns,
                               open_sqlite_db_readonly)

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_ACTIVITY = re.compile('call|pstn|voip|chat|message|msg|sms|voice|video', re.I)
_ACCESS = re.compile('credential|pass|login|pin|vault|auth|secret|retry|attempt|lock|verify|recover|token|code|'
                     'sign|key|access|reset|security|pwd', re.I)


def _time(value, scale=1000):
    """Keep the fraction when moving a recorded epoch time to UTC."""
    if not value:
        return ''
    try:
        return _EPOCH + timedelta(seconds=float(value) / scale)
    except (ValueError, TypeError, OverflowError):
        return ''


def _plain(row):
    return tuple('' if value is None else value for value in row)


def _read(context, name, table, sql, convert):
    """Combine equivalent storage views while keeping users and separate stores apart."""
    stores, sources = [], []
    for path, user in user_files(context, name, keep_differing_views=True):
        relative = context.get_relative_path(path)
        if not does_table_exist_in_db(path, table):
            logfunc(f'CoverMe: {relative} could not read {table}')
            continue
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        scope = canonical_path(relative)[0]
        converted = []
        try:
            for row in db.execute(null_absent_columns(path, sql)):
                values = convert(row)
                if values is not None:
                    converted.append((scope, user, *values))
        except sqlite3.Error as ex:
            logfunc(f'CoverMe: {relative} could not finish {table}: {type(ex).__name__}')
        finally:
            db.close()
        if converted:
            stores.append((path, converted))
            sources.append(path)
    return union_view_rows(context, stores), sources


def _report(headers, lead, rows, sources):
    records = [(*row[2:lead + 2], row[1], *row[lead + 2:]) for row in rows]
    return headers[:lead] + ('Android User',) + headers[lead:], records, '\n'.join(sources)


@artifact_processor
def coverme_account(context):
    sql = 'SELECT userId, kexinId, countryId, id FROM myProfile ORDER BY id'
    headers = ('User ID', 'CoverMe ID', 'Country ID (as stored)', 'Record ID')
    return _report(headers, 0, *_read(context, 'kexin.db', 'myProfile', sql, _plain))


def _number(row):
    return (_time(row[0]), _time(row[1]), *_plain(row[2:]))


@artifact_processor
def coverme_private_numbers(context):
    sql = """SELECT gainTime, expireTime, phoneNumber, displayName, countryCode, areaCode, status, primaryFlag,
                    silentFlag, suspendFlag, callForwardFlag, forwardNumber, autoSMSReply, payType, userId, _id
             FROM tb_private_number ORDER BY _id"""
    headers = (('Gain Time (as stored)', 'datetime'), ('Expires', 'datetime'), 'Number', 'Display Name',
               'Country Code', 'Area Code', 'Status (as stored)', 'Primary (as stored)', 'Silent (as stored)',
               'Suspended (as stored)', 'Call Forward (as stored)', 'Forward Number', 'Auto SMS Reply (as stored)',
               'Pay Type (as stored)', 'Owner ID', 'Record ID')
    return _report(headers, 2, *_read(context, 'kexin.db', 'tb_private_number', sql, _number))


def _plan(row):
    return (_time(row[0], 1), _time(row[1], 1), *_plain(row[2:]))


@artifact_processor
def coverme_calling_plans(context):
    sql = """SELECT startTime, endTime, phoneNumber, planName, planType, productId, usedMinutesIn, usedMinutesOut,
                    maxTotalMinutes, usedTextsIn, usedTextsOut, maxTotalTexts, expiration, planId
             FROM tb_private_trialcall ORDER BY startTime"""
    headers = (('Start', 'datetime'), ('End', 'datetime'), 'Number', 'Plan Name', 'Plan Type (as stored)',
               'Product ID', 'Minutes In', 'Minutes Out', 'Minutes Allowed', 'Texts In', 'Texts Out',
               'Texts Allowed', 'Expiration (as stored)', 'Plan ID')
    return _report(headers, 2, *_read(context, 'kexin.db', 'tb_private_trialcall', sql, _plan))


def _call(row):
    start = _time(row[0])
    end = _time(row[0] + row[2]) if start and isinstance(row[0], int) and isinstance(row[2], int) and row[2] >= 0 else ''
    return (start, end, *_plain(row[1:]))


@artifact_processor
def coverme_private_calls(context):
    sql = """SELECT call_time, call_type, call_length, my_country_code, friend_country_code, _id
             FROM tb_private_history ORDER BY call_time, _id"""
    headers = (('Call Time', 'datetime'), ('Call End (computed)', 'datetime'), 'Call Type (as stored)',
               'Length (ms, as stored)', 'My Country Code', 'Other Country Code', 'Record ID')
    return _report(headers, 2, *_read(context, 'kexin.db', 'tb_private_history', sql, _call))


def _messages(context):
    sql = """SELECT m.chatGroupId, g.groupId, g.groupOwnerId, m.time, m.lockBeginTime, m.isSelf, m.chatterName,
                    m.messgeType, m.isReadedFlag, m.isDeleteFromRemote, m.jucoreMsgId, m._id
             FROM chatgroupmessage m LEFT JOIN chatgroup g ON g.id = m.chatGroupId ORDER BY m.time, m._id"""
    return _read(context, 'kexin.db', 'chatgroupmessage', sql, _plain)


@artifact_processor
def coverme_chats(context):
    sql = 'SELECT id, groupId, groupOwnerId, groupType, groupName FROM chatgroup ORDER BY id'
    groups, sources = _read(context, 'kexin.db', 'chatgroup', sql, _plain)
    messages, _ = _messages(context)
    times = defaultdict(list)
    # Both readers return the same prefix: database, Android user, local ID, chat ID and owner ID.
    for message in messages:
        if message[2] != '':
            times[message[:5]].append(message[5])
    rows = []
    for group in groups:
        stamps = times[group[:5]]
        known = [t for t in stamps if t]
        rows.append((*group[:2], min(known, default=''), max(known, default=''), len(stamps), *group[2:]))
    headers = ('First Message (as stored)', 'Last Message (as stored)', 'Messages', 'Local Chat ID',
               'Chat ID', 'Owner ID', 'Group Type (as stored)', 'Name (as stored)')
    return _report(headers, 2, rows, sources)


@artifact_processor
def coverme_messages(context):
    messages, sources = _messages(context)
    rows = []
    for scope, user, local, chat, _owner, time, lock, sender, *rest in messages:
        direction = {1: 'Outgoing', 0: 'Incoming'}.get(sender, '')
        rows.append((scope, user, time, _time(lock, 1), local, chat, direction, *rest))
    headers = ('Time (as stored)', ('Lock Begin', 'datetime'), 'Local Chat ID', 'Chat ID', 'Direction',
               'Chatter Name', 'Message Type (as stored)', 'Read Flag (as stored)', 'Remote Delete (as stored)',
               'Server Message ID', 'Record ID')
    return _report(headers, 2, rows, sources)


@artifact_processor
def coverme_hidden_album(context):
    sql = """SELECT CASE WHEN videoFlag THEN videoUrl ELSE imageUrl END, videoFlag, videoTime, receiveTime,
                    aId, albumType, msgId, _id FROM albumdata ORDER BY _id"""
    headers = ('Path (as stored)', 'Video (as stored)', 'Video Time (as stored)', 'Received (as stored)',
               'Album ID', 'Album Type (as stored)', 'Message ID', 'Record ID')
    return _report(headers, 0, *_read(context, 'kexin.db', 'albumdata', sql, _plain))


def _event(row):
    labels = f'{row[1] or ""} {row[2] or ""}'
    if not _ACTIVITY.search(labels) or _ACCESS.search(labels):
        return None
    return (_time(row[0]), *_plain(row[1:]))


@artifact_processor
def coverme_app_events(context):
    sql = """SELECT json_extract(data, '$.time'), json_extract(data, '$.category'), json_extract(data, '$.event'),
                    CASE WHEN json_type(data, '$.index') = 'integer' THEN json_extract(data, '$.index') END,
                    appVersion, id
             FROM dt_event_list
             WHERE json_valid(data) AND json_type(data, '$.event') = 'text'
               AND (json_type(data, '$.category') IS NULL OR json_type(data, '$.category') = 'text')
             ORDER BY id"""
    headers = (('Time', 'datetime'), 'Category', 'Event', 'Index', 'App Version', 'Record ID')
    return _report(headers, 1, *_read(context, 'dt_event.db', 'dt_event_list', sql, _event))
