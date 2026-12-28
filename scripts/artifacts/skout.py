__artifacts_v2__ = {
    "get_skout_messages": {
        "name": "Skout Messages",
        "description": "Parses Skout messages (timestamp, sender and recipient, message, type, picture, gift and media fields and thread) from the Skout database.",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2021-05-10",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Dating",
        "notes": "Timestamp is the timestamp column read as Unix milliseconds, kept to the millisecond; 0 or "
                 "no value is left blank. Conversation Key joins Android User and Thread ID, so the conversation "
                 "view keeps one chatId of two Android users apart, and the view names each sender by From "
                 "User ID when present. User and To User are the userName of the skoutUsersTable row whose "
                 "userId is fromUserID and toUserID, blank when there is no such row. Type, Added From, Chat "
                 "Request, Media Source and Message Ordered are as stored; what Message Ordered marks is not "
                 "established. Picture URL, Gift URL and Media Source name media as stored; no media file is "
                 "linked. Android User is the user whose storage holds the database. A column an older "
                 "database lacks is left blank, and a database that cannot be read is logged and skipped. "
                 "skoutMessagesTable is present and empty on pixel3_a11 and pixel3_a12, so the added columns "
                 "are read from the schema only; verifying them and the conversation view needs an extraction "
                 "that holds Skout messages, and none is available at the moment. pixel3_a11 also holds "
                 "databases/com.im_9.0.1.db in the same folder; its tables (config_db, unified, im_placement, "
                 "as_placement, telemetry, asset, click, crash) hold configuration, placement, click and telemetry "
                 "records and no message table, so it is not read.",
        "paths": ('*/com.skout.android/databases/skoutDatabase*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "textColumn": "Message",
                "timeColumn": "Timestamp",
                "senderColumn": "From User ID",
            }
        },
    },
    "get_skout_users": {
        "name": "Skout Users",
        "description": "Parses Skout users (last message timestamp, user name, picture URL and user ID) from the Skout database.",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2021-05-10",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Dating",
        "notes": "Last Message Timestamp is lastMessageTimestamp read as Unix milliseconds, kept to the millisecond; "
                 "0 or no value is left blank. Last Message ID is userLastMessageId as stored. Android "
                 "User is the user whose storage holds the database. A column an older database lacks is left "
                 "blank, and a database that cannot be read is logged and skipped. skoutUsersTable is present "
                 "and empty on pixel3_a11 and pixel3_a12, so the added columns are read from the schema only; "
                 "verifying them needs an extraction that holds Skout users, and none is available at the "
                 "moment.",
        "paths": ('*/com.skout.android/databases/skoutDatabase*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
        },
    }
}

import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, logfunc, null_absent_columns, open_sqlite_db_readonly

_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _ms_to_utc(value):
    """Unix milliseconds as a UTC time to the millisecond; '' for 0, a negative value or no value."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _read(context, query):
    """The rows of query on every user's skoutDatabase, with the Android user and relative source path.
    A column an older database lacks is read as NULL; a copy that cannot be read is logged and skipped."""
    file_rows, sources = [], []
    for path, user in user_files(context, 'skoutDatabase', keep_differing_views=True):
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        try:
            relative = context.get_relative_path(str(path))
            rows = [(relative,) + tuple(row) + (user,) for row in db.execute(null_absent_columns(path, query))]
        except sqlite3.DatabaseError as ex:
            logfunc(f'Skout: could not read {path}: {ex}')
            continue
        finally:
            db.close()
        file_rows.append((path, rows))
        sources.append(path)
    # Keep the contributing path without counting the same row again under another storage view.
    merged = union_view_rows(context, file_rows, ignore=(0,))
    return [(_ms_to_utc(row[1]),) + row[2:] + (row[0],) for row in merged], '\n'.join(sources)


@artifact_processor
def get_skout_messages(context):
    rows, sources = _read(context, '''
        SELECT m.timestamp, f.userName, m.message, m.type, m.pictureUrl, m.giftUrl, m.chatId, m.fromUserID,
            m.toUserID, t.userName, m.mediaSource, m.mediaWidth, m.mediaHeight, m.mediaFileSize, m.addedFrom,
            m.chatRequest, m.messageOrdered, m.messageID
        FROM skoutMessagesTable AS m
            LEFT JOIN skoutUsersTable AS f ON m.fromUserID = f.userId
            LEFT JOIN skoutUsersTable AS t ON m.toUserID = t.userId
        ORDER BY m.chatId, m.timestamp
    ''')
    data_list = [(row[0], row[7], row[2], row[1]) + row[3:7] + (f'{row[-2]}:{row[6]}',) + row[8:] for row in rows]
    data_headers = (
        ('Timestamp', 'datetime'),
        'From User ID',
        'Message',
        'User',
        'Type',
        'Picture URL',
        'Gift URL',
        'Thread ID',
        'Conversation Key',
        'To User ID',
        'To User',
        'Media Source',
        'Media Width',
        'Media Height',
        'Media File Size',
        'Added From',
        'Chat Request',
        'Message Ordered',
        'Message ID',
        'Android User',
        'Source File',
    )
    return data_headers, data_list, sources


@artifact_processor
def get_skout_users(context):
    data_list, sources = _read(context, '''
        SELECT lastMessageTimestamp, userName, picUrl, userId, userLastMessageId
        FROM skoutUsersTable
        ORDER BY lastMessageTimestamp
    ''')
    data_headers = (
        ('Last Message Timestamp', 'datetime'),
        'User',
        'Picture URL',
        'User ID',
        'Last Message ID',
        'Android User',
        'Source File',
    )
    return data_headers, data_list, sources
