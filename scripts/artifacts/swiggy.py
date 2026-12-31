"""Parses Swiggy (in.swiggy.android): food orders, order ids, Dineout orders, Instamart carts, chat
channels, recent searches, stored links, saved and recently active addresses, analytics sessions, app
events, push messages, help attachments and the account values in the app's preferences.

The databases are SQLite databases in WAL mode, so the paths take the sidecars and every database is
opened read-only with the log applied; recent searches are also read from the log's other states with
scripts/sqlite_wal.py. Addresses and the account are in shared preferences files. Carts and chat
channels are in the WebView's IndexedDB and Dineout orders in its HTTP cache.
"""

__artifacts_v2__ = {
    "get_swiggy_orders": {
        "name": "Swiggy Orders",
        "description": "Parses the food order records Swiggy stores in temp_storage (TempStorage): order time, restaurant, "
                       "items, total, bill lines, payment method and the delivery name, mobile, address and coordinates.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "TempStorage holds unlabelled values with a time. This artifact reads the values that are order JSON "
                 "(an object with order_id and order_items), one row per distinct value; on the tested device each of "
                 "the 26 orders was stored 3 times with the same content. Ordered is ordered_time_in_seconds, epoch "
                 "seconds, and Stored is ts of the first copy, epoch milliseconds, 22 to 64 seconds later. Each item "
                 "is quantity, name and subtotal, with its variants and add-ons in brackets. Bill Lines are the "
                 "display lines of rendering_details, with a minus sign on those stored as negative. The address "
                 "columns are the order's own delivery_address, and Latitude and Longitude are that address, not the "
                 "device's position, so no map file is written. Address ID is the id of that address in Swiggy Saved "
                 "Addresses. The record is what the app held when the order was placed: Order Status (as stored) held "
                 "processing on all 26 rows and the delivered and cancelled times in the JSON were 0, so a row does "
                 "not show that the order was delivered. The app's own order list, read later on the owner's account, "
                 "showed all 26 with the same minute, restaurant and total, 24 as Delivered and 2 as Refunded. All 26 "
                 "were restaurant orders; Instamart and Dineout orders are in Swiggy Order IDs and Swiggy Dineout "
                 "Orders. How long the app keeps these rows is not documented; the table's rows ran from 2025-10-12 "
                 "to 2026-04-09. The other keys of the order JSON are not reported: on the tested device the other "
                 "amounts, times, codes and ratings of the order were 0, its flags and states held one value on all "
                 "26 rows, and the rest included the payment gateway, a savings message and the item categories. "
                 "Android User is the user whose app data folder holds the store (0 for data/data), and was 0 on "
                 "every row of the tested device. The test fixture is synthetic. The counts in these notes come from "
                 "one private sample, the contributor's own test device (Android 16, in.swiggy.android version code "
                 "1695), where this artifact gave 26 rows; no sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/databases/temp_storage*',),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
    },
    "get_swiggy_order_ids": {
        "name": "Swiggy Order IDs",
        "description": "Lists the Swiggy order ids stored on their own, without an order record: in temp_storage, the "
                       "Instamart tracking screen events, two preferences files and the WebView Local Storage, with the "
                       "order time the id encodes.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per order id and store. It gives a lead to orders for which the app kept no record: In "
                 "Swiggy Orders is no when temp_storage of the same app data folder holds no order JSON with that id. "
                 "Order Time (from ID) is derived: the id's first nine digits plus 1541030400 (2018-11-01 00:00:00 "
                 "UTC), read as epoch seconds. That rule is observed, not documented: on the tested device it "
                 "equalled the stored order time of all 26 rows of Swiggy Orders, matched the booking minute of the "
                 "one cached Dineout order, and for 2 Instamart ids fell 22 and 24 seconds before the two IM Order "
                 "Confirmed times in Swiggy App Event Totals. First Stored and Last Stored are the smallest and "
                 "largest time of the rows that hold the id, blank for the preferences files and Local Storage, where "
                 "no time is read; a Last Stored well after the order suggests the app handled the order again. Found "
                 "In names the store: a 15 digit value in TempStorage, the ov value of swiggylytics-database events "
                 "whose screen (sn) starts with im_track, tooltip_shown_orders in the main preferences, "
                 "currentOrderId in core.plugin.data.storage.xml, or an order-detail link in the WebView Local "
                 "Storage of stores.swiggy.com, whose nr_failed_events value is a queue of analytics events. Local "
                 "Storage is read with ccl_chromium_reader and is skipped, with a line in the run log, when that "
                 "package is not installed. tooltip_shown_orders holds groups of ids; the first of a group is Order "
                 "ID and the rest are IDs Stored With It, whose meaning is not documented. On the tested device 33 "
                 "ids were found, 7 of them with no order record. The app's own order list, read later on the owner's "
                 "account, showed an order at the minute the id gives for 4 of those 7; it did not reach back to 2 "
                 "others, and did not show the seventh. It also listed 2 Instamart orders from the same period whose "
                 "ids were not found on the device, so this is not a complete list. A row shows the id was stored, "
                 "not that the order was completed or who placed it. Android User is the user whose app data folder "
                 "holds the store (0 for data/data), and was 0 on every row of the tested device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, in.swiggy.android version code 1695), where this artifact gave 34 rows; no "
                 "sample data is recorded for it.",
        "paths": (
            '*/in.swiggy.android/databases/temp_storage*',
            '*/in.swiggy.android/databases/swiggylytics-database*',
            '*/in.swiggy.android/shared_prefs/in.swiggy.android_preferences.xml',
            '*/in.swiggy.android/shared_prefs/core.plugin.data.storage.xml',
            '*/in.swiggy.android/app_webview/Default/Local Storage/leveldb/*',
        ),
        "output_types": "standard",
        "artifact_icon": "hash",
    },
    "get_swiggy_dineout_orders": {
        "name": "Swiggy Dineout Orders",
        "description": "Parses the Swiggy Dineout order responses kept in the app's WebView HTTP cache: restaurant, reserved "
                       "and availed times, offer, guests, booking, order and payment status and the restaurant's address and "
                       "coordinates.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per item of each order job in a cached response of "
                 "dinersone-proxy.swiggy.com/api/v1/dash/oms/order/<id>/context/ORDER_JOB, read with "
                 "scripts/vendor/chromiumcacheprobe.py. Reserved For is reservationTimestamp and Availed "
                 "availedTimeStamp, epoch seconds; on the tested device both agreed with the booking and availed "
                 "texts of the same response read as Indian time. Booked On (as stored) is the bookedOnText of the "
                 "response, with no time zone. Response Cached is the response time in the cache entry. Latitude and "
                 "Longitude are the restaurant's stored location; no map file is written, because a time beside it "
                 "would read as a visit. The customer, transaction and cart ids and the offer's terms in the response "
                 "are not reported. An availed time is what the service recorded for the booking; it does not by "
                 "itself show who was at the restaurant. Only responses the WebView still had cached are here, so "
                 "this is not a list of all Dineout orders: the tested device held one, and Swiggy Order IDs names "
                 "another. The fields are read as the response names them and no Dineout API documentation was found. "
                 "Android User is the user whose app data folder holds the store (0 for data/data), and was 0 on "
                 "every row of the tested device. The test fixture is synthetic. The counts in these notes come from "
                 "one private sample, the contributor's own test device (Android 16, in.swiggy.android version code "
                 "1695), where this artifact gave 1 row; no sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/cache/WebView/Default/HTTP Cache/Cache_Data/*_0',),
        "output_types": "standard",
        "artifact_icon": "calendar",
    },
    "get_swiggy_instamart_carts": {
        "name": "Swiggy Instamart Carts",
        "description": "Parses the stored versions of the Instamart cart in the app's WebView IndexedDB: items with quantity "
                       "and price, amount to pay, store locality and the delivery address and coordinates.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "Read from the instacart key of the keyval-store database of stores.swiggy.com with "
                 "ccl_chromium_reader; the artifact is empty, and the run log says so, when that package is not "
                 "installed. LevelDB keeps older versions of a value until it compacts them, so one key gives several "
                 "rows. One row per version that holds items and differs from the version before it in the reported "
                 "columns. Write Order is the LevelDB sequence number: a higher number was written later. No time is "
                 "stored with a version. Each item is quantity, name, pack size and price; To Pay is the stored toPay "
                 "of each delivery option. The address columns are the cart's own delivery address, not the device's "
                 "position. A row shows what the cart held, not a purchase; on the tested device the last version of "
                 "2 of the 4 carts had the same total and number of items as an order in the app's own order list. On "
                 "the tested device 52 versions of 4 cart ids were stored, 9 of them empty, the newest among those. "
                 "The version also holds a list of addresses, on the tested device 4 of those in Swiggy Saved "
                 "Addresses, and store, packaging and weight details, which are not reported. The points of the map "
                 "file carry no time. Address Annotation, Address Name, Address Mobile, Flat No, Address, Latitude "
                 "and Longitude each held one value on all 33 rows. Android User is the user whose app data folder "
                 "holds the store (0 for data/data), and was 0 on every row of the tested device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, in.swiggy.android version code 1695), where this artifact gave 33 rows; no "
                 "sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/app_webview/Default/IndexedDB/https_stores.swiggy.com_0.indexeddb.leveldb/*',),
        "output_types": ["html", "tsv", "lava", "kml"],
        "artifact_icon": "shopping-cart",
    },
    "get_swiggy_chat_channels": {
        "name": "Swiggy Chat Channels",
        "description": "Lists the chat channels of the Sendbird chat cache in the app's WebView IndexedDB, with the order id "
                       "each channel name holds. No message text is stored there.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per channel with a message change log record (groupchannel/<name>/message/changelogs.meta) "
                 "in the IndexedDB of www.swiggy.com, read with ccl_chromium_reader; the artifact is empty, and the "
                 "run log says so, when that package is not installed. The cache stores channel names with letters "
                 "rotated by 13 and digits by 5; Channel Name (decoded) undoes that and Order ID is the 15 digit "
                 "number at its end. The decoding is observed: on the tested device every decoded order id was one "
                 "Swiggy Orders or Swiggy Order IDs also holds, and the customer id in 4 names was the account's. "
                 "Order Time (from ID) is explained in the notes of Swiggy Order IDs. Change Log Token Time is the "
                 "record's token when it is a number, read as epoch milliseconds; it was blank on 2 of the 8 rows, "
                 "whose token is text. What it marks is not documented, and it was 19 minutes to 2 hours 17 minutes "
                 "after the order. Two kinds of name were seen, c-mk-decx-<order id> and c-sw-c-<customer "
                 "id>-order-<number>-<order id>; which chat each stands for is not documented. A row shows that the "
                 "app cached a chat channel for the order, not that a message was written. Chat User held one value "
                 "on all 8 rows. Android User is the user whose app data folder holds the store (0 for data/data), "
                 "and was 0 on every row of the tested device. The test fixture is synthetic. The counts in these "
                 "notes come from one private sample, the contributor's own test device (Android 16, "
                 "in.swiggy.android version code 1695), where this artifact gave 8 rows; no sample data is recorded "
                 "for it.",
        "paths": ('*/in.swiggy.android/app_webview/Default/IndexedDB/https_www.swiggy.com_0.indexeddb.leveldb/*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    },
    "get_swiggy_recent_searches": {
        "name": "Swiggy Recent Searches",
        "description": "Parses the recent search items Swiggy keeps in recentsDB (recent_search_items): the time the item "
                       "was modified, the query text, business line, restaurant id and deeplink, and rows that only other "
                       "states of its write-ahead log hold, marked by Record Origin.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per recent_search_items row. Modified is modified_at, epoch milliseconds; what sets it is "
                 "not documented. Query is the stored text. Restaurant ID was set on 41 of the 113 Live rows of the "
                 "tested device. Business Line is reported as stored (INSTAMART, FOOD and DINEOUT on the tested "
                 "device). Record Origin: Live rows are a normal read of the table with the log applied; 4 of them "
                 "were only in the -wal. Recovered and Earlier version rows are read with scripts/sqlite_wal.py from "
                 "the log's other committed states, the commits left over from the log's previous generation and any "
                 "uncommitted frames. A Recovered row has an ID the current table does not hold; an Earlier version "
                 "row holds other values of an ID it does. On the tested device 4 rows were Recovered, 3 queries in "
                 "all, each also a Live row with a later time, so there the app had replaced the row when the same "
                 "text was stored again. How much of the log was read is in the run log; older rows may remain in the "
                 "log that this read does not return. The logs of temp_storage and swiggylytics-database, read the "
                 "same way on the tested device, held nothing their tables lack except earlier versions of 4 "
                 "impression events, so the other artifacts read the tables only. Other Swiggy stores not parsed by "
                 "this module: cappingsdk-db (display caps of in-app campaigns); MOEInteractions BATCH_DATA (112 "
                 "queued analytics batches, mostly push receipts); clevertap events (8 rows); google_analytics_v4.db, "
                 "the Google transport and measurement databases and the New Relic, Facebook, AppsFlyer and Firebase "
                 "preference files; MAPDataStore.db (empty Amazon login tables); gifting_cart_pref.xml (one gift cart "
                 "item with no time), do_cart_pref.xml (one unpaid-bill cart with a restaurant id and amount) and "
                 "cart_prefs.xml (empty carts); prefs_geek_stats.xml (counters and 2 payment errors); the remote "
                 "configuration keys that make up most of in.swiggy.android_preferences.xml; files/web_resources, "
                 "app_juspay and app_hyper-http-cache (cached web code and payment SDK code). In the WebView: Local "
                 "Storage, apart from the order links Swiggy Order IDs reads; the IndexedDB of a bank's card page; "
                 "and the HTTP cache entries other than the one Swiggy Dineout Orders reads, among them a Dineout "
                 "cash history and a card application status. Android User is the user whose app data folder holds "
                 "the store (0 for data/data), and was 0 on every row of the tested device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, in.swiggy.android version code 1695), where this artifact gave 117 rows; no "
                 "sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/databases/recentsDB*',),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "get_swiggy_stored_links": {
        "name": "Swiggy Stored Links",
        "description": "Parses the app and web links Swiggy stores in temp_storage (TempStorage): the time stored, the "
                       "screen the link leads to, the search text and restaurant it names, and the full link.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per link stored, from the TempStorage values that start with a scheme such as swiggy://. "
                 "The app writes a link several times in a row, so copies stored within 5 seconds of the last are one "
                 "row and Times Stored counts them. Stored is ts of the first copy, epoch milliseconds. What makes "
                 "the app store a link is not documented; the links name the menus, searches and carts of the app's "
                 "screens, and a row is not proof that the user opened the screen. Link Target is the link without "
                 "its parameters, Query its query parameter and Restaurant ID its restaurant_id parameter; for a "
                 "swiggydiners://details link the restaurant id is the last part of Link Target. Restaurant is the "
                 "name of that id in the restaurant and order JSON of the same table, blank when it holds none. On "
                 "the tested device 200 rows carried a Query, 104 distinct ignoring case, 39 of them not in Swiggy "
                 "Recent Searches. The table's other values, such as screen names and bare ids, are not reported. "
                 "Android User is the user whose app data folder holds the store (0 for data/data), and was 0 on "
                 "every row of the tested device. The test fixture is synthetic. The counts in these notes come from "
                 "one private sample, the contributor's own test device (Android 16, in.swiggy.android version code "
                 "1695), where this artifact gave 403 rows; no sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/databases/temp_storage*',),
        "output_types": "standard",
        "artifact_icon": "link",
    },
    "get_swiggy_saved_addresses": {
        "name": "Swiggy Saved Addresses",
        "description": "Parses the addresses Swiggy stores in its preferences (ADDRESS_LIST in address_store_impl_pref.xml): "
                       "label, recipient name and mobile, address text, coordinates and the stored created and updated "
                       "times.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per entry of the ADDRESS_LIST JSON list. Created and Updated are created_at and updated_at, "
                 "epoch seconds. Annotation is the label the address is saved under and Category the stored "
                 "addressCategory. Default, Selected and Dormant are reported as stored. On the tested device Default "
                 "and Selected held 0 on all 7 rows, and Landmark, Instructions and Alternate Number held no value. "
                 "The sort, distance and accuracy scores and the delivery and recalculation flags of each entry are "
                 "not reported. Latitude and Longitude are the address, not the device's position, so no map file is "
                 "written. Android User is the user whose app data folder holds the store (0 for data/data), and was "
                 "0 on every row of the tested device. The test fixture is synthetic. The counts in these notes come "
                 "from one private sample, the contributor's own test device (Android 16, in.swiggy.android version "
                 "code 1695), where this artifact gave 7 rows; no sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/shared_prefs/address_store_impl_pref.xml',),
        "output_types": "standard",
        "artifact_icon": "home",
    },
    "get_swiggy_active_addresses": {
        "name": "Swiggy Recently Active Addresses",
        "description": "Parses the recently active address list Swiggy stores in its preferences (recently_active_addresses "
                       "in in.swiggy.android_preferences.xml): an address id with a time, joined to that address's label, "
                       "text and coordinates.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "recently_active_addresses is one string of entries, each an address id and an ISO 8601 UTC time. "
                 "One row per entry. Time is that time; what made the address active at that time is not documented. "
                 "On the tested device each of the 26 times was about 19 to 60 seconds after an order in Swiggy "
                 "Orders delivered to the same address id, one entry per order, which suggests the app adds an entry "
                 "when a food order is placed. A row does not show the device's position, so no map file is written. "
                 "Annotation, Address, Latitude and Longitude come from the ADDRESS_LIST entry with the same id in "
                 "address_store_impl_pref.xml of the same app data folder, and are blank when no entry has that id. "
                 "On the tested device the list held 26 entries naming 2 of the 7 saved addresses, and every id was "
                 "in the saved list. An entry that does not have the id and time form is reported with its text in "
                 "Address ID and no time. Android User is the user whose app data folder holds the store (0 for "
                 "data/data), and was 0 on every row of the tested device. The test fixture is synthetic. The counts "
                 "in these notes come from one private sample, the contributor's own test device (Android 16, "
                 "in.swiggy.android version code 1695), where this artifact gave 26 rows; no sample data is recorded "
                 "for it.",
        "paths": (
            '*/in.swiggy.android/shared_prefs/in.swiggy.android_preferences.xml',
            '*/in.swiggy.android/shared_prefs/address_store_impl_pref.xml',
        ),
        "output_types": "standard",
        "artifact_icon": "map-pin",
    },
    "get_swiggy_analytics_sessions": {
        "name": "Swiggy Analytics Sessions",
        "description": "Summarises the analytics events Swiggy stores in swiggylytics-database and analytics-database "
                       "(event): per stored session value and coordinate pair, the first and last event times, event counts, "
                       "the screens named and the stored coordinates.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "This artifact aggregates: the event tables held 1,853 and 91 rows on the tested device, 1,796 of "
                 "them impression events, and listing each would bury the times. One row per distinct database (named "
                 "in Database), session value (us) and coordinate pair (lt, lg) of the event JSON in postable_data. "
                 "First Event and Last Event are the smallest and largest time_stamp of the group (epoch "
                 "milliseconds); Events, Clicks and Screen Views count the group's events and those whose e is click "
                 "or swiggy-screen-view; Screens lists the distinct sn values and User ID the distinct ui values. "
                 "Latitude and Longitude are the lt and lg the events carry: the tested device held only 9 distinct "
                 "pairs across 1,944 events, so they read as a location the app was set to, not a live position, and "
                 "no map file is written; a value that is not a number within 90 (latitude) or 180 (longitude) is "
                 "left blank. How long the app keeps these rows is not documented. That us is a session id is not "
                 "documented, but the values fit: on the tested device the account's sessionId and the Session ID of "
                 "the app's MoEngage events were both among them. Events with no us or no coordinates are grouped "
                 "under blank values, and so are events whose pair is 0, 0, which is treated as a placeholder: the "
                 "tested device held 1 such pair, in analytics-database. The per-event detail stays in postable_data "
                 "of the two databases. Android User is the user whose app data folder holds the store (0 for "
                 "data/data), and was 0 on every row of the tested device. The test fixture is synthetic. The counts "
                 "in these notes come from one private sample, the contributor's own test device (Android 16, "
                 "in.swiggy.android version code 1695), where this artifact gave 65 rows; no sample data is recorded "
                 "for it.",
        "paths": (
            '*/in.swiggy.android/databases/swiggylytics-database*',
            '*/in.swiggy.android/databases/analytics-database*',
        ),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "get_swiggy_app_events": {
        "name": "Swiggy App Events",
        "description": "Lists the click, swipe and screen view events Swiggy stores in swiggylytics-database (event), and "
                       "its Instamart order status events: time, screen, object, value and context.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per event of the event table whose type (e) is not impression, plus the "
                 "impression-status-widget events, whose Context carries the status text of an Instamart order. "
                 "Timestamp is time_stamp, epoch milliseconds. Screen, Object, Object Value, Context, Referrer Screen "
                 "and Session are sn, on, ov, cx, rf and us, blank where the app stores -. Their meaning is read from "
                 "the values, not from documentation. The other impression events, 1,732 of the 1,853 rows on the "
                 "tested device, record what was shown and are counted in Swiggy Analytics Sessions. The tested "
                 "device held 82 clicks, 21 screen views, 16 swipes and 2 status events; not every click is a tap, "
                 "since 4 were written by the AppsFlyer advertising SDK. The device, advertising and page position "
                 "fields of each event are not reported. Android User is the user whose app data folder holds the "
                 "store (0 for data/data), and was 0 on every row of the tested device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, in.swiggy.android version code 1695), where this artifact gave 121 rows; no "
                 "sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/databases/swiggylytics-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "get_swiggy_app_event_totals": {
        "name": "Swiggy App Event Totals",
        "description": "Parses the event totals the CleverTap SDK keeps in Swiggy (clevertap userEventLogs): first time, "
                       "last time and count of each named event.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-28",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per userEventLogs row. First Time and Last Time are firstTs and lastTs, epoch milliseconds, "
                 "and Count is count. The names are the app's own, for example IM Order Confirmed or Food Order "
                 "Payment Failed. Only the first and last time of an event are stored, so the times between them are "
                 "not known. On the tested device the totals ran from 2025-10-12 to 2025-12-06 while the app was in "
                 "use until April 2026, so they do not cover the whole period. The deviceID column, one value on all "
                 "22 rows of the tested device, is not reported. Android User is the user whose app data folder holds "
                 "the store (0 for data/data), and was 0 on every row of the tested device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, in.swiggy.android version code 1695), where this artifact gave 22 rows; no "
                 "sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/databases/clevertap*',),
        "output_types": "standard",
        "artifact_icon": "list",
    },
    "get_swiggy_push_messages": {
        "name": "Swiggy Push Messages",
        "description": "Parses the push messages stored by the MoEngage SDK in Swiggy (MOEInteractions MESSAGES): received "
                       "time, title, text, the stored clicked value, expiry, notification type and campaign id.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per MESSAGES row. Received is gtime and Expires is msgttl, epoch milliseconds; Title, "
                 "Message and Notification Type are gcm_title, gcm_alert and gcm_notificationType of the row's msg "
                 "JSON, and Web URL is its gcm_webUrl or, when that is missing, its moe_webUrl (15 of the 128 rows of "
                 "the tested device). On every row of the tested device gtime equalled the MOE_MSG_RECEIVED_TIME of "
                 "the JSON. The Received and Expires headers follow those names, not documentation. The image links, "
                 "subtitles, button and campaign attributes of the JSON are not reported. Clicked is msgclicked as "
                 "stored: 1 on 1 of the 128 rows of the tested device and 0 on the rest; that 1 means the "
                 "notification was tapped follows from the column's name, not from documentation. Tag held general "
                 "and Notification Type one value on all 128 rows. Android User is the user whose app data folder "
                 "holds the store (0 for data/data), and was 0 on every row of the tested device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, in.swiggy.android version code 1695), where this artifact gave 128 rows; no "
                 "sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/databases/MOEInteractions*',),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "get_swiggy_help_attachments": {
        "name": "Swiggy Help Attachments",
        "description": "Lists the help_<number>.png image files in Swiggy's files folder and shows each image, with the time "
                       "its file name encodes.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per files/help_*.png file. Name Time is the number in the file name read as epoch "
                 "milliseconds; it is derived from the name, not stored in a record, and is blank when the name holds "
                 "no 13 digit number. The name suggests an image attached in the app's help chat; no database on the "
                 "tested device referenced these files, so which conversation a file belongs to, and whether it was "
                 "sent, is not established. Swiggy App Events held a click-media-select click on the Chat-Screen "
                 "about 2 seconds after the Name Time of one file, which fits an image picked for the chat. Android "
                 "User is the user whose app data folder holds the store (0 for data/data), and was 0 on every row of "
                 "the tested device. The test fixture is synthetic. The counts in these notes come from one private "
                 "sample, the contributor's own test device (Android 16, in.swiggy.android version code 1695), where "
                 "this artifact gave 4 rows; no sample data is recorded for it.",
        "paths": ('*/in.swiggy.android/files/help_*.png',),
        "output_types": "standard",
        "artifact_icon": "photo",
    },
    "get_swiggy_account": {
        "name": "Swiggy Account",
        "description": "Parses the account and state values Swiggy keeps in its preferences "
                       "(in.swiggy.android_preferences.xml): user name, phone number, email, customer id, verification "
                       "flags, the stored GPS and address locations and the last order category.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per preferences file. User Name, Phone Number, Email, Customer ID, User Type and the "
                 "verified flags come from the user.PRODUCTION JSON; the other columns are keys of the file, all "
                 "reported as stored. Latitude and Longitude are the two numbers of last_known_gps_location, blank "
                 "when it is not a latitude,longitude pair within 90 and 180 (0, 0 is kept), and GPS Location Fetched "
                 "is GPSLocationHelper.last_fetched_location (epoch milliseconds); the file does not tie the two "
                 "together, so the time is not stated to be the time of that position and no map file is written. "
                 "Last Selected Address Location and Location Context Location are stored latitude,longitude text. "
                 "Cart Last Updated is PREF_CART_LAST_UPDATED_TS. Of the user.PRODUCTION JSON the membership banner, "
                 "marketing consent flags and the click counts per address id are not reported, nor are the token, "
                 "session and tracking ids in the file. Android User is the user whose app data folder holds the "
                 "store (0 for data/data), and was 0 on every row of the tested device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, in.swiggy.android version code 1695), where this artifact gave 1 row; no sample "
                 "data is recorded for it.",
        "paths": ('*/in.swiggy.android/shared_prefs/in.swiggy.android_preferences.xml',),
        "output_types": "standard",
        "artifact_icon": "user",
    },
}

import codecs
import datetime
import json
import math
import os
import re
import sqlite3
import struct
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from scripts.artifacts.storagePathViews import canonical_path, store_user, unique_files
from scripts.ilapfuncs import (artifact_processor, check_in_media, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc, null_absent_columns)
from scripts.sqlite_wal import (EARLIER_VERSION, KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED,
                                rows_not_in_current)
from scripts.vendor import chromiumcacheprobe

try:
    from ccl_chromium_reader import ccl_chromium_indexeddb, ccl_chromium_localstorage
except (ImportError, TypeError):  # TypeError: see browserArtifactsViaMisterSkinnylegs.py
    ccl_chromium_indexeddb = ccl_chromium_localstorage = None

MAIN_PREFS = 'in.swiggy.android_preferences.xml'
ADDRESS_PREFS = 'address_store_impl_pref.xml'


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


def _number(value, limit):
    """A float from a stored latitude (limit 90) or longitude (limit 180), or None when it is not a
    finite number within the limit."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) and abs(number) <= limit else None


def _folder(context, path):
    """The app data folder of ``path``, the same whichever storage view the file was kept under."""
    return os.path.dirname(canonical_path(context.get_relative_path(path))[0])


def _app_folder(context, path):
    """The in.swiggy.android folder that holds ``path``, the same for every storage view of it."""
    return canonical_path(context.get_relative_path(path))[0].partition('/in.swiggy.android/')[0]


def _user(context, path):
    """The Android user whose app data folder holds ``path``."""
    return store_user(context.get_relative_path(path))


def _preferences(path):
    """{name: text value} of a shared preferences XML file, or None when it does not parse."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        logfunc(f'Swiggy: could not read {path}: {error}')
        return None
    values = {}
    for element in root:
        name = element.get('name')
        if name is not None:
            values[name] = element.get('value') if element.get('value') is not None else (element.text or '')
    return values


def _dict(value):
    return value if isinstance(value, dict) else {}


def _dicts(value):
    """The dict entries of a stored list ([] when it is not a list)."""
    return [entry for entry in value if isinstance(entry, dict)] if isinstance(value, list) else []


def _wal_location(name, item):
    """Where in the write-ahead log a row was read, from an EarlierRow, as phoneLink.py words it."""
    def span(word, first, last):
        return f'{word} {first}' if first == last else f'{word}s {first} to {last}'

    parts = []
    if item.first_state is not None:
        files = f'{name}-wal' if item.first_state else f'{name} and {name}-wal'
        parts.append(f"{files}, committed {span('state', item.first_state, item.last_state)}")
    if item.earlier_generation:
        parts.append(f"{name}-wal, previous log generation, left-over {span('commit', *item.earlier_generation)}")
    return '; '.join(parts) or f'{name}-wal, frames after the last commit'


@artifact_processor
def get_swiggy_recent_searches(context):
    all_columns = '''
        SELECT modified_at, query, businessLineId, restaurantId, deeplink, imageId, id
        FROM recent_search_items ORDER BY modified_at'''
    data_list = []
    sources = []
    for db_path in _files(context, 'recentsDB'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'recent_search_items'):
            logfunc(f'Swiggy: no recent_search_items in {db_path}')
            continue
        user = _user(context, db_path)
        query = null_absent_columns(db_path, all_columns)
        rows = [(tuple(row), 'Live', '') for row in get_sqlite_db_records(db_path, query)]
        try:
            _columns, found, wal = rows_not_in_current(
                db_path, query, key_columns=(6,), include=(KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED))
        except (sqlite3.Error, OSError) as error:
            logfunc(f'Swiggy: write-ahead log not read for {db_path}: {error}')
            found = []
        else:
            logfunc(f'Swiggy recent searches: {wal.summary()}, {len(found)} rows not in the current state')
        if found:
            sources.append(db_path + '-wal')
        rows += [(item.values, 'Earlier version' if item.status == EARLIER_VERSION else 'Recovered',
                  _wal_location('recentsDB', item)) for item in found]
        for (modified, *values), origin, location in rows:
            data_list.append((_utc(modified), *map(_value, values), origin, location, user))
    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Modified', 'datetime'), 'Query', 'Business Line (as stored)', 'Restaurant ID', 'Deeplink',
        'Image ID', 'ID', 'Record Origin', 'Recovery Location', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


def _temp_storage(context):
    """[(database, rows)] of every temp_storage database; a row is (value text, time stored), oldest first."""
    stores = []
    for db_path in _files(context, 'temp_storage'):
        if does_table_exist_in_db(db_path, 'TempStorage'):
            rows = [(str(data), stamp) for data, stamp in
                    _records(db_path, 'SELECT data, ts FROM TempStorage ORDER BY id') if data is not None]
        else:
            logfunc(f'Swiggy: no TempStorage in {db_path}')
            rows = []
        stores.append((db_path, rows))
    return stores


def _stored_order(text):
    """The order object stored in a TempStorage value, or None when the value is not one."""
    order = _json(text) if text.startswith('{') and '"order_id"' in text else None
    return order if isinstance(order, dict) and order.get('order_id') and 'order_items' in order else None


def _item_text(item):
    extras = [str(extra['name']) for key in ('variants', 'addons') for extra in _dicts(item.get(key))
              if extra.get('name')]
    return (f"{_value(item.get('quantity'))} x {_value(item.get('name'))} ({_value(item.get('subtotal'))})"
            + (f" [{'; '.join(extras)}]" if extras else ''))


@artifact_processor
def get_swiggy_orders(context):
    data_list = []
    sources = []
    for db_path, rows in _temp_storage(context):
        sources.append(db_path)
        user = _user(context, db_path)
        orders = {}
        for text, stamp in rows:
            order = _stored_order(text)
            if order:
                orders.setdefault(text, (order, stamp))
        for order, stamp in orders.values():
            address = _dict(order.get('delivery_address'))
            bill = [f"{line['display_text']}: {'-' if line.get('is_negative') else ''}{_value(line.get('value'))}"
                    for line in _dicts(order.get('rendering_details'))
                    if line.get('type') == 'display' and line.get('display_text')]
            data_list.append((
                _utc(order.get('ordered_time_in_seconds'), 1), _value(order.get('restaurant_name')),
                '\n'.join(map(_item_text, _dicts(order.get('order_items')))), _value(order.get('order_total')),
                '\n'.join(bill), _value(order.get('payment_method')), _value(order.get('coupon_applied')),
                _value(address.get('name')), _value(address.get('mobile')), _value(address.get('annotation')),
                _value(address.get('flat_no')), _value(address.get('address')),
                _value(_number(address.get('lat'), 90)), _value(_number(address.get('lng'), 180)),
                _value(address.get('id')), _value(order.get('restaurant_address')),
                _value(order.get('restaurant_id')), _value(order.get('order_status')), _value(order.get('order_id')), _utc(stamp), user,
            ))
    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Ordered', 'datetime'), 'Restaurant', 'Items', ('Order Total', 'number'), 'Bill Lines',
        'Payment Method', 'Coupon', 'Delivery Name', 'Delivery Mobile', 'Address Annotation', 'Flat No',
        'Delivery Address', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Address ID',
        'Restaurant Address', 'Restaurant ID', 'Order Status (as stored)', 'Order ID', ('Stored', 'datetime'),
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_ORDER_ID = re.compile(r'[0-9]{15}')
# Added to the first nine digits of an order id: 2018-11-01 00:00:00 UTC (see the notes of Swiggy Order IDs).
_ORDER_ID_EPOCH = 1541030400


def _order_id_time(order_id):
    return _utc(int(order_id[:9]) + _ORDER_ID_EPOCH, 1)


_ORDER_LINK = re.compile(r'https://stores\.swiggy\.com/order-detail\?orderId=([0-9]{15})(?![0-9])')


def _local_storage_order_ids(context):
    """[(folder, files, order ids)] of the order-detail links in every WebView Local Storage folder found."""
    folders = {}
    for path in map(str, unique_files(context)):
        if os.path.isfile(path) and 'Local Storage' in path:
            folders.setdefault(os.path.dirname(path), []).append(path)
    stores = []
    for folder, files in folders.items():
        found = set()
        if ccl_chromium_localstorage is None:
            logfunc(f'Swiggy: ccl_chromium_reader is not installed, {context.get_relative_path(folder)} not read')
        else:
            try:
                with ccl_chromium_localstorage.LocalStoreDb(Path(folder)) as store:
                    for record in store.iter_all_records():
                        if record.storage_key == 'https://stores.swiggy.com':
                            found.update(_ORDER_LINK.findall(record.value or ''))
            except _READ_ERRORS as error:
                logfunc(f'Swiggy: {context.get_relative_path(folder)} not read: {error}')
        stores.append((folder, files, sorted(found)))
    return stores


@artifact_processor
def get_swiggy_order_ids(context):
    data_list = []
    sources = []
    detailed = set()  # (app data folder, order id), so an order of another user does not count

    def add(order_id, stamps, store, related, path):
        stamps = [stamp for stamp in stamps if isinstance(stamp, int)]
        data_list.append((_order_id_time(order_id), order_id, _utc(min(stamps, default=0)),
                          _utc(max(stamps, default=0)), 'yes' if (_app_folder(context, path), order_id) in detailed
                          else 'no', store, related, _user(context, path)))

    for db_path, rows in _temp_storage(context):
        sources.append(db_path)
        found = {}
        for text, stamp in rows:
            order = _stored_order(text)
            if order:
                detailed.add((_app_folder(context, db_path), str(order['order_id'])))
            elif _ORDER_ID.fullmatch(text):
                found.setdefault(text, []).append(stamp)
        for order_id, stamps in found.items():
            add(order_id, stamps, 'temp_storage TempStorage', '', db_path)
    for db_path in _files(context, 'swiggylytics-database'):
        sources.append(db_path)
        found = {}
        for payload, stamp in (_records(db_path, 'SELECT postable_data, time_stamp FROM event')
                               if does_table_exist_in_db(db_path, 'event') else ()):
            event = _dict(_dict(_json(payload)).get('event'))
            if str(event.get('sn')).startswith('im_track') and _ORDER_ID.fullmatch(str(event.get('ov'))):
                found.setdefault(str(event['ov']), []).append(stamp)
        for order_id, stamps in found.items():
            add(order_id, stamps, 'swiggylytics-database event, im_track screen', '', db_path)
    for name, key in ((MAIN_PREFS, 'tooltip_shown_orders'), ('core.plugin.data.storage.xml', 'currentOrderId')):
        for path in _files(context, name):
            sources.append(path)
            for group in str((_preferences(path) or {}).get(key) or '').split(';'):
                first, *others = group.split(',')
                if _ORDER_ID.fullmatch(first):
                    add(first, [], f'{name} {key}', ', '.join(others), path)
    for _folder_path, files, order_ids in _local_storage_order_ids(context):
        sources.extend(files)
        for order_id in order_ids:
            add(order_id, [], 'WebView Local Storage, order-detail link', '', files[0])
    data_list.sort(key=lambda row: (str(row[0]), row[5]))

    data_headers = (
        ('Order Time (from ID)', 'datetime'), 'Order ID', ('First Stored', 'datetime'), ('Last Stored', 'datetime'),
        'In Swiggy Orders', 'Found In', 'IDs Stored With It', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_DINEOUT_ORDER = re.compile(r'https://dinersone-proxy\.swiggy\.com/api/v1/dash/oms/order/[^/?]+/context/ORDER_JOB')


@artifact_processor
def get_swiggy_dineout_orders(context):
    data_list = []
    sources = []
    for path in map(str, unique_files(context)):
        try:
            key = chromiumcacheprobe.raw_cache_key(path)
            if not _DINEOUT_ORDER.search(key):
                continue
            sources.append(path)
            body, metadata = chromiumcacheprobe.entry_body(path)
            content = _dict(_json((body or b'').decode('utf-8')))
        except (OSError, ValueError, struct.error) as error:
            logfunc(f'Swiggy: cache entry {context.get_relative_path(path)} not read: {error}')
            continue
        for order in _dicts(_dict(content.get('data')).get('orders')):
            for job in _dicts(order.get('order_jobs')):
                detail = _dict(_json(job.get('metadata')))
                store = _dict(detail.get('storeInfo'))
                place = _dict(store.get('location'))
                payments = _dicts(job.get('payment_info'))
                for item in _dicts(detail.get('items')):
                    data_list.append((
                        _utc(item.get('reservationTimestamp'), 1), _utc(item.get('availedTimeStamp'), 1),
                        _value(_dict(detail.get('helperTexts')).get('bookedOnText')),
                        _value(store.get('name')), _value(item.get('name')), _value(item.get('guestCount')),
                        _value(item.get('bookingStatus')), _value(job.get('status')),
                        '; '.join(str(_value(payment.get('transaction_amount'))) for payment in payments),
                        '; '.join(str(_value(payment.get('payment_status'))) for payment in payments),
                        _value(store.get('address')), _value(_number(place.get('latitude'), 90)),
                        _value(_number(place.get('longitude'), 180)), _value(store.get('id')),
                        _value(order.get('order_id')), _value(metadata.get('response_time')),
                        os.path.basename(path), _user(context, path),
                    ))

    data_headers = (
        ('Reserved For', 'datetime'), ('Availed', 'datetime'), 'Booked On (as stored)', 'Restaurant', 'Item',
        ('Guests', 'number'), 'Booking Status (as stored)', 'Order Status (as stored)', 'Payment Amount', 'Payment Status (as stored)',
        'Restaurant Address', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Restaurant ID', 'Order ID',
        ('Response Cached', 'datetime'), 'Cache File', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_stored_links(context):
    data_list = []
    sources = []
    for db_path, rows in _temp_storage(context):
        sources.append(db_path)
        user = _user(context, db_path)
        names = {}
        links = []
        latest = {}
        for text, stamp in rows:
            if text.startswith('{'):
                entry = _dict(_json(text))
                if 'costForTwoMessage' in entry:
                    names[str(entry.get('id'))] = entry.get('name')
                elif _stored_order(text):
                    names[str(entry.get('restaurant_id'))] = entry.get('restaurant_name')
            elif re.match(r'[a-z][a-z0-9+.-]*://', text) and isinstance(stamp, int):
                # The app stores a link several times within seconds; those are one row with a count.
                known = latest.get(text)
                if known and stamp - known['last'] <= 5000:
                    known['last'] = stamp
                    known['times'] += 1
                else:
                    latest[text] = {'link': text, 'first': stamp, 'last': stamp, 'times': 1}
                    links.append(latest[text])
        for link in links:
            try:
                parts = urlsplit(link['link'])
            except ValueError:
                parts = urlsplit('')
            values = parse_qs(parts.query)
            restaurant = (values.get('restaurant_id') or [''])[0]
            data_list.append((
                _utc(link['first']), f'{parts.scheme}://{parts.netloc}{parts.path}', (values.get('query') or [''])[0],
                _value(names.get(restaurant)) if restaurant else '', restaurant, link['times'], link['link'], user,
            ))
    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Stored', 'datetime'), 'Link Target', 'Query', 'Restaurant', 'Restaurant ID', ('Times Stored', 'number'),
        'Link', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_READ_ERRORS = (OSError, ValueError, KeyError, IndexError, EOFError, AttributeError, TypeError,
                NotImplementedError, struct.error)


def _indexeddb(context):
    """[(folder, files, [(sequence number, key, value)])] of every IndexedDB LevelDB folder found."""
    folders = {}
    for path in map(str, unique_files(context)):
        if os.path.isfile(path):
            folders.setdefault(os.path.dirname(path), []).append(path)
    stores = []
    for folder, files in folders.items():
        records = {}
        if ccl_chromium_indexeddb is None:
            logfunc(f'Swiggy: ccl_chromium_reader is not installed, {context.get_relative_path(folder)} not read')
        else:
            try:
                store = ccl_chromium_indexeddb.WrappedIndexDB(Path(folder))
                try:
                    for database in store.database_ids:
                        wrapped = store[database.dbid_no]
                        for name in wrapped.object_store_names:
                            for record in wrapped[name].iterate_records(
                                    bad_deserializer_data_handler=lambda key, _value: logfunc(
                                        f'Swiggy: IndexedDB value not decoded for key {key}')):
                                records[record.ldb_seq_no] = (record.key.value, record.value)
                finally:
                    store.close()
            except _READ_ERRORS as error:
                logfunc(f'Swiggy: {context.get_relative_path(folder)} not read: {error}')
        stores.append((folder, files, [(number, *records[number]) for number in sorted(records)]))
    return stores


@artifact_processor
def get_swiggy_instamart_carts(context):
    data_list = []
    sources = []
    for folder, files, records in _indexeddb(context):
        sources.extend(files)
        previous = None
        for number, key, cart in records:
            if key != 'instacart':
                continue
            cart = _dict(cart)
            items = []
            for item in _dicts(cart.get('structureItems')):
                product = _dict(item.get('variation'))
                items.append(f"{_value(item.get('quantity'))} x {_value(product.get('display_name'))}, "
                             f"{_value(product.get('quantity'))} ({_value(item.get('price'))})")
            stores = _dicts(cart.get('storesInfo'))
            address = _dict(cart.get('address'))
            row = (_value(cart.get('cartId')), '\n'.join(items),
                   '; '.join(str(option['toPay']) for option in _dicts(cart.get('deliveryOptions'))
                             if option.get('toPay')),
                   '; '.join(str(_value(store.get('locality'))) for store in stores), _value(address.get('annotation')),
                   _value(address.get('name')), _value(address.get('mobile')), _value(address.get('flatNo')),
                   _value(address.get('address')),
                   _value(_number(address.get('lat'), 90)), _value(_number(address.get('lng'), 180)))
            if row != previous and items:
                data_list.append((number, *row, _user(context, folder + '/')))
            previous = row

    data_headers = (
        ('Write Order', 'number'), 'Cart ID', 'Items', 'To Pay', 'Store Locality', 'Address Annotation', 'Address Name',
        'Address Mobile', 'Flat No', 'Address', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_CHANNEL_KEY = re.compile(r'sendbird:([^@]*)@groupchannel/([^/]+)/message/changelogs\.meta(?:\.\d+)?')
_ROT5 = str.maketrans('0123456789', '5678901234')


@artifact_processor
def get_swiggy_chat_channels(context):
    data_list = []
    sources = []
    for folder, files, records in _indexeddb(context):
        sources.extend(files)
        channels = {}
        for _sequence, key, value in records:
            match = _CHANNEL_KEY.fullmatch(str(key))
            if match:
                channels[match.groups()] = _dict(_json(_dict(value).get('data'))).get('token')
        for (user, stored), token in channels.items():
            name = codecs.encode(stored, 'rot13').translate(_ROT5)
            order = re.search(r'-([0-9]{15})$', name)
            order_id = order.group(1) if order else ''
            data_list.append((
                _utc(token) if isinstance(token, int) else '', _order_id_time(order_id) if order else '', order_id,
                name, stored, user, _user(context, folder + '/'),
            ))
    data_list.sort(key=lambda row: (str(row[1]), row[3]))

    data_headers = (
        ('Change Log Token Time', 'datetime'), ('Order Time (from ID)', 'datetime'), 'Order ID',
        'Channel Name (decoded)', 'Channel Name (as stored)', 'Chat User', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


def _addresses(path):
    """The dict entries of ADDRESS_LIST in an address preferences file ([] when there are none)."""
    return _dicts(_json((_preferences(path) or {}).get('ADDRESS_LIST')))


@artifact_processor
def get_swiggy_saved_addresses(context):
    data_list = []
    sources = []
    for path in _files(context, ADDRESS_PREFS):
        sources.append(path)
        entries = _addresses(path)
        if not entries:
            continue
        user = _user(context, path)
        for entry in entries:
            data_list.append((
                _utc(entry.get('created_at'), 1), _utc(entry.get('updated_at'), 1),
                _value(entry.get('annotation')), _value(entry.get('addressCategory')),
                _value(entry.get('name')), _value(entry.get('mobile')), _value(entry.get('alternate_number')),
                _value(entry.get('flat_no')), _value(entry.get('address')),
                _value(entry.get('address_line_2')), _value(entry.get('area')), _value(entry.get('city')),
                _value(entry.get('postal_code')), _value(entry.get('landmark')),
                _value(entry.get('instructions')), _value(_number(entry.get('lat'), 90)),
                _value(_number(entry.get('lng'), 180)), _value(entry.get('default')),
                _value(entry.get('selected')), _value(entry.get('isDormant')), _value(entry.get('id')),
                user,
            ))

    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Annotation', 'Category', 'Name', 'Mobile',
        'Alternate Number', 'Flat No', 'Address', 'Address Line 2', 'Area', 'City', 'Postal Code',
        'Landmark', 'Instructions', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Default (as stored)', 'Selected (as stored)', 'Dormant (as stored)', 'Address ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_ACTIVE_ENTRY = re.compile(r'^"?(?P<id>[^"]*)"?---(?P<time>.+)$')


def _iso_utc(text):
    """A UTC datetime from ISO 8601 text that carries a zone, or '' when it is not that."""
    try:
        when = datetime.datetime.fromisoformat(str(text).strip().replace('Z', '+00:00'))
    except ValueError:
        return ''
    if when.tzinfo is None:
        return ''
    return when.astimezone(datetime.timezone.utc)


@artifact_processor
def get_swiggy_active_addresses(context):
    data_list = []
    sources = []
    # The saved addresses of each app data folder, keyed by that folder, so two users are not mixed.
    saved = {}
    for path in _files(context, ADDRESS_PREFS):
        sources.append(path)
        saved[_folder(context, path)] = {str(entry['id']): entry for entry in _addresses(path)
                                         if entry.get('id') not in (None, '')}
    for path in _files(context, MAIN_PREFS):
        sources.append(path)
        values = _preferences(path)
        text = (values or {}).get('recently_active_addresses')
        if not text:
            continue
        user = _user(context, path)
        known = saved.get(_folder(context, path), {})
        for entry in text.split(',,'):
            entry = entry.strip()
            if not entry:
                continue
            match = _ACTIVE_ENTRY.match(entry)
            address_id, when = (match.group('id'), _iso_utc(match.group('time'))) if match else (entry, '')
            address = known.get(address_id, {}) if address_id else {}
            data_list.append((
                when, address_id, _value(address.get('annotation')), _value(address.get('address')),
                _value(_number(address.get('lat'), 90)), _value(_number(address.get('lng'), 180)), user,
            ))
    data_list.sort(key=lambda row: (row[6], str(row[0])))

    data_headers = (
        ('Time', 'datetime'), 'Address ID', 'Annotation', 'Address', ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_analytics_sessions(context):
    data_list = []
    sources = []
    for name in ('swiggylytics-database', 'analytics-database'):
        for db_path in _files(context, name):
            sources.append(db_path)
            if not does_table_exist_in_db(db_path, 'event'):
                logfunc(f'Swiggy: no event table in {db_path}')
                continue
            user = _user(context, db_path)
            groups = {}
            for payload, stamp in _records(db_path, 'SELECT postable_data, time_stamp FROM event'):
                body = _dict(_json(payload))
                event = body.get('event')
                event = event if isinstance(event, dict) else body
                lat, lon = _number(event.get('lt'), 90), _number(event.get('lg'), 180)
                if lat == 0 and lon == 0:
                    lat = lon = None
                key = (_value(event.get('us')), lat, lon)
                group = groups.setdefault(key, {'first': None, 'last': None, 'events': 0, 'clicks': 0,
                                                'views': 0, 'screens': set(), 'users': set()})
                group['events'] += 1
                if isinstance(stamp, int) and stamp > 0:
                    group['first'] = stamp if group['first'] is None else min(group['first'], stamp)
                    group['last'] = stamp if group['last'] is None else max(group['last'], stamp)
                kind = event.get('e')
                group['clicks'] += kind == 'click'
                group['views'] += kind == 'swiggy-screen-view'
                if isinstance(event.get('sn'), str) and event.get('sn'):
                    group['screens'].add(event['sn'])
                if _value(event.get('ui')) != '':
                    group['users'].add(_value(event.get('ui')))
            for (session, lat, lon), group in sorted(
                    groups.items(), key=lambda item: (item[1]['first'] or 0, str(item[0]))):
                users = sorted(group['users'], key=str)
                data_list.append((
                    _utc(group['first']), _utc(group['last']), group['events'], group['clicks'],
                    group['views'], '; '.join(sorted(group['screens'])), _value(lat), _value(lon), session,
                    users[0] if len(users) == 1 else '; '.join(map(str, users)), name, user,
                ))

    data_headers = (
        ('First Event', 'datetime'), ('Last Event', 'datetime'), ('Events', 'number'), ('Clicks', 'number'),
        ('Screen Views', 'number'), 'Screens', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Session (as stored)', 'User ID (as stored)', 'Database', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_app_events(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'swiggylytics-database'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'event'):
            logfunc(f'Swiggy: no event table in {db_path}')
            continue
        user = _user(context, db_path)
        for payload, stamp in _records(db_path, 'SELECT postable_data, time_stamp FROM event ORDER BY time_stamp, uid'):
            event = _dict(_dict(_json(payload)).get('event'))
            kind = event.get('e')
            if not kind or (kind == 'impression' and event.get('on') != 'impression-status-widget'):
                continue
            data_list.append((_utc(stamp), _value(kind), *('' if event.get(key) == '-' else _value(event.get(key))
                                                           for key in ('sn', 'on', 'ov', 'cx', 'rf', 'us')), user))

    data_headers = (
        ('Timestamp', 'datetime'), 'Event', 'Screen', 'Object', 'Object Value', 'Context', 'Referrer Screen',
        'Session', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_app_event_totals(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'clevertap'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'userEventLogs'):
            logfunc(f'Swiggy: no userEventLogs in {db_path}')
            continue
        user = _user(context, db_path)
        for first, last, name, count in _records(db_path, '''
                SELECT firstTs, lastTs, eventName, count FROM userEventLogs ORDER BY firstTs'''):
            data_list.append((_utc(first), _utc(last), _value(name), _value(count), user))

    data_headers = (
        ('First Time', 'datetime'), ('Last Time', 'datetime'), 'Event', ('Count', 'number'), 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_push_messages(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'MOEInteractions'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'MESSAGES'):
            logfunc(f'Swiggy: no MESSAGES table in {db_path}')
            continue
        user = _user(context, db_path)
        for received, expires, text, clicked, tag, campaign, row_id in _records(db_path, '''
                SELECT gtime, msgttl, msg, msgclicked, msg_tag, campaign_id, _id FROM MESSAGES ORDER BY gtime'''):
            message = _dict(_json(text))
            data_list.append((
                _utc(received), _utc(expires), _value(message.get('gcm_title')),
                _value(message.get('gcm_alert')), _value(clicked), _value(message.get('gcm_notificationType')),
                _value(message.get('gcm_webUrl') or message.get('moe_webUrl')), _value(tag), _value(campaign), _value(row_id), user,
            ))

    data_headers = (
        ('Received', 'datetime'), ('Expires', 'datetime'), 'Title', 'Message', 'Clicked (as stored)',
        'Notification Type (as stored)', 'Web URL', 'Tag (as stored)', 'Campaign ID', 'ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_swiggy_help_attachments(context):
    data_list = []
    sources = []
    for path in unique_files(context):
        sources.append(path)
        path = str(path)
        name = os.path.basename(path)
        match = re.fullmatch(r'help_(\d{13})\.png', name)
        when = _utc(int(match.group(1))) if match else ''
        media = check_in_media(path, name=name)
        if media is None:
            logfunc(f'Swiggy: could not check in {name}')
        data_list.append((when, name, media, _user(context, path)))
    data_list.sort(key=lambda row: (str(row[0]), row[1]))

    data_headers = (('Name Time', 'datetime'), 'File Name', ('Media', 'media'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _pair(text):
    """(latitude, longitude) from stored 'latitude,longitude' text, or ('', '')."""
    parts = str(text or '').split(',')
    if len(parts) != 2:
        return '', ''
    lat, lon = _number(parts[0], 90), _number(parts[1], 180)
    if lat is None or lon is None:
        return '', ''
    return lat, lon


@artifact_processor
def get_swiggy_account(context):
    data_list = []
    sources = []
    for path in _files(context, MAIN_PREFS):
        sources.append(path)
        values = _preferences(path)
        if values is None:
            continue
        user = _dict(_json(values.get('user.PRODUCTION')))
        latitude, longitude = _pair(values.get('last_known_gps_location'))

        def get(key, values=values):
            return _value(values.get(key))

        data_list.append((
            _utc(values.get('GPSLocationHelper.last_fetched_location')),
            _utc(values.get('PREF_CART_LAST_UPDATED_TS')), _value(user.get('userName')),
            _value(user.get('phoneNumber')), _value(user.get('email')), _value(user.get('customerId')),
            _value(user.get('userType')), _value(user.get('mobileVerified')),
            _value(user.get('emailVerified')), get('swiggy_go_name'), latitude, longitude,
            get('last_selected_address_location'), get('last_known_location_context_location'),
            get('last_delivered_address_id'), get('current_city_name'), get('last_order_category'),
            get('last_order_business_line'), get('version_code'), _user(context, path),
        ))

    data_headers = (
        ('GPS Location Fetched', 'datetime'), ('Cart Last Updated', 'datetime'), 'User Name', 'Phone Number',
        'Email', 'Customer ID', 'User Type (as stored)', 'Mobile Verified (as stored)',
        'Email Verified (as stored)', 'Swiggy Go Name', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Last Selected Address Location', 'Location Context Location', 'Last Delivered Address ID',
        'Current City', 'Last Order Category', 'Last Order Business Line', 'Version Code', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
