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
        "notes": "The pieces key is left out. Byte values are shown as Python literals. The creation "
                 "date is read as Unix seconds and shown in UTC; no source for that unit is cited here.",
        "paths": ('*/*.resume',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "download",
        "multiline_columns": ['Data'],
    }
}

import bencoding
import hashlib
import datetime

from scripts.ilapfuncs import artifact_processor


def timestampcalc(timevalue):
    timestamp = (datetime.datetime.fromtimestamp(int(timevalue), datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S'))
    return timestamp


@artifact_processor
def get_torrentResumeinfo(context):
    files_found = context.get_files_found()

    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        source_path = file_found

        with open(file_found, 'rb') as f:
            decodedDict = bencoding.bdecode(f.read())

        lines = []
        try:
            infoh= hashlib.sha1(bencoding.bencode(decodedDict[b"info"])).hexdigest()
            infohash = infoh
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
                lines.append(f'creation date: {timestampcalc(value)}')
            else:
                lines.append(f'{key.decode()}: {value}') #add if value is binary decode

        data_list.append((context.get_relative_path(file_found),infohash,'\n'.join(lines)))

    data_headers = ('File', 'InfoHash', 'Data')
    return data_headers, data_list, source_path
