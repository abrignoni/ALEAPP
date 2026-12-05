"""Parses Swiggy (in.swiggy.android): recent searches, saved addresses, recently active addresses,
analytics sessions, push messages, help attachments and the account values in the app's
preferences.

recentsDB, swiggylytics-database and analytics-database are Room databases in WAL mode, so the paths
take the sidecars and every database is opened read-only with the log applied. Addresses and the
account are in shared preferences files.
"""

__artifacts_v2__ = {
    "get_swiggy_recent_searches": {
        "name": "Swiggy Recent Searches",
        "description": "Parses the recent search items Swiggy keeps in recentsDB (recent_search_items): the "
                       "time the item was modified, the query text, business line, restaurant id and "
                       "deeplink.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per recent_search_items row. Modified is modified_at, epoch milliseconds: the time "
                 "the row was last written, which need not be the first time the text was searched. Query "
                 "is the stored text; where Restaurant ID is set (41 of 113 rows on the tested device) the "
                 "row names a restaurant, not typed text. Business Line is reported as stored (INSTAMART, "
                 "FOOD and DINEOUT on the tested device). 4 of the 113 rows were only in the -wal. Other "
                 "Swiggy stores not parsed by this module: temp_storage TempStorage (6,309 short values "
                 "with a time and no label saying what they are), cappingsdk-db (display caps of in-app "
                 "campaigns), MOEInteractions tables other than MESSAGES, clevertap, google_analytics_v4.db, "
                 "the Google transport and measurement databases and the New Relic, Facebook, AppsFlyer and "
                 "Firebase preference files (analytics and advertising SDK stores), MAPDataStore.db (empty "
                 "Amazon login tables), the cart preference files (empty carts on the tested device), the "
                 "remote configuration keys that make up most of in.swiggy.android_preferences.xml (1,469 "
                 "keys on the tested device), files/web_resources, app_juspay and app_hyper-http-cache "
                 "(cached web code, payment SDK code and its HTTP cache). The test fixture is synthetic.",
        "paths": ('*/in.swiggy.android/databases/recentsDB*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | in.swiggy.android vc 1695 | 113 rows",
        },
    },
    "get_swiggy_saved_addresses": {
        "name": "Swiggy Saved Addresses",
        "description": "Parses the addresses Swiggy stores in its preferences (ADDRESS_LIST in "
                       "address_store_impl_pref.xml): label, recipient name and mobile, address text, "
                       "coordinates and the stored created and updated times.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per entry of the ADDRESS_LIST JSON list. Created and Updated are created_at and "
                 "updated_at, epoch seconds. Annotation is the label the address is saved under and "
                 "Category the stored addressCategory. Default, Selected and Dormant are reported as "
                 "stored. On the tested device Default and Selected held 0 on all 7 rows, and Landmark, Instructions and Alternate Number held no value. The sort "
                 "and distance scores of each entry are not reported. The test fixture is synthetic.",
        "paths": ('*/in.swiggy.android/shared_prefs/address_store_impl_pref.xml',),
        "output_types": "all",
        "artifact_icon": "home",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | in.swiggy.android vc 1695 | 7 rows",
        },
    },
    "get_swiggy_active_addresses": {
        "name": "Swiggy Recently Active Addresses",
        "description": "Parses the recently active address list Swiggy stores in its preferences "
                       "(recently_active_addresses in in.swiggy.android_preferences.xml): an address id "
                       "with a time, joined to that address's label, text and coordinates.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "recently_active_addresses is one string of entries, each an address id and an ISO 8601 UTC "
                 "time. One row per entry. Time is that time; what made the address active at that time is "
                 "not documented, so a row does not show an order or the device's position. Annotation, "
                 "Address, Latitude and Longitude come from the ADDRESS_LIST entry with the same id in "
                 "address_store_impl_pref.xml of the same app data folder, and are blank when no entry has "
                 "that id. On the tested device the list held 26 entries naming 2 of the 7 saved addresses, "
                 "and every id was in the saved list. An entry that does not have the id and time form is "
                 "reported with its text in Address ID and no time. The test fixture is synthetic.",
        "paths": (
            '*/in.swiggy.android/shared_prefs/in.swiggy.android_preferences.xml',
            '*/in.swiggy.android/shared_prefs/address_store_impl_pref.xml',
        ),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | in.swiggy.android vc 1695 | 26 rows",
        },
    },
    "get_swiggy_analytics_sessions": {
        "name": "Swiggy Analytics Sessions",
        "description": "Summarises the analytics events Swiggy has queued in swiggylytics-database and "
                       "analytics-database (event): per stored session value and coordinate pair, the first "
                       "and last event times, event counts, the screens named and the stored coordinates.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "This artifact aggregates: the event tables held 1,853 and 91 rows on the tested device, "
                 "1,796 of them impression events, and listing each would bury the times. One row per "
                 "distinct database file, session value (us) and coordinate pair (lt, lg) of the event JSON in "
                 "postable_data. First Event and Last Event are the smallest and largest time_stamp of the "
                 "group (epoch milliseconds); Events, Clicks and Screen Views count the group's events and "
                 "those whose e is click or swiggy-screen-view; Screens lists the distinct sn values. The "
                 "rows show when the app generated events, which is evidence the app was running then. "
                 "Latitude and Longitude are the lt and lg the events carry: the tested device held only "
                 "9 distinct pairs across 1,944 events, so they read as a location the app was set to, "
                 "not a live position, and they are reported as stored. The tables are a queue the app "
                 "empties, so they cover a recent period, not the app's history. That us is a session id is "
                 "not documented; it is the grouping value, as stored. Events with no us or no coordinates "
                 "are grouped under blank values, and so are events whose pair is 0, 0, which is treated as a "
                 "placeholder: the tested device held 1 such pair, in analytics-database. The per-event detail stays in postable_data of the two "
                 "databases. The test fixture is synthetic.",
        "paths": (
            '*/in.swiggy.android/databases/swiggylytics-database*',
            '*/in.swiggy.android/databases/analytics-database*',
        ),
        "output_types": "all",
        "artifact_icon": "activity",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | in.swiggy.android vc 1695 | 65 rows",
        },
    },
    "get_swiggy_push_messages": {
        "name": "Swiggy Push Messages",
        "description": "Parses the push messages stored by the MoEngage SDK in Swiggy (MOEInteractions "
                       "MESSAGES): received time, title, text, the stored clicked value, expiry, "
                       "notification type and campaign id.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per MESSAGES row. Received is gtime and Expires is msgttl, epoch milliseconds; "
                 "Title, Message, Notification Type and Web URL are gcm_title, gcm_alert, "
                 "gcm_notificationType and gcm_webUrl of the row's msg JSON. The rows are campaign pushes "
                 "the service sent. Clicked is msgclicked as stored: 1 on 1 of the 128 rows of the tested "
                 "device and 0 on the rest; that 1 means the notification was tapped follows from the "
                 "column's name, not from documentation. Tag held general and Notification Type one value on "
                 "all 128 rows. The test fixture "
                 "is synthetic.",
        "paths": ('*/in.swiggy.android/databases/MOEInteractions*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | in.swiggy.android vc 1695 | 128 rows",
        },
    },
    "get_swiggy_help_attachments": {
        "name": "Swiggy Help Attachments",
        "description": "Lists the help_<number>.png image files in Swiggy's files folder and shows each "
                       "image, with the time its file name encodes.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per files/help_*.png file. Name Time is the number in the file name read as epoch "
                 "milliseconds; it is derived from the name, not stored in a record, and is blank when the "
                 "name holds no such number. The name suggests an image attached in the app's help chat; no "
                 "database on the tested device referenced these files, so which conversation a file "
                 "belongs to, and whether it was sent, is not established. On the tested device the folder "
                 "held 4 such files. The test fixture is synthetic.",
        "paths": ('*/in.swiggy.android/files/help_*.png',),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | in.swiggy.android vc 1695 | 4 rows",
        },
    },
    "get_swiggy_account": {
        "name": "Swiggy Account",
        "description": "Parses the account and state values Swiggy keeps in its preferences "
                       "(in.swiggy.android_preferences.xml): user name, phone number, email, customer id, "
                       "verification flags, the stored GPS and address locations and the last order "
                       "category.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per preferences file. User Name, Phone Number, Email, Customer ID, User Type and the "
                 "verified flags come from the user.PRODUCTION JSON; the other columns are keys of the file, "
                 "all reported as stored. Latitude and Longitude are last_known_gps_location as stored, with no value blanked, and GPS "
                 "Location Fetched is GPSLocationHelper.last_fetched_location (epoch milliseconds); the "
                 "file does not tie the two together, so the time is not stated to be the time of that "
                 "position. Last Selected Address Location and Location Context Location are stored "
                 "latitude,longitude text. Cart Last Updated is PREF_CART_LAST_UPDATED_TS. The token, "
                 "session and tracking ids in the file are not reported. The test fixture is synthetic.",
        "paths": ('*/in.swiggy.android/shared_prefs/in.swiggy.android_preferences.xml',),
        "output_types": "all",
        "artifact_icon": "user",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | in.swiggy.android vc 1695 | 1 row",
        },
    },
}

import datetime
import json
import os
import re
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, check_in_media, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc, null_absent_columns)

MAIN_PREFS = 'in.swiggy.android_preferences.xml'
ADDRESS_PREFS = 'address_store_impl_pref.xml'


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


def _files(context, name):
    """The kept storage view of every found file named ``name`` (sidecars left out)."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) == name]


def _utc(value, unit=1000):
    """A UTC datetime from an epoch value in milliseconds (or seconds with unit=1), or ''."""
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(value / unit, datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _json(text):
    """The JSON value stored in ``text``, or None when it is empty or not JSON."""
    if not text or not isinstance(text, str):
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def _value(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return str(value).lower()
    return value


def _number(value):
    """A float from a stored coordinate, or None for nothing or a value that is not a number."""
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _preferences(path):
    """{name: text value} of a shared preferences XML file, or None when it does not parse."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        logfunc(f'Swiggy: could not read {path}: {error}')
        return None
    values = {}
    for element in root:
        name = element.get('name')
        if name is not None:
            values[name] = element.get('value') if element.get('value') is not None else (element.text or '')
    return values


@artifact_processor
def get_swiggy_recent_searches(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'recentsDB'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'recent_search_items'):
            logfunc(f'Swiggy: no recent_search_items in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for modified, query, line, restaurant, deeplink, image, row_id in _records(db_path, '''
                SELECT modified_at, query, businessLineId, restaurantId, deeplink, imageId, id
                FROM recent_search_items ORDER BY modified_at'''):
            data_list.append((_utc(modified), _value(query), _value(line), _value(restaurant),
                              _value(deeplink), _value(image), _value(row_id), source))

    data_headers = (
        ('Modified', 'datetime'), 'Query', 'Business Line (as stored)', 'Restaurant ID', 'Deeplink',
        'Image ID', 'ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _addresses(path):
    """The dict entries of ADDRESS_LIST in an address preferences file ([] when there are none)."""
    values = _preferences(path)
    entries = _json((values or {}).get('ADDRESS_LIST'))
    return [entry for entry in entries if isinstance(entry, dict)] if isinstance(entries, list) else []


@artifact_processor
def get_swiggy_saved_addresses(context):
    data_list = []
    sources = []
    for path in _files(context, ADDRESS_PREFS):
        sources.append(path)
        entries = _addresses(path)
        if not entries:
            continue
        source = context.get_relative_path(path)
        for entry in entries:
            data_list.append((
                _utc(entry.get('created_at'), 1), _utc(entry.get('updated_at'), 1),
                _value(entry.get('annotation')), _value(entry.get('addressCategory')),
                _value(entry.get('name')), _value(entry.get('mobile')), _value(entry.get('alternate_number')),
                _value(entry.get('flat_no')), _value(entry.get('address')),
                _value(entry.get('address_line_2')), _value(entry.get('area')), _value(entry.get('city')),
                _value(entry.get('postal_code')), _value(entry.get('landmark')),
                _value(entry.get('instructions')), _value(_number(entry.get('lat'))),
                _value(_number(entry.get('lng'))), _value(entry.get('default')),
                _value(entry.get('selected')), _value(entry.get('isDormant')), _value(entry.get('id')),
                source,
            ))

    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Annotation', 'Category', 'Name', 'Mobile',
        'Alternate Number', 'Flat No', 'Address', 'Address Line 2', 'Area', 'City', 'Postal Code',
        'Landmark', 'Instructions', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Default (as stored)', 'Selected (as stored)', 'Dormant (as stored)', 'Address ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


_ACTIVE_ENTRY = re.compile(r'^"?(?P<id>[^"]*)"?---(?P<time>.+)$')


def _iso_utc(text):
    """A UTC datetime from ISO 8601 text that carries a zone, or '' when it is not that."""
    try:
        when = datetime.datetime.fromisoformat(str(text).strip().replace('Z', '+00:00'))
    except ValueError:
        return ''
    if when.tzinfo is None:
        return ''
    return when.astimezone(datetime.timezone.utc)


@artifact_processor
def get_swiggy_active_addresses(context):
    data_list = []
    sources = []
    # The saved addresses of each app data folder, keyed by that folder, so two users are not mixed.
    saved = {}
    for path in _files(context, ADDRESS_PREFS):
        saved[os.path.dirname(path)] = {str(entry.get('id')): entry for entry in _addresses(path)}
    for path in _files(context, MAIN_PREFS):
        sources.append(path)
        values = _preferences(path)
        text = (values or {}).get('recently_active_addresses')
        if not text:
            continue
        source = context.get_relative_path(path)
        known = saved.get(os.path.dirname(path), {})
        for entry in text.split(',,'):
            entry = entry.strip()
            if not entry:
                continue
            match = _ACTIVE_ENTRY.match(entry)
            address_id, when = (match.group('id'), _iso_utc(match.group('time'))) if match else (entry, '')
            address = known.get(address_id, {})
            data_list.append((
                when, address_id, _value(address.get('annotation')), _value(address.get('address')),
                _value(_number(address.get('lat'))), _value(_number(address.get('lng'))), source,
            ))
    data_list.sort(key=lambda row: (row[6], str(row[0])))

    data_headers = (
        ('Time', 'datetime'), 'Address ID', 'Annotation', 'Address', ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_analytics_sessions(context):
    data_list = []
    sources = []
    for name in ('swiggylytics-database', 'analytics-database'):
        for db_path in _files(context, name):
            sources.append(db_path)
            if not does_table_exist_in_db(db_path, 'event'):
                logfunc(f'Swiggy: no event table in {db_path}')
                continue
            source = context.get_relative_path(db_path)
            groups = {}
            for payload, stamp in _records(db_path, 'SELECT postable_data, time_stamp FROM event'):
                body = _json(payload)
                body = body if isinstance(body, dict) else {}
                event = body.get('event')
                event = event if isinstance(event, dict) else body
                lat, lon = _number(event.get('lt')), _number(event.get('lg'))
                if lat == 0 and lon == 0:
                    lat = lon = None
                key = (_value(event.get('us')), lat, lon)
                group = groups.setdefault(key, {'first': None, 'last': None, 'events': 0, 'clicks': 0,
                                                'views': 0, 'screens': set(), 'user': ''})
                group['events'] += 1
                if isinstance(stamp, int) and stamp > 0:
                    group['first'] = stamp if group['first'] is None else min(group['first'], stamp)
                    group['last'] = stamp if group['last'] is None else max(group['last'], stamp)
                kind = event.get('e')
                group['clicks'] += kind == 'click'
                group['views'] += kind == 'swiggy-screen-view'
                if isinstance(event.get('sn'), str) and event.get('sn'):
                    group['screens'].add(event['sn'])
                group['user'] = group['user'] or _value(event.get('ui'))
            for (session, lat, lon), group in sorted(
                    groups.items(), key=lambda item: (item[1]['first'] or 0, str(item[0]))):
                data_list.append((
                    _utc(group['first']), _utc(group['last']), group['events'], group['clicks'],
                    group['views'], '; '.join(sorted(group['screens'])), _value(lat), _value(lon), session,
                    group['user'], source,
                ))

    data_headers = (
        ('First Event', 'datetime'), ('Last Event', 'datetime'), ('Events', 'number'), ('Clicks', 'number'),
        ('Screen Views', 'number'), 'Screens', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Session (as stored)', 'User ID (as stored)', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_push_messages(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'MOEInteractions'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'MESSAGES'):
            logfunc(f'Swiggy: no MESSAGES table in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for received, expires, text, clicked, tag, campaign, row_id in _records(db_path, '''
                SELECT gtime, msgttl, msg, msgclicked, msg_tag, campaign_id, _id FROM MESSAGES ORDER BY gtime'''):
            message = _json(text)
            message = message if isinstance(message, dict) else {}
            data_list.append((
                _utc(received), _utc(expires), _value(message.get('gcm_title')),
                _value(message.get('gcm_alert')), _value(clicked), _value(message.get('gcm_notificationType')),
                _value(message.get('gcm_webUrl')), _value(tag), _value(campaign), _value(row_id), source,
            ))

    data_headers = (
        ('Received', 'datetime'), ('Expires', 'datetime'), 'Title', 'Message', 'Clicked (as stored)',
        'Notification Type (as stored)', 'Web URL', 'Tag (as stored)', 'Campaign ID', 'ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_help_attachments(context):
    data_list = []
    sources = []
    for path in unique_files(context):
        sources.append(path)
        path = str(path)
        name = os.path.basename(path)
        match = re.fullmatch(r'help_(\d{10,13})\.png', name)
        stamp = int(match.group(1)) if match else None
        when = _utc(stamp, 1 if stamp is not None and stamp < 10 ** 11 else 1000)
        media = check_in_media(path, name=name)
        if media is None:
            logfunc(f'Swiggy: could not check in {name}')
        data_list.append((when, name, media, context.get_relative_path(path)))
    data_list.sort(key=lambda row: (str(row[0]), row[1]))

    data_headers = (('Name Time', 'datetime'), 'File Name', ('Media', 'media'), 'Source File')
    return data_headers, data_list, '\n'.join(sources)


def _pair(text):
    """(latitude, longitude) from stored 'latitude,longitude' text, or ('', '')."""
    parts = str(text or '').split(',')
    if len(parts) != 2:
        return '', ''
    lat, lon = _number(parts[0]), _number(parts[1])
    if lat is None or lon is None:
        return '', ''
    return lat, lon


@artifact_processor
def get_swiggy_account(context):
    data_list = []
    sources = []
    for path in _files(context, MAIN_PREFS):
        sources.append(path)
        values = _preferences(path)
        if values is None:
            continue
        user = _json(values.get('user.PRODUCTION'))
        user = user if isinstance(user, dict) else {}
        latitude, longitude = _pair(values.get('last_known_gps_location'))

        def get(key, values=values):
            return _value(values.get(key))

        data_list.append((
            _utc(values.get('GPSLocationHelper.last_fetched_location')),
            _utc(values.get('PREF_CART_LAST_UPDATED_TS')), _value(user.get('userName')),
            _value(user.get('phoneNumber')), _value(user.get('email')), _value(user.get('customerId')),
            _value(user.get('userType')), _value(user.get('mobileVerified')),
            _value(user.get('emailVerified')), get('swiggy_go_name'), latitude, longitude,
            get('last_selected_address_location'), get('last_known_location_context_location'),
            get('last_delivered_address_id'), get('current_city_name'), get('last_order_category'),
            get('last_order_business_line'), get('version_code'), context.get_relative_path(path),
        ))

    data_headers = (
        ('GPS Location Fetched', 'datetime'), ('Cart Last Updated', 'datetime'), 'User Name', 'Phone Number',
        'Email', 'Customer ID', 'User Type (as stored)', 'Mobile Verified (as stored)',
        'Email Verified (as stored)', 'Swiggy Go Name', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Last Selected Address Location', 'Location Context Location', 'Last Delivered Address ID',
        'Current City', 'Last Order Category', 'Last Order Business Line', 'Version Code', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)
