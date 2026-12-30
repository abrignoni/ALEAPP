__artifacts_v2__ = {
    "get_dmss": {
        "name": "Dahua CCTV - Channels",
        "description": "Available CCTV record channels from the Dahua DMSS app",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2023-04-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "",
        "paths": ('*/com.mm.android.DMSS/databases/devicechannel.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "video",
    },
    "get_dmss_info": {
        "name": "Dahua CCTV - Info",
        "description": "Device records (name, channel count, UID, IP, port, username and password values as stored) from the devices table of the Dahua DMSS app",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2023-04-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "IP, Port, Username and Password are reported as stored. Their encrypted, "
                 "encoded or plaintext nature is not established here. A devices row does not by "
                 "itself establish that the app connected to the device.",
        "paths": ('*/com.mm.android.DMSS/databases/devicechannel.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "video",
    },
    "get_dmss_sensors": {
        "name": "Dahua IoT - Registered Sensors",
        "description": "Rows from the AlarmPartEntity table of the Dahua DMSS app databases, labelled with the database they came from",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2023-04-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Account is the database file name without its .db ending, or 'Without Account' "
                 "for the file named .db. Only the file named .db and database files whose name "
                 "starts with ez or is longer than 25 characters are read. Alarm State and Full "
                 "Day Alarm show a stored 0 as Off and a stored 1 as On, and Sensitivity shows "
                 "stored 1, 2 and 3 as Low, Medium and High. Those labels are this parser's "
                 "rendering, and no source for those meanings is recorded here.",
        "paths": ('*/com.mm.android.DMSS/databases/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "shield",
    },
    "get_dmss_cloud": {
        "name": "Dahua IoT - Registered Cloud Devices",
        "description": "Rows from the CloudDevices table of the Dahua DMSS app databases, labelled with the database they came from",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2023-04-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Account is the database file name without its .db ending, or 'Without Account' "
                 "for the file named .db. Only the file named .db and database files whose name "
                 "starts with ez or is longer than 25 characters are read. Shared Enabled shows a "
                 "stored 0 as Off and a stored 1 as On, which is this parser's rendering of the "
                 "stored shareEnable value; no source for that meaning is recorded here.",
        "paths": ('*/com.mm.android.DMSS/databases/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "cloud",
    },
    "get_dmss_notifications": {
        "name": "Dahua IoT - Notifications",
        "description": "Cached IoT smart-home notifications from the Dahua DMSS app (per account)",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2023-04-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Alarm Notification renders the stored alarmTypeStr token as a readable label "
                 "(for example gwMsg_AlarmLocal_PassiveInfrared as 'Motion detected'). Those "
                 "token-to-label meanings are not documented in the data, and no source or "
                 "measurement supporting them is recorded here. Any token without a mapping is "
                 "reported as stored. "
                 "Timestamp is alarmTime read as Unix milliseconds and shown in UTC; Device "
                 "Reported Time is alarmTimeStr as stored. Checked shows the stored checked "
                 "value as Yes for 1 and No for 0; what it records is not established here. "
                 "Account is the name of the database file the row came from without its .db "
                 "ending, or 'Without Account' for the file named .db. Research on this app: "
                 "E. Dragonas, C. Lambrinoudakis, M. Kotsis, 'IoT Forensics: "
                 "Investigating the Mobile App of Dahua Technology', IEEE CSR 2023, "
                 "https://ieeexplore.ieee.org/document/10224982",
        "paths": ('*/com.mm.android.DMSS/databases/*',),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "get_dmss_media": {
        "name": "Dahua CCTV - Media",
        "description": "JPG, MP4 and DAV candidate files found under the DMSS snapshot directory, with media previews where supported",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2023-04-13",
        "last_update_date": "2026-10-06",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Files with lowercase .jpg, .mp4 or .dav suffixes are reported unless their "
                 "staged path contains .thumb. A video substring in a directory or filename does "
                 "not establish a thumbnail relationship and is not used to exclude JPG candidates. "
                 "Reported file paths and media identify the retained evidence files; no "
                 "parent-video association is inferred.",
        "paths": ('*/Android/data/com.mm.android.DMSS/files/Download/snapshot/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "video",
    }
}

import datetime
import os
import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files, user_files
from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, check_in_media, does_table_exist_in_db, logfunc

SENSORS_SQL = '''
    SELECT name, model, sn, type,
    CASE alarmState WHEN '0' THEN 'Off' WHEN '1' THEN 'On' END,
    batteryPercent, deviceSn, disableDelay, enableDelay,
    CASE fullDayAlarm WHEN '0' THEN 'Off' WHEN '1' THEN 'On' END,
    CASE sensitivity WHEN '1' THEN 'Low' WHEN '2' THEN 'Medium' WHEN '3' THEN 'High' END,
    sensorCaps, tamper, version
    FROM AlarmPartEntity
'''

CLOUD_SQL = '''
    SELECT devicename, deviceModel, channelcount, isOnline,
    CASE shareEnable WHEN '0' THEN 'Off' WHEN '1' THEN 'On' END,
    receiveShare, sendShare, username, ability, deviceCaps, port, rtspPort, appVersion
    FROM CloudDevices
'''

NOTIF_SQL = '''
    SELECT alarmTime, alarmTimeStr, areaName, nickName, sensorName, alarmDeviceId, alarmMessageId,
    CASE
        WHEN alarmTypeStr = 'gwMsg_ATSFault_Start' THEN 'ATS fault. Check network connection'
        WHEN alarmTypeStr = 'gwMsg_ATSFault_Stop' THEN 'ATS restored'
        WHEN alarmTypeStr = 'gwMsg_AreaAlarm_AddArea' THEN '"area name", added by "nickname"'
        WHEN alarmTypeStr = 'gwMsg_AreaAlarm_AreaDelete' THEN '"area name", removed by "nickname"'
        WHEN alarmTypeStr = 'gwMsg_AreaArmModeChange_Remote_DisArm' THEN '"area name", disarmed by "nickname"'
        WHEN alarmTypeStr = 'gwMsg_AreaArmModeChange_Remote_Arm_p1' THEN '"area name", Home mode activated by "nickname"'
        WHEN alarmTypeStr = 'gwMsg_ArmingFailure' THEN 'Unsuccessful arming "area name" attempt by "nickname"'
        WHEN alarmTypeStr = 'gwMsg_AlarmLocal_PassiveInfrared' THEN 'Motion detected, "device name" in "area name"'
        WHEN alarmTypeStr = 'gwMsg_AlarmLocal_DoorMagnetism_Start' THEN 'Opening detected, "device name" in "area name"'
        WHEN alarmTypeStr = 'gwMsg_AlarmLocal_DoorMagnetism_Stop' THEN 'Closing detected, "device name" in "area name"'
        ELSE alarmTypeStr
    END,
    CASE checked WHEN '1' THEN 'Yes' WHEN '0' THEN 'No' END
    FROM GeneralAlarmMessage
'''


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _run(source_path, sql):
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return []
    try:
        return db.execute(sql).fetchall()
    except sqlite3.Error as error:
        logfunc(f'Dahua DMSS: {os.path.basename(source_path)} not read: {error}')
        return []
    finally:
        db.close()


def _device_rows(context, sql):
    """(rows, source paths) of a query on every user's devicechannel.db, the user last on each row."""
    file_rows = [(path, [(*row, user) for row in _run(path, sql)])
                 for path, user in user_files(context, 'devicechannel.db', keep_differing_views=True)]
    return union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)


def _iot_dbs(context):
    """Yield (db_path, account_label, Android user) for the no-account .db and each per-account DB."""
    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        name = os.path.basename(file_found)
        user = android_user(context.get_relative_path(file_found))
        if name == '.db':
            yield file_found, 'Without Account', user
        elif (name.startswith('ez') or len(name) > 25) and name.endswith('.db'):
            yield file_found, name[:-3], user


def _iot_rows(context, table, sql):
    """(rows, source paths) of a query on the databases that hold the table, each row with its
    account first and its Android user last."""
    file_rows = [(path, [(account, *row, user) for row in _run(path, sql)])
                 for path, account, user in _iot_dbs(context) if does_table_exist_in_db(path, table)]
    return union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)


@artifact_processor
def get_dmss(context):
    data_list, sources = _device_rows(context, '''
        SELECT devices.devicename, num, name,
        CASE WHEN isfavorite = '1' THEN 'Yes' ELSE 'No' END
        FROM channels LEFT JOIN devices ON did = devices.id
    ''')
    data_headers = ('Device Name', 'Channel No.', 'Channel Name', 'Favorite', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_dmss_info(context):
    data_list, sources = _device_rows(context, '''
        SELECT devicename, channelcount, uid, ip, port, username, password FROM devices
    ''')
    data_headers = ('Name/IP', 'Channels', 'UID', 'IP (As Stored)', 'Port (As Stored)',
                    'Username (As Stored)', 'Password (As Stored)', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_dmss_sensors(context):
    data_list, sources = _iot_rows(context, 'AlarmPartEntity', SENSORS_SQL)
    data_headers = ('Account', 'Device Name', 'Device Model', 'Device SN', 'Device Type', 'Alarm State',
                    'Battery Percent', 'Associated Hub SN', 'Disable Delay', 'Enable Delay', 'Full Day Alarm',
                    'Sensitivity', 'Capabilities', 'Tamper Status', 'Version', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_dmss_cloud(context):
    data_list, sources = _iot_rows(context, 'CloudDevices', CLOUD_SQL)
    data_headers = ('Account', 'Device Name', 'Device Model', 'Channels', 'Online', 'Shared Enabled',
                    'Receive Share From', 'Send Share To', 'Username', 'Abilities', 'Capabilities', 'Port',
                    'RTSP Port', 'App Version', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_dmss_notifications(context):
    rows, sources = _iot_rows(context, 'GeneralAlarmMessage', NOTIF_SQL)
    data_list = [(_ms_to_utc(row[1]), row[2], row[0], *row[3:]) for row in rows]
    data_headers = (('Timestamp', 'datetime'), 'Device Reported Time', 'Account', 'Area Name', 'Nickname',
                    'Device Name', 'Alarm Device ID', 'Alarm Message ID', 'Alarm Notification', 'Checked',
                    'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_dmss_media(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        file_name = os.path.basename(file_found)
        if not file_name.endswith(('.jpg', '.mp4', '.dav')):
            continue
        if '.thumb' in file_found:
            continue
        source_path = os.path.dirname(file_found)
        media = check_in_media(file_found, file_name)
        data_list.append((context.get_relative_path(file_found), file_name, media))

    data_headers = ('File Path', 'File Name', ('File Content', 'media'))
    return data_headers, data_list, context.get_relative_path(source_path)
