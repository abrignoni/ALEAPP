__artifacts_v2__ = {
    "google_password_manager": {
        "name": "Google Password Manager - Saved Logins",
        "description": "Saved login entries indexed in Google Play services' chromesync.data_store, with the "
                       "site or app, the sign-on realm and the user name",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per password_index row of com.google.android.gms/databases/chromesync.data_store: "
                 "Origin, Username, Signon Realm and Account are the idx_origin, idx_username, "
                 "idx_signon_realm and account columns as stored, and Entry ID is the id column. An origin "
                 "beginning android:// names an Android app rather than a web site. The saved password is "
                 "not reported: the entry's sync_entities value is a protobuf blob that is not decoded here, "
                 "so whether it holds the password, and in what form, is not established. In Sync Entities "
                 "says whether a sync_entities row with the same account and id exists (empty when the entry's "
                 "account or its id is NULL, as a NULL value cannot be matched), and Deleted Locally "
                 "(as stored) is that row's is_deleted_locally column. Account is the column as stored and "
                 "its form is not interpreted. Whether an entry was saved on this device or synced from "
                 "another device signed in to the same account is not established. The affiliation_data and "
                 "facet_group_data tables, which map sites to apps, and password_local_chrome_data are not "
                 "reported, nor are the protobuf values. Each Android user's database is read; copies "
                 "of one database under several storage views give their shared rows once, and a database "
                 "goes to the source paths once it gave rows. Without a sync_entities table In Sync Entities "
                 "and Deleted Locally are empty. The table holds no time, so the artifact is off the "
                 "timeline.",
        "paths": ('*/com.google.android.gms/databases/chromesync.data_store*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "key",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 4 rows",
            "pixel3_a11": "Android 11 | 20 rows",
            "pixel3_a12": "Android 12 | 24 rows",
            "hickman_a13": "Android 13 | 24 rows",
            "userb2_a13": "Android 13 | 5 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 9 rows"
        }
    },
}

import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, does_table_exist_in_db, logfunc, open_sqlite_db_readonly

_SYNC = '''
    SELECT p.idx_origin, p.idx_username, p.idx_signon_realm, p.account,
           CASE WHEN p.account IS NULL OR p.id IS NULL THEN NULL ELSE s.id IS NOT NULL END,
           s.is_deleted_locally, p.id
    FROM password_index p
    LEFT JOIN sync_entities s ON s.account = p.account AND s.id = p.id
    ORDER BY p.idx_origin
'''
_ALONE = '''
    SELECT idx_origin, idx_username, idx_signon_realm, account, NULL, NULL, id
    FROM password_index
    ORDER BY idx_origin
'''


def _blank(value):
    return '' if value is None else value


@artifact_processor
def google_password_manager(context):
    data_headers = ('Android User', 'Origin', 'Username', 'Signon Realm', 'Account', 'In Sync Entities',
                    'Deleted Locally (as stored)', 'Entry ID')
    file_rows, sources = [], []
    for file_found, user in user_files(context, 'chromesync.data_store', keep_differing_views=True):
        query = _SYNC if does_table_exist_in_db(file_found, 'sync_entities') else _ALONE
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            try:
                rows = db.execute(query).fetchall()
            except sqlite3.Error as ex:
                if query is not _SYNC:
                    raise
                # a sync_entities table without the joined columns: password_index is read on its own
                logfunc(f'Google Password Manager: {context.get_relative_path(file_found)} sync_entities not '
                        f'joined: {type(ex).__name__}; In Sync Entities left blank')
                rows = db.execute(_ALONE).fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Google Password Manager: {context.get_relative_path(file_found)} not read: '
                    f'{type(ex).__name__}')
            continue
        finally:
            db.close()
        file_rows.append((file_found, [
            (user, _blank(origin), _blank(username), _blank(realm), _blank(account),
             '' if in_sync is None else ('Yes' if in_sync else 'No'), _blank(deleted), _blank(entry_id))
            for origin, username, realm, account, in_sync, deleted, entry_id in rows]))
        if rows:
            sources.append(file_found)
    return data_headers, union_view_rows(context, file_rows), '\n'.join(sources)
