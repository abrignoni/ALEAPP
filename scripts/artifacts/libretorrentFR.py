__artifacts_v2__ = {
    "get_libretorrentFR": {
        "name": "LibretorrentFR",
        "description": "Parses torrent fast-resume data (info hash, name, save path, total downloaded and uploaded counters) from the LibreTorrent libretorrent.db.",
        "author": "@abrignoni",
        "creation_date": "2023-09-15",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "The two FastResume columns are read by position over 'SELECT * from FastResume'; "
                 "the first column is reported as the info hash and the second is decoded as "
                 "bencoded data. The app version and data this order was taken from are not "
                 "recorded, and it may not hold on other versions. In Length - Path the path is the "
                 "components of each listed file's path joined with '/'. Key - Value leaves out "
                 "trackers, pieces, peers, peers6, banned_peers, banned_peers6, mapped_files, "
                 "piece_priority, file_priority, info-hash and info-hash2. Total Downloaded and "
                 "Total Uploaded are the bencoded total_downloaded and total_uploaded values "
                 "reported as stored; the unit is not established.",
        "paths": ('*/libretorrent.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "download",
        "multiline_columns": ['Length - Path', 'Key - Value'],
    }
}

import bencoding

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly


@artifact_processor
def get_libretorrentFR(context):
    files_found = context.get_files_found()

    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('libretorrent.db'):
            source_path = file_found
            break

    data_list = []
    if source_path:
        db = open_sqlite_db_readonly(source_path)
        cursor = db.cursor()
        cursor.execute('SELECT * from FastResume')
        all_rows = cursor.fetchall()
        db.close()

        for row in all_rows:
            torrentihash = row[0]
            encoded_data = row[1]
            decodedDict = bencoding.bdecode(encoded_data)

            torrentname = spath = iname = tdown = tup = ''
            listed = []
            others = []
            for key, value in decodedDict.items():
                if key == b'info':
                    for ikey, ivalue in value.items():
                        if ikey == b'name':
                            torrentname = ivalue.decode()
                        if ikey == b'files':
                            for files in ivalue:
                                lenghtf = pathf = ''
                                for iikey, iivalue in files.items():
                                    if iikey == b'length':
                                        lenghtf = iivalue
                                    if iikey == b'path':
                                        pathf = '/'.join(part.decode('utf-8', 'backslashreplace') for part in iivalue)
                                listed.append(f'Length: {lenghtf} Path: {pathf}')
                elif key == b'save_path':
                    spath = value.decode()
                elif key == b'name':
                    iname = value.decode()
                elif key == b'total_downloaded':
                    tdown = value
                elif key == b'total_uploaded':
                    tup = value
                elif key in (b'trackers', b'pieces', b'peers', b'banned_peers', b'banned_peers6',
                             b'peers6', b'mapped_files', b'piece_priority', b'file_priority',
                             b'info-hash', b'info-hash2'):
                    pass
                else:
                    if isinstance(value, int):
                        pass
                    elif isinstance(value, list):
                        value = str(value)
                    else:
                        value = value.decode()
                    others.append(f'{key.decode()}: {value}')

            data_list.append((torrentihash, torrentname, spath, iname, tdown, tup,
                              '\n'.join(listed), '\n'.join(others)))

    data_headers = ('Torrent InfoHash', 'Torrent Name', 'Save Path', 'Name', 'Total Downloaded', 'Total Uploaded', 'Length - Path', 'Key - Value')
    return data_headers, data_list, source_path
