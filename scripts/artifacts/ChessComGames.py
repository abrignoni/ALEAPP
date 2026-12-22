__artifacts_v2__ = {
    "get_ChessComGames": {
        "name": "Chess.com Games",
        "description": "Rows of the daily_games table of the Chess.com app database. When the session preferences file stores a pref_username, only rows whose white or black username equals it are reported.",
        "author": "@kibaffo33, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2022-03-27",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "No image in sample_data holds a file this artifact reads, so no row has been seen; the "
                 "columns are named from the table and column names and the queries are exercised by unit "
                 "tests on made-up files only (admin/test/scripts/test_chess_apps.py). Game Start Time and "
                 "Timestamp are the game_start_time and timestamp columns of daily_games, read as Unix seconds "
                 "and shown as UTC. What event each column marks is not established, and the seconds reading "
                 "was not checked on real data. A value that is not a number is shown as stored, and a zero or "
                 "empty one is blank. The username is the one in the same app data folder as the database. "
                 "When that folder has no session preferences file, or it stores no pref_username, every row "
                 "of daily_games is reported and the run log says so. Friend Status is is_opponent_friend "
                 "shown as Friend for 1, User for 0 and ERROR for anything else, null included; the labels are "
                 "this parser's. Rows of one database are in the order of the timestamp column. Every Android "
                 "user's copy is read. Android User is the user in the path (0 for data/data) and is blank for "
                 "a file outside an app data folder.",
        "paths": ('*/com.chess/databases/chess-database*', '*/com.chess/shared_prefs/com.chess.app.session_preferences.xml'),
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

import datetime
import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, logfunc
from scripts.artifacts.storagePathViews import canonical_path, union_view_rows, user_files


INVALID_XML_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
BARE_AMPERSAND = re.compile(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9A-Fa-f]+);)')
DATABASE = 'chess-database'
EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
SESSION = 'com.chess.app.session_preferences.xml'


def xml_strings(file_found):
    """[(name, text)] of a preferences file's strings, recovering from invalid characters and ampersands."""
    try:
        root = ET.parse(file_found).getroot()
    except ET.ParseError:
        with open(file_found, encoding='utf-8', errors='replace') as f:
            xml = BARE_AMPERSAND.sub('&amp;', INVALID_XML_CHARS.sub('', f.read()))
        try:
            root = ET.fromstring(xml)
        except ET.ParseError as ex:
            logfunc(f'Skipping unparseable XML {file_found}: {ex}')
            return []
    except OSError as ex:
        logfunc(f'Skipping unreadable XML {file_found}: {ex.strerror}')
        return []
    return [(item.attrib.get('name'), item.text) for item in root.findall('string')]


def seconds_to_utc(value):
    """Unix seconds as a UTC time; blank when empty or 0, the value as stored when it is not a time."""
    if not value:
        return ''
    try:
        return EPOCH + datetime.timedelta(seconds=int(value))
    except (OverflowError, TypeError, ValueError):
        return value


def app_folder(context, path):
    """The app data folder of a database or preferences file: one per user and per rollback snapshot."""
    return canonical_path(context.get_relative_path(path))[0].rsplit('/', 2)[0]


def database_rows(context, name, query, make_row, parameters=lambda path: ()):
    """(rows, source path) of a query on every Android user's database called name.

    make_row turns a database row into the reported one, to which the user is added. A
    database that cannot be read is logged, and the rows read before the error are kept.
    """
    file_rows = []
    for file_found, user in user_files(context, name, keep_differing_views=True):
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        rows = []
        try:
            for row in db.execute(query, parameters(file_found)):
                rows.append((*make_row(row), user))
        except sqlite3.Error as ex:
            logfunc(f'{context.get_relative_path(file_found)} could not be read in full: {ex}')
        finally:
            db.close()
        file_rows.append((file_found, rows))
    return union_view_rows(context, file_rows), '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def get_ChessComGames(context):
    usernames = {}
    for session_file, _user in user_files(context, SESSION):
        for name, text in xml_strings(session_file):
            if name == 'pref_username' and text:
                usernames[app_folder(context, session_file)] = text

    def parameters(path):
        username = usernames.get(app_folder(context, path))
        if username is None:
            logfunc('Chess.com: no pref_username found in a session preferences file beside '
                    f'{context.get_relative_path(path)}; reporting every row of daily_games')
        return (username, username, username)

    data_list, source_path = database_rows(context, DATABASE, '''
        SELECT game_start_time, timestamp, game_id, white_username, black_username,
               CASE is_opponent_friend WHEN 1 THEN 'Friend' WHEN 0 THEN 'User' ELSE 'ERROR' END,
               result_message
        FROM daily_games
        WHERE ? IS NULL OR white_username = ? OR black_username = ?
        ORDER BY timestamp
    ''', lambda row: (seconds_to_utc(row[0]), seconds_to_utc(row[1]), *row[2:]), parameters)

    data_headers = (('Game Start Time', 'datetime'), ('Timestamp', 'datetime'), 'Game ID', 'White', 'Black',
                    'Friend Status', 'Result', 'Android User')
    return data_headers, data_list, source_path
