# pylint: disable=W0718
__artifacts_v2__ = {
    "get_blueskymessages": {
        "name": "Bluesky - Messages",
        "description": "Bluesky direct messages",
        "author": "Alexis Brignoni",
        "creation_date": "2024-11-19",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Times are the record's ISO 8601 text converted to UTC; a value with no Z or offset, or one that does not parse, is blank. None of the 21 images in sample_data holds this app's package; they are checked absences.",
        "paths": ('*/xyz.blueskyweb.app/databases/RKStorage*',
                  '*/xyz.blueskyweb.app/cache/http-cache/*.*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "emu_a15_oss_v7": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hickman_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 166 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "userb2_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
        },
    },
    "get_blueskymessages_actors": {
        "name": "Bluesky - Actors",
        "description": "Bluesky actors (accounts) seen in the http-cache, plus each account object in the RKStorage session accounts list",
        "author": "Alexis Brignoni",
        "creation_date": "2024-11-19",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Times are the record's ISO 8601 text converted to UTC; a value with no Z or offset, or one that does not parse, is blank. RKStorage rows carry the did, handle and email members of each object in "
                 "session.accounts of the BSKY_STORAGE value, as stored, with the other columns "
                 "blank. Identical rows are reported once. Reading more than one account from "
                 "that list was not exercised on a tested image. None of the 21 images in sample_data holds this app's package; they are checked absences.",
        "paths": ('*/xyz.blueskyweb.app/databases/RKStorage*',
                  '*/xyz.blueskyweb.app/cache/http-cache/*.*'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "emu_a15_oss_v7": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hickman_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 166 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "userb2_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
        },
    }
}

import datetime
import json
import sqlite3

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, utf8_in_extended_ascii

_ACTORS_CACHE = {}


def _iso_to_utc(value):
    """Aware UTC datetime for an ISO text with a Z or an offset; None otherwise."""
    if not value:
        return None
    try:
        parsed = datetime.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except (ValueError, TypeError):
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(datetime.timezone.utc)


def _s(value):
    if value is None:
        return ''
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _fix(value):
    if not value:
        return ''
    try:
        return utf8_in_extended_ascii(value)[1]
    except Exception:
        return value


def _load_json(file_found):
    try:
        with open(file_found, 'r', encoding='utf-8') as handle:
            return json.load(handle)
    except (ValueError, OSError, UnicodeDecodeError):
        return None


def _build_actors(files_found):
    cache_key = tuple(sorted(str(f) for f in files_found))
    if cache_key in _ACTORS_CACHE:
        return _ACTORS_CACHE[cache_key]
    actors = []
    seen = set()

    def add(row):
        if row not in seen:
            seen.add(row)
            actors.append(row)

    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('RKStorage'):
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            try:
                cursor.execute("SELECT value FROM catalystLocalStorage WHERE key = 'BSKY_STORAGE'")
                rows = cursor.fetchall()
            except sqlite3.Error:
                rows = []
            db.close()
            for row in rows:
                try:
                    accounts = json.loads(row[0])['session']['accounts']
                except (ValueError, KeyError, TypeError):
                    continue
                if not isinstance(accounts, list):
                    continue
                for account in accounts:
                    if not isinstance(account, dict):
                        continue
                    add((None, account.get('did'), account.get('handle'), '', '', '', '', '',
                         account.get('email')))
            continue

        data = _load_json(file_found)
        if not isinstance(data, dict):
            continue
        for item in data.get('actors') or []:
            add((_iso_to_utc(item.get('createdAt')), item.get('did'), item.get('handle'),
                 _fix(item.get('displayName')), _s(item.get('avatar')), _s(item.get('viewer')),
                 _s(item.get('labels')), '', ''))
        if data.get('did') is not None and len(data) > 1:
            add((_iso_to_utc(data.get('createdAt')), data.get('did'), data.get('handle'),
                 _fix(data.get('displayName')), _s(data.get('avatar')), _s(data.get('viewer')),
                 _s(data.get('labels')), _fix(data.get('description')), ''))

    _ACTORS_CACHE[cache_key] = actors
    return actors


@artifact_processor
def get_blueskymessages_actors(context):
    files_found = context.get_files_found()
    actors = _build_actors(files_found)
    source_path = next((str(f) for f in files_found if not str(f).endswith('RKStorage')), '')
    data_headers = (('Created At', 'datetime'), 'DID', 'Handle', 'Display Name', 'Avatar', 'Viewer', 'Labels',
                    'Description', 'Email')
    return data_headers, actors, source_path


@artifact_processor
def get_blueskymessages(context):
    files_found = context.get_files_found()
    actors = _build_actors(files_found)
    data_list = []
    seen = set()
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('RKStorage'):
            continue
        data = _load_json(file_found)
        if not isinstance(data, dict):
            continue
        source_path = file_found
        for message in data.get('messages') or []:
            try:
                sender_id = message['sender']['did']
            except (KeyError, TypeError):
                continue
            display_name = ''
            handle = ''
            for actor in actors:
                if sender_id == actor[1]:
                    display_name = actor[3]
                    handle = actor[2]
                    break
            row = (_iso_to_utc(message.get('sentAt')), handle, display_name, _fix(message.get('text')),
                   sender_id, message.get('id'))
            if row not in seen:
                seen.add(row)
                data_list.append(row)

    data_headers = (('Timestamp Sent', 'datetime'), 'Handle', 'Display Name', 'Message', 'Sender ID',
                    'Message ID')
    return data_headers, data_list, source_path
