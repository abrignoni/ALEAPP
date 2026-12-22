__artifacts_v2__ = {
    "get_chromeMediaHistorySessions": {
        "name": "Chromium - Media History - Sessions",
        "description": "Parses Media History playback sessions from Chromium Based Browsers",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Claude",
        "creation_date": "2021-01-26",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "No tested image has rows: Chrome's Media History database was present on three of the 21 "
                 "images run, and its playback, playbackSession and origin tables were empty on each, so the "
                 "columns have not been seen filled. Browser Name comes from the app package by a text match: "
                 "brave, microsoft (shown as Edge), opera and android.chrome. The app_sbrowser folder is shown "
                 "as Samsung Internet. A store in an app_webview folder is shown by its package name, also "
                 "when the package is a browser's. Any other app is shown by its package name, or Unknown when "
                 "the path has none. Android User is the user in the path (0 for data/data) and is blank for a "
                 "file outside an app data folder.",
        "paths": ('*/app_chrome/Default/Media History*', '*/app_sbrowser/Default/Media History*', '*/app_opera/Media History*', '*/app_webview/Default/Media History*'),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
        },
    },
    "get_chromeMediaHistoryPlaybacks": {
        "name": "Chromium - Media History - Playbacks",
        "description": "Parses Media History playbacks from Chromium Based Browsers",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Claude",
        "creation_date": "2021-01-26",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "No tested image has rows: Chrome's Media History database was present on three of the 21 "
                 "images run, and its playback, playbackSession and origin tables were empty on each, so the "
                 "columns have not been seen filled. Browser Name comes from the app package by a text match: "
                 "brave, microsoft (shown as Edge), opera and android.chrome. The app_sbrowser folder is shown "
                 "as Samsung Internet. A store in an app_webview folder is shown by its package name, also "
                 "when the package is a browser's. Any other app is shown by its package name, or Unknown when "
                 "the path has none. Android User is the user in the path (0 for data/data) and is blank for a "
                 "file outside an app data folder.",
        "paths": ('*/app_chrome/Default/Media History*', '*/app_sbrowser/Default/Media History*', '*/app_opera/Media History*', '*/app_webview/Default/Media History*'),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
        },
    },
    "get_chromeMediaHistoryOrigins": {
        "name": "Chromium - Media History - Origins",
        "description": "Parses Media History origins from Chromium Based Browsers",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Claude",
        "creation_date": "2021-01-26",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "No tested image has rows: Chrome's Media History database was present on three of the 21 "
                 "images run, and its playback, playbackSession and origin tables were empty on each, so the "
                 "columns have not been seen filled. Browser Name comes from the app package by a text match: "
                 "brave, microsoft (shown as Edge), opera and android.chrome. The app_sbrowser folder is shown "
                 "as Samsung Internet. A store in an app_webview folder is shown by its package name, also "
                 "when the package is a browser's. Any other app is shown by its package name, or Unknown when "
                 "the path has none. Android User is the user in the path (0 for data/data) and is blank for a "
                 "file outside an app data folder.",
        "paths": ('*/app_chrome/Default/Media History*', '*/app_sbrowser/Default/Media History*', '*/app_opera/Media History*', '*/app_webview/Default/Media History*'),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
        },
    }
}

import sqlite3

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, artifact_processor, convert_human_ts_to_utc
from scripts.artifacts.chrome import browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files


def _media_history_files(context):
    for file_found in unique_files(context):
        file_found = str(file_found)
        if not file_found.endswith('Media History'):
            continue  # Skip all other files
        if 'app_sbrowser' not in file_found and '.magisk' in file_found and 'mirror' in file_found:
            continue  # Skip sbin/.magisk/mirror/data/.. , it should be duplicate data
        browser_name = browser_label(file_found)
        yield file_found, browser_name, android_user(context.get_relative_path(file_found))


def _media_history_rows(file_found, browser_name, query):
    '''Run one query against a Media History database.

    Returns None when the database cannot be read, so the caller skips that
    file instead of ending the whole artifact. A Media History file left with
    a non-empty rollback journal is the case to expect: SQLite has to write to
    replay and clear the journal, which a read-only handle cannot do.
    '''
    db = open_sqlite_db_readonly(file_found)
    if db is None:
        return None
    try:
        cursor = db.cursor()
        cursor.execute(query)
        return cursor.fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Unable to read {browser_name} media history in {file_found}: {ex}')
        return None
    finally:
        db.close()


@artifact_processor
def get_chromeMediaHistorySessions(context):
    all_data = []
    data_headers = ['Last Updated', 'Origin ID', 'URL', 'Position', 'Duration', 'Title', 'Artist', 'Album', 'Source Title']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']
    report_files = []

    for file_found, browser_name, user in _media_history_files(context):
        all_rows = _media_history_rows(file_found, browser_name, '''
        select
        datetime(last_updated_time_s-11644473600, 'unixepoch') as last_updated_time_s,
            origin_id,
            url,
            strftime('%H:%M:%S',position_ms/1000, 'unixepoch') as position_ms,
            strftime('%H:%M:%S',duration_ms/1000, 'unixepoch') as duration_ms,
            title,
            artist,
            album,
            source_title
        from playbackSession
        ''')
        if all_rows is None:
            continue

        if len(all_rows) > 0:
            report_files.append(file_found)
            data_list = []
            for row in all_rows:
                data_list.append((convert_human_ts_to_utc(row[0]),row[1],row[2],row[3],row[4],row[5],row[6],row[7],row[8]))

            data_list = [row + (browser_name, user) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Media History - Sessions data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeMediaHistoryPlaybacks(context):
    all_data = []
    data_headers = ['Last Updated', 'ID', 'Origin ID', 'URL', 'Watch Time', 'Has Audio', 'Has Video']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']
    report_files = []

    for file_found, browser_name, user in _media_history_files(context):
        all_rows = _media_history_rows(file_found, browser_name, '''
        select
            datetime(last_updated_time_s-11644473600, 'unixepoch') as last_updated_time_s,
            id,
            origin_id,
            url,
            strftime('%H:%M:%S',watch_time_s, 'unixepoch') as watch_time_s,
            case has_audio
                when 0 then ''
                when 1 then 'Yes'
            end as has_audio,
            case has_video
                when 0 then ''
                when 1 then 'Yes'
            end as has_video
        from playback
        ''')
        if all_rows is None:
            continue

        if len(all_rows) > 0:
            report_files.append(file_found)
            data_list = []
            for row in all_rows:
                data_list.append((convert_human_ts_to_utc(row[0]),row[1],row[2],row[3],row[4],row[5],row[6]))

            data_list = [row + (browser_name, user) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Media History - Playbacks data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeMediaHistoryOrigins(context):
    all_data = []
    data_headers = ['Last Updated', 'ID', 'Origin', 'Aggregate Watchtime']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']
    report_files = []

    for file_found, browser_name, user in _media_history_files(context):
        all_rows = _media_history_rows(file_found, browser_name, '''
        select
            datetime(last_updated_time_s-11644473600, 'unixepoch') as last_updated_time_s,
            id,
            origin,
            cast(aggregate_watchtime_audio_video_s/86400 as integer) || ':' || strftime('%H:%M:%S', aggregate_watchtime_audio_video_s ,'unixepoch') as aggregate_watchtime_audio_video_s
        from origin
        ''')
        if all_rows is None:
            continue

        if len(all_rows) > 0:
            report_files.append(file_found)
            data_list = []
            for row in all_rows:
                data_list.append((convert_human_ts_to_utc(row[0]),row[1],row[2],row[3]))

            data_list = [row + (browser_name, user) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Media History - Origins data available')

    return all_data_headers, all_data, '\n'.join(report_files)
