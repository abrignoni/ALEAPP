__artifacts_v2__ = {
    "processExitRecords": {
        "name": "Process Exit Info - Records",
        "description": "Process exits the activity manager kept in procexitinfo, with reason, importance, uids and "
                       "memory figures",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Reads data/system/procexitstore/procexitinfo, which AppExitInfoTracker writes (AOSP "
                 "android-12.0.0_r1): AppsExitInfoProto (last_update_timestamp 1, packages 2) > Package "
                 "(package_name 1, users 2) > User (uid 1, app_exit_info 2) > ApplicationExitInfoProto (pid 1, "
                 "real_uid 2, package_uid 3, defining_uid 4, process_name 5, connection_group 6, reason 7, "
                 "sub_reason 8, status 9, importance 10, pss 11, rss 12, timestamp 13, description 14, state 15, "
                 "trace_file 16), per core/proto/android/app/appexitinfo.proto. The file is read field by field "
                 "off the wire. Unrecognized fields are skipped. Source File appears with multiple stores. The "
                 "writer leaves a zero number or an empty text off the wire, so an absent number shows 0. Exit "
                 "Time is the timestamp field, Unix milliseconds in UTC (ApplicationExitInfo.getTimestamp), the "
                 "device clock when the platform noted the death. Reason, Sub-reason and Importance keep the "
                 "stored number and, beside it, the constant name of AppExitReasonCode, AppExitSubReasonCode and "
                 "Importance in frameworks/proto_logging stats/enums/app/enums.proto (android-12.0.0_r1, with "
                 "the additions in android-14.0.0_r1 and sub-reasons 29 to 32 from android-15.0.0_r1, "
                 "https://android.googlesource.com/platform/frameworks/proto_logging/+/refs/tags/"
                 "android-15.0.0_r1/stats/enums/app/app_enums.proto#588). An unknown number keeps a blank "
                 "name. Status is as stored: the exit() argument or signal number for some "
                 "reasons, with no meaning given here for the others. PSS and RSS are in kB; whether 0 means "
                 "unmeasured is not established. Container UID is the uid of the User message the record is "
                 "filed under, as stored. Android User is Package UID divided by 100000. Process State Summary "
                 "is the opaque state the app handed to setProcessStateSummary, shown as hex and not decoded. "
                 "The platform keeps a bounded number of records per package and uid, evicts the oldest, removes "
                 "them when the package or user is removed and writes the file on a schedule, so a missing exit "
                 "is not evidence that a process did not end. A row records that the platform noted the exit "
                 "with that reason, not who ended the process. The activity service dump of a bug report prints "
                 "the same records (Bug Report - Process Exit Info in bugreportActivity). Run on the public images "
                 "(sample_data); galaxys10_a10 (Android 10) holds no procexitinfo. Every reason and importance "
                 "number there has a name. Android 15 names sub-reason 31, seen on pixel7a_a14, "
                 "SUBREASON_FREEZER_BINDER_ASYNC_FULL. A damaged message with an intact length is logged and skipped while the other records of the "
                 "file are read. Vendor builds other than Samsung are unverified.",
        "paths": ('*/system/procexitstore/procexitinfo',),
        "output_types": "standard",
        "artifact_icon": "x-octagon",
        "sample_data": {
            "pixel3_a11": "Android 11 | 2372 rows",
            "pixel3_a12": "Android 12 | 2275 rows",
            "hickman_a13": "Android 13 | 2609 rows",
            "userb2_a13": "Android 13 | 1682 rows",
            "samsunga53_a14": "Android 14 | 2573 rows",
            "pixel7a_a14": "Android 14 | 2551 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "processExitByPackage": {
        "name": "Process Exit Info - By Package",
        "description": "Per package and container uid in procexitinfo: the oldest and newest exit kept, the exits "
                       "by reason and the process names",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "A summary of Process Exit Info - Records from the same file and decoding: one row per package "
                 "and Container UID per store. Source File appears with multiple stores. Last "
                 "Exit and First Exit are the newest and oldest timestamp kept for it; Exits by Reason counts the "
                 "records by AOSP reason name, or the stored number where none is published. The platform drops "
                 "the oldest records past a bounded number, so First Exit is the oldest exit still kept, not the "
                 "first time the app ran, and a package absent here may still have run. A timestamp out of range is left out of both. Run on the public images "
                 "(sample_data); galaxys10_a10 (Android 10) holds no procexitinfo.",
        "paths": ('*/system/procexitstore/procexitinfo',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "list",
        "sample_data": {
            "pixel3_a11": "Android 11 | 251 rows",
            "pixel3_a12": "Android 12 | 202 rows",
            "hickman_a13": "Android 13 | 207 rows",
            "userb2_a13": "Android 13 | 142 rows",
            "samsunga53_a14": "Android 14 | 260 rows",
            "pixel7a_a14": "Android 14 | 204 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
}

import collections
import datetime

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

# AppExitReasonCode / AppExitSubReasonCode / Importance, frameworks/proto_logging stats/enums/app/enums.proto
# (android-12.0.0_r1; 14-16 and 21-28 added by android-14.0.0_r1, 29-32 in android-15.0.0_r1 app_enums.proto).
REASONS = dict(enumerate((
    'REASON_UNKNOWN', 'REASON_EXIT_SELF', 'REASON_SIGNALED', 'REASON_LOW_MEMORY', 'REASON_CRASH',
    'REASON_CRASH_NATIVE', 'REASON_ANR', 'REASON_INITIALIZATION_FAILURE', 'REASON_PERMISSION_CHANGE',
    'REASON_EXCESSIVE_RESOURCE_USAGE', 'REASON_USER_REQUESTED', 'REASON_USER_STOPPED', 'REASON_DEPENDENCY_DIED',
    'REASON_OTHER', 'REASON_FREEZER', 'REASON_PACKAGE_STATE_CHANGE', 'REASON_PACKAGE_UPDATED')))
SUBREASONS = dict(enumerate((
    'SUBREASON_UNKNOWN', 'SUBREASON_WAIT_FOR_DEBUGGER', 'SUBREASON_TOO_MANY_CACHED', 'SUBREASON_TOO_MANY_EMPTY',
    'SUBREASON_TRIM_EMPTY', 'SUBREASON_LARGE_CACHED', 'SUBREASON_MEMORY_PRESSURE', 'SUBREASON_EXCESSIVE_CPU',
    'SUBREASON_SYSTEM_UPDATE_DONE', 'SUBREASON_KILL_ALL_FG', 'SUBREASON_KILL_ALL_BG_EXCEPT', 'SUBREASON_KILL_UID',
    'SUBREASON_KILL_PID', 'SUBREASON_INVALID_START', 'SUBREASON_INVALID_STATE', 'SUBREASON_IMPERCEPTIBLE',
    'SUBREASON_REMOVE_LRU', 'SUBREASON_ISOLATED_NOT_NEEDED', 'SUBREASON_CACHED_IDLE_FORCED_APP_STANDBY',
    'SUBREASON_FREEZER_BINDER_IOCTL', 'SUBREASON_FREEZER_BINDER_TRANSACTION', 'SUBREASON_FORCE_STOP',
    'SUBREASON_REMOVE_TASK', 'SUBREASON_STOP_APP', 'SUBREASON_KILL_BACKGROUND', 'SUBREASON_PACKAGE_UPDATE',
    'SUBREASON_UNDELIVERED_BROADCAST', 'SUBREASON_SDK_SANDBOX_DIED', 'SUBREASON_SDK_SANDBOX_NOT_NEEDED',
    'SUBREASON_EXCESSIVE_BINDER_OBJECTS', 'SUBREASON_OOM_KILL', 'SUBREASON_FREEZER_BINDER_ASYNC_FULL',
    'SUBREASON_EXCESSIVE_OUTGOING_BROADCASTS_WHILE_CACHED')))
IMPORTANCE = {100: 'IMPORTANCE_FOREGROUND', 125: 'IMPORTANCE_FOREGROUND_SERVICE', 130: 'IMPORTANCE_PERCEPTIBLE_PRE_26',
              150: 'IMPORTANCE_TOP_SLEEPING_PRE_28', 170: 'IMPORTANCE_CANT_SAVE_STATE_PRE_26',
              200: 'IMPORTANCE_VISIBLE', 230: 'IMPORTANCE_PERCEPTIBLE', 300: 'IMPORTANCE_SERVICE',
              325: 'IMPORTANCE_TOP_SLEEPING', 350: 'IMPORTANCE_CANT_SAVE_STATE', 400: 'IMPORTANCE_CACHED',
              500: 'IMPORTANCE_EMPTY', 1000: 'IMPORTANCE_GONE'}

# field number -> wire type, per message (0 varint, 2 length-delimited)
_TOP = {1: 0, 2: 2}
_PACKAGE = {1: 2, 2: 2}
_USER = {1: 0, 2: 2}
_RECORD = {1: 0, 2: 0, 3: 0, 4: 0, 5: 2, 6: 0, 7: 0, 8: 0, 9: 0, 10: 0, 11: 0, 12: 0, 13: 0, 14: 2, 15: 2, 16: 2}
_INT32 = {1, 2, 3, 4, 6, 7, 8, 9, 10}


def _varint(data, pos):
    result = shift = 0
    while True:
        if pos >= len(data):
            raise ValueError('varint runs past the end')
        byte = data[pos]
        pos += 1
        if shift == 63 and byte > 1:
            raise ValueError('varint exceeds 64 bits')
        result |= (byte & 0x7f) << shift
        shift += 7
        if not byte & 0x80:
            return result, pos


def fields(data, known):
    """Read the varints and length-delimited fields in the exit store schema."""
    out, pos = [], 0
    while pos < len(data):
        tag, pos = _varint(data, pos)
        field, wire = tag >> 3, tag & 7
        if not 1 <= field < 1 << 29:
            raise ValueError('invalid field number')
        if field in known and known[field] != wire:
            raise ValueError('incorrect wire type')
        if wire == 0:
            value, pos = _varint(data, pos)
        elif wire == 2:
            length, pos = _varint(data, pos)
            value, pos = data[pos:pos + length], pos + length
        else:
            raise ValueError(f'unsupported wire type {wire} at offset {pos}')
        if pos > len(data):
            raise ValueError('field runs past the end')
        if field in known:
            out.append((field, value))
    return out


def _signed(value):
    return value - (1 << 64) if value >= 1 << 63 else value


def _text(value):
    return value.decode('utf-8', errors='replace') if isinstance(value, (bytes, bytearray)) else ''


def decode_record(data):
    """Decode the signed int32 fields and the int64 timestamp."""
    return {f: _signed(v) if f in _INT32 or f == 13 else v for f, v in fields(data, _RECORD)}


def read_store(data):
    """(last_update_ms, [(package, container_uid, raw_record_bytes)])."""
    top = fields(data, _TOP)
    last_update, out = 0, []
    for field, value in top:
        if field == 1:
            last_update = _signed(value)
            continue
        try:
            pkg = fields(value, _PACKAGE)
        except ValueError as ex:  # the message is delimited but its contents are not: keep the siblings
            logfunc(f'Process Exit Info: a Package message not read: {type(ex).__name__}')
            continue
        name = next((_text(v) for f, v in pkg if f == 1), '')
        for _, user_bytes in (p for p in pkg if p[0] == 2):
            try:
                user = fields(user_bytes, _USER)
            except ValueError as ex:
                logfunc(f'Process Exit Info: a User message not read: {type(ex).__name__}')
                continue
            uid = next((v for f, v in user if f == 1), 0)
            uid = _signed(uid)
            out.extend((name, uid, raw) for f, raw in user if f == 2)
    return last_update, out


def _utc(ms):
    """UTC time of a millisecond value; blank, and logged, when it is out of range."""
    if not ms:
        return ''
    try:
        return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(milliseconds=ms)
    except (ValueError, OverflowError, OSError):
        logfunc(f'Process Exit Info: time {ms} ms is out of range; left blank')
        return ''


def _records(context, label):
    """Return records grouped by source, package and container UID, plus all matched paths."""
    found, sources = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        sources.append(file_found)
        try:
            with open(file_found, 'rb') as handle:
                last_update, raws = read_store(handle.read())
        except (ValueError, OSError) as ex:
            logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
            continue
        decoded = []
        for index, (pkg, uid, raw) in enumerate(raws, 1):
            try:
                decoded.append((relative, pkg, uid, decode_record(raw)))
            except ValueError as ex:
                logfunc(f'{label}: {relative} record {index} not read: {type(ex).__name__}')
        logfunc(f'{label}: {relative}: {len(decoded)} records, last written {_utc(last_update)}')
        found.extend(decoded)
    return found, sources


@artifact_processor
def processExitRecords(context):
    data_headers = (('Exit Time', 'datetime'), 'Android User', 'Package', 'Process', 'PID', 'Reason (as stored)',
                    'Reason (AOSP)', 'Sub-reason (as stored)', 'Sub-reason (AOSP)', 'Importance (as stored)',
                    'Importance (AOSP)', 'Status (as stored)', 'Description', 'PSS (kB)', 'RSS (kB)', 'Real UID',
                    'Package UID', 'Defining UID', 'Container UID (as stored)', 'Connection Group',
                    'Process State Summary (hex)', 'Trace File')
    found, sources = _records(context, 'Process Exit Info - Records')
    if len(sources) > 1:
        data_headers += ('Source File',)
    data_list = []
    for relative, pkg, uid, rec in found:
        reason, sub, imp = rec.get(7, 0), rec.get(8, 0), rec.get(10, 0)
        state = rec.get(15, b'')
        data_list.append((_utc(rec.get(13, 0)), rec.get(3, 0) // 100_000, pkg, _text(rec.get(5)), rec.get(1, 0),
                          reason,
                          REASONS.get(reason, ''), sub, SUBREASONS.get(sub, ''), imp, IMPORTANCE.get(imp, ''),
                          rec.get(9, 0), _text(rec.get(14)), rec.get(11, 0), rec.get(12, 0), rec.get(2, 0),
                          rec.get(3, 0), rec.get(4, 0), uid, rec.get(6, 0),
                          state.hex() if state else '', _text(rec.get(16)))
                         + ((relative,) if len(sources) > 1 else ()))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def processExitByPackage(context):
    data_headers = (('Last Exit', 'datetime'), ('First Exit', 'datetime'), 'Package', 'Container UID (as stored)',
                    'Exit Records', 'Exits by Reason', 'Process Names', 'Android User')
    found, sources = _records(context, 'Process Exit Info - By Package')
    if len(sources) > 1:
        data_headers += ('Source File',)
    groups = collections.defaultdict(list)
    for relative, pkg, uid, rec in found:
        groups[(relative, pkg, uid)].append(rec)
    data_list = []
    for (relative, pkg, uid), recs in groups.items():
        times = [t for t in (_utc(r.get(13, 0)) for r in recs) if t != '']
        by_reason = collections.Counter(REASONS.get(r.get(7, 0)) or str(r.get(7, 0)) for r in recs)
        users = sorted({r.get(3, 0) // 100_000 for r in recs})
        data_list.append((max(times) if times else '', min(times) if times else '', pkg, uid, len(recs),
                          '; '.join(f'{name} {n}' for name, n in by_reason.most_common()),
                          ', '.join(sorted({_text(r.get(5)) for r in recs})), ', '.join(map(str, users)))
                         + ((relative,) if len(sources) > 1 else ()))
    return data_headers, data_list, '\n'.join(sources)
