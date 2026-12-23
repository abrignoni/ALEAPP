__artifacts_v2__ = {
    "contacts": {
        "name": "Contacts",
        "description": "Contact records in the Android contacts database with their phone numbers and email addresses "
                       "and the account or app each record belongs to",
        "author": "Mark McKinnon, @AlexisBrignoni, Claude",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Reads contacts2.db and contacts.db; the test images hold only contacts2.db. One row per "
                 "phone number or email address of each raw contact, and one row for a raw contact that has "
                 "neither: 106 of the 337 rows on the images in sample_data. A chat app's own record of a "
                 "person can look like that. Android joins the raw contacts it takes to be one person, so a "
                 "person can have several rows, one or more per account. Display Name is the name of the "
                 "joined contact, or the raw contact's own name when there is none; 1 row, on sharon_a13, has "
                 "no joined contact and so no Contact Last Updated. Account Type and Account Name are the "
                 "accounts row each raw contact points to, as stored; a blank pair means the database names no "
                 "account for it (5 rows). Contact Last Updated is contact_last_updated_timestamp of the "
                 "joined contact, in Unix milliseconds. Android documents it as the last update to any data of "
                 "the contact, including deletes and inserts of underlying data "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/1cdfff555f4a21f71ccc978290e2e212e2f8b168/core/java/android/provider/ContactsContract.java#L1076-L1081), "
                 "so it need not be the time the contact was added. Samsung's own contacts provider, on 10 of "
                 "the images, was not read as code; its values are read the same way. On pixel7a_a14 it held "
                 "one value on all 33 rows. Other details a contact can hold (postal addresses, notes, chat "
                 "app profile links, photos) and the deleted_contacts table, whose only columns are contact_id "
                 "and contact_deleted_timestamp on the test images, are not reported.",
        "paths": ('*/com.android.providers.contacts/databases/contact*', '*/com.samsung.android.providers.contacts/databases/contact*'),
        "output_types": ["html","tsv","lava"],
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.providers.contacts | 11 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.contacts | 21 rows",
            "galaxys10_a10": "Android 10 | com.samsung.android.providers.contacts | 3 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.samsung.android.providers.contacts | 13 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.contacts | 4 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.contacts | 6 rows",
            "sharon_a13": "Android 13 | com.samsung.android.providers.contacts | 33 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.contacts | 53 rows",
            "adams_ss135dl_a13": "Android 13 | com.samsung.android.providers.contacts | 7 rows",
            "falken_a326u_a13": "Android 13 | com.samsung.android.providers.contacts | 11 rows",
            "dragna_pixel9a_a16": "Android 16 | com.android.providers.contacts | 11 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.contacts | 4 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.contacts | 25 rows",
            "pixel3_a12": "Android 12 | com.android.providers.contacts | 18 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.contacts | 33 rows",
            "russell_a14": "Android 14 | com.android.providers.contacts | 26 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.contacts | 5 rows",
            "hickman_a13": "Android 13 | com.android.providers.contacts | 31 rows",
            "pixel3_a11": "Android 11 | com.android.providers.contacts | 18 rows",
            "emu_a15_oss_v16": "Android 15 | com.android.providers.contacts | 2 rows",
            "emu_a15_oss_v10": "Android 15 | com.android.providers.contacts | 2 rows",
        },
    }
}

import os
import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_column_exist_in_db,
                               logfunc, open_sqlite_db_readonly)

PHONE = 'vnd.android.cursor.item/phone_v2'
EMAIL = 'vnd.android.cursor.item/email_v2'


def _query(file_name):
    """The contacts query for the columns this database has."""
    def has(table, column):
        return does_column_exist_in_db(file_name, table, column)

    updated = 'contacts.contact_last_updated_timestamp' if has('contacts', 'contact_last_updated_timestamp') else 'NULL'
    name, name_join = 'raw_contacts.display_name', ''
    if has('contacts', 'name_raw_contact_id'):
        name = 'COALESCE(name_raw_contact.display_name, raw_contacts.display_name)'
        name_join = 'LEFT JOIN raw_contacts AS name_raw_contact ON name_raw_contact._id = contacts.name_raw_contact_id'
    if has('raw_contacts', 'account_id'):
        account = 'accounts.account_type, accounts.account_name'
        account_join = 'LEFT JOIN accounts ON accounts._id = raw_contacts.account_id'
    elif has('raw_contacts', 'account_type'):
        account, account_join = 'raw_contacts.account_type, raw_contacts.account_name', ''
    else:
        account, account_join = 'NULL, NULL', ''
    return f'''
        SELECT {updated}, {name} AS contact_name, details.mimetype, details.data1, {account}
          FROM raw_contacts
          LEFT JOIN contacts ON contacts._id = raw_contacts.contact_id
          {name_join}
          {account_join}
          LEFT JOIN (SELECT data._id AS data_id, data.raw_contact_id, data.data1, mimetypes.mimetype
                       FROM data JOIN mimetypes ON mimetypes._id = data.mimetype_id
                      WHERE mimetypes.mimetype IN ('{PHONE}', '{EMAIL}') AND data.data1 IS NOT NULL) AS details
                 ON details.raw_contact_id = raw_contacts._id
         ORDER BY contact_name, contacts._id, raw_contacts._id, details.data_id'''


@artifact_processor
def contacts(context):
    file_rows = []
    source_paths = []

    for file_found in unique_files(context, keep_differing_views=True):
        file_name = str(file_found)
        if os.path.basename(file_name) not in ('contacts2.db', 'contacts.db'):  # skip -journal and other files
            continue
        relative = context.get_relative_path(file_name)
        source_paths.append(file_name)
        db = open_sqlite_db_readonly(file_name)
        if db is None:
            continue
        try:
            rows = db.execute(_query(file_name)).fetchall()
        except sqlite3.Error as error:
            logfunc(f'Contacts query error for {relative}: {error}')
            rows = []
        finally:
            db.close()
        user = android_user(relative)
        contact_rows = []
        for updated, name, mimetype, value, account_type, account_name in rows:
            contact_rows.append((
                convert_unix_ts_to_utc(updated) if updated else '',
                name,
                value if mimetype == PHONE else '',
                value if mimetype == EMAIL else '',
                account_type or '',
                account_name or '',
                user))
        file_rows.append((file_name, contact_rows))

    data_headers = (('Contact Last Updated', 'datetime'), 'Display Name', ('Phone Number', 'phonenumber'),
                    'Email Address', 'Account Type (as stored)', 'Account Name (as stored)', 'Android User')
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(source_paths)
