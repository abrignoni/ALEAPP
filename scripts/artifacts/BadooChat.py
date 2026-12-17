__artifacts_v2__ = {
    "get_badoo_chat": {
        "name": "Badoo - Users",
        "description": "Rows from the conversation_info table of the Badoo ChatComDatabase (com.badoo.mobile)",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, @AlexisBrignoni, Codex",
        "creation_date": "2023-05-03",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Dating",
        "notes": "Gender (as stored) is conversation_info.gender without an inferred meaning; NULL and unknown codes are preserved.",
        "sample_data": {
            "anne_a15": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | com.badoo.mobile not in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss2_v3": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v17": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v6": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v9": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | com.badoo.mobile not in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.badoo.mobile not in the file listing, 0 rows",
            "hickman_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "russell_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "sharon_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "sharon_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "userb2_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
        },
        "paths": ('*com.badoo.mobile/databases/ChatComDatabase*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
    },
    "get_badoo_messages": {
        "name": "Badoo - Messages",
        "description": "Badoo chat messages (com.badoo.mobile)",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}",
        "creation_date": "2023-05-03",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Dating",
        "notes": "",
        "sample_data": {
            "anne_a15": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | com.badoo.mobile not in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss2_v3": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v17": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v6": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v9": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | com.badoo.mobile not in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.badoo.mobile not in the file listing, 0 rows",
            "hickman_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "russell_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "sharon_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "sharon_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "userb2_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
        },
        "paths": ('*com.badoo.mobile/databases/ChatComDatabase*',),
        "output_types": "standard",
        "artifact_icon": "message",
    }
}

import datetime
import json
import sqlite3

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, is_sqlite_sidecar

def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _db(files_found):
    for file_found in files_found:
        file_found = str(file_found)
        if 'ChatComDatabase' in file_found and not is_sqlite_sidecar(file_found):
            return file_found
    return ''


def _run(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


def _photo_urls(raw):
    try:
        photos = json.loads(raw)
    except (ValueError, TypeError):
        return ''
    if not isinstance(photos, list):
        return ''
    return '\n'.join(p.get('url', '') for p in photos if isinstance(p, dict))


def _msg_text(ptype, raw):
    try:
        text = json.loads(raw)
    except (ValueError, TypeError):
        return raw if isinstance(raw, str) else ''
    if not isinstance(text, dict):
        return str(text)
    if ptype == 'TEXT':
        return text.get('text', '')
    if ptype == 'QUESTION_GAME':
        msg = text.get('text', '')
        if 'answer_own' in text:
            msg += ';Own Answer:' + str(text['answer_own'])
        if 'answer_other' in text:
            msg += ';Other Answer:' + str(text['answer_other'])
        return msg
    if ptype in ('INSTANT_VIDEO', 'AUDIO', 'IMAGE'):
        return text.get('url', '')
    # unknown type: best-effort (the original left message_text undefined here)
    return text.get('text') or text.get('url') or json.dumps(text, ensure_ascii=False)


@artifact_processor
def get_badoo_chat(context):
    files_found = context.get_files_found()
    source_path = _db(files_found)
    rows = _run(source_path, '''
        SELECT user_id, gender, user_name, user_image_url, age, user_photos, work, education,
               encrypted_user_id
        FROM conversation_info
    ''')
    data_list = []
    for r in rows:
        data_list.append((r[0], r[1], r[2], r[3], r[4], _photo_urls(r[5]),
                          r[6], r[7], r[8]))
    data_headers = ('User ID', 'Gender (as stored)', 'User Name', 'User Image URL', 'Age', 'User Photos',
                    'Work', 'Education', 'Encrypted User ID')
    return data_headers, data_list, source_path


@artifact_processor
def get_badoo_messages(context):
    files_found = context.get_files_found()
    source_path = _db(files_found)
    users = {r[0]: r[1] for r in
             _run(source_path, 'SELECT encrypted_user_id, user_name FROM conversation_info')}
    data_list = []
    for r in _run(source_path,
                  'SELECT sender_id, recipient_id, created_timestamp, payload, payload_type FROM message'):
        partner = users.get(r[0]) or users.get(r[1]) or ''
        data_list.append((_ms_to_utc(r[2]), partner, r[0], r[1], r[4], _msg_text(r[4], r[3])))
    data_headers = (('Timestamp', 'datetime'), 'Conversation With', 'Sender ID', 'Recipient ID',
                    'Type', 'Message')
    return data_headers, data_list, source_path
