__artifacts_v2__ = {
    "hiyaCallEvents": {
        "name": "Hiya - Call Events",
        "description": (
            "Calls the phone app reported to the Hiya caller ID service (com.hiya.star), "
            "with the name, reputation and category Hiya returned for the caller."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": (
            "Read from the postevent_data table of Hiya.db, which HiyaService 2.13.3 "
            "(versionCode 21303, shipped as a system app on Samsung phones) creates in "
            "HiyaRoomDb_Impl. HiyaService does not make these rows itself: it receives each "
            "one as a PostEventData parcel from the app that calls the service and stores it. 'Event Type' "
            "and 'Direction' are the stored names of its event type (PHONE_CALL, "
            "TEXT_MESSAGE, BLOCK_EVENT) and direction (INCOMING, OUTGOING) enums. On private "
            "samples every row was a PHONE_CALL and matched one row of the phone's own call "
            "log on number, time to the millisecond, duration, direction and missed flag, "
            "so Timestamp is milliseconds since 1970 and Duration (seconds) is in seconds as "
            "in the call log. 'Block Reason' is block_reason as stored; its values are not "
            "mapped. The Hiya columns come from the caller_ids row whose profile_tag equals "
            "the event's profile_tag, a value Hiya's server returns with each lookup; when "
            "the tag is empty or no lookup row holds it they are blank, and when several "
            "rows hold it the one with the latest last_access_time_millis is used. On the "
            "private samples Event Type held PHONE_CALL on every row, Blocked held No and "
            "Block Reason held 0 on every row, In Contacts held No on every row, Country "
            "Hint held one value on every row of a sample, Direction held one value on every "
            "row of one sample, Missed held No on every row of one sample, and Hiya Category "
            "and Hiya Display Name were empty on every row of some samples. Field mapped "
            "from private samples."),
        "paths": ('*/com.hiya.star/databases/Hiya.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
    },
    "hiyaCallerIdLookups": {
        "name": "Hiya - Caller ID Lookups",
        "description": (
            "Caller ID answers the Hiya service (com.hiya.star) stored for numbers it looked "
            "up: the name, reputation, category and location it would show."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": (
            "Read from the caller_ids table of Hiya.db (HiyaService 2.13.3, versionCode "
            "21303). Rows with source_type PROFILE_CACHE are not reported: HiyaService fills "
            "them from a cache file it downloads from Hiya's server (logged as topSpammer), "
            "so they are not lookups for numbers the phone saw. Rows with source_type "
            "EVENT_PROFILE are written from the answer to a lookup for one number. 'Lookup "
            "Number (as stored)' is phone_number, which HiyaService writes from the output "
            "of its phone number normaliser, not from the number as dialled; on private "
            "samples it differed from the event's number in its first three characters, so "
            "it is not given as a phone number and the Call Events artifact joins on "
            "profile_tag instead. 'Stored At' is last_access_time_millis, which the lookup "
            "mapper sets from the device clock when it builds the row; whether a later "
            "reuse updates it was not traced. 'Expires' is entity_expired_time_millis: the "
            "device time plus a lifetime Hiya's server sends, or else 1 day for SPAM and "
            "FRAUD and 7 days for other reputations. HiyaService has queries that delete expired rows and trim EVENT_PROFILE "
            "rows to 2,000, so these rows are recent lookups, not a full history. On the private "
            "samples Source Type held EVENT_PROFILE on every row, Entity Type held UNKNOWN "
            "on every row, Language held one value on every row, and on some samples "
            "Category, Display Name and Attribution were empty on every row and Reputation, "
            "Location and Line Type held one value on every row. Field mapped from private "
            "samples."),
        "paths": ('*/com.hiya.star/databases/Hiya.db*',),
        "output_types": "standard",
        "artifact_icon": "search",
    },
}

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_table_exist_in_db,
                               get_sqlite_db_records, is_sqlite_sidecar, logfunc)

_EVENTS = '''
SELECT p.timestamp, p.direction, p.type, p.phone_number, p.duration, p.is_missed,
       p.is_blocked, p.block_reason, p.is_contact, p.country_hint,
       c.display_name, c.reputation_level, c.display_category_name, c.display_location
FROM postevent_data p
LEFT JOIN caller_ids c ON c._id = (
    SELECT c2._id FROM caller_ids c2
    WHERE p.profile_tag <> '' AND c2.profile_tag = p.profile_tag
    ORDER BY c2.last_access_time_millis DESC, c2._id DESC LIMIT 1)
ORDER BY p.timestamp
'''

_LOOKUPS = '''
SELECT last_access_time_millis, entity_expired_time_millis, display_name, reputation_level,
       display_category_name, entity_type, display_location, display_line_type,
       attribution_name, language_tag, source_type, phone_number
FROM caller_ids
WHERE source_type IS NULL OR source_type <> 'PROFILE_CACHE'
ORDER BY last_access_time_millis
'''


def _stores(context):
    for path in sorted(unique_files(context), key=str):
        name = str(path).replace('\\', '/').rsplit('/', 1)[-1]
        if name == 'Hiya.db' and not is_sqlite_sidecar(path):
            yield path


def _time(value):
    return convert_unix_ts_to_utc(value) if isinstance(value, int) and value > 0 else ''


def _flag(value):
    return {0: 'No', 1: 'Yes'}.get(value, '' if value is None else str(value))


@artifact_processor
def hiyaCallEvents(context):
    data_list, sources = [], []
    for db in _stores(context):
        if not does_table_exist_in_db(db, 'postevent_data'):
            logfunc(f'Hiya: no postevent_data table in {context.get_relative_path(db)}')
            continue
        rows = get_sqlite_db_records(db, _EVENTS)
        sources.append(str(db))
        for row in rows:
            data_list.append((_time(row[0]), row[1], row[2], row[3], row[4], _flag(row[5]),
                              _flag(row[6]), row[7], _flag(row[8]), row[9],
                              row[10] or '', row[11] or '', row[12] or '', row[13] or ''))
    headers = (('Timestamp', 'datetime'), 'Direction', 'Event Type',
               ('Phone Number', 'phonenumber'), ('Duration (seconds)', 'number'), 'Missed',
               'Blocked', 'Block Reason', 'In Contacts', 'Country Hint', 'Hiya Display Name',
               'Hiya Reputation', 'Hiya Category', 'Hiya Location')
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def hiyaCallerIdLookups(context):
    data_list, sources = [], []
    for db in _stores(context):
        if not does_table_exist_in_db(db, 'caller_ids'):
            logfunc(f'Hiya: no caller_ids table in {context.get_relative_path(db)}')
            continue
        rows = get_sqlite_db_records(db, _LOOKUPS)
        sources.append(str(db))
        for row in rows:
            data_list.append((_time(row[0]), _time(row[1])) + tuple(
                '' if v is None else v for v in row[2:]))
    headers = (('Stored At', 'datetime'), ('Expires', 'datetime'), 'Display Name',
               'Reputation', 'Category', 'Entity Type', 'Location', 'Line Type',
               'Attribution', 'Language', 'Source Type', 'Lookup Number (as stored)')
    return headers, data_list, '\n'.join(sources)
