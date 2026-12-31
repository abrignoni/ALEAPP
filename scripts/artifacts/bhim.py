"""Parses BHIM (in.org.npci.upiapp), the UPI payments app of NPCI.

The app keeps its transaction history in an encrypted Realm database, files/default.realm,
and the Realm's 64-byte key in clear, base64 encoded, in shared_prefs/BHIMPreferences.xml
(base64EncryptionKey). The page layout of an encrypted Realm file is taken from Realm Core
(src/realm/util/encrypted_file_mapping.cpp at tag v20.1.0, commit
15493076ad9fef22c16cc64cbfbf9e5b65c385f9, the version the librealm.so of app version 4.0.17.1
names): a 4096-byte page of 64-byte IV table entries
(iv1, hmac1, iv2, hmac2) before every 64 data pages, each data page AES-256-CBC under the
first 32 key bytes with HMAC-SHA224 of the ciphertext under the last 32. The pages are
decrypted here and the plain file is read by the repository's Realm reader.
"""

__artifacts_v2__ = {
    "get_bhim_transactions": {
        "name": "BHIM Transactions",
        "description": "Parses the UPI transactions stored in BHIM's encrypted Realm database (default.realm, "
                       "decrypted with the key kept in BHIMPreferences.xml): time, type, status, amount, payer and "
                       "payee with their UPI IDs, bank details and registered names, the customer reference, "
                       "remarks and the failure code.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per transaction id found in TransactionSchema (here the list class) or "
                 "TransactionDetailsV1 (the details class, which holds a JSON payLoad per transaction) of "
                 "files/default.realm; Stored In names the class or classes that held it. The file is an encrypted "
                 "Realm. Its 64-byte key is the base64EncryptionKey value of shared_prefs/BHIMPreferences.xml in "
                 "the same app data folder, stored in clear; the app's HomeActivity creates it from 64 random "
                 "bytes when the preference is empty (decompiled from version 4.0.17.1). Version 4.0.33 of the app "
                 "(decompiled; no data of that version was seen) instead keeps the key in the encrypted entry "
                 "ks_base64EncryptionKey and removes the plain one, so for such a folder the artifact gives no "
                 "rows and the run log says so. Each 4096-byte page is decrypted with AES-256-CBC under the first "
                 "32 key bytes only after its HMAC-SHA224 under the last 32 matches one of the two the file stores "
                 "for it, following the page layout in Realm Core's encrypted_file_mapping.cpp (tag v20.1.0, the "
                 "Realm Core version the app's librealm.so names), and the plain copy is read by "
                 "scripts/realm_parser.py from a temporary folder that is removed afterwards. A page that fails "
                 "the check is read as zeros and counted in the run log; Realm itself refuses such a file, and "
                 "rows read from one may be missing, incomplete or repeated (a transaction whose id was lost "
                 "appears once per class); with no key, or no page that matches, the artifact gives no rows and "
                 "the run log says why. On the private sample 370 pages matched and none failed. Only the current "
                 "version of the Realm is read; the file also holds the version before its last write, which is "
                 "not reported and on the private sample held the same 8 transactions. A copy of the file in a "
                 "rollback snapshot (misc_ce/<user>/rollback/<id>/) is read as well: its rows that repeat the live "
                 "file's are left out and the rest name the snapshot in Android User, as in 0 (rollback snapshot "
                 "77). Type, Status, Amount, Initiation Type, Created, Updated, Self Initiated and Bill Status are "
                 "the list row's columns; when the list row lacks one it is the details row's column or the same "
                 "key of its payLoad. Amount is blank when the stored value is not a plain decimal number. Biller "
                 "Name is the billerName of the list row's embedded Bill object. Bill Status is the list row's "
                 "billStatus, else that Bill object's status, else the payLoad's billStatus; whether those hold "
                 "the same thing was not observed, because no row of the private sample had a bill. Stored "
                 "booleans are printed as True or False and a null is blank. Created and Updated are createdAt and "
                 "updatedAt, ISO 8601 text ending in Z, read as UTC; the details class holds them as Realm dates, "
                 "which the repository's reader returns to the second, and those are used only when neither text "
                 "form is present. Payer and payee name, UPI ID, bank, masked account number and Payee Code are "
                 "the list row's embedded PayerInfo and PayeeInfo objects. Where one of those gives no value, the "
                 "UPI IDs are the details row's payerVpa and payeeVpa columns, Payee Name its payeeName column and "
                 "the payer's masked account number its maskedAccountNumber column; what is still missing comes "
                 "from the payLoad's payerInfo and payeeInfo, and for the two UPI IDs last from the payLoad's own "
                 "payerVpa and payeeVpa. The reader returns a link to an embedded object as that object's key and "
                 "the embedded rows in key order without their keys, so the objects are matched to their "
                 "transactions by rank (the n-th smallest key is the n-th row), and only when the links are "
                 "distinct and number the embedded rows; otherwise those fields come from the details row and the "
                 "payLoad only and the run log says so. A payLoad that is not a JSON object is treated as empty "
                 "and counted in the run log, and half of a surrogate pair in a payLoad value is shown as U+FFFD. "
                 "Currency, Customer Reference (custRef), Remarks, UPI Request ID, Error Code (npciResponse "
                 "errCode), txnInfo tr, Geo Code (txnInfo geoCode latitude and longitude) and, from the "
                 "npciResponse Ref entry whose type is PAYER or PAYEE, Registered Name (regName), IFSC and Account "
                 "Type (accType) exist only in the payLoad and are blank for a transaction held by the list class "
                 "alone. App Account Role is not a stored field: it is Payer or Payee when that side's UPI ID "
                 "equals the vpa value of the BHIMPreferences.xml whose key opened the Realm, which is listed as a "
                 "source beside it, and blank otherwise, which includes a transaction made from another UPI ID of "
                 "the same account; the comparison is exact, and both sides matching gives Payer and Payee. The "
                 "meanings are read from the key names; no NPCI or app documentation was checked for them. Payee "
                 "Code is PayeeInfo code as stored; on the private sample it equalled the payLoad's txnInfo mc on "
                 "all 8 rows, and what it denotes is not expanded here. custRef appears in the payLoad also as "
                 "customerRef, with the same value on all 8 rows. Registered Name is regName; with whom the name "
                 "is registered is not established. txnInfo tr is reported under its key name. Not reported, among "
                 "other keys: the acNum values of the payLoad's Ref entries (99 characters of pipe-separated text "
                 "on the private sample, not a readable account number; what it encodes was not established), its "
                 "response codes, approval numbers and settlement amounts, the UPI purpose and mode codes, txnInfo "
                 "pn, tn and tid, the list row's txnCategory and expiry, the bankIIN, role and secondaryUserName "
                 "of PayerInfo, the bankIIN and verifiedVpa of PayeeInfo, and the TxnInfo flags. ChatSchema and "
                 "TxnHistoryMetadataV1 (0 rows on the private sample) and the bill payment catalogue (BBPSBiller, "
                 "2,048 rows, and BBPS_Categories, 32), which lists billers and not this account's payments, are "
                 "not reported; UPI Circle, chat and people rows have their own artifacts. On the private sample "
                 "all 8 rows were held by both classes, 7 with Status SUCCESS and 1 FAILURE, the only row with an "
                 "error code. The list row, the details row and the payLoad agreed on all 8 for the id, both times "
                 "(to the second for the Realm dates), the amount, the status, both UPI IDs, the payee name and "
                 "the masked account number. On all 8 rows Type was PAY and the payer UPI ID was the vpa of "
                 "BHIMPreferences.xml, so Type, Currency, App Account Role, Payer Name, Payer UPI ID, Payer Bank, "
                 "Payer Account (masked), Payer Registered Name, Payer IFSC, Payer Account Type, Self Initiated, "
                 "Stored In and Android User each held one value on all 8 rows. Geo Code held 0.00 for both parts "
                 "on all 8 rows, on a device whose BHIMPreferences.xml stores isLocationPermissionGranted as "
                 "false; so 0.00, 0.00 here is not a location, and what it holds when that is true was not "
                 "observed; the two parts are joined with a comma. Biller Name and Bill Status held nothing on any "
                 "row. A received payment, a bill payment, a transaction held by one class only, embedded keys "
                 "that no longer match row positions, a payLoad that is not JSON and a rollback snapshot ran on "
                 "synthetic data only. The test fixture is synthetic, a Realm written and encrypted with Realm's "
                 "own JavaScript SDK using the class and property names the app's Realm declares. The counts in "
                 "these notes come from one private sample, the contributor's own test device (Android 16, "
                 "in.org.npci.upiapp version 4.0.17.1), where this artifact gave 8 rows. No sample_data is "
                 "recorded because that device is not in the corpus registry.",
        "paths": (
            '*/in.org.npci.upiapp/files/default.realm',
            '*/in.org.npci.upiapp/shared_prefs/BHIMPreferences.xml',
        ),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "get_bhim_circle_transactions": {
        "name": "BHIM UPI Circle Transactions",
        "description": "Parses the UPI Circle transactions (the UPICircleTransactionSchema and UpiCircle_Details "
                       "classes) stored in BHIM's encrypted Realm database (default.realm): time, type, status, amount, payer with the secondary user "
                       "stored beside it, payee, the customer reference and remarks.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per transaction id found in UPICircleTransactionSchema or UpiCircle_Details of "
                 "files/default.realm. The file is decrypted and read, and each column is sourced, as the notes of "
                 "BHIM Transactions describe, with CirclePayerInfo, CirclePayeeInfo and CircleBill as the embedded "
                 "objects. CirclePayerInfo declares role and secondaryUserName, as PayerInfo does, and "
                 "secondaryUserVpa, reported as Payer Role, Secondary User Name and Secondary User UPI ID as "
                 "stored; who the secondary user is in a UPI Circle payment is not established here. No payLoad of "
                 "UpiCircle_Details was seen: the columns BHIM Transactions takes from a payLoad are read from it "
                 "under the same key names and are blank where it does not carry them. App Account Role is derived "
                 "as in BHIM Transactions. What the app writes to these classes was not observed: both held 0 rows "
                 "on the one private sample, the contributor's own test device (Android 16, in.org.npci.upiapp "
                 "version 4.0.17.1), so this artifact gave no rows there and has run only on the synthetic "
                 "fixture, a Realm written and encrypted with Realm's own JavaScript SDK using the class and "
                 "property names the app's Realm declares; it is code that has not run on real rows. No "
                 "sample_data is recorded because that device is not in the corpus registry. The question it would "
                 "answer is which UPI Circle payments the app stored, with their parties, amounts and times.",
        "paths": (
            '*/in.org.npci.upiapp/files/default.realm',
            '*/in.org.npci.upiapp/shared_prefs/BHIMPreferences.xml',
        ),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "get_bhim_chat_transactions": {
        "name": "BHIM Chat Transactions",
        "description": "Parses the rows of the ChatTransactionSchema class in BHIM's encrypted Realm database "
                       "(default.realm): time, type, status, amount, payer and payee with their UPI IDs and "
                       "banks, the customer reference and remarks.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per row of the ChatTransactionSchema class of files/default.realm, which is decrypted "
                 "and read as the notes of BHIM Transactions describe. Apart from App Account Role and Android "
                 "User, every column is the class's column of the matching name: the three times are converted as "
                 "described here, Amount is the stored double, and the rest are as stored, with booleans printed "
                 "as True or False. Not reported: purpose, payerCode, the two bankIIN and two verifiedVpa columns, "
                 "isPrepaidRecharge, isCCTxn and isICDRequested. Created is createdAt, which this class declares "
                 "as text: it is read as a time only when it is ISO 8601 text that names its offset, and Created "
                 "(as stored) carries the text either way. A row whose createdAt is not such text has a blank "
                 "Created and reaches the timeline without a time; Updated is not used in its place. Updated and "
                 "Expiry are Realm dates, which the repository's reader returns in UTC to the second. App Account "
                 "Role is derived as in BHIM Transactions. ChatSchema rows list these transactions under an id; "
                 "that class is not read, so a row here does not say which ChatSchema row lists it. What the app "
                 "writes to this class was not observed: it held 0 rows on the one private sample, the "
                 "contributor's own test device (Android 16, in.org.npci.upiapp version 4.0.17.1), so this "
                 "artifact gave no rows there and has run only on the synthetic fixture, a Realm written and "
                 "encrypted with Realm's own JavaScript SDK using the class and property names the app's Realm "
                 "declares; it is code that has not run on real rows. No sample_data is recorded because that "
                 "device is not in the corpus registry. The question it would answer is which payments and "
                 "requests the app stored for its chat screens, with their parties, amounts and times.",
        "paths": (
            '*/in.org.npci.upiapp/files/default.realm',
            '*/in.org.npci.upiapp/shared_prefs/BHIMPreferences.xml',
        ),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "get_bhim_people": {
        "name": "BHIM People",
        "description": "Parses the rows of the PeopleSchema class in BHIM's encrypted Realm database "
                       "(default.realm): registered name, UPI ID, number and the stored type, favourite and "
                       "recent values.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per row of the PeopleSchema class of files/default.realm, which is decrypted and read as "
                 "the notes of BHIM Transactions describe. Registered Name, UPI ID, Number, Type, Favourite, "
                 "Recent, New UPI ID and ID are the registeredName, vpa, number, type, isFavourite, isRecent, "
                 "isNewVpa and id columns as stored, with booleans printed as True or False and a null blank. What "
                 "puts a person in this class (a saved contact, a past payee or something else) is not "
                 "established, so a row shows that the app stored the entry, not that a payment was made to it. "
                 "The class stores no time. What the app writes to this class was not observed: it held 0 rows on "
                 "the one private sample, the contributor's own test device (Android 16, in.org.npci.upiapp "
                 "version 4.0.17.1), so this artifact gave no rows there and has run only on the synthetic "
                 "fixture, a Realm written and encrypted with Realm's own JavaScript SDK using the class and "
                 "property names the app's Realm declares; it is code that has not run on real rows. No "
                 "sample_data is recorded because that device is not in the corpus registry. The question it would "
                 "answer is which names and UPI IDs the app had stored as people.",
        "paths": (
            '*/in.org.npci.upiapp/files/default.realm',
            '*/in.org.npci.upiapp/shared_prefs/BHIMPreferences.xml',
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "users",
    },
    "get_bhim_account": {
        "name": "BHIM Account",
        "description": "Parses the account values BHIM stores in clear in BHIMPreferences.xml: mobile number, "
                       "UPI ID, customer id, bank name and code, device id, app version, language, referral code, "
                       "the stored passcode, biometric and location permission values, three stored times "
                       "and the user unique id.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per BHIMPreferences.xml, the app's own preferences file. Only its string entries are "
                 "read; on the private sample all 97 entries were strings. Mobile Number, UPI ID, Customer ID, "
                 "Bank Name, Bank Code, Device ID, App Version, Language, Referral Code and User Unique ID are the "
                 "mobileNumber, vpa, customerId, bankName, bankCode, deviceId, appVersion, languagePref, "
                 "referralCode and userUniqueId values, read by their key names. On the private sample vpa was the "
                 "payer UPI ID of all 8 rows of BHIM Transactions, customerId and deviceId equalled the CustomerId "
                 "and txnInfo deviceId of all 8 transaction payLoads, bankName and bankCode equalled the payer's "
                 "bankName and bankIIN on all 8, and userUniqueId equalled the unique id the MoEngage SDK stored "
                 "as a user attribute (BHIM App Events). On the private sample the file's readable values named "
                 "one UPI ID and one bank; an account's other UPI IDs and linked bank accounts were not among "
                 "them, and the ks_ entries were not examined for them. Passcode Set, Biometric Set and Location "
                 "Permission Granted are passcodeSet, biometricSet and isLocationPermissionGranted as stored. "
                 "gdprCreatedAt is that key of the store JSON, as stored and not converted: its text ends in Z, "
                 "but on the private sample it read about 30 seconds after the device-local time of the MoEngage "
                 "INSTALL event and 5 hours 30 minutes and about 30 seconds after that event's UTC time, so "
                 "whether it is UTC is not established. lastTransactionTimeStamp is reported under its key name "
                 "because its meaning is not established: its 13-digit text is read as Unix milliseconds in UTC "
                 "and shown as a time, and on the private sample it was almost 25 days later than the newest row "
                 "of BHIM Transactions and 24 hours, to within a tenth of a second, before Direct Token Expiry "
                 "(directTokenExpiry, ISO 8601 text ending in Z, read as UTC), so it is not shown to be the time "
                 "of a payment. None of these three times is established as an event of the account holder, so the "
                 "artifact is not put on the timeline. Not reported from this file: the tokens and keys (gcmToken, "
                 "updatedGcmToken, bioToken, clientSessionId, tokenFromCache, base64EncryptionKey, bhim_sk, "
                 "bhim_aes_iv), the entries whose names start with ks_ (encrypted values, not decrypted here), the "
                 "app configuration entries (appConfig, listKeys, purposeAndMccCodes, featureToggles), "
                 "customNotifications, the lists upiNumbers, delegateAccountsForPayment and eRupiVouchers (empty "
                 "on the private sample) and delegatesList (a short JSON object there), and the remaining entries, "
                 "which are settings, counters and update times. customNotifications is a JSON list in this file "
                 "where the app's FcmMessagingService keeps the customNotification part of the push messages it "
                 "receives (decompiled from version 4.0.17.1). On the private sample it held 3 entries, each with "
                 "timestamp, title, content, qrPayload, buttons and notificationId: all 3 were promotions for UPI "
                 "Lite, none was a payment, a payment request or a message from a person, and qrPayload was empty. "
                 "They are not reported; what else the server may send there was not observed. The same service "
                 "writes pending collect requests and UPI Circle approvals to getDelegateApproveTxn, which the "
                 "private sample's file did not hold and which is not read here. Other stores in the same app data "
                 "folder are not read by any BHIM artifact: files/acqyr.realm, which has Realm's .lock and "
                 ".management files beside it and in which no page verifies under the BHIMPreferences.xml key; "
                 "databases/rl_persistence_encrypted.db, which has no SQLite header; the SQLite stores RKStorage, "
                 "com.google.android.datatransport.events and google_app_measurement_local.db; and the 27 other "
                 "shared_prefs files, NPCICLVAULT.xml, SecureEncryptedStore.xml and DataUPI.xml among them. On the "
                 "private sample RKStorage held one row, BULLET_TRAIN_DB: the app's feature flags with the customer "
                 "id, device id, device model and version numbers they were requested for, and no customNotifications, "
                 "payment or message. The contents of the others were not examined for these artifacts. The test fixture is synthetic. The counts in "
                 "these notes come from one private sample, the contributor's own test device (Android 16, "
                 "in.org.npci.upiapp version 4.0.17.1), where this artifact gave 1 row. No sample_data is recorded "
                 "because that device is not in the corpus registry.",
        "paths": ('*/in.org.npci.upiapp/shared_prefs/BHIMPreferences.xml',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
    },
    "get_bhim_app_events": {
        "name": "BHIM App Events",
        "description": "Parses the app events the MoEngage SDK inside BHIM holds on the device "
                       "(MOEInteractions): event time, event name as stored, its attributes, the device's "
                       "local time as stored and the app session the batch belongs to.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per event the MoEngage SDK inside BHIM holds in databases/MOEInteractions: the events in "
                 "the viewsInfo list of each BATCH_DATA row and the event of each DATAPOINTS row, which the SDK "
                 "writes before an event is batched (decompiled from version 4.0.17.1). Event Time is "
                 "EVENT_G_TIME, which the SDK writes from the system clock in Unix milliseconds (decompiled from "
                 "version 4.0.17.1), read as UTC. Device Local Time is EVENT_L_TIME as stored, written as "
                 "day:month:year:hour:minute:second from the device's calendar with no zone (decompiled from the "
                 "same version); on the private sample it was 5 hours 30 minutes ahead of Event Time on all 63 "
                 "rows. Event, Attributes and Custom Attributes are EVENT_ACTION, EVENT_ATTRS and EVENT_ATTRS_CUST "
                 "as stored; the event names are the SDK's and are not interpreted here. Session Start, Session ID "
                 "and Batch Request Time are the batch's meta session start_time and session_id and its "
                 "request_time, the two times being ISO 8601 text ending in Z read as UTC, and Retry Count is the "
                 "batch row's retry_count; these four are blank for a DATAPOINTS row. DATAPOINTS gtime is that "
                 "table's own gtime column as stored, blank for a BATCH_DATA row; it is not used as Event Time, so "
                 "an event without EVENT_G_TIME has a blank Event Time and reaches the timeline without a time. On "
                 "the private sample the 63 events came from 24 batches and 17 sessions: 37 "
                 "EVENT_ACTION_ACTIVITY_START (16 with an ACTIVITY_NAME attribute: 16 different activity classes, "
                 "once each, in one batch within 0.2 seconds; what made the SDK write them was not established), "
                 "21 MOE_APP_EXIT and one each of INSTALL, UPDATE, TOKEN_EVENT, EVENT_ACTION_USER_ATTRIBUTE and "
                 "EVENT_ACTION_DEVICE_ATTRIBUTE. Custom Attributes was filled on 1 of the 63 rows, the UPDATE "
                 "event. The first batch had a retry_count of 89 and the rest 0, and both the rows' _id and the "
                 "batches' own b_num ran from 1 to 24 without a gap, the first batch holding the INSTALL event. "
                 "That fits no batch having been sent or dropped on this device; how the SDK removes sent batches "
                 "was not traced for these notes. 7 of the 8 rows of BHIM Transactions had an event within 15 "
                 "seconds of their Created time and one had none within 11 days, so a period with no event is not "
                 "evidence that the app was not used. Stored In and Android User each held one value on all 63 "
                 "rows. DATAPOINTS held 0 rows, so DATAPOINTS gtime was blank on all 63 rows, and that path, a "
                 "batch that is not JSON and a batch with no viewsInfo list ran on synthetic data only. Of the "
                 "database's other tables, USERATTRIBUTES (3 rows), ATTRIBUTE_CACHE (1) and KEY_VALUE_STORE (1) "
                 "hold the SDK's identifiers and state and are not reported, and the 14 other SDK tables, "
                 "MESSAGES, INAPPMSG, CAMPAIGNLIST, CARDS and CRASH_DATA among them, were empty on the private "
                 "sample and are not read. The N_I_E flag of an event and the batch row's retry_reason are not "
                 "reported. The test fixture is synthetic. The counts in these notes come from one private sample, "
                 "the contributor's own test device (Android 16, in.org.npci.upiapp version 4.0.17.1), where this "
                 "artifact gave 63 rows. No sample_data is recorded because that device is not in the corpus "
                 "registry.",
        "paths": ('*/in.org.npci.upiapp/databases/MOEInteractions*',),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
}

import base64
import binascii
import datetime
import hashlib
import hmac
import json
import math
import os
import re
import sqlite3
import struct
import tempfile
import xml.etree.ElementTree as ET

from Crypto.Cipher import AES

from scripts.artifacts.storagePathViews import app_folders, store_user, unique_files, without_snapshot_repeats
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records,
                               is_sqlite_sidecar, logfunc)
from scripts.realm_parser import parse_realm_file

_PACKAGE = 'in.org.npci.upiapp'
_PREFERENCES = 'BHIMPreferences.xml'
_REALM = 'default.realm'

# The encrypted Realm page layout (encrypted_file_mapping.cpp: encryption_page_size,
# IVTable, pages_per_block).
_PAGE = 4096
_ENTRY = 64
_PAGES_PER_BLOCK = _PAGE // _ENTRY
_NO_IV = bytes(4)
_KEY_SIZE = 64

#: What the repository's Realm reader can raise on a file whose pages are damaged.
_REALM_ERRORS = (ArithmeticError, LookupError, MemoryError, OSError, RecursionError, TypeError, ValueError,
                 struct.error)



# ---- small value helpers ------------------------------------------------------------------------

#: Half of a surrogate pair, which JSON text can escape and UTF-8 cannot carry.
_LONE_SURROGATE = re.compile('[\ud800-\udfff]')


def _text(value):
    """A stored value as text: '' for nothing, JSON for a nested JSON value, str() for the rest.

    Half of a surrogate pair becomes U+FFFD, so the text can be written out.
    """
    if value is None:
        return ''
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)
    return _LONE_SURROGATE.sub('\ufffd', str(value))


def _first(*values):
    """The first value that is neither None nor ''; '' when there is none."""
    for value in values:
        if value is not None and value != '':
            return value
    return ''


def _dict(value):
    return value if isinstance(value, dict) else {}


def _json(text):
    """The JSON object stored in ``text``, or {} when it is empty, not JSON or not an object."""
    if not isinstance(text, str) or not text:
        return {}
    try:
        return _dict(json.loads(text))
    except (ValueError, RecursionError):  # RecursionError: nesting deeper than the decoder reads
        return {}


#: A plain decimal number. float() would also take '1_0', padded text and non-ASCII digits.
_DECIMAL = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')


def _number(value):
    """A finite float from a stored number or its plain decimal text, else ''."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return ''
    if isinstance(value, str) and (len(value) > 40 or not _DECIMAL.fullmatch(value)):
        return ''
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return ''
    return number if math.isfinite(number) else ''


_ISO = re.compile(r'(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:\.(\d{1,9}))?(Z|[+-]\d\d:?\d\d)')
_READER_DATE = re.compile(r'(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d) UTC')


def _iso(value):
    """A UTC datetime from ISO 8601 text that names its offset (2026-01-02T03:04:05.678Z), else ''."""
    match = _ISO.fullmatch(value) if isinstance(value, str) else None
    if not match:
        return ''
    year, month, day, hour, minute, second, fraction, zone = match.groups()
    offset = datetime.timedelta(0)
    if zone != 'Z':
        digits = zone[1:].replace(':', '')
        offset = datetime.timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
        if zone[0] == '-':
            offset = -offset
    try:
        moment = datetime.datetime(int(year), int(month), int(day), int(hour), int(minute), int(second),
                                   int((fraction or '0').ljust(6, '0')[:6]), datetime.timezone.utc)
        return moment - offset
    except (OverflowError, ValueError):
        return ''


def _realm_date(value):
    """A UTC datetime from a Realm date as the repository's reader returns it, else ''."""
    match = _READER_DATE.fullmatch(value) if isinstance(value, str) else None
    if not match:
        return ''
    try:
        return datetime.datetime(*(int(part) for part in match.groups()), tzinfo=datetime.timezone.utc)
    except ValueError:
        return ''


def _milliseconds(value):
    """A UTC datetime from Unix milliseconds held as a number or as its digits in text, else ''."""
    if isinstance(value, str) and value.isascii() and value.isdigit() and len(value) <= 18:
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return ''
    try:
        return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(milliseconds=value)
    except OverflowError:
        return ''


# ---- the app's files ----------------------------------------------------------------------------

def _relative(context, path):
    return str(context.get_relative_path(path)).replace('\\', '/')


def _with_user(rows):
    """rows (each ending in its file's relative path) for the report.

    A row from a rollback snapshot that repeats a row of the live file is left out. In the
    rest the path becomes the Android user, which names the snapshot the row came from.
    """
    return [row[:-1] + (store_user(row[-1]),) for row in without_snapshot_repeats(rows)]


def _named(context, name):
    """[(path, relative path)] of the kept storage view of every matched file called ``name``."""
    found = []
    for path in unique_files(context):
        relative = _relative(context, path)
        if relative.rsplit('/', 1)[-1] == name:
            found.append((str(path), relative))
    return found


def _preferences(path):
    """{name: text} of the string entries of a shared preferences file; {} when it does not parse."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, LookupError, OSError, ValueError) as error:  # the last two: its encoding name
        logfunc(f'BHIM: {os.path.basename(path)} was not read: {error}')
        return {}
    return {entry.get('name'): entry.text or '' for entry in root.iter('string') if entry.get('name')}


def _credentials(context):
    """{app data folder: (64-byte Realm key, vpa value, path)} from every BHIMPreferences.xml with a key."""
    found = {}
    for path, relative in _named(context, _PREFERENCES):
        values = _preferences(path)
        stored = values.get('base64EncryptionKey', '')
        if not stored and 'ks_base64EncryptionKey' in values:
            logfunc(f'BHIM: {relative} holds the Realm key only as the encrypted entry '
                    f'ks_base64EncryptionKey, which is not decrypted here')
        try:
            key = base64.b64decode(stored, validate=True)
        except (binascii.Error, ValueError):
            key = b''
        if len(key) == _KEY_SIZE:
            found[app_folders(relative, _PACKAGE)[0]] = (key, values.get('vpa', ''), path)
        elif stored:
            logfunc(f'BHIM: base64EncryptionKey in {relative} is not a 64-byte key')
    return found


# ---- the encrypted Realm ------------------------------------------------------------------------

def _decrypt_realm(data, key):
    """(plain file, pages verified, pages that failed) for an encrypted Realm file's bytes.

    Each 4096-byte IV table page is followed by the 64 data pages it describes. A data page is
    decrypted only when the HMAC-SHA224 of its ciphertext matches one of the two the table
    stores for it; the first is tried, then the one kept from the write before. Every other
    page is returned as zeros, so every later page keeps its offset. It is counted as failed
    unless its ciphertext is all zeros: Realm Core writes a page's table entry before the
    page, so ciphertext under an entry never written (iv1 of 0) means the table was lost.
    """
    aes_key, mac_key = key[:32], key[32:]
    plain = bytearray()
    verified = failed = 0
    position = 0
    while position + _PAGE <= len(data):
        table = data[position:position + _PAGE]
        position += _PAGE
        for entry in range(_PAGES_PER_BLOCK):
            if position + _PAGE > len(data):
                break
            page = data[position:position + _PAGE]
            position += _PAGE
            start = entry * _ENTRY
            iv1, mac1 = table[start:start + 4], table[start + 4:start + 32]
            iv2, mac2 = table[start + 32:start + 36], table[start + 36:start + 64]
            used = None
            if iv1 != _NO_IV:
                mac = hmac.new(mac_key, page, hashlib.sha224).digest()
                if hmac.compare_digest(mac, mac1):
                    used = iv1
                elif iv2 != _NO_IV and hmac.compare_digest(mac, mac2):
                    used = iv2
                elif any(page):
                    failed += 1
            elif any(page):
                failed += 1
            if used is None:
                plain += bytes(_PAGE)
                continue
            verified += 1
            # The IV is the stored 4 bytes, then the page's offset in the plain file, then zeros.
            vector = used + struct.pack('<Q', len(plain)) + bytes(4)
            plain += AES.new(aes_key, AES.MODE_CBC, vector).decrypt(page)
    return bytes(plain), verified, failed


def _open_realm(path, relative, candidates):
    """(tables, account UPI ID, preferences path) of the encrypted Realm at ``path``.

    ``candidates`` are entries of _credentials, the app data folder's own first. The first
    whose key verifies any page is used, and its UPI ID and path are the ones returned, so all
    three come from one preferences file. (None, '', None) when no key opens the file.
    """
    closed = (None, '', None)
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
    except OSError as error:
        logfunc(f'BHIM: {relative} was not read: {error}')
        return closed
    if data[16:20] == b'T-DB':
        logfunc(f'BHIM: {relative} is a plain Realm, not an encrypted one; it was not read')
        return closed
    for key, vpa, preferences in candidates:
        plain, verified, failed = _decrypt_realm(data, key)
        if verified:
            return _realm_tables(plain, relative, verified, failed), vpa, preferences
    logfunc(f'BHIM: {relative} was not decrypted: no page verified under '
            f'{len(candidates)} key(s) from BHIMPreferences.xml')
    return closed


def _realm_tables(plain, relative, verified, failed):
    """{class name: table} of the current version of a decrypted Realm, or None.

    The plain copy lives in a temporary folder only while the repository's Realm reader
    reads it.
    """
    if failed:
        logfunc(f'BHIM: {failed} page(s) of {relative} could not be verified and were read as zeros '
                f'({verified} verified); Realm itself refuses to open such a file, and rows from it may '
                f'be missing, incomplete or repeated')
    parsed = None
    with tempfile.TemporaryDirectory(prefix='bhim-realm-', ignore_cleanup_errors=True) as folder:
        plain_path = os.path.join(folder, _REALM)
        with open(plain_path, 'wb') as handle:
            handle.write(plain)
        try:
            parsed = parse_realm_file(plain_path)
        except _REALM_ERRORS as error:
            logfunc(f'BHIM: the decrypted {relative} was not parsed: {type(error).__name__}: {error}')
    if os.path.exists(folder):
        logfunc(f'BHIM: the temporary folder {folder}, which holds the decrypted copy of {relative}, '
                f'could not be removed; remove it by hand')
    if parsed is None:
        return None
    if not parsed.get('header'):
        logfunc(f'BHIM: the decrypted {relative} has no Realm header')
        return None
    if parsed.get('reason'):
        logfunc(f'BHIM: {relative}: {parsed["reason"]}')
    tables = {}
    for name, table in (parsed.get('active') or {}).items():
        count = table.get('row_count') if isinstance(table, dict) else None
        if isinstance(count, int) and count > len(plain):
            logfunc(f'BHIM: {name} of {relative}: row count {count} is larger than the file\'s size in '
                    f'bytes; table not read')
            continue
        tables[name] = table
    if not tables:
        logfunc(f'BHIM: no table was read from the current version of the decrypted {relative} '
                f'({len(plain)} plain bytes, {verified} page(s) verified); the file may be cut short')
    return tables


def _realms(context):
    """Yield (source paths, relative path, account UPI ID, tables) for every default.realm.

    The source paths are the Realm and, when it opened, the preferences file whose key opened
    it, which is also where the account UPI ID comes from.
    """
    credentials = _credentials(context)
    for path, relative in _named(context, _REALM):
        candidates = [credentials[folder] for folder in app_folders(relative, _PACKAGE) if folder in credentials]
        if not candidates:
            logfunc(f'BHIM: {relative} was not decrypted: no BHIMPreferences.xml with a '
                    f'base64EncryptionKey was found for its app data folder')
            yield [path], relative, '', None
            continue
        tables, vpa, preferences = _open_realm(path, relative, candidates)
        yield [path] + ([preferences] if preferences else []), relative, vpa, tables


def _joined_sources(sources):
    """The source paths, each once, in the order they were read."""
    return '\n'.join(dict.fromkeys(sources))


def _rows(tables, name):
    """The rows of class ``name`` as {column name: value} dicts, in the order the reader gives."""
    table = (tables or {}).get(f'class_{name}')
    if not table:
        return []
    names = table.get('column_names') or []
    columns = table.get('columns') or {}
    rows = []
    for index in range(table.get('row_count') or 0):
        row = {}
        for position, column in enumerate(names):
            values = columns.get(position)
            row[column] = values[index] if values is not None and index < len(values) else None
        rows.append(row)
    return rows


def _linked(parents, column, targets, what, relative):
    """For each parent row, the embedded object its ``column`` points to ({} for none).

    The reader returns a link as the target's object key and a class's rows in key order,
    without the keys. An embedded object has exactly one parent, so when the parents'
    distinct keys number the target rows and no key is used twice, those keys are the target
    rows' keys and the n-th smallest key is the n-th row. In any other case the objects are
    not matched to their parents, the fields they would have filled stay empty and the run
    log says so.
    """
    keys = [row.get(column) for row in parents]
    used = [key for key in keys if isinstance(key, int) and not isinstance(key, bool)]
    if len(set(used)) != len(used) or len(used) != len(targets):
        if used or targets:
            logfunc(f'BHIM: {relative}: the {what} objects were not matched to their transactions: '
                    f'{len(used)} link(s), {len(set(used))} distinct, {len(targets)} object(s)')
        return [{} for _ in parents]
    position = {key: index for index, key in enumerate(sorted(used))}
    return [targets[position[key]] if key in position else {} for key in keys]


# ---- transactions -------------------------------------------------------------------------------

#: (list class, details class, payer, payee and bill classes).
_OWN = ('TransactionSchema', 'TransactionDetailsV1', 'PayerInfo', 'PayeeInfo', 'Bill')
_CIRCLE = ('UPICircleTransactionSchema', 'UpiCircle_Details', 'CirclePayerInfo', 'CirclePayeeInfo', 'CircleBill')


def _references(payload, side):
    """The entries of the payload's npciResponse.Ref list whose type is ``side``."""
    listed = _dict(payload.get('npciResponse')).get('Ref')
    return [entry for entry in listed if isinstance(entry, dict) and entry.get('type') == side] \
        if isinstance(listed, list) else []


def _joined(entries, field):
    return '; '.join(_text(entry.get(field)) for entry in entries if entry.get(field) not in (None, ''))


def _role(account_vpa, payer_vpa, payee_vpa):
    """Which side of a transaction carries the UPI ID the app's preferences store."""
    if not account_vpa:
        return ''
    sides = [side for side, vpa in (('Payer', payer_vpa), ('Payee', payee_vpa)) if vpa == account_vpa]
    return ' and '.join(sides)


def _transactions(tables, classes, account_vpa, relative):
    """One record per transaction id of a list class and its details class."""
    list_class, details_class, payer_class, payee_class, bill_class = classes
    listed = _rows(tables, list_class)
    payers = _linked(listed, 'payerInfo', _rows(tables, payer_class), payer_class, relative)
    payees = _linked(listed, 'payeeInfo', _rows(tables, payee_class), payee_class, relative)
    bills = _linked(listed, 'bill', _rows(tables, bill_class), bill_class, relative)

    by_id = {}
    order = []
    for index, row in enumerate(listed):
        key = ('list', row.get('id')) if isinstance(row.get('id'), str) and row.get('id') else ('list row', index)
        by_id[key] = {'list': row, 'payer': payers[index], 'payee': payees[index], 'bill': bills[index]}
        order.append(key)
    for index, row in enumerate(_rows(tables, details_class)):
        key = ('list', row.get('id')) if isinstance(row.get('id'), str) and row.get('id') else ('details row', index)
        if key not in by_id:
            by_id[key] = {}
            order.append(key)
        by_id[key]['details'] = row

    records = []
    unread = 0
    for key in order:
        entry = by_id[key]
        row = entry.get('list') or {}
        details = entry.get('details') or {}
        payload = _json(details.get('payLoad'))
        unread += bool(details.get('payLoad')) and not payload
        payer = entry.get('payer') or {}
        payee = entry.get('payee') or {}
        bill = entry.get('bill') or {}
        payload_payer = _dict(payload.get('payerInfo'))
        payload_payee = _dict(payload.get('payeeInfo'))
        info = _dict(payload.get('txnInfo'))
        geo = _dict(info.get('geoCode'))
        payer_refs = _references(payload, 'PAYER')
        payee_refs = _references(payload, 'PAYEE')
        payer_vpa = _first(payer.get('vpa'), details.get('payerVpa'), payload_payer.get('vpa'), payload.get('payerVpa'))
        payee_vpa = _first(payee.get('vpa'), details.get('payeeVpa'), payload_payee.get('vpa'), payload.get('payeeVpa'))
        if 'list' in entry and 'details' in entry:
            stored_in = f'{list_class} and {details_class}'
        else:
            stored_in = list_class if 'list' in entry else details_class
        records.append({
            # The details class holds the two times as Realm dates, which the reader returns to the
            # second; the list row and the payload hold them as text with milliseconds.
            'created': _first(_iso(row.get('createdAt')), _iso(payload.get('createdAt')),
                              _realm_date(details.get('createdAt'))),
            'updated': _first(_iso(row.get('updatedAt')), _iso(payload.get('updatedAt')),
                              _realm_date(details.get('updatedAt'))),
            'type': _text(_first(row.get('type'), details.get('type'), payload.get('type'))),
            'status': _text(_first(row.get('status'), details.get('status'), payload.get('status'))),
            'amount': _first(_number(row.get('amount')), _number(details.get('amount')),
                             _number(payload.get('amount'))),
            'currency': _text(payload.get('currency')),
            'role': _role(account_vpa, payer_vpa, payee_vpa),
            'payer_name': _text(_first(payer.get('name'), payload_payer.get('name'))),
            'payer_vpa': _text(payer_vpa),
            'payer_bank': _text(_first(payer.get('bankName'), payload_payer.get('bankName'))),
            'payer_account': _text(_first(payer.get('maskedAccountNumber'), details.get('maskedAccountNumber'),
                                          payload_payer.get('maskedAccountNumber'))),
            'payer_registered': _joined(payer_refs, 'regName'),
            'payer_ifsc': _joined(payer_refs, 'IFSC'),
            'payer_account_type': _joined(payer_refs, 'accType'),
            'secondary_name': _text(_first(payer.get('secondaryUserName'), payload_payer.get('secondaryUserName'))),
            'secondary_vpa': _text(_first(payer.get('secondaryUserVpa'), payload_payer.get('secondaryUserVpa'))),
            'payer_role': _text(_first(payer.get('role'), payload_payer.get('role'))),
            'payee_name': _text(_first(payee.get('name'), details.get('payeeName'), payload_payee.get('name'))),
            'payee_vpa': _text(payee_vpa),
            'payee_registered': _joined(payee_refs, 'regName'),
            'payee_ifsc': _joined(payee_refs, 'IFSC'),
            'payee_account_type': _joined(payee_refs, 'accType'),
            'payee_code': _text(_first(payee.get('code'), payload_payee.get('code'))),
            'reference': _text(_first(payload.get('custRef'), info.get('custRef'))),
            'remarks': _text(payload.get('remarks')),
            'initiation': _text(_first(row.get('txnInitiationType'), payload.get('txnInitiationType'))),
            'error': _text(_dict(payload.get('npciResponse')).get('errCode')),
            'biller': _text(bill.get('billerName')),
            'bill_status': _text(_first(row.get('billStatus'), bill.get('status'), payload.get('billStatus'))),
            'self_initiated': _text(_first(row.get('selfInitiated'), details.get('selfInitiated'),
                                           payload.get('selfInitiated'))),
            'geo': ', '.join(_text(geo.get(part)) for part in ('latitude', 'longitude')) if geo else '',
            'tr': _text(info.get('tr')),
            'request_id': _text(payload.get('upiRequestId')),
            'id': _text(_first(row.get('id'), details.get('id'))),
            'stored_in': stored_in,
        })
    if unread:
        logfunc(f'BHIM: {relative}: {unread} {details_class} payLoad value(s) are not a JSON object; '
                f'their payLoad columns are blank')
    return records


#: The record fields behind the columns of BHIM Transactions, in column order. BHIM UPI Circle
#: Transactions adds three after the payer's account type.
_FIELDS = (
    'created', 'updated', 'type', 'status', 'amount', 'currency', 'role', 'payer_name', 'payer_vpa',
    'payer_bank', 'payer_account', 'payer_registered', 'payer_ifsc', 'payer_account_type', 'payee_name',
    'payee_vpa', 'payee_registered', 'payee_ifsc', 'payee_account_type', 'payee_code', 'reference', 'remarks',
    'initiation', 'error', 'biller', 'bill_status', 'self_initiated', 'geo', 'tr', 'request_id',
    'id', 'stored_in',
)
_SPLIT = _FIELDS.index('payee_name')
_CIRCLE_FIELDS = _FIELDS[:_SPLIT] + ('payer_role', 'secondary_name', 'secondary_vpa') + _FIELDS[_SPLIT:]


def _transaction_rows(context, classes, fields):
    """(rows, source paths) of one pair of transaction classes over every default.realm."""
    data_list = []
    sources = []
    for paths, relative, account_vpa, tables in _realms(context):
        sources.extend(paths)
        for record in _transactions(tables, classes, account_vpa, relative):
            data_list.append(tuple(record[field] for field in fields) + (relative,))
    return _with_user(data_list), _joined_sources(sources)


@artifact_processor
def get_bhim_transactions(context):
    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Type (as stored)', 'Status (as stored)',
        ('Amount', 'number'), 'Currency', 'App Account Role', 'Payer Name', 'Payer UPI ID', 'Payer Bank',
        'Payer Account (masked)', 'Payer Registered Name', 'Payer IFSC', 'Payer Account Type', 'Payee Name',
        'Payee UPI ID', 'Payee Registered Name', 'Payee IFSC', 'Payee Account Type', 'Payee Code (as stored)',
        'Customer Reference', 'Remarks', 'Initiation Type (as stored)', 'Error Code (as stored)', 'Biller Name',
        'Bill Status (as stored)', 'Self Initiated (as stored)', 'Geo Code (as stored)', 'txnInfo tr (as stored)',
        'UPI Request ID', 'Transaction ID', 'Stored In', 'Android User',
    )
    data_list, source_path = _transaction_rows(context, _OWN, _FIELDS)
    return data_headers, data_list, source_path


@artifact_processor
def get_bhim_circle_transactions(context):
    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Type (as stored)', 'Status (as stored)',
        ('Amount', 'number'), 'Currency', 'App Account Role', 'Payer Name', 'Payer UPI ID', 'Payer Bank',
        'Payer Account (masked)', 'Payer Registered Name', 'Payer IFSC', 'Payer Account Type',
        'Payer Role (as stored)', 'Secondary User Name', 'Secondary User UPI ID', 'Payee Name',
        'Payee UPI ID', 'Payee Registered Name', 'Payee IFSC', 'Payee Account Type', 'Payee Code (as stored)',
        'Customer Reference', 'Remarks', 'Initiation Type (as stored)', 'Error Code (as stored)', 'Biller Name',
        'Bill Status (as stored)', 'Self Initiated (as stored)', 'Geo Code (as stored)', 'txnInfo tr (as stored)',
        'UPI Request ID', 'Transaction ID', 'Stored In', 'Android User',
    )
    data_list, source_path = _transaction_rows(context, _CIRCLE, _CIRCLE_FIELDS)
    return data_headers, data_list, source_path


@artifact_processor
def get_bhim_chat_transactions(context):
    data_list = []
    sources = []
    for paths, relative, account_vpa, tables in _realms(context):
        sources.extend(paths)
        for row in _rows(tables, 'ChatTransactionSchema'):
            data_list.append((
                _iso(row.get('createdAt')), _realm_date(row.get('updatedAt')), _realm_date(row.get('expiry')),
                _text(row.get('type')), _text(row.get('status')), _number(row.get('amount')),
                _role(account_vpa, row.get('payerVpa'), row.get('payeeVpa')),
                _text(row.get('payerName')), _text(row.get('payerVpa')), _text(row.get('payerBankName')),
                _text(row.get('payerMaskedAccountNumber')), _text(row.get('payerRole')),
                _text(row.get('payerSecondaryUserName')),
                _text(row.get('payeeName')), _text(row.get('payeeVpa')), _text(row.get('payeeBankName')),
                _text(row.get('payeeMaskedAccountNumber')), _text(row.get('payeeCode')),
                _text(row.get('custRef')), _text(row.get('remarks')), _text(row.get('txnInitiationType')),
                _text(row.get('billStatus')), _text(row.get('selfInitiated')), _text(row.get('createdAt')),
                _text(row.get('id')), relative,
            ))
    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), ('Expiry', 'datetime'), 'Type (as stored)',
        'Status (as stored)', ('Amount', 'number'), 'App Account Role', 'Payer Name', 'Payer UPI ID',
        'Payer Bank', 'Payer Account (masked)', 'Payer Role (as stored)', 'Secondary User Name', 'Payee Name',
        'Payee UPI ID', 'Payee Bank', 'Payee Account (masked)', 'Payee Code (as stored)', 'Customer Reference',
        'Remarks', 'Initiation Type (as stored)', 'Bill Status (as stored)', 'Self Initiated (as stored)',
        'Created (as stored)', 'Transaction ID', 'Android User',
    )
    return data_headers, _with_user(data_list), _joined_sources(sources)


@artifact_processor
def get_bhim_people(context):
    data_list = []
    sources = []
    for paths, relative, _account_vpa, tables in _realms(context):
        sources.extend(paths)
        for row in _rows(tables, 'PeopleSchema'):
            data_list.append((
                _text(row.get('registeredName')), _text(row.get('vpa')), _text(row.get('number')),
                _text(row.get('type')), _text(row.get('isFavourite')), _text(row.get('isRecent')),
                _text(row.get('isNewVpa')), _text(row.get('id')), relative,
            ))
    data_headers = (
        'Registered Name', 'UPI ID', 'Number', 'Type (as stored)', 'Favourite (as stored)',
        'Recent (as stored)', 'New UPI ID (as stored)', 'ID', 'Android User',
    )
    return data_headers, _with_user(data_list), _joined_sources(sources)


# ---- account ------------------------------------------------------------------------------------

@artifact_processor
def get_bhim_account(context):
    data_list = []
    sources = []
    for path, relative in _named(context, _PREFERENCES):
        sources.append(path)
        values = _preferences(path)
        if not values:
            continue
        data_list.append((
            values.get('mobileNumber', ''), values.get('vpa', ''), values.get('customerId', ''),
            values.get('bankName', ''), values.get('bankCode', ''), values.get('deviceId', ''),
            values.get('appVersion', ''), values.get('languagePref', ''), values.get('referralCode', ''),
            values.get('passcodeSet', ''), values.get('biometricSet', ''),
            values.get('isLocationPermissionGranted', ''), _text(_json(values.get('store')).get('gdprCreatedAt')),
            _milliseconds(values.get('lastTransactionTimeStamp')), _iso(values.get('directTokenExpiry')),
            values.get('userUniqueId', ''), relative,
        ))
    data_headers = (
        'Mobile Number', 'UPI ID', 'Customer ID', 'Bank Name', 'Bank Code', 'Device ID', 'App Version',
        'Language', 'Referral Code', 'Passcode Set (as stored)', 'Biometric Set (as stored)',
        'Location Permission Granted (as stored)', 'gdprCreatedAt (as stored)',
        ('lastTransactionTimeStamp', 'datetime'), ('Direct Token Expiry', 'datetime'),
        'User Unique ID', 'Android User',
    )
    return data_headers, _with_user(data_list), _joined_sources(sources)


# ---- MoEngage app events ------------------------------------------------------------------------

def _event(event, meta, stored_in, retry, gtime, relative):
    """One report row for a MoEngage event object."""
    session = _dict(meta.get('session'))
    return (
        _milliseconds(event.get('EVENT_G_TIME')), _text(event.get('EVENT_ACTION')),
        _text(event.get('EVENT_ATTRS')), _text(event.get('EVENT_ATTRS_CUST')),
        _text(event.get('EVENT_L_TIME')), _iso(session.get('start_time')), _text(session.get('session_id')),
        _iso(meta.get('request_time')), _text(retry), _text(gtime), stored_in, relative,
    )


def _batch_events(path, relative):
    """The event rows of the BATCH_DATA table of one MoEngage database."""
    rows = []
    if not does_table_exist_in_db(path, 'BATCH_DATA'):
        logfunc(f'BHIM: BATCH_DATA of {relative} was not read')
        return rows
    try:
        for row_id, batch, retry in get_sqlite_db_records(
                path, 'SELECT _id, batch_data, retry_count FROM BATCH_DATA ORDER BY _id'):
            stored = _json(batch)
            events = stored.get('viewsInfo')
            if not isinstance(events, list):
                logfunc(f'BHIM: BATCH_DATA row {row_id} of {relative} holds no event list')
                continue
            kept = [event for event in events if isinstance(event, dict)]
            if len(kept) != len(events):
                logfunc(f'BHIM: BATCH_DATA row {row_id} of {relative}: {len(events) - len(kept)} '
                        f'entry(ies) of its event list are not objects and were skipped')
            for event in kept:
                rows.append(_event(event, _dict(stored.get('meta')), 'BATCH_DATA', retry, None, relative))
    except sqlite3.Error as error:
        logfunc(f'BHIM: reading BATCH_DATA of {relative} stopped: {type(error).__name__}')
    return rows


def _datapoint_events(path, relative):
    """The event rows of the DATAPOINTS table of one MoEngage database."""
    rows = []
    if not does_table_exist_in_db(path, 'DATAPOINTS'):
        return rows
    try:
        for row_id, gtime, details in get_sqlite_db_records(
                path, 'SELECT _id, gtime, details FROM DATAPOINTS ORDER BY _id'):
            event = _json(details)
            if not event:
                logfunc(f'BHIM: DATAPOINTS row {row_id} of {relative} is not a JSON object')
                continue
            rows.append(_event(event, {}, 'DATAPOINTS', '', gtime, relative))
    except sqlite3.Error as error:
        logfunc(f'BHIM: reading DATAPOINTS of {relative} stopped: {type(error).__name__}')
    return rows


@artifact_processor
def get_bhim_app_events(context):
    data_list = []
    sources = []
    for path in unique_files(context):
        path = str(path)
        if is_sqlite_sidecar(path) or os.path.basename(path) != 'MOEInteractions':
            continue
        sources.append(path)
        relative = _relative(context, path)
        data_list.extend(_batch_events(path, relative))
        data_list.extend(_datapoint_events(path, relative))
    data_headers = (
        ('Event Time', 'datetime'), 'Event (as stored)', 'Attributes (as stored)',
        'Custom Attributes (as stored)', 'Device Local Time (as stored)', ('Session Start', 'datetime'),
        'Session ID', ('Batch Request Time', 'datetime'), 'Retry Count (as stored)',
        'DATAPOINTS gtime (as stored)', 'Stored In',
        'Android User',
    )
    return data_headers, _with_user(data_list), _joined_sources(sources)
