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
        "description": "Per account and sync authority: the last successful and failed sync with their sources, "
                       "the failure message, flags and totals, as /data/system/sync/status records them",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per StatusInfo (SyncStatusProto field 1) of /data/system/sync/status, the protobuf "
                 "SyncStorageEngine writes (AOSP frameworks/base android-12.0.0_r1, "
                 "core/proto/android/server/syncstorageengine.proto and services/core/java/com/android/server/"
                 "content/SyncStorageEngine.java; the same field numbers at android-14.0.0_r1, which adds two "
                 "top-level flags, fields 2 and 3, logged and not read). User, Account, Account Type and Authority "
                 "come from the authority element of accounts.xml in the same folder whose id equals Authority ID "
                 "(an absent authority_id is 0, the protobuf default); a record whose id is not there is kept with "
                 "those columns empty. Account Sync Authorities (syncAccountsXml) reports the same accounts.xml "
                 "elements without any sync time. Times are Unix milliseconds, shown in UTC; a stored value of 0 "
                 "or below is blank in the time columns and kept as stored in the by-source lists (-1 was seen). "
                 "Sources are named by SyncStorageEngine.SOURCES (0 OTHER, 1 LOCAL, 2 POLL, 3 USER, 4 PERIODIC, "
                 "5 FEED); an absent source field is 0, OTHER. Today and Yesterday are the counters "
                 "SyncStorageEngine keeps for the day starting at Today Counters Reset Time and for the day "
                 "before. Elapsed values are as stored: milliseconds agrees with the event texts but is not "
                 "proven. Last Success / Failure by Source list the per-source times that are not 0; read them "
                 "with Last Failure Time, since a per-source failure time can be set where Last Failure Time is "
                 "not. Other Fields lists the field numbers this reader does not know, as stored. A row records "
                 "what the sync manager stored for the authority, not what was synced. The older Parcel files "
                 "status.bin and stats.bin are not read. A second copy with identical bytes is read once, and a "
                 "data_mirror file is read only when no other copy has the same bytes. Run on the public images (sample_data): "
                 "the Android 11 to 14 images hold the protobuf status file and galaxys10_a10 (Android 10) holds "
                 "neither status nor stats; every record found its authority except 3 of 41 on samsunga53_a14 "
                 "and 1 of 37 on pixel7a_a14, and the two Android 14 files hold the top-level fields 2 and 3. "
                 "A repeated time field (periodic, per-source success and failure) stored as fixed32 or fixed64 "
                 "makes the file unparsed (logged by type name); only varint and packed forms are accepted. "
                 "Vendor builds other than Samsung were not checked.",
        "paths": ('*/system/sync/status', '*/system/sync/accounts.xml'),
        "output_types": "standard",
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
        "description": "The last sync events kept per account and authority in /data/system/sync/status: time, "
                       "result, source and the event text",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per last_event_info entry (field 12) of a StatusInfo of /data/system/sync/status; the "
                 "message definitions are those cited in Sync Status - Authorities. Event (as stored) is the text "
                 "the system wrote (SyncStorageEngine.stopSyncEvent builds it as the result message, then "
                 "\" Source=\" and more); Result is its first word and Source the word after the last Source= token, nothing is "
                 "interpreted. The store keeps only the latest few events per authority (at most 10 per record on "
                 "pixel3_a12), so older syncs are not here. Account columns as in Sync Status - Authorities. A "
                 "second copy with identical bytes is read once, and a data_mirror file is read only when no other "
                 "copy has the same bytes. Run on the public images "
                 "(sample_data); vendor builds other than Samsung were not checked.",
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
    "syncStatistics": {
        "name": "Sync Statistics - Days",
        "description": "Per-day counts of successful and failed syncs, the accounts not told apart, from "
                       "/data/system/sync/stats",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per DayStats of /data/system/sync/stats (SyncStatisticsProto, same sources as Sync "
                 "Status - Authorities). Day (as stored) is getCurrentDayLocked: the day of the year (1 for "
                 "1 January) plus the days from 1970 to 1 January of that year, both on a GMT+0 calendar, so the "
                 "day is a UTC day whatever the device time zone. Date (derived, UTC) is 1970-01-01 plus Day - 1 "
                 "days; on pixel3_a12 the newest day was the extraction day. Success and failure times are sums of "
                 "elapsed time as stored (milliseconds agrees, not proven). A missing count is 0, the protobuf "
                 "default. No account or authority is recorded per day. A second copy with "
                 "identical bytes is read once, and a data_mirror file is read only when no other copy has the "
                 "same bytes. A day field of a known number with a wire type other than varint makes the file "
                 "unparsed (logged by type name). Run on the public images (sample_data); galaxys10_a10 "
                 "(Android 10) holds no stats file. Vendor builds other than Samsung were not checked.",
        "paths": ('*/system/sync/stats',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "bar-chart-2",
        "sample_data": {
            "pixel3_a11": "Android 11 | 25 rows",
            "pixel3_a12": "Android 12 | 28 rows",
            "hickman_a13": "Android 13 | 28 rows",
            "userb2_a13": "Android 13 | 24 rows",
            "samsunga53_a14": "Android 14 | 28 rows",
            "pixel7a_a14": "Android 14 | 28 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
}

import datetime
import hashlib
import os
import re
import struct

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
_ERRORS = (ValueError, IndexError, TypeError, struct.error)
_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
_WORD = re.compile(r'.* Source=(\S+)', re.S)    # greedy: the last ' Source=' token


def _varint(data, pos):
    value = shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7f) << shift
        shift += 7
        if byte < 0x80:
            return value, pos
        if shift > 63:
            raise ValueError('varint too long')


def fields(data):
    """(field number, wire type, value) of a protobuf message; ValueError or IndexError on bad bytes."""
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError('not a length-delimited message')
    data, pos, out = bytes(data), 0, []
    while pos < len(data):
        key, pos = _varint(data, pos)
        number, wire = key >> 3, key & 7
        if wire == 0:
            value, pos = _varint(data, pos)
        elif wire == 2:
            size, pos = _varint(data, pos)
            if pos + size > len(data):
                raise ValueError(f'field {number} runs past the end')
            value, pos = data[pos:pos + size], pos + size
        elif wire == 1:
            value, pos = struct.unpack_from('<q', data, pos)[0], pos + 8
        elif wire == 5:
            value, pos = struct.unpack_from('<i', data, pos)[0], pos + 4
        else:
            raise ValueError(f'wire type {wire}')
        if number == 0:
            raise ValueError('field number 0')
        out.append((number, wire, value))
    return out


def _signed(value):
    if not isinstance(value, int):
        raise ValueError('not an integer field')
    return value - (1 << 64) if value >= 1 << 63 else value


def _ints(wire, value):
    """A repeated integer field: unpacked varints (wire type 0) or packed varints (2)."""
    if wire not in (0, 2):
        raise ValueError(f'repeated integer field with wire type {wire}')
    if wire == 0:
        return [_signed(value)]
    out, pos = [], 0
    while pos < len(value):
        item, pos = _varint(value, pos)
        out.append(_signed(item))
    return out


def _ms(value):
    """UTC datetime of Unix milliseconds above 0, else ''."""
    if not isinstance(value, int) or value <= 0:
        return ''
    try:
        return _EPOCH + datetime.timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _iso(value):
    stamp = _ms(value)
    return stamp.isoformat(timespec='milliseconds') if stamp else str(value)


def _source(value):
    return SOURCES[value] if 0 <= value < len(SOURCES) else str(value)


def _text(value):
    return bytes(value).decode('utf-8', 'replace') if isinstance(value, (bytes, bytearray)) else str(value)


def _stats(data):
    """{name: value} of a Stats message."""
    names = {1: 'elapsed', 2: 'syncs', 3: 'failures', 4: 'cancels'}
    out = {}
    for number, _wire, value in fields(data):
        if number in names:
            out[names[number]] = value
        elif 5 <= number <= 10:
            out[SOURCES[number - 5]] = value
        else:
            out[f'field {number}'] = value
    return out


def _by_source(stats):
    return '; '.join(f'{name}={stats[name]}' for name in SOURCES if stats.get(name))


def _brief(stats):
    if not stats:
        return ''
    head = (f"syncs={stats.get('syncs', 0)}; failures={stats.get('failures', 0)}; "
            f"cancels={stats.get('cancels', 0)}; elapsed={stats.get('elapsed', 0)}")
    rest = _by_source(stats)
    return head + ('; ' + rest if rest else '')


def _per_source(times):
    return '; '.join(f'{_source(i)}: {_iso(t)}' for i, t in enumerate(times) if t)


def status_records(data):
    """One dict per StatusInfo of a status file, and the top-level field numbers not read."""
    records, unknown_top = [], set()
    for number, _wire, value in fields(data):
        if number != 1:
            unknown_top.add(number)
            continue
        rec = {'id': 0, 'events': [], 'periodic': [], 'ok_src': [], 'fail_src': [], 'other': []}
        for sub, wire, item in fields(value):
            if sub in (2, 3, 4, 5, 6, 8, 13):
                if wire != 0:
                    raise ValueError(f'StatusInfo field {sub} wire type {wire}')
                rec[sub] = _signed(item)
                if sub == 2:
                    rec['id'] = rec[sub]
            elif sub == 7:
                rec[7] = _text(item)
            elif sub in (9, 10):
                rec[sub] = bool(item)
            elif sub == 11:
                rec['periodic'] += _ints(wire, item)
            elif sub == 12:
                event = {n: v for n, _w, v in fields(item)}
                rec['events'].append((_signed(event.get(1, 0)), _text(event.get(2, b''))))
            elif sub in (14, 15, 16):
                rec[sub] = _stats(item)
            elif sub == 17:
                rec['ok_src'] += _ints(wire, item)
            elif sub == 18:
                rec['fail_src'] += _ints(wire, item)
            else:
                rec['other'].append(f'{sub}={item.hex() if isinstance(item, bytes) else item}')
        records.append(rec)
    return records, sorted(unknown_top)


def day_records(data):
    """(day, success count, success time, failure count, failure time) per DayStats of a stats file."""
    out = []
    for number, _wire, value in fields(data):
        if number != 1:
            continue
        day = {}
        for n, wire, v in fields(value):
            if 1 <= n <= 5 and wire != 0:
                raise ValueError(f'DayStats field {n} wire type {wire}')
            if isinstance(v, int):
                day[n] = _signed(v)
        out.append((day.get(1, 0), day.get(2, 0), day.get(3, 0), day.get(4, 0), day.get(5, 0)))
    return out


def _files(context, name):
    """(path, bytes) of the files called name; a byte-identical copy is read once, a data_mirror file only
    when no other copy has the same bytes."""
    seen, out = set(), []
    candidates = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        parts = relative.replace('\\', '/').split('/')
        if parts[-1] == name and os.path.isfile(file_found):
            candidates.append(('data_mirror' in parts, file_found))
    for _mirror, file_found in sorted(candidates, key=lambda c: c[0]):
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, 'rb') as handle:
                data = handle.read()
        except OSError as ex:
            logfunc(f'Sync Status: {relative} not read: {type(ex).__name__}')
            continue
        digest = hashlib.sha256(data).hexdigest()
        if digest not in seen:
            seen.add(digest)
            out.append((file_found, data))
    return out


def _authorities(context, status_path):
    """({id: (user, account, type, authority)}, path) of the accounts.xml in the status file's own folder.

    Every accounts.xml found is a candidate here, a byte-identical copy included, so the one beside the status file
    is never dropped; one in another folder is never used."""
    folder = os.path.dirname(str(status_path))
    beside = [str(path) for path in unique_files(context)
              if os.path.basename(str(path)) == 'accounts.xml' and os.path.dirname(str(path)) == folder]
    if not beside:
        logfunc(f'Sync Status: no accounts.xml beside {context.get_relative_path(status_path)}: '
                'account columns stay empty')
        return {}, ''
    root = parse_settings_root(beside[0], 'Sync Status')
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
    return out, beside[0]


def _status(context):
    """[(path, records, authorities, accounts.xml path)] for every status file that parses."""
    out = []
    for path, data in _files(context, 'status'):
        relative = context.get_relative_path(path)
        try:
            records, unknown = status_records(data)
        except _ERRORS as ex:
            logfunc(f'Sync Status: {relative} does not parse: {type(ex).__name__}')
            continue
        if unknown:
            logfunc(f'Sync Status: {relative}: top-level fields not read: {unknown}')
        authorities, xml_path = _authorities(context, path)
        found = sum(1 for r in records if r['id'] in authorities)
        logfunc(f'Sync Status: {relative}: {len(records)} records, {found} found their authority in accounts.xml')
        out.append((path, records, authorities, xml_path))
    return out


@artifact_processor
def syncStatusAuthorities(context):
    data_list, sources = [], []
    for path, records, authorities, xml_path in _status(context):
        if records:
            sources.append(path)
        if xml_path not in sources and any(rec['id'] in authorities for rec in records):
            sources.append(xml_path)
        for rec in records:
            user, account, kind, authority = authorities.get(rec['id'], ('', '', '', ''))
            total = rec.get(14, {})
            data_list.append((
                _ms(rec.get(3)), _ms(rec.get(5)), _ms(rec.get(8)), _ms(rec.get(13)), user, account, kind,
                authority, rec['id'], _source(rec.get(4, 0)), _source(rec.get(6, 0)),
                rec.get(7, ''), 'true' if rec.get(9) else 'false', 'true' if rec.get(10) else 'false',
                '; '.join(_iso(t) for t in rec['periodic']), len(rec['events']), total.get('syncs', 0),
                total.get('failures', 0), total.get('cancels', 0), total.get('elapsed', 0), _by_source(total),
                _brief(rec.get(15, {})), _brief(rec.get(16, {})), _per_source(rec['ok_src']),
                _per_source(rec['fail_src']), '; '.join(rec['other'])))
    data_headers = (('Last Success Time', 'datetime'), ('Last Failure Time', 'datetime'),
                    ('Initial Failure Time', 'datetime'), ('Today Counters Reset Time', 'datetime'), 'User',
                    'Account', 'Account Type', 'Authority', 'Authority ID', 'Last Success Source',
                    'Last Failure Source', 'Last Failure Message', 'Pending', 'Initialize', 'Periodic Sync Times',
                    'Events Kept', 'Total Syncs', 'Total Failures', 'Total Cancels', 'Total Elapsed (as stored)',
                    'Total Syncs by Source', 'Today', 'Yesterday', 'Last Success by Source',
                    'Last Failure by Source', 'Other Fields (as stored)')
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


@artifact_processor
def syncStatistics(context):
    data_list, sources = [], []
    for path, data in _files(context, 'stats'):
        try:
            days = day_records(data)
        except _ERRORS as ex:
            logfunc(f'Sync Statistics: {context.get_relative_path(path)} does not parse: {type(ex).__name__}')
            continue
        if days:
            sources.append(path)
        for day, ok_count, ok_time, fail_count, fail_time in days:
            try:
                date = (datetime.date(1970, 1, 1) + datetime.timedelta(days=day - 1)).isoformat()
            except OverflowError:
                date = ''
            data_list.append((date, day, ok_count, ok_time, fail_count, fail_time))
    data_headers = ('Date (derived, UTC)', 'Day (as stored)', 'Successful Syncs', 'Success Time (as stored)',
                    'Failed Syncs', 'Failure Time (as stored)')
    return data_headers, data_list, '\n'.join(sources)
