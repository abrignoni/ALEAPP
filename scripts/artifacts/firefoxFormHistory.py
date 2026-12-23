__artifacts_v2__ = {
    "get_firefoxFormHistory": {
        "name": "Firefox - Form History",
        "description": "Firefox saved form entries (field name, value, times used, first and last used times) from formhistory.sqlite.",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "firstUsed and lastUsed are read as microseconds. Browser is the app's package name, so Tor Browser and other browsers built on Firefox for Android are listed too. The databases of every Android user are read, and a row that several copies of one database share is listed once. On the images in sample_data every row came from org.mozilla.firefox and Android user 0.",
        "paths": ('*/files/mozilla/*/formhistory.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "pixel3_a11": "Android 11 | 31 rows",
            "pixel3_a12": "Android 12 | 32 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 0 rows",
        },
    }
}

from scripts.artifacts.firefox import gecko_rows
from scripts.ilapfuncs import artifact_processor, convert_human_ts_to_utc

QUERY = '''
    SELECT
    datetime(firstUsed/1000000, 'unixepoch') AS FirstUsed,
    datetime(lastUsed/1000000, 'unixepoch') AS LastUsed,
    fieldname,
    value,
    timesUsed,
    id
    FROM moz_formhistory
    ORDER BY id ASC'''


@artifact_processor
def get_firefoxFormHistory(context):
    rows, sources = gecko_rows(context, 'formhistory.sqlite', QUERY)
    data_list = [(convert_human_ts_to_utc(r[0]), convert_human_ts_to_utc(r[1]), *r[2:]) for r in rows]

    data_headers = (
        ('First Used Timestamp', 'datetime'),
        ('Last Used Timestamp', 'datetime'),
        'Field Name',
        'Value',
        'Times Used',
        'ID',
        'Browser',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
