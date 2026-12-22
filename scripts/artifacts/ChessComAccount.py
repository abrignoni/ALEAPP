__artifacts_v2__ = {
    "get_ChessComAccount": {
        "name": "Chess.com Account",
        "description": "Account values of the Chess.com preferences files: the stored user name or email, password, "
                       "username, email and member since values",
        "author": "@kibaffo33, @AlexisBrignoni, Claude",
        "creation_date": "2022-03-27",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "No image in sample_data holds a file this artifact reads, so no row has been seen; the "
                 "columns are named from the table and column names and the queries are exercised by unit "
                 "tests on made-up files only (admin/test/scripts/test_chess_apps.py). pref_member_since is "
                 "read as Unix seconds and shown as UTC, a unit not checked on real data; a value that is not "
                 "a number is shown as stored, and a zero or empty one is blank. Every Android user's copy is "
                 "read. Android User is the user in the path (0 for data/data) and is blank for a file outside "
                 "an app data folder.",
        "paths": ('*/com.chess/shared_prefs/com.chess.app.login_credentials.xml', '*/com.chess/shared_prefs/com.chess.app.session_preferences.xml'),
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
from scripts.artifacts.ChessComGames import SESSION, seconds_to_utc, xml_strings
from scripts.artifacts.storagePathViews import user_files

FIELDS = (('com.chess.app.login_credentials.xml', ('pref_username_or_email', 'pref_password')),
          (SESSION, ('pref_username', 'pref_email', 'pref_member_since')))


@artifact_processor
def get_ChessComAccount(context):
    data_list = []
    sources = []
    for file_name, names in FIELDS:
        for file_found, user in user_files(context, file_name):
            sources.append(file_found)
            for name, value in xml_strings(file_found):
                if name in names:
                    if name == 'pref_member_since':
                        value = str(seconds_to_utc(value))
                    data_list.append((name, value, user))

    data_headers = ('Key', 'Value', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
