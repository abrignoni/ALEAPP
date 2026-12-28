__artifacts_v2__ = {
    "get_bittorrentClientpref": {
        "name": "BitTorrent Prefs",
        "description": "Parses BitTorrent client preferences (key, value and text; the BornOn value is read as Unix milliseconds and shown as UTC) from the com.bittorrent.client preferences XML.",
        "author": "@abrignoni",
        "creation_date": "2023-03-26",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "None of the 24 images in sample_data holds the com.bittorrent.client package; they are checked absences.",
        "paths": ('*/com.bittorrent.client/shared_prefs/com.bittorrent.client_preferences.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "download",
        "sample_data": {
            "anne_a15": "Android 15 | no com.bittorrent.client package in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | no com.bittorrent.client package in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | no com.bittorrent.client package in the file listing, 0 rows",
            "emu_a15_oss2_v3": "Android 15 | no com.bittorrent.client package in the file listing, not run",
            "emu_a15_oss_v17": "Android 15 | no com.bittorrent.client package in the file listing, 0 rows",
            "emu_a15_oss_v6": "Android 15 | no com.bittorrent.client package in the file listing, not run",
            "emu_a15_oss_v9": "Android 15 | no com.bittorrent.client package in the file listing, not run",
            "galaxys10_a10": "Android 10 | no com.bittorrent.client package in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | no com.bittorrent.client package in the file listing, not run",
            "hc_pixel8pro_a17": "Android 17 | no com.bittorrent.client package in the file listing, 0 rows",
            "hickman_a13": "Android 13 | no com.bittorrent.client package in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | no com.bittorrent.client package in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | no com.bittorrent.client package in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | no com.bittorrent.client package in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | no com.bittorrent.client package in the file listing, 0 rows",
            "russell_a14": "Android 14 | no com.bittorrent.client package in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | no com.bittorrent.client package in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | no com.bittorrent.client package in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | no com.bittorrent.client package in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | no com.bittorrent.client package in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | no com.bittorrent.client package in the file listing, 0 rows",
            "sharon_a13": "Android 13 | no com.bittorrent.client package in the file listing, 0 rows",
            "sharon_a14": "Android 14 | no com.bittorrent.client package in the file listing, 0 rows",
            "userb2_a13": "Android 13 | no com.bittorrent.client package in the file listing, 0 rows",
        },
    }
}

import datetime
import re
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, abxread, checkabx, logfunc


def timestampcalc(timevalue):
    timestamp = (datetime.datetime.fromtimestamp(int(timevalue)/1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S'))
    return timestamp


INVALID_XML_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
BARE_AMPERSAND = re.compile(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9A-Fa-f]+);)')


def _parse_xml(file_found):
    """Parse XML, recovering from invalid tokens / unescaped ampersands; empty element if unparseable."""
    try:
        return ET.parse(file_found).getroot()
    except ET.ParseError:
        with open(file_found, encoding='utf-8', errors='replace') as f:
            xml = BARE_AMPERSAND.sub('&amp;', INVALID_XML_CHARS.sub('', f.read()))
        try:
            return ET.fromstring(xml)
        except ET.ParseError as ex:
            logfunc(f'Skipping unparseable XML {file_found}: {ex}')
            return ET.Element('empty')


@artifact_processor
def get_bittorrentClientpref(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        source_path = file_found

        # check if file is abx
        if (checkabx(file_found)):
            multi_root = False
            root = abxread(file_found, multi_root).getroot()
        else:
            root = _parse_xml(file_found)


        for elem in root:
            key = elem.attrib['name']
            value = elem.attrib.get('value')
            text = elem.text
            if key == 'BornOn':
                value = timestampcalc(value)
            data_list.append((key, value, text))

    data_headers = ('Key', 'Value', 'Text')
    return data_headers, data_list, source_path
