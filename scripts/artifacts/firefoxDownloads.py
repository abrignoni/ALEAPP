__artifacts_v2__ = {
    "get_firefoxDownloads": {
        "name": "Firefox - Downloads",
        "description": "Firefox downloads (created time, file name, URL, MIME type, size, status and destination) from the mozac downloads database.",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "notes": "Two schema variants are handled: destination_directory and directory_path. Reference: Mozilla android-components, 'DownloadState.Status (INITIATED=1, DOWNLOADING=2, PAUSED=3, CANCELLED=4, FAILED=5, COMPLETED=6); statuses 3 to 6 are shown as Paused, Canceled, Failed and Finished, and statuses 1 and 2 and any other value are shown as stored', https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/mobile/android/android-components/components/browser/state/src/main/java/mozilla/components/browser/state/state/content/DownloadState.kt Browser is the app's package name, so Tor Browser and other browsers built on Firefox for Android are listed too. The databases of every Android user are read, and a row that several copies of one database share is listed once. No image checked has a row.",
        "requirements": "none",
        "category": "Browsers",
        "paths": ('*/databases/mozac_downloads_database*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "emu_a15_oss_v6": "Android 15 | 0 rows",
            "emu_a15_oss_v7": "Android 15 | 0 rows",
            "emu_a15_oss_v9": "Android 15 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
        },
    }
}

from scripts.artifacts.firefox import gecko_rows
from scripts.ilapfuncs import artifact_processor, convert_human_ts_to_utc, get_sqlite_db_records


def _query(path):
    # Two schema variants are handled: destination_directory and directory_path
    columns = [row[1] for row in get_sqlite_db_records(path, 'PRAGMA table_info(downloads)')]
    directory = 'directory_path' if 'directory_path' in columns else 'destination_directory'
    return f'''
        SELECT
        datetime(created_at/1000,'unixepoch') AS CreatedDate,
        file_name,
        url,
        content_type,
        content_length,
        CASE status
            WHEN 3 THEN 'Paused'
            WHEN 4 THEN 'Canceled'
            WHEN 5 THEN 'Failed'
            WHEN 6 THEN 'Finished'
            ELSE status
        END AS Status,
        {directory}
        FROM downloads'''


@artifact_processor
def get_firefoxDownloads(context):
    rows, sources = gecko_rows(context, 'mozac_downloads_database', _query)
    data_list = [(convert_human_ts_to_utc(r[0]), *r[1:]) for r in rows]

    data_headers = (
        ('Created Timestamp', 'datetime'),
        'File Name',
        'URL',
        'MIME Type',
        'File Size (Bytes)',
        'Status',
        'Destination Directory',
        'Browser',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
