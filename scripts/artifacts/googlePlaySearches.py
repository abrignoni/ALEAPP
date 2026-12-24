__artifacts_v2__ = {
    "GooglePlaySearches": {
        "name": "Google Play Searches",
        "description": "Rows of the suggestions table in the Google Play Store suggestions.db: the date (read as Unix milliseconds, UTC), display1 and query columns",
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex",
        "creation_date": "2020-04-02",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Every suggestions.db the paths match is considered; copies of one user's file "
                 "that read the same are read once. Where an extraction holds the "
                 "same user's file under more than one storage path (data/data, data/user/N, "
                 "data_mirror/data_ce) and the copies differ in their bytes or in their -wal "
                 "content, every differing copy is read and the rows are unioned: a row two "
                 "copies share is reported once and a row only one copy holds is reported as "
                 "well. Each Android user's copy is read on its own, and the Android User column "
                 "names the user whose storage held each row; a copy kept in a rollback snapshot "
                 "is shown as that user with the snapshot named, and no row on the tested "
                 "extractions was read from such a snapshot. On russell_a14 and "
                 "russell_pixel6a_a13 the column took the values 0 and 10, and on samsungs20_a13 "
                 "the values 0 and 150, separating two Android users' rows. On the other "
                 "tested extractions with rows Android User held 0 on every row. The Display "
                 "and Query columns held the same value on every tested row. Timestamp is the "
                 "date column read as Unix milliseconds and shown in UTC to the whole second; the "
                 "column is declared LONG and held a 13 digit integer on every row of the "
                 "databases read. A blank or non-numeric date is left blank. The table's CREATE "
                 "statement declares display1 UNIQUE ON CONFLICT REPLACE, so one display1 text "
                 "has at most one row in a database. What causes the app to write a row is not "
                 "established.",
        "paths": ('*/com.android.vending/databases/suggestions.db*'),
        "output_types": "standard",
        'artifact_icon': 'search',
        "sample_data": {
            "anne_a15": "Android 15 | com.android.vending vc 84801930 | 4 rows",
            "galaxys10_a10": "Android 10 | com.android.vending vc 82481710 | 5 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.vending vc 85180930 | 34 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.vending vc 84812830 | 23 rows",
            "pixel7a_a14": "Android 14 | com.android.vending vc 84191730 | 48 rows",
            "samsunga53_a14": "Android 14 | com.android.vending vc 84913330 | 26 rows",
            "samsungs20_a13": "Android 13 | com.android.vending vc 84962330 | 22 rows",
            "sharon_a14": "Android 14 | com.android.vending vc 84222730 | 25 rows",
            "russell_a14": "Android 14 | com.android.vending | 29 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.vending vc 83631220 | 22 rows",
            "userb2_a13": "Android 13 | com.android.vending vc 84371930 | 9 rows",
        }
    }
}

import os
import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc
from scripts.artifacts.storagePathViews import store_user, unique_files, union_view_rows

_EPOCH_UTC = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _ms_to_utc(value):
    """The date column, Unix milliseconds, as a UTC datetime to the whole second."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ''
    try:
        return _EPOCH_UTC + timedelta(seconds=int(value) // 1000)
    except (OverflowError, ValueError):
        return ''


@artifact_processor
def GooglePlaySearches(context):
    sources = []

    query = '''
    SELECT
    date,
    display1,
    query
    from suggestions
    '''

    file_rows = []
    for file_found in unique_files(context, keep_differing_views=True):
        if os.path.basename(file_found) != 'suggestions.db':
            continue
        user = store_user(context.get_relative_path(file_found))
        try:
            db_records = get_sqlite_db_records(file_found, query)
            if isinstance(db_records, list):
                # get_sqlite_db_records returns a list only when the open or the query failed
                continue
            rows = [(_ms_to_utc(record[0]), record[1], record[2], user) for record in db_records]
        except sqlite3.Error as ex:
            logfunc(f'Error reading {file_found}: {ex}')
            continue
        sources.append(file_found)
        file_rows.append((file_found, rows))

    data_list = union_view_rows(context, file_rows)
    data_headers = (('Timestamp', 'datetime'), 'Display', 'Query', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
