__artifacts_v2__ = {
    "accounts_ce": {
        "name": "Accounts_ce",
        "description": "Application accounts recorded in accounts_ce.db",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-03-02",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per accounts row in each user's accounts_ce.db. Android User is the "
                 "folder above the database, which the module requires to be a number.",
        "paths": ('*/system_ce/*/accounts_ce.db*'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "user",
        "sample_data": {
            "anne_a15": "Android 15 | 9 rows",
            "galaxys10_a10": "Android 10 | 4 rows",
            "hc_pixel8pro_a16": "Android 16 | 9 rows",
            "kevin_pocox7_a15": "Android 15 | 8 rows",
            "pixel7a_a14": "Android 14 | 20 rows",
            "samsunga53_a14": "Android 14 | 8 rows",
            "samsungs20_a13": "Android 13 | 16 rows",
            "sharon_a14": "Android 14 | 14 rows",
            "russell_pixel6a_a13": "Android 13 | 8 rows",
            "userb2_a13": "Android 13 | 2 rows",
        }
    },
    "accounts_ce_authtokens": {
        "name": "Authentication tokens",
        "description": "Authentication tokens recorded per account in accounts_ce.db.",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-03-04",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per authtokens row joined to its accounts row, in each user's "
                 "accounts_ce.db. Android User is the folder above the database, which the "
                 "module requires to be a number.",
        "paths": ('*/system_ce/*/accounts_ce.db*'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "key",
        "sample_data": {
            "anne_a15": "Android 15 | 75 rows",
            "galaxys10_a10": "Android 10 | 78 rows",
            "hc_pixel8pro_a16": "Android 16 | 160 rows",
            "kevin_pocox7_a15": "Android 15 | 122 rows",
            "pixel7a_a14": "Android 14 | 162 rows",
            "samsunga53_a14": "Android 14 | 130 rows",
            "samsungs20_a13": "Android 13 | 107 rows",
            "sharon_a14": "Android 14 | 107 rows",
            "russell_pixel6a_a13": "Android 13 | 227 rows",
            "userb2_a13": "Android 13 | 108 rows",
        }
    },
    "accounts_ce_extras": {
        "name": "Account Extras",
        "description": "Per-account key and value pairs recorded in the extras table of accounts_ce.db.",
        "author": "@AlexisBrignoni, @G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per extras row joined to its accounts row by accounts_id, in each user's "
                 "accounts_ce.db. Android User is the folder above the database, which the module "
                 "requires to be a number, as in Accounts_ce. Account ID is extras.accounts_id as stored, the "
                 "_id of the accounts row it belongs to. An extras row whose account is not in the accounts "
                 "table keeps its Account ID and blank Account Type "
                 "and Account Name, so rows of one missing "
                 "account can still be told apart from rows of another. Keys and values are shown as "
                 "stored; each app chooses its own keys, so their meaning is not interpreted here, and a "
                 "value is not converted to a date. Google Accounts reports four of the com.google keys "
                 "in columns of its own; this artifact lists every key of every account type.",
        "paths": ('*/system_ce/*/accounts_ce.db*'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "key",
        "sample_data": {
            "pixel3_a12": "Android 12 | 438 rows",
            "pixel7a_a14": "Android 14 | 383 rows",
            "samsunga53_a14": "Android 14 | 407 rows",
            "userb2_a13": "Android 13 | 257 rows",
        }
    }
}


from pathlib import Path

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, get_file_path_list_checking_uid, get_sqlite_db_records


def user_databases(context):
    """accounts_ce.db under a numbered user folder, duplicate storage views read once.

    Selection is by the evidence path, so the name of the examiner's case or output folder
    never decides what is read.
    """
    return get_file_path_list_checking_uid([str(path) for path in unique_files(context)],
                                           "accounts_ce.db", -2)


def rows_per_user(path_list, query):
    """Each database's rows with its Android user, the folder above the file, in front."""
    data_list = []
    for file in path_list:
        user = Path(file).parts[-2]
        for record in get_sqlite_db_records(file, query):
            data_list.append((user, *record))
    return data_list


@artifact_processor
def accounts_ce(context):
    source_path_list = user_databases(context)
    query = '''
    SELECT
        type,
        name,
        password
    FROM
    accounts
    '''

    data_headers = ('Android User', 'Account Type', 'Account Name', 'Password')

    data_list = rows_per_user(source_path_list, query)
    source_path = '\n'.join(source_path_list)

    return data_headers, data_list, source_path


@artifact_processor
def accounts_ce_authtokens(context):
    source_path_list = user_databases(context)
    query = '''
    SELECT
        accounts.type,
        accounts.name,
        authtokens.type,
        authtokens.authtoken
    FROM accounts, authtokens
    WHERE
        accounts._id = authtokens.accounts_id
    '''

    data_headers = ('Android User', 'Account Type', 'Account Name', 'Authtoken Type', 'Authtoken')

    data_list = rows_per_user(source_path_list, query)
    source_path = '\n'.join(source_path_list)

    return data_headers, data_list, source_path


@artifact_processor
def accounts_ce_extras(context):
    source_path_list = user_databases(context)
    data_headers = ('Android User', 'Account ID', 'Account Type', 'Account Name', 'Key', 'Value')

    query = '''
    SELECT extras.accounts_id, accounts.type, accounts.name, extras.key, extras.value
    FROM extras
    LEFT JOIN accounts ON accounts._id = extras.accounts_id
    '''

    data_list = rows_per_user(source_path_list, query)
    source_path = '\n'.join(source_path_list)

    return data_headers, data_list, source_path
