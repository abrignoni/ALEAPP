__artifacts_v2__ = {
    "get_firefoxTopSites": {
        "name": "Firefox - Top Sites",
        "description": "Pinned sites that the browser did not add itself (created time, title and URL) from the top_sites database.",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Sites stored with is_default 1 are left out: the cited code uses it to identify the sites added by the application (https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/mobile/android/android-components/components/feature/top-sites/src/main/java/mozilla/components/feature/top/sites/PinnedSiteStorage.kt#L34-L35). They were all the rows on the images in sample_data. Created Timestamp is created_at, read as Unix milliseconds. Browser is the app's package name, so Tor Browser and other browsers built on Firefox for Android are listed too. The databases of every Android user are read, and a row that several copies of one database share is listed once.",
        "paths": ('*/databases/top_sites*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "emu_a15_oss_v6": "Android 15 | 0 rows",
            "emu_a15_oss_v7": "Android 15 | 0 rows",
            "emu_a15_oss_v9": "Android 15 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
        },
    }
}

from scripts.artifacts.firefox import gecko_rows
from scripts.ilapfuncs import artifact_processor, convert_human_ts_to_utc

QUERY = '''
    SELECT datetime(NULLIF(created_at,0)/1000,'unixepoch') AS CreatedDate, title, url
    FROM top_sites
    WHERE is_default IS NOT 1'''


@artifact_processor
def get_firefoxTopSites(context):
    rows, sources = gecko_rows(context, 'top_sites', QUERY)
    data_list = [(convert_human_ts_to_utc(r[0]), *r[1:]) for r in rows]

    data_headers = (
        ('Created Timestamp', 'datetime'),
        'Title',
        'URL',
        'Browser',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
