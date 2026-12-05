__artifacts_v2__ = {
    "get_skout_messages": {
        "name": "Skout Messages",
        "description": "Parses Skout messages (timestamp, sender and recipient, message, type, picture, gift and media fields and thread) from the Skout database.",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2021-05-10",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Dating",
        "notes": "Timestamp is the timestamp column read as Unix milliseconds, shown to the whole second; 0 or "
                 "no value is left blank. User and To User are the userName of the skoutUsersTable row whose "
                 "userId is fromUserID and toUserID, blank when there is no such row. Type, Added From, Chat "
                 "Request, Media Source and Message Ordered are as stored; what Message Ordered marks is not "
                 "established. Picture URL, Gift URL and Media Source name media as stored; no media file is "
                 "linked. Android User is the user whose storage holds the database. skoutMessagesTable is "
                 "present and empty on pixel3_a11 and pixel3_a12. Verifying the added columns and the "
                 "conversation view needs an extraction that holds Skout messages, and none is available at "
                 "the moment.",
        "paths": ('*/com.skout.android/databases/skoutDatabase*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "textColumn": "Message",
                "timeColumn": "Timestamp",
                "senderColumn": "User",
            }
        },
    },
    "get_skout_users": {
        "name": "Skout Users",
        "description": "Parses Skout users (last message timestamp, user name, picture URL and user ID) from the Skout database.",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2021-05-10",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Dating",
        "notes": "Last Message Timestamp is lastMessageTimestamp read as Unix milliseconds, shown to the whole "
                 "second; 0 or no value is left blank. Last Message ID is userLastMessageId as stored. Android "
                 "User is the user whose storage holds the database. skoutUsersTable is present and empty on "
                 "pixel3_a11 and pixel3_a12. Verifying the added columns needs an extraction that holds Skout "
                 "users, and none is available at the moment.",
        "paths": ('*/com.skout.android/databases/skoutDatabase*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
        },
    }
}

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, open_sqlite_db_readonly


def _ms_to_utc(value):
    """Unix milliseconds as a UTC time to the whole second; '' for 0 or no value."""
    return convert_unix_ts_to_utc(value // 1000) if value else ''


def _read(context, query):
    """The rows of query on every user's skoutDatabase, each ending with its Android User, and the sources."""
    file_rows, sources = [], []
    for path, user in user_files(context, 'skoutDatabase', keep_differing_views=True):
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        try:
            rows = [tuple(row) + (user,) for row in db.execute(query)]
        finally:
            db.close()
        file_rows.append((path, rows))
        if rows:
            sources.append(path)
    return [(_ms_to_utc(row[0]),) + row[1:] for row in union_view_rows(context, file_rows)], '\n'.join(sources)


@artifact_processor
def get_skout_messages(context):
    data_list, sources = _read(context, '''
        SELECT m.timestamp, f.userName, m.message, m.type, m.pictureUrl, m.giftUrl, m.chatId, m.fromUserID,
            m.toUserID, t.userName, m.mediaSource, m.mediaWidth, m.mediaHeight, m.mediaFileSize, m.addedFrom,
            m.chatRequest, m.messageOrdered, m.messageID
        FROM skoutMessagesTable AS m
            LEFT JOIN skoutUsersTable AS f ON m.fromUserID = f.userId
            LEFT JOIN skoutUsersTable AS t ON m.toUserID = t.userId
        ORDER BY m.chatId, m.timestamp
    ''')
    data_headers = (
        ('Timestamp', 'datetime'),
        'User',
        'Message',
        'Type',
        'Picture URL',
        'Gift URL',
        'Thread ID',
        'From User ID',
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
    )
    return data_headers, data_list, sources
