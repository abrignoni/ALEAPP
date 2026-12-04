__artifacts_v2__ = {
    "packageUsage": {
        "name": "Package Usage - Last Use by Reason",
        "description": "Per package, the last time the package manager recorded a use of it for each use reason in "
                       "package-usage.list",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Format from PackageUsage.java (AOSP android-12.0.0_r1, services/core/java/com/android/server/pm): "
                 "the header PACKAGE_USAGE__VERSION_1, then one line per package with the name and one time per "
                 "use reason (8 of them), in milliseconds of the device clock; 0 means no use recorded for that "
                 "reason. A file without that header (the older version 0 format, which no public image held) is "
                 "logged and not read. One row per package and reason whose time is not 0. The platform stops reading "
                 "at the first line with the wrong number of times; "
                 "this module logs such a line and keeps its times by position. Reason names the index after the "
                 "PackageManager.NOTIFY_PACKAGE_USE_* constants (0 activity, 1 service, 2 foreground service, 3 "
                 "broadcast receiver, 4 content provider, 5 backup, 6 cross package, 7 instrumentation); an index "
                 "past 7 has no name. A row is the last time a platform component told the package manager the "
                 "package was used for that reason; it is not a launch log and does not say that a person opened "
                 "the app. Background writes are at least 30 minutes apart, so uses after the last write are "
                 "absent. Every public image held the version 1 format. Run on the seven public images (sample_data); "
                 "vendor builds other than Samsung are unverified.",
        "paths": ('*/system/package-usage.list',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | 497 rows",
            "pixel3_a12": "Android 12 | 619 rows",
            "hickman_a13": "Android 13 | 696 rows",
            "userb2_a13": "Android 13 | 453 rows",
            "samsunga53_a14": "Android 14 | 762 rows",
            "pixel7a_a14": "Android 14 | 707 rows",
            "galaxys10_a10": "Android 10 | 700 rows",
        },
    },
    "packageDynamicCode": {
        "name": "Dynamic Code Loading - Loaded Files",
        "description": "Dex and native code files loaded from outside an installed APK, per owning package, user and "
                       "loading package, from package-dcl.list",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Format from PackageDynamicCodeLoading.java (AOSP android-12.0.0_r1, "
                 "services/core/java/com/android/server/pm/dex): the header DCL1, a 'P:<package>' line per owning "
                 "package, then per file "
                 "'<type>:<user>:<loading packages>:<path>'. The path is unescaped as the source defines; a path "
                 "with an escape the source rejects is kept as stored and logged. File Type D is FILE_TYPE_DEX and "
                 "N FILE_TYPE_NATIVE; another letter is kept as stored. A malformed line, or a record with no loading package, is logged and skipped "
                 "while the other lines are read; the platform instead rejects the whole file, so the records of "
                 "such a file may not have been in force on the device. One row per owning package, file and "
                 "loading package. The store holds no time: a row says the load happened at some point before the "
                 "file was written. DynamicCodeLogger drops a record whose file it can no longer hash. A row does "
                 "not say the file is malicious, that it still exists or what it contained. Dex Usage (Legacy) "
                 "reads the secondary dex records of package-dex-usage.list, which overlap the D records here. "
                 "The store holds no time, so the artifact is not on the timeline. Run on the seven public images "
                 "(sample_data); vendor builds other than Samsung are unverified.",
        "paths": ('*/system/package-dcl.list',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "cpu",
        "sample_data": {
            "pixel3_a11": "Android 11 | 355 rows",
            "pixel3_a12": "Android 12 | 896 rows",
            "hickman_a13": "Android 13 | 250 rows",
            "userb2_a13": "Android 13 | 137 rows",
            "samsunga53_a14": "Android 14 | 35 rows",
            "pixel7a_a14": "Android 14 | 673 rows",
            "galaxys10_a10": "Android 10 | 124 rows",
        },
    },
    "packageDiskStats": {
        "name": "Disk Stats - App Sizes at Last Query",
        "description": "Per package of the primary user, code, data and cache sizes the disk statistics service "
                       "measured, with the time of that measurement",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Format from DiskStatsFileLogger.java (AOSP android-12.0.0_r1, "
                 "services/core/java/com/android/server/storage): queryTime (System.currentTimeMillis()), the arrays "
                 "packageNames, appSizes, "
                 "appDataSizes and cacheSizes (one entry per package, primary user only) and device totals, which "
                 "are not reported. One row per package. The source does not name the size unit, so the columns "
                 "say as stored. The file is one snapshot: a row shows the package was present for the primary "
                 "user at Query Time, not at the extraction. Arrays of unequal length are logged and read up to "
                 "the shortest. The diskstats service dump of a bug report prints the same lists (Bug Report - "
                 "Package Sizes in bugreportSecurityStorage). Run on the seven public images (sample_data); vendor "
                 "builds other than Samsung are unverified.",
        "paths": ('*/system/diskstats_cache.json',),
        "output_types": "standard",
        "artifact_icon": "hard-drive",
        "sample_data": {
            "pixel3_a11": "Android 11 | 311 rows",
            "pixel3_a12": "Android 12 | 317 rows",
            "hickman_a13": "Android 13 | 345 rows",
            "userb2_a13": "Android 13 | 299 rows",
            "samsunga53_a14": "Android 14 | 483 rows",
            "pixel7a_a14": "Android 14 | 366 rows",
            "galaxys10_a10": "Android 10 | 444 rows",
        },
    },
}

import datetime
import json
import re

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

# PackageManager.NOTIFY_PACKAGE_USE_*, in the order of their values 0 to 7
_REASONS = ('activity', 'service', 'foreground service', 'broadcast receiver', 'content provider', 'backup',
            'cross package', 'instrumentation')
_DCL_LINE = re.compile(r'([A-Z]):([0-9]+):([^:]*):(.+)')
_DCL_TYPES = {'D': 'D (dex)', 'N': 'N (native)'}
_ESCAPES = {'\\': '\\', 'n': '\n', 'r': '\r'}


def _lines(context, label):
    """(path, relative path, lines) of each file found, split at line feeds only (splitlines would also split at
    characters such as U+2028 inside a value)."""
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, encoding='utf-8') as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError) as ex:
            logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
            continue
        lines = text.split('\n')
        if text.endswith('\n'):
            lines.pop()
        yield file_found, relative, lines


def _ms(value):
    try:
        number = int(value)
        return datetime.datetime.fromtimestamp(number / 1000, datetime.timezone.utc) if number > 0 else None
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def unescape(path):
    """PackageDynamicCodeLoading.unescape; raises ValueError where the source raises IOException."""
    out, i = [], 0
    while i < len(path):
        char = path[i]
        if char == '\\':
            if i + 1 >= len(path) or path[i + 1] not in _ESCAPES:
                raise ValueError(f'bad escape at {i}')
            out.append(_ESCAPES[path[i + 1]])
            i += 2
            continue
        out.append(char)
        i += 1
    return ''.join(out)


@artifact_processor
def packageUsage(context):
    data_headers = (('Last Use', 'datetime'), 'Package', 'Reason', 'Reason Index (as stored)')
    label = 'Package Usage'
    data_list, sources = [], []
    for path, relative, lines in _lines(context, label):
        if not lines or lines[0] != 'PACKAGE_USAGE__VERSION_1':
            logfunc(f'{label}: {relative}: header is not PACKAGE_USAGE__VERSION_1, not read')
            continue
        rows = []
        for number, line in enumerate(lines[1:], 2):
            if not line.strip():
                continue
            tokens = line.split(' ')
            if len(tokens) != 9:
                logfunc(f'{label}: {relative} line {number}: {len(tokens) - 1} times, read by position')
            for index, value in enumerate(tokens[1:]):
                when = _ms(value)
                if when is None:
                    if value != '0':
                        logfunc(f'{label}: {relative} line {number}: time {value!r} not a positive integer')
                    continue
                rows.append((when, tokens[0], _REASONS[index] if index < len(_REASONS) else '', index))
        if rows:
            sources.append(path)
        data_list += rows
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def packageDynamicCode(context):
    data_headers = ('Android User', 'Owning Package', 'File Type', 'Loading Package', 'File Path')
    label = 'Dynamic Code Loading'
    data_list, sources = [], []
    for path, relative, lines in _lines(context, label):
        if not lines or lines[0] != 'DCL1':
            logfunc(f'{label}: {relative}: header {lines[:1]!r} is not DCL1, not read')
            continue
        rows = []
        owner = None
        for number, line in enumerate(lines[1:], 2):
            if line.startswith('P:'):
                owner = line[2:] or None  # a bare 'P:' names no owner: the records after it are malformed
                continue
            match = _DCL_LINE.fullmatch(line)
            if not match or owner is None:
                if line:
                    logfunc(f'{label}: {relative} line {number}: malformed, skipped')
                continue
            kind, user, loaders, stored = match.groups()
            try:
                file_path = unescape(stored)
            except ValueError:
                logfunc(f'{label}: {relative} line {number}: path with an escape the source rejects, kept as stored')
                file_path = stored
            names = [name for name in loaders.split(',') if name]
            if not names:
                logfunc(f'{label}: {relative} line {number}: no loading package, skipped')
                continue
            for loader in names:
                rows.append((user, owner, _DCL_TYPES.get(kind, kind), loader, file_path))
        if rows:
            sources.append(path)
        data_list += rows
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def packageDiskStats(context):
    data_headers = (('Query Time', 'datetime'), 'Package', 'App Size (as stored)', 'App Data Size (as stored)',
                    'Cache Size (as stored)')
    label = 'Disk Stats'
    data_list, sources = [], []
    for path, relative, lines in _lines(context, label):
        try:
            doc = json.loads('\n'.join(lines))
            names = doc['packageNames']
            arrays = [doc.get(key) or [] for key in ('appSizes', 'appDataSizes', 'cacheSizes')]
        except (ValueError, KeyError, TypeError) as ex:
            logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
            continue
        if not all(isinstance(value, list) for value in [names] + arrays):
            logfunc(f'{label}: {relative} not read: packageNames or a size field is not a list')
            continue
        if len({len(names)} | {len(a) for a in arrays}) > 1:
            logfunc(f'{label}: {relative}: arrays of unequal length, read up to the shortest')
        query = doc.get('queryTime')
        # a JSON integer only: true would read as 1 ms and 1.5 would be truncated
        query = (_ms(query) if type(query) is int else None) or ''  # pylint: disable=unidiomatic-typecheck
        rows = [(query, name, app, data, cache) for name, app, data, cache in zip(names, *arrays)]
        if rows:
            sources.append(path)
        data_list += rows
    return data_headers, data_list, '\n'.join(sources)
