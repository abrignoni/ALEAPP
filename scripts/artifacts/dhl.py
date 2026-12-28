__artifacts_v2__ = {
    "dhl_tracked_shipments": {
        "name": "DHL - Tracked Shipments",
        "description": "Parses the DHL Android app's tracked shipment table, with the airway bill number and the "
                       "search date text each row stores.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "One row per row of the TBL_TRACK_SHIPMENT table. When an extraction "
                 "holds the same database under more than one storage path and the copies differ, each "
                 "is read and a row they share is reported once. A copy in a rollback folder is read "
                 "as a file of its own. Android User is taken from the folder the database sits in and "
                 "is blank when that names no user. Airway Bill is the "
                 "airWayBill column and Search Date is the search_date column, as stored; what "
                 "action writes a row was not established beyond the table and column names. "
                 "User ID (user_id) is the user_id column, as stored; one of the two rows on "
                 "the tested device carried a zero value, whose meaning is not established, "
                 "and whether the column refers to the _id of a TBL_USERSETTING row was not "
                 "established. Search Date "
                 "is stored as text with no zone; which clock wrote it is not established. The "
                 "module passes the text on as stored and does not declare the column as a "
                 "date and time, so the text is not converted. A row does not "
                 "show that the account holder is the sender or recipient "
                 "of that shipment. Field mapping was done against a private sample provided "
                 "by Mattia; no sample data is recorded for it.",
        "paths": ('*/com.dhl.exp.dhlmobile/databases/dhledb.db*',),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "artifact_icon": "package"
    },
    "dhl_account": {
        "name": "DHL - Account and Settings",
        "description": "Parses the rows of the DHL Android app's user settings table, with the "
                       "notification and language settings each row stores.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "One row per row of the TBL_USERSETTING table. When an extraction "
                 "holds the same database under more than one storage path and the copies differ, each "
                 "is read and a row they share is reported once. A copy in a rollback folder is read "
                 "as a file of its own. Android User is taken from the folder the database sits in and "
                 "is blank when that names no user. Setting Row ID (_id) is the "
                 "_id column of that row, as stored; whether it identifies an account, and "
                 "whether it equals the user_id on the tracked "
                 "shipment rows, was not established. Language and the notification flags are "
                 "the "
                 "settings the record carries, reported as stored. The same database also holds "
                 "a large catalogue of countries, currencies and shipping package types; those "
                 "tables are not "
                 "reported. Field mapping was done against a private sample provided by "
                 "Mattia; no sample data is recorded for it.",
        "paths": ('*/com.dhl.exp.dhlmobile/databases/dhledb.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user"
    },
}

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc


def _text(value):
    '''A stored value as text, with a stored null read as absent.'''
    return '' if value is None else str(value)


def _rows(path, statement):
    '''The rows a statement returns, or nothing when the table is absent.'''
    try:
        return list(get_sqlite_db_records(path, statement))
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'DHL: could not read from dhledb.db: {error}')
        return []


@artifact_processor
def dhl_tracked_shipments(context):
    file_rows = []
    for path, user in user_files(context, 'dhledb.db', keep_differing_views=True):
        rows = []
        for user_id, airway_bill, search_date in _rows(
                path, 'SELECT user_id, airWayBill, search_date FROM TBL_TRACK_SHIPMENT'):
            rows.append((
                _text(search_date),
                _text(airway_bill),
                _text(user_id),
                user,
            ))
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)
    data_list.sort(key=lambda r: (str(r[0]), str(r[1])), reverse=True)

    data_headers = (
        'Search Date',
        'Airway Bill',
        'User ID (user_id)',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def dhl_account(context):
    file_rows = []
    for path, user in user_files(context, 'dhledb.db', keep_differing_views=True):
        rows = []
        for row in _rows(path, '''
                SELECT _id, languageCd, notifyShipment, notifyPromotion,
                       notifyInfo
                FROM TBL_USERSETTING'''):
            identifier, language, notify_shipment, notify_promo, notify_info = row
            rows.append((
                _text(identifier),
                _text(language),
                _text(notify_shipment),
                _text(notify_promo),
                _text(notify_info),
                user,
            ))
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)

    data_headers = (
        'Setting Row ID (_id)',
        'Language',
        'Notify Shipment (as stored)',
        'Notify Promotion (as stored)',
        'Notify Info (as stored)',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)
