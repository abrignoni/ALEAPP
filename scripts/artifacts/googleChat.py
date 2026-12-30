# pylint: disable=W0718
__artifacts_v2__ = {
    "get_googleChat": {
        "name": "Google Chat - Messages",
        "description": "Rows of topic_messages in dynamite.db joined to Groups and users; a message whose group or creator is not in those tables is not reported. Messages and earlier message text another state in the write-ahead log holds and the current state does not are reported too. Direction is derived, not stored: Outgoing when the creator id equals the user id of the account e-mail named in the database path, Incoming otherwise, and blank when that account cannot be resolved.",
        "author": "Josh Hickman & Alexis Brignoni",
        "creation_date": "2021-02-05",
        "last_update_date": "2026-12-24",
        "requirements": "blackboxprotobuf",
        "category": "Messaging",
        "notes": "Record Origin. Live rows come from a normal read of the query. A message is the unique index of topic_messages on (group_id, topic_id, id), not row_id: on hickman_a13 12 of 39 messages held a different row_id in different states. A Recovered row is a message another state in the database's write-ahead log holds and the current topic_messages table does not. An Earlier version row is a non-empty text_body another state held for a message whose current text_body differs, one row per distinct text. A row whose message and text the current state still holds is not reported again. The whole query is run in each state, so a Recovered or Earlier version row's sender and conversation come from the same state as its text. Recovery Method and Recovery Location are filled in only on those rows. Why a message is absent or its text changed is not established here. States are read by scripts/sqlite_wal.py: each readable earlier committed state of the log's current generation (state n is the database after the first n committed transactions, and state 0 the database file without its log; states the reader cannot rebuild exactly are skipped and counted in the run log), the previous generation's left-over frames where its checks pass, and frames after the last commit where SQLite's quick_check passes. Each row is reported as the newest committed state holding it stored it, else the previous generation's newest left-over commit, else the frames after the last commit. Recovery Location names the committed states the row was read in, with their first and last numbers, and the previous log generation with the first and last numbers of its left-over commits; for a row read only after the last commit it names the log's frames after the last commit. Recovery Method is WAL committed states, or WAL uncommitted frames for a row read only after the last commit. On pixel7a_a14 the reader read 4 of the previous generation's 17 left-over commits and no row came from them. No row on the tested images or in the unit test went through the previous-generation or uncommitted-frame wording of Recovery Method and Recovery Location. "
                 "On the tested images no Recovered or Earlier version row was returned, so Record "
                 "Origin held Live on every row and Recovery Method and Recovery Location were empty "
                 "on every row. The Recovered and Earlier version paths are exercised by a unit test "
                 "(admin/test/scripts/test_wal_recovery_paths.py) and by the same code in iLEAPP's Google Chat artifact, not by these images. "
                 "Source File names the dynamite.db a row came from. The Gmail "
                 "(com.google.android.gm) and Google Chat (com.google.android.apps.dynamite) "
                 "packages can each hold a store for one account. The located-at line names "
                 "every dynamite.db the artifact opened, including one that gave no rows. "
                 "On hickman_a13, pixel7a_a14 and samsunga53_a14 both packages' stores are "
                 "listed and every row came from the Google Chat package's store.",
        "paths": ('*/com.google.android.gm/databases/user_accounts/*/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/user_accounts/*/dynamite.db*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gm vc 65800239 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.dynamite vc 5349480, com.google.android.gm vc 64361093 | 37 rows",
            "hickman_a13": "Android 13 | 39 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.dynamite vc 6281014, com.google.android.gm vc 65429598 | 18 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gm vc 65465122 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gm vc 63927733 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Group ID",
                "conversationLabelColumn": "Group Name",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Sender"
            }
        },
    },
    "get_googleChat_reactions": {
        "name": "Google Chat - Reactions",
        "description": "Reactions to Google Chat messages from the topic_messages table of "
                       "dynamite.db, with the time stored for each emoji",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "blackboxprotobuf",
        "category": "Messaging",
        "notes": "Which emoji is stored on which message, the time stored with it, and the "
                 "user ID stored beside it when there is one. One row is one emoji on one "
                 "message, as the reactions column of topic_messages holds it. Reaction, "
                 "Count, Current User Participated and Reaction Timestamp are read from fields "
                 "1 to 4 of each stored entry. They are named after the Reaction message "
                 "(emoji, count, current_user_participated, create_timestamp) in the "
                 "reverse-engineered googlechat.proto of the purple-googlechat project "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L1023-L1028), "
                 "which is not a definition published by Google. That the database stores that "
                 "message is taken from the matching layout. Reaction Timestamp is read as "
                 "Unix microseconds; the proto does not name its unit, and on every tested row "
                 "it falls 39 to 539 seconds after Message Timestamp, which reads create_time "
                 "as Unix microseconds as the purple-googlechat client does "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat_events.c#L639). "
                 "Where Count is above 1, which of the reactions it dates is not established. "
                 "Reaction User ID is the user ID stored beside the Reaction. That position is "
                 "not in the cited proto; it was read from the data. iphone11_ios17 and "
                 "pixel7a_a14 hold the same reaction with the same time: the ID beside it on "
                 "the first is the pixel7a_a14 account's, and on pixel7a_a14 Current User "
                 "Participated is Yes. On the tested images all 5 stored IDs fit that flag: "
                 "the account's own ID where it is Yes, another user's where it is not. That "
                 "the ID is the person who reacted is not sourced. The ID is often not stored, "
                 "so a blank does not mean that nobody is known to have reacted. Reaction User "
                 "is that ID's name in the users table. A blank Current User Participated "
                 "means the field is not stored. For a custom emoji Reaction is the field the "
                 "same proto names shortcode (lines 163 to 183); none was seen on the tested "
                 "images, so that path ran only in the unit test. No tested message held more "
                 "than one emoji. Rows held only by the write-ahead log's earlier states are "
                 "not read here. Account is the name of the folder holding the database; for a "
                 "database directly under databases it holds the word databases. Count held 1 "
                 "on every row of the tested images. App is the package of the app whose store "
                 "the row is from: Gmail (com.google.android.gm) and Google Chat "
                 "(com.google.android.apps.dynamite) can each hold a store for one account. "
                 "App held com.google.android.apps.dynamite on every row of the tested images, "
                 "though three of them hold both stores for one account.",
        "paths": ('*/com.google.android.gm/databases/user_accounts/*/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/user_accounts/*/dynamite.db*'),
        "output_types": "standard",
        "artifact_icon": "smile",
        "sample_data": {
            "hickman_a13": "Android 13 | 2 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.dynamite vc 5349480, com.google.android.gm vc 64361093 | 2 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.dynamite vc 6281014, com.google.android.gm vc 65429598 | 1 row",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 0 rows",
        },
    },
    "get_googleChat_groups": {
        "name": "Google Chat - Groups",
        "description": "Rows of the Groups table in dynamite.db with the creator's name from the users table. A group whose creator is not in users is not reported.",
        "author": "Josh Hickman & Alexis Brignoni",
        "creation_date": "2021-02-05",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/com.google.android.gm/databases/user_accounts/*/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/user_accounts/*/dynamite.db*'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gm vc 65800239 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.dynamite vc 5349480, com.google.android.gm vc 64361093 | 2 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.dynamite vc 6281014, com.google.android.gm vc 65429598 | 1 row",
            "samsungs20_a13": "Android 13 | com.google.android.gm vc 65465122 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gm vc 63927733 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 0 rows",
        },
    },
    "get_googleChat_drafts": {
        "name": "Google Chat - Drafts",
        "description": "Google Chat draft messages (dynamite.db)",
        "author": "Josh Hickman & Alexis Brignoni",
        "creation_date": "2021-02-05",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/com.google.android.gm/databases/user_accounts/*/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/user_accounts/*/dynamite.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "edit",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gm vc 65800239 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.dynamite vc 5349480, com.google.android.gm vc 64361093 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.dynamite vc 6281014, com.google.android.gm vc 65429598 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gm vc 65465122 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gm vc 63927733 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 0 rows",
        },
    },
    "get_googleChat_users": {
        "name": "Google Chat - Users",
        "description": "Google Chat users (dynamite.db)",
        "author": "Josh Hickman & Alexis Brignoni",
        "creation_date": "2021-02-05",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/com.google.android.gm/databases/user_accounts/*/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/dynamite.db*',
                  '*/com.google.android.apps.dynamite/databases/user_accounts/*/dynamite.db*'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gm vc 65800239 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.dynamite vc 5349480, com.google.android.gm vc 64361093 | 12 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.dynamite vc 6281014, com.google.android.gm vc 65429598 | 2 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gm vc 65465122 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gm vc 63927733 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 0 rows",
        },
    }
}

import datetime
import os
import re
import sqlite3
import struct

from google.protobuf.message import DecodeError

from scripts import blackboxprotobuf
from scripts.ilapfuncs import decode_protobuf
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.context import Context
from scripts.artifacts.storagePathViews import unique_files
from scripts.sqlite_wal import (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED,
                                rows_not_in_current)

_DECODE_ERRORS = (DecodeError, KeyError, ValueError, TypeError, IndexError, AttributeError,
                  struct.error)

# Both apps keep a Chat store, and one phone can hold the same account in each.
_APPS = ('com.google.android.gm', 'com.google.android.apps.dynamite')

# The reactions column: field 1 repeats, one entry per emoji. In an entry, field 1 is the
# Reaction message of googlechat.proto (see the notes) and field 2 a message whose field 1 is
# a user ID. Naming the types stops the decoder guessing them value by value.
_REACTIONS_TYPE = {'1': {'type': 'message', 'name': '', 'message_typedef': {
    '1': {'type': 'message', 'name': '', 'message_typedef': {
        '1': {'type': 'message', 'name': '', 'message_typedef': {
            '1': {'type': 'bytes', 'name': ''},
            '2': {'type': 'message', 'name': '', 'message_typedef': {
                '3': {'type': 'bytes', 'name': ''}}}}},
        '2': {'type': 'int', 'name': ''},
        '3': {'type': 'int', 'name': ''},
        '4': {'type': 'int', 'name': ''}}},
    '2': {'type': 'message', 'name': '', 'message_typedef': {
        '1': {'type': 'bytes', 'name': ''}}}}}}


def _as_list(value):
    """A decoded field as a list: the decoder returns a list only when the field repeats."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _reactions(blob):
    """[(emoji, count, current user participated, Unix microseconds, [user IDs])] in stored order.

    A field that is not stored comes back as None. Raises one of _DECODE_ERRORS when the value
    is not the message described above.
    """
    if not blob or blob[:3] == b'\xfe\xff\x00':
        return []
    decoded, _types = blackboxprotobuf.decode_message(blob, _REACTIONS_TYPE)
    found = []
    for entry in _as_list(decoded.get('1')):
        reaction = entry.get('1', {})
        emoji = reaction.get('1', {})
        text = emoji.get('1') or emoji.get('2', {}).get('3') or b''
        found.append((text.decode('utf-8', 'replace'), reaction.get('2'), reaction.get('3'),
                      reaction.get('4'),
                      [user['1'].decode('utf-8', 'replace') for user in _as_list(entry.get('2'))
                       if user.get('1')]))
    return found



def _us_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _d(value):
    return value.decode('utf-8', 'replace') if isinstance(value, bytes) else value


def _dbs(files_found):
    return [str(f) for f in files_found if os.path.basename(str(f)) == 'dynamite.db']


def _run(source_path, sql):
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


def _parse_annotation(blob):
    '''Returns (meeting_code, meeting_url, meeting_sender, meeting_pic, filename, filetype, width, height).'''
    blank = ('',) * 8
    if not blob:
        return blank
    try:
        values = decode_protobuf(blob)
    except Exception:
        return blank
    try:  # image attachment
        v = values[0]['1']['10']
        return ('', '', '', '', _d(v.get('3')), _d(v.get('4')), v['5']['1'], v['5']['2'])
    except (KeyError, TypeError, AttributeError, IndexError):
        pass
    try:  # meeting (plain)
        v = values[0]['1']['12']['1']
        return (_d(v['3']), _d(v['2']), '', '', '', '', '', '')
    except (KeyError, TypeError, AttributeError, IndexError):
        pass
    try:  # meeting with sender name
        v = values[0]['1'][0]['12']['1']
        return (_d(v['3']), _d(v['6']['16']['1']), _d(v['6']['16']['2']), '', '', '', '', '')
    except (KeyError, TypeError, AttributeError, IndexError):
        pass
    try:  # meeting (sender variant)
        v = values[0]['1'][0]['12']['1']
        return (_d(v['3']), _d(v['2']), '', '', '', '', '', '')
    except (KeyError, TypeError, AttributeError, IndexError):
        pass
    return blank



# topic_messages is unique on (group_id, topic_id, id) (its IDXU_ index); row_id is not the
# message, because a rewritten row takes a new row_id. The message query ends with those three.
_KEY = slice(-3, None)
_WAL_KINDS = (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED)
_ORIGIN_LIVE = 'Live'
_ORIGIN_RECOVERED = 'Recovered'
_ORIGIN_EARLIER = 'Earlier version'
_METHOD_WAL_STATES = 'WAL committed states'
_METHOD_WAL_UNCOMMITTED = 'WAL uncommitted frames'


def _recovery_location(name, spans):
    """(method, location) for a row read in the states spans names."""
    parts = []
    committed, earlier = spans['committed'], spans['earlier']
    if committed:
        first, last = committed
        if last == 0:
            parts.append(f'{name} without its log, state 0')
        elif first == 0:
            parts.append(f'{name} and {name}-wal, committed states 0 to {last}')
        else:
            states = f'state {first}' if first == last else f'states {first} to {last}'
            parts.append(f'{name}-wal, committed {states}')
    if earlier:
        first, last = earlier
        commits = f'commit {first}' if first == last else f'commits {first} to {last}'
        parts.append(f'{name}-wal, previous log generation, left-over {commits}')
    if not parts:
        return _METHOD_WAL_UNCOMMITTED, f'{name}-wal, frames after the last commit'
    return _METHOD_WAL_STATES, '; '.join(parts)


def _current_texts(db_file):
    """{(group_id, topic_id, id): text_body} for every row topic_messages holds now."""
    db = open_sqlite_db_readonly(db_file)
    try:
        return {tuple(row[:3]): row[3] for row in db.execute(
            'SELECT group_id, topic_id, id, text_body FROM topic_messages')}
    except sqlite3.Error:
        return {}
    finally:
        db.close()


def _rows_in_log(db_file, query, text_index, live_texts):
    """Rows of query that another state in the write-ahead log holds, read through
    scripts/sqlite_wal.py with each state's own joins: a message whose key the current state
    does not hold (Recovered), and a non-empty text of a message whose current text differs
    (Earlier version).

    live_texts maps each key topic_messages holds now to its current text, read from the table
    itself rather than the joined query, whose joins can drop a current row. Returns
    [(row, origin, method, location)], one per Recovered key and one per distinct earlier text,
    each as the newest state holding it stored it (a committed state before the previous log
    generation before the frames after the last commit).
    """
    try:
        _columns, found, wal = rows_not_in_current(str(db_file), query, include=_WAL_KINDS)
    except (sqlite3.Error, OSError) as ex:
        logfunc(f'Google Chat: write-ahead log not read: {ex}')
        return []
    if wal.log:
        logfunc(f'Google Chat: {wal.summary()}')
    entries = {}
    for item in found:
        key = tuple(item.values[_KEY])
        text = item.values[text_index]
        if key in live_texts:
            if not text or text == live_texts[key]:
                continue
            slot, origin = (key, text), _ORIGIN_EARLIER
        else:
            slot, origin = (key,), _ORIGIN_RECOVERED
        rank = ((2, item.last_state) if item.first_state is not None else
                (1, item.earlier_generation[1]) if item.earlier_generation else (0, 0))
        entry = entries.setdefault(slot, {'row': item.values, 'origin': origin, 'rank': rank,
                                          'committed': None, 'earlier': None})
        if rank > entry['rank']:
            entry['row'], entry['rank'] = item.values, rank
        for part, span in (('committed', (item.first_state, item.last_state)
                            if item.first_state is not None else None),
                           ('earlier', item.earlier_generation)):
            if span:
                old = entry[part]
                entry[part] = span if old is None else (min(old[0], span[0]), max(old[1], span[1]))
    name = os.path.basename(str(db_file))
    return [(entry['row'], entry['origin'], *_recovery_location(name, entry))
            for entry in entries.values()]


@artifact_processor
def get_googleChat(context):
    files_found = unique_files(context)
    data_list = []
    sources = _dbs(files_found)
    for source_path in sources:
        query = '''
            SELECT topic_messages.create_time, Groups.name, users.name, topic_messages.text_body,
                   topic_messages.annotation, topic_messages.group_id, topic_messages.creator_id,
                   topic_messages.group_id, topic_messages.topic_id, topic_messages.id
            FROM topic_messages
            JOIN Groups on Groups.group_id=topic_messages.group_id
            JOIN users ON users.user_id=topic_messages.creator_id
            ORDER BY topic_messages.create_time ASC
        '''
        live = _run(source_path, query)
        rows = [(row, _ORIGIN_LIVE, '', '') for row in live]
        rows.extend(_rows_in_log(source_path, query, 3, _current_texts(source_path)))
        # the account email is in the db path (user_accounts/<email>/dynamite.db);
        # resolve it to the gaia id via the users table of the same db
        owner_id = ''
        email_match = re.search(r'user_accounts/([^/]+)/dynamite\.db', source_path.replace('\\', '/'))
        if email_match:
            email_sql = email_match.group(1).replace("'", "''")
            owner_rows = _run(source_path, f"SELECT user_id FROM users WHERE email = '{email_sql}'")
            if owner_rows:
                owner_id = str(owner_rows[0][0])
        for r, origin, method, location in rows:
            ann = _parse_annotation(r[4])
            if owner_id and r[6] is not None:
                direction = 'Outgoing' if str(r[6]) == owner_id else 'Incoming'
            else:
                direction = ''
            data_list.append((_us_to_utc(r[0]), direction, r[2], r[1], r[3], origin) + ann
                             + (Context.get_relative_path(source_path), r[5], method, location))

    data_headers = (('Message Timestamp', 'datetime'), 'Direction', 'Sender', 'Group Name', 'Message',
                    'Record Origin', 'Meeting Code', 'Meeting URL', 'Meeting Sender',
                    'Meeting Sender Profile Pic URL', 'Filename', 'File Type', 'Width', 'Height',
                    'Source File', 'Group ID', 'Recovery Method', 'Recovery Location')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_googleChat_groups(context):
    files_found = unique_files(context)
    data_list = []
    sources = _dbs(files_found)
    for source_path in sources:
        rows = _run(source_path, '''
            SELECT Groups.create_time, Groups.name, users.name, Groups.last_view_time
            FROM Groups
            JOIN users ON users.user_id=Groups.creator_id
            ORDER BY Groups.create_time ASC
        ''')
        for r in rows:
            data_list.append((_us_to_utc(r[0]), r[1], r[2], _us_to_utc(r[3]), Context.get_relative_path(source_path)))

    data_headers = (('Group Created Time', 'datetime'), 'Group Name', 'Group Creator',
                    ('Group Last Viewed', 'datetime'), 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_googleChat_drafts(context):
    files_found = unique_files(context)
    data_list = []
    sources = _dbs(files_found)
    for source_path in sources:
        rows = _run(source_path, '''
            SELECT drafts.group_id, drafts.topic_id, drafts.text, Groups.name, drafts.group_type
            FROM drafts
            LEFT JOIN Groups on drafts.group_id = Groups.group_id
        ''')
        for r in rows:
            data_list.append((r[0], r[1], r[2], r[3], r[4], Context.get_relative_path(source_path)))

    data_headers = ('Group ID', 'Topic ID', 'Message', 'Group Name', 'Group Type', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_googleChat_users(context):
    files_found = unique_files(context)
    data_list = []
    sources = _dbs(files_found)
    for source_path in sources:
        rows = _run(source_path, '''
            SELECT last_updated_time_micros, user_id, name, email, avatar_url, dasher_customer_id
            FROM users
        ''')
        for r in rows:
            data_list.append((_us_to_utc(r[0]), r[1], r[2], r[3], r[4], r[5], Context.get_relative_path(source_path)))

    data_headers = (('Last Updated Time', 'datetime'), 'User ID', 'Name', 'Email', 'Avatar URL',
                    'Dasher Customer ID', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_googleChat_reactions(context):
    data_headers = (
        ('Reaction Timestamp', 'datetime'),
        ('Message Timestamp', 'datetime'),
        'Reaction',
        'Reaction User',
        'Reaction User ID',
        'Current User Participated',
        'Count',
        'Message Author',
        'Message',
        'Conversation Name',
        'Group ID',
        'Message ID',
        'Account',
        'App',
    )
    data_list = []
    sources = []

    for db_file in _dbs(unique_files(context)):
        db = open_sqlite_db_readonly(db_file)
        if db is None:
            continue
        try:
            records = db.execute('''
        SELECT topic_messages.reactions, topic_messages.create_time, creator.name,
               topic_messages.text_body, Groups.name, topic_messages.group_id,
               topic_messages.id
        FROM topic_messages
        LEFT JOIN Groups ON Groups.group_id = topic_messages.group_id
        LEFT JOIN users AS creator ON creator.user_id = topic_messages.creator_id
        ORDER BY topic_messages.create_time
        ''').fetchall()
            names = dict(db.execute('SELECT user_id, name FROM users'))
        except sqlite3.Error as ex:
            logfunc(f'Google Chat: reactions not read from {context.get_relative_path(db_file)}: {ex}')
            continue
        finally:
            db.close()
        sources.append(db_file)
        account = os.path.basename(os.path.dirname(db_file))
        parts = context.get_relative_path(db_file).replace('\\', '/').split('/')
        app = next((part for part in parts if part in _APPS), '')
        for blob, sent, author, text, group_name, group_id, message_id in records:
            try:
                found = _reactions(blob)
            except _DECODE_ERRORS as ex:
                logfunc(f'Google Chat: could not decode reactions for message {message_id}: {ex}')
                continue
            for emoji, count, participated, reacted, users in found:
                data_list.append((
                    _us_to_utc(reacted),
                    _us_to_utc(sent),
                    emoji,
                    ', '.join(names.get(user) or '' for user in users),
                    ', '.join(users),
                    '' if participated is None else 'Yes' if participated else 'No',
                    '' if count is None else count,
                    author,
                    text,
                    group_name,
                    group_id,
                    message_id,
                    account,
                    app,
                ))

    return data_headers, data_list, '\n'.join(sources)
