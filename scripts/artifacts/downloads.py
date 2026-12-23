__artifacts_v2__ = {
    "downloads": {
        "name": "Native Downloads",
        "description": "Download requests recorded by the Android download manager: address, app, saved and requested path, sizes and status",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2023-01-09",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the downloads table of the system download manager, for every "
                 "Android user whose downloads.db is in the extraction. One tested image "
                 "(samsungs20_a13) held a second user. Last Modified is the lastmod column, "
                 "Unix milliseconds: AOSP describes it as the time some interesting status "
                 "changed in the download, so it is not always the time the download finished. "
                 "Status is the AOSP name of the stored code, with the code; a code AOSP does "
                 "not name is shown alone, and the HTTP codes it can hold are not named. Save "
                 "Location is where the file was stored (_data). Requested Path is the name or "
                 "path the app asked for (hint) and can be filled when Save Location is blank, "
                 "so it does not show that a file was written. Deleted shows Yes when the "
                 "deleted column is 1. The request_headers table, which holds the HTTP headers "
                 "an app added to a request, and the cookiedata column are not reported. "
                 "Reference: AOSP, Downloads.java at android-15.0.0_r1, "
                 "https://android.googlesource.com/platform/frameworks/base/+/4e43ad12e1b211f15152e9c5b16b0fe88e6b93f3/core/java/android/provider/Downloads.java#137 "
                 "(columns) and "
                 "https://android.googlesource.com/platform/frameworks/base/+/4e43ad12e1b211f15152e9c5b16b0fe88e6b93f3/core/java/android/provider/Downloads.java#618 "
                 "(status codes).",
        "paths": ('*/com.android.providers.downloads/databases/downloads.db*',),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.providers.downloads | 14 rows",
            "cookbook_a11": "Android 11 | com.android.providers.downloads | 1 row",
            "dragna_pixel9a_a16": "Android 16 | com.android.providers.downloads | 4 rows",
            "emu_a15_oss_v6": "Android 15 | com.android.providers.downloads | 1 row",
            "emu_a15_oss_v7": "Android 15 | com.android.providers.downloads | 1 row",
            "emu_a15_oss_v9": "Android 15 | com.android.providers.downloads | 1 row",
            "galaxys10_a10": "Android 10 | com.android.providers.downloads | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.downloads | 18 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.downloads | 7 rows",
            "hickman_a13": "Android 13 | com.android.providers.downloads | 11 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.downloads | 23 rows",
            "pixel3_a11": "Android 11 | com.android.providers.downloads | 5 rows",
            "pixel3_a12": "Android 12 | com.android.providers.downloads | 10 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.downloads | 6 rows",
            "russell_a14": "Android 14 | com.android.providers.downloads | 10 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.downloads | 16 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.android.providers.downloads | 12 rows",
            "samsunga53_a14": "Android 14 | com.android.providers.downloads | 11 rows",
            "samsungs20_a13": "Android 13 | com.android.providers.downloads | 3 rows",
            "sharon_a13": "Android 13 | com.android.providers.downloads | 6 rows",
            "sharon_a14": "Android 14 | com.android.providers.downloads | 0 rows",
            "userb2_a13": "Android 13 | com.android.providers.downloads | 0 rows",
        },
    }
}

from datetime import datetime, timedelta, timezone
import os
import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc

# Downloads.Impl.STATUS_* at android-15.0.0_r1; the reference is in the notes.
_STATUS = {
    190: 'PENDING', 192: 'RUNNING', 193: 'PAUSED_BY_APP', 194: 'WAITING_TO_RETRY',
    195: 'WAITING_FOR_NETWORK', 196: 'QUEUED_FOR_WIFI', 198: 'INSUFFICIENT_SPACE_ERROR',
    199: 'DEVICE_NOT_FOUND_ERROR', 200: 'SUCCESS', 400: 'BAD_REQUEST', 406: 'NOT_ACCEPTABLE',
    411: 'LENGTH_REQUIRED', 412: 'PRECONDITION_FAILED', 488: 'FILE_ALREADY_EXISTS_ERROR',
    489: 'CANNOT_RESUME', 490: 'CANCELED', 491: 'UNKNOWN_ERROR', 492: 'FILE_ERROR',
    493: 'UNHANDLED_REDIRECT', 494: 'UNHANDLED_HTTP_CODE', 495: 'HTTP_DATA_ERROR',
    496: 'HTTP_EXCEPTION', 497: 'TOO_MANY_REDIRECTS', 498: 'BLOCKED',
}

_QUERY = '''
SELECT lastmod, title, description, uri, _data, hint, mimetype, notificationpackage,
       current_bytes, total_bytes, status, errorMsg, etag,
       CASE is_visible_in_downloads_ui WHEN 0 THEN 'No' WHEN 1 THEN 'Yes' END,
       CASE deleted WHEN 0 THEN '' WHEN 1 THEN 'Yes' END
FROM downloads
'''


def _read(path, query):
    """The rows of a query. A damaged database is logged and keeps the rows read before the damage,
    so it does not cost the other databases their rows."""
    rows = []
    try:
        for row in get_sqlite_db_records(path, query):
            rows.append(row)
    except sqlite3.Error as error:
        logfunc(f'Native Downloads: {os.path.basename(path)} not read completely: {error}')
    return rows


def _ms_to_utc(value):
    """Unix milliseconds as UTC with the milliseconds kept, or None when there is no usable time."""
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=int(value))
    except (TypeError, ValueError, OverflowError):
        return None


def _status(code):
    return f'{_STATUS[code]} ({code})' if code in _STATUS else code


@artifact_processor
def downloads(context):
    file_rows = [
        (path, [(_ms_to_utc(row[0]), *row[1:10], _status(row[10]), *row[11:], user) for row in _read(path, _QUERY)])
        for path, user in user_files(context, 'downloads.db', keep_differing_views=True)]

    data_headers = (('Last Modified', 'datetime'), 'Title', 'Description', 'Download URI',
                    'Save Location', 'Requested Path', 'Mime Type', 'Initiating App Package',
                    'Current Bytes', 'Total Bytes', 'Status', 'Error Message', 'ETAG',
                    'Visible in Downloads UI', 'Deleted', 'Android User')
    return data_headers, union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)
