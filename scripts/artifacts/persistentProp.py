__artifacts_v2__ = {
    "get_persistentProp": {
        "name": "Persistent Properties - Matched Text Observations",
        "description": "Reports the boot reason entries of persistent_properties (persist.sys.boot.reason.history and persist.sys.boot.reason): "
                       "read from the protobuf store when the file is one, otherwise text lines selected by the existing reboot-like "
                       "prefix rules. The last comma field is converted using the Unix-seconds rule when representable; raw text and "
                       "conversion status are retained.",
        "author": "@abrignoni, @AlexisBrignoni, Codex, @danjethh, @G33KF, Claude",
        "creation_date": "2021-08-18",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Device Information",
        "notes": "These are the platform's kept boot reason texts, not proof of a reboot, wipe, event completion or ownership: an entry "
                 "says that the platform kept that text at a start, not why the start happened. Two readings share the columns. (1) When"
                 " the file is a persistent property store (a protobuf file written by init: a repeated record with the property name as"
                 " field 1 and the value as field 2), it is decoded directly. One row is written for each line of "
                 "persist.sys.boot.reason.history and one for a non-empty persist.sys.boot.reason. Event is the entry without its epoch,"
                 " Raw Timestamp Text is the last number of a history entry, Timestamp is that number read as seconds since the Unix "
                 "epoch when it falls between 2009 and 2100 (bootstat writes time(nullptr), seconds since the Unix epoch, after the "
                 "reason; Android source system/core/bootstat/bootstat.cpp at 96c5b81) and blank otherwise, and Input Line Ordinal is "
                 "blank. Property, Reason (the text before the first comma), Subreason (the text between the first comma and the epoch),"
                 " Position (0 for the first line stored; bootstat inserts each new entry at the front, so 0 is the entry written last. "
                 "The epoch is the device clock when bootstat ran; on one of 19 corpus keys the epoch of position 0 is older than the "
                 "two after it.) and factory_reset Reason Present ('yes' when the text factory_reset appears anywhere in the entry, "
                 "ignoring case, 'no' otherwise) are filled for these rows only. 'no' says only that the stored entries do not contain "
                 "the word: bootstat keeps at most 4 history entries (2 to 4 in the files tested), so an older reset is not expected in "
                 "it. A file cut inside a record gives the records before the cut and a log line. (2) A file that does not start with "
                 "such a record, or a store with no boot reason entry, is read as text with the earlier rules: the three independent "
                 "selectors and the Unix-seconds assumption are retained, matched text is stripped UTF-8 replacement-decoded text (not "
                 "reversible original bytes), Input Line Ordinal follows text-loader iteration, not chronology, and the columns added "
                 "for the store reading are blank. The earlier reading used only (2) on every file and gave no row on the two Android 16"
                 " files tested, where reading (1) gives 2 and 3. Invalid or unrepresentable timestamps retain a blank date and their "
                 "raw text. Source paths include actual contributors only; Source File is added only when rows combine distinct "
                 "evidence-relative origins.\n"
                 "Evidence tiers. Data-proven on two Samsung full file system extractions (Android 16): the history property held 2 and "
                 "3 entries, each dated within 2 days before the date of the extraction, with the reasons 'reboot', "
                 "'reboot,userrequested' and 'reboot,device_locked_3days'; persist.sys.boot.reason was empty on both; no entry in those "
                 "two files contains factory_reset. The counts equal a count of the history lines read by a separate protobuf walk. "
                 "Data-proven on 19 corpus keys (Android 10 to 17; Samsung, Google Pixel, Xiaomi POCO and an emulator): 2 to 5 rows per "
                 "key, equal on every key to an independent walk of the protobuf records; pixel3_a11 (Android 11) holds a "
                 "reboot,factory_reset history entry with an epoch, decoded with factory_reset Reason Present yes; samsungs20_a13 holds "
                 "a non-empty persist.sys.boot.reason, reported with no epoch. On these keys the earlier text reading gave rows on 4 "
                 "keys only, and every row it found is also given by the store reading. Constructed only: a history entry without an "
                 "epoch, text and out-of-range epochs, a cut file and a file that is not a store. Not examined: a store with another "
                 "record layout.",
        "paths": ('*/property/persistent_properties',),
        "output_types": "standard",
        "artifact_icon": "info-circle",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 3 rows",
            "anne_a15": "Android 15 | 4 rows",
            "cookbook_a11": "Android 11 | 3 rows",
            "emu_a15_oss_v17": "Android 15 | 3 rows",
            "falken_a326u_a13": "Android 13 | 3 rows",
            "galaxys10_a10": "Android 10 | 3 rows",
            "hc_pixel8pro_a16": "Android 16 | 3 rows",
            "hc_pixel8pro_a17": "Android 17 | 3 rows",
            "hickman_a13": "Android 13 | 3 rows",
            "kevin_pocox7_a15": "Android 15 | 3 rows",
            "pixel3_a11": "Android 11 | 3 rows",
            "pixel7a_a14": "Android 14 | 2 rows",
            "russell_pixel6a_a13": "Android 13 | 3 rows",
            "s20fe_a13": "Android 13 | 3 rows",
            "samsunga53_a14": "Android 14 | 3 rows",
            "samsungs20_a13": "Android 13 | 5 rows",
            "sharon_a13": "Android 13 | 3 rows",
            "sharon_a14": "Android 14 | 3 rows",
            "userb2_a13": "Android 13 | 2 rows",
            "emu_a15_reset_known_20261116": "Android 15 | 2 rows (known data; one reboot,factory_reset entry in the same second as the factory_reset file; wipe by the mint record)",
        },
    },
    "persistentPropertiesAll": {
        "name": "Persistent Properties - Store Records",
        "description": "Name and value records of the persistent property store (persistent_properties) that init "
                       "keeps across reboots",
        "author": "@G33KF, Claude",
        "creation_date": "2026-12-03",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Device Information",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 97 rows",
            "hickman_a13": "Android 13 | 223 rows",
            "pixel3_a11": "Android 11 | 58 rows",
            "pixel3_a12": "Android 12 | 85 rows",
            "pixel7a_a14": "Android 14 | 191 rows",
            "samsunga53_a14": "Android 14 | 177 rows",
            "userb2_a13": "Android 13 | 140 rows",
        },
        "notes": "One row per named record of the store, read with android_boot_reason.read_persistent_properties, "
                 "the reader of Persistent Properties - Matched Text Observations (a repeated record, name = field 1, "
                 "value = field 2); a record with no name is skipped. Property and Value are shown as stored, decoded "
                 "as UTF-8 with replacement, so bytes that are not UTF-8 show as the replacement character; their "
                 "meaning is the owner's of each property and is not interpreted here. Record Order is the position "
                 "of the record among the named records of the file: it is not chronological and the file is not "
                 "sorted by name. The store has no time field of its own, but some values hold times, such as those "
                 "of persist.sys.boot.reason.history, which Persistent Properties - Matched Text Observations dates. "
                 "The boot reason records are also reported, split into entries and dated, by Persistent "
                 "Properties - Matched Text Observations, and persist.sys.device_provisioned and the "
                 "persist.sys.setupwizard records by Setup Flags, which reads the same file; here they are "
                 "the raw records among the others. A file that is not a store gives no rows here and is left to "
                 "Persistent Properties - Matched Text Observations, which reads it as text. The first 16 MiB of a "
                 "file are read, and the reader keeps the first 1 MiB of a value (the longest on the public images "
                 "in sample_data is 85 characters) and stops after 200000 records, with a log line. Each file that "
                 "gives rows is listed among the source paths and numbers its records from 1; a Source File column "
                 "names the file of each row when more than one file gives rows. "
                 "The same record layout was also seen on a private sample.",
        "paths": ('*/property/persistent_properties',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
    },
}

import datetime
import json

from scripts import android_boot_reason as boot
from scripts.ilapfuncs import artifact_processor, logfunc

MAX_FILE_BYTES = 16 * 1024 * 1024
STORE_COLUMNS = 5     # Property, Reason, Subreason, Position, factory_reset Reason Present


def _matched_observation(raw, description, clean, ordinal, relative, branch):
    try:
        timestamp = datetime.datetime.fromtimestamp(int(raw), datetime.timezone.utc)
        status = 'Converted by existing Unix-seconds rule'
    except (ValueError, OverflowError, OSError) as error:
        timestamp = ''
        status = f'Not converted ({type(error).__name__})'
        source = json.dumps(relative[:240], ensure_ascii=True)
        if len(relative) > 240:
            source += ' [truncated]'
        logfunc(f'Persistent properties: timestamp not converted at {source}; input line ordinal {ordinal}; branch {branch} ({type(error).__name__})')
    return timestamp, raw, description, status, ordinal, clean


def _load_store(file_found, relative):
    """The records of a persistent property store (read from its first MAX_FILE_BYTES), or None when the file
    cannot be read, is empty or is not a store."""
    try:
        with open(file_found, 'rb') as handle:
            data = handle.read(MAX_FILE_BYTES)
    except OSError as error:
        logfunc(f'Persistent properties: {relative} could not be read: {type(error).__name__}')
        return None
    if not data:
        return None
    try:
        records, warning = boot.read_persistent_properties(data)
    except boot.StoreError:
        return None
    if warning:
        logfunc(f'Persistent properties: {relative}: {warning}')
    return records


def _read_store(file_found, relative):
    """The boot reason rows of a file that is a persistent property store, or None when it is not one."""
    records = _load_store(file_found, relative)
    if records is None:
        return None
    rows = []
    for item in boot.rows_from_records(records):
        status = ('Converted by Unix-seconds rule (2009 to 2100)' if item.moment else
                  'Not converted (no epoch, or outside 2009 to 2100)' if item.epoch_text else 'No epoch in the entry')
        event = item.entry[:-len(item.epoch_text)].rstrip(', ') if item.epoch_text and item.entry.endswith(item.epoch_text) else item.entry
        rows.append((item.moment if item.moment else '', item.epoch_text, event, status, '', item.entry,
                     item.property, item.reason, item.subreason, item.position, 'yes' if item.factory_reset else 'no'))
    return rows


@artifact_processor
def get_persistentProp(context):
    files_found = context.get_files_found()

    data_list = []
    contributors = []
    origins = []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('persistent_properties'):
            continue  # Skip all other files

        relative = context.get_relative_path(file_found)
        first_row = len(data_list)
        store_rows = _read_store(file_found, relative)
        if store_rows:
            data_list.extend(store_rows)
        else:
            with open(file_found, 'r', encoding='utf-8', errors='replace') as f:
                for ordinal, line in enumerate(f, 1):
                    clean = line.strip()
                    if clean.startswith('persist.sys.boot.reason.historyDreboot'):
                        parts = clean.split(',')
                        description = parts[0]
                        data_list.append(_matched_observation(parts[-1], description, clean, ordinal, relative, 'history') + ('',) * STORE_COLUMNS)

                    if clean.startswith('reboot,factory_reset,'):
                        parts = clean.split(',')
                        description = parts[0] + ' ' + parts[1]
                        data_list.append(_matched_observation(parts[-1], description, clean, ordinal, relative, 'factory-reset') + ('',) * STORE_COLUMNS)

                    if clean.startswith('reboot'):
                        parts = clean.split(',')
                        if len(parts) == 2:
                            description = parts[0]
                            data_list.append(_matched_observation(parts[-1], description, clean, ordinal, relative, 'reboot') + ('',) * STORE_COLUMNS)

        count = len(data_list) - first_row
        origins.extend([relative] * count)
        if count and relative not in contributors:
            contributors.append(relative)

    data_headers = (('Timestamp', 'datetime'), 'Raw Timestamp Text', 'Event',
                    'Timestamp Conversion Status', 'Input Line Ordinal',
                    'Matched Text (replacement decoded)', 'Property', 'Reason', 'Subreason', 'Position',
                    'factory_reset Reason Present')
    if len(contributors) > 1:
        data_headers += ('Source File',)
        data_list = [row + (origin,) for row, origin in zip(data_list, origins)]
    return data_headers, data_list, '\n'.join(contributors)


@artifact_processor
def persistentPropertiesAll(context):
    data_list = []
    contributors = []
    origins = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        records = _load_store(file_found, relative)
        if not records:
            continue
        contributors.append(relative)
        origins.extend([relative] * len(records))
        data_list.extend((record.name, record.value, order) for order, record in enumerate(records, 1))

    data_headers = ('Property', 'Value', 'Record Order')
    if len(contributors) > 1:
        data_headers += ('Source File',)
        data_list = [row + (origin,) for row, origin in zip(data_list, origins)]
    return data_headers, data_list, '\n'.join(contributors)
