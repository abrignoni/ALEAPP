__artifacts_v2__ = {
    "get_ChessWithFriends": {
        "name": "Chess With Friends",
        "description": "Chat messages of the Chess With Friends database, with the name and email address of the "
                       "users row each message points to",
        "author": "@mastenp, @AlexisBrignoni, Claude",
        "creation_date": "2020-03-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "No image in sample_data holds a file this artifact reads, so no row has been seen; the "
                 "columns are named from the table and column names and the queries are exercised by unit "
                 "tests on made-up files only (admin/test/scripts/test_chess_apps.py). A message whose user_id "
                 "has no users row is reported with User Name and User Email blank. Chat Message Creation is "
                 "created_at as stored. Every Android user's copy is read. Android User is the user in the "
                 "path (0 for data/data) and is blank for a file outside an app data folder.",
        "paths": ('*/com.zynga.chess.googleplay/databases/wf_database.sqlite*', '*/com.zynga.chess.googleplay/db/wf_database.sqlite*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "layout-grid",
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
from scripts.artifacts.ChessComGames import database_rows


@artifact_processor
def get_ChessWithFriends(context):
    data_list, source_path = database_rows(context, 'wf_database.sqlite', '''
        SELECT chat_messages.chat_message_id, users.name, users.email_address, chat_messages.message,
               chat_messages.created_at
        FROM chat_messages
        LEFT JOIN users ON chat_messages.user_id = users.user_id
        ORDER BY chat_messages.created_at DESC
    ''', tuple)

    data_headers = ('Message ID', 'User Name', 'User Email', 'Chat Message', 'Chat Message Creation',
                    'Android User')
    return data_headers, data_list, source_path
