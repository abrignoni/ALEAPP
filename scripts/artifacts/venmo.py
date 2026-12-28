__artifacts_v2__ = {
    "venmo_account": {
        "name": "Venmo - Account",
        "description": "Account name and contact details saved in Venmo.xml for each Android user",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "The username, full name, email and phone come from the username, full_name, user_email and "
                 "user_phone_number strings in Venmo.xml. The preferences had all four on pixel3_a11, pixel3_a12 "
                 "and hickman_a13. They do not establish who used the device or which payments involved this account.",
        "paths": ('*/com.venmo/shared_prefs/Venmo.xml',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
        "sample_data": {
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "venmo_payments": {
        "name": "Venmo - Payments",
        "description": "Venmo feed entries with the actor, target, amount, payment status, note and cached reactions",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row comes from marvin_stories in venmo.sqlite. Story Created and Story Updated are "
                 "story_date_created and story_date_updated in UTC. On pixel3_a11 and pixel3_a12, date_created "
                 "in story_blob agreed with Story Created to the second on all five rows. Payment Completed "
                 "comes from date_completed in that same JSON. The reader assumes UTC for times without a zone. "
                 "Actor and Target come from actor and target.user. For action pay on pixel3_a12 the actor was the "
                 "payer. The sample had no charge examples. Amount is stored text without a currency. Likes is the "
                 "length of the story_likes_blob array when all entries are objects. Comments counts records for "
                 "the same story ID in this database. The feed can include other people's payments. See Venmo - "
                 "Account for the name in the app preferences.",
        "paths": ('*/com.venmo/databases/venmo.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "dollar-sign",
        "sample_data": {
            "pixel3_a11": "Android 11 | 3 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "venmo_comments": {
        "name": "Venmo - Comments",
        "description": "Comments on Venmo payment stories (comments table), with author, time and the note of the "
                       "payment commented",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row comes from comments in venmo.sqlite. Created is created_time, stored as text without a "
                 "time zone. The reader assumes UTC. On pixel3_a12, the latest comment time for each of two stories "
                 "matched story_date_updated in UTC to the second. Story ID is comment_story_owner. Payment Note "
                 "comes from story_note or the note in story_blob for that story ID. The author comes from "
                 "comment_user_blob and Mentions is comment_mentions as stored.",
        "paths": ('*/com.venmo/databases/venmo.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 3 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "venmo_people": {
        "name": "Venmo - People",
        "description": "People the Venmo app kept in its table_person: name, username, ids, friend status and "
                       "flags as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row comes from table_person in venmo.sqlite. Identity Type is idenity_type as spelled in "
                 "this table. The table had 19 columns on pixel3_a12. The report omits the local row ID, the "
                 "normalized copy of the name, the empty phone and email lists, the empty user and address book "
                 "IDs and the last access field that held zero on all three samples. A saved entry alone does "
                 "not show that a payment took place.",
        "paths": ('*/com.venmo/databases/venmo.sqlite*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "users",
        "sample_data": {
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "venmo_mparticle_attributes": {
        "name": "Venmo - mParticle User Attributes",
        "description": "User attributes the mParticle SDK in Venmo stored (attributes table of mparticle.db), with "
                       "their created time",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row comes from attributes in mparticle.db. Created is created_time in Unix milliseconds. "
                 "Key, Value and Is List are the fields the analytics library saved. Each of the three samples "
                 "had one mp_id across all four attributes. See Venmo - Account for the app preferences.",
        "paths": ('*/com.venmo/databases/mparticle.db*',),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "pixel3_a11": "Android 11 | 4 rows",
            "pixel3_a12": "Android 12 | 4 rows",
            "hickman_a13": "Android 13 | 4 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
}

import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import user_files
from scripts.ilapfuncs import artifact_processor, logfunc, null_absent_columns, open_sqlite_db_readonly

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_ISO = re.compile(r'(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d):(\d\d)(?:\.(\d+))?Z?')


@artifact_processor
def venmo_account(context):
    data_headers = ('Android User', 'Username', 'Full Name', 'Email', 'Phone')
    keys = ('username', 'full_name', 'user_email', 'user_phone_number')
    data_list, sources = [], []
    for path, user in user_files(context, 'Venmo.xml'):
        try:
            root = ET.parse(path).getroot()
        except (OSError, ET.ParseError, LookupError, ValueError) as ex:
            logfunc(f'Venmo: {context.get_relative_path(path)} not read: {type(ex).__name__}')
            continue
        fields = {field.get('name'): field.text or '' for field in root.findall('string')
                  if field.get('name') in keys}
        row = tuple(fields.get(key, '') for key in keys)
        if any(row):
            data_list.append((user, *row))
            sources.append(path)
    return data_headers, data_list, '\n'.join(sources)


def _blank(value):
    return '' if value is None else value


def _iso(text):
    """Read the observed UTC and zoneless forms. Leave other formats blank."""
    match = _ISO.fullmatch(str(text or ''))
    if not match:
        return ''
    try:
        return datetime(*map(int, match.groups()[:6]), int((match.group(7) or '0')[:6].ljust(6, '0')), timezone.utc)
    except (ValueError, OverflowError):
        return ''


def _ms(value):
    """Unix milliseconds as UTC with the fraction kept; '' when empty, zero or unreadable."""
    try:
        return _EPOCH + timedelta(microseconds=int(value) * 1000) if value else ''
    except (TypeError, ValueError, OverflowError):
        return ''


def _json(value):
    try:
        return json.loads(value)
    except (ValueError, TypeError):
        return None


def _document(value):
    obj = _json(value)
    return obj if isinstance(obj, dict) else {}


def _tables(db):
    return {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def _has(db, table, column):
    return column in {row[1].lower() for row in db.execute(f'PRAGMA table_info("{table}")')}


def _columns(db, table, wanted, prefix=''):
    """The wanted columns for a SELECT (after prefix), NULL for one the table lacks."""
    have = {row[1].lower() for row in db.execute(f'PRAGMA table_info("{table}")')}
    return ', '.join(f'{prefix}{name}' if name in have else 'NULL' for name in wanted)


def _table(context, name, data_headers, query, convert):
    """Rows of each Android user's database called name, the Android User value placed under its header."""
    at = data_headers.index('Android User')
    data_list, sources = [], []
    for file_found, user in user_files(context, name):
        relative = context.get_relative_path(file_found)
        statement = null_absent_columns(file_found, query)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            rows = db.execute(statement).fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Venmo: {relative} not read: {type(ex).__name__}')
            continue
        finally:
            db.close()
        if rows:
            sources.append(file_found)
        for row in rows:
            row = tuple(convert(row))
            data_list.append(row[:at] + (user,) + row[at:])
    return data_headers, data_list, '\n'.join(sources)


def _person(doc):
    """display_name, username and id of a user document (an empty one when absent)."""
    doc = doc if isinstance(doc, dict) else {}
    return _blank(doc.get('display_name')), _blank(doc.get('username')), _blank(doc.get('id'))


_STORIES = """
    SELECT s.story_date_created, s.story_date_updated, s.story_type, s.story_note, s.story_audience,
           s.story_likes_blob, s.story_blob, s.transaction_external_id, s.story_id,
           (SELECT count(*) FROM comments c WHERE c.comment_story_owner = s.story_id)
    FROM marvin_stories s
"""


def _payment(row):
    created, updated, story_type, note, audience, likes, blob, external, story_id, comments = row
    doc = _document(blob)
    target = doc.get('target') if isinstance(doc.get('target'), dict) else {}
    liked = _json(likes)
    valid = isinstance(liked, list) and all(isinstance(u, dict) for u in liked)
    names = ', '.join(str(u.get('username') or u.get('id') or '') for u in liked) if valid else ''
    return (_iso(created), _iso(updated), _iso(doc.get('date_completed')),
            _blank(doc.get('action')), _blank(doc.get('status')), _blank(doc.get('amount')),
            *_person(doc.get('actor')), _blank(target.get('type')), *_person(target.get('user')),
            _blank(note) or _blank(doc.get('note')), _blank(audience), len(liked) if valid else '', names,
            _blank(comments) if story_id is not None else '',
            _blank(story_type), _blank(doc.get('id')) or _blank(external), _blank(story_id))


@artifact_processor
def venmo_payments(context):
    data_headers = (('Story Created', 'datetime'), ('Story Updated', 'datetime'),
                    ('Payment Completed', 'datetime'), 'Android User', 'Action', 'Status', 'Amount', 'Actor',
                    'Actor Username', 'Actor ID', 'Target Type', 'Target', 'Target Username', 'Target ID', 'Note',
                    'Audience', 'Likes', 'Liked By', 'Comments', 'Story Type', 'Payment ID', 'Story ID')
    return _table(context, 'venmo.sqlite', data_headers, _STORIES, _payment)


_COMMENTS = """
    SELECT c.created_time, c.comment_story_owner, s.story_note, s.story_blob,
           c.comment_user_blob, c.comment_message, c.comment_mentions, c.comment_id
    FROM comments c LEFT JOIN marvin_stories s ON s.story_id = c.comment_story_owner
"""


def _comment(row):
    created, story_id, note, blob, author, message, mentions, comment_id = row
    # the note as Venmo - Payments gives it: story_note, else the note of story_blob
    note = _blank(note) or _blank(_document(blob).get('note'))
    return (_iso(created), _blank(story_id), note, *_person(_document(author)), _blank(message),
            _blank(mentions), _blank(comment_id))


@artifact_processor
def venmo_comments(context):
    data_headers = (('Created', 'datetime'), 'Android User', 'Story ID', 'Payment Note', 'Author', 'Author Username',
                    'Author ID', 'Comment', 'Mentions (as stored)', 'Comment ID')
    return _table(context, 'venmo.sqlite', data_headers, _COMMENTS, _comment)


_PEOPLE = """
    SELECT fullname, firstname, lastname, username, external_id, registration_status, friend_status,
           is_top_friend, blocked, idenity_type, is_returned_from_search, picture_url
    FROM table_person
"""


def _plain(row):
    return tuple(_blank(v) for v in row)


@artifact_processor
def venmo_people(context):
    data_headers = ('Android User', 'Full Name', 'First Name', 'Last Name', 'Username', 'External ID',
                    'Registration Status', 'Friend Status', 'Top Friend (as stored)', 'Blocked (as stored)',
                    'Identity Type', 'Returned From Search (as stored)', 'Picture URL')
    return _table(context, 'venmo.sqlite', data_headers, _PEOPLE, _plain)


def _attribute(row):
    return (_ms(row[0]),) + _plain(row[1:])


@artifact_processor
def venmo_mparticle_attributes(context):
    data_headers = (('Created', 'datetime'), 'Android User', 'Key', 'Value', 'Is List (as stored)')
    query = 'SELECT created_time, attribute_key, attribute_value, is_list FROM attributes'
    return _table(context, 'mparticle.db', data_headers, query, _attribute)
