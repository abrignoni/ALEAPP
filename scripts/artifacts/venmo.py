__artifacts_v2__ = {
    "venmo_payments": {
        "name": "Venmo - Payments",
        "description": "Payment stories of the Venmo feed cache (marvin_stories): payer and payee as stored, "
                       "amount, note, status, audience, likes and comments",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per marvin_stories record of venmo.sqlite; story_blob is a JSON document of the payment. "
                 "Story Created and Story Updated are story_date_created and story_date_updated (ISO, Z suffix). "
                 "A time with an explicit offset (Z or +02:00) is converted to UTC; "
                 "Payment Created and Payment Completed are date_created and date_completed of story_blob, stored "
                 "without a zone: those without one are read as UTC because each equalled story_date_created (Z) to the second "
                 "on 2 of 2 stories of pixel3_a12. Actor and Target are the actor and target.user of the "
                 "document as stored (for action pay the actor is the payer); a charge and a target that is not a "
                 "user (an e-mail or a phone) were not in the data of pixel3_a12: Target Type is kept and the other "
                 "target fields are then empty. Amount is the stored text; no currency is stored in the record. "
                 "Audience is story_audience as stored. Likes and Liked By come from story_likes_blob (Likes empty when it "
                 "is not a JSON array); Comments "
                 "counts the comments rows of the story in this file (empty when comments lacks comment_story_owner, "
                 "marvin_stories lacks story_id or the story has no story_id). On pixel3_a12 Action was pay, Status settled, "
                 "Story Type payment and Target Type user on 2 of 2; story_note equalled the note of the document "
                 "and transaction_external_id its id on 2 of 2 (Payment ID). auth_story_shared and "
                 "story_feed_types_blob are not reported: their meaning is not established. The feed is a cache: a "
                 "story need not involve the account of the device, and which party is the account is not decided "
                 "here. transaction_search_query, the app's transaction searches, was empty on the three public images "
                 "that hold the app and is not reported. Run on the public images (sample_data): pixel3_a11, "
                 "pixel3_a12 and hickman_a13 hold the app.",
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
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per comments record of venmo.sqlite. Created is created_time, a zoneless ISO text with "
                 "microseconds (the column is declared INTEGER): a zoneless value is read as UTC because the latest comment of each "
                 "story equalled its story_date_updated (Z) to the second on 2 of 2 stories of pixel3_a12. "
                 "Story ID is comment_story_owner, which matched a marvin_stories story_id on 3 of 3 comments; "
                 "Payment Note is that story's note, story_note or else the note of its story_blob as in Venmo - Payments (empty when marvin_stories lacks story_note or story_id, or when more than one story holds that story_id). A comments column the table lacks reads as empty. The author comes from comment_user_blob (JSON). Mentions (as "
                 "stored) is comment_mentions, an empty list on 3 of 3, kept because it is where a mention would "
                 "be. Run on the public images (sample_data).",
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
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per table_person record of venmo.sqlite, columns as stored (idenity_type is the column's "
                 "own spelling). On pixel3_a12 the table held 1 row: phones_list and emails_list were empty, "
                 "user_id and address_book_id NULL and last_accessed_timestamp 0, so its unit is not established "
                 "and it is kept as stored. The users named in payments and comments are in those artifacts and are "
                 "not repeated here. Run on the public images (sample_data): 1 row on each of the three that hold the "
                 "app.",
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
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per attributes record of mparticle.db. Created is created_time, Unix milliseconds (13 "
                 "digits), kept to the millisecond: on pixel3_a12 the attributes were written milliseconds "
                 "apart, so the fraction gives their order. Key and Value as stored ($FirstName, $LastName, $Mobile "
                 "and user_identity on pixel3_a12); is_list was 0 on 4 of 4; mParticle ID is mp_id, one value "
                 "on 4 of 4 rows. These are values the app handed to the analytics SDK, not evidence of who used "
                 "the device. Run on the public images (sample_data).",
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
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_ISO = re.compile(r'(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d):(\d\d)(?:\.(\d+))?(?:\s*(Z|[+-]\d\d(?::?(\d\d))?))?')


def _blank(value):
    return '' if value is None else value


def _iso(text):
    """An ISO 8601 date and time as UTC, fractions beyond microseconds cut. An explicit offset (Z, +02:00) is
    converted to UTC; a zoneless value is taken as UTC. '' when the text is not one."""
    match = _ISO.match(str(text or ''))
    if not match:
        return ''
    try:
        found = datetime(*map(int, match.groups()[:6]), int((match.group(7) or '0')[:6].ljust(6, '0')), timezone.utc)
        zone = match.group(8)
        if zone and zone != 'Z':
            offset = timedelta(hours=int(zone[1:3]), minutes=int(match.group(9) or 0))
            found = found - offset if zone[0] == '+' else found + offset
        return found
    except (ValueError, OverflowError):
        return ''


def _ms(value):
    """Unix milliseconds as UTC with the fraction kept; '' when empty, zero or unreadable."""
    try:
        return _EPOCH + timedelta(microseconds=int(value) * 1000) if value else ''
    except (TypeError, ValueError, OverflowError):
        return ''


def _json(value, kind=dict, failed=None):
    """The JSON object (kind=list: array) of a text or UTF-8 blob column; failed (default an empty one) when
    absent, unreadable (also nested too deep) or not that."""
    try:
        found = json.loads(value.decode('utf-8') if isinstance(value, bytes) else value)
    except (ValueError, AttributeError, TypeError, RecursionError):
        found = None
    if isinstance(found, kind):
        return found
    return kind() if failed is None else failed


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
    for file_found in unique_files(context):
        file_found = str(file_found)
        if file_found.replace('\\', '/').rsplit('/', 1)[-1] != name:
            continue
        relative = context.get_relative_path(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            rows = db.execute(query(db) if callable(query) else query).fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Venmo: {relative} not read: {type(ex).__name__}')
            continue
        finally:
            db.close()
        user = android_user(relative)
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


def _stories_query(db):
    tables = _tables(db)
    count = ('CASE WHEN s.story_id IS NULL THEN NULL '  # no story_id: the count is not known, not 0
             'ELSE (SELECT count(*) FROM comments c WHERE c.comment_story_owner = s.story_id) END'
             if 'comments' in tables and 'marvin_stories' in tables
             and _has(db, 'comments', 'comment_story_owner') and _has(db, 'marvin_stories', 'story_id') else 'NULL')
    cols = _columns(db, 'marvin_stories', ('story_date_created', 'story_date_updated', 'story_type', 'story_note',
                                           'story_audience', 'story_likes_blob', 'story_blob',
                                           'transaction_external_id', 'story_id'))
    return f'SELECT {cols}, {count} FROM marvin_stories s'


def _payment(row):
    created, updated, story_type, note, audience, likes, blob, external, story_id, comments = row
    doc = _json(blob)
    target = doc.get('target') if isinstance(doc.get('target'), dict) else {}
    decoded = _json(likes, list, False) if likes else False  # False: no array read, Likes left blank, not 0
    liked = [u for u in decoded or [] if isinstance(u, dict)]
    return (_iso(created), _iso(updated), _iso(doc.get('date_created')), _iso(doc.get('date_completed')),
            _blank(doc.get('action')), _blank(doc.get('status')), _blank(doc.get('amount')),
            *_person(doc.get('actor')), _blank(target.get('type')), *_person(target.get('user')),
            _blank(note) or _blank(doc.get('note')), _blank(audience), '' if decoded is False else len(liked),
            ', '.join(str(u.get('username') or u.get('id') or '') for u in liked), _blank(comments),
            _blank(story_type), _blank(doc.get('id')) or _blank(external), _blank(story_id))


@artifact_processor
def venmo_payments(context):
    data_headers = (('Story Created', 'datetime'), ('Story Updated', 'datetime'), ('Payment Created', 'datetime'),
                    ('Payment Completed', 'datetime'), 'Android User', 'Action', 'Status', 'Amount', 'Actor',
                    'Actor Username', 'Actor ID', 'Target Type', 'Target', 'Target Username', 'Target ID', 'Note',
                    'Audience', 'Likes', 'Liked By', 'Comments', 'Story Type', 'Payment ID', 'Story ID')
    return _table(context, 'venmo.sqlite', data_headers, _stories_query, _payment)


def _comments_query(db):
    stories = ('marvin_stories' in _tables(db) and _has(db, 'marvin_stories', 'story_note')
               and _has(db, 'marvin_stories', 'story_id') and _has(db, 'comments', 'comment_story_owner'))
    note = 's.story_note, s.story_blob' if stories else 'NULL, NULL'
    blob = 'story_blob' if stories and _has(db, 'marvin_stories', 'story_blob') else 'NULL'
    # only a story_id held by one row names a note: a comment is not repeated or given a note of a twin
    join = (f' LEFT JOIN (SELECT story_id, story_note, {blob} AS story_blob FROM marvin_stories GROUP BY story_id '
            'HAVING count(*) = 1) s ON s.story_id = c.comment_story_owner' if stories else '')
    head = _columns(db, 'comments', ('created_time', 'comment_story_owner'), 'c.')
    tail = _columns(db, 'comments', ('comment_user_blob', 'comment_message', 'comment_mentions', 'comment_id'), 'c.')
    return f'SELECT {head}, {note}, {tail} FROM comments c{join}'


def _comment(row):
    created, story_id, note, blob, author, message, mentions, comment_id = row
    # the note as Venmo - Payments gives it: story_note, else the note of story_blob
    note = _blank(note) or _blank(_json(blob).get('note'))
    return (_iso(created), _blank(story_id), note, *_person(_json(author)), _blank(message),
            _blank(mentions), _blank(comment_id))


@artifact_processor
def venmo_comments(context):
    data_headers = (('Created', 'datetime'), 'Android User', 'Story ID', 'Payment Note', 'Author', 'Author Username',
                    'Author ID', 'Comment', 'Mentions (as stored)', 'Comment ID')
    return _table(context, 'venmo.sqlite', data_headers, _comments_query, _comment)


def _people_query(db):
    return 'SELECT ' + _columns(db, 'table_person', (
        'fullname', 'firstname', 'lastname', 'username', 'external_id', 'user_id', 'registration_status',
        'friend_status', 'is_top_friend', 'blocked', 'idenity_type', 'phones_list', 'emails_list', 'address_book_id',
        'is_returned_from_search', 'last_accessed_timestamp', 'picture_url')) + ' FROM table_person'


def _plain(row):
    return tuple(_blank(v) for v in row)


@artifact_processor
def venmo_people(context):
    data_headers = ('Android User', 'Full Name', 'First Name', 'Last Name', 'Username', 'External ID', 'User ID',
                    'Registration Status', 'Friend Status', 'Top Friend (as stored)', 'Blocked (as stored)',
                    'Identity Type', 'Phones (as stored)', 'E-mails (as stored)', 'Address Book ID',
                    'Returned From Search (as stored)', 'Last Accessed (as stored)', 'Picture URL')
    return _table(context, 'venmo.sqlite', data_headers, _people_query, _plain)


def _attributes_query(db):
    return 'SELECT ' + _columns(db, 'attributes', ('created_time', 'attribute_key', 'attribute_value', 'is_list',
                                                   'mp_id')) + ' FROM attributes'


def _attribute(row):
    return (_ms(row[0]),) + _plain(row[1:])


@artifact_processor
def venmo_mparticle_attributes(context):
    data_headers = (('Created', 'datetime'), 'Android User', 'Key', 'Value', 'Is List (as stored)', 'mParticle ID')
    return _table(context, 'mparticle.db', data_headers, _attributes_query, _attribute)
