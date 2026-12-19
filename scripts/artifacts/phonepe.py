"""Parses PhonePe (com.phonepe.app): transactions, linked bank accounts and UPI IDs, chat, saved
locations, the SMS copies the app buffers, the stored user account records, the notifications its
message transport stored, its queued analytics events and the transaction list it caches in a
DataStore file.

The databases are Room databases in WAL mode; on the tested device accounts_db kept its only
row in the -wal, so the paths take the sidecars and every database is opened read-only with the
log applied.

Three stores looked unreadable and are only encoded: BullhornDatabase payloads are base64 of
JSON, the files under cache and files named *event_cache* and *_uil_data* are queue files of
JSON events, and files/datastore/*.preferences_pb are protobuf holding JSON text. They are decoded.

databases/mdb and a second database whose file name is a UUID begin with the ASCII header
"SQLitecrypt.com!" instead of the SQLite header and are not read; this module holds no decryption.
"""

__artifacts_v2__ = {
    "get_phonepe_transactions": {
        "name": "PhonePe Transactions",
        "description": "Parses the transactions PhonePe keeps in phonepe_core (transaction_core): time, type, "
                       "state, the History category, amount, the counterparty's name, UPI ID and phone, the "
                       "biller account, the message, the owner's instruments with their amounts, UTRs, "
                       "response and error codes and the payment references.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per transaction_core row, read from its tstore_data and instruments JSON. The "
                 "counterparty is tstore_data 'from' for RECEIVED_PAYMENT and 'to' for SENT_PAYMENT; for "
                 "PHONE_RECHARGE (bill payments on the tested device) it is the biller (feedSource "
                 "providerName) and Biller Account is contactId; for APP it is the merchant id; a 'from' or 'to' "
                 "entry that holds no name, UPI ID, phone or type is treated as absent. Counterparty Type is "
                 "the stored type of that 'from' or 'to' entry and is blank for the other transaction types, "
                 "which store none (the 3 PHONE_RECHARGE rows and the APP row on the tested device). "
                 "Amount (paise, as stored) is "
                 "tstore_data amount, or, when that is not a number, the sum of the 'to' amounts for a sent "
                 "payment when each of them is one; a stored amount that is not a number is otherwise "
                 "reported as stored with Amount (INR) blank. Amount (INR) is the amount divided by 100. "
                 "The paise unit and the identifiers were "
                 "matched by the contributor against the app's own exported statement for one test device, "
                 "not taken from vendor documentation: each of the statement's 18 rows up to the extraction "
                 "matched a row here on its transaction id (the statement prints Transaction ID or Global "
                 "Payment ID), all 18 amounts equalled the stored value divided by 100, and all 13 UTRs the "
                 "statement printed were in UTR. One statement payment can be several rows here sharing a "
                 "Global Payment ID: a bill payment was a PHONE_RECHARGE row and a SENT_PAYMENT row of the "
                 "same amount (3 bills), a fee-bearing bill also had a PRICING_APPLICABLE row, an in-app "
                 "purchase was a SENT_PAYMENT and an APP row, and 2 P2P_ENRICHMENT rows matched no statement "
                 "row; count payments by Global Payment ID where a row stores one, not by row, and take a row "
                 "that stores none on its own Transaction ID and type (on the tested device 2 of the 25 rows "
                 "stored none, both P2P_ENRICHMENT). A cashback or refund credit has its "
                 "own Transaction ID while the statement shows the parent payment's id, which the row holds "
                 "in Global Payment ID and Original Transaction ID (context originalTransaction), so counting "
                 "by Global Payment ID groups the credit with that payment. Counterparty "
                 "names are as stored and can differ from the names in the statement. Owner Instruments lists each instrument "
                 "as type and amount as stored (paise), the masked account or card number or gift card "
                 "programme, and the UPI ID it went through; the instrument type is reported as stored and is not a statement of "
                 "payment method: on the tested device ACCOUNT was used for both a savings account and a "
                 "credit card linked for UPI, which is why an ACCOUNT instrument is followed by the bank id "
                 "and account type of the accounts row it names, and received payments the statement shows "
                 "as to an account were stored as EXTERNAL_VPA. Details holds the fee breakdown of PRICING_APPLICABLE rows, the cart of APP rows "
                 "and the group id of P2P_ENRICHMENT rows: the first of the three that holds a value. Type, State, Counterparty Type, Transfer Mode, "
                 "Response Code and Error Code are reported as stored; State held COMPLETED on all 25 rows of the "
                 "tested device. History Category is the row's entity.category value in "
                 "transaction_text_attribute, matched on transaction_id_type, shown as the name of the app's History "
                 "screen filter followed by the stored value in brackets; a stored value with no name "
                 "established is reported as stored, and History Category is blank where the row has no "
                 "entity.category (3 of the 25 rows on the tested device: the 2 P2P_ENRICHMENT rows and the "
                 "PRICING_APPLICABLE row). The names are not from vendor documentation: the contributor "
                 "matched them against screens of the app's History filters captured on the same account "
                 "about eight months after the extraction, on an app version that was not recorded. The 10 "
                 "newest rows whose show_on_history was 1 were on those screens, each under the category "
                 "filter named for its stored value (CAT_SENT, CAT_RECEIVED, CAT_RECHARGE_BILLPAY and "
                 "CAT_MERCHANT 2 rows each, CAT_MERCHANT_REFUND and CAT_CASHBACK 1 each). The History screen also "
                 "filters by instrument; those filters have no column here, since Owner Instruments holds each "
                 "instrument's stored type, and the same screens matched them to the stored types as UPI/Bank "
                 "account (ACCOUNT), Credit card (CREDIT_CARD), Gift cards (EGV) and External UPI ID "
                 "(EXTERNAL_VPA). Of the same 10, the "
                 "3 with an EGV instrument were all listed under Gift cards; 3 of the 4 with an ACCOUNT "
                 "instrument were on the captured part of the UPI/Bank account list and the fourth made up "
                 "the rest of its month's total; of the 3 with a CREDIT_CARD instrument one was on the "
                 "captured part of the Credit card list and that month's net total equalled the three "
                 "together; that one row, a credit to a CREDIT_CARD and an EGV, was listed under both "
                 "filters. Of the device's 5 rows with an EXTERNAL_VPA instrument, the 4 newest were on the "
                 "captured part of the External UPI ID list, each the only row of its month there and equal "
                 "to that month's total, so none of the device's 4 rows of those months with another "
                 "instrument type was on it; the fifth was older than the captured part. The 2 of them "
                 "among the 10 were not in the UPI/Bank account list or its month totals. "
                 "A History Category is not a statement that the app "
                 "lists the row as an entry of its own: the 4 SENT_PAYMENT rows whose show_on_history was 0 "
                 "held CAT_MERCHANT and shared a Global Payment ID with a PHONE_RECHARGE or APP row, and the "
                 "3 of them in the months captured were not on the Merchant payments list. show_on_history "
                 "is not reported by this artifact. Of transaction_text_attribute only entity.category is "
                 "read. Not parsed: its 17 other keys, transaction_numeric_attribute (6 keys) and "
                 "txn_search_token. On the tested device column.state, entity.type, paymentReference and "
                 "unitId repeated the row's own columns, entity.status held SUCCESS on all 25 rows, and the "
                 "numeric keys were the created and updated times and four flags, of which isInternalPayment "
                 "was 1 on exactly the 7 rows whose show_on_history was 0; what the flags and the remaining "
                 "keys mean was not established. Not parsed here and worth a later artifact: my_account and "
                 "my_account_last_transaction (biller accounts), payment_reminders, ledger_balance_sync "
                 "(split-bill ledgers) and nonContact (people the account dealt with who are not in the "
                 "phonebook); the txn_history_initial_batch_store preferences protobuf is read by PhonePe "
                 "Transaction History Cache. Other PhonePe stores "
                 "not parsed: phone_book_contacts, phone_contacts and suggested_contacts (copies of the "
                 "phonebook), wallet (one row of wallet state), BullhornDatabase (the app's message sync "
                 "transport) other than the notifications PhonePe Notifications reads: its chat copies, catalogue "
                 "instructions and the sync instructions sent on the account's own topics, whose metadata on both "
                 "tested devices held only ids (chat topic ids and UPI IDs the other artifacts report, and "
                 "reminder and system topic ids with nothing beside them), search.db (a full-text index "
                 "of app content), chimeraDB, AthenaDatabase and MaximusDatabase (configuration, experiments "
                 "and recommendations), ads_db, consent, kn_generic.db (app analytics events, a candidate for "
                 "later review), aikit.db (empty), and mdb and a second database whose file name is a UUID (on a second device also "
                 "AccountAggregatorDatabase), which begin with the header \"SQLitecrypt.com!\" and are not "
                 "read. Chat payment "
                 "cards (PhonePe Chat Messages) can name payments this table does not hold: on the tested "
                 "device 15 of 22 cards, 13 with State COMPLETED and 2 ERRORED, had no transaction_core row. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 25 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "get_phonepe_bank_accounts": {
        "name": "PhonePe Bank Accounts",
        "description": "Parses the bank and credit card accounts linked in PhonePe (phonepe_core accounts and "
                       "vpa_v2): holder name, masked account number, bank, IFSC, account type, the UPI IDs "
                       "created on each account with their creation times, and the stored flags.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per accounts row. UPI IDs are the vpa_v2 rows of the account as vpa@psp (the vpa "
                 "alone when it already holds an '@'), each with "
                 "its created_at time; on the tested device the transactions' instruments named "
                 "the savings account's ID in that form (prefix@ibl for its vpa_v2 row with psp ibl). First and Last UPI ID "
                 "Created are the earliest and latest of those times, not when the account was linked, which "
                 "the table does not record. A vpa_v2 row with no vpa or no account_id is not listed. A vpa_v2 row "
                 "with a vpa and no psp is a name with no provider, not a complete UPI ID: when vpa_v2 gives no "
                 "complete UPI ID for an account the UPI "
                 "IDs come from the account's vpas JSON, from entries that have both a prefix and a psp, and "
                 "only when that holds none either are the vpa_v2 names reported as stored. Account Number is as stored (masked by the app). Primary, Active, "
                 "Linked and UPI Lite Activated are reported as stored. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 2 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": "standard",
        "artifact_icon": "building-bank",
    },
    "get_phonepe_chat_messages": {
        "name": "PhonePe Chat Messages",
        "description": "Parses PhonePe chat messages (phonepe_core chatMessage, chatTopicMeta and topicMember): "
                       "time, direction, sender, the other member, text, and for a payment card its amount, "
                       "state, transaction id and the UPI ID it names.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Direction is Sent when the message's sourceMemberId is the topic's ownMemberId and Received "
                 "when it is another id; it is blank when the message has no sourceMemberId or the topic "
                 "has no ownMemberId, because the two cannot then be told apart. Conversation Key is the "
                 "database's report path and the Topic ID together, so that the same Topic ID in two app "
                 "data folders is not shown as one conversation; a message with no Topic ID is keyed on its own Message ID, or its row number when it has none, and is matched to no topic, so its Direction, Conversation and Other Member Phone are blank. Conversation is the name of the topic's other members (topicMember phonePeName, "
                 "merchantName or storeName) and Other Member Phone their masked phone as stored; both are blank when the topic has no ownMemberId, because the owner cannot then be left out of the member list. A chatTopicMeta or topicMember row with no topic id or no member id is matched to nothing. A payment "
                 "card's amount is stored in paise like the transactions' and Amount (INR) is it divided by 100; "
                 "on the tested device it matched the PhonePe "
                 "Transactions amount on all 7 cards whose transaction id is in transaction_core. Payment State and State are reported as "
                 "stored. Card UPI ID is the card's metaData externalVpa. A card with no message text of its "
                 "own (all 22 on the tested device) gets a Message the module composes from the card's "
                 "amount and payment state, 'Payment card: Rs <amount> <payment state>', so the row reads in "
                 "the conversation view; that line is not text the app stored, and a part the card does not "
                 "hold is left out of it. On the tested device the 28 "
                 "messages were 22 PAYMENT_INFO_CARD and 6 TEXT_MESSAGE; other content types are reported "
                 "with their stored type and no text. Deleted is isDeleted as stored and held 0 on all 28 rows. Not "
                 "parsed: chatTopic and topicSyncPointer (sync state), chatTopicLastMessage (a copy of each "
                 "topic's newest message). The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 28 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": "standard",
        "artifact_icon": "messages",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Created",
                "senderColumn": "Sender",
                "conversationLabelColumn": "Conversation",
            }
        },
    },
    "get_phonepe_locations": {
        "name": "PhonePe Locations",
        "description": "Parses the locations PhonePe keeps in phonepe_core (location): the stored namespace, "
                       "type and manual flag, the coordinates and the address fields.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "The table stores no time, so a row says the app held this location when the device was "
                 "imaged, not when it was recorded. Latitude and Longitude are used only when both are numbers, "
                 "or plain decimal text, that are finite with latitude within 90 and longitude within 180 "
                 "degrees; any other pair is left blank. Namespace, Type and Manual are reported as stored; on the "
                 "tested device the types were CURRENT_LOCATION and LAST_LOCATION. The address fields are "
                 "the app's own reverse geocoding as stored. On the tested device Title, City, District, State and "
                 "Country held one value on all 3 rows (all three places were in one city); they are kept "
                 "because they are the address the app stored with the coordinates. The test fixture is "
                 "synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 3 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": ["html", "tsv", "lava", "kml"],
        "artifact_icon": "map-pin",
    },
    "get_phonepe_sms": {
        "name": "PhonePe SMS Buffer",
        "description": "Parses the copies of SMS messages PhonePe buffers in inference_data_provider "
                       "(sms_buffer): time received, sender address, body and the subscription id stored with "
                       "it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row holds an SMS sender address, body and receive time as the app stored them. Whether "
                 "a row outlives the message in the phone's own SMS store has not been tested; compare with "
                 "the device's message store. "
                 "Which messages the app copies is not documented: on the tested device the 313 rows came "
                 "from 119 sender addresses over about 29 days, so the buffer is a recent window, not the "
                 "phone's SMS history. Subscription ID is complete_meta sub_id as stored. The test fixture is "
                 "synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 313 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/com.phonepe.app/databases/inference_data_provider*',),
        "output_types": "standard",
        "artifact_icon": "message-2",
    },
    "get_phonepe_account": {
        "name": "PhonePe Account",
        "description": "Parses the PhonePe user account records stored on the device (accounts_db account and "
                       "phonepe_core users): user id, display name, name, phone number, email and the stored verification "
                       "flags.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per account or users row; Table names which. On the tested device accounts_db held "
                 "its one row only in the -wal, and the two tables held the same name and phone under "
                 "different user id formats. Email held no value on both rows of the tested device. Email Verified and Phone Verified are "
                 "reported as stored. The "
                 "token columns of users are not read. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 2 rows; no sample data is "
                 "recorded for it.",
        "paths": (
            '*/com.phonepe.app/databases/accounts_db*',
            '*/com.phonepe.app/databases/phonepe_core*',
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
    },
    "get_phonepe_transaction_cache": {
        "name": "PhonePe Transaction History Cache",
        "description": "Parses the transaction list PhonePe keeps in the DataStore file "
                       "txn_history_initial_batch_store.preferences_pb: the fields PhonePe Transactions reports, "
                       "and the contact data and names stored with each entry.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per txnList entry. The file is a Jetpack DataStore preferences protobuf; its string "
                 "value (key txn_list_key on the tested device) is JSON whose txnList entries hold the "
                 "transaction_core columns under camel case names, tstoreData and instruments as JSON text. "
                 "The first 22 columns are built by the code PhonePe Transactions uses and its notes apply to "
                 "them, except that an ACCOUNT instrument is not followed by the bank id and account type, "
                 "which come from phonepe_core. There is no History Category column: the entries hold no "
                 "category, which PhonePe Transactions reads from another table of phonepe_core. Contact Data, Name, CBS Name, Contact Display Name and Show On "
                 "History are the entry's contactData, name, cbsName, contactDisplayName and showOnHistory as "
                 "stored; what the app puts in each was not established. On the tested device contactData "
                 "held a phone number, a name or a UPI ID on 7 of the 10 entries, and name, cbsName and "
                 "contactDisplayName were present together on 3 entries, where cbsName was in capitals and "
                 "differed from name. On the tested device Name and Contact Display Name were the same on "
                 "all 10 rows, Show On History held true on all 10 rows and State held COMPLETED on all 10 "
                 "rows; they are kept because each is its own stored field and other data may hold other "
                 "values. This is a second copy of recent transactions, not a longer history: on "
                 "the tested device all 10 entries were rows of transaction_core too (matched on "
                 "transactionIdType) and the tstoreData of each equalled that row's tstore_data when both were "
                 "parsed as JSON, so the artifact named no transaction PhonePe Transactions lacked; the 10 were "
                 "not the 10 newest of the 25 by created time: they were the 10 newest of the 18 rows whose "
                 "show_on_history was 1. The 22 shared columns equalled the PhonePe Transactions row on 6 entries and "
                 "differed only in Owner Instruments, by that bank id and account type, on the other 4. What "
                 "the artifact adds there is the five contact columns. Whether the file outlives a cleared "
                 "transaction_core was not tested. "
                 "The other DataStore files of the app hold settings and page templates and are not parsed. "
                 "The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 10 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/com.phonepe.app/files/datastore/txn_history_initial_batch_store.preferences_pb',),
        "output_types": "standard",
        "artifact_icon": "receipt",
    },
    "get_phonepe_notifications": {
        "name": "PhonePe Notifications",
        "description": "Parses the notification messages addressed to the account that PhonePe's message "
                       "transport stored (BullhornDatabase messageDataStore): time sent, intent, title, text, "
                       "placements, campaign and the reference a message asks the app to sync.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per messageDataStore row whose payload holds sentAt and a data object, for topics "
                 "the topic table does not store as GLOBAL. messageDataStore data is a JSON envelope; its "
                 "message payload is base64 of the JSON the sender put on the topic, which is what is decoded "
                 "here (all 2,004 payloads of the tested device decoded). A row shows that the message was in "
                 "the app's store when the device was imaged; it does not show that a notification was "
                 "displayed, opened or read. Sent and Expires are the payload's sentAt and expiresAt, "
                 "Transport Created the envelope's message created time; on the tested device Transport "
                 "Created was 6 ms to 2.4 hours after Sent, median 0.5 seconds. Intent is data "
                 "communicationIntent as stored: 276 PROMOTIONAL, 25 INFORMATIONAL and 13 TRANSACTIONAL on the "
                 "tested device. Title and Message are the distinct title and message texts of the message's "
                 "placements (template templateParams value), joined with '; ' when placements differ, and "
                 "Placements their scopes as stored (DRAWER, INBOX and BUBBLE on the tested device); 17 rows "
                 "there had no placement and so no text, and 29 had placements with different titles. Text is "
                 "reported as stored, markup included. On the "
                 "tested device 5 TRANSACTIONAL rows were titled Money Received with a message naming a sender "
                 "and an amount, and 2 named a credit card bill amount, masked card number and due date. Sync "
                 "Reference is params p of the message's syncSections and Sync Type their type as stored; all "
                 "8 references on the tested device were the Transaction ID of a PhonePe Transactions row, and "
                 "the field is otherwise unexplained. Addressed To is authorisedFor and Topic ID the "
                 "message's topicId. Addressed To held one value on all 314 rows of the tested device, the "
                 "User ID of the accounts_db account row, and Topic ID held one value on all 314 rows too, "
                 "CONSUMER_ followed by that User ID and @zencast; both are kept so that messages of a "
                 "second account, or of another topic not stored as GLOBAL, stay apart. Left out and counted in the run "
                 "log: messages of topics stored as GLOBAL, 408 on the tested device, all from a topic named "
                 "CONSUMER_phonepe_broadcast@zencast, none with authorisedFor, sent to every subscriber and "
                 "not to this account. Other messageDataStore rows on the tested device: 56 sync instructions "
                 "on the account's own topics (see the PhonePe Transactions notes), 1,166 instructions of a GLOBAL topic (catalogue and translation "
                 "syncs), 32 topic subscription notices and 28 chat messages, each of which PhonePe Chat "
                 "Messages also held (matched on message id and server message id), so they are not reported "
                 "a second time. The message table held 9 rows, all present in messageDataStore, and is not "
                 "read. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, com.phonepe.app version code 26022705), where this artifact gave 314 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/com.phonepe.app/databases/BullhornDatabase*',),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "get_phonepe_app_events": {
        "name": "PhonePe App Events",
        "description": "Parses the analytics events PhonePe holds in its queue files (cache *event_cache* and "
                       "files *_uil_data*): the event's times, app, category and type, the app state and "
                       "network stored with it, the SMS a bill or message event names, and the rest of its "
                       "event data as readable name: value pairs.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per event. The files are read as Square Tape QueueFile queues, the layout its "
                 "source documents (QueueFile.java lines 74 to 95 at "
                 "https://github.com/square/tape/blob/445cd3fd0a7b3ec48c9ea3e0e86663fe6d3735d8/tape/src/main/java/com/squareup/tape2/QueueFile.java): "
                 "a 16 or 32 byte header and a ring of elements, each a 4 byte length and its data. That the "
                 "app writes them with that library was not established; on the tested device every element "
                 "the six files' headers counted was read (211 elements in four files, none in two) and each "
                 "was JSON. An element is an event, "
                 "an event under 'value' of a wrapper of type Event, or a batch of such wrappers "
                 "(dataCollection). The files are queues, not a log of everything the app recorded: the tested "
                 "device held 214 events dated 2026-04-06 to 2026-04-18, and in files/foxtrot_uil_data_v2 the "
                 "16,693 bytes between the header and the first element were zero. That library overwrites a "
                 "removed element with zeros unless told not to (QueueFile.java line 724), so an element "
                 "already removed is not expected to remain; none was found. Why an event is still queued (not "
                 "yet sent, or kept) was not established. Adjusted Device "
                 "Time and Device Time are eventData adjusted_device_time and device_time, and Event Time the "
                 "event's time; a time of 0 is left blank. On the tested device adjusted_device_time was "
                 "device_time plus 529 to 538 ms on every event, time was within 62 ms of "
                 "adjusted_device_time on 202 events and 0 on the 12 events of app loginSDK. App State, "
                 "Selected Home Tab, Network and Mobile Data Type are eventData appState, selectedTabOnHome, "
                 "currentNetwork and mobileDataType as stored; what makes the app record FOREGROUND or "
                 "BACKGROUND was not established. SMS ID, SMS Sender and SMS Received are eventData smsId, "
                 "sender and timeReceived (epoch milliseconds) of events the app logs for an SMS it read "
                 "(NEXUS_EDGE_ events, among them NEXUS_EDGE_BILL_DETECTED and NEXUS_EDGE_MESSAGE_LOGGED). "
                 "On two tested devices smsId was the ID of a PhonePe SMS Buffer row on 41 of 48 such events "
                 "(17 of 24 on one, 24 of 24 on the other); where it was, sender equalled that row's Sender "
                 "Address on all 26 events holding a sender and timeReceived its Received time on all 15 "
                 "holding one. timeReceived is also stored on events with no smsId; on all 91 events of the "
                 "two devices that held it (21 and 70) it equalled the Received time of a PhonePe SMS Buffer "
                 "row. Provider ID, Category ID and Contact ID are eventData providerId, categoryId and "
                 "contactId as stored; what the app puts in them was not established (on the second device one "
                 "of the two contactId values was the account's phone number). Event Details lists the other eventData fields as name: value pairs in stored "
                 "order, a nested value as JSON text; it leaves out the fields above and those that held one "
                 "value on every event of a tested device (user id, device id, device make, model, resolution "
                 "and language, OS name and version, app version and code, host package, build track, token "
                 "type and analytics bundle version). Event Data is the whole eventData object as JSON text, "
                 "those fields included. Event Type is reported as stored and is not a statement "
                 "that the user did or saw something: what the app does before it records a type was not "
                 "established. On the tested device 136 of the 214 events were 54 "
                 "LOAD_SHED_INITIAL_HEALTH_STATUS_EVENT, 70 NEXUS_EDGE_ and 12 TOKEN_REFRESH_ events, and 162 "
                 "events stored appState BACKGROUND, 40 FOREGROUND and 12 none; types named for "
                 "notifications, screens and clicks were NOTIFICATION_RECEIVED (12), NOTIFICATION_POSTED (9), "
                 "NOTIFICATION_DISMISSED (1), ACTIVITY_VISITED (2), 31 LUI_ events, CCD_CARD_CONTROLS_CLICK (1) "
                 "and CCD_BS_CLICK (1). Queue files "
                 "that held no element on the tested device: cache/phonepe_event_cache_batch and "
                 "files/dash_uil_data_v2. Other files under files in the same layout hold sync bookkeeping "
                 "(table and row ids) or nothing and are not read. No queue on the tested device had wrapped "
                 "past the end of its file; the synthetic test fixture holds that case twice, once inside an "
                 "element's data and once inside an element's length, written by an encoder that shares no "
                 "code with this reader. "
                 "The counts in these notes come from the contributor's own test devices, private samples: "
                 "the tested device (Android 16, com.phonepe.app version code 26022705), where this artifact "
                 "gave 214 rows, and, where named, a second device (Android 15, version code 25090506), where "
                 "it gave 96; no sample data is recorded for it.",
        "paths": (
            '*/com.phonepe.app/cache/*event_cache*',
            '*/com.phonepe.app/files/*_uil_data*',
        ),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
}

import base64
import binascii
import datetime
import json
import math
import os
import re
import struct

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records,
                               is_sqlite_sidecar, logfunc, null_absent_columns)


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


def _databases(context, name):
    """The kept storage view of every database file named ``name`` (sidecars left out)."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) == name]


def _utc(ms):
    """A UTC datetime from epoch milliseconds, held as a number or as its digits in text; '' for
    nothing, zero, a negative value or anything else."""
    if isinstance(ms, str) and ms.isascii() and ms.isdigit() and len(ms) <= 18:
        ms = int(ms)
    if isinstance(ms, bool) or not isinstance(ms, (int, float)) or not ms > 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _json(text):
    """The JSON value stored in ``text``, or {} when it is empty or not JSON."""
    if not text:
        return {}
    try:
        return json.loads(text)
    except (TypeError, ValueError, RecursionError):  # RecursionError: nesting deeper than the decoder reads
        return {}


def _dict(value):
    return value if isinstance(value, dict) else {}


def _list(value):
    if isinstance(value, dict):
        return [value]
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def _value(value):
    return '' if value is None else value


def _text(value):
    """A stored value as text: '' for nothing, JSON for a nested JSON value, str() for the rest."""
    if value is None:
        return ''
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return str(value)


def _join(values):
    return '; '.join(_text(v) for v in values if v not in (None, ''))


def _key(value):
    """A stored id as text, for matching one table's rows (or a JSON field) to another's; '' when
    there is none.

    A NULL or empty id names nothing, so it is never matched to another NULL or empty id; 7 and '7'
    are the same id whichever way each side stored it; a JSON object or list is not an id.
    """
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return ''
    if isinstance(value, float):
        if not math.isfinite(value):
            return ''
        if value.is_integer():
            value = int(value)
    return str(value)


#: A plain decimal number. float() would also take '1_0', padded text and non-ASCII digits.
_DECIMAL = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')


def _number(value):
    """A finite float from a stored number or its plain decimal text, else None.

    A boolean, NaN, an infinity, an integer too large for a float and any other text or type is not
    a number here.
    """
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    if isinstance(value, str) and (len(value) > 40 or not _DECIMAL.fullmatch(value)):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _party(tstore, txn_type):
    """(name, UPI ID, phone, type, biller account) of the transaction's other end."""
    if txn_type == 'RECEIVED_PAYMENT':
        parties = _list(tstore.get('from'))
    elif txn_type == 'SENT_PAYMENT':
        parties = _list(tstore.get('to'))
    else:
        parties = []
    fields = (
        _join(p.get('name') or p.get('displayName') for p in parties),
        _join(p.get('fullVpa') or p.get('vpa') for p in parties),
        _join(p.get('phone') for p in parties),
        _join(p.get('type') for p in parties),
    )
    if any(fields):  # entries that name nobody do not stand in for the biller or merchant below
        return fields + ('',)
    feed = _dict(tstore.get('feedSource'))
    if feed:
        return _value(feed.get('providerName')), '', '', '', _value(tstore.get('contactId'))
    if tstore.get('merchantId'):
        return _value(tstore.get('merchantId')), '', '', '', ''
    return '', '', '', '', ''


def _amount(tstore, txn_type):
    """The transaction's amount in paise: tstore amount when it is a number, else the sum of a sent
    payment's 'to' amounts when each is one, else whatever tstore amount holds."""
    stored = tstore.get('amount')
    if _number(stored) is not None:
        return stored
    if txn_type == 'SENT_PAYMENT':
        amounts = [_number(p.get('amount')) for p in _list(tstore.get('to'))]
        if amounts and all(a is not None for a in amounts):
            total = sum(amounts)
            return int(total) if total.is_integer() else total
    return _value(stored)


def _rupees(paise):
    """paise / 100, or '' when the stored value is not a number (_number)."""
    number = _number(paise)
    return '' if number is None else round(number / 100, 2)


def _upi_id(vpa, psp):
    """(UPI ID, whether it is complete) of a vpa_v2 row: its vpa when that already holds an '@', else
    vpa@psp, else the vpa alone, which is a name with no provider and not a complete UPI ID."""
    vpa = _text(vpa)
    if '@' in vpa:
        return vpa, True
    if psp not in (None, ''):
        return f'{vpa}@{_text(psp)}', True
    return vpa, False


def _instrument(item, accounts=None):
    """'TYPE amount identifier (bank account type)' of one instrument; the bank and type come from the
    accounts row whose account_id the instrument names."""
    ident = _text(item.get('accountNumber') or item.get('maskCardNumber') or item.get('programName'))
    vpa = _text(item.get('vpa'))
    if vpa:
        ident = f'{ident} via {vpa}' if ident else vpa
    text = ' '.join(_text(v) for v in (item.get('type'), item.get('amount'), ident) if v not in (None, ''))
    account_id = _key(item.get('accountId'))
    linked = (accounts or {}).get(account_id) if account_id else None
    if linked:
        text += f' ({" ".join(str(v) for v in linked if v)})'
    return text


def _details(tstore, txn_type):
    """The first of amountDetails, the cart items and a P2P_ENRICHMENT's groupId that holds something."""
    details = _join(f"{_text(d.get('title'))} {_text(d.get('value'))}".strip()
                    for d in _list(tstore.get('amountDetails')))
    if details:
        return details
    parts = []
    for item in _list(_dict(tstore.get('appFeedContext')).get('cartItems')):
        when = _dict(item.get('dateOfTravel')).get('timestampInMillis')
        stations = (_dict(item.get('from')).get('stationName'), _dict(item.get('to')).get('stationName'))
        fields = (item.get('category'), stations[0], '->' if any(v not in (None, '') for v in stations) else '',
                  stations[1], _utc(when), item.get('itemId'))
        parts.append(' '.join(_text(v) for v in fields if v not in (None, '')))
    if _join(parts):
        return _join(parts)
    if txn_type == 'P2P_ENRICHMENT':
        return _value(tstore.get('groupId'))
    return ''


#: The names of the app's History screen filters for the stored values that were matched to one on a
#: device (the PhonePe Transactions notes say how). A value with no name here is reported as stored.
_HISTORY_CATEGORIES = {
    'CAT_SENT': 'Money sent', 'CAT_RECEIVED': 'Money received',
    'CAT_RECHARGE_BILLPAY': 'Recharge & bill payments', 'CAT_MERCHANT': 'Merchant payments',
    'CAT_MERCHANT_REFUND': 'Refunds', 'CAT_CASHBACK': 'Cashbacks',
}


def _named(values, names):
    """The distinct stored values, sorted, each as 'name (value)' when ``names`` holds a name for it and
    as stored when it does not."""
    stored = sorted({_text(v) for v in values if v not in (None, '')})
    return '; '.join(f'{names[v]} ({v})' if v in names else v for v in stored)


def _transaction_fields(created, updated, txn_type, state, tstore, instruments, txn_id, reference, accounts=None):
    """The 22 values PhonePe Transactions and PhonePe Transaction History Cache both report for one
    transaction (Created to Original Transaction ID), from its parsed tstore data and instruments."""
    context_info = _dict(tstore.get('context'))
    name, vpa, phone, party_type, biller = _party(tstore, txn_type)
    response = tstore.get('responseCode') or _dict(tstore.get('paymentResponse')).get('responseCode')
    return (
        _utc(created), _utc(updated), _value(txn_type), _value(state),
        _rupees(_amount(tstore, txn_type)), _amount(tstore, txn_type),
        name, vpa, phone, party_type, biller, _value(context_info.get('message')),
        _value(context_info.get('transferMode')), _join(_instrument(i, accounts) for i in instruments),
        _join(i.get('utr') for i in instruments), _value(response),
        _value(tstore.get('processed.errorCode')), _details(tstore, txn_type), _value(txn_id),
        _value(reference), _value(tstore.get('globalPaymentId')),
        _value(_dict(context_info.get('originalTransaction')).get('transactionId')),
    )


@artifact_processor
def get_phonepe_transactions(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'transaction_core'):
            logfunc(f'PhonePe: no transaction_core in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        accounts = {}
        if does_table_exist_in_db(db_path, 'accounts'):
            accounts = {_key(account_id): (bank, kind) for account_id, bank, kind in _records(
                db_path, 'SELECT account_id, bank_id, account_type FROM accounts')
                        if _key(account_id)}
        categories = {}
        if does_table_exist_in_db(db_path, 'transaction_text_attribute'):
            for id_type, category in _records(
                    db_path, "SELECT transaction_id_type, attribute_value FROM transaction_text_attribute "
                             "WHERE attribute_key = 'entity.category'"):
                if _key(id_type):
                    categories.setdefault(_key(id_type), []).append(category)
        for row in _records(db_path, '''
                SELECT timestamp_created, timestamp_updated, type, state, tstore_data, instruments,
                       transaction_id, payment_reference, transaction_id_type
                FROM transaction_core ORDER BY timestamp_created'''):
            created, updated, txn_type, state, tstore_text, instruments_text, txn_id, reference, id_type = row
            fields = _transaction_fields(
                created, updated, txn_type, state, _dict(_json(tstore_text)), _list(_json(instruments_text)),
                txn_id, reference, accounts)
            category = _named(categories.get(_key(id_type), ()), _HISTORY_CATEGORIES)
            data_list.append(fields[:4] + (category,) + fields[4:] + (source,))

    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Type (as stored)', 'State (as stored)',
        'History Category',
        ('Amount (INR)', 'number'), 'Amount (paise, as stored)', 'Counterparty', 'Counterparty UPI ID',
        'Counterparty Phone',
        'Counterparty Type (as stored)', 'Biller Account', 'Message', 'Transfer Mode (as stored)',
        'Owner Instruments', 'UTR', 'Response Code (as stored)',
        'Error Code (as stored)', 'Details',
        'Transaction ID', 'Payment Reference', 'Global Payment ID', 'Original Transaction ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_bank_accounts(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'accounts'):
            logfunc(f'PhonePe: no accounts table in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        vpas = {}
        if does_table_exist_in_db(db_path, 'vpa_v2'):
            for account_id, vpa, psp, created in _records(
                    db_path, 'SELECT account_id, vpa, psp, created_at FROM vpa_v2 ORDER BY created_at'):
                if vpa in (None, '') or not _key(account_id):
                    continue  # a row with no VPA names no UPI ID; one with no account id joins no account
                vpas.setdefault(_key(account_id), []).append(_upi_id(vpa, psp) + (created,))
        for row in _records(db_path, '''
                SELECT account_id, account_holder_name, account_no, bank_id, account_ifsc, account_type,
                       is_primary, is_active, is_linked, upi_lite_activated, vpas
                FROM accounts ORDER BY _id'''):
            (account_id, holder, number, bank, ifsc, kind, primary, active, linked, lite, vpas_text) = row
            rows = vpas.get(_key(account_id), []) if _key(account_id) else []
            ids = [(vpa, created) for vpa, complete, created in rows if complete]
            if not ids:
                # vpa_v2 gave no complete UPI ID for the account: the account's own vpas JSON is read,
                # and only when that holds none either is a vpa_v2 name with no provider reported.
                ids = [(f"{_text(entry.get('vpaPrefix'))}@{_text(psp.get('psp'))}", psp.get('createdAt'))
                       for entry in _list(_json(vpas_text)) for psp in _list(entry.get('psps'))
                       if _key(entry.get('vpaPrefix')) and _key(psp.get('psp'))]
            if not ids:
                ids = [(vpa, created) for vpa, _complete, created in rows]
            times = [stamp for stamp in (_utc(t) for _vpa, t in ids) if stamp]
            data_list.append((
                min(times) if times else '', max(times) if times else '', _value(holder),
                _value(number), _value(bank), _value(ifsc), _value(kind),
                _join(f"{vpa} ({_utc(t).strftime('%Y-%m-%d %H:%M:%S')} UTC)" if _utc(t) else vpa for vpa, t in ids),
                _value(primary), _value(active), _value(linked), _value(lite), _value(account_id), source,
            ))

    data_headers = (
        ('First UPI ID Created', 'datetime'), ('Last UPI ID Created', 'datetime'), 'Account Holder',
        'Account Number (as stored)', 'Bank', 'IFSC', 'Account Type', 'UPI IDs', 'Primary (as stored)',
        'Active (as stored)', 'Linked (as stored)', 'UPI Lite Activated (as stored)', 'Account ID',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_chat_messages(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'chatMessage'):
            logfunc(f'PhonePe: no chatMessage in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        own = {}
        if does_table_exist_in_db(db_path, 'chatTopicMeta'):
            # Ids are held as text (_key); a row with no topic id or no member id is left out, as an
            # empty id would match every other empty id.
            own = {_key(topic): _key(member) for topic, member in _records(
                db_path, 'SELECT topicId, ownMemberId FROM chatTopicMeta') if _key(topic) and _key(member)}
        members = {}
        if does_table_exist_in_db(db_path, 'topicMember'):
            for member_id, topic, name, merchant, store, phone in _records(db_path, '''
                    SELECT memberId, memberTopicId, phonePeName, merchantName, storeName, maskedPhoneNumber
                    FROM topicMember'''):
                if _key(topic) and _key(member_id):
                    members.setdefault(_key(topic), {})[_key(member_id)] = (
                        name or merchant or store or '', _value(phone))
        for number, row in enumerate(_records(db_path, '''
                SELECT createdTime, topicId, sourceMemberId, contentType, content, isDeleted, clientMessageId
                FROM chatMessage ORDER BY createdTime'''), 1):
            created, topic, sender_id, content_type, content_text, deleted, message_id = row
            body = _dict(_dict(_json(content_text)).get('content'))
            # A message with no topic id belongs to no topic's members or owner.
            topic_members = members.get(_key(topic), {}) if _key(topic) else {}
            own_id = own.get(_key(topic), '') if _key(topic) else ''
            sender_key = _key(sender_id)
            # Without the topic's own member id the owner cannot be left out of the member list.
            others = [m for k, m in topic_members.items() if k != own_id] if own_id else []
            # A message with no topic id is keyed on itself, not grouped with every other such message.
            if topic not in (None, ''):
                thread = topic
            elif message_id not in (None, ''):
                thread = f'no topic id, message {message_id}'
            else:
                thread = f'no topic id, row {number}'
            if sender_key and own_id and sender_key == own_id:
                direction, sender = 'Sent', 'Owner'
            else:
                # Without the topic's own member id a sender cannot be told from the owner.
                direction = 'Received' if sender_key and own_id else ''
                sender = (topic_members.get(sender_key, ('', ''))[0] if sender_key else '') or _value(sender_id)
            kind = content_type or body.get('contentType')
            if body.get('message') not in (None, ''):
                text = body.get('message')
            elif kind == 'PAYMENT_INFO_CARD':
                # Composed by the module from the card's amount and state; a part the card lacks is left out.
                amount = _rupees(body.get('amount'))
                parts = [f'Rs {amount}' if amount != '' else '', _text(body.get('paymentState'))]
                text = ' '.join(['Payment card:'] + [p for p in parts if p]) if any(parts) else 'Payment card'
            else:
                text = ''
            data_list.append((
                _utc(created), _utc(body.get('updatedAt')), direction, sender, _join(o[0] for o in others),
                text, _rupees(body.get('amount')), _value(body.get('amount')), _value(body.get('paymentState')), _value(body.get('state')),
                _value(body.get('transactionId')), _value(_dict(body.get('metaData')).get('externalVpa')),
                _value(body.get('instrumentUsed')), _join(o[1] for o in others), _value(kind),
                _value(deleted), _value(message_id), _value(topic), f'{source} | {thread}', source,
            ))

    data_headers = (
        ('Created', 'datetime'), ('Payment Updated', 'datetime'), 'Direction', 'Sender', 'Conversation',
        'Message', ('Amount (INR)', 'number'), 'Amount (paise, as stored)', 'Payment State (as stored)', 'State (as stored)', 'Transaction ID',
        'Card UPI ID', 'Instrument Used', 'Other Member Phone', 'Content Type', 'Deleted (as stored)',
        'Message ID', 'Topic ID', 'Conversation Key', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _pair(latitude, longitude):
    """(latitude, longitude) as floats when both are numbers (_number) within range, else (None, None)."""
    lat, lon = _number(latitude), _number(longitude)
    if lat is None or lon is None or not -90 <= lat <= 90 or not -180 <= lon <= 180:
        return None, None
    return lat, lon


@artifact_processor
def get_phonepe_locations(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'location'):
            logfunc(f'PhonePe: no location table in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for namespace, kind, manual, data in _records(
                db_path, 'SELECT namespace, type, manual, data FROM location ORDER BY _id'):
            place = _dict(_json(data))
            lat, lon = _pair(place.get('latitude'), place.get('longitude'))
            data_list.append((
                _value(namespace), _value(kind), _value(manual), _value(lat),
                _value(lon), _value(place.get('title')),
                _value(place.get('subLocality')), _value(place.get('locality')), _value(place.get('city')),
                _value(place.get('district')), _value(place.get('state')), _value(place.get('pincode')),
                _value(place.get('country')), source,
            ))

    data_headers = (
        'Namespace (as stored)', 'Type (as stored)', 'Manual (as stored)', ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), 'Title', 'Sub-locality', 'Locality', 'City', 'District', 'State', 'Pincode',
        'Country', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_sms(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'inference_data_provider'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'sms_buffer'):
            logfunc(f'PhonePe: no sms_buffer in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for received, address, body, meta, sms_id in _records(
                db_path, 'SELECT time_received, address, body, complete_meta, id FROM sms_buffer '
                         'ORDER BY time_received'):
            data_list.append((
                _utc(received), _value(address), _value(body), _value(_dict(_json(meta)).get('sub_id')),
                _value(sms_id), source,
            ))

    data_headers = (
        ('Received', 'datetime'), 'Sender Address', 'Body', 'Subscription ID (as stored)', 'ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_account(context):
    data_list = []
    sources = []
    queries = (
        ('accounts_db', 'account', '''
            SELECT user_id, user_display_name, user_name, user_phone_number, phone_num_e164, user_email,
                   email_verified, phone_number_verified, region_code
            FROM account'''),
        ('phonepe_core', 'users', '''
            SELECT user_id, NULL, user_name, user_phone_number, phone_num_e164, user_email, email_verified,
                   phone_number_verified, region_code
            FROM users ORDER BY _id'''),
    )
    for name, table, query in queries:
        for db_path in _databases(context, name):
            sources.append(db_path)
            if not does_table_exist_in_db(db_path, table):
                continue
            source = context.get_relative_path(db_path)
            for row in _records(db_path, query):
                data_list.append(tuple(_value(v) for v in row) + (f'{name} {table}', source))

    data_headers = (
        'User ID', 'Display Name', 'Name', 'Phone Number', 'Phone (E.164)', 'Email',
        'Email Verified (as stored)', 'Phone Verified (as stored)', 'Region', 'Table', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


# ---------------------------------------------------------------------------------------------------
# Stores that are encoded, not encrypted: base64 JSON payloads, a DataStore protobuf and queue files.
# ---------------------------------------------------------------------------------------------------

def _relative(context, path):
    """The evidence relative path of ``path`` with forward slashes and one leading slash."""
    return '/' + str(context.get_relative_path(path)).replace('\\', '/').lstrip('/')


def _found(context, predicate):
    """[(path, evidence relative path)] of the kept storage view of each found file whose relative path
    passes ``predicate``; SQLite sidecars are left out."""
    out = []
    for path in unique_files(context):
        path = str(path)
        relative = _relative(context, path)
        if not is_sqlite_sidecar(path) and predicate(relative):
            out.append((path, relative))
    return out


def _bytes(path, limit=None):
    """The file's bytes (its first ``limit`` when given), or b'' when it cannot be read."""
    try:
        with open(path, 'rb') as handle:
            return handle.read() if limit is None else handle.read(limit)
    except OSError as error:
        logfunc(f'PhonePe: could not read {os.path.basename(path)}: {error}')
        return b''


def _json_text(value):
    """A stored JSON value as compact JSON text with its characters unescaped (true and false for a
    boolean); '' for nothing or an empty object or list."""
    if value is None or (not isinstance(value, bool) and value in ('', {}, [])):
        return ''
    if isinstance(value, (dict, list, bool)):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    return str(value)


def _distinct(values):
    """The distinct values that hold something, in first-seen order, joined as _join joins them."""
    seen = []
    for value in values:
        if value not in (None, '') and value not in seen:
            seen.append(value)
    return _join(seen)


def _sort_number(value):
    """A stored time as a number to order rows by; a value that is not a number sorts first."""
    number = _number(value)
    return float('-inf') if number is None else number


def _b64_json(text):
    """The JSON value held as base64 text, or None when ``text`` is not base64 of UTF-8 JSON."""
    if not isinstance(text, str) or not text:
        return None
    try:
        raw = base64.b64decode(text + '=' * (-len(text) % 4), validate=True)
        return json.loads(raw)
    except (binascii.Error, ValueError, RecursionError):  # ValueError: not UTF-8 or not JSON
        return None


def _bullhorn_messages(db_path):
    """(topic id, storage type of the topic, message, payload) of each messageDataStore row.

    ``data`` is a JSON envelope whose 'message' holds the topic id, the created and updated times and
    'payload', base64 of the JSON the sender put on the topic; payload is None when it is not that.
    The storage type is the topic table's messageStorageType for the topic, '' when it has no row.
    """
    storage = {}
    if does_table_exist_in_db(db_path, 'topic'):
        storage = {_key(topic): _text(kind) for topic, kind in _records(
            db_path, 'SELECT topicId, messageStorageType FROM topic') if _key(topic)}
    for (data,) in _records(db_path, 'SELECT data FROM messageDataStore'):
        message = _dict(_dict(_json(data)).get('message'))
        topic = message.get('topicId')
        yield _text(topic), storage.get(_key(topic), ''), message, _b64_json(message.get('payload'))


@artifact_processor
def get_phonepe_notifications(context):
    rows = []
    sources = []
    for db_path in _databases(context, 'BullhornDatabase'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'messageDataStore'):
            logfunc(f'PhonePe: no messageDataStore in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        undecoded = left_out = 0
        for topic, storage, message, payload in _bullhorn_messages(db_path):
            if payload is None:
                undecoded += 1
                continue
            payload = _dict(payload)
            body = payload.get('data')
            if not isinstance(body, dict) or 'sentAt' not in payload:
                continue  # another kind of message (a sync instruction, a chat message, a subscription)
            if storage == 'GLOBAL':
                left_out += 1  # a topic every install subscribes to, not this account's mailbox
                continue
            placements = _list(body.get('placements'))
            texts = [_dict(_dict(_dict(p.get('template')).get('templateParams')).get('value')) for p in placements]
            sync = _list(body.get('syncSections'))
            rows.append((_sort_number(payload.get('sentAt')), (
                _utc(payload.get('sentAt')), _utc(message.get('created')), _utc(payload.get('expiresAt')),
                _text(body.get('communicationIntent')), _distinct(t.get('title') for t in texts),
                _distinct(t.get('message') for t in texts), _distinct(p.get('scope') for p in placements),
                _distinct(_dict(s.get('params')).get('p') for s in sync), _distinct(s.get('type') for s in sync),
                _text(body.get('campaignId')), _text(payload.get('authorisedFor')), _text(payload.get('messageId')),
                topic, source,
            )))
        if left_out:
            logfunc(f'PhonePe Notifications: {left_out} messages of topics stored as GLOBAL left out of {source}')
        if undecoded:
            logfunc(f'PhonePe Notifications: {undecoded} messageDataStore payloads in {source} are not base64 JSON')

    data_headers = (
        ('Sent', 'datetime'), ('Transport Created', 'datetime'), ('Expires', 'datetime'), 'Intent (as stored)',
        'Title', 'Message', 'Placements (as stored)', 'Sync Reference', 'Sync Type (as stored)', 'Campaign ID',
        'Addressed To', 'Message ID', 'Topic ID', 'Source File',
    )
    return data_headers, [row for _order, row in sorted(rows, key=lambda item: item[0])], '\n'.join(sources)



def _varint(raw, position):
    """(value, next position) of the protobuf varint at ``position``; ValueError when it runs off the end."""
    value = shift = 0
    while True:
        if position >= len(raw) or shift > 63:
            raise ValueError('not a varint')
        byte = raw[position]
        position += 1
        value |= (byte & 0x7F) << shift
        shift += 7
        if not byte & 0x80:
            return value, position


def _fields(raw):
    """(field number, wire type, value) of each field of a protobuf message; a length-delimited value is
    its bytes. ValueError when ``raw`` does not read as one."""
    position = 0
    while position < len(raw):
        key, position = _varint(raw, position)
        wire = key & 7
        if wire == 0:
            value, position = _varint(raw, position)
        elif wire == 2:
            size, position = _varint(raw, position)
            value = raw[position:position + size]
            position += size
        elif wire in (1, 5):
            size = 8 if wire == 1 else 4
            value = raw[position:position + size]
            position += size
        else:
            raise ValueError(f'wire type {wire}')
        if position > len(raw):
            raise ValueError('truncated field')
        yield key >> 3, wire, value


def _datastore_strings(raw):
    """{key: text} of the string values of a Jetpack DataStore preferences file, {} when it does not
    read as one. Wire layout: preferences(1){ key(1), value(2){ string(5) } }; other value types are
    left out."""
    out = {}
    try:
        for number, wire, entry in _fields(raw):
            if number != 1 or wire != 2:
                continue
            key = text = None
            for entry_number, entry_wire, value in _fields(entry):
                if entry_number == 1 and entry_wire == 2:
                    key = value.decode('utf-8', 'replace')
                elif entry_number == 2 and entry_wire == 2:
                    for value_number, value_wire, inner in _fields(value):
                        if value_number == 5 and value_wire == 2:
                            text = inner.decode('utf-8', 'replace')
            if key is not None and text is not None:
                out[key] = text
    except ValueError:
        return {}
    return out


def _parsed(value):
    """A JSON value stored either as itself or as its JSON text."""
    return _json(value) if isinstance(value, str) else value


@artifact_processor
def get_phonepe_transaction_cache(context):
    data_list = []
    sources = []
    for path, _relative_path in _found(
            context, lambda relative: relative.endswith('/txn_history_initial_batch_store.preferences_pb')):
        sources.append(path)
        source = context.get_relative_path(path)
        strings = _datastore_strings(_bytes(path))
        if not strings:
            logfunc(f'PhonePe: no string preferences read from {source}')
        for text in strings.values():
            for entry in _list(_dict(_json(text)).get('txnList')):
                data_list.append(_transaction_fields(
                    entry.get('timestampCreated'), entry.get('timestampUpdated'), entry.get('type'),
                    entry.get('state'), _dict(_parsed(entry.get('tstoreData'))),
                    _list(_parsed(entry.get('instruments'))), entry.get('transactionId'),
                    entry.get('paymentReference')) + (
                        _text(entry.get('contactData')), _text(entry.get('name')), _text(entry.get('cbsName')),
                        _text(entry.get('contactDisplayName')), _json_text(entry.get('showOnHistory')), source))

    data_headers = (  # the first 22 are PhonePe Transactions' columns in its order, without History Category
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Type (as stored)', 'State (as stored)',
        ('Amount (INR)', 'number'), 'Amount (paise, as stored)', 'Counterparty', 'Counterparty UPI ID',
        'Counterparty Phone',
        'Counterparty Type (as stored)', 'Biller Account', 'Message', 'Transfer Mode (as stored)',
        'Owner Instruments', 'UTR', 'Response Code (as stored)',
        'Error Code (as stored)', 'Details',
        'Transaction ID', 'Payment Reference', 'Global Payment ID', 'Original Transaction ID',
        'Contact Data (as stored)', 'Name (as stored)', 'CBS Name (as stored)',
        'Contact Display Name (as stored)', 'Show On History (as stored)', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


#: The marker a versioned Tape QueueFile header starts with: the top bit and version 1.
_QUEUE_VERSIONED = 0x80000001


def _queue_elements(raw):
    """The elements of a queue file in Square Tape's QueueFile layout, oldest first, and the element
    count its header declares; None when ``raw`` is not one. Fewer elements than declared are returned
    when the rest cannot be read (a file imaged mid-write).

    The versioned header is 32 bytes (marker 0x80000001, file length and the first and last element
    positions as 8 bytes each, element count as 4), the legacy one 16 bytes (file length, element
    count, first and last position as 4 bytes each); all big endian. An element is a 4 byte length and
    its data, and the data area is a ring: a position at or past the file length continues after the
    header. Layout from QueueFile.java, lines 74 to 95 and 295 to 298 at
    https://github.com/square/tape/blob/445cd3fd0a7b3ec48c9ea3e0e86663fe6d3735d8/tape/src/main/java/com/squareup/tape2/QueueFile.java
    """
    if len(raw) >= 32 and raw[0] & 0x80:
        marker, length, count, first, _last = struct.unpack('>IqIqq', raw[:32])
        header = 32
        if marker != _QUEUE_VERSIONED:
            return None
    elif len(raw) >= 16:
        length, count, first, _last = struct.unpack('>iiii', raw[:16])
        header = 16
    else:
        return None
    if not header <= length <= len(raw) or count < 0:
        return None

    def wrap(position):
        return position if position < length else header + position - length

    def ring(position, size):
        out = bytearray()
        while size > 0:
            position = wrap(position)
            chunk = min(size, length - position)
            out += raw[position:position + chunk]
            position += chunk
            size -= chunk
        return bytes(out)

    elements = []
    position = first
    room = length - header  # the elements cannot hold more than the data area does
    for _ in range(min(count, room // 4)):
        if not header <= position < length:
            break  # the header names a position outside the data area
        size = struct.unpack('>i', ring(position, 4))[0]
        room -= 4 + size
        if size < 0 or room < 0:
            break
        elements.append(ring(position + 4, size))
        position = wrap(position + 4 + size)
    return elements, count


def _events(value, depth=0):
    """The event objects in one queue element: the element itself when it names an eventType or holds
    eventData, else those under its 'value' (the {'type': 'Event'} wrapper) or 'dataCollection' (a
    batch of such wrappers)."""
    if depth > 8:
        return
    if isinstance(value, list):
        for item in value:
            yield from _events(item, depth + 1)
    elif isinstance(value, dict):
        if 'eventType' in value or 'eventData' in value:
            yield value
        else:
            for name in ('value', 'dataCollection'):
                if name in value:
                    yield from _events(value[name], depth + 1)


#: eventData fields that have their own column in PhonePe App Events, and those that held one value on
#: every event of a tested device (the install and device the event came from). Event Details leaves
#: both out; Event Data keeps them.
_EVENT_COLUMNS = frozenset((
    'adjusted_device_time', 'device_time', 'appState', 'selectedTabOnHome', 'currentNetwork', 'mobileDataType',
    'smsId', 'sender', 'timeReceived', 'providerId', 'categoryId', 'contactId',
))
_EVENT_CONSTANTS = frozenset((
    'userId', 'deviceId', 'deviceManufacturer', 'deviceModel', 'deviceResolution', 'deviceLanguage', 'osName',
    'osVersion', 'appVersion', 'versionCode', 'hostPackageName', 'buildTrack', 'userTokenType',
    'bundleAnalyticsVersion',
))


def _event_details(data):
    """'name: value' of each eventData field not in _EVENT_COLUMNS or _EVENT_CONSTANTS and holding
    something, in stored order and joined with '; '; a nested value as JSON text."""
    return '; '.join(f'{name}: {_json_text(value)}' for name, value in data.items()
                     if name not in _EVENT_COLUMNS and name not in _EVENT_CONSTANTS
                     and _json_text(value) != '')


def _is_event_queue(relative):
    name = relative.rsplit('/', 1)[-1]
    return (('/cache/' in relative and 'event_cache' in name)
            or ('/files/' in relative and '_uil_data' in name))


@artifact_processor
def get_phonepe_app_events(context):
    rows = []
    sources = []
    for path, _relative in _found(context, _is_event_queue):
        sources.append(path)
        source = context.get_relative_path(path)
        queue = _queue_elements(_bytes(path))
        if queue is None:
            logfunc(f'PhonePe: {source} is not in the queue file layout')
            continue
        elements, declared = queue
        if len(elements) < declared:
            logfunc(f'PhonePe App Events: the header of {source} declares {declared} elements but '
                    f'{len(elements)} were read; the rest are not reported')
        unread = 0
        for element in elements:
            try:
                parsed = json.loads(element)
            except (ValueError, RecursionError):
                unread += 1
                continue
            for event in _events(parsed):
                data = _dict(event.get('eventData'))
                rows.append((_sort_number(data.get('adjusted_device_time')), (
                    _utc(data.get('adjusted_device_time')), _utc(data.get('device_time')), _utc(event.get('time')),
                    _text(event.get('app')), _text(event.get('category')), _text(event.get('eventType')),
                    _text(data.get('appState')), _text(data.get('selectedTabOnHome')),
                    _text(data.get('currentNetwork')), _text(data.get('mobileDataType')),
                    _text(data.get('smsId')), _text(data.get('sender')), _utc(data.get('timeReceived')),
                    _text(data.get('providerId')), _text(data.get('categoryId')), _text(data.get('contactId')),
                    _event_details(data), _json_text(data), _text(event.get('id')), source,
                )))
        if unread:
            logfunc(f'PhonePe App Events: {unread} elements of {source} are not JSON')

    data_headers = (
        ('Adjusted Device Time', 'datetime'), ('Device Time', 'datetime'), ('Event Time', 'datetime'),
        'App (as stored)', 'Category (as stored)', 'Event Type (as stored)', 'App State (as stored)',
        'Selected Home Tab (as stored)', 'Network (as stored)', 'Mobile Data Type (as stored)', 'SMS ID',
        'SMS Sender', ('SMS Received', 'datetime'), 'Provider ID (as stored)', 'Category ID (as stored)',
        'Contact ID (as stored)', 'Event Details', 'Event Data', 'Event ID', 'Source File',
    )
    return data_headers, [row for _order, row in sorted(rows, key=lambda item: item[0])], '\n'.join(sources)
