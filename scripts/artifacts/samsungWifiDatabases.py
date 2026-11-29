__artifacts_v2__ = {
    "samsungWifiConfigStoreDb": {
        "name": "Samsung WiFi Config Store DB",
        "description": "Saved Wi-Fi networks recorded in the Samsung WifiConfigStore.db "
                       "(configs table): the CONFIG_KEY value as stored and, where present, "
                       "the creation time.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "The CREATION_TIME column does not exist in every schema observed and is "
                 "reported empty there; where it exists, entries holding 0 are also "
                 "reported empty.",
        "paths": ('*/system/WifiConfigStore.db*',),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "anne_a15": "Android 15 | 24 rows",
            "samsunga53_a14": "Android 14 | 4 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 29 rows",
        },
    },
    "samsungWifiGeofence": {
        "name": "Samsung WiFi Geofence",
        "description": "Wi-Fi networks with the geographic coordinates recorded for them in "
                       "the Samsung wifigeofence.db (geofence_wifi table). The latitude and "
                       "longitude come from the base columns when set and from the "
                       "*_major columns otherwise; the Coordinate Source column names which "
                       "pair supplied them.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Coordinates of 1000.0 (the declared column default) or -1.0 (held on rows "
                 "of the tested images and treated by this parser as unset) are reported "
                 "empty.",
        "paths": ('*/system/wifigeofence.db*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "anne_a15": "Android 15 | 11 rows",
            "galaxys10_a10": "Android 10 | 4 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 14 rows",
        },
    },
    "samsungWifiControlHistory": {
        "name": "Samsung WiFi Control History",
        "description": "Which callers turned Wi-Fi on or off, from the Samsung WifiHistory.db "
                       "(WifiHistory table): one row per caller with the time of its most "
                       "recent recorded toggle, the time of its first, how many times it "
                       "enabled and disabled Wi-Fi, and the direction of its last toggle.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Meanings come from the writer in the Samsung framework.jar of the "
                 "s20fe_a13 image (DatabaseHelperForHistory and ContentProviderHelper): a "
                 "toggle by a caller already in the table updates its row, so the counts "
                 "are totals and the individual earlier toggles are not kept. Last Toggle "
                 "maps last_control 1 to Enabled and 0 to Disabled, as the writer defines "
                 "them; any other value is shown as stored. Both times are written from "
                 "the system clock in milliseconds and shown in UTC. The Wi-Fi service "
                 "records the caller as android when it gets no name or the named caller's "
                 "request does not match the state Wi-Fi reached, and Samsung's "
                 "Auto Wi-Fi feature records itself as samsung.wifi.autowifi (source-read; "
                 "not seen in the tested images). A caller holding the network settings "
                 "permission can also record a name of its choosing through a system API. "
                 "The table is cleared when the Wi-Fi service runs its factory reset. On "
                 "samsung_a166u_a16_known_20261117 a logged Settings switch Off and then On "
                 "added one to each count on the com.android.settings row, set Last Toggle "
                 "to Enabled and set Last Toggle Time to the logged On tap, to the second. "
                 "In the Android 13 code read, the Wi-Fi state listener writes once Wi-Fi "
                 "reports enabled or disabled, so on that path the time can trail the tap. "
                 "The conrol_id key (spelled so in the schema) is not shown; it only orders "
                 "rows by when each caller was first recorded.",
        "paths": ('*/system/WifiHistory.db*',),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 3 rows",
            "anne_a15": "Android 15 | 5 rows",
            "cookbook_a11": "Android 11 | 3 rows",
            "falken_a326u_a13": "Android 13 | 3 rows",
            "galaxys10_a10": "Android 10 | 2 rows",
            "s20fe_a13": "Android 13 | 4 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 3 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 4 rows",
            "samsunga53_a14": "Android 14 | 3 rows",
            "samsungs20_a13": "Android 13 | 3 rows",
            "sharon_a13": "Android 13 | 2 rows",
            "sharon_a14": "Android 14 | 5 rows",
        },
    },
}

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, does_column_exist_in_db

# unset coordinates observed in the data / declared as the column default
COORD_SENTINELS = (-1.0, 1000.0)


def _db_files(context, name_suffix):
    '''Database files matching the suffix, without -wal/-shm sidecars.'''
    return [str(x) for x in context.get_files_found() if str(x).endswith(name_suffix)]


def _ts(value):
    '''CREATION_TIME is a TEXT column; unset values are '', '0' or 0.'''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    return convert_unix_ts_to_utc(value)


def _coord(value):
    if value is None or value in COORD_SENTINELS:
        return ''
    return value


@artifact_processor
def samsungWifiConfigStoreDb(context):
    data_list = []
    source_path = ''

    for file_found in _db_files(context, 'WifiConfigStore.db'):
        # older One UI versions do not have the CREATION_TIME column
        creation_column = 'CREATION_TIME' if does_column_exist_in_db(
            file_found, 'configs', 'CREATION_TIME') else "''"
        # older One UI versions (seen on Android 11) also lack NETWORK_DISABLE_REASON
        disable_reason_column = 'NETWORK_DISABLE_REASON' if does_column_exist_in_db(
            file_found, 'configs', 'NETWORK_DISABLE_REASON') else "''"
        db_records = get_sqlite_db_records(file_found, f'''
            SELECT {creation_column}, CONFIG_KEY, NETWORK_SCORE, CAPTIVE_PORTAL, LOCK_DOWN,
                   NO_INTERNET_ACCESS_EXPECTED, {disable_reason_column}
            FROM configs
            ORDER BY _ID
        ''')

        for row in db_records:
            source_path = file_found
            data_list.append((
                _ts(row[0]),
                row[1],
                row[2],
                row[3],
                row[4],
                row[5],
                row[6],
            ))

    data_headers = (
        ('Creation Time', 'datetime'),
        'Config Key',
        'Network Score',
        'Captive Portal',
        'Lock Down',
        'No Internet Access Expected',
        'Network Disable Reason',
    )
    return data_headers, data_list, source_path


@artifact_processor
def samsungWifiGeofence(context):
    data_list = []
    source_path = ''

    for file_found in _db_files(context, 'wifigeofence.db'):
        db_records = get_sqlite_db_records(file_found, '''
            SELECT time, time_major, config_key, bssid, latitude, longitude,
                   latitude_major, longitude_major, location_id, network_id
            FROM geofence_wifi
            ORDER BY _id
        ''')

        for row in db_records:
            source_path = file_found
            latitude, longitude = _coord(row[4]), _coord(row[5])
            coord_source = 'latitude/longitude'
            if latitude == '' or longitude == '':
                latitude, longitude = _coord(row[6]), _coord(row[7])
                coord_source = 'latitude_major/longitude_major' if latitude != '' else ''
            data_list.append((
                _ts(row[0]),
                _ts(row[1]),
                row[2],
                row[3],
                latitude,
                longitude,
                coord_source,
                _coord(row[6]),
                _coord(row[7]),
                row[8],
                row[9],
            ))

    data_headers = (
        ('Time', 'datetime'),
        ('Time Major', 'datetime'),
        'Config Key',
        'BSSID',
        'Latitude',
        'Longitude',
        'Coordinate Source',
        'Latitude Major',
        'Longitude Major',
        'Location ID',
        'Network ID',
    )
    return data_headers, data_list, source_path


LAST_TOGGLE = {1: 'Enabled', 0: 'Disabled'}


@artifact_processor
def samsungWifiControlHistory(context):
    data_list = []
    source_path = ''

    for file_found in _db_files(context, 'WifiHistory.db'):
        db_records = get_sqlite_db_records(file_found, '''
            SELECT time_stamp, first_control, package_name, last_control,
                   enable_number, disable_number
            FROM WifiHistory
            ORDER BY time_stamp
        ''')

        source_path = file_found
        for row in db_records:
            data_list.append((
                _ts(row[0]),
                _ts(row[1]),
                row[2],
                LAST_TOGGLE.get(row[3], row[3]),
                row[4],
                row[5],
            ))

    data_headers = (
        ('Last Toggle Time', 'datetime'),
        ('First Toggle Time', 'datetime'),
        'Caller',
        'Last Toggle',
        'Enable Count',
        'Disable Count',
    )
    return data_headers, data_list, source_path
