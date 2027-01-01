"""Parses slice (indwin.c3.shareapp): transactions, the rewards passbook, spend summaries, accounts and
cards, balances, account screens, saved payees and autopay entries from the JSON responses in the app's
OkHttp response cache; the locations, installed apps and contacts the app recorded in spartadata.db,
with the located events of its two analytics stores; the App Launched events and the user profile of
its CleverTap store; and the images saved in its files folder.

A response cache entry is a pair of files named by the MD5 of the URL: <hash>.0 holds the URL and the
response headers and is read with the entry reader in life360ApiCache.py, <hash>.1 holds the body,
gzip-compressed when the Content-Encoding header says so. spartadata.db and sliceAnalyticsEvents.db
are in WAL mode, so the paths take the sidecars and each database is opened read-only with the log
applied.
"""

__artifacts_v2__ = {
    "get_slice_transactions": {
        "name": "Slice Transactions",
        "description": "Transactions named in the JSON responses the slice app kept in its OkHttp response cache "
                       "(cache/http-cache): activity details, spend lists, the savings passbook and bill payment "
                       "statuses. One row per activity id, with its time, label, amount, status, category, "
                       "references and, where the detail stores one, its location.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per activity id per app data directory, merged from four kinds of cached response: the "
                 "activity detail (.../api/v3/activities/<activity id>), the spend list of a category or of a "
                 "top payee (.../api/v3/analytics/<scope>/categories/<id>/activities and "
                 ".../top-spends/<id>/activities), the savings passbook (.../api/v1/savings/passbook) and the "
                 "status of a bill payment (.../bbps/payments/intent/<id>/status). Record Sources names the "
                 "kinds that held the id. Where several did, each value is taken from the first kind in that "
                 "order that stores it, and from the newest cached response of that kind. The cache holds what "
                 "the app fetched and kept, not the account's history: a transaction that no cached response "
                 "names is not here. An entry stored with no activity id is reported as a row of its own (none "
                 "on the tested device). Timestamp is additionalDetails.timestamp of the detail, ISO 8601 text "
                 "ending in Z, read as UTC. Timestamp is set on 18 of 115 rows on the tested device, the rows a "
                 "cached detail covers. Display Time is the time text stored for display (the detail's sublabel, "
                 "the bill status's transactionTime, a spend list entry's displayTime or label, or the passbook "
                 "entry's date text). It names no zone: on the tested device it read 5 hours 30 minutes ahead of "
                 "Timestamp on each of the 18 rows holding both, and the 15 rows only the passbook held show a "
                 "date with no clock time. Display Date is the day that text shows, with a two-digit year read "
                 "as 20YY, and is not converted to UTC. First Cached and Last Cached are the "
                 "OkHttp-Received-Millis header of the oldest and the newest cached response naming the id, the "
                 "time the phone received it; Cached Responses counts those responses. Heading is the detail's "
                 "summary heading or the bill status's header. Label is the line shown with the amount: the "
                 "detail's summary label, the bill status's subHeader, a spend list entry's displayName or the "
                 "passbook entry's title. Amount Text is the amount as stored (formattedAmount, the bill "
                 "status's header, displayAmount or the passbook's transactionValue text) and Amount is the "
                 "number after its rupee sign, with no sign of its own. Status is "
                 "additionalDetails.activityStatus or the bill status's status, as stored (success, refunded and "
                 "SUCCESS on the tested device); failureCode and activityStatusReason were null in every cached "
                 "detail and are not reported. Passbook State is the passbook entry's transactionState text "
                 "(credit or debit on the tested device). Activity Type is the detail's activityType, or else "
                 "the middle part of the activity id, which equalled activityType on every cached detail. "
                 "Category is the detail's category text or the spend list entry's category title. Excluded From "
                 "Spends is excludeFromSpends.isExcluded of the spend list entry, as stored: true on 4 rows and "
                 "false on 78 rows of the tested device, and empty on the 33 rows with no spend list entry. No "
                 "source for what sets it was found. Classification is classificationKey as stored (P2M and P2P "
                 "on the tested device); no source for its values was found. Payment Note is "
                 "summaryDetails.notes and Transaction ID the detail's transactionId. Details lists the detail's "
                 "displayDetails items (nameText, subText, amount and activityId, where stored) or the bill "
                 "status's details (title and message), one per line with the parts joined by ' | '. Payee Name, "
                 "Payee Account ID, Payer Account ID, RRN and Payment Source are payeeName, payeeAccountId, "
                 "payerAccountId, rrn and source of the detail's shareReceiptData, as stored. Latitude and "
                 "Longitude are the detail's geoTagDetails pair, kept only when both are numbers in range (9 "
                 "rows on the tested device, each with a Timestamp). No source found says whose position the app "
                 "stores there or when it was taken. On the tested device 3 of the 9 had a user_location row "
                 "(see Slice Locations) recorded within 15 minutes of Timestamp, 0, 5 and 209 metres from the "
                 "stored pair, and for the other 6 the nearest such row was more than 4 hours away. Linked "
                 "Transactions lists the detail's referenceTransactions as entity | text | activity id; a "
                 "transaction named only there has no row of its own (1 on the tested device). CTA Details lists "
                 "every value the detail stores under its cta object, one per line as key: value with the stored "
                 "keys; getHelpDetails, a help label and its flag, is left out. On the tested device 14 rows "
                 "held values: payAgainDetails on 8 rows (payeeVpa, payerVpa, payType and the other values "
                 "stored with them), checkBalanceDetails.bankUniqueId on 11 and repaymentDetails.repaymentId on "
                 "3, and collectRequestDetails was null in every cached detail. payeeVpa equalled Payee Account "
                 "ID on the 6 rows holding both, and 2 rows hold a payeeVpa and no Payee Account ID. payerVpa "
                 "held one value on those 8 rows. payType read QR_SCAN on 5 rows and SEND on 3, and no source "
                 "for its values was found. Cache Entry is the name the two files of a cached response share "
                 "(<name>.0 for the URL and headers, <name>.1 for the body). Here it is the response whose "
                 "values lead the row. Android User is the Android user whose app data folder the cache was read "
                 "from, taken from its path; a file in a rollback snapshot reads as the user followed by the "
                 "snapshot id. Android User held 0 on all 115 rows of the tested device. Stored in these "
                 "responses and not reported: in a detail, the displayAmount, transactionDate, status and "
                 "shareText of shareReceiptData (the first two equalled Amount Text and Display Time on the 9 "
                 "cached details holding them), the uuid (the first part of the activity id in all 19 cached "
                 "details, and a User UUID of spartadata.db), priority, the reward banners of the summary, the "
                 "map image URL, and icons, colours and display flags; in a spend list entry, the numeric amount "
                 "and originalAmount (both equalled the number in Amount Text on all 82 entries) and the "
                 "category id; in a passbook entry, transactionStateEnum and the avatar values; in a bill "
                 "status, statusMessage, a reward game payload and the intent id in its URL. 5 of the 17 cached "
                 "spend lists store a nextPage token, and whether the page it names was cached was not checked. "
                 "On the tested device the 115 rows came from 19 detail, 17 spend list, 3 passbook and 4 bill "
                 "status responses: 18 ids had a detail, 82 a spend list entry, 29 a passbook entry and 4 a bill "
                 "status. Other stores of the app, and why this module does not parse them: data_sync_sms is an "
                 "SQLCipher database whose key was not recovered, and the user_sms and tpap_user_sms tables of "
                 "spartadata.db held no rows; AppListDB_v2, AddParamDB_v2, RuleConfigDB_v2, "
                 "VulnerabilityFoundDB_v2 and encryptsecretkey_new.xml belong to a security SDK and store "
                 "encoded values this module does not decode; VAULT.xml and Data.xml hold base64 values this "
                 "module does not decode; the other preference files hold app settings, feature flags, SDK state "
                 "and device identifiers, and 39 of the 79 files held no entries; config_db, "
                 "androidx.work.workdb, mixpanel and com.google.android.datatransport.events held configuration, "
                 "scheduled work and analytics queue rows, and AdaptiveDB and google_app_measurement_local.db "
                 "held no rows; the events of clevertap and sliceAnalyticsEvents.db are app telemetry, apart "
                 "from the App Launched events in Slice App Launches and the events with coordinates in Slice "
                 "Locations, and the profile tables of clevertap are in Slice CleverTap Profile; the WebView, "
                 "image and animation caches hold page assets and pictures; and the cached responses of other "
                 "URLs (296 of the 400 in the cache) hold app and screen configuration, reward game payloads, "
                 "home screen prompts, sign-in and PIN settings and a payment SDK token. A list entry that "
                 "stores no id and none of the reported values gives no row, and an id that is not text is shown "
                 "as its JSON text. A detail timestamp that is not ISO 8601 with a zone and a stored pair that "
                 "is not a position are left blank. Each of these is counted in the run log. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, indwin.c3.shareapp version code 1181), where this artifact gave 115 rows; "
                 "no sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": "all",
        "multiline_columns": ["Details", "Linked Transactions", "CTA Details (as stored)"],
        "artifact_icon": "credit-card",
    },
    "get_slice_rewards": {
        "name": "Slice Rewards Passbook",
        "description": "Entries of the slice app's rewards passbook, cashback and the points the app calls "
                       "monies, read from the monies/passbook JSON responses in its OkHttp response cache.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per list entry of each cached .../rewards/v1/monies/passbook response. Passbook Type "
                 "is the URL's type parameter: cashback or monies on the tested device, one cached response of "
                 "20 entries each. Entries are not merged: two entries of one response can show the same date, "
                 "title and value (2 such pairs on the tested device) and nothing stored says whether they are "
                 "one event. Cached is the response's OkHttp-Received-Millis header, the time the phone received "
                 "the list. An entry carries no time beyond Date Text, the date text stored for display; it "
                 "names no zone. Display Date is that date with its two-digit year read as 20YY. Title is the "
                 "entry's title text; on the tested device it read From fire, From credit card, Redeemed or "
                 "monies redeemed, the app's own labels, which no source found explains. Value Text is "
                 "transactionValue.text as stored, a rupee amount on cashback entries and a bare number on "
                 "monies entries, and Value is its number with no sign. State is transactionState as stored "
                 "(SUCCESS on cashback entries and completed on monies entries of the tested device). Activity "
                 "ID is the id the entry opens: the 20 cashback entries stored one, and none of those ids was "
                 "among Slice Transactions. Cache Entry is the name the two files of the cached response share "
                 "(<name>.0 for the URL and headers, <name>.1 for the body). Android User is the Android user "
                 "whose app data folder the cache was read from, taken from its path; a file in a rollback "
                 "snapshot reads as the user followed by the snapshot id. Android User held 0 on all 40 rows of "
                 "the tested device. Stored and not reported: the entry's avatar values and the type and link of "
                 "the screen it opens. An entry that stores none of the reported values gives no row and is "
                 "counted in the run log. The test fixture is synthetic. The counts in these notes come from one "
                 "private sample, the contributor's own test device (Android 16, indwin.c3.shareapp version code "
                 "1181), where this artifact gave 40 rows; no sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": "standard",
        "artifact_icon": "star",
    },
    "get_slice_spend_summaries": {
        "name": "Slice Spend Summaries",
        "description": "Monthly spend totals the slice app fetched: per category and per top payee for a month, "
                       "and the month by month trend of an account, a category or a payee, read from the "
                       "analytics JSON responses in its OkHttp response cache.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "These are totals the server computed for the app's spend analysis screens, not transactions. "
                 "Record is this module's label for the kind of row. A Month summary row is one spendItems entry "
                 "of a cached .../api/v3/analytics/spends response: Month is the response's month, the first day "
                 "of the month as stored; Account ID is the response's account id; Item Type is the entry's "
                 "itemType (CATEGORY or TOP_SPEND); Item ID is its id, a category constant or, for a top spend, "
                 "the payee's id as the app stores it (a UPI address or a name); Item is its displayName; "
                 "Percent and Label are displayPercent and label as stored. A Trend row is one month of a cached "
                 "trends response. For the all-accounts trend (.../analytics/trends) Account ID is the entry's "
                 "accountID. For the trend of a category or of a top payee "
                 "(.../analytics/<scope>/categories/<id>/trends and .../top-spends/<id>/trends) Account ID is "
                 "the scope in the URL, Item Type is categories or top-spends from the URL and Item ID is the id "
                 "in the URL. Item is then the entry's displayTitle or displayMonth. Amount Text is "
                 "displayAmount as stored and Amount is its number. There is one row per month, account, type "
                 "and id per app data directory: where several cached responses hold it the newest one's values "
                 "are shown, First Cached and Last Cached are the OkHttp-Received-Millis headers of the oldest "
                 "and the newest, and Cached Responses counts them. On the tested device there were 191 month "
                 "summary rows for 7 months (69 category rows and 122 top spend rows naming 73 payee ids) and "
                 "144 trend rows (3 accounts, 8 categories and 1 payee, 12 months each). Amount held no value on "
                 "1 row, a category entry stored with no displayAmount. Cache Entry is the name the two files of "
                 "the newest cached response holding the row share (<name>.0 for the URL and headers, <name>.1 "
                 "for the body). Android User is the Android user whose app data folder the cache was read from, "
                 "taken from its path; a file in a rollback snapshot reads as the user followed by the snapshot "
                 "id. Android User held 0 on all 335 rows of the tested device. Stored and not reported: a trend "
                 "entry's numeric amount (the number in Amount Text on 129 of the 144 entries and 1 less on the "
                 "other 15), the average 3 of the trends store, the monthlySummary display texts of the accounts "
                 "list (36), percentBar.percent, and the isEnd flags of a spends response (false for the top "
                 "spends of 7 of the 9 cached responses; no source for what it marks was found). An entry that "
                 "stores none of the reported values gives no row and is counted in the run log. A month value "
                 "that is not a date is left blank and counted there too. The test fixture is synthetic. The "
                 "counts in these notes come from one private sample, the contributor's own test device (Android "
                 "16, indwin.c3.shareapp version code 1181), where this artifact gave 335 rows; no sample data "
                 "is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "list",
    },
    "get_slice_accounts": {
        "name": "Slice Accounts and Cards",
        "description": "The customer name, card, bank account and payment mode records the slice app fetched, read "
                       "from the JSON responses in its OkHttp response cache.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Record is this module's label for where a row comes from. Customer profile: firstName and "
                 "lastName of the .../user-identity/v1/customers/profile response, joined, in Name; its profile "
                 "picture URL is not reported. Card: the .../pci/view-card-banking/api/v1/card/<type> response, "
                 "with the name on the card in Name, the card type from the URL in Type, the card number as "
                 "stored in Number, the expiry text in Expiry and state in State. That response also stores the "
                 "card's CVV, which this module does not report. Payment mode: an entry of the paymodes list of "
                 "a .../banking/pg/paymodes response, with primaryTitle in Name, gateway in Type, "
                 "bankAccountNumber in Number and referenceId in ID. Spend analytics account: an entry of the "
                 "accounts list of the .../api/v3/analytics/trends response, with displayName, type, bankName, "
                 "bankAccount and id in Name, Type, Bank Name, Number and ID; one of the three entries on the "
                 "tested device stood for all accounts together. Values are as stored, and no source for the "
                 "type and gateway values was found. There is one row per record per app data directory: First "
                 "Cached and Last Cached are the OkHttp-Received-Millis headers of the oldest and the newest "
                 "cached response holding it, and Cached Responses counts them. The balances these responses "
                 "carry are in Slice Balance Snapshots. On the tested device: 1 customer profile, 1 card, 2 "
                 "payment modes and 3 spend analytics accounts. Cache Entry is the name the two files of the "
                 "newest cached response holding the record share (<name>.0 for the URL and headers, <name>.1 "
                 "for the body). Android User is the Android user whose app data folder the cache was read from, "
                 "taken from its path; a file in a rollback snapshot reads as the user followed by the snapshot "
                 "id. Android User held 0 on all 7 rows of the tested device. Stored and not reported: a payment "
                 "mode's isSelected and onboard flags, and the masked forms of the card number and CVV. These "
                 "responses hold no email address or phone number; Slice CleverTap Profile reports the ones "
                 "stored in the app's clevertap database. An entry that stores none of the reported values gives "
                 "no row and is counted in the run log. The test fixture is synthetic. The counts in these notes "
                 "come from one private sample, the contributor's own test device (Android 16, "
                 "indwin.c3.shareapp version code 1181), where this artifact gave 7 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "get_slice_balances": {
        "name": "Slice Balance Snapshots",
        "description": "Account balances as the slice app received them over time, read from the JSON responses in "
                       "its OkHttp response cache.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per balance per cached response. Cached is the response's OkHttp-Received-Millis "
                 "header, the time the phone received that balance; nothing stored says when the server computed "
                 "it. Rows whose Balance Of reads bottomNavData.savingsAccount come from "
                 ".../discovery/v1/collectrequest responses: Balance is the balance number stored there and "
                 "Balance Text its balanceText, an abbreviated amount on the tested device. The other rows are "
                 "the entries of the paymodes list of .../banking/pg/paymodes responses that store a "
                 "currentBalance: Balance is that number, Balance Text the entry's secondaryTitle and Balance Of "
                 "its primaryTitle, with gateway and bankAccountNumber as stored; an entry with no "
                 "currentBalance is left to Slice Accounts and Cards. No unit is stored with the numbers; the "
                 "texts beside them show a rupee sign. On the tested device 18 rows came from the first kind of "
                 "response and 4 from the second. Pay Button Text is metaData.ctaTxt of the paymodes response, "
                 "as stored; on the tested device each of the 4 read Pay followed by a rupee amount, and no "
                 "source found says what that amount is. Cache Entry is the name the two files of the cached "
                 "response share (<name>.0 for the URL and headers, <name>.1 for the body). Android User is the "
                 "Android user whose app data folder the cache was read from, taken from its path; a file in a "
                 "rollback snapshot reads as the user followed by the snapshot id. Android User held 0 on all 22 "
                 "rows of the tested device. Stored and not reported: the other metaData texts and flags of a "
                 "paymodes response, an entry's isSelected and onboard flags, and the mqttQueryParamEnabled, "
                 "pendingRequestPollingTime and showAccountBalanceNavbar settings of a collectrequest response. "
                 "An entry that stores none of the reported values gives no row and is counted in the run log. "
                 "The test fixture is synthetic. The counts in these notes come from one private sample, the "
                 "contributor's own test device (Android 16, indwin.c3.shareapp version code 1181), where this "
                 "artifact gave 22 rows; no sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "get_slice_account_screens": {
        "name": "Slice Cached Account Screens",
        "description": "The text of the account screens the slice app kept in its OkHttp response cache: savings "
                       "account, deposit, credit, card and reward redemption screens, one row per cached screen.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "The app draws these screens from JSON the server sends, which nests each text in layout "
                 "objects with no field name for what it means, so this artifact reports a screen's texts and "
                 "not columns. Screen is the URL path and URL Query its query, as stored. Screen Text lists "
                 "every string stored under a text or displayText key of the response, in stored order, one per "
                 "line; an object that holds one key text and one value text gives one line as key: value. Every "
                 "such text is listed, whatever part of the screen it belongs to, and a line of asterisks stored "
                 "beside an amount (5 on the tested device) is reported as stored. Screens read: "
                 ".../api/v1/savings/details and savings/home, .../api/v1/deposits, deposits/home and "
                 "deposits/<id>, .../lending/credit/home and lending/cc-product-profile, "
                 ".../firefly-banking/api/v1/card and card/<id>/spendLimits, and "
                 ".../rewards/v1/monies/redeem-options. On the tested device the 64 texts of the savings details "
                 "screen included a 15-digit number, two 11-character codes and a UPI address, and the deposit "
                 "screen gave 9 key: value lines such as Created on, Interest rate, Maturity date and Deposit "
                 "ID. Cached is the response's OkHttp-Received-Millis header, the time the phone received the "
                 "screen. One row per cached response: 12 on the tested device, for 10 different paths. Cache "
                 "Entry is the name the two files of the cached response share (<name>.0 for the URL and "
                 "headers, <name>.1 for the body). Android User is the Android user whose app data folder the "
                 "cache was read from, taken from its path; a file in a rollback snapshot reads as the user "
                 "followed by the snapshot id. Android User held 0 on all 12 rows of the tested device. Values "
                 "stored under other keys are not listed: identifiers, layout settings, navigation targets and, "
                 "in the card screens, rawData.limitName and rawData.status. The test fixture is synthetic. The "
                 "counts in these notes come from one private sample, the contributor's own test device (Android "
                 "16, indwin.c3.shareapp version code 1181), where this artifact gave 12 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": "standard",
        "multiline_columns": ["Screen Text"],
        "artifact_icon": "file-text",
    },
    "get_slice_saved_payees": {
        "name": "Slice Saved Payees",
        "description": "The payees listed in the UPI recommendation JSON responses in the slice app's OkHttp "
                       "response cache, favourites included.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per entry of the sections of a cached "
                 ".../upi-recommendation/upi-rec/recommendation/<version> response. Section is the section's "
                 "title and Type the entry's type, as stored. On the tested device the FAVOURITE section held 9 "
                 "entries of type BENEFICIARY, and the QUICK PAY section held 3 entries of types MOBILE_NUMBER, "
                 "BANK and SELF that stored an id, a title and a label but no VPA, UPI number or contact. Title "
                 "and Label are displayDetail.displayTitle and displayLabel. VPA, UPI Number and Mode join the "
                 "vpa, upiNumber and mode values of the entry's transactionPreference list. Contact Name, "
                 "Contact Number and Local Contact are contactInfo.name, number and isLocalContact as stored; "
                 "Local Contact read true on the 3 entries that stored a contact name and number and false on "
                 "the other 9, and no source for what sets it was found. Payee ID is the entry's id. There is "
                 "one row per section, type and id per app data directory: where several cached responses hold "
                 "it the newest one's values are shown, First Cached and Last Cached are the "
                 "OkHttp-Received-Millis headers of the oldest and the newest, and Cached Responses counts them. "
                 "First Cached held one value on all 12 rows of the tested device, where the older of the two "
                 "cached responses listed every entry. Cache Entry is the name the two files of the newest "
                 "cached response holding the row share (<name>.0 for the URL and headers, <name>.1 for the "
                 "body). Android User is the Android user whose app data folder the cache was read from, taken "
                 "from its path; a file in a rollback snapshot reads as the user followed by the snapshot id. "
                 "Android User held 0 on all 12 rows of the tested device. Stored and not reported: "
                 "contactInfo.localContact, displayDetail.alpha and the entry's image values. An entry that "
                 "stores none of the reported values gives no row and is counted in the run log. The test "
                 "fixture is synthetic. The counts in these notes come from one private sample, the "
                 "contributor's own test device (Android 16, indwin.c3.shareapp version code 1181), where this "
                 "artifact gave 12 rows; no sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "get_slice_subscriptions": {
        "name": "Slice Autopay",
        "description": "The entries of the app's autopay list, from the activesubscriptions JSON response in the "
                       "slice app's OkHttp response cache: title, amount, next execution text and subscription id.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per entry of the subscriptions list of each cached "
                 ".../subscriptions/v1/activesubscriptions response. The endpoint calls the entries "
                 "subscriptions, and Page Title, the response's pageTitle, read autopay on both rows of the "
                 "tested device. Nothing stored in the response says how an entry is paid. The contributor, "
                 "whose test device this is, identifies the entries as UPI AutoPay mandates, and the app's "
                 "cached configuration holds a UPI AutoPay error message. The Subscription ID of 1 of the 2 "
                 "entries equalled the screenId that the Autopay item of the cached credit card profile response "
                 "(.../lending/cc-product-profile) links to. Cached is the response's OkHttp-Received-Millis "
                 "header, the time the phone received the list. Title, Amount Text (amount), Next Execution "
                 "(nextExecutionDate.text) and Subscription ID are as stored. Amount is the number after the "
                 "rupee sign in Amount Text and is blank when that text holds no amount (1 of the 2 rows on the "
                 "tested device). Next Execution is a text, not a date. paymentInstrument and status.text were "
                 "empty strings on both entries and are not reported. Also stored and not reported: "
                 "listItemType, icon and colour values, the response's hasCompletedSubscriptions and "
                 "shouldShowSetupCTA, and the showPaused parameter of the request URL. Cache Entry is the name "
                 "the two files of the cached response share (<name>.0 for the URL and headers, <name>.1 for the "
                 "body). Android User is the Android user whose app data folder the cache was read from, taken "
                 "from its path; a file in a rollback snapshot reads as the user followed by the snapshot id. "
                 "Android User held 0 on both rows of the tested device. An entry that stores none of the "
                 "reported values gives no row and is counted in the run log. The test fixture is synthetic. The "
                 "counts in these notes come from one private sample, the contributor's own test device (Android "
                 "16, indwin.c3.shareapp version code 1181), where this artifact gave 2 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/indwin.c3.shareapp/cache/http-cache/*.[01]',),
        "output_types": "standard",
        "artifact_icon": "calendar",
    },
    "get_slice_locations": {
        "name": "Slice Locations",
        "description": "Positions the slice app recorded: the rows of user_location in spartadata.db, and the "
                       "events with coordinates in its CleverTap and sliceAnalyticsEvents.db stores, App "
                       "Launched events apart.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per stored position, from three tables that Record Source names. spartadata.db "
                 "user_location: Timestamp is the date column, epoch milliseconds stored as text (created_at "
                 "equalled it to the second on all 123 rows of the tested device and is not reported), and Row "
                 "Updated is updated_at. Accuracy, Altitude and Speed are as stored, with no unit stored; Speed "
                 "read 0.0 on 109 of the 123 rows. Session ID is session_id (an event row shows the session_id "
                 "of its own values, an empty string on the 5 event rows of the tested device). Sync Status is "
                 "sync_status as stored (completed, and in_progress on 1 row); no source for its values was "
                 "found. User Row ID is user_id, which the table's own definition ties to slice_user, and User "
                 "UUID is that row's uuid (1 row belonged to a user row whose uuid is an empty string). Nothing "
                 "stored says what makes the app record a position. clevertap events: the events whose evtData "
                 "holds a Latitude and Longitude pair or a latitude and longitude pair, except those named App "
                 "Launched, whose pair is not shown to be a position at the time of the event and which Slice "
                 "App Launches reports; Timestamp is the row's created_at, epoch milliseconds, Event is evtName "
                 "and Accuracy is evtData.accuracy where stored. sliceAnalyticsEvents.db analytics_events: the "
                 "rows whose properties hold a latitude and longitude pair; Timestamp is the row's timestamp, "
                 "epoch milliseconds, and Event is event_name. An event with no coordinate pair is not reported. "
                 "A pair is kept only when both values are numbers in range. A position can be stored in more "
                 "than one of the tables; rows are not merged. On the tested device: 123 user_location rows, 2 "
                 "CleverTap events and 3 analytics_events rows, all 5 named geo_location_fetched. Android User "
                 "is the Android user whose app data folder the database was read from, taken from its path; a "
                 "file in a rollback snapshot reads as the user followed by the snapshot id. Android User held 0 "
                 "on all 128 rows of the tested device. Stored and not reported: last_synced_at (empty on all "
                 "123 rows) and deleted (0 on all 123 rows) of user_location; name, created_at, updated_at and "
                 "deleted of slice_user (name equalled uuid on both of its rows); the other values of an event "
                 "(for geo_location_fetched: has_accuracy, time_taken, networkType and device and app "
                 "identifiers); and the keys CleverTap stores beside an event (ep, s, pg, f, lsl, dsync), of "
                 "which ep equalled created_at in seconds on both CleverTap rows. A stored time or coordinate "
                 "pair that could not be read is left blank, an event row that holds no JSON object is left out, "
                 "and each is counted in the run log. The test fixture is synthetic. The counts in these notes "
                 "come from one private sample, the contributor's own test device (Android 16, "
                 "indwin.c3.shareapp version code 1181), where this artifact gave 128 rows; no sample data is "
                 "recorded for it.",
        "paths": (
            '*/indwin.c3.shareapp/databases/spartadata.db*',
            '*/indwin.c3.shareapp/databases/clevertap*',
            '*/indwin.c3.shareapp/databases/sliceAnalyticsEvents.db*',
        ),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
    "get_slice_app_launches": {
        "name": "Slice App Launches",
        "description": "The App Launched events in the slice app's CleverTap store: the time of each, the "
                       "coordinate pair stored with it and the network values stored with it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-30",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per event named App Launched in the events table of the clevertap database, which its "
                 "name and layout tie to the CleverTap analytics SDK. Timestamp is the row's created_at, epoch "
                 "milliseconds; the event's own ep value equalled it in seconds on all 18 rows of the tested "
                 "device. Latitude and Longitude are evtData.Latitude and evtData.Longitude, kept only when both "
                 "are numbers in range. No source found says when that pair was taken, and it is not shown to be "
                 "a position at the time of the launch: on the tested device 6 of the 18 events stored the same "
                 "pair as the launch before, 1 to 93 minutes earlier. For that reason this artifact writes no "
                 "map output, and Slice Locations leaves these events out. wifi, BluetoothEnabled, Radio, "
                 "Carrier and Version are the values of those evtData keys, as stored; no source for what sets "
                 "them was read. On the tested device wifi read true on 4 rows and false on 14, BluetoothEnabled "
                 "true on 12 and false on 6, Radio 4G on 17 and 5G on 1, and Version two values. Carrier held "
                 "one value on all 18 rows. Android User is the Android user whose app data folder the database "
                 "was read from, taken from its path; a file in a rollback snapshot reads as the user followed "
                 "by the snapshot id. Android User held 0 on all 18 rows of the tested device. Stored and not "
                 "reported: the device make and model, OS and SDK versions, app build, screen and locale values "
                 "and flags of evtData, and the keys CleverTap stores beside it (s, pg, f, lsl, dsync, pai). The "
                 "other rows of the events table are app telemetry and rows with no event name. The 18 events of "
                 "the tested device span 3 days, and the table is not shown to be a full history of launches. A "
                 "stored time or coordinate pair that could not be read is left blank, an event row that holds "
                 "no JSON object is left out, and each is counted in the run log. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, indwin.c3.shareapp version code 1181), where this artifact gave 18 rows; no "
                 "sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/databases/clevertap*',),
        "output_types": "standard",
        "artifact_icon": "play",
    },
    "get_slice_clevertap_profile": {
        "name": "Slice CleverTap Profile",
        "description": "The user profile in the slice app's CleverTap store: the identity, email address, phone "
                       "number and device values stored there, with the time of each update.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-30",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "Read from two tables of the clevertap database, which its name and layout tie to the CleverTap "
                 "analytics SDK; Record Source names the table. userProfiles: one row per stored profile, with "
                 "its _id, a text key, in Row ID and no time. profileEvents: one row per stored profile update, "
                 "the values under its profile key, with Timestamp from the row's created_at, epoch "
                 "milliseconds. Identity, Email, Phone, Device ID, App Version, Device Info, Carrier, cc, Time "
                 "Zone and ct_optout are the values of the keys Identity, email, phone, device_id, app_version, "
                 "device_info, Carrier, cc, tz and ct_optout, as stored; a key an update does not store is "
                 "blank. No source for what the app puts in Identity or device_id was read. On the tested device "
                 "userProfiles held 1 row and profileEvents 99 rows over about 11 days: 17 of the updates stored "
                 "an Identity, email, phone, device_id, app_version and device_info, each with the one value the "
                 "userProfiles row also holds (app_version had two values), and the Identity was not a uuid of "
                 "spartadata.db's slice_user. Every update stored a Carrier, cc and tz: Time Zone read one zone "
                 "on 98 updates and another on 1, Carrier two values, and cc one value. ct_optout read false on "
                 "the 80 rows storing it. Android User is the Android user whose app data folder the database "
                 "was read from, taken from its path; a file in a rollback snapshot reads as the user followed "
                 "by the snapshot id. Android User held 0 on all 100 rows of the tested device. Stored and not "
                 "reported: the keys CleverTap stores beside each update (s, pg, f, lsl, dsync, ep, type). A row "
                 "that holds no JSON object is left out, a stored time that could not be read is left blank, and "
                 "each is counted in the run log. The test fixture is synthetic. The counts in these notes come "
                 "from one private sample, the contributor's own test device (Android 16, indwin.c3.shareapp "
                 "version code 1181), where this artifact gave 100 rows; no sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/databases/clevertap*',),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "get_slice_installed_apps": {
        "name": "Slice Installed Apps List",
        "description": "The list of installed packages the slice app recorded in spartadata.db "
                       "(user_installed_application): app name, package, version, install and update times.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "One row per row of user_installed_application; a unique index of the table allows one row per "
                 "package and user row. First Install Time and Last Update Time are first_install_time and "
                 "last_updated_time, epoch milliseconds stored as text. Recorded and Row Updated are created_at "
                 "and updated_at, epoch milliseconds. App Name, Package, Version Name, Version Code, Enabled "
                 "(app_enabled), Installer Package (installer_package_name), Source Directory (src_dir), Target "
                 "SDK, Min SDK and Permissions are as stored; Installer Package held a value on 28 rows and "
                 "Permissions on 25 rows of the tested device. Sync Status held completed on all 1,091 rows. "
                 "deleted_by_user held 0 on all 1,091 rows and Deleted held 0 on all 1,091 rows; no source for "
                 "what sets them was found, so a 0 is not evidence that a package is still installed. User Row "
                 "ID is user_id, which the table's own definition ties to slice_user, and User UUID is that "
                 "row's uuid. On the tested device user row 1 had 581 rows, recorded at 41 different times, and "
                 "user row 2, whose uuid is an empty string, had 510 rows recorded at one time; 509 packages "
                 "were listed under both and 582 different packages in all. The list is the app's own record: "
                 "compare it with the system's package list to see what was installed when the app looked and is "
                 "not now. Android User is the Android user whose app data folder the database was read from, "
                 "taken from its path; a file in a rollback snapshot reads as the user followed by the snapshot "
                 "id. Android User held 0 on all 1,091 rows of the tested device. last_synced_at was empty on "
                 "all 1,091 rows and is not reported. A stored time that is not a number is left blank and "
                 "counted in the run log. The test fixture is synthetic. The counts in these notes come from one "
                 "private sample, the contributor's own test device (Android 16, indwin.c3.shareapp version code "
                 "1181), where this artifact gave 1,091 rows; no sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/databases/spartadata.db*',),
        "output_types": "standard",
        "artifact_icon": "package",
    },
    "get_slice_contacts": {
        "name": "Slice Synced Contacts",
        "description": "The phone numbers, email addresses and postal addresses of contacts the slice app recorded "
                       "in spartadata.db, one row per name and value with the times it was recorded.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Read from user_contact_phone, user_contact_email and user_contact_address; Kind is this "
                 "module's label for the table. The tables hold many rows for one contact value (22,876 phone "
                 "rows on the tested device), so this artifact gives one row per user row, name and value, and "
                 "Copies is the number of table rows behind it. Values are not normalised: a number written two "
                 "ways gives two rows. A row with no value is reported by itself. First Recorded and Last "
                 "Recorded are the smallest and the largest created_at of those rows, epoch milliseconds. Last "
                 "Row Update is the largest updated_at of those rows, epoch milliseconds: it was later than Last "
                 "Recorded on all 1,204 rows of the tested device, and no source for what updates a row was "
                 "found. System Last Updated is the largest system_last_updated_time, epoch milliseconds stored "
                 "as text; it was not compared with the phone's contacts database here. System Contact IDs, "
                 "Starred and Sync Status list the different system_contact_id, starred and sync_status values "
                 "of those rows, as stored. deleted_by_user held 0 on all 1,204 rows and Deleted held 0 on all "
                 "1,204 rows; no source for what sets them was found. User Row ID is user_id, which the table's "
                 "own definition ties to slice_user, and User UUID is that row's uuid: User Row ID held 1 on all "
                 "1,204 rows and User UUID held one value on all 1,204 rows of the tested device. No source says "
                 "whether a row was sent to a server. On the tested device: 1,154 phone rows from 22,876 table "
                 "rows, 34 email rows from 825 and 16 address rows from 302. Android User is the Android user "
                 "whose app data folder the database was read from, taken from its path; a file in a rollback "
                 "snapshot reads as the user followed by the snapshot id. Android User held 0 on all 1,204 rows "
                 "of the tested device. last_synced_at was empty on every row of the three tables and is not "
                 "reported. A stored time that is not a number is left out of the group's times and counted in "
                 "the run log. The test fixture is synthetic. The counts in these notes come from one private "
                 "sample, the contributor's own test device (Android 16, indwin.c3.shareapp version code 1181), "
                 "where this artifact gave 1,204 rows; no sample data is recorded for it.",
        "paths": ('*/indwin.c3.shareapp/databases/spartadata.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "get_slice_saved_images": {
        "name": "Slice Saved Images",
        "description": "Lists the images the slice app saved in its files folder under names starting JPEG_, and "
                       "shows each one.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per file named JPEG_<date>_<time>_<number>.jpg in files/. On the tested device the 15 "
                 "files held PNG data despite the name and were pictures of payment receipts, payment QR codes "
                 "and promotional cards, the kind the app offers to share; nothing stored says whether a file "
                 "was shared, and no stored record ties a picture to a transaction. Name Time is the "
                 "yyyyMMdd_HHmmss part of the file name written as text. It names no zone and is not converted: "
                 "on the tested device it read 5 hours 30 minutes ahead of the modification time, in UTC, that "
                 "the extraction recorded for each of the 15 files. The file's modification time is not read. "
                 "Android User is the Android user whose app data folder the file was read from, taken from its "
                 "path; a file in a rollback snapshot reads as the user followed by the snapshot id. Android "
                 "User held 0 on all 15 rows of the tested device. The test fixture is synthetic. The counts in "
                 "these notes come from one private sample, the contributor's own test device (Android 16, "
                 "indwin.c3.shareapp version code 1181), where this artifact gave 15 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/indwin.c3.shareapp/files/JPEG_*.jpg',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "image",
    },
}

import collections
import datetime
import gzip
import json
import math
import os
import re
import zlib
from urllib.parse import parse_qsl, unquote, urlsplit

from scripts.artifacts.life360ApiCache import _read_entry
from scripts.artifacts.storagePathViews import canonical_path, store_user, unique_files
from scripts.ilapfuncs import (artifact_processor, check_in_media, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc, null_absent_columns)

_ENTRY = re.compile(r'^([0-9a-f]{32})\.([01])$')
# OkHttp writes the time a response arrived as a pseudo-header, prefixed "OkHttp" by the library an
# app bundles and "X-Android" by the copy inside the Android framework (see life360ApiCache.py).
_RECEIVED = ('okhttp-received-millis', 'x-android-received-millis')

_DETAIL = re.compile(r'/api/v3/activities/([^/]+)$')
_ACTIVITY_LIST = re.compile(r'/api/v3/analytics/[^/]+/(categories|top-spends)/([^/]+)/activities$')
_SAVINGS_PASSBOOK = re.compile(r'/api/v1/savings/passbook$')
_BILL_STATUS = re.compile(r'/bbps/payments/intent/([^/]+)/status$')
_TRANSACTIONS = re.compile('|'.join(pattern.pattern for pattern in (
    _DETAIL, _ACTIVITY_LIST, _SAVINGS_PASSBOOK, _BILL_STATUS)))
_REWARDS_PASSBOOK = re.compile(r'/rewards/v1/monies/passbook$')
_SPENDS = re.compile(r'/api/v3/analytics/spends$')
_TRENDS = re.compile(r'/api/v3/analytics/(?:trends|[^/]+/(categories|top-spends)/([^/]+)/trends)$')
_SPEND_SUMMARIES = re.compile(f'{_SPENDS.pattern}|{_TRENDS.pattern}')
_PROFILE = re.compile(r'/user-identity/v1/customers/profile$')
_CARD = re.compile(r'/pci/view-card-banking/api/v1/card/([^/]+)$')
_ALL_TRENDS = re.compile(r'/api/v3/analytics/trends$')
_PAYMODES = re.compile(r'/banking/pg/paymodes$')
_ACCOUNTS = re.compile('|'.join(pattern.pattern for pattern in (_PROFILE, _CARD, _ALL_TRENDS, _PAYMODES)))
_NAVIGATION = re.compile(r'/non-banking/discovery/v1/collectrequest$')
_BALANCES = re.compile(f'{_NAVIGATION.pattern}|{_PAYMODES.pattern}')
_SCREENS = re.compile(
    r'/(?:druid/api/v1/(?:savings/(?:details|home)|deposits(?:/[^/]+)?)'
    r'|sahukar/api/v1/lending/(?:credit/home|cc-product-profile)'
    r'|firefly-banking/api/v1/card(?:/[^/]+/spendLimits)?'
    r'|rewards/v1/monies/redeem-options)$')
_PAYEES = re.compile(r'/upi-recommendation/upi-rec/recommendation/[^/]+$')
_SUBSCRIPTIONS = re.compile(r'/subscriptions/v1/activesubscriptions$')

_ISO = re.compile(r'^(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d):(\d\d)(?:\.(\d{1,9}))?(Z|[+-]\d\d:?\d\d)$')
_MONTHS = ('jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec')
_DISPLAY_DATE = re.compile(r"(?<!\d)(\d{1,2}) ([A-Za-z]{3})[a-z]* ['\u2019]?(\d{4}|\d{2})(?!\d)")
_RUPEES = re.compile(r'\u20b9\s*([0-9][0-9,]*(?:\.[0-9]+)?)')
_PLAIN_NUMBER = re.compile(r'^[+-]?\s*([0-9][0-9,]*(?:\.[0-9]+)?)$')
_NAME_TIME = re.compile(r'^JPEG_(\d{4})(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)_')
# The keys under which the app's server-driven screens store the text of a label.
_SCREEN_TEXT_KEYS = ('text', 'displayText')


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


def _with_log(db_path):
    """A database and, when it was found beside it, its write-ahead log, which a read applies."""
    return [db_path, db_path + '-wal'] if os.path.isfile(db_path + '-wal') else [db_path]


def _files(context, name):
    """The kept storage view of every found file named ``name`` (sidecars left out)."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) == name]


def _log_unread(artifact, unread):
    """Log how many stored values an artifact could not read, by kind, when there are any."""
    found = ', '.join(f'{count} {what}' for what, count in sorted(unread.items()) if count)
    if found:
        logfunc(f'Slice: {artifact} - stored values not read: {found}')


def _blank(values):
    """True when none of ``values`` holds anything."""
    return all(value in (None, '', ('', '')) for value in values)


def _epoch(value):
    """A stored epoch as a number: an int, a float or decimal digits as text. None for anything
    else and for a value that is not above 0."""
    if isinstance(value, str) and value.strip().isdecimal():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        return None
    return value


def _utc(value, unit=1000, unread=None):
    """A UTC datetime from an epoch value in milliseconds (or seconds with unit=1), or ''.

    A stored value other than nothing and 0 that gives no time is counted in ``unread``.
    """
    epoch = _epoch(value)
    moment = ''
    if epoch is not None:
        try:
            moment = datetime.datetime.fromtimestamp(epoch / unit, datetime.timezone.utc)
        except (OverflowError, OSError, ValueError):
            pass
    if moment == '' and unread is not None and value not in (None, '', 0, '0'):
        unread['times'] += 1
    return moment


def _iso_utc(text):
    """A UTC datetime from ISO 8601 text that names its zone, or ''."""
    match = _ISO.match(text.strip()) if isinstance(text, str) else None
    if not match:
        return ''
    year, month, day, hour, minute, second = (int(part) for part in match.groups()[:6])
    micro = int((match.group(7) or '0')[:6].ljust(6, '0'))
    zone = match.group(8)
    offset = datetime.timedelta()
    if zone != 'Z':
        digits = zone[1:].replace(':', '')
        offset = datetime.timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
        if zone[0] == '-':
            offset = -offset
    try:
        moment = datetime.datetime(year, month, day, hour, minute, second, micro, tzinfo=datetime.timezone.utc)
        return moment - offset
    except (ValueError, OverflowError):
        return ''


def _display_date(text):
    """The date a display text such as "9 Apr '26, 4:05 pm" shows, as YYYY-MM-DD, or ''.

    A two-digit year is read as 20YY. The text names no zone and none is applied.
    """
    match = _DISPLAY_DATE.search(text) if isinstance(text, str) else None
    if not match or match.group(2).lower() not in _MONTHS:
        return ''
    year = int(match.group(3))
    try:
        return datetime.date(year + 2000 if year < 100 else year, _MONTHS.index(match.group(2).lower()) + 1,
                             int(match.group(1))).isoformat()
    except ValueError:
        return ''


def _amount(text):
    """The number a display amount shows: the one after a rupee sign, or the whole text when it is
    a number. The sign is not kept. '' when there is none."""
    if isinstance(text, bool):
        return ''
    if isinstance(text, (int, float)):
        return text if math.isfinite(text) else ''
    if not isinstance(text, str):
        return ''
    match = _RUPEES.search(text) or _PLAIN_NUMBER.match(text.strip())
    if not match:
        return ''
    number = float(match.group(1).replace(',', ''))
    return number if math.isfinite(number) else ''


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


def _point(latitude, longitude, unread=None):
    """(latitude, longitude) for report cells: both '' unless the stored pair is two numbers in range.

    A pair that stores something and is left blank is counted in ``unread``.
    """
    lat, lon = _number(latitude), _number(longitude)
    if lat is None or lon is None or not -90 <= lat <= 90 or not -180 <= lon <= 180:
        if unread is not None and not _blank((latitude, longitude)):
            unread['coordinate pairs'] += 1
        return '', ''
    return lat, lon


def _dig(value, *keys):
    """The value at a path of object keys and list positions, or None when the path is not there."""
    for key in keys:
        if isinstance(value, dict):
            value = value.get(key)
        elif isinstance(value, list) and isinstance(key, int) and -len(value) <= key < len(value):
            value = value[key]
        else:
            return None
    return value


def _dicts(value):
    """The objects of a stored list; nothing when it is not a list."""
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def _joined(*parts):
    return ' | '.join(str(_value(part)) for part in parts if part not in (None, ''))


def _json(text):
    """The JSON value stored in ``text``, or None when it is empty or not JSON."""
    if not text or not isinstance(text, str):
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def _cache_entries(context):
    """{cache folder: {entry key: {'0': path, '1': path}}} of the found OkHttp cache files.

    A folder is keyed by its storage-view canonical path, so the two files of an entry pair up when
    they were staged from two spellings of one folder, and two app data directories stay apart.
    """
    caches = {}
    for path in unique_files(context):
        path = str(path)
        match = _ENTRY.match(os.path.basename(path))
        if not match or os.path.isdir(path):
            continue
        folder = canonical_path(context.get_relative_path(os.path.dirname(path)))[0]
        caches.setdefault(folder, {}).setdefault(match.group(1), {})[match.group(2)] = path
    return caches


def _body(path, headers):
    """The JSON value of an entry's body file, gunzipped when the response says gzip, or None."""
    if not path:
        return None
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
        if headers.get('content-encoding', '').lower() == 'gzip':
            data = gzip.decompress(data)
        return json.loads(data.decode('utf-8'))
    except (OSError, EOFError, ValueError, zlib.error):
        return None


def _responses(context, pattern):
    """The cached responses whose URL path matches ``pattern`` and whose body is JSON, oldest first
    within each cache folder.

    Each is a dict: folder (the cache folder's key), entry (the name the entry's files share), file
    and body_file (its .0 and .1 files), user (the Android user the .0 file's path names), path and
    query (of the URL, percent-decoded), received (UTC datetime or ''), order (the received
    milliseconds) and body (the JSON value).
    """
    found = []
    unread = 0
    for folder, entries in sorted(_cache_entries(context).items()):
        for key, files in sorted(entries.items()):
            if '0' not in files:
                continue
            entry = _read_entry(files['0'])
            if entry is None:
                unread += 1
                continue
            url, _status, headers = entry
            try:
                parts = urlsplit(url)
            except ValueError:
                unread += 1
                continue
            path = unquote(parts.path)
            if not pattern.search(path):
                continue
            body = _body(files.get('1'), headers)
            if body is None:
                unread += 1
                continue
            received = next((headers[name] for name in _RECEIVED if name in headers), '')
            found.append({
                'folder': folder, 'entry': key, 'file': files['0'], 'body_file': files['1'],
                'user': store_user(context.get_relative_path(files['0'])), 'path': path,
                'query': unquote(parts.query),
                'parameters': dict(parse_qsl(parts.query)), 'received': _utc(received),
                'order': int(received) if received.isdecimal() else 0, 'body': body,
            })
    if unread:
        logfunc(f'Slice: {unread} cache entries were not read (no readable URL, or no JSON body)')
    found.sort(key=lambda response: (response['folder'], response['order'], response['file']))
    return found


def _merge_key(key, records):
    """``key`` for an item that carries its id; a key of its own for one whose last part, the id, is
    missing, so that two items without an id are never reported as one. A part stored as an object
    or a list is keyed by its JSON text."""
    key = tuple(_value(part) if isinstance(part, (dict, list)) else part for part in key)
    return key if key[-1] not in (None, '') else (*key, len(records))


def _sources(responses):
    """Both files of every response: the .0 file holds its URL and times, the .1 file its values."""
    return '\n'.join(dict.fromkeys(
        path for response in responses for path in (response['file'], response['body_file'])))


def _leaves(value, name=''):
    """(dotted key, value) of every value stored under an object, in stored order."""
    if isinstance(value, dict):
        for key, child in value.items():
            yield from _leaves(child, f'{name}.{key}' if name else str(key))
    elif isinstance(value, list):
        for child in value:
            yield from _leaves(child, name)
    elif value not in (None, ''):
        yield name, value


def _detail_values(activity, unread):
    sections = activity.get('sections')
    summary = _dig(sections, 'summaryDetails')
    summary = summary if isinstance(summary, dict) else {}
    extra = activity.get('additionalDetails')
    extra = extra if isinstance(extra, dict) else {}
    receipt = activity.get('shareReceiptData')
    receipt = receipt if isinstance(receipt, dict) else {}
    cta = activity.get('cta')
    cta = cta if isinstance(cta, dict) else {}
    timestamp = _iso_utc(extra.get('timestamp'))
    if timestamp == '' and extra.get('timestamp') not in (None, ''):
        unread['activity timestamps'] += 1
    return {
        'timestamp': timestamp,
        'time_text': summary.get('sublabel'),
        'heading': summary.get('heading'),
        'label': summary.get('label'),
        'amount_text': activity.get('formattedAmount'),
        'status': extra.get('activityStatus'),
        'type': activity.get('activityType'),
        'category': _dig(sections, 'categoryDetails', 'text'),
        'classification': activity.get('classificationKey'),
        'note': summary.get('notes'),
        'transaction_id': activity.get('transactionId'),
        'details': '\n'.join(
            _joined(item.get('nameText'), item.get('subText'), item.get('amount'), item.get('activityId'))
            for item in _dicts(_dig(sections, 'displayDetails', 'items'))),
        'payee_name': receipt.get('payeeName'),
        'payee_account': receipt.get('payeeAccountId'),
        'payer_account': receipt.get('payerAccountId'),
        'rrn': receipt.get('rrn'),
        'payment_source': receipt.get('source'),
        'point': _point(_dig(sections, 'geoTagDetails', 'latitude'), _dig(sections, 'geoTagDetails', 'longitude'),
                        unread),
        'linked': '\n'.join(_joined(item.get('entity'), item.get('text'), item.get('activityId'))
                            for item in _dicts(activity.get('referenceTransactions'))),
        # getHelpDetails holds the label of a help button and no value of the transaction
        'cta': '\n'.join(f'{key}: {_value(value)}' for name, child in cta.items() if name != 'getHelpDetails'
                         for key, value in _leaves(child, str(name))),
    }


def _list_items(value):
    """Every list entry of a server-driven screen: the objects that hold transactionDetails."""
    if isinstance(value, dict):
        if isinstance(value.get('transactionDetails'), dict):
            yield value
        else:
            for child in value.values():
                yield from _list_items(child)
    elif isinstance(value, list):
        for child in value:
            yield from _list_items(child)


def _item_activity_id(item):
    return _dig(item, 'action', 'onClick', 'deeplink', 'payload', 'data', 'activityId')


_KIND_ORDER = ('Activity detail', 'Bill payment status', 'Spend list', 'Savings passbook')


def _transaction_records(responses, unread):
    """{(cache folder, activity id): record} merged from every response that names the activity."""
    records = {}

    def add(response, activity_id, kind, values):
        # an id that is not text is kept as its text
        if not isinstance(activity_id, str):
            activity_id = '' if activity_id is None else str(_value(activity_id))
        if activity_id == '' and _blank(values.values()):
            unread['entries with no id and no value'] += 1
            return
        # an entry stored with no activity id gets a row of its own, never merged with another
        record = records.setdefault(_merge_key((response['folder'], activity_id), records),
                                    {'kinds': {}, 'first': response, 'files': set()})
        # responses come oldest first, so the newest response of a kind supplies its values
        record['kinds'][kind] = (values, response)
        record['last'] = response
        record['files'].add(response['file'])

    for response in responses:
        path, body = response['path'], response['body']
        if _DETAIL.search(path):
            activity = _dig(body, 'data', 'activity')
            if isinstance(activity, dict):
                add(response, activity.get('activityId') or _DETAIL.search(path).group(1), _KIND_ORDER[0],
                    _detail_values(activity, unread))
        elif _BILL_STATUS.search(path):
            info = _dig(body, 'data', 'displayInformation')
            if isinstance(info, dict):
                add(response, _dig(info, 'redirectionCTA', 'action', 'screenId'), _KIND_ORDER[1], {
                    'time_text': info.get('transactionTime'), 'heading': info.get('header'),
                    'label': info.get('subHeader'), 'amount_text': info.get('header'),
                    'status': _dig(body, 'data', 'status'),
                    'details': '\n'.join(_joined(item.get('title'), item.get('message'))
                                         for item in _dicts(info.get('details'))),
                })
        elif _ACTIVITY_LIST.search(path):
            for item in _dicts(_dig(body, 'data', 'activities')):
                spend = item.get('spendDetails')
                spend = spend if isinstance(spend, dict) else {}
                add(response, item.get('id'), _KIND_ORDER[2], {
                    'time_text': spend.get('displayTime') or item.get('label'),
                    'label': item.get('displayName'), 'amount_text': item.get('displayAmount'),
                    'category': _dig(spend, 'categoryDetails', 'displayTitle'),
                    'excluded': _dig(spend, 'excludeFromSpends', 'isExcluded'),
                })
        elif _SAVINGS_PASSBOOK.search(path):
            for item in _list_items(body):
                add(response, _item_activity_id(item), _KIND_ORDER[3], {
                    'time_text': _dig(item, 'metaData', 'text'), 'label': _dig(item, 'title', 'text'),
                    'amount_text': _dig(item, 'transactionDetails', 'transactionValue', 'text'),
                    'passbook_state': _dig(item, 'transactionDetails', 'transactionState'),
                })
    return records


@artifact_processor
def get_slice_transactions(context):
    responses = _responses(context, _TRANSACTIONS)
    unread = collections.Counter()
    data_list = []
    for (_folder, activity_id, *_alone), record in _transaction_records(responses, unread).items():
        kinds = [kind for kind in _KIND_ORDER if kind in record['kinds']]

        def pick(field, kinds=kinds, record=record):
            for kind in kinds:
                value = record['kinds'][kind][0].get(field)
                if value not in (None, ''):
                    return value
            return ''

        parts = activity_id.split('|')
        amount_text = pick('amount_text')
        time_text = pick('time_text')
        data_list.append((
            pick('timestamp'), record['first']['received'], record['last']['received'],
            _display_date(time_text), _value(time_text), _value(pick('heading')), _value(pick('label')),
            _amount(amount_text), _value(amount_text), _value(pick('status')),
            _value(pick('passbook_state')), _value(pick('type') or (parts[1] if len(parts) == 3 else '')),
            _value(pick('category')), _value(pick('excluded')), _value(pick('classification')),
            _value(pick('note')),
            _value(pick('transaction_id')), _value(pick('details')), _value(pick('payee_name')),
            _value(pick('payee_account')), _value(pick('payer_account')), _value(pick('rrn')),
            _value(pick('payment_source')), *(pick('point') or ('', '')), _value(pick('linked')),
            _value(pick('cta')), '; '.join(kinds), len(record['files']), activity_id,
            record['kinds'][kinds[0]][1]['entry'], record['first']['user'],
        ))
    data_list.sort(key=lambda row: (row[3] or '', str(row[0]), row[-3]))
    _log_unread('Transactions', unread)

    data_headers = (
        ('Timestamp', 'datetime'), ('First Cached', 'datetime'), ('Last Cached', 'datetime'),
        ('Display Date', 'date'), 'Display Time', 'Heading', 'Label', ('Amount', 'number'), 'Amount Text',
        'Status', 'Passbook State', 'Activity Type', 'Category', 'Excluded From Spends (as stored)',
        'Classification (as stored)',
        'Payment Note', 'Transaction ID', 'Details', 'Payee Name', 'Payee Account ID', 'Payer Account ID',
        'RRN (as stored)', 'Payment Source', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Linked Transactions', 'CTA Details (as stored)', 'Record Sources', ('Cached Responses', 'number'),
        'Activity ID', 'Cache Entry', 'Android User',
    )
    return data_headers, data_list, _sources(responses)


@artifact_processor
def get_slice_rewards(context):
    responses = _responses(context, _REWARDS_PASSBOOK)
    unread = collections.Counter()
    data_list = []
    for response in responses:
        for item in _list_items(response['body']):
            details = item['transactionDetails']
            date_text = _dig(item, 'metaData', 'text')
            value_text = _dig(details, 'transactionValue', 'text')
            title, state = _dig(item, 'title', 'text'), details.get('transactionState')
            activity_id = _item_activity_id(item)
            if _blank((date_text, value_text, title, state, activity_id)):
                unread['entries with no value'] += 1
                continue
            data_list.append((
                response['received'], _display_date(date_text), _value(date_text),
                _value(title), _amount(value_text), _value(value_text),
                _value(response['parameters'].get('type')), _value(state),
                _value(activity_id), response['entry'], response['user'],
            ))
    _log_unread('Rewards Passbook', unread)

    data_headers = (
        ('Cached', 'datetime'), ('Display Date', 'date'), 'Date Text', 'Title', ('Value', 'number'), 'Value Text',
        'Passbook Type', 'State (as stored)', 'Activity ID', 'Cache Entry', 'Android User',
    )
    return data_headers, data_list, _sources(responses)


def _is_iso_date(text):
    """True when ``text`` is a YYYY-MM-DD date."""
    if not isinstance(text, str):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return len(text) == 10


def _summary_rows(response, unread):
    """(key, row values) of one spends or trends response; the key names the item the row is about.
    An item holding none of the values read is counted in ``unread`` and gives no row."""
    path, data = response['path'], _dig(response['body'], 'data')
    if not isinstance(data, dict):
        return
    if _SPENDS.search(path):
        account = data.get('accoundID') or data.get('accountID') or response['parameters'].get('accountId')
        for section in ('categories', 'topSpends'):
            for item in _dicts(_dig(data, section, 'spendItems')):
                if _blank(item.get(key) for key in ('itemType', 'id', 'displayName', 'displayAmount',
                                                    'displayPercent', 'label')):
                    unread['entries with no value'] += 1
                    continue
                yield (('summary', data.get('month'), account, item.get('itemType'), item.get('id')),
                       (data.get('month'), 'Month summary', account, item.get('itemType'), item.get('id'),
                        item.get('displayName'), item.get('displayAmount'), item.get('displayPercent'),
                        item.get('label')))
        return
    match = _TRENDS.search(path)
    kind, item_id = (match.group(1), match.group(2)) if match.group(1) else ('', '')
    scope = path.split('/analytics/', 1)[1].split('/', 1)[0] if kind else ''
    for trend in _dicts(data.get('trends')):
        months = _dicts(trend.get('monthlyTrends'))
        account = trend.get('accountID') or scope
        for month in months or [trend]:
            if _blank(month.get(key) for key in ('month', 'displayTitle', 'displayMonth', 'displayAmount')):
                unread['entries with no value'] += 1
                continue
            yield (('trend', account, kind, item_id, month.get('month')),
                   (month.get('month'), 'Trend', account, kind, item_id,
                    month.get('displayTitle') or month.get('displayMonth'), month.get('displayAmount'), '', ''))


@artifact_processor
def get_slice_spend_summaries(context):
    responses = _responses(context, _SPEND_SUMMARIES)
    unread = collections.Counter()
    records = {}
    for response in responses:
        for key, values in _summary_rows(response, unread):
            record = records.setdefault(_merge_key((response['folder'], *key), records),
                                        {'first': response, 'files': set()})
            record.update(values=values, last=response)
            record['files'].add(response['file'])
    data_list = []
    for record in records.values():
        month, kind, account, item_type, item_id, name, amount_text, percent, label = record['values']
        if month not in (None, '') and not _is_iso_date(month):
            unread['month values'] += 1
        data_list.append((
            month if _is_iso_date(month) else '', record['first']['received'], record['last']['received'], kind,
            _value(account), _value(item_type), _value(item_id), _value(name), _amount(amount_text),
            _value(amount_text), _value(percent), _value(label), len(record['files']),
            record['last']['entry'], record['last']['user'],
        ))
    data_list.sort(key=lambda row: (row[0], row[3], str(row[4]), str(row[5]), str(row[6])))
    _log_unread('Spend Summaries', unread)

    data_headers = (
        ('Month', 'date'), ('First Cached', 'datetime'), ('Last Cached', 'datetime'), 'Record', 'Account ID',
        'Item Type (as stored)', 'Item ID', 'Item', ('Amount', 'number'), 'Amount Text', 'Percent', 'Label',
        ('Cached Responses', 'number'), 'Cache Entry', 'Android User',
    )
    return data_headers, data_list, _sources(responses)


def _account_rows(response):
    """(key, row values) of the accounts, cards and names one response holds."""
    path, body = response['path'], response['body']
    if _PROFILE.search(path):
        customer = _dig(body, 'data', 'customer') or _dig(body, 'customer')
        if isinstance(customer, dict):
            name = ' '.join(str(customer[key]) for key in ('firstName', 'lastName') if customer.get(key))
            yield ('profile', name), ('Customer profile', name, '', '', '', '', '', '')
    elif _CARD.search(path):
        card = _dig(body, 'data')
        if isinstance(card, dict):
            number = _dig(card, 'cardNumber', 'default', 'text')
            yield (('card', number),
                   ('Card', _dig(card, 'name', 'text'), _CARD.search(path).group(1), '', number,
                    _dig(card, 'expiry', 'default', 'text'), card.get('state'), ''))
    elif _ALL_TRENDS.search(path):
        for item in _dicts(_dig(body, 'data', 'accounts')):
            account = item.get('account')
            if isinstance(account, dict):
                yield (('analytics', account.get('id')),
                       ('Spend analytics account', account.get('displayName'), account.get('type'),
                        account.get('bankName'), account.get('bankAccount'), '', '', account.get('id')))
    elif _PAYMODES.search(path):
        for mode in _dicts(_dig(body, 'data', 'paymodes')):
            yield (('paymode', mode.get('gateway'), mode.get('referenceId') or mode.get('bankAccountNumber')),
                   ('Payment mode', _dig(mode, 'displayDetails', 'primaryTitle'), mode.get('gateway'), '',
                    mode.get('bankAccountNumber'), '', '', mode.get('referenceId')))


@artifact_processor
def get_slice_accounts(context):
    responses = _responses(context, _ACCOUNTS)
    unread = collections.Counter()
    records = {}
    for response in responses:
        for key, values in _account_rows(response):
            if _blank(values[1:]):
                unread['entries with no value'] += 1
                continue
            record = records.setdefault(_merge_key((response['folder'], *key), records),
                                        {'first': response, 'files': set()})
            record.update(values=values, last=response)
            record['files'].add(response['file'])
    data_list = [(
        record['first']['received'], record['last']['received'], *(_value(value) for value in record['values']),
        len(record['files']), record['last']['entry'], record['last']['user'],
    ) for record in records.values()]
    _log_unread('Accounts and Cards', unread)

    data_headers = (
        ('First Cached', 'datetime'), ('Last Cached', 'datetime'), 'Record', 'Name', 'Type (as stored)',
        'Bank Name', 'Number', 'Expiry', 'State (as stored)', 'ID',
        ('Cached Responses', 'number'), 'Cache Entry', 'Android User',
    )
    return data_headers, data_list, _sources(responses)


@artifact_processor
def get_slice_balances(context):
    responses = _responses(context, _BALANCES)
    unread = collections.Counter()
    data_list = []
    for response in responses:
        source = (response['entry'], response['user'])
        if _NAVIGATION.search(response['path']):
            savings = _dig(response['body'], 'data', 'bottomNavData', 'savingsAccount')
            if not isinstance(savings, dict):
                continue
            if _blank((savings.get('balance'), savings.get('balanceText'))):
                unread['entries with no value'] += 1
                continue
            data_list.append((response['received'], _amount(savings.get('balance')),
                              _value(savings.get('balanceText')), 'bottomNavData.savingsAccount', '', '', '',
                              *source))
            continue
        button = _value(_dig(response['body'], 'data', 'metaData', 'ctaTxt'))
        for mode in _dicts(_dig(response['body'], 'data', 'paymodes')):
            if mode.get('currentBalance') is None:
                continue
            data_list.append((
                response['received'], _amount(mode.get('currentBalance')),
                _value(_dig(mode, 'displayDetails', 'secondaryTitle')),
                _value(_dig(mode, 'displayDetails', 'primaryTitle')), _value(mode.get('gateway')),
                _value(mode.get('bankAccountNumber')), button, *source,
            ))
    _log_unread('Balance Snapshots', unread)

    data_headers = (
        ('Cached', 'datetime'), ('Balance', 'number'), 'Balance Text', 'Balance Of', 'Gateway (as stored)',
        'Bank Account Number', 'Pay Button Text', 'Cache Entry', 'Android User',
    )
    return data_headers, data_list, _sources(responses)


def _screen_texts(value, key='', found=None):
    """The label texts of a server-driven screen in stored order. An object holding one key text
    and one value text gives one "key: value" line."""
    found = [] if found is None else found
    if isinstance(value, dict):
        pair = [value.get(name) for name in ('key', 'value')]
        if all(isinstance(part, dict) for part in pair):
            texts = [_screen_texts(part) for part in pair]
            if len(texts[0]) == 1 and len(texts[1]) == 1:
                found.append(f'{texts[0][0]}: {texts[1][0]}')
                value = {name: child for name, child in value.items() if name not in ('key', 'value')}
        for name, child in value.items():
            _screen_texts(child, name, found)
    elif isinstance(value, list):
        for child in value:
            _screen_texts(child, key, found)
    elif isinstance(value, str) and key in _SCREEN_TEXT_KEYS and value.strip():
        found.append(' '.join(value.split()))
    return found


@artifact_processor
def get_slice_account_screens(context):
    responses = _responses(context, _SCREENS)
    data_list = [(
        response['received'], response['path'], response['query'], '\n'.join(_screen_texts(response['body'])),
        response['entry'], response['user'],
    ) for response in responses]

    data_headers = (('Cached', 'datetime'), 'Screen', 'URL Query', 'Screen Text', 'Cache Entry', 'Android User')
    return data_headers, data_list, _sources(responses)


@artifact_processor
def get_slice_saved_payees(context):
    responses = _responses(context, _PAYEES)
    unread = collections.Counter()
    records = {}
    for response in responses:
        for section in _dicts(_dig(response['body'], 'data', 'sections')):
            for item in _dicts(section.get('list')):
                key = (response['folder'], section.get('title'), item.get('type'), item.get('id'))
                record = records.setdefault(_merge_key(key, records), {'first': response, 'files': set()})
                record.update(item=item, last=response)
                record['files'].add(response['file'])
    data_list = []
    for (_folder, section, kind, payee_id, *_alone), record in records.items():
        item = record['item']
        preferences = _dicts(item.get('transactionPreference'))

        def joined(key, preferences=preferences):
            return '; '.join(dict.fromkeys(
                str(_value(entry[key])) for entry in preferences if entry.get(key) not in (None, '')))

        values = (
            _value(kind), _value(_dig(item, 'displayDetail', 'displayTitle')),
            _value(_dig(item, 'displayDetail', 'displayLabel')), joined('vpa'), joined('upiNumber'), joined('mode'),
            _value(_dig(item, 'contactInfo', 'name')), _value(_dig(item, 'contactInfo', 'number')),
            _value(_dig(item, 'contactInfo', 'isLocalContact')), _value(payee_id),
        )
        if _blank(values):
            unread['entries with no value'] += 1
            continue
        data_list.append((
            record['first']['received'], record['last']['received'], _value(section), *values,
            len(record['files']), record['last']['entry'], record['last']['user'],
        ))
    _log_unread('Saved Payees', unread)

    data_headers = (
        ('First Cached', 'datetime'), ('Last Cached', 'datetime'), 'Section', 'Type (as stored)', 'Title', 'Label',
        'VPA', 'UPI Number', 'Mode (as stored)', 'Contact Name', 'Contact Number', 'Local Contact (as stored)',
        'Payee ID', ('Cached Responses', 'number'), 'Cache Entry', 'Android User',
    )
    return data_headers, data_list, _sources(responses)


@artifact_processor
def get_slice_subscriptions(context):
    responses = _responses(context, _SUBSCRIPTIONS)
    unread = collections.Counter()
    data_list = []
    for response in responses:
        for item in _dicts(_dig(response['body'], 'data', 'subscriptions')):
            def text(key, item=item):
                value = item.get(key)
                return _value(value.get('text') if isinstance(value, dict) and 'text' in value else value)

            values = (text('title'), _amount(text('amount')), text('amount'), text('nextExecutionDate'),
                      text('subscriptionId'))
            if _blank(values):
                unread['entries with no value'] += 1
                continue
            data_list.append((
                response['received'], *values, _value(_dig(response['body'], 'data', 'pageTitle')),
                response['entry'], response['user'],
            ))
    _log_unread('Autopay', unread)

    data_headers = (
        ('Cached', 'datetime'), 'Title', ('Amount', 'number'), 'Amount Text', 'Next Execution', 'Subscription ID',
        'Page Title', 'Cache Entry', 'Android User',
    )
    return data_headers, data_list, _sources(responses)


def _users(db_path):
    """{slice_user row id as text: uuid} of a spartadata.db."""
    if not does_table_exist_in_db(db_path, 'slice_user'):
        return {}
    return {str(row[0]): _value(row[1]) for row in _records(db_path, 'SELECT _id, uuid FROM slice_user')
            if row[0] is not None}


_APP_LAUNCHED = 'App Launched'
# The values of an App Launched event reported beside its time and coordinate pair, by stored key,
# in the order of the report's columns.
_LAUNCH_KEYS = ('wifi', 'BluetoothEnabled', 'Radio', 'Carrier', 'Version')


def _event_point(data, unread):
    """(latitude, longitude, accuracy) of an event's values, or None when it holds no coordinate pair."""
    if not isinstance(data, dict):
        return None
    for lat_key, lon_key in (('Latitude', 'Longitude'), ('latitude', 'longitude')):
        point = _point(data.get(lat_key), data.get(lon_key), unread)
        if point != ('', ''):
            return *point, _value(data.get('accuracy'))
    return None


@artifact_processor
def get_slice_locations(context):
    unread = collections.Counter()
    data_list = []
    sources = []
    for db_path in _files(context, 'spartadata.db'):
        sources.extend(_with_log(db_path))
        if not does_table_exist_in_db(db_path, 'user_location'):
            logfunc(f'Slice: no user_location in {db_path}')
            continue
        owner = store_user(context.get_relative_path(db_path))
        users = _users(db_path)
        for (when, updated, latitude, longitude, accuracy, altitude, speed, session, sync, user) in _records(
                db_path, '''
                SELECT date, updated_at, latitude, longitude, accuracy, altitude, speed, session_id, sync_status,
                       user_id
                FROM user_location ORDER BY _id'''):
            data_list.append((
                _utc(when, unread=unread), _utc(updated, unread=unread), *_point(latitude, longitude, unread),
                _value(accuracy),
                _value(altitude), _value(speed), 'spartadata.db user_location', '', _value(session), _value(sync),
                _value(user),
                users.get(str(user), ''), owner,
            ))
    for name, table, query in (
            ('clevertap', 'events', 'SELECT created_at, data FROM events ORDER BY _id'),
            ('sliceAnalyticsEvents.db', 'analytics_events',
             'SELECT timestamp, properties, event_name FROM analytics_events ORDER BY timestamp')):
        for db_path in _files(context, name):
            sources.extend(_with_log(db_path))
            if not does_table_exist_in_db(db_path, table):
                logfunc(f'Slice: no {table} in {db_path}')
                continue
            owner = store_user(context.get_relative_path(db_path))
            for when, text, *event_name in _records(db_path, query):
                event = _json(text)
                if not isinstance(event, dict):
                    unread['event rows with no JSON object'] += 1
                    continue
                # an App Launched event's pair is not a position taken at its time: see Slice App Launches
                if not event_name and event.get('evtName') == _APP_LAUNCHED:
                    continue
                values = event if event_name else event.get('evtData')
                point = _event_point(values, unread)
                if point is None:
                    continue
                data_list.append((
                    _utc(when, unread=unread), '', point[0], point[1], point[2], '', '', f'{name} {table}',
                    _value(event_name[0] if event_name else event.get('evtName')),
                    _value(values.get('session_id')), '', '', '', owner,
                ))
    data_list.sort(key=lambda row: str(row[0]))
    _log_unread('Locations', unread)

    data_headers = (
        ('Timestamp', 'datetime'), ('Row Updated', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Accuracy (as stored)', 'Altitude (as stored)', 'Speed (as stored)', 'Record Source', 'Event', 'Session ID',
        'Sync Status (as stored)', 'User Row ID', 'User UUID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_slice_app_launches(context):
    unread = collections.Counter()
    data_list = []
    sources = []
    for db_path in _files(context, 'clevertap'):
        sources.extend(_with_log(db_path))
        if not does_table_exist_in_db(db_path, 'events'):
            logfunc(f'Slice: no events in {db_path}')
            continue
        user = store_user(context.get_relative_path(db_path))
        for when, text in _records(db_path, 'SELECT created_at, data FROM events ORDER BY created_at, _id'):
            event = _json(text)
            if not isinstance(event, dict):
                unread['event rows with no JSON object'] += 1
                continue
            if event.get('evtName') != _APP_LAUNCHED:
                continue
            values = event.get('evtData')
            values = values if isinstance(values, dict) else {}
            data_list.append((
                _utc(when, unread=unread), *_point(values.get('Latitude'), values.get('Longitude'), unread),
                *(_value(values.get(key)) for key in _LAUNCH_KEYS), user,
            ))
    _log_unread('App Launches', unread)

    data_headers = (
        ('Timestamp', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'wifi (as stored)',
        'BluetoothEnabled (as stored)', 'Radio (as stored)', 'Carrier (as stored)', 'Version (as stored)',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


# The keys of a CleverTap profile, in the order of the report's columns.
_PROFILE_KEYS = ('Identity', 'email', 'phone', 'device_id', 'app_version', 'device_info', 'Carrier', 'cc', 'tz',
                 'ct_optout')


@artifact_processor
def get_slice_clevertap_profile(context):
    unread = collections.Counter()
    data_list = []
    sources = []
    for db_path in _files(context, 'clevertap'):
        sources.extend(_with_log(db_path))
        owner = store_user(context.get_relative_path(db_path))
        for table, query in (
                ('userProfiles', 'SELECT _id, data FROM userProfiles ORDER BY _id'),
                ('profileEvents', 'SELECT created_at, data FROM profileEvents ORDER BY created_at, _id')):
            if not does_table_exist_in_db(db_path, table):
                logfunc(f'Slice: no {table} in {db_path}')
                continue
            for first, text in _records(db_path, query):
                profile = _json(text)
                if table == 'profileEvents':
                    profile = _dig(profile, 'profile')
                if not isinstance(profile, dict):
                    unread['profile rows with no JSON object'] += 1
                    continue
                data_list.append((
                    _utc(first, unread=unread) if table == 'profileEvents' else '', table,
                    *(_value(profile.get(key)) for key in _PROFILE_KEYS),
                    _value(first) if table == 'userProfiles' else '', owner,
                ))
    _log_unread('CleverTap Profile', unread)

    data_headers = (
        ('Timestamp', 'datetime'), 'Record Source', 'Identity (as stored)', 'Email', 'Phone', 'Device ID',
        'App Version', 'Device Info', 'Carrier', 'cc (as stored)', 'Time Zone', 'ct_optout (as stored)',
        'Row ID (as stored)',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_slice_installed_apps(context):
    unread = collections.Counter()
    data_list = []
    sources = []
    for db_path in _files(context, 'spartadata.db'):
        sources.extend(_with_log(db_path))
        if not does_table_exist_in_db(db_path, 'user_installed_application'):
            logfunc(f'Slice: no user_installed_application in {db_path}')
            continue
        owner = store_user(context.get_relative_path(db_path))
        users = _users(db_path)
        for row in _records(db_path, '''
                SELECT first_install_time, last_updated_time, created_at, updated_at, app_name, package_name,
                       version_name, version_code, app_enabled, installer_package_name, src_dir, target_sdk, min_sdk,
                       permissions, sync_status, deleted_by_user, deleted, user_id
                FROM user_installed_application ORDER BY user_id, package_name, _id'''):
            row = tuple(row)
            data_list.append((
                *(_utc(value, unread=unread) for value in row[:4]), *(_value(value) for value in row[4:]),
                users.get(str(row[-1]), ''), owner,
            ))
    _log_unread('Installed Apps List', unread)

    data_headers = (
        ('First Install Time', 'datetime'), ('Last Update Time', 'datetime'), ('Recorded', 'datetime'),
        ('Row Updated', 'datetime'), 'App Name', 'Package', 'Version Name', 'Version Code', 'Enabled (as stored)',
        'Installer Package', 'Source Directory', 'Target SDK', 'Min SDK', 'Permissions', 'Sync Status (as stored)',
        'deleted_by_user (as stored)', 'Deleted (as stored)', 'User Row ID', 'User UUID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_CONTACT_TABLES = (
    ('user_contact_phone', 'phone_number', 'Phone number'),
    ('user_contact_email', 'email_address', 'Email address'),
    ('user_contact_address', 'address', 'Address'),
)


def _all(values):
    """The distinct stored values of a group, in order of first appearance, as one cell."""
    return ', '.join(str(_value(value)) for value in dict.fromkeys(values) if value is not None)


@artifact_processor
def get_slice_contacts(context):
    unread = collections.Counter()
    data_list = []
    sources = []
    for db_path in _files(context, 'spartadata.db'):
        sources.extend(_with_log(db_path))
        owner = store_user(context.get_relative_path(db_path))
        users = _users(db_path)
        for table, column, kind in _CONTACT_TABLES:
            if not does_table_exist_in_db(db_path, table):
                logfunc(f'Slice: no {table} in {db_path}')
                continue
            groups = {}
            for row in _records(db_path, f'''
                    SELECT user_id, name, {column}, created_at, system_last_updated_time, system_contact_id, starred,
                           sync_status, deleted_by_user, deleted, updated_at
                    FROM {table} ORDER BY _id'''):
                row = tuple(row)
                # a row with no value is reported by itself, never grouped with another
                key = row[:3] if row[2] not in (None, '') else (*row[:3], len(groups))
                groups.setdefault(key, []).append(row[3:])
            for (user, name, value, *_alone), rows in groups.items():
                def times(index, rows=rows):
                    stored = [row[index] for row in rows if row[index] not in (None, '', 0, '0')]
                    epochs = [epoch for epoch in map(_epoch, stored) if epoch is not None]
                    unread['times'] += len(stored) - len(epochs)
                    return epochs

                recorded, updated, changed = times(0), times(1), times(7)
                data_list.append((
                    _utc(min(recorded)) if recorded else '', _utc(max(recorded)) if recorded else '',
                    _utc(max(changed)) if changed else '',
                    _utc(max(updated)) if updated else '', _value(name), kind, _value(value), len(rows),
                    _all(row[2] for row in rows), _all(row[3] for row in rows), _all(row[4] for row in rows),
                    _all(row[5] for row in rows), _all(row[6] for row in rows), _value(user), users.get(str(user), ''),
                    owner,
                ))

    data_headers = (
        ('First Recorded', 'datetime'), ('Last Recorded', 'datetime'), ('Last Row Update', 'datetime'),
        ('System Last Updated', 'datetime'), 'Name',
        'Kind', 'Value', ('Copies', 'number'), 'System Contact IDs', 'Starred (as stored)',
        'Sync Status (as stored)', 'deleted_by_user (as stored)', 'Deleted (as stored)', 'User Row ID', 'User UUID',
        'Android User',
    )
    _log_unread('Synced Contacts', unread)
    return data_headers, data_list, '\n'.join(sources)


def _name_time(name):
    """The date and time in a JPEG_yyyyMMdd_HHmmss_ file name as text, or '' when it holds none."""
    match = _NAME_TIME.match(name)
    if not match:
        return ''
    try:
        return str(datetime.datetime(*(int(part) for part in match.groups())))
    except ValueError:
        return ''


@artifact_processor
def get_slice_saved_images(context):
    data_list = []
    sources = []
    for path in sorted(str(path) for path in unique_files(context)):
        if os.path.isdir(path):
            continue
        sources.append(path)
        name = os.path.basename(path)
        name_time = _name_time(name)
        media = check_in_media(path, name=name)
        if media is None:
            logfunc(f'Slice: could not check in {name}')
        data_list.append((name_time, name, media, store_user(context.get_relative_path(path))))

    data_headers = ('Name Time (no zone)', 'File Name', ('Media', 'media'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)
