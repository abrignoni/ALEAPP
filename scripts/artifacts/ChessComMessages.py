__artifacts_v2__ = {
    "get_ChessComMessages": {
        "name": "ChessComMessages",
        "description": "Rows of the messages table of the Chess.com app database: created_at read as Unix seconds, conversation ID, sender username and content",
        "author": "@kibaffo33, @AlexisBrignoni, Claude",
        "creation_date": "2022-02-23",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "No image in sample_data holds a file this artifact reads, so no row has been seen; the "
                 "columns are named from the table and column names and the queries are exercised by unit "
                 "tests on made-up files only (admin/test/scripts/test_chess_apps.py). created_at is read as "
                 "Unix seconds and shown as UTC, a unit not checked on real data; a value that is not a number "
                 "is shown as stored, and a zero or empty one is blank. Sent is created_at; that it marks "
                 "sending is not established. Every Android user's copy is read. Android User is the user in "
                 "the path (0 for data/data) and is blank for a file outside an app data folder.",
        "paths": ('*/com.chess/databases/chess-database*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    }
}

from scripts.ilapfuncs import artifact_processor
from scripts.artifacts.ChessComGames import DATABASE, database_rows, seconds_to_utc


@artifact_processor
def get_ChessComMessages(context):
    data_list, source_path = database_rows(context, DATABASE, '''
        SELECT created_at, conversation_id, sender_username, content FROM messages
    ''', lambda row: (seconds_to_utc(row[0]), *row[1:]))

    data_headers = (('Sent', 'datetime'), 'Conversation', 'Sender', 'Message', 'Android User')
    return data_headers, data_list, source_path
