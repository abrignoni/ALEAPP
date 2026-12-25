# pylint: disable=W0702
__artifacts_v2__ = {
    "get_torrentResumeinfo": {
        "name": "torrentResumeinfo",
        "description": "Parses .resume files: the file path, an info hash (SHA-1 of the bencoded info "
                       "dictionary, computed by this parser) and the other keys as text.",
        "author": "@abrignoni",
        "creation_date": "2023-03-26",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "A file that cannot be read as a bencoded dictionary with text keys, or whose info "
                 "value is not a dictionary, is named in the run log and produces no row. The pieces "
                 "key is left out. Byte values are shown as Python literals. The creation date is "
                 "read as Unix seconds and shown in UTC; one that cannot be converted is shown as "
                 "stored; no source for that unit is cited here.",
        "paths": ('*/*.resume',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "download",
        "multiline_columns": ['Data'],
    }
}

import bencoding
import hashlib
import datetime

from bencoding.decoder import DecoderError

from scripts.ilapfuncs import artifact_processor, logfunc


def timestampcalc(timevalue):
    timestamp = (datetime.datetime.fromtimestamp(int(timevalue), datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S'))
    return timestamp


def _read(file_found):
    """The info hash and the other keys, one per line, of a bencoded .resume file."""
    with open(file_found, 'rb') as f:
        decodedDict = bencoding.bdecode(f.read())
    if not isinstance(decodedDict, dict):
        raise ValueError('not a bencoded dictionary')

    lines = []
    try:
        infohash = hashlib.sha1(bencoding.bencode(decodedDict[b"info"])).hexdigest()
    except:
        infohash = ''

    for key, value in decodedDict.items():
        if key.decode() == 'info':
            for x, y in value.items():
                if x == b'pieces':
                    pass
                else:
                    xs = x.decode()
                    lines.append(f'{xs}: {y}')
        elif key.decode() == 'pieces':
            pass
        elif key.decode() == 'creation date':
            try:
                created = timestampcalc(value)
            except (OSError, OverflowError, TypeError, ValueError):
                created = value
            lines.append(f'creation date: {created}')
        else:
            lines.append(f'{key.decode()}: {value}') #add if value is binary decode
    return infohash, '\n'.join(lines)


@artifact_processor
def get_torrentResumeinfo(context):
    files_found = context.get_files_found()

    data_list = []
    sources = []
    for file_found in files_found:
        file_found = str(file_found)

        try:
            infohash, data = _read(file_found)
        except (DecoderError, OSError, TypeError, ValueError, AttributeError, OverflowError) as ex:
            logfunc(f'Could not read {context.get_relative_path(file_found)}: {ex}')
            continue
        data_list.append((context.get_relative_path(file_found), infohash, data))
        sources.append(file_found)

    data_headers = ('File', 'InfoHash', 'Data')
    return data_headers, data_list, '\n'.join(sources)
