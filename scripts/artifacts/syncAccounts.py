__artifacts_v2__ = {
    "syncAccountsXml": {
        "name": "Account Sync Authorities",
        "description": "Per-account sync authorities from /data/system/sync/accounts.xml: one row "
                       "per authority element, with the account, account type, authority, and the "
                       "enabled and syncable attributes as stored.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "A row is an authority element of accounts.xml. Its presence does not show that "
                 "the account synced that data, and no source for the values of enabled and "
                 "syncable is given here. A copy of the file whose path in the extraction has a "
                 "data_mirror folder is skipped. Every file read is named as the source.",
        "paths": ('*/system/sync/accounts.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "refresh-cw",
        "sample_data": {
            "anne_a15": "Android 15 | 33 rows",
            "galaxys10_a10": "Android 10 | 31 rows",
            "hc_pixel8pro_a16": "Android 16 | 24 rows",
            "kevin_pocox7_a15": "Android 15 | 36 rows",
            "pixel7a_a14": "Android 14 | 41 rows",
            "russell_pixel6a_a13": "Android 13 | 53 rows",
            "samsunga53_a14": "Android 14 | 44 rows",
            "samsungs20_a13": "Android 13 | 44 rows",
            "sharon_a14": "Android 14 | 39 rows",
            "userb2_a13": "Android 13 | 21 rows",
        },
    },
    "syncStatusAuthorities": {
        "name": "Sync Status - Authorities",
        "description": "Last sync success and failure for each authority in Android's sync status file",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per StatusInfo in /data/system/sync/status. The field numbers come from AOSP "
                 "frameworks/base android-12.0.0_r1 and android-14.0.0_r1, "
                 "core/proto/android/server/syncstorageengine.proto. Android stores times in Unix "
                 "milliseconds. Times are UTC. Zero and negative times are blank. Source names come from "
                 "SyncStorageEngine.SOURCES. An omitted source with a time is 0 (OTHER). A source without "
                 "a time stays blank. On pixel3_a12 the failure source was -1 on 42 rows. Pending is the "
                 "stored flag. Authority ID defaults to 0. User, Account, Account Type and Authority come "
                 "from that ID in the accounts.xml beside status. Missing matches leave those columns blank "
                 "(3 on samsunga53_a14 and 1 on pixel7a_a14). A sync result does not identify what data "
                 "transferred. On galaxys10_a10 the older status.bin and stats.bin are present and unread.",
        "paths": ('*/system/sync/status', '*/system/sync/accounts.xml'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "refresh-cw",
        "sample_data": {
            "pixel3_a11": "Android 11 | 63 rows",
            "pixel3_a12": "Android 12 | 43 rows",
            "hickman_a13": "Android 13 | 42 rows",
            "userb2_a13": "Android 13 | 19 rows",
            "samsunga53_a14": "Android 14 | 41 rows",
            "pixel7a_a14": "Android 14 | 37 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "syncEvents": {
        "name": "Sync Status - Events",
        "description": "Recent sync attempts, results and sources recorded by the Android sync manager",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per last_event_info (StatusInfo field 12) in /data/system/sync/status. "
                 "See Sync Status - Authorities for the schema and the accounts.xml join. Event Time is "
                 "Unix milliseconds shown in UTC. SyncStorageEngine.stopSyncEvent writes the result and "
                 "source before request extras. Result is the first word and Source follows the first "
                 "space-delimited Source= token. Event shows the stored text. On pixel3_a12 each authority "
                 "had at most ten events. This is a recent history. It cannot tell us what data transferred. "
                 "The older status.bin and stats.bin on galaxys10_a10 are not read.",
        "paths": ('*/system/sync/status', '*/system/sync/accounts.xml'),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | 402 rows",
            "pixel3_a12": "Android 12 | 352 rows",
            "hickman_a13": "Android 13 | 317 rows",
            "userb2_a13": "Android 13 | 141 rows",
            "samsunga53_a14": "Android 14 | 238 rows",
            "pixel7a_a14": "Android 14 | 289 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
}

import datetime
import os
import re

from scripts.artifacts.settingsSecure import parse_settings_root
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc


@artifact_processor
def syncAccountsXml(context):
    data_list = []
    source_paths = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        relative = context.get_relative_path(file_found).replace('\\', '/')
        if 'data_mirror' in relative.split('/'):
            continue
        if file_found in source_paths:
            continue

        root = parse_settings_root(file_found, 'syncAccounts')
        if root is None:
            continue

        source_paths.append(file_found)
        for authority in root.iter('authority'):
            data_list.append((
                authority.get('user'),
                authority.get('account'),
                authority.get('type'),
                authority.get('authority'),
                authority.get('enabled'),
                authority.get('syncable'),
                authority.get('id'),
            ))

    data_headers = (
        'User',
        'Account',
        'Account Type',
        'Authority',
        'Enabled',
        'Syncable',
        'ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


SOURCES = ('OTHER', 'LOCAL', 'POLL', 'USER', 'PERIODIC', 'FEED')  # SyncStorageEngine.SOURCES
_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
_WORD = re.compile(r' Source=(\S+)')


def _varint(data, pos):
    value = 0
    for shift in range(0, 64, 7):
        if pos >= len(data):
            raise ValueError('truncated varint')
        byte = data[pos]
        pos += 1
        if shift == 63 and byte > 1:
            raise ValueError('varint exceeds 64 bits')
        value |= (byte & 0x7f) << shift
        if byte < 0x80:
            return value, pos
    raise ValueError('unterminated varint')


def _fields(data):
    """The sync status messages contain integers and length-delimited values."""
    if not isinstance(data, bytes):
        raise ValueError('missing nested message')
    pos = 0
    while pos < len(data):
        key, pos = _varint(data, pos)
        number = key >> 3
        if not 0 < number < 1 << 29:
            raise ValueError('invalid field number')
        value, pos = _varint(data, pos)
        if key & 7 == 0:
            yield number, value - (1 << 64) if value >= 1 << 63 else value
        elif key & 7 == 2 and value <= len(data) - pos:
            yield number, data[pos:pos + value]
            pos += value
        else:
            raise ValueError('invalid sync status field')


def _integer(value):
    if not isinstance(value, int):
        raise ValueError('expected integer')
    return value


def _text(value):
    if not isinstance(value, bytes):
        raise ValueError('expected text')
    return value.decode('utf-8')


def _ms(value):
    """UTC datetime of Unix milliseconds above 0, else ''."""
    if not isinstance(value, int) or value <= 0:
        return ''
    try:
        return _EPOCH + datetime.timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _source(value, when):
    if not when:
        return ''
    return SOURCES[value] if 0 <= value < len(SOURCES) else str(value)


def _records(data):
    for number, value in _fields(data):
        if number != 1:
            continue
        rec = {'id': 0, 'events': []}
        for sub, item in _fields(value):
            if sub == 2:
                rec['id'] = _integer(item)
            elif sub in (3, 4, 5, 6, 8, 9):
                rec[sub] = _integer(item)
            elif sub == 7:
                rec[7] = _text(item)
            elif sub == 12:
                event = dict(_fields(item))
                rec['events'].append((_integer(event.get(1, 0)), _text(event.get(2, b''))))
        yield rec


def _authorities(context, status_path, files):
    """Match authority IDs only within the same sync directory."""
    sibling = os.path.join(os.path.dirname(status_path), 'accounts.xml')
    if sibling not in files:
        logfunc(f'Sync Status: no accounts.xml beside {context.get_relative_path(status_path)}: '
                'account columns stay empty')
        return {}, ''
    root = parse_settings_root(sibling, 'Sync Status')
    if root is None:
        return {}, ''
    out = {}
    for element in root.iter('authority'):
        try:
            key = int(element.get('id', ''))
        except ValueError:
            continue
        out[key] = (element.get('user', ''), element.get('account', ''), element.get('type', ''),
                    element.get('authority', ''))
    return out, sibling


def _status(context):
    files = dict.fromkeys(unique_files(context))
    for path in files:
        relative = context.get_relative_path(path).replace('\\', '/')
        if relative != 'system/sync/status' and not relative.endswith('/system/sync/status'):
            continue
        try:
            with open(path, 'rb') as handle:
                records = list(_records(handle.read()))
        except OSError as ex:
            logfunc(f'Sync Status: {relative} not read: {type(ex).__name__}')
            continue
        except ValueError as ex:
            logfunc(f'Sync Status: {relative} does not parse: {type(ex).__name__}')
            continue
        if not records:
            continue
        authorities, xml_path = _authorities(context, path, files)
        found = sum(1 for r in records if r['id'] in authorities)
        logfunc(f'Sync Status: {relative}: {len(records)} records, {found} found their authority in accounts.xml')
        yield path, records, authorities, xml_path


@artifact_processor
def syncStatusAuthorities(context):
    data_list, sources = [], []
    for path, records, authorities, xml_path in _status(context):
        sources.append(path)
        if xml_path not in sources and any(rec['id'] in authorities for rec in records):
            sources.append(xml_path)
        for rec in records:
            user, account, kind, authority = authorities.get(rec['id'], ('', '', '', ''))
            success, failure = _ms(rec.get(3)), _ms(rec.get(5))
            data_list.append((
                success, failure, _ms(rec.get(8)), user, account, kind, authority, rec['id'],
                _source(rec.get(4, 0), success), _source(rec.get(6, 0), failure),
                rec.get(7, ''), 'true' if rec.get(9) else 'false'))
    data_headers = (('Last Success Time', 'datetime'), ('Last Failure Time', 'datetime'),
                    ('Initial Failure Time', 'datetime'), 'User', 'Account', 'Account Type', 'Authority',
                    'Authority ID', 'Last Success Source', 'Last Failure Source', 'Last Failure Message', 'Pending')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def syncEvents(context):
    data_list, sources = [], []
    for path, records, authorities, xml_path in _status(context):
        if any(rec['events'] for rec in records):
            sources.append(path)
        if xml_path not in sources and any(rec['events'] and rec['id'] in authorities for rec in records):
            sources.append(xml_path)
        for rec in records:
            user, account, kind, authority = authorities.get(rec['id'], ('', '', '', ''))
            for when, text in rec['events']:
                word = _WORD.search(text)
                data_list.append((_ms(when), user, account, kind, authority, rec['id'],
                                  text.split(' ', 1)[0], word.group(1) if word else '', text))
    data_headers = (('Event Time', 'datetime'), 'User', 'Account', 'Account Type', 'Authority', 'Authority ID',
                    'Result', 'Source', 'Event (as stored)')
    return data_headers, data_list, '\n'.join(sources)
