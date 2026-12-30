"""Parses Zomato (com.application.zomato): recent locations, Wi-Fi locations, saved addresses, home
feed cells, active orders, saved carts, chat and rider messages, order banners, app events, the
account values in the app's preferences and temporary chat media.

The databases are Room databases in WAL mode; on the tested device SSIDLOCATIONDB kept its table
only in the -wal, so the paths take the sidecars and every database is opened read-only with the
log applied. A recent location's detail is a Java serialized object, read with
scripts/android_memory/java_serial.py. Home feed cells are keyed by S2 cell ids, which are
decoded to the cell's centre here. Orders, carts, messages and banners are also read from the other
states of their database and log, with scripts/sqlite_wal.py.
"""

__artifacts_v2__ = {
    "get_zomato_recent_locations": {
        "name": "Zomato Recent Locations",
        "description": "Parses the recent locations Zomato keeps in ZLocationDB (Z_RECENT_LOCATIONS): the "
                       "stored time, the titles, address text, coordinates, entity type, city and place of "
                       "each location.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per Z_RECENT_LOCATIONS row. Timestamp is the Timestamp column, epoch seconds. The "
                 "other columns come from the row's Bundle, a Java serialized "
                 "com.zomato.android.locationkit.data.ZomatoLocation object whose field names are in the "
                 "stream. Latitude and Longitude are its entityLatitude and entityLongitude; User Defined "
                 "Latitude and Longitude are its userDefined pair and Location Latitude and Longitude its "
                 "location pair. On the tested device the location pair was stored as 0, 0 on all 7 rows; that "
                 "pair is treated as a placeholder, so Location Latitude and Location Longitude held no value "
                 "on any of the 7 rows. No other coordinate is blanked at 0: a stored 0 in the entity or user "
                 "defined pair is reported as stored. Display Subtitle and Entity Subtitle were identical on all 7 rows, as "
                 "were Entity Name and Place Name. A row is a "
                 "location the app listed as recent for delivery; it does not show that the device was "
                 "there. Entity Type, Location Type and Order Location are reported as stored: on the tested "
                 "device Entity Type held subzone, Location Type one value and Order Location 1 on all 7 "
                 "rows, and City held one value on all 7 rows. Place Cell ID is an S2 cell id (see Zomato Home Feed Cells). The "
                 "object's location token is not reported. A Bundle that does not parse is logged and its "
                 "row keeps the Timestamp, Entity ID and Entity Type (from the EntityType column) columns. "
                 "1 of the 7 rows was only in the -wal. "
                 "Other Zomato stores not parsed by this module: active_table_booking, draft_db and "
                 "mqttAndroidService.db (empty on the tested device), "
                 "loaderMessages.db and VernacStringsDb (loading-screen text), jumbo, the Google "
                 "transport and measurement databases and the Facebook, AppsFlyer and Firebase preference "
                 "files (analytics and advertising SDK stores), exoplayer_internal.db and files/toro_cache "
                 "(video cache indexes), the AWS remote configuration cache and the frc_* files. "
                 "Stores of other formats on the tested device, none parsed here: the WebView's LevelDB stores "
                 "under app_webview (IndexedDB, Local Storage, Session Storage, Service Worker), where a search "
                 "of the decoded records for the device's order ids, restaurant and dish names found none; the "
                 "WebView HTTP cache, where 4 entries were zpay.zomato.com payment response pages naming 2 order "
                 "ids that Zomato Order Banners also holds; the protobuf and DataStore files (a WebView font "
                 "table, Google phenotype flags and Firebase session data); the other JSON files (animations, the "
                 "Firebase installation and Crashlytics settings); the image and video caches; and "
                 "files/AFRequestCache (AppsFlyer requests, whose bodies were not readable). No MMKV store was "
                 "present. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "7 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/ZLocationDB*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
    "get_zomato_wifi_locations": {
        "name": "Zomato Wi-Fi Locations",
        "description": "Parses the Wi-Fi network names Zomato stores with a location in SSIDLOCATIONDB "
                       "(SSIDLocationTable): the SSID, the coordinates and the last-used time stored with "
                       "it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per SSIDLocationTable row. SSID is as stored, quotation marks included. Latitude, "
                 "Longitude and Last Used are the latitude, longitude and last_used_at (epoch milliseconds) "
                 "of the row's ZomatoLocation JSON. The table pairs a network name with a location the app "
                 "used; how the app chose that location, and whether the device was connected to the "
                 "network at Last Used, are not documented. On the tested device the table existed only in "
                 "the -wal. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "5 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/SSIDLOCATIONDB*',),
        "output_types": "all",
        "artifact_icon": "wifi",
    },
    "get_zomato_saved_addresses": {
        "name": "Zomato Saved Addresses",
        "description": "Parses the addresses Zomato caches in its preferences (CACHED_USER_ADDRESSES in "
                       "application_settings.xml): alias, address text, coordinates, subzone names, pincode "
                       "and delivery instructions.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per entry of the CACHED_USER_ADDRESSES JSON list. No time is stored with an "
                 "address. Alias is the name the address is saved under; Alias and Display Title were identical on all "
                 "10 rows of the tested device. Distance Text is distance_text as "
                 "stored; what it is measured from is not stored. Order Location, Selected and Pinned are "
                 "reported as stored. On the tested device Order Location held 1, Selected false, Pinned "
                 "false and Entity Type one value on all 10 rows, and Pincode and Instructions held no "
                 "value. The delivery charge and minimum order fields of each entry are not reported. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The "
                 "test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "10 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/shared_prefs/application_settings.xml',),
        "output_types": ["html", "tsv", "lava", "kml"],
        "artifact_icon": "home",
    },
    "get_zomato_home_feed_cells": {
        "name": "Zomato Home Feed Cells",
        "description": "Parses the map cells Zomato has cached a home feed for in HomeDataDb (HomeDataTable): "
                       "the time each cell's feed was updated, the cell id, and the centre of that cell.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per HomeDataTable row. Updated is updatedAt, epoch milliseconds. Cell ID is the "
                 "cellId as stored. Latitude and Longitude are derived, not stored: the id is read as an S2 "
                 "cell id (Google's S2 geometry, quadratic projection) and the centre of the cell is "
                 "reported, with the cell's level beside it. That reading was checked on the tested device "
                 "against data, not vendor documentation: the 7 recent locations (Zomato Recent Locations) "
                 "each store a placeCellId of the same form beside their own coordinates, every one decoded "
                 "to a level 15 cell, and each centre was 111 to 391 metres from the stored coordinates; "
                 "all 30 HomeDataTable ids also decoded to level 15, and Cell Level held 15 on all 30 rows. "
                 "A level 15 cell is roughly 300 metres across, so the point shown is the middle of an area, "
                 "not a position, and a row shows that the app cached a home feed for that area at that "
                 "time, not where the device was. An id whose bits are not a well-formed S2 cell id leaves the coordinates blank; any "
                 "well-formed id decodes (a negative id is read as its unsigned 64-bit value), so Cell "
                 "Level is shown for a value at another level to stand out. "
                 "The cached feed itself (homeData, server-supplied page content) is not reported; Feed "
                 "Size is its length in characters. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "30 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/HomeDataDb*',),
        "output_types": "all",
        "artifact_icon": "map",
    },
    "get_zomato_active_order": {
        "name": "Zomato Active Order",
        "description": "Parses the orders in Zomato's active_order database (ACTIVE_ORDER), including orders "
                       "only other states of its write-ahead log hold: the stored time, title, order id, items "
                       "and the text of the stored order card.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per order version. Timestamp is the Timestamp column, epoch milliseconds; what "
                 "event it times is not documented. Card Text lists, in stored order, every text value of "
                 "the snippets in the row's Data JSON (offline_items), each prefixed by its snippet type; "
                 "the types are numbered layout types such as crystal_snippet_type_6, not named fields, so which line is the restaurant, the "
                 "address or the status is not labelled by the data and is left to the reader. Items repeats "
                 "the other texts of the snippet that holds the title Items in your order, without their "
                 "colour markup; it is blank when the card has no such title, as in another app language. "
                 "Card Text is empty on a version whose Data holds no card: on the tested device 3 Earlier versions, each "
                 "the first state that held its order. Rows are removed from this table, so it is not an order history. "
                 "Record Origin: Live rows are a normal read of the table with the log applied. Recovered and "
                 "Earlier version rows are read by scripts/sqlite_wal.py from the other states of the "
                 "database and its -wal: each committed state of the log, the previous log generation's "
                 "left-over frames and frames after the last commit, where that reader's checks pass. A "
                 "Recovered row is an OrderId the current table does not hold, with the values of the newest state "
                 "holding it; an Earlier version row holds other values of a Live or Recovered row. Versions "
                 "whose reported columns are the same are given once. Why a row is no longer in the table is "
                 "not established. Recovery Location names the first and last state the version was read in. "
                 "On the tested device 1 order was Live and 3 were Recovered, with 9 Earlier versions; only 2 of the "
                 "9 commits left by the previous log generation passed the reader's checks, so older orders may "
                 "remain in the log unreported. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "13 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/active_order*',),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
    },
    "get_zomato_account": {
        "name": "Zomato Account",
        "description": "Parses the account and state values Zomato keeps in its preferences "
                       "(application_settings.xml): user id, username, phone number, email, chat user, the "
                       "stored position and the stored app start, order and chat session times.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per preferences file; each column is one key of the file, reported as stored. "
                 "Last App Start, Latest Order Time, Chat Last Session and Stored Timestamp are "
                 "last_app_start_time, latest_order_time_stamp, chat_last_session_timestamp and timestamp, "
                 "epoch milliseconds. Latitude, Longitude, Accuracy and Altitude are lat1, lon1, accuracy "
                 "and altitude1; the file does not say that timestamp is the time of that position, so the "
                 "two are not joined and no KML is written. Last Fetched Cell ID is LAST_FETCHED_CELL_ID as stored, an S2 cell id "
                 "of the kind Zomato Home Feed Cells decodes. The access, refresh, chat and FCM tokens in "
                 "the file are not reported. On the tested device Email held no value. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "1 row; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/shared_prefs/application_settings.xml',),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "get_zomato_chat_media": {
        "name": "Zomato Temp Chat Media",
        "description": "Lists the media files in Zomato's temporary chat media folder "
                       "(files/temp_chat_media) and shows each file.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per .jpg, .jpeg, .png, .webp or .mp4 file in files/temp_chat_media. Zomato Chat "
                 "Messages gives the message that names a file, where one is stored; on the tested device it "
                 "did for both. No time is reported; the file's modification time is not read. On "
                 "the tested device the folder held 2 JPEG files. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "2 rows; no sample data is recorded for it.",
        "paths": (
            '*/com.application.zomato/files/temp_chat_media/*.jp*g',
            '*/com.application.zomato/files/temp_chat_media/*.png',
            '*/com.application.zomato/files/temp_chat_media/*.webp',
            '*/com.application.zomato/files/temp_chat_media/*.mp4',
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "photo",
    },
    "get_zomato_saved_carts": {
        "name": "Zomato Saved Carts",
        "description": "Parses the carts Zomato saves per restaurant in SavedCartDB (SAVEDCART), including carts "
                       "only other states of its write-ahead log hold: the saved time, restaurant, items, "
                       "total and the user address stored with the cart.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per cart version. Timestamp is the TimeStamp column, epoch milliseconds. Items lists the "
                 "dishes of the order JSON as quantity x item_name (total_cost), with the item's comment when "
                 "one is stored and its choose_text, the chosen options, in square brackets. Cart Total is cart_total as "
                 "stored, not an amount paid. A cart is not an order: nothing in the "
                 "row says whether it was placed, and Order ID held no value on any row of the tested device. "
                 "User Address Title, User Address Alias, User Address, User Address Latitude and User Address "
                 "Longitude are display_title, alias, address, address_latitude and address_longitude of the "
                 "userAddress JSON stored with the cart. They do not show where the device was. On the tested "
                 "device 1 of the 4 carts held an address, on its newest version only, at the coordinates of one "
                 "entry of Zomato Saved Addresses. Restaurant Address is resAddress as stored and held no value "
                 "on any row. "
                 "Record Origin: Live rows are a normal read of the table with the log applied. Recovered and "
                 "Earlier version rows are read by scripts/sqlite_wal.py from the other states of the "
                 "database and its -wal: each committed state of the log, the previous log generation's "
                 "left-over frames and frames after the last commit, where that reader's checks pass. A "
                 "Recovered row is a restaurant id and cart id pair the current table does not hold, with the values of the newest state "
                 "holding it; an Earlier version row holds other values of a Live or Recovered row. Versions "
                 "whose reported columns are the same are given once. Why a row is no longer in the table is "
                 "not established. Recovery Location names the first and last state the version was read in. "
                 "On the tested device the current table was empty, so every row came from the log: 4 carts "
                 "Recovered and 8 Earlier versions, which differed in Timestamp. Order Type held one value, "
                 "Pickup held 0 and Recovery Method held one value on all 12 rows. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "12 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/SavedCartDB*',),
        "output_types": "standard",
        "artifact_icon": "shopping-cart",
    },
    "get_zomato_chat_messages": {
        "name": "Zomato Chat Messages",
        "description": "Parses the chat messages in messages.db (failed_message_entity), including messages only "
                       "other states of its write-ahead log hold: the time, conversation, user, text and "
                       "attached picture.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per message version. Timestamp is the timestamp column, epoch milliseconds. Text and the "
                 "media columns come from the message JSON. The table's name says failed messages; whether a "
                 "message was sent or delivered is not established. Messages received from the other side "
                 "were not in this table on the tested device: User ID, as stored, was the account's own id "
                 "(Zomato Account) on every row. Media shows the file in files/temp_chat_media with the name "
                 "in mediaUri, when that file is present in the same app folder. Original File is the name in "
                 "metadata image_path. "
                 "Record Origin: Live rows are a normal read of the table with the log applied. Recovered and "
                 "Earlier version rows are read by scripts/sqlite_wal.py from the other states of the "
                 "database and its -wal: each committed state of the log, the previous log generation's "
                 "left-over frames and frames after the last commit, where that reader's checks pass. A "
                 "Recovered row is a messageId the current table does not hold, with the values of the newest state "
                 "holding it; an Earlier version row holds other values of a Live or Recovered row. Versions "
                 "whose reported columns are the same are given once. Why a row is no longer in the table is "
                 "not established. Recovery Location names the first and last state the version was read in. "
                 "On the tested device the current table was empty: Record Origin held Recovered on all 3 rows, "
                 "Conversation ID and Recovery Method each held one value on all 3 rows, and Reply Message "
                 "held no value. That log also held 89 frames of its previous generation, none of whose 45 "
                 "commits passed the reader's checks, so further messages may remain there unreported. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "3 rows; no sample data is recorded for it.",
        "paths": (
            '*/com.application.zomato/databases/messages.db*',
            '*/com.application.zomato/files/temp_chat_media/*',
        ),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    },
    "get_zomato_rider_messages": {
        "name": "Zomato Rider Messages",
        "description": "Parses the customer and rider chat texts Zomato keeps in its preferences "
                       "(support_notify-messaging keys of application_settings.xml): the order id and the "
                       "text.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per text of each support_notify-messaging.-.customerRider key, whose value is a JSON list. "
                 "Order ID is the first number in the key: on the tested device it was an order id in "
                 "aerobar_db (Zomato Order Banners) on all 6 rows. Second Key ID is the other number in the "
                 "key, whose meaning is not documented. No time and no sender is stored; the wording of the "
                 "texts is the only sign of who wrote them. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "6 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/shared_prefs/application_settings.xml',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "message",
    },
    "get_zomato_order_banners": {
        "name": "Zomato Order Banners",
        "description": "Parses the in-app banner records in aerobar_db (table_aerobar_cooldown), including "
                       "versions only other states of its write-ahead log hold: the banner id, the order id it "
                       "starts with and the impression and tap times stored with it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per banner version. The table calls its rows aerobars; they are called banners here because "
                 "each stores impression and tap counts and times. Impression Time and Tap Time are imp_timestamp and tap_timestamp, epoch "
                 "seconds, and Latest Time is the later of the two. They time the banner, not the order. The "
                 "contributor paired the 57 order ids of the tested device by time with the 57 orders in the "
                 "app's own order history, a rejected order included: the earliest stored banner was within 2 "
                 "minutes of the order for 40, within an hour for 56 and about 13 hours later for 1. The "
                 "history screens showed no order id, so the pairing rests on time alone. Order ID is the leading 10 digits of the Banner ID, "
                 "blank for an id of another form (SAVED_CART on 6 rows of the tested device); that reading rests on the ids matching those in Zomato "
                 "Active Order on the tested device, not on documentation. The rest of the Banner ID, such as "
                 "delivered or rating, is the app's own wording and does not by itself show an order's status. "
                 "Record Origin: Live rows are a normal read of the table with the log applied. Recovered and "
                 "Earlier version rows are read by scripts/sqlite_wal.py from the other states of the "
                 "database and its -wal: each committed state of the log, the previous log generation's "
                 "left-over frames and frames after the last commit, where that reader's checks pass. A "
                 "Recovered row is an aerobar_id the current table does not hold, with the values of the newest state "
                 "holding it; an Earlier version row holds other values of a Live or Recovered row. Versions "
                 "whose reported columns are the same are given once. Why a row is no longer in the table is "
                 "not established. Recovery Location names the first and last state the version was read in. "
                 "On the tested device the 168 Live rows named 57 order ids and each held either an "
                 "impression or a tap time, not both. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "192 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/aerobar_db*',),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "get_zomato_app_events": {
        "name": "Zomato App Events",
        "description": "Parses the named app events in Zomato's CleverTap analytics database (clevertap, "
                       "events table): the time, event, coordinates, place, restaurant, item and cart amounts "
                       "stored with each.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per events row with an evtName; the push registration, page and ping rows, which have none, "
                 "are not reported. Timestamp is created_at, epoch milliseconds. The table is not a history: on the "
                 "tested device its 118 rows spanned 11 days, while Zomato App Event Totals went back 188 days and "
                 "counted 220 for App_Opened, which had 9 rows here. Latitude and "
                 "Longitude are the event's Latitude and Longitude or, where it has none, its Current_Latitude "
                 "and Current_Longitude; Coordinate Keys says which. They are not shown to be the device's "
                 "position at Timestamp: on the tested device the same position was repeated by later events, "
                 "and one Current pair was that of a place in Zomato Recent Locations. Place Name is the "
                 "event's Place_Name, filled on the 98 rows with a Current pair. Net Payable and Final Bill are "
                 "net_payable_amount and final_bill_amount; only the 5 O2CartPageLoadedCleverTap rows carried them, "
                 "so they are amounts of a cart and are not shown to be amounts paid. An event name is the app's own "
                 "wording: a row such as Notification_Delivered does not by itself show that the user opened the "
                 "app. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "118 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/clevertap*',),
        "output_types": "all",
        "artifact_icon": "activity",
    },
    "get_zomato_app_event_totals": {
        "name": "Zomato App Event Totals",
        "description": "Parses the per-event totals in Zomato's CleverTap analytics database (clevertap, "
                       "userEventLogs table): the first time, last time and count of each event name.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per userEventLogs row. First Time and Last Time are firstTs and lastTs, epoch milliseconds, "
                 "and Count is count. Not every name is an action: Phone and City_ID are among them, beside names "
                 "such as App_Opened. The totals are those of the analytics library on "
                 "this installation; they are not shown to cover earlier installations. Android User is read from the "
                 "path of the file the row came from: data/data is user 0 and data/user/<n> is user <n>. Android User "
                 "held no value on any row of the tested device, whose extraction did not keep that part of the path. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.application.zomato version code 1710019510), where this artifact gave "
                 "31 rows; no sample data is recorded for it.",
        "paths": ('*/com.application.zomato/databases/clevertap*',),
        "output_types": "standard",
        "artifact_icon": "list",
    },
}

import datetime
import json
import math
import os
import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.android_memory import java_serial
from scripts.artifacts.storagePathViews import store_user, unique_files
from scripts.ilapfuncs import (artifact_processor, check_in_media, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc, null_absent_columns)
from scripts.sqlite_wal import KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED, rows_not_in_current


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


def _files(context, name):
    """The kept storage view of every found file named ``name`` (sidecars left out)."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) == name]


def _utc(value, unit=1000):
    """A UTC datetime from an epoch value in milliseconds (or seconds with unit=1), or ''."""
    if isinstance(value, str) and value.strip().isdecimal():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(value / unit, datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _json(text):
    """The JSON value stored in ``text``, or None when it is empty or not JSON."""
    if not text or not isinstance(text, str):
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def _value(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return value


def _number(value):
    """A float from a stored coordinate, or None for nothing or a value that is not a number."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def _coordinate(value):
    """A coordinate for a report cell, as stored: '' when there is no usable number."""
    number = _number(value)
    return '' if number is None else number


def _placeholder_pair(latitude, longitude):
    """(latitude, longitude) for report cells, both '' when the stored pair is the 0, 0 placeholder."""
    lat, lon = _number(latitude), _number(longitude)
    if lat == 0 and lon == 0:
        return '', ''
    return ('' if lat is None else lat), ('' if lon is None else lon)


_WAL_KINDS = (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED)


def _recovery_location(name, committed, earlier):
    """(method, location) of a row read in the committed states and previous-generation commits
    ``committed`` and ``earlier`` span, as paytm.py words them."""
    parts = []
    if committed:
        first, last = committed
        if last == 0:
            parts.append(f'{name} without its log, state 0')
        elif first == 0:
            parts.append(f'{name} and {name}-wal, committed states 0 to {last}')
        else:
            states = f'state {first}' if first == last else f'states {first} to {last}'
            parts.append(f'{name}-wal, committed {states}')
    if earlier:
        first, last = earlier
        commits = f'commit {first}' if first == last else f'commits {first} to {last}'
        parts.append(f'{name}-wal, previous log generation, left-over {commits}')
    if not parts:
        return 'WAL uncommitted frames', f'{name}-wal, frames after the last commit'
    return 'WAL committed states', '; '.join(parts)


def _span(first, second):
    """The (first, last) range covering two ranges, either of which may be None."""
    spans = [span for span in (first, second) if span]
    return (min(span[0] for span in spans), max(span[1] for span in spans)) if spans else None


def _versions(db_path, query, key_of, build):
    """([(reported row, origin, method, location)], log used) for the rows of ``query`` in the current state
    and in the other states of ``db_path`` and its -wal.

    ``build`` turns a stored row into its reported columns and ``key_of`` gives its id. Versions that
    report the same columns are one row. The newest version of an id the current table does not hold is
    Recovered; every other one is an Earlier version.
    """
    query = null_absent_columns(db_path, query)
    current = [tuple(row) for row in get_sqlite_db_records(db_path, query)]
    live = [build(row) for row in current]
    rows = [(row, 'Live', '', '') for row in live]
    try:
        _columns, found, wal = rows_not_in_current(db_path, query, include=_WAL_KINDS)
    except (sqlite3.Error, OSError) as error:
        logfunc(f'Zomato: write-ahead log not read for {db_path}: {error}')
        return rows, False
    if wal.log:
        logfunc(f'Zomato: {wal.summary()}, {len(found)} rows not in the current state')
    versions = {}
    for item in found:
        row = build(item.values)
        if row in live:
            continue
        committed = (item.first_state, item.last_state) if item.first_state is not None else None
        _key, seen, earlier = versions.get(row, (None, None, None))
        versions[row] = (key_of(item.values), _span(seen, committed), _span(earlier, item.earlier_generation))

    def rank(version):
        _key, committed, earlier = version
        return (2, committed[1]) if committed else (1, earlier[1]) if earlier else (0, 0)

    newest = {}
    for row, version in versions.items():
        if version[0] not in newest or rank(version) >= rank(versions[newest[version[0]]]):
            newest[version[0]] = row
    live_keys = {key_of(row) for row in current}
    name = os.path.basename(db_path)
    for row, (key, committed, earlier) in versions.items():
        origin = 'Recovered' if key not in live_keys and newest[key] == row else 'Earlier version'
        rows.append((row, origin, *_recovery_location(name, committed, earlier)))
    return rows, bool(versions)


def _collect_versions(context, name, table, query, key_of, build):
    """([(data row, database path)], sources) of ``table`` in every database called ``name``, log states
    included. A data row ends with its recovery columns and Android user."""
    data_list = []
    sources = []
    for db_path in _files(context, name):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, table):
            logfunc(f'Zomato: no {table} in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        rows, log_used = _versions(db_path, query, key_of, build)
        if log_used:
            sources.append(db_path + '-wal')
        user = store_user(source)
        data_list.extend(((*row, *recovery, user), source) for row, *recovery in rows)
    data_list.sort(key=lambda item: str(item[0][0]))
    return data_list, '\n'.join(sources)


# Hilbert curve tables of the S2 cell id: for each orientation, the (i, j) quadrant of each position,
# and the change of orientation each position makes (S2 geometry, s2coords: kPosToIJ, kPosToOrientation).
_S2_POS_TO_IJ = ((0, 1, 3, 2), (0, 2, 3, 1), (3, 2, 0, 1), (3, 1, 0, 2))
_S2_POS_TO_ORIENTATION = (1, 0, 0, 3)


def s2_cell_centre(cell_id):
    """(latitude, longitude, level) of the centre of an S2 cell id, or None when it is not one.

    An S2 cell id is 3 face bits, then two bits per level along a Hilbert curve, then a 1 bit and
    zeros. The centre is taken through S2's quadratic projection.
    """
    if isinstance(cell_id, str) and cell_id.strip().isdecimal():
        cell_id = int(cell_id)
    if isinstance(cell_id, bool) or not isinstance(cell_id, int):
        return None
    if -(1 << 63) <= cell_id < 0:
        cell_id += 1 << 64  # stored as a signed 64-bit integer
    if cell_id <= 0 or cell_id >= 1 << 64:
        return None
    face = cell_id >> 61
    trailing = (cell_id & -cell_id).bit_length() - 1
    if face > 5 or trailing % 2 or trailing > 60:
        return None
    level = 30 - trailing // 2
    i = j = 0
    orientation = face & 1
    for step in range(level):
        digit = (cell_id >> (59 - 2 * step)) & 3
        quadrant = _S2_POS_TO_IJ[orientation][digit]
        i = (i << 1) | (quadrant >> 1)
        j = (j << 1) | (quadrant & 1)
        orientation ^= _S2_POS_TO_ORIENTATION[digit]
    half = 0.5 / (1 << level)
    s, t = i / (1 << level) + half, j / (1 << level) + half

    def to_uv(x):
        return (4 * x * x - 1) / 3 if x >= 0.5 else (1 - 4 * (1 - x) * (1 - x)) / 3

    u, v = to_uv(s), to_uv(t)
    x, y, z = ((1, u, v), (-u, 1, v), (-u, -v, 1), (-1, -v, -u), (v, -1, -u), (v, u, -1))[face]
    return math.degrees(math.atan2(z, math.hypot(x, y))), math.degrees(math.atan2(y, x)), level


def _java(value):
    """A plain value from a parsed Java field: the value of a boxed number, text from bytes."""
    if isinstance(value, dict):
        return _java(value.get('value'))
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return value


def _field(obj, *names):
    """The plain value at a path of field names inside a parsed Java object, or None."""
    for name in names[:-1]:
        obj = obj.get(name) if isinstance(obj, dict) else None
    return _java(obj.get(names[-1])) if isinstance(obj, dict) else None


@artifact_processor
def get_zomato_recent_locations(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'ZLocationDB'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'Z_RECENT_LOCATIONS'):
            logfunc(f'Zomato: no Z_RECENT_LOCATIONS in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for when, entity_id, row_type, bundle, row_id in _records(db_path, '''
                SELECT Timestamp, EntityId, EntityType, Bundle, id FROM Z_RECENT_LOCATIONS ORDER BY Timestamp'''):
            location = None
            if isinstance(bundle, bytes) and bundle:
                try:
                    location = java_serial.loads(bundle)[0]
                except (java_serial.Error, IndexError) as error:
                    logfunc(f'Zomato: Bundle of recent location {row_id} in {source} did not parse: {error}')

            def get(*names, location=location):
                return _value(_field(location, *names))

            data_list.append((
                _utc(when, 1), get('displayTitle'), get('displaySubtitle'), get('entityTitle'),
                get('entitySubtitle'), get('entityName'), _coordinate(_field(location, 'entityLatitude')),
                _coordinate(_field(location, 'entityLongitude')),
                _coordinate(_field(location, 'userDefinedLatitude')),
                _coordinate(_field(location, 'userDefinedLongitude')),
                *_placeholder_pair(_field(location, 'locationLatitude'),
                                   _field(location, 'locationLongitude')),
                get('entityType') or _value(row_type), get('locationType'), get('isOrderLocation'),
                get('addressId'), get('city', 'name'), get('place', 'placeName'), get('place', 'placeType'),
                get('place', 'placeId'), get('place', 'placeCellId'), _value(entity_id), store_user(source),
            ))

    data_headers = (
        ('Timestamp', 'datetime'), 'Display Title', 'Display Subtitle', 'Entity Title', 'Entity Subtitle',
        'Entity Name', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        ('User Defined Latitude', 'latitude'), ('User Defined Longitude', 'longitude'),
        ('Location Latitude', 'latitude'), ('Location Longitude', 'longitude'),
        'Entity Type (as stored)', 'Location Type (as stored)', 'Order Location (as stored)',
        'Address ID', 'City', 'Place Name', 'Place Type', 'Place ID', 'Place Cell ID', 'Entity ID',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_wifi_locations(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'SSIDLOCATIONDB'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'SSIDLocationTable'):
            logfunc(f'Zomato: no SSIDLocationTable in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for ssid, text in _records(db_path, 'SELECT ssid, ZomatoLocation FROM SSIDLocationTable'):
            place = _json(text)
            place = place if isinstance(place, dict) else {}
            data_list.append((
                _utc(place.get('last_used_at')), _value(ssid), _coordinate(place.get('latitude')),
                _coordinate(place.get('longitude')), store_user(source),
            ))
    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Last Used', 'datetime'), 'SSID (as stored)', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


def _preferences(path):
    """{name: text value} of a shared preferences XML file, or None when it does not parse."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        logfunc(f'Zomato: could not read {path}: {error}')
        return None
    values = {}
    for element in root:
        name = element.get('name')
        if name is not None:
            values[name] = element.get('value') if element.get('value') is not None else (element.text or '')
    return values


@artifact_processor
def get_zomato_saved_addresses(context):
    data_list = []
    sources = []
    for path in _files(context, 'application_settings.xml'):
        sources.append(path)
        values = _preferences(path)
        addresses = _json((values or {}).get('CACHED_USER_ADDRESSES'))
        if not isinstance(addresses, list):
            continue
        user = store_user(context.get_relative_path(path))
        for entry in addresses:
            if not isinstance(entry, dict):
                continue
            data_list.append((
                _value(entry.get('alias')), _value(entry.get('address')), _value(entry.get('display_title')),
                _value(entry.get('display_subtitle')), _coordinate(entry.get('address_latitude')),
                _coordinate(entry.get('address_longitude')), _value(entry.get('delivery_subzone_name')),
                _value(entry.get('subzone_name')), _value(entry.get('pincode')),
                _value(entry.get('instructions')), _value(entry.get('distance_text')),
                _value(entry.get('is_order_location')), _value(entry.get('isSelected')),
                _value(entry.get('is_pinned')), _value(entry.get('id')), _value(entry.get('entity_id')),
                _value(entry.get('entity_type')), user,
            ))

    data_headers = (
        'Alias', 'Address', 'Display Title', 'Display Subtitle', ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), 'Delivery Subzone', 'Subzone', 'Pincode', 'Instructions',
        'Distance Text (as stored)', 'Order Location (as stored)', 'Selected (as stored)',
        'Pinned (as stored)', 'Address ID', 'Entity ID', 'Entity Type (as stored)', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_home_feed_cells(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'HomeDataDb'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'HomeDataTable'):
            logfunc(f'Zomato: no HomeDataTable in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for updated, cell_id, size in _records(db_path, '''
                SELECT updatedAt, cellId, length(homeData) FROM HomeDataTable ORDER BY updatedAt'''):
            centre = s2_cell_centre(cell_id)
            if centre is None:
                logfunc(f'Zomato: cellId {cell_id} in {source} is not an S2 cell id')
            latitude, longitude, level = centre if centre else ('', '', '')
            data_list.append((_utc(updated), _value(cell_id), latitude, longitude, level, _value(size),
                              store_user(source)))

    data_headers = (
        ('Updated', 'datetime'), 'Cell ID', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Cell Level', ('Feed Size', 'number'), 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


def _texts(node, found):
    """Append every value stored under a key named text inside ``node``, in stored order."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == 'text' and isinstance(value, str):
                if value:
                    found.append(value)
            else:
                _texts(value, found)
    elif isinstance(node, list):
        for value in node:
            _texts(value, found)


_ITEMS_TITLE = 'Items in your order'
_TEXT_MARKUP = re.compile(r'\{[a-z0-9._]+\|([^{}]*)\}')


def _order_row(values):
    when, title, order_id, data, image = values
    card = _json(data)
    card = card if isinstance(card, dict) else {}
    lines = []
    ordered = []
    items = card.get('offline_items')
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        found = []
        _texts(item.get('data'), found)
        if _ITEMS_TITLE in found:
            ordered.extend(_TEXT_MARKUP.sub(r'\1', text).replace('**', '') for text in found if text != _ITEMS_TITLE)
        if found:
            kind = item.get('type')
            lines.append(f"{_value(kind)}: {' | '.join(found)}" if kind else ' | '.join(found))
    return (_utc(when), _value(title), _value(order_id), '\n'.join(ordered), '\n'.join(lines), _value(card.get('crystal_type')),
            _value(image))


@artifact_processor
def get_zomato_active_order(context):
    rows, sources = _collect_versions(
        context, 'active_order', 'ACTIVE_ORDER',
        'SELECT Timestamp, Title, OrderId, Data, ImageURL FROM ACTIVE_ORDER',
        lambda values: values[2], _order_row)
    data_list = [row for row, _source in rows]

    data_headers = (
        ('Timestamp', 'datetime'), 'Title', 'Order ID', 'Items', 'Card Text', 'Crystal Type (as stored)',
        'Image URL',
        'Record Origin', 'Recovery Method', 'Recovery Location', 'Android User',
    )
    return data_headers, data_list, sources


@artifact_processor
def get_zomato_account(context):
    data_list = []
    sources = []
    for path in _files(context, 'application_settings.xml'):
        sources.append(path)
        values = _preferences(path)
        if values is None:
            continue

        def get(key, values=values):
            return _value(values.get(key))

        data_list.append((
            _utc(values.get('last_app_start_time')), _utc(values.get('latest_order_time_stamp')),
            _utc(values.get('chat_last_session_timestamp')), _utc(values.get('timestamp')), get('uid'),
            get('username'), get('phone_number'), get('app_start_countryISDCode'), get('email'),
            get('chat_sdk_user_id'), get('chat_sdk_user_name'), _coordinate(values.get('lat1')),
            _coordinate(values.get('lon1')), get('accuracy'), get('altitude1'), get('LAST_FETCHED_CELL_ID'),
            get('app_runs'), get('get_app_launch_count'), get('cart_items_count'),
            get('cached_zomato_city_id'), get('ad_id'), get('version'), store_user(context.get_relative_path(path)),
        ))

    data_headers = (
        ('Last App Start', 'datetime'), ('Latest Order Time', 'datetime'), ('Chat Last Session', 'datetime'),
        ('Stored Timestamp', 'datetime'), 'User ID', 'Username', 'Phone Number', 'ISD Code', 'Email',
        'Chat User ID', 'Chat User Name', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Accuracy',
        'Altitude', 'Last Fetched Cell ID', 'App Runs', 'App Launch Count', 'Cart Items Count', 'City ID',
        'Advertising ID', 'Version (as stored)', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_chat_media(context):
    data_list = []
    sources = []
    for path in unique_files(context):
        sources.append(path)
        path = str(path)
        name = os.path.basename(path)
        media = check_in_media(path, name=name)
        if media is None:
            logfunc(f'Zomato: could not check in {name}')
        data_list.append((name, media, store_user(context.get_relative_path(path))))

    data_headers = ('File Name', ('Media', 'media'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _cart_row(values):
    when, restaurant, res_id, order, total, order_type, pickup, order_id, cart_id, address, res_address = values
    order = _json(order)
    dishes = order.get('dishes') if isinstance(order, dict) else None
    items = []
    for dish in dishes if isinstance(dishes, list) else []:
        if isinstance(dish, dict):
            comment = dish.get('comment')
            choices = '; '.join(str(dish.get('choose_text') or '').splitlines())
            items.append(f"{_value(dish.get('quantity'))} x {_value(dish.get('item_name'))} "
                         f"({_value(dish.get('total_cost'))})" + (f' - {comment}' if comment else '')
                         + (f' [{choices}]' if choices else ''))
    kind = _json(order_type)
    place = _json(address)
    place = place if isinstance(place, dict) else {}
    return (_utc(when), _value(restaurant), _value(res_id), '\n'.join(items), _value(total),
            kind if isinstance(kind, str) else _value(order_type), _value(pickup), _value(order_id),
            _value(cart_id), _value(place.get('display_title')), _value(place.get('alias')),
            _value(place.get('address')), _coordinate(place.get('address_latitude')),
            _coordinate(place.get('address_longitude')), _value(res_address))


@artifact_processor
def get_zomato_saved_carts(context):
    rows, sources = _collect_versions(
        context, 'SavedCartDB', 'SAVEDCART',
        'SELECT TimeStamp, resName, resId, "order", cart_total, orderType, isPickup, order_id, cart_id, '
        'userAddress, resAddress FROM SAVEDCART', lambda values: (values[2], values[8]), _cart_row)
    data_list = [row for row, _source in rows]

    data_headers = (
        ('Timestamp', 'datetime'), 'Restaurant', 'Restaurant ID', 'Items', 'Cart Total',
        'Order Type (as stored)', 'Pickup (as stored)', 'Order ID', 'Cart ID', 'User Address Title',
        'User Address Alias', 'User Address', ('User Address Latitude', 'latitude'),
        ('User Address Longitude', 'longitude'), 'Restaurant Address (as stored)', 'Record Origin',
        'Recovery Method', 'Recovery Location', 'Android User',
    )
    return data_headers, data_list, sources


def _file_name(uri):
    return uri.rsplit('/', 1)[-1] if isinstance(uri, str) else ''


def _message_row(values):
    when, conversation, user_id, kind, message, reply, message_id = values
    content = _json(message)
    content = content if isinstance(content, dict) else {}
    metadata = content.get('metadata')
    metadata = metadata if isinstance(metadata, dict) else {}
    return (_utc(when), _value(conversation), _value(user_id), _value(kind),
            _value(content.get('text')) or _value(content.get('caption')), _file_name(content.get('mediaUri')),
            _file_name(metadata.get('image_path')), _value(metadata.get('source')), _value(reply),
            _value(message_id))


@artifact_processor
def get_zomato_chat_messages(context):
    rows, sources = _collect_versions(
        context, 'messages.db', 'failed_message_entity',
        'SELECT timestamp, conversationId, userId, message_type, message, replyMessage, messageId '
        'FROM failed_message_entity', lambda values: values[6], _message_row)
    media_files = {context.get_relative_path(str(path)).replace('\\', '/'): str(path)
                   for path in unique_files(context)}
    data_list = []
    for row, source in rows:
        name = row[5]
        app_folder = source.replace('\\', '/').rsplit('/databases/', 1)[0]
        path = media_files.get(f'{app_folder}/files/temp_chat_media/{name}') if name else None
        data_list.append((*row[:6], check_in_media(path, name=name) if path else None, *row[6:]))
        if path and path not in sources.split('\n'):
            sources += '\n' + path

    data_headers = (
        ('Timestamp', 'datetime'), 'Conversation ID', 'User ID', 'Message Type (as stored)', 'Text',
        'Media File', ('Media', 'media'), 'Original File', 'Media Source (as stored)', 'Reply Message',
        'Message ID', 'Record Origin', 'Recovery Method', 'Recovery Location',
        'Android User',
    )
    return data_headers, data_list, sources


_RIDER_KEY = re.compile(r'support_notify-messaging\.-\.customerRider\.-\.([0-9]+)-([0-9]+)-text_message')


@artifact_processor
def get_zomato_rider_messages(context):
    data_list = []
    sources = []
    for path in _files(context, 'application_settings.xml'):
        sources.append(path)
        user = store_user(context.get_relative_path(path))
        for key, value in (_preferences(path) or {}).items():
            match = _RIDER_KEY.fullmatch(key)
            if not match:
                continue
            texts = _json(value)
            for text in texts if isinstance(texts, list) else [value]:
                data_list.append((match.group(1), _value(text), match.group(2), user))
    data_list.sort(key=lambda row: row[0])

    data_headers = ('Order ID', 'Text', 'Second Key ID (as stored)', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _banner_row(values):
    banner_id, shown, tapped, shown_count, tapped_count, session = values
    order = re.match(r'([0-9]{10})_', str(banner_id))
    times = [value for value in (shown, tapped) if isinstance(value, int)]
    return (_utc(max(times, default=0), 1), _utc(shown, 1), _utc(tapped, 1), order.group(1) if order else '',
            _value(banner_id), _value(shown_count), _value(tapped_count), _value(session))


@artifact_processor
def get_zomato_order_banners(context):
    rows, sources = _collect_versions(
        context, 'aerobar_db', 'table_aerobar_cooldown',
        'SELECT aerobar_id, imp_timestamp, tap_timestamp, imp_count, tap_count, session_id '
        'FROM table_aerobar_cooldown', lambda values: values[0], _banner_row)
    data_list = [row for row, _source in rows]

    data_headers = (
        ('Latest Time', 'datetime'), ('Impression Time', 'datetime'), ('Tap Time', 'datetime'), 'Order ID',
        'Banner ID', ('Impression Count', 'number'), ('Tap Count', 'number'), 'Session ID',
        'Record Origin', 'Recovery Method', 'Recovery Location', 'Android User',
    )
    return data_headers, data_list, sources


@artifact_processor
def get_zomato_app_events(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'clevertap'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'events'):
            logfunc(f'Zomato: no events in {db_path}')
            continue
        user = store_user(context.get_relative_path(db_path))
        for created, text in _records(db_path, 'SELECT created_at, data FROM events ORDER BY created_at, _id'):
            event = _json(text)
            if not isinstance(event, dict) or not event.get('evtName'):
                continue
            data = event.get('evtData')
            data = data if isinstance(data, dict) else {}
            latitude = longitude = keys = ''
            for lat_key, lon_key in (('Latitude', 'Longitude'), ('Current_Latitude', 'Current_Longitude')):
                if _number(data.get(lat_key)) is not None and _number(data.get(lon_key)) is not None:
                    latitude, longitude = _number(data[lat_key]), _number(data[lon_key])
                    keys = f'{lat_key}, {lon_key}'
                    break

            def get(key, data=data):
                return _value(data.get(key))

            data_list.append((
                _utc(created), _value(event['evtName']), latitude, longitude, keys, get('Place_Name'),
                get('Restaurant_Name'), get('Restaurant_ID'), get('Item_Name'), get('cart_id'),
                get('net_payable_amount'), get('final_bill_amount'), get('Carrier'), user,
            ))

    data_headers = (
        ('Timestamp', 'datetime'), 'Event', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Coordinate Keys', 'Place Name', 'Restaurant', 'Restaurant ID', 'Item', 'Cart ID',
        ('Net Payable', 'number'), ('Final Bill', 'number'), 'Carrier', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_app_event_totals(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'clevertap'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'userEventLogs'):
            logfunc(f'Zomato: no userEventLogs in {db_path}')
            continue
        user = store_user(context.get_relative_path(db_path))
        for first, last, name, count in _records(db_path, '''
                SELECT firstTs, lastTs, eventName, count FROM userEventLogs ORDER BY firstTs'''):
            data_list.append((_utc(first), _utc(last), _value(name), _value(count), user))

    data_headers = (
        ('First Time', 'datetime'), ('Last Time', 'datetime'), 'Event', ('Count', 'number'), 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
