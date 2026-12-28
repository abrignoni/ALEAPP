__artifacts_v2__ = {
    "hiyaCallEvents": {
        "name": "Hiya - Last Call Event per Number",
        "description": (
            "The last phone event per number that an app on the phone reported to the Hiya "
            "caller ID service (com.hiya.star), with the name, reputation, category and "
            "location from the stored Hiya caller ID row that carries the same profile tag."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": (
            "Read from the postevent_data table of Hiya.db. HiyaService 2.13.3 (versionCode "
            "21303, a system app on the Samsung samples) creates it in HiyaRoomDb_Impl. Two of "
            "the three samples carried a different HiyaService build that was not read; their "
            "databases have the same tables. HiyaService does not make these rows itself: it "
            "receives each one as a PostEventData parcel from the app that calls the service "
            "and stores it. It keeps one row per phone number: the table has a unique index on "
            "phone_number and a new event for a number replaces the stored one. On the samples "
            "each row was the latest call-log call for its number, and the call log held calls "
            "with no row here, so this is not a call list. 'Event Type' and 'Direction' are the "
            "stored names of its event type (PHONE_CALL, TEXT_MESSAGE, BLOCK_EVENT) and "
            "direction (INCOMING, OUTGOING) enums; this build refuses BLOCK_EVENT on the call "
            "that fills the table. On private samples every row was a PHONE_CALL and matched "
            "one row of the phone's own call log on number, time to the millisecond, duration "
            "and call type (missed calls as Missed, rejected calls as incoming and not missed), "
            "so Timestamp is milliseconds since 1970 and Duration (seconds) is in seconds as in "
            "the call log. The report shows the time to the second. 'Block Reason' is "
            "block_reason as stored; its values are not mapped. The Hiya columns come from the "
            "EVENT_PROFILE caller_ids row whose profile_tag equals the event's profile_tag. "
            "Hiya's server returns the tag with each answer, and the calling app sends it back "
            "with the event. When the tag is empty or no such row holds it they are blank, and "
            "when several rows hold it the one with the latest last_access_time_millis is "
            "used. On the samples every matched row was for a number with the same last digits "
            "as the event. On the private samples Event Type held PHONE_CALL on every row, "
            "Blocked held No and Block Reason held 0 on every row, In Contacts held No on every "
            "row, Country Hint held one value on every row of a sample, Direction held one "
            "value on every row of one sample, Missed held No on every row of one sample, Hiya "
            "Category was empty on every row of two samples and Hiya Display Name on every row "
            "of one. Blocked, Block Reason and In Contacts are kept because they say whether "
            "the call was blocked and whether the caller was a saved contact, which a uniform "
            "sample does not settle. Android User is the user whose storage holds the "
            "database (0 for data/data); every copy of the database is read, and a row that "
            "two storage views of one user's database share is shown once. On the samples "
            "Android User held 0 on every row. Other stores in "
            "the app folder (Elixir.db, the Google transport events "
            "database, the WorkManager database, shared_prefs settings and Crashlytics files) "
            "held no call or caller data on the samples and are not read; the auth tokens in "
            "marlin_spref.xml are left out on purpose. The block_numbers table has no writer "
            "in this build and is not read, nor is local_override_ids, which was empty. Field "
            "mapped from private samples."),
        "paths": ('*/com.hiya.star/databases/Hiya.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
    },
    "hiyaCallerIdLookups": {
        "name": "Hiya - Caller ID Profiles",
        "description": (
            "Caller ID rows the Hiya service (com.hiya.star) stored, other than its downloaded "
            "cache: the display name, reputation, category and location in each row."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": (
            "Read from the caller_ids table of Hiya.db (HiyaService 2.13.3, versionCode 21303). "
            "Two of the three samples carried a different HiyaService build that was not read; "
            "their databases have the same tables. Rows with source_type PROFILE_CACHE are not "
            "reported: HiyaService fills them from a cache file it downloads from Hiya's server "
            "(labelled topSpammer), so a row there does not show that the phone met that "
            "number. Rows with source_type EVENT_PROFILE are written from the answer to a "
            "request for one number. The enum also has LOCAL_OVERRIDE, BUSINESS_PROFILE and "
            "PHONE_LOOKUP_PROFILE; rows of those types are reported if present, and none was on "
            "the samples. 'Lookup Number (as stored)' is phone_number, which HiyaService writes "
            "from the output of its phone number normaliser, not from the number as dialled; "
            "on private samples it differed from the event's number in its first three "
            "characters, so it is not given as a phone number and the call event artifact "
            "joins on profile_tag instead. 'Last Access Time' is last_access_time_millis, which "
            "the mapper sets from the device clock when it builds the row; whether a later "
            "reuse updates it was not traced. 'Expires' is entity_expired_time_millis: the "
            "device time plus a lifetime Hiya's server sends, or else 1 day for SPAM and FRAUD "
            "and 7 days for other reputations (that fallback was not seen on the samples). "
            "HiyaService has queries that delete expired rows and trim EVENT_PROFILE rows to "
            "2,000, so the table is not a full history; rows past their Expires time were still "
            "present on the samples. On the private samples Source Type held EVENT_PROFILE on "
            "every row, Entity Type held UNKNOWN on every row and Language held one value on "
            "every row. Category was empty on every row of two samples, and Display Name and "
            "Attribution on every row of one. On one sample Reputation, Location and Line Type "
            "held one value on every row. Android User and the reading of every copy are as in "
            "the call event artifact, and Android User held 0 on every row of the samples. "
            "Field mapped from private samples."),
        "paths": ('*/com.hiya.star/databases/Hiya.db*',),
        "output_types": "standard",
        "artifact_icon": "search",
    },
}

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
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
      AND c2.source_type = 'EVENT_PROFILE'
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
    for path in unique_files(context, keep_differing_views=True):
        name = str(path).replace('\\', '/').rsplit('/', 1)[-1]
        if name == 'Hiya.db' and not is_sqlite_sidecar(path):
            yield path


def _time(value):
    return convert_unix_ts_to_utc(value) if isinstance(value, int) and value > 0 else ''


def _flag(value):
    return {0: 'No', 1: 'Yes'}.get(value, '' if value is None else str(value))


@artifact_processor
def hiyaCallEvents(context):
    per_copy, sources = [], []
    for db in _stores(context):
        if not does_table_exist_in_db(db, 'postevent_data'):
            logfunc(f'Hiya: no postevent_data table in {context.get_relative_path(db)}')
            continue
        user = android_user(context.get_relative_path(db))
        sources.append(str(db))
        per_copy.append((db, [(_time(row[0]), row[1], row[2], row[3], row[4], _flag(row[5]),
                               _flag(row[6]), row[7], _flag(row[8]), row[9],
                               row[10] or '', row[11] or '', row[12] or '', row[13] or '', user)
                              for row in get_sqlite_db_records(db, _EVENTS)]))
    data_list = union_view_rows(context, per_copy)
    headers = (('Timestamp', 'datetime'), 'Direction', 'Event Type',
               ('Phone Number', 'phonenumber'), ('Duration (seconds)', 'number'), 'Missed',
               'Blocked', 'Block Reason', 'In Contacts', 'Country Hint', 'Hiya Display Name',
               'Hiya Reputation', 'Hiya Category', 'Hiya Location', 'Android User')
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def hiyaCallerIdLookups(context):
    per_copy, sources = [], []
    for db in _stores(context):
        if not does_table_exist_in_db(db, 'caller_ids'):
            logfunc(f'Hiya: no caller_ids table in {context.get_relative_path(db)}')
            continue
        user = android_user(context.get_relative_path(db))
        sources.append(str(db))
        per_copy.append((db, [(_time(row[0]), _time(row[1])) + tuple(
            '' if v is None else v for v in row[2:]) + (user,)
                              for row in get_sqlite_db_records(db, _LOOKUPS)]))
    data_list = union_view_rows(context, per_copy)
    headers = (('Last Access Time', 'datetime'), ('Expires', 'datetime'), 'Display Name',
               'Reputation', 'Category', 'Entity Type', 'Location', 'Line Type',
               'Attribution', 'Language', 'Source Type', 'Lookup Number (as stored)',
               'Android User')
    return headers, data_list, '\n'.join(sources)
