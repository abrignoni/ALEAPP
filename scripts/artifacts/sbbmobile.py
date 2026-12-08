__artifacts_v2__ = {
    "cff_searched_places": {
        "name": "SBB Mobile - Searched places",
        "description": "Rows of the SearchedPlaces table: title, favorite flag, type, coordinates and the stored timestamp as UTC. What event the timestamp marks is not established.",
        "author": "jerome.arn@vd.ch, @AlexisBrignoni, Codex",
        "creation_date": "2026-03-26",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": (
            "Timestamp (UTC) is the table's timestamp column read as Unix milliseconds and "
            "rendered in UTC. What event it marks is not established. The millisecond reading is "
            "the one measured on the SearchHistory timestamp column of the same database on "
            "galaxys10_a10 (4 of 4 values are 13-digit integers that give April 2021 dates); "
            "that image has no SearchedPlaces table, so the reading is not measured for this "
            "table. The Type names for the stored 'a', 'p', 'c' "
            "and 's' values are the labels this parser assigns; the source for them is not "
            "established, and any other value is shown as "
            "stored."
        ),
        "paths": ('*/data/ch.sbb.mobile.*/databases/SbbMobile.db*'),
        "output_types": "standard",
        "html_columns": ['location of places (link)'],
        "artifact_icon": "search",
        "sample_data": {
            "galaxys10_a10": "Android 10 | ch.sbb.mobile.android.b2c vc 111004052 | 0 rows",
        }
    },
    "cff_search_history": {
        "name": "SBB Mobile - Search History",
        "description": "Search history records stored by the application",
        "author": "jerome.arn@vd.ch, @AlexisBrignoni, Codex",
        "creation_date": "2026-03-26",
        "last_update_date": "2026-08-01",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": (
            "Timestamps are rendered in UTC. The Departure (type) and Destination (type) "
            "names for the stored 'a', 'p', 'c' and 's' values are the labels this parser "
            "assigns; the source for them is not established, and any other value is shown as "
            "stored. Result Coordinates are the "
            "latitude and longitude stored on the search row. What place they describe is not "
            "established. Nothing in the row shows they are the location of the device when the "
            "search was made."
        ),
        "paths": ('*/data/ch.sbb.mobile.*/databases/SbbMobile.db*'),
        "output_types": "standard",
        "html_columns": ['Result Coordinates (link)'],
        "artifact_icon": "search",
        "sample_data": {
            "galaxys10_a10": "Android 10 | ch.sbb.mobile.android.b2c vc 111004052 | 4 rows",
        }
    },
    "cff_travel_cards": {
        "name": "SBB Mobile - Travel Cards",
        "description": "Information about public transportation pass linked to application",
        "author": "jerome.arn@vd.ch, @AlexisBrignoni, Codex",
        "creation_date": "2026-03-26",
        "last_update_date": "2026-08-09",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "",
        "paths": ('*/data/ch.sbb.mobile.*/databases/SbbMobile.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "galaxys10_a10": "Android 10 | ch.sbb.mobile.android.b2c vc 111004052 | 0 rows",
        }
    },
    "cff_purchased_tickets": {
        "name": "SBB Mobile - Ticket Purchased recently",
        "description": "List of purchased tickets recorded in the PurchasedTickets table",
        "author": "jerome.arn@vd.ch, @AlexisBrignoni, Codex",
        "creation_date": "2026-03-26",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": (
            "Refund State shows the refundState value as stored. What each stored state means "
            "is not established. The one registered image holding this table, galaxys10_a10, "
            "has no rows in it."
        ),
        "paths": ('*/data/ch.sbb.mobile.*/databases/SbbMobile.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "star",
        "sample_data": {
            "galaxys10_a10": "Android 10 | ch.sbb.mobile.android.b2c vc 111004052 | 0 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, \
    get_sqlite_db_records, logfunc, null_absent_columns, does_table_exist_in_db
from scripts.html_safe import esc


@artifact_processor
def cff_purchased_tickets(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "SbbMobile.db")

    if source_path:
        query = '''
            SELECT
                validFrom,
                validUntil,
                traveler,
                refundState,
                paymentMethodType,
                displayInfo_ticketType,
                displayInfo_titleLine_firstSegment,
                displayInfo_titleLine_lastSegment
            FROM
                PurchasedTickets
        '''

        data_headers = ("Valid from", "Valid until", "Traveler", "Refund State",
                        "Payment method", "Ticket description", "Ticket departure", "Ticket destination")
        db_records = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, db_records, source_path
    else:
        logfunc('No Data')


@artifact_processor
def cff_searched_places(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "SbbMobile.db")
    data_list = []

    if source_path and not does_table_exist_in_db(source_path, 'SearchedPlaces'):
        # Older app generations have no SearchedPlaces table (their searches
        # live in SearchHistory, covered by the CFF search history artifact).
        logfunc(f'CFF searched places: {source_path} has no SearchedPlaces table; no rows reported')
        return (("Timestamp (UTC)", "datetime"), "Title", "Is favorite", "Type",
                "location of places (link)"), data_list, source_path

    if source_path:
        query = '''
            SELECT
                datetime(timestamp/1000, 'unixepoch'),
                title,
                CASE
                    WHEN favorite THEN "True"
                    ELSE "False"
                END AS favorite,
                CASE
                    WHEN type == "a" THEN "Address"
                    WHEN type == "p" THEN "POI"
                    WHEN type == "c" THEN "Coordinate"
                    WHEN type == "s" THEN "Station"
                    ELSE type
                END AS type,
                latitude,
                longitude
            FROM
                SearchedPlaces
        '''

        data_headers = (("Timestamp (UTC)", "datetime"), "Title", "Is favorite", "Type",
                        "location of places (link)")
        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        data_list = [
            record[:4] + (coordinate_to_osm(record[4], record[5]),)
            for record in db_records]

        return data_headers, data_list, source_path
    else:
        logfunc('No Data')


@artifact_processor
def cff_search_history(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "SbbMobile.db")
    data_list = []

    if source_path:
        query = '''
                SELECT
                datetime(timestamp/1000, 'unixepoch'),
                departure,
                CASE
                    WHEN departureType == "a" THEN "Address"
                    WHEN departureType == "p" THEN "POI"
                    WHEN departureType == "c" THEN "Coordinate"
                    WHEN departureType == "s" THEN "Station"
                    ELSE departureType
                END AS departureType,
                target,
                CASE
                    WHEN targetType == "a" THEN "Address"
                    WHEN targetType == "p" THEN "POI"
                    WHEN targetType == "c" THEN "Coordinate"
                    WHEN targetType == "s" THEN "Station"
                    ELSE targetType
                END AS targetType,
                latitude,
                longitude
            FROM
                SearchHistory
        '''

        data_headers = (("Search timestamp (UTC)", "datetime"), "Departure", "Departure (type)", "Destination",
                        "Destination (type)", "Result Coordinates (link)")
        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        data_list = [
            record[:5] + ((coordinate_to_osm(record[5], record[6]),) if record[5] and record[6] else ("",))
            for record in db_records
        ]

        return data_headers, data_list, source_path
    else:
        logfunc('No Data')


@artifact_processor
def cff_travel_cards(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "SbbMobile.db")
    data_list = []

    if source_path and not does_table_exist_in_db(source_path, 'SwissPassTravelCards'):
        # Older app generations have no SwissPassTravelCards table.
        logfunc(f'CFF travel cards: {source_path} has no SwissPassTravelCards table; no rows reported')
        return ("Name", "Type", "Contract ID", "Valid From", "Valid To", "Contract state"), data_list, source_path

    if source_path:
        query = '''
            SELECT
                name,
                type,
                contract_id,
                valid_from,
                valid_to,
                contract_state
            FROM
                SwissPassTravelCards
        '''

        data_headers = ("Name", "Type", "Contract ID", "Valid From", "Valid To", "Contract state")
        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        data_list = [record[:6] for record in db_records]
        return data_headers, data_list, source_path
    else:
        logfunc('No Data')


def coordinate_to_osm(lat, lon):
    return f"https://www.openstreetmap.org/?mlat={esc(lat)}&mlon={esc(lon)}&zoom=15"
