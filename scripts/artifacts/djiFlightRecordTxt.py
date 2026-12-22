__artifacts_v2__ = {
    'djiFlightTrack': {
        'name': 'DJI Drone - Flight Track',
        'description': 'Positions of the aircraft in DJI flight records, with height, speed and yaw',
        'author': 'Neal (@Blackwater1224), @AlexisBrignoni, Claude',
        'version': '1.0',
        'creation_date': '2026-10-01',
        'last_update_date': '2026-12-22',
        'requirements': 'none',
        'category': 'Smart Home & Connected Devices',
        'notes': 'Read from DJIFlightRecord TXT logs of versions 1 to 12. DF020 holds a DJI GO log (version 9) '
                 'and two DJI GO 4 logs (version 11); no DJI Fly log of these versions was tested. The records '
                 'of version 13 and later are encrypted and give no rows; see TXT Flight Log Summary. Record '
                 'layouts and units follow dji-log-parser v0.5.7 '
                 '(https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/custom.rs#L12, '
                 'https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/osd.rs#L14, '
                 'MIT). Timestamp is the UTC time of the last Custom record before the row, so several rows '
                 'can share one, and rows before the first, or after one with an invalid time, are blank. Rows '
                 'are the OSD records. Relative Height is the OSD altitude field, which pydjirecord '
                 '(https://github.com/rembish/pydjirecord/blob/cabbce1bb8c24bb00bd861af80aac7601c03e5f6/src/pydjirecord/frame/osd.py#L38, '
                 'MIT) describes as height above the take-off point; it is not altitude above sea level. '
                 'Horizontal Speed is derived from the stored X and Y speeds. Vertical Speed is the stored Z '
                 'speed divided by 10. pydjirecord treats a positive value as descending '
                 '(https://github.com/rembish/pydjirecord/blob/cabbce1bb8c24bb00bd861af80aac7601c03e5f6/src/pydjirecord/frame/builder.py#L469). '
                 'In DF020 the sign was opposite to the change in height on 1,427 of the 1,443 rows where both '
                 'were not zero. A record without a usable position keeps its row with the position blank. The '
                 'other record types in a log, such as gimbal, stick and battery, are not listed. Versions 1, '
                 '5 to 8, 10 and 12 are covered by synthetic tests only, and versions 2 to 4 are not tested. '
                 'DJI App Folder is the folder of the app that saved the file. Android User is the number in '
                 'the shared storage path and is blank when the path has none, as on DF020.',
        'paths': ('*/DJI/dji.*/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v4/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.pilot/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v5/files/FlightRecord/DJIFlightRecord*.txt'),
        'output_types': 'all',
        'artifact_icon': 'map-pin',
        'sample_data': {
            'df020_mavic_pro_android': 'VTO/NIST DF020 Android logical | DJI GO 4 4.2.16 and DJI GO 3.1.11 | 10403 rows',
        },
    },
    'djiAppControllerPositions': {
        'name': 'DJI Drone - App and Controller Positions',
        'description': 'App GPS and remote controller positions in DJI flight records',
        'author': 'Neal (@Blackwater1224), @AlexisBrignoni, Claude',
        'version': '1.0',
        'creation_date': '2026-10-01',
        'last_update_date': '2026-12-22',
        'requirements': 'none',
        'category': 'Smart Home & Connected Devices',
        'notes': 'Read from DJIFlightRecord TXT logs of versions 1 to 12. DF020 holds a DJI GO log (version 9) '
                 'and two DJI GO 4 logs (version 11); no DJI Fly log of these versions was tested. The records '
                 'of version 13 and later are encrypted and give no rows; see TXT Flight Log Summary. Record '
                 'layouts and units follow dji-log-parser v0.5.7 '
                 '(https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/custom.rs#L12, '
                 'https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/app_gps.rs#L11, '
                 'https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/rc_gps.rs#L11, '
                 'MIT). Timestamp is the UTC time of the last Custom record before the row, so several rows '
                 'can share one, and rows before the first, or after one with an invalid time, are blank. App '
                 'GPS rows are the App GPS records: the references do not say which device the position comes '
                 'from. Controller rows are the RC GPS records. The App GPS record is read latitude first: '
                 'dji-log-parser and pydjirecord name the first value longitude, but in all three DF020 logs '
                 'it is the latitude of the site the aircraft and home positions in the same log show. '
                 'Controller coordinates are the stored integers divided by 1e7 and Accuracy is in metres, per '
                 'pydjirecord '
                 '(https://github.com/rembish/pydjirecord/blob/cabbce1bb8c24bb00bd861af80aac7601c03e5f6/src/pydjirecord/record/rc_gps.py#L23-L37, '
                 'MIT). Controller GPS Time is shown as stored; the record holds no zone. In DF020 it was 1.4 '
                 'to 3.7 seconds behind Timestamp on all 320 controller rows, which are all in the version 9 '
                 'log. A log can repeat one position: in the DF020 version 9 log every App GPS row holds the '
                 'same one. Satellites, Accuracy, Controller GPS Time and Valid Data are read from controller '
                 'records only. DF020 App GPS records hold 4 more bytes after the coordinates, which the '
                 'references do not define and which are not read. DJI App Folder is the folder of the app '
                 'that saved the file. Android User is the number in the shared storage path and is blank when '
                 'the path has none, as on DF020.',
        'paths': ('*/DJI/dji.*/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v4/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.pilot/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v5/files/FlightRecord/DJIFlightRecord*.txt'),
        'output_types': 'all',
        'artifact_icon': 'smartphone',
        'sample_data': {
            'df020_mavic_pro_android': 'VTO/NIST DF020 Android logical | DJI GO 4 4.2.16 and DJI GO 3.1.11 | 682 rows: 362 App GPS, 320 controller',
        },
    },
    'djiFlightEvents': {
        'name': 'DJI Drone - Flight Events',
        'description': 'App warning and tip messages stored in DJI flight records, home point changes and video recording starts and stops',
        'author': 'Neal (@Blackwater1224), @AlexisBrignoni, Claude',
        'version': '1.0',
        'creation_date': '2026-10-01',
        'last_update_date': '2026-12-22',
        'requirements': 'none',
        'category': 'Smart Home & Connected Devices',
        'notes': 'Read from DJIFlightRecord TXT logs of versions 1 to 12. DF020 holds a DJI GO log (version 9) '
                 'and two DJI GO 4 logs (version 11); no DJI Fly log of these versions was tested. The records '
                 'of version 13 and later are encrypted and give no rows; see TXT Flight Log Summary. Record '
                 'layouts and units follow dji-log-parser v0.5.7 '
                 '(https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/custom.rs#L12, '
                 'https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/home.rs#L14, '
                 'https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/record/camera.rs#L13, '
                 'MIT). Timestamp is the UTC time of the last Custom record before the row, so several rows '
                 'can share one, and rows before the first, or after one with an invalid time, are blank. App '
                 'Warning, App Tip and App Serious Warning give the stored message. Home Point rows come from '
                 'the Home records and appear for the first one and whenever the position, the return height '
                 "or the recorded flag changes. The return height is in metres per dji-log-parser's CSV "
                 'exporter '
                 '(https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-cli/src/exporters/csv.rs#L147). '
                 'Video Recording Started and Stopped are changes of the recording state in the Camera '
                 'records, so the time is that of the first record with the new state. Video Recording On '
                 'means the first Camera record already showed it. Stopped and On did not occur in DF020. No '
                 'Video Recording Stopped row means the log holds no later record without the state, not that '
                 'the recording went on: all three DF020 logs end that way. App Serious Warning did not occur '
                 'in DF020. Embedded JPEG marks a picture held in the log, which is not extracted; it is '
                 'covered by a synthetic test only. DJI App Folder is the folder of the app that saved the '
                 'file. Android User is the number in the shared storage path and is blank when the path has '
                 'none, as on DF020.',
        'paths': ('*/DJI/dji.*/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v4/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.pilot/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v5/files/FlightRecord/DJIFlightRecord*.txt'),
        'output_types': ['html', 'tsv', 'lava', 'timeline'],
        'artifact_icon': 'alert-triangle',
        'sample_data': {
            'df020_mavic_pro_android': 'VTO/NIST DF020 Android logical | DJI GO 4 4.2.16 and DJI GO 3.1.11 | 22 rows',
        },
    },
    'djiRecordedVideos': {
        'name': 'DJI Drone - Videos Saved By The App',
        'description': 'Videos the DJI app saved on the device, with the capture time, position and other values from the .info file beside each',
        'author': '@AlexisBrignoni, Claude',
        'version': '1.0',
        'creation_date': '2026-12-22',
        'last_update_date': '2026-12-22',
        'requirements': 'none',
        'category': 'Smart Home & Connected Devices',
        'notes': 'Read from the .info file the DJI app keeps beside each video in DJI_RECORD. The names in '
                 'that file are the only description of its values. Captured is CaptureDate, which has no '
                 "zone. In the three DF020 videos it equals the flight record's recording start once shifted "
                 "by the zone in the file's date line, so it is read as the phone's local time. Date Line is "
                 'the first comment line of the file: in DF020 a date with a zone name, 5 to 6 minutes after '
                 'CaptureDate. What it marks is not established. Latitude and Longitude are PositionGPSLat and '
                 'PositionGPSLng: in the three DF020 videos they are within 1 metre of the aircraft position '
                 'in the flight record at the capture time. Relative Altitude is PositionRelativeAlt as '
                 'stored; in those videos it is ten times the Relative Height in metres of the flight record '
                 'at the nearest position. StartTimeMsec and EndTimeMsec are not reported: their difference '
                 'was 6 and 10 seconds shorter than two of the three saved videos. Product Type uses the names '
                 'dji-log-parser gives the numbers in flight records '
                 '(https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/layout/details.rs#L95, '
                 'MIT); in DF020 the number equals the one in the flight record of the same time. Drone '
                 'Resolution is what the file gives for the drone; the copy on the phone can be smaller. A '
                 'video without an .info file is listed with the video only, and an .info file without a video '
                 'is listed without one. Neither occurred in DF020. DJI App Folder is the folder of the app '
                 'that saved the file. Android User is the number in the shared storage path and is blank when '
                 'the path has none, as on DF020.',
        'paths': ('*/DJI/dji.*/DJI_RECORD/*.info', '*/DJI/dji.*/DJI_RECORD/*.mp4'),
        'output_types': 'all',
        'artifact_icon': 'video',
        'sample_data': {
            'df020_mavic_pro_android': 'VTO/NIST DF020 Android logical | DJI GO 4 4.2.16 and DJI GO 3.1.11 | 3 rows, each with its video',
        },
    },
    'djiFlightRecordTxtSummary': {
        'name': 'DJI Drone - TXT Flight Log Summary',
        'description': 'Reports unencrypted flight metadata, aircraft and component identifiers, '
                       'encryption and parsing status.',
        'author': 'Neal (@Blackwater1224), @AlexisBrignoni, Claude',
        'version': '0.4',
        'creation_date': '2026-10-01',
        'last_update_date': '2026-12-22',
        'requirements': 'none',
        'category': 'Smart Home & Connected Devices',
        'notes': 'Metadata is from Details, locally XOR-decoded from Auxiliary Info on version 13+. No network '
                 'requests, API keys, external executable or CSV import. Offsets, units and enum names follow '
                 'dji-log-parser v0.5.7 layout/details.rs and frame/details.rs '
                 '(https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/layout/details.rs#L13, '
                 'https://github.com/lvauvillier/dji-log-parser/blob/e2e0775670a8391b4f7ecc40fca4cb01ea4a90fa/dji-log-parser/src/frame/details.rs#L11, '
                 'MIT). Product Type and App Platform show its enum name with the stored number, or Unknown '
                 'with the number. Version 5 and earlier use different identifier offsets, covered by '
                 'synthetic tests only. Timestamp is the Details start time in UTC; in DF020 it was 14 to 56 '
                 "ms before the first Custom record's time. Takeoff Altitude is shown as stored: "
                 'dji-log-parser gives no unit and pydjirecord '
                 '(https://github.com/rembish/pydjirecord/blob/cabbce1bb8c24bb00bd861af80aac7601c03e5f6/src/pydjirecord/layout/details.py#L334, '
                 'MIT) reads the stored value as decimetres. Total Distance is shown as stored: dji-log-parser '
                 'gives metres and pydjirecord reads it as kilometres '
                 '(https://github.com/rembish/pydjirecord/blob/cabbce1bb8c24bb00bd861af80aac7601c03e5f6/src/pydjirecord/layout/details.py#L314). '
                 'In DF020 it matched the length of the flight track in metres within 0.5 percent, and the '
                 'public version 14 example fits kilometres. Latitude and Longitude are the Details position; '
                 'dji-log-parser does not say when in the flight it is taken, and pydjirecord calls it the '
                 'take-off position and reports it can be zero '
                 '(https://github.com/rembish/pydjirecord/blob/cabbce1bb8c24bb00bd861af80aac7601c03e5f6/README.md?plain=1#L262). '
                 'In DF020 it equalled the first OSD position with a fix in all three logs. Video Time is '
                 'documented in seconds by dji-log-parser; pydjirecord reports no consistent unit '
                 '(https://github.com/rembish/pydjirecord/blob/cabbce1bb8c24bb00bd861af80aac7601c03e5f6/README.md?plain=1#L267). '
                 'In DF020 it matched the Camera Record Time within 1 second in both version 11 logs and was 0 '
                 'in the version 9 log, whose camera recorded 311 seconds. Records Not Reported counts records '
                 'of types dji-log-parser does not define; Record Count leaves them out. When parsing stops '
                 'early, Status gives how many bytes of the record area were left unread and Warnings says '
                 'why. DF020 validation includes two June 2018 logs and one older October 2017 log. Both '
                 'version 11 logs stop 4 bytes before the end of the record area, where a record declares more '
                 'bytes than remain; the version 9 log parses to the end. In DF020, App Platform held Android '
                 '(2) and Photos Taken held 0 on all 3 rows. Sub Street and City held the same single string '
                 'on all 3 rows. Component Serials and Firmware Entries list the distinct values of the '
                 'Component Serial and Firmware records of versions 1 to 12. Both references define a Firmware '
                 'record as one 6-byte entry, sender, sub sender and four version bytes, of which they show '
                 'the first three; the DF020 records hold several, and each is listed as sender (number) / sub '
                 'sender: version. In one DF020 log the controller serial number is only in the Component '
                 'Serial records. Street and Area are empty in these three logs. Camera Serial Number and RC '
                 'Serial Number were each present in one of the three logs. Location columns retain the source '
                 'Details strings when present. DJI App Folder is the folder of the app that saved the file. '
                 'Android User is the number in the shared storage path and is blank when the path has none, '
                 'as on DF020.',
        'paths': ('*/DJI/dji.*/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v4/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.pilot/files/FlightRecord/DJIFlightRecord*.txt',
                  '*/Android/data/dji.go.v5/files/FlightRecord/DJIFlightRecord*.txt'),
        'output_types': ['html', 'tsv', 'lava', 'timeline'],
        'artifact_icon': 'file-text',
        'sample_data': {
            'df020_mavic_pro_android': 'VTO/NIST DF020 Android logical | DJI GO 4 4.2.16 '
                'and DJI GO 3.1.11 | 3 rows; aircraft and battery serial numbers in all three, '
                'camera and RC serial numbers in one each; both v11 logs stop 4 bytes before '
                'the end of the record area',
        },
    },
}

# Author: Neal (@Blackwater1224), https://github.com/Blackwater1224
# Developed with AI assistance from OpenAI Codex for Python implementation,
# test development, and validation.
# Record layouts and XOR key derivation adapted from dji-log-parser v0.5.7.
# Copyright (c) Luc Vauvillier and other contributors (MIT).
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
# RC GPS coordinate scale and accuracy unit from pydjirecord, commit
# cabbce1bb8c24bb00bd861af80aac7601c03e5f6, Copyright (c) 2025 pydjirecord
# contributors (MIT); no code is copied from it.

import datetime
import math
import os
import re
import struct
from collections import Counter
from functools import lru_cache

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc

# Record type numbers and names from dji-log-parser v0.5.7 record/mod.rs.
# A type outside this table is not defined there and is counted, not reported.
_RECORD_NAMES = {1: 'OSD', 2: 'Home', 3: 'Gimbal', 4: 'RC', 5: 'Custom', 6: 'Deform',
                 7: 'Center Battery', 8: 'Smart Battery', 9: 'App Tip', 10: 'App Warning',
                 11: 'RC GPS', 13: 'Recover', 14: 'App GPS', 15: 'Firmware',
                 19: 'MC Parameters', 22: 'Smart Battery Group', 24: 'App Serious Warning',
                 25: 'Camera', 33: 'Virtual Stick', 40: 'Component Serial', 49: 'OFDM',
                 50: 'Key Storage Recover', 56: 'Key Storage', 62: 'RC Display'}

# Enum names exactly as dji-log-parser v0.5.7 spells them:
# ProductType and Platform in layout/details.rs, ComponentType in
# record/component_serial.rs, SenderType in record/firmware.rs.
_PRODUCT_TYPES = {
    0: 'None', 1: 'Inspire1', 2: 'Phantom3Standard', 3: 'Phantom3Advanced', 4: 'Phantom3Pro',
    5: 'OSMO', 6: 'Matrice100', 7: 'Phantom4', 8: 'LB2', 9: 'Inspire1Pro', 10: 'A3',
    11: 'Matrice600', 12: 'Phantom34K', 13: 'MavicPro', 14: 'ZenmuseXT', 15: 'Inspire1RAW',
    16: 'A2', 17: 'Inspire2', 18: 'OSMOPro', 19: 'OSMORaw', 20: 'OSMOPlus', 21: 'Mavic',
    22: 'OSMOMobile', 23: 'OrangeCV600', 24: 'Phantom4Pro', 25: 'N3FC', 26: 'Spark',
    27: 'Matrice600Pro', 28: 'Phantom4Advanced', 29: 'Phantom3SE', 30: 'AG405',
    31: 'Matrice200', 33: 'Matrice210', 34: 'Matrice210RTK', 38: 'MavicAir', 42: 'Mavic2',
    44: 'Phantom4ProV2', 46: 'Phantom4RTK', 57: 'Phantom4Multispectral',
    58: 'Mavic2Enterprise', 59: 'MavicMini', 60: 'Matrice200V2', 61: 'Matrice210V2',
    62: 'Matrice210RTKV2', 67: 'MavicAir2', 70: 'Matrice300RTK', 73: 'FPV', 75: 'MavicAir2S',
    76: 'Mini2', 77: 'Mavic3', 96: 'MiniSE', 103: 'Mini3Pro', 111: 'Mavic3Pro',
    113: 'Mini2SE', 116: 'Matrice30', 118: 'Mavic3Enterprise', 121: 'Avata',
    126: 'Mini4Pro', 152: 'Avata2', 170: 'Matrice350RTK'}
_PLATFORMS = {1: 'IOS', 2: 'Android', 6: 'DJIFly', 10: 'Windows', 11: 'Mac', 12: 'Linux'}
_COMPONENTS = {1: 'Camera', 2: 'Aircraft', 3: 'RC', 4: 'Battery'}
_SENDERS = {0: 'None', 1: 'Camera', 3: 'MC', 4: 'Gimbal', 6: 'RC', 11: 'Battery'}

# Details offsets after the four location strings, from layout/details.rs.
# Version 6 and later read these fields in sequence; version 5 and earlier
# seek to fixed offsets. Values are (offset, size).
_DETAIL_IDS = {
    True: {'takeoff_altitude': (267, 4), 'product_type': (271, 1), 'aircraft_name': (280, 32),
           'aircraft_sn': (312, 16), 'camera_sn': (328, 16), 'rc_sn': (344, 16),
           'battery_sn': (360, 16), 'app_platform': (376, 1), 'app_version': (377, 3)},
    False: {'takeoff_altitude': (352, 4), 'product_type': (277, 1), 'aircraft_name': (278, 24),
            'aircraft_sn': (267, 10), 'camera_sn': (318, 10), 'rc_sn': (328, 10),
            'battery_sn': (338, 10), 'app_platform': (348, 1), 'app_version': (349, 3)},
}


def _utc(milliseconds):
    try:
        value = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(milliseconds=milliseconds)
        return value if 2010 < value.year < 2100 else None
    except (OverflowError, ValueError):
        return None


def _crc64(value, data):
    """CRC64/Jones reflected recurrence, caller-supplied seed, no final XOR."""
    for byte in data:
        value ^= byte
        for _ in range(8):
            value = (value >> 1) ^ (0x95AC9329AC4BC9B5 if value & 1 else 0)
    return value


@lru_cache(maxsize=65536)
def _xor_key(record_type, first):
    magic = (0x123456789ABCDEF0 * first) & 0xFFFFFFFFFFFFFFFF
    return _crc64((first + record_type) & 255, struct.pack('<Q', magic)).to_bytes(8, 'little')


def _xor(record_type, payload):
    if not payload:
        raise ValueError('XOR payload lacks key byte')
    key = _xor_key(record_type, payload[0])
    return bytes(byte ^ key[i % 8] for i, byte in enumerate(payload[1:]))


def _decode(record_type, payload, version):
    if version <= 6:
        return payload
    if len(payload) < 2:
        raise ValueError('XOR payload lacks framing bytes')
    return _xor(record_type, payload[:-1])


def _number(value):
    return value if math.isfinite(value) else None


def _position(lat, lon):
    """Return (lat, lon) when plottable, else (None, None)."""
    if (math.isfinite(lat) and math.isfinite(lon) and abs(lat) <= 90 and abs(lon) <= 180
            and (lat != 0 or lon != 0)):
        return lat, lon
    return None, None


def _text(data, offset, size):
    return data[offset:offset + size].split(b'\0')[0].decode('utf-8', errors='replace')


def _enum(table, value):
    return f'{table[value]} ({value})' if value in table else f'Unknown ({value})'


def _detail_ids(detail_data, version):
    """Identifiers stored after the flight totals; blank when the block is too short."""
    layout = _DETAIL_IDS[version >= 6]
    values = {}
    for name, (offset, size) in layout.items():
        if offset + size > len(detail_data):
            values[name] = None
        elif name == 'takeoff_altitude':
            values[name] = _number(struct.unpack_from('<f', detail_data, offset)[0])
        elif name == 'product_type':
            values[name] = _enum(_PRODUCT_TYPES, detail_data[offset])
        elif name == 'app_platform':
            values[name] = _enum(_PLATFORMS, detail_data[offset])
        elif name == 'app_version':
            values[name] = '.'.join(str(byte) for byte in detail_data[offset:offset + size])
        else:
            values[name] = _text(detail_data, offset, size)
    return values


def parse_txt(data):
    """Return (summary dictionary, record dictionaries). Never consult external keys.

    Stop at damaged framing: scanning for a plausible next record would risk
    reporting random bytes as evidence. Earlier valid records remain available.
    """
    if len(data) < 12:
        raise ValueError('Truncated DJI TXT prefix')
    detail_offset, detail_length, version = struct.unpack_from('<QHB', data)
    if not 1 <= version <= 14:
        raise ValueError(f'Unsupported DJI TXT version {version}')
    start = 12 if version < 6 else 100 if version < 12 else 536 if version == 12 else detail_offset
    end = detail_offset if version < 12 else len(data)
    details = detail_offset if version < 12 else 100
    if version >= 13:
        if len(data) < 104 or data[100] != 0:
            raise ValueError('Missing Auxiliary Info; records are encrypted')
        size = struct.unpack_from('<H', data, 101)[0]
        aux_end = 103 + size
        if aux_end > len(data):
            raise ValueError('Truncated Auxiliary Info; records are encrypted')
        auxiliary = _xor(0, data[103:aux_end])
        if len(auxiliary) < 5:
            raise ValueError('Short Auxiliary Info; records are encrypted')
        info_length = struct.unpack_from('<H', auxiliary, 1)[0]
        if 3 + info_length + 2 > len(auxiliary):
            raise ValueError('Truncated auxiliary Details; records are encrypted')
        detail_data = auxiliary[3:3 + info_length]
        if start == 0:
            if aux_end + 3 > len(data) or data[aux_end] != 1:
                raise ValueError('Missing Auxiliary Version; records are encrypted')
            start = aux_end + 3 + struct.unpack_from('<H', data, aux_end + 1)[0]
        if start < aux_end:
            raise ValueError('Records overlap Auxiliary Info; records are encrypted')
    else:
        detail_data = data[details:len(data) if version < 12 else start]
    # Require the known metadata prefix; never pad damaged evidence with zeros.
    detail_end = len(data) if version < 12 else start
    if not (12 <= details <= detail_end <= len(data)) or len(detail_data) < 139:
        raise ValueError('Invalid or truncated DJI Details section')
    if not (start <= end <= len(data)) or (version >= 6 and start < 100):
        raise ValueError('Invalid DJI record bounds')
    if version < 12 and start > details:
        raise ValueError('Records overlap Details section')
    summary = {'version': version, 'detail_length': detail_length,
               'timestamp': _utc(struct.unpack_from('<q', detail_data, 91)[0]),
               'status': 'Encrypted records; DJI keychain required; telemetry not decoded' if version >= 13 else 'Parsed offline',
               'record_count': 0, 'timestamped_count': 0, 'warnings': [], 'not_reported': ''}
    for name, offset in (('sub_street', 0), ('street', 20), ('city', 40), ('area', 60)):
        summary[name] = _text(detail_data, offset, 20)
    lon, lat, distance, duration, height, hs, vs, photos = struct.unpack_from('<ddfifffi', detail_data, 99)
    summary.update(latitude=_number(lat) if abs(lat) <= 90 else None,
                   longitude=_number(lon) if abs(lon) <= 180 else None,
                   distance_m=_number(distance), duration_s=duration / 1000,
                   max_height_m=_number(height), max_horizontal_speed_ms=_number(hs),
                   max_vertical_speed_ms=_number(vs), photo_count=photos,
                   video_time_s=struct.unpack_from('<q', detail_data, 139)[0] if len(detail_data) >= 147 else None)
    summary.update(_detail_ids(detail_data, version))
    if summary['timestamp'] is None:
        summary['warnings'].append('Invalid Details start timestamp')
    rows = []
    if version >= 13:
        return summary, rows
    pos, timestamp, stopped = start, None, None
    not_reported = Counter()
    while pos < end:
        # Embedded JPEGs have separate framing, not the binary record length.
        if data[pos:pos + 2] == b'\xff\xd8':
            jpeg_end = data.find(b'\xff\xd9', pos + 2, end)
            if jpeg_end < 0:
                summary['warnings'].append(f'JPEG at offset {pos} has no end marker before the end of the record area')
                stopped = pos
                break
            rows.append({'offset': pos, 'type': None, 'name': 'Embedded JPEG',
                         'timestamp': timestamp, 'timestamp_basis': 'Preceding Custom record' if timestamp else 'Unavailable',
                         'status': 'Image retained in source; not extracted'})
            pos = jpeg_end + 2
            continue
        if pos + 3 > end:
            summary['warnings'].append(f'{end - pos} bytes at offset {pos} are too few for a record header')
            stopped = pos
            break
        kind, length = data[pos:pos + 2]
        next_pos = pos + 3 + length
        if next_pos > end:
            summary['warnings'].append(f'Record at offset {pos} declares {3 + length} bytes; '
                                       f'{end - pos} remain before the end of the record area')
            stopped = pos
            break
        if data[next_pos - 1] != 255:
            summary['warnings'].append(f'Record at offset {pos} lacks its 0xFF terminator')
            stopped = pos
            break
        if kind not in _RECORD_NAMES:
            not_reported[kind] += 1
            pos = next_pos
            continue
        row = {'offset': pos, 'type': kind, 'name': _RECORD_NAMES[kind],
               'timestamp': timestamp, 'timestamp_basis': 'Preceding Custom record' if timestamp else 'Unavailable',
               'status': 'Decoded', 'payload_hex': ''}
        try:
            payload = _decode(kind, data[pos + 2:next_pos - 1], version)
            row['payload_hex'] = payload.hex()
            if kind == 1:
                if len(payload) < 50:
                    raise ValueError('Short OSD payload')
                lon, lat, altitude, sx, sy, sz, pitch, roll, yaw = struct.unpack_from('<dd7h', payload)
                lat, lon = _position(math.degrees(lat), math.degrees(lon))
                row.update(latitude=lat, longitude=lon,
                           altitude=altitude / 10, speed=math.hypot(sx, sy) / 10,
                           speed_x=sx / 10, speed_y=sy / 10, speed_z=sz / 10,
                           pitch=pitch / 10, roll=roll / 10, heading=yaw / 10,
                           satellites=payload[36], battery=payload[40], flight_time=struct.unpack_from('<H', payload, 42)[0] / 10)
                if lat is None:
                    row['status'] = 'Decoded; position unavailable or invalid'
            elif kind == 3:
                if len(payload) < 6:
                    raise ValueError('Short Gimbal payload')
                p, r, y = struct.unpack_from('<3h', payload)
                row.update(gimbal_pitch=p / 10, gimbal_roll=r / 10, gimbal_yaw=y / 10)
            elif kind == 2:
                if len(payload) < 24:
                    raise ValueError('Short Home payload')
                lon, lat, altitude = struct.unpack_from('<ddf', payload)
                lat, lon = _position(math.degrees(lat), math.degrees(lon))
                row.update(home_latitude=lat, home_longitude=lon,
                           home_altitude=_number(altitude / 10), home_recorded=bool(payload[20] & 1),
                           return_height=struct.unpack_from('<H', payload, 22)[0])
            elif kind == 4:
                if len(payload) < 13:
                    raise ValueError('Short RC payload')
                a, e, t, r, g = struct.unpack_from('<5H', payload)
                row.update(rc_aileron=a, rc_elevator=e, rc_throttle=t, rc_rudder=r, rc_gimbal=g,
                           rc_return=bool(payload[11] & 8), rc_shutter=bool(payload[12] & 64),
                           rc_record=bool(payload[12] & 128))
            elif kind == 8:
                if len(payload) < 27:
                    raise ValueError('Short Smart Battery payload')
                row.update(battery_time=struct.unpack_from('<H', payload)[0],
                           battery_voltage=struct.unpack_from('<H', payload, 24)[0] / 1000,
                           battery_percent=payload[26])
            elif kind == 25:
                if len(payload) < 2:
                    raise ValueError('Short Camera payload')
                # Photo state is a multibit enum: only state 1 means single photo.
                row.update(camera_photo=((payload[0] & 56) >> 3) == 1,
                           camera_recording=bool(payload[0] & 192), camera_sd=bool(payload[1] & 2))
                if len(payload) >= 24:
                    row.update(camera_mode=payload[4], camera_record_time=struct.unpack_from('<H', payload, 21)[0])
            elif kind == 5:
                if len(payload) < 18:
                    raise ValueError('Short Custom payload')
                hs, distance, ms = struct.unpack_from('<ffq', payload, 2)
                timestamp = _utc(ms)
                row.update(timestamp=timestamp, timestamp_basis='Custom record UTC' if timestamp else 'Invalid Custom timestamp',
                           custom_speed=_number(hs), custom_distance=_number(distance))
                if timestamp is None:
                    row['status'] = 'Invalid Custom timestamp'
            elif kind == 14:
                if len(payload) < 16:
                    raise ValueError('Short App GPS payload')
                # dji-log-parser and pydjirecord name the first double longitude, and
                # neither frame builder reads it. In all three DF020 logs the first
                # double is the latitude of the same site as OSD, Home and RC GPS.
                lat, lon = _position(*struct.unpack_from('<dd', payload))
                row.update(app_latitude=lat, app_longitude=lon)
                if lat is None:
                    row['status'] = 'Decoded; position unavailable or invalid'
            elif kind == 11:
                if len(payload) < 30:
                    raise ValueError('Short RC GPS payload')
                hour, minute, second, year, month, day, lat, lon = struct.unpack_from('<3BH2B2i', payload)
                lat, lon = _position(lat / 1e7, lon / 1e7)
                row.update(rc_gps_time=f'{year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:{second:02d}',
                           rc_latitude=lat, rc_longitude=lon, rc_satellites=payload[23],
                           rc_accuracy=_number(struct.unpack_from('<f', payload, 24)[0]),
                           rc_valid=struct.unpack_from('<H', payload, 28)[0])
                if lat is None:
                    row['status'] = 'Decoded; position unavailable or invalid'
            elif kind == 40:
                if len(payload) < 3 or len(payload) < 3 + payload[2]:
                    raise ValueError('Short Component Serial payload')
                row.update(component=_enum(_COMPONENTS, struct.unpack_from('<H', payload)[0] & 255),
                           serial=_text(payload, 3, payload[2]))
            elif kind == 15:
                if len(payload) < 6:
                    raise ValueError('Short Firmware payload')
                # The references read one 6-byte entry; DF020 payloads hold several.
                whole = len(payload) - len(payload) % 6
                row['firmware'] = '; '.join(
                    f'{_enum(_SENDERS, payload[k])} / {payload[k + 1]}: '
                    + '.'.join(str(byte) for byte in payload[k + 2:k + 5])
                    for k in range(0, whole, 6))
                if whole < len(payload):
                    row['status'] = f'Decoded; {len(payload) - whole} trailing bytes are not a whole entry'
            elif kind in (9, 10, 24):
                row['message'] = payload.decode('utf-8', errors='replace').rstrip('\0')
            else:
                row['status'] = 'Payload retained; fields not yet implemented'
        except (ValueError, struct.error) as exc:
            row['status'] = str(exc)
            if kind == 5:
                timestamp = None
                row.update(timestamp=None, timestamp_basis='Invalid Custom record')
        rows.append(row)
        pos = next_pos
    summary['record_count'] = len(rows)
    for name, kind in (('component_serials', 40), ('firmware_entries', 15)):
        found = [f"{row['component']}: {row['serial']}" if kind == 40 else row['firmware']
                 for row in rows if row['type'] == kind and ('serial' in row or 'firmware' in row)]
        summary[name] = '; '.join(dict.fromkeys(entry for text in found for entry in text.split('; ')))
    summary['timestamped_count'] = sum(row.get('timestamp') is not None for row in rows)
    summary['not_reported'] = '; '.join(f'type {kind}: {count}' for kind, count in sorted(not_reported.items()))
    if stopped is not None:
        summary['status'] = f'Parsing stopped {end - stopped} bytes before the end of the record area; see Warnings'
    return summary, rows


_ORIGIN = ('Log File', 'DJI App Folder', 'Android User')


def _origin(relative):
    """(file name, app folder, Android user) of a file the DJI app saved, from its extraction path."""
    parts = relative.split('/')
    folders = [part for part in parts[:-2] if part != 'files']
    user = re.search(r'(?:^|/)(?:media|emulated)/(\d+)/', relative)
    return parts[-1], folders[-1] if folders else '', user.group(1) if user else ''


def _files(context):
    for path in dict.fromkeys(str(p) for p in context.get_files_found()):
        if not os.path.basename(path).startswith('DJIFlightRecord') or not path.lower().endswith('.txt'):
            continue
        if os.path.isdir(path):
            continue
        relative = str(context.get_relative_path(path)).replace('\\', '/')
        try:
            with open(path, 'rb') as handle:
                summary, rows = parse_txt(handle.read())
            yield path, relative, summary, rows
        except (OSError, ValueError, struct.error) as exc:
            logfunc(f'DJI TXT: {relative}: {exc}')
            yield path, relative, {'status': f'Could not parse: {exc}'}, []


_TIME_AND_POSITION = (('Timestamp', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'))


@artifact_processor
def djiFlightTrack(context):
    fields = ('timestamp', 'latitude', 'longitude', 'altitude', 'speed', 'speed_z', 'heading',
              'satellites', 'flight_time')
    headers = (*_TIME_AND_POSITION, 'Relative Height (m)', 'Horizontal Speed (m/s, derived)',
               'Vertical Speed (m/s)', 'Yaw (degrees)', 'GPS Satellites', 'Flight Time (s)', *_ORIGIN)
    output, sources = [], []
    for path, relative, _, rows in _files(context):
        sources.append(path)
        output.extend((*(row.get(field) for field in fields), *_origin(relative))
                      for row in rows if row['type'] == 1)
    return headers, output, '\n'.join(sources)


@artifact_processor
def djiAppControllerPositions(context):
    headers = (*_TIME_AND_POSITION, 'Device', 'Controller GPS Time (as stored)', 'Satellites',
               'Accuracy (m)', 'Valid Data (as stored)', *_ORIGIN)
    output, sources = [], []
    for path, relative, _, rows in _files(context):
        sources.append(path)
        origin = _origin(relative)
        for row in rows:
            if row['type'] == 14:
                output.append((row['timestamp'], row.get('app_latitude'), row.get('app_longitude'),
                               'App GPS', None, None, None, None, *origin))
            elif row['type'] == 11:
                output.append((row['timestamp'], row.get('rc_latitude'), row.get('rc_longitude'),
                               'Controller', row.get('rc_gps_time'), row.get('rc_satellites'),
                               row.get('rc_accuracy'), row.get('rc_valid'), *origin))
    return headers, output, '\n'.join(sources)


def _events(rows):
    """(timestamp, event, detail, latitude, longitude) of the messages, home points and recording changes."""
    home = recording = None
    for row in rows:
        kind, when = row['type'], row['timestamp']
        if kind in (9, 10, 24):
            yield when, row['name'], row.get('message', row['status']), None, None
        elif kind is None:
            yield when, row['name'], f"At byte {row['offset']} of the log", None, None
        elif kind == 2 and 'home_recorded' in row:
            state = (row['home_latitude'], row['home_longitude'], row['home_recorded'], row['return_height'])
            if state != home:
                detail = f"Return height {row['return_height']} m"
                if not row['home_recorded']:
                    detail += '; home point not recorded'
                yield when, 'Home Point', detail, row['home_latitude'], row['home_longitude']
                home = state
        elif kind == 25 and 'camera_recording' in row:
            state = row['camera_recording']
            if state and recording is None:
                yield when, 'Video Recording On', '', None, None
            elif recording is not None and state != recording:
                yield when, f"Video Recording {'Started' if state else 'Stopped'}", '', None, None
            recording = state


@artifact_processor
def djiFlightEvents(context):
    headers = (('Timestamp', 'datetime'), 'Event', 'Detail', ('Home Latitude', 'latitude'),
               ('Home Longitude', 'longitude'), *_ORIGIN)
    output, sources = [], []
    for path, relative, _, rows in _files(context):
        sources.append(path)
        output.extend((*event, *_origin(relative)) for event in _events(rows))
    return headers, output, '\n'.join(sources)


def _read_info(path):
    """(date line, {name: value}) of a Java properties file as the DJI app writes it."""
    values, written = {}, ''
    with open(path, encoding='utf-8', errors='replace') as handle:
        for line in handle:
            line = line.rstrip('\r\n')
            if line.startswith('#'):
                written = written or line[1:]
            elif '=' in line:
                name, value = line.split('=', 1)
                values[name] = re.sub(r'\\(.)', r'\1', value)
    return written, values


def _as_number(text, kind=float):
    try:
        return _number(kind(text))
    except (TypeError, ValueError, OverflowError):
        return None


@artifact_processor
def djiRecordedVideos(context):
    headers = ('Captured (phone local time)', ('Video', 'media'), ('Latitude', 'latitude'),
               ('Longitude', 'longitude'), 'Relative Altitude (as stored)', 'Product Type',
               'Drone Resolution', 'Date Line (as stored)', 'File Name', *_ORIGIN[1:])
    found = {}
    for path in map(str, unique_files(context)):
        stem, extension = os.path.splitext(path)
        relative = os.path.splitext(str(context.get_relative_path(path)))[0]
        if os.path.isfile(path) and os.path.basename(stem):
            found.setdefault(relative, {})[extension.lower()] = path
    output, sources = [], []
    for relative, files in sorted(found.items()):
        sources.extend(files.values())
        written, values = '', {}
        if '.info' in files:
            try:
                written, values = _read_info(files['.info'])
            except OSError as exc:
                logfunc(f'DJI video: {relative}.info: {exc}')
        name = os.path.basename(relative) + '.mp4'
        lat, lon = (_as_number(values.get(key)) for key in ('PositionGPSLat', 'PositionGPSLng'))
        if lat is not None and lon is not None:
            lat, lon = _position(lat, lon)
        product = _as_number(values.get('ProductType'), int)
        output.append((values.get('CaptureDate', ''),
                       check_in_media(files['.mp4'], name) if '.mp4' in files else None,
                       lat, lon, _as_number(values.get('PositionRelativeAlt')),
                       '' if product is None else _enum(_PRODUCT_TYPES, product),
                       ' x '.join(filter(None, (values.get(f'Pixel{axis}Dimension_Drone') for axis in 'XY'))),
                       written, name if '.mp4' in files else os.path.basename(files['.info']),
                       *_origin(relative.replace('\\', '/'))[1:]))
    return headers, output, '\n'.join(sources)


@artifact_processor
def djiFlightRecordTxtSummary(context):
    fields = ('timestamp', 'version', 'status', 'aircraft_name', 'product_type', 'aircraft_sn',
              'camera_sn', 'rc_sn', 'battery_sn', 'app_platform', 'app_version',
              'record_count', 'timestamped_count',
              'latitude', 'longitude', 'distance_m', 'duration_s', 'max_height_m',
              'max_horizontal_speed_ms', 'max_vertical_speed_ms', 'photo_count', 'video_time_s',
              'takeoff_altitude', 'sub_street', 'street', 'city', 'area', 'component_serials',
              'firmware_entries', 'not_reported')
    headers = (('Timestamp', 'datetime'), 'Log Version', 'Status', 'Aircraft Name', 'Product Type',
               'Aircraft Serial Number', 'Camera Serial Number', 'RC Serial Number',
               'Battery Serial Number', 'App Platform', 'App Version',
               'Record Count', 'Timestamped Records',
               ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Total Distance (as stored)', 'Total Time (s)',
               'Maximum Height (m)', 'Maximum Horizontal Speed (m/s)',
               'Maximum Vertical Speed (m/s)', 'Photos Taken', 'Video Time (s, as stored)',
               'Takeoff Altitude (as stored)', 'Sub Street', 'Street', 'City', 'Area',
               'Component Serials', 'Firmware Entries', 'Records Not Reported', 'Warnings', *_ORIGIN)
    output, sources = [], []
    for path, relative, summary, _ in _files(context):
        sources.append(path)
        output.append(tuple(summary.get(field) for field in fields)
                      + ('; '.join(summary.get('warnings', [])), *_origin(relative)))
    return headers, output, '\n'.join(sources)
