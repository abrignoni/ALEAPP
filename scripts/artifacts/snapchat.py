# pylint: disable=W0718
__artifacts_v2__ = {
    "get_snapchat_feeds": {
        "name": "Snapchat - Feeds",
        "description": "Snapchat feed (last interaction per conversation)",
        "author": "@A-725-K", "creation_date": "2021-11-10", "last_update_date": "2021-11-10",
        "requirements": "none", "category": "Messaging", "notes": "",
        "paths": ('*/com.snapchat.android/databases/main.db*', '*/com.snapchat.android/databases/tcspahn.db*'),
        "output_types": "standard", "artifact_icon": "rss",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 0 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 0 rows",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 0 rows",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 0 rows",
        },
    },
    "get_snapchat_friends": {
        "name": "Snapchat - Friends",
        "description": "Users the Snapchat account added, from Friend rows in main.db whose addedTimestamp "
                       "is above 0, with the time each one added the account where recorded.",
        "author": "@A-725-K, @AlexisBrignoni, Claude",
        "creation_date": "2021-11-10", "last_update_date": "2026-09-21",
        "requirements": "none", "category": "Messaging",
        "notes": "main.db (com.snapchat.android/databases/) holds a Friend table that is not a friends "
                 "list. On the 8 tested images whose Friend table held rows, 2,441 of the 2,487 rows had "
                 "no addedTimestamp, including 561 of the 564 users the app lists in its SuggestedFriend "
                 "table. Rows here are the Friend entries whose addedTimestamp is above 0, 12 on those "
                 "images.\n"
                 "The schema's own comments define addedTimestamp as the time the 'FROM user' added the "
                 "'TO user' and reverseAddedTimestamp as the time the 'TO user' added the 'FROM user'. "
                 "All 22 rows the app lists in its FriendWhoAddedMe table had a reverseAddedTimestamp "
                 "above 0, including the 12 whose addedTimestamp was 0, so the account is the 'FROM "
                 "user': Added Timestamp is when the account added the user, and Reverse Added "
                 "Timestamp, blank when 0, is when that user added the account. That table's own added "
                 "column was 0 on those 12 rows and 1 on the other 10, each of which had an "
                 "addedTimestamp above 0. Of the 12 reported rows, 10 had a reverseAddedTimestamp above "
                 "0.\n"
                 "Versions of this artifact before 2026-09-21 selected rows whose addedTimestamp was not "
                 "NULL, which also admitted the 34 rows where it was 0: the account's own row on each of "
                 "the 8 images (the row whose userId is key_user_id in user_session_shared_pref.xml), "
                 "teamsnapchat (7), snapchatai (6), and 13 users whose reverseAddedTimestamp was above "
                 "0. Reports from versions since 2022-06-13 show those rows with an empty Added "
                 "Timestamp.\n"
                 "Friend Link Type (as stored) is friendLinkType. The app's own view "
                 "DiscoverFeedFriendStoriesViewV2, present in all 10 tested main.db files, keeps a "
                 "friend story when the poster's friendLinkType is 0 (or is NULL and the story has a "
                 "rankingId), under the comment 'Only show MUTUAL friends', and the same comment says "
                 "friend stories 'could include OUTGOING|FOLLOWING friends'. No source for the value of "
                 "any other type was found. friendLinkType was 0 on the 10 reported rows whose "
                 "reverseAddedTimestamp was above 0. The other 2 reported rows had a "
                 "reverseAddedTimestamp of 0; one held 1 and the other held 0, the value the view treats "
                 "as mutual, while its reverseAddedTimestamp records no add; which of the two is current "
                 "is not established. friendLinkType was also 0 on the account's own row and on the "
                 "teamsnapchat and snapchatai rows, whose addedTimestamp was 0.\n"
                 "Birthday is reported as stored and was empty on 4 of the 12 reported rows; the "
                 "schema's comment describes it as a long consisting of two integers representing the "
                 "month and day. Phone Nr was empty on all 2,487 Friend rows of the tested images.\n"
                 "One main.db is read per run, the first the search returns, so when a device holds the "
                 "app's store for more than one Android user, only one of them is read. Of the 42 "
                 "registered Android corpora, 10 carry the file, all for Android user 0; the two "
                 "carrying it under more than one path held byte-identical copies, and on two others its "
                 "Friend table was empty. The declared tcspahn.db path matched no file on any of them, "
                 "so that store is unexercised.",
        "paths": ('*/com.snapchat.android/databases/main.db*', '*/com.snapchat.android/databases/tcspahn.db*'),
        "output_types": "standard", "artifact_icon": "users",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.snapchat.android vc 302522 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 0 rows (Friend table empty)",
            "pixel3_a11": "Android 11 | com.snapchat.android vc 2110 | 2 rows",
            "pixel3_a12": "Android 12 | com.snapchat.android vc 84535 | 2 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 1 row",
            "russell_a14": "Android 14 | com.snapchat.android vc 153422 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 1 row",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 0 rows (Friend table empty)",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 3 rows",
        },
    },
    "get_snapchat_messages": {
        "name": "Snapchat - Messages",
        "description": "Snapchat chat messages",
        "author": "@A-725-K", "creation_date": "2021-11-10", "last_update_date": "2021-11-10",
        "requirements": "none", "category": "Messaging", "notes": "",
        "paths": ('*/com.snapchat.android/databases/main.db*', '*/com.snapchat.android/databases/tcspahn.db*'),
        "output_types": "standard", "artifact_icon": "message",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 0 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 0 rows",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 0 rows",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 0 rows",
        },
    },
    "get_snapchat_arroyo_messages": {
        "name": "Snapchat - Messages (arroyo.db)",
        "description": "Chat message records from the conversation_message table in arroyo.db, "
                       "both the rows a normal read returns and rows that another state held in the "
                       "write-ahead log has and the current state does not, distinguished by the "
                       "Record Origin column. Sender and participant UUIDs are resolved against the "
                       "Friend table in main.db, and message text is decoded from the "
                       "message_content protobuf on rows where content_type is 1. Generations of the "
                       "log older than the previous one are not read, so absence of a message here "
                       "is not evidence it did not exist.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07", "last_update_date": "2026-10-26",
        "requirements": "blackboxprotobuf", "category": "Messaging",
        "notes": "Newer Snapchat builds keep conversations in arroyo.db; the older Snapchat - "
                 "Messages artifact reads main.db and tcspahn.db and returns nothing on them.\n"
                 "Record Origin. Live rows come back from a normal read. Recovered rows do not: "
                 "their (client_conversation_id, client_message_id) key is held by another state "
                 "in the write-ahead log and absent from the current one. Recovery Method and "
                 "Recovery Location are filled in only on Recovered rows. The two sets cannot "
                 "overlap.\n"
                 "Why a Recovered row is absent is not established here. Removal by the app, a "
                 "server re-sync, and deletion all produce the same result. Recovered rows sent by "
                 "the teamsnapchat account were 7 of 15 on hc_pixel8pro_a17, 31 of 40 on "
                 "hc_pixel8pro_a16, 7 of 13 on sharon_a14, 27 of 41 on russell_a14 and 2 of 25 on "
                 "russell_pixel6a_a13.\n"
                 "Method. scripts/sqlite_wal.py reads three kinds of state besides the current "
                 "one. Each earlier committed state of the log's current generation is read by "
                 "SQLite from a scratch copy whose log copy is cut at the end of a committed "
                 "transaction; state n is the database after the first n committed transactions, "
                 "and state 0 the database file without its log. The previous generation's "
                 "left-over frames, which a reset of the log leaves behind, are written by page "
                 "number onto a copy of the database file and read by SQLite, only where the "
                 "current generation has not reached the database file, the file matches that "
                 "generation's last commit, every page the state needs has an "
                 "image at or before it, and SQLite's quick_check passes. Frames after the last "
                 "commit are read the same way as an uncommitted state. Rows are compared with "
                 "the current state on primary key rather than row count, and a Recovered row is "
                 "reported once, as the newest committed state holding its key stored it, else "
                 "the previous generation's newest left-over commit, else the frames after the "
                 "last commit. Recovery Location names the committed states the key was read in, with their "
                 "first and last numbers (naming the database file too when the span starts at "
                 "state 0, and the file alone when it is state 0 only), and the previous log generation with the first and last numbers of "
                 "its left-over commits. A key read only in frames after the last commit is "
                 "located there and carries Recovery Method WAL uncommitted frames; uncommitted "
                 "frames are not named on a key also read in another state. A pending change to a "
                 "message that is "
                 "still current is not reported. SQLite does the decoding, so column names, type "
                 "affinity and overflow pages are handled for us. On the tested images this "
                 "returned 15, 40, 13, 41 and 25 Recovered rows on hc_pixel8pro_a17, "
                 "hc_pixel8pro_a16, sharon_a14, russell_a14 and russell_pixel6a_a13, where "
                 "comparing the database file without its log against the file with it applied "
                 "returned 8, 18, 0, 0 and 13, and every key it returned is among them. All 41 on "
                 "russell_a14 and 12 of the 25 on russell_pixel6a_a13 were read only in the "
                 "previous log generation. No tested log had frames after its last commit. The glob keeps the -wal and -shm sidecars: on hc_pixel8pro_a17 the "
                 "database reads 11 conversation_message rows alone and 8 with its log applied, "
                 "and on sharon_a14 the file holds no conversation_message table until its log "
                 "is applied.\n"
                 "Message text comes from the message_content protobuf at 4 > 4 > 2 > 1, derived "
                 "from observed structure rather than a published schema. It was cross-checked "
                 "against the same row's SQL columns on the 117 live rows of the seven tested "
                 "images: 2 > 1 matched sender_id, 3 > 1 > 1 > 1 client_conversation_id and 6 > 1 "
                 "creation_timestamp on every row; 4 > 2 matched content_type wherever present and "
                 "was absent where content_type was 0; 6 > 2 matched read_timestamp wherever "
                 "present and was absent where read_timestamp was 0 and on one pixel3_a12 row that "
                 "had a read time. Only content_type 1 carried text, on every tested image (144 of "
                 "251 rows). Media is not decrypted, and "
                 "content_type is reported as stored because no source for the enum was verified.\n"
                 "Message Direction compares sender_id against the local account id, from "
                 "key_user_id in user_session_shared_pref.xml, else LAST_LOGGED_IN_USERNAME "
                 "in identity_persistent_store.xml resolved through Friend.userId, else the "
                 "single distinct sender of rows where created_on_device is set. key_user_id and "
                 "the LAST_LOGGED_IN_USERNAME route named the same account on all seven tested "
                 "images. The last fallback agreed with them on the two images whose builds carry "
                 "created_on_device; on the other five no row had local_message_content_id set, so "
                 "it gave no answer there. Blank when none resolves.\n"
                 "Read Timestamp comes from read_timestamp, and the viewed flag from "
                 "is_viewed_by_user. The app's own CREATE TABLE text for conversation_message "
                 "comments the first as \"timestamp when the message is first marked read by "
                 "any participants\" and the second as \"bool. set to true iff "
                 "message.content.metadata().read_by() contains current user\". The same "
                 "comments are in the schema on all seven tested images that returned rows. A "
                 "Read Timestamp is therefore not evidence that the account holder read the "
                 "message: on pixel7a_a14, 10 of the 14 incoming messages carried a Read "
                 "Timestamp and is_viewed_by_user was 1 (reported YES) on 1 of those 10, and "
                 "all 7 outgoing messages carried one. A stored read_timestamp of 0 is "
                 "reported blank.\n"
                 "Older Snapchat builds carry a strict subset of the current columns. On five of "
                 "the seven tested images (pixel7a_a14, sharon_a14, russell_a14, "
                 "russell_pixel6a_a13 and pixel3_a12) conversation_message lacks "
                 "created_on_device and replies_count; absent columns are substituted with NULL "
                 "under the same name so the remaining columns still report, and Created On "
                 "Device and Replies Count are blank on those rows. On such builds the direction "
                 "fallback uses local_message_content_id, which that generation's schema "
                 "comments describe as \"nullable if message wasn't created on this device\".\n"
                 "Media. When a message references cached media, the Media column renders it. "
                 "The link is by the media key the message_content protobuf carries, matched "
                 "to the trailing token of an EXTERNAL_KEY in "
                 "native_content_manager/cache_controller.db (chat_snap, snap or "
                 "chat_media_thumbnail claims), whose CACHE_KEY is the file name under "
                 "files/native_content_manager/com.snap.file_manager_*_SCContent_*/. A message "
                 "may render both a full snap and its thumbnail. The bytes are read from disk "
                 "as stored: on the tested images the linked files were MP4, JPEG, PNG and WebP "
                 "by their leading bytes (18 files on five images). A media "
                 "message whose local copy is absent reports a blank Media cell rather than "
                 "being dropped; why the copy is absent is not established. See the Snapchat - "
                 "Chat Media "
                 "artifact for the file-centric view including orphans.\n"
                 "Limits. Frames of log generations older than the previous one, frames after a "
                 "checksum break, freelist pages and free space in the database file are not "
                 "read, and states that fail a gate are skipped, so a message absent here is not "
                 "evidence it did not exist; the run log gives the frame, commit and state counts "
                 "and counts what was skipped. The Recovered comparison is not carving, and a row "
                 "whose key survived while its content changed is not detected. Reactions, "
                 "message_state history and Kraken epoch content are not parsed.\n"
                 "Verify a Recovered row whose Recovery Location includes state 0 independently, "
                 "for example on hc_pixel8pro_a17: sqlite3 \"file:arroyo.db?immutable=1\" "
                 "\"SELECT * FROM conversation_message WHERE client_message_id = 962\", then "
                 "confirm it is absent from a normal read.",
        "paths": ('*/com.snapchat.android/databases/arroyo.db*',
                  '*/com.snapchat.android/databases/main.db*',
                  '*/com.snapchat.android/shared_prefs/identity_persistent_store.xml',
                  '*/com.snapchat.android/shared_prefs/user_session_shared_pref.xml',
                  '*/com.snapchat.android/databases/native_content_manager/cache_controller.db*',
                  '*/com.snapchat.android/files/native_content_manager/*SCContent*/*'),
        "output_types": "standard", "artifact_icon": "message",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.snapchat.android vc 302522 | 23 rows "
                                "(8 Live, 15 Recovered)",
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 49 rows "
                                "(9 Live, 40 Recovered)",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 21 rows (all Live)",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 44 rows "
                          "(31 Live, 13 Recovered)",
            "russell_a14": "Android 14 | 48 rows (7 Live, 41 Recovered)",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 53 rows "
                                   "(28 Live, 25 Recovered)",
            "pixel3_a12": "Android 12 | 13 rows (all Live)",
            "pixel3_a11": "Android 11 | 0 rows (conversation_message table empty)",
            "kevin_pocox7_a15": "Android 15 | no Snapchat arroyo.db found",
            "samsungs20_a13": "Android 13 | no Snapchat arroyo.db found",
            "sharon_a13": "Android 13 | no Snapchat arroyo.db found",
            "cookbook_a11": "Android 11 | no Snapchat arroyo.db found",
            "galaxys10_a10": "Android 10 | no Snapchat data found",
            "anne_a15": "Android 15 | no Snapchat data found",
            "samsunga53_a14": "Android 14 | no Snapchat data found",
            "s20fe_a13": "Android 13 | no Snapchat data found",
            "userb2_a13": "Android 13 | no Snapchat data found",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "textColumn": "Message Text",
                "directionColumn": "Message Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Creation Timestamp",
                "senderColumn": "Sender Username",
                "mediaColumn": "Media",
                # Shows Live or Recovered under every bubble, so a recovered row cannot be
                # read as a live message. Record Origin is populated on every row, unlike
                # Recovery Method and Recovery Location, which stay available in the picker.
                "extraColumns": ["Record Origin"],
            }
        },
    },
    "get_snapchat_arroyo_conversations": {
        "name": "Snapchat - Conversations (arroyo.db)",
        "description": "Conversation records from the conversation and feed_entry tables in "
                       "arroyo.db, both the rows a normal read returns and conversations that "
                       "another state held in the write-ahead log has and the current state does "
                       "not, distinguished by the Record Origin column. Participant UUIDs are "
                       "decoded from the conversation_metadata protobuf and resolved against the "
                       "Friend table in main.db. Generations of the log older than the previous one "
                       "are not read, so absence of a conversation here is not evidence it did not "
                       "exist.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07", "last_update_date": "2026-10-26",
        "requirements": "blackboxprotobuf", "category": "Messaging",
        "notes": "Record Origin. Live rows come back from a normal read. Recovered rows are "
                 "conversations whose client_conversation_id another state in the write-ahead "
                 "log holds in conversation or feed_entry, and the current state holds in neither. "
                 "States are read as in Snapchat - Messages (arroyo.db), and Recovery Method and "
                 "Recovery Location are written the same way; see its notes, including that why a "
                 "Recovered row is absent is not established. On the tested images this returned "
                 "4 Recovered rows on hc_pixel8pro_a17 and 3 on hc_pixel8pro_a16, where comparing "
                 "the database file without its log against the file with it applied returned 1 "
                 "and 1, and every id it returned is among them. Those 7 Recovered rows store 0 in "
                 "creation_timestamp, so Creation Timestamp is blank on them. Row counts would "
                 "miss these: on hc_pixel8pro_a17 conversation and feed_entry each held 4 "
                 "rows in both reads, and only the keys showed one identifier had been replaced.\n"
                 "Rows are the union of client_conversation_id across conversation and feed_entry, "
                 "so a conversation in only one of them is still reported. For Recovered rows the "
                 "participants, message count and title come from the newest committed state "
                 "holding each of them and describe the conversation as it stood then. A participant missing from Friend in "
                 "main.db shows as a bare UUID, an unresolved identifier rather than a finding.\n"
                 "Participant IDs come from the conversation_metadata protobuf at repeated field "
                 "3, sub-path 1 > 1, as 16 raw bytes formatted as a UUID. This agreed with "
                 "feed_entry.participants, which stores the same UUIDs as plain concatenated "
                 "16-byte values, for every conversation holding both on the eight tested images "
                 "(27 of 27 Live, 7 of 7 Recovered).\n"
                 "Conversation Type is reported as stored, since no source for the enum was "
                 "verified. Tombstoned At Timestamp is conversation.tombstoned_at_timestamp, whose "
                 "arroyo.db schema comment reads \"when this conversation was locally left by "
                 "user\". Tombstoned is feed_entry.tombstoned, reported as YES or NO as stored; the "
                 "schema carries no comment for it, and what it records is not established. It "
                 "is blank for a conversation with no feed_entry row (1 of 6 rows on sharon_a14) "
                 "and held NO on every other row of the eight tested images. Message Count counts "
                 "conversation_message rows in the normal read for a Live row and in the newest "
                 "committed state holding that conversation's messages for a Recovered row, not "
                 "messages exchanged.\n"
                 "Limits. As for Snapchat - Messages (arroyo.db): a conversation absent here is "
                 "not evidence it did not exist.",
        "paths": ('*/com.snapchat.android/databases/arroyo.db*',
                  '*/com.snapchat.android/databases/main.db*'),
        "output_types": "standard", "artifact_icon": "messages",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.snapchat.android vc 302522 | 8 rows "
                                "(4 Live, 4 Recovered)",
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 6 rows "
                                "(3 Live, 3 Recovered)",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 3 rows (all Live)",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 6 rows (all Live)",
            "russell_a14": "Android 14 | 4 rows (all Live)",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 3 rows "
                                   "(all Live)",
            "pixel3_a12": "Android 12 | 3 rows (all Live)",
            "pixel3_a11": "Android 11 | 2 rows (all Live)",
        },
    },
    "get_snapchat_chat_media": {
        "name": "Snapchat - Chat Media",
        "description": "Cached conversation media (snaps, sent media and their thumbnails) "
                       "referenced by cache_controller.db, each rendered from the file on "
                       "disk where present, with the message it belongs to when the media "
                       "key resolves to one.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16", "last_update_date": "2026-08-16",
        "requirements": "blackboxprotobuf", "category": "Messaging",
        "notes": "Rows come from CACHE_FILE_CLAIM in "
                 "databases/native_content_manager/cache_controller.db, limited to the "
                 "chat_snap, snap and chat_media_thumbnail external-key prefixes; on the tested "
                 "image the rest of that store held lens, bitmoji and UI assets. Each claim's "
                 "CACHE_KEY is the file name under "
                 "files/native_content_manager/com.snap.file_manager_*_SCContent_*/, and the "
                 "Media column renders that file when it is present. The bytes are read as "
                 "stored: on the tested image the files were unencrypted MP4 and JPEG.\nA claim "
                 "whose file is not on disk is still reported, with an empty Media cell and On "
                 "Disk set to NO, so a claim whose file is absent is visible "
                 "rather than dropped. The Conversation ID and Client Message ID columns are "
                 "filled when the media key is found inside a conversation_message protobuf "
                 "in arroyo.db; a claim referenced by no surviving message leaves them "
                 "blank. Media Type, File Size and the timestamps are reported as stored "
                 "from the claim and metadata tables.",
        "paths": ('*/com.snapchat.android/databases/native_content_manager/cache_controller.db*',
                  '*/com.snapchat.android/files/native_content_manager/*SCContent*/*',
                  '*/com.snapchat.android/databases/arroyo.db*'),
        "output_types": "standard", "artifact_icon": "photo",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 6 rows, all on "
                           "disk, all joined to messages",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 4 rows",
            "russell_a14": "Android 14 | 3 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 6 rows "
                                   "(4 on disk, 2 referenced but absent)",
            "hc_pixel8pro_a17": "Android 17 | com.snapchat.android vc 302522 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 0 rows "
                                "(no chat media claims in cache_controller.db)",
            "pixel3_a12": "Android 12 | 0 rows (no chat media claims in cache_controller.db)",
        },
    },
    "get_snapchat_memories": {
        "name": "Snapchat - Memories",
        "description": "Snapchat memories entries",
        "author": "@A-725-K", "creation_date": "2021-11-10", "last_update_date": "2021-11-10",
        "requirements": "none", "category": "Messaging", "notes": "",
        "paths": ('*/com.snapchat.android/databases/memories.db*',),
        "output_types": "standard", "artifact_icon": "photo",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 4 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 1 row",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 3 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 0 rows",
        },
    },
    "get_snapchat_meo": {
        "name": "Snapchat - MEO My Eyes Only",
        "description": "Snapchat My Eyes Only confidential data; recovers the 4-digit passcode via bcrypt",
        "author": "@A-725-K", "creation_date": "2021-11-10", "last_update_date": "2021-11-10",
        "requirements": "none", "category": "Messaging",
        "notes": "Passcode recovery brute-forces the 4-digit MEO code (bcrypt); can be slow.",
        "paths": ('*/com.snapchat.android/databases/memories.db*',),
        "output_types": ['html', 'tsv', 'lava'], "artifact_icon": "eye-off",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 1 row",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 1 row",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 0 rows",
        },
    },
    "get_snapchat_snap_media": {
        "name": "Snapchat - Snap Media",
        "description": "Snapchat memories snap media (incl. geolocation)",
        "author": "@A-725-K", "creation_date": "2021-11-10", "last_update_date": "2021-11-10",
        "requirements": "none", "category": "Messaging", "notes": "",
        "paths": ('*/com.snapchat.android/databases/memories.db*',),
        "output_types": "all", "artifact_icon": "photo",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 5 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 1 row",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 3 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 0 rows",
        },
    },
    "get_snapchat_identity": {
        "name": "Snapchat - Identity Persistent Store",
        "description": "Snapchat identity_persistent_store.xml",
        "author": "@A-725-K", "creation_date": "2021-11-10", "last_update_date": "2021-11-10",
        "requirements": "none", "category": "Messaging", "notes": "",
        "paths": ('*/com.snapchat.android/shared_prefs/identity_persistent_store.xml',),
        "output_types": ['html', 'tsv', 'lava'], "artifact_icon": "user",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 12 rows",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 10 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 12 rows",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 13 rows",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 12 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 12 rows",
        },
    },
    "get_snapchat_login_signup": {
        "name": "Snapchat - Login Signup Store",
        "description": "Snapchat LoginSignupStore.xml",
        "author": "@A-725-K", "creation_date": "2021-11-10", "last_update_date": "2021-11-10",
        "requirements": "none", "category": "Messaging", "notes": "",
        "paths": ('*/com.snapchat.android/shared_prefs/LoginSignupStore.xml',),
        "output_types": ['html', 'tsv', 'lava'], "artifact_icon": "login-2",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 2 rows",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 2 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 3 rows",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 2 rows",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 3 rows",
        },
    },
    "get_snapchat_user_session": {
        "name": "Snapchat - User Session Store",
        "description": "Values from user_session_shared_pref.xml, reported as stored under "
                       "the app's own key names.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16", "last_update_date": "2026-08-16",
        "requirements": "none", "category": "Messaging",
        "notes": "On the tested image the file carried key_user_id (the signed-in "
                 "account's user id, matching the sender of outgoing arroyo.db messages "
                 "and the LAST_LOGGED_IN_USERNAME account in identity_persistent_store), "
                 "a session refresh token, and the advertising id with its timestamp. "
                 "Keys ending _TIMESTAMP_SEC are converted from Unix seconds; other "
                 "values are reported as stored.",
        "paths": ('*/com.snapchat.android/shared_prefs/user_session_shared_pref.xml',),
        "output_types": ['html', 'tsv', 'lava'], "artifact_icon": "user-check",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.snapchat.android vc 302522 | 8 rows",
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 8 rows",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 1 row",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 8 rows",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 8 rows",
            "russell_a14": "Android 14 | 8 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 7 rows",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 2 rows",
            "sharon_a13": "Android 13 | 0 rows (file holds an empty map)",
            "pixel3_a12": "Android 12 | 5 rows",
            "pixel3_a11": "Android 11 | 13 rows",
            "cookbook_a11": "Android 11 | 8 rows",
        },
    },
    "get_snapchat_core_preferences": {
        "name": "Snapchat - Core Preferences",
        "description": "Rows from the Preferences table in core.db: key and stored value.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16", "last_update_date": "2026-08-16",
        "requirements": "none", "category": "Messaging",
        "notes": "Each row reports the key and whichever typed value column is populated, "
                 "with the column's name. Keys are the app's own; what a setting means is "
                 "not established here.",
        "paths": ('*/com.snapchat.android/databases/core.db*',),
        "output_types": ['html', 'tsv', 'lava'], "artifact_icon": "settings",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.snapchat.android vc 302522 | 255 rows",
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 247 rows",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 7 rows",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 235 rows",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 229 rows",
            "russell_a14": "Android 14 | 235 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 301 rows",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 6 rows",
            "pixel3_a12": "Android 12 | 590 rows",
            "pixel3_a11": "Android 11 | 1112 rows",
            "cookbook_a11": "Android 11 | no core.db found",
        },
    },
    "get_snapchat_core_user_store": {
        "name": "Snapchat - Core User Store",
        "description": "Rows from the SnapUserStore table in core.db: per-user stored "
                       "values with the store group and user id decoded from each row's "
                       "key, values reported as stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16", "last_update_date": "2026-08-16",
        "requirements": "blackboxprotobuf", "category": "Messaging",
        "notes": "Each row's itemKey protobuf names the store group (CoreData, UserScore) "
                 "and the user id it belongs to, and those are decoded and reported. The "
                 "property NAME of each value is not stored in the database (the itemKey "
                 "blobs are identical within a group), so values are reported in row "
                 "order without labels: on the tested image the CoreData group's text "
                 "values included the account's username, display name, a date, a phone "
                 "number and a country code, in that row order. Do not read a meaning "
                 "into a value's position across app versions.\n"
                 "The SnapchatUserProperties table is not parsed: its rows are keyed by "
                 "bare numeric property ids with no name source in the file.",
        "paths": ('*/com.snapchat.android/databases/core.db*',),
        "output_types": ['html', 'tsv', 'lava'], "artifact_icon": "database",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.snapchat.android vc 302522 | 32 rows",
            "hc_pixel8pro_a16": "Android 16 | com.snapchat.android vc 295722 | 32 rows",
            "kevin_pocox7_a15": "Android 15 | com.snapchat.android vc 238022 | 0 rows "
                                "(SnapUserStore table empty)",
            "pixel7a_a14": "Android 14 | com.snapchat.android vc 147872 | 31 rows",
            "sharon_a14": "Android 14 | com.snapchat.android vc 151972 | 31 rows",
            "russell_a14": "Android 14 | 31 rows",
            "russell_pixel6a_a13": "Android 13 | com.snapchat.android vc 101539 | 27 rows",
            "samsungs20_a13": "Android 13 | com.snapchat.android vc 260222 | 0 rows "
                              "(SnapUserStore table empty)",
            "pixel3_a12": "Android 12 | 22 rows",
            "pixel3_a11": "Android 11 | 18 rows",
        },
    }
}

import datetime
import os
import sqlite3
import xml.etree.ElementTree as ET

import bcrypt

from scripts.ilapfuncs import artifact_processor, check_in_media, decode_protobuf, \
    logfunc, open_sqlite_db_readonly
from scripts.sqlite_wal import (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED, WalStates,
                                rows_not_in_current)

_MEO_CODES = {}
_XML_UNIX_KEYS = {'INSTALL_ON_DEVICE_TIMESTAMP', 'LONG_CLIENT_ID_DEVICE_TIMESTAMP',
                  'FIRST_LOGGED_IN_ON_DEVICE_TIMESTAMP'}
# blackboxprotobuf raises these when a blob does not decode as protobuf.
_PB_ERRORS = (ValueError, TypeError, IndexError, KeyError, AttributeError)


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _find(files_found, *suffixes):
    for f in files_found:
        f = str(f)
        if f.endswith(suffixes):
            return f
    return ''


def _rows(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


def _text_from_blob(blob, start_byte, len_byte, type_=None):
    if type_ is not None and type_ != 'text':
        return ''
    try:
        length = blob[len_byte]
        return blob[start_byte:start_byte + length].decode('utf-8', 'replace')
    except (TypeError, IndexError, AttributeError):
        return ''


def _decrypt_meo_code(hashed):
    if hashed in _MEO_CODES:
        return _MEO_CODES[hashed]
    try:
        hash_bytes = hashed.encode()
    except (AttributeError, UnicodeEncodeError):
        return ''
    for code in range(10000):  # 4-digit numeric passcode, O(10^4)
        psw = f'{code:04d}'
        try:
            if bcrypt.checkpw(psw.encode(), hash_bytes):
                _MEO_CODES[hashed] = psw
                return psw
        except (ValueError, TypeError):
            return ''
    return 'Could not find any passcode'


@artifact_processor
def get_snapchat_feeds(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'main.db', 'tcspahn.db')
    rows = _rows(source_path, '''
        SELECT lastInteractionTimestamp, key, displayInteractionType, lastReadTimestamp, lastReader,
               lastWriteTimestamp, lastWriter, lastWriteType FROM Feed
    ''')
    data_list = [(_ms_to_utc(r[0]), r[1], r[2], _ms_to_utc(r[3]), r[4], _ms_to_utc(r[5]), r[6], r[7])
                 for r in rows]
    data_headers = (('Last Interaction Timestamp', 'datetime'), 'Key', 'Display Interaction Type',
                    ('Last Read Timestamp', 'datetime'), 'Last Reader',
                    ('Last Write Timestamp', 'datetime'), 'Last Writer', 'Last Write Type')
    return data_headers, data_list, source_path


@artifact_processor
def get_snapchat_friends(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'main.db', 'tcspahn.db')
    # addedTimestamp is 0 rather than NULL on some rows the account never added (its own row
    # among them), so the test is > 0, not IS NOT NULL.
    rows = _rows(source_path, _tolerant_select(
        source_path, 'Friend',
        ('addedTimestamp', 'reverseAddedTimestamp', 'username', 'userId', 'displayName',
         'phone', 'birthday', 'friendLinkType'),
        'WHERE addedTimestamp > 0'))
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[1]), r[2], r[3], r[4], r[5], r[6], r[7])
                 for r in rows]
    data_headers = (('Added Timestamp', 'datetime'), ('Reverse Added Timestamp', 'datetime'),
                    'Username', 'User ID', 'Display Name', 'Phone Nr', 'Birthday',
                    'Friend Link Type (as stored)')
    return data_headers, data_list, source_path


@artifact_processor
def get_snapchat_messages(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'main.db', 'tcspahn.db')
    rows = _rows(source_path, '''
        SELECT timestamp, seenTimestamp, senderId, username, displayName, type, content
        FROM Message JOIN Friend on senderId = Friend._id
    ''')
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[1]), r[2], r[3], r[4], r[5],
                  _text_from_blob(r[6], 0x2c, 0x28, r[5])) for r in rows]
    data_headers = (('Creation Timestamp', 'datetime'), ('Seen Timestamp', 'datetime'), 'Sender ID',
                    'Sender Username', 'Sender Display Name', 'Message Type', 'Text')
    return data_headers, data_list, source_path


def _pb_get(node, key):
    '''Read one field out of a blackboxprotobuf dict.

    blackboxprotobuf splits a field whose repeats decode to different typedefs into
    'N-1', 'N-2' keys, so fall back to the first such variant when the plain key is absent.
    '''
    if not isinstance(node, dict):
        return None
    if key in node:
        return node[key]
    for name in sorted(node):
        if name.startswith(f'{key}-'):
            return node[name]
    return None


def _pb_walk(node, *path):
    '''Walk a blackboxprotobuf dict, taking the first element of any repeated field.'''
    current = node
    for key in path:
        if isinstance(current, list):
            current = current[0] if current else None
        current = _pb_get(current, key)
    if isinstance(current, list):
        current = current[0] if current else None
    return current


def _pb_text(node, *path):
    value = _pb_walk(node, *path)
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode('utf-8', 'replace')
    if isinstance(value, str):
        return value
    return ''


def _uuid_from_bytes(value):
    '''Format a 16-byte protobuf value as a canonical UUID string.'''
    if not isinstance(value, (bytes, bytearray)) or len(value) != 16:
        return ''
    digits = bytes(value).hex()
    return (f'{digits[0:8]}-{digits[8:12]}-{digits[12:16]}-'
            f'{digits[16:20]}-{digits[20:32]}')


def _decode(blob):
    if not blob:
        return None
    try:
        values, _typedef = decode_protobuf(bytes(blob))
    except _PB_ERRORS:
        return None
    return values if isinstance(values, dict) else None


def _friends(main_db_path):
    '''Map Friend.userId to (username, displayName) from main.db.'''
    friends = {}
    for user_id, username, display_name in _rows(
            main_db_path, 'SELECT userId, username, displayName FROM Friend'):
        if user_id:
            friends[user_id] = (username or '', display_name or '')
    return friends


def _friend_name(friends, user_id, index=0):
    return friends.get(user_id, ('', ''))[index]


def _table_columns(source_path, table):
    return {row[1] for row in _rows(source_path, f'PRAGMA table_info({table})')}


def _tolerant_select(source_path, table, columns, tail=''):
    '''A SELECT that names every requested column, substituting NULL AS <name> for columns
    the file's schema generation does not have, so one absent column does not silently drop
    every row. Older Snapchat builds carry strict subsets of the current columns; on the
    tested images nothing was renamed, only absent.
    '''
    present = _table_columns(source_path, table)
    select_list = ', '.join(
        column if column in present else f'NULL AS {column}' for column in columns)
    return f'SELECT {select_list} FROM {table} {tail}'


_WAL_KINDS = (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED)


def _removed_in_log(source_path, sql, key_indexes, live_keys):
    '''Rows whose key another state in the write-ahead log holds and the current state does
    not, read through scripts/sqlite_wal.py: earlier committed states, the previous log
    generation's left-over frames, and frames after the last commit.

    Returns [(row, spans)], one per key: the row as the newest state holding that key stored
    it (a committed state before the previous generation before uncommitted frames), and
    spans = {'committed': (first, last) or None, 'earlier': (first, last) or None,
    'uncommitted': bool} across every version of the key.
    '''
    _columns, found, wal = rows_not_in_current(str(source_path), sql,
                                               key_columns=key_indexes, include=_WAL_KINDS)
    logfunc(f'Snapchat {wal.summary()}')
    by_key = {}
    for item in found:
        key = tuple(item.values[index] for index in key_indexes)
        if key in live_keys:
            continue
        rank = ((2, item.last_state) if item.first_state is not None else
                (1, item.earlier_generation[1]) if item.earlier_generation else (0, 0))
        entry = by_key.setdefault(key, {'row': item.values, 'rank': rank, 'committed': None,
                                        'earlier': None, 'uncommitted': False})
        if rank > entry['rank']:
            entry['row'], entry['rank'] = item.values, rank
        for slot, span in (('committed', (item.first_state, item.last_state)
                            if item.first_state is not None else None),
                           ('earlier', item.earlier_generation)):
            if span:
                old = entry[slot]
                entry[slot] = span if old is None else (min(old[0], span[0]), max(old[1], span[1]))
        entry['uncommitted'] = entry['uncommitted'] or item.uncommitted
    return [(entry['row'], entry) for entry in by_key.values()]


def _rows_all_states(source_path, sql):
    '''sql's rows across every state the write-ahead log holds, one per value of the first
    column, taken from the newest committed state that has it.'''
    rows = {}
    with WalStates(str(source_path), include=_WAL_KINDS) as wal:
        for state in wal.states():
            if state.kind == KIND_UNCOMMITTED:
                continue
            try:
                found = state.connection.execute(sql).fetchall()
            except sqlite3.Error:
                continue
            for row in found:
                rows.setdefault(row[0], row)
    return list(rows.values())


def _participants(arroyo_path, friends, reader=_rows):
    '''Map client_conversation_id to (participant ids, participant usernames).'''
    participants = {}
    for conversation_id, blob in reader(
            arroyo_path, 'SELECT client_conversation_id, conversation_metadata FROM conversation'):
        entries = _pb_get(_decode(blob), '3')
        if isinstance(entries, dict):
            entries = [entries]
        ids = []
        for entry in entries if isinstance(entries, list) else []:
            user_id = _uuid_from_bytes(_pb_walk(entry, '1', '1'))
            if user_id and user_id not in ids:
                ids.append(user_id)
        names = [_friend_name(friends, user_id) or user_id for user_id in ids]
        participants[conversation_id] = (', '.join(ids), ', '.join(names))
    return participants


def _local_user_id(files_found, arroyo_path, friends):
    '''The signed-in account's user id, or '' when it cannot be established.

    Preferred source is key_user_id in user_session_shared_pref.xml, which carries the id
    directly. Next is LAST_LOGGED_IN_USERNAME in identity_persistent_store.xml resolved
    through Friend.userId. Failing that, the single distinct sender of the messages the
    arroyo.db schema comments describe as created on this device.
    '''
    for key, value in _parse_xml_rows(_find(files_found, 'user_session_shared_pref.xml')):
        if key == 'key_user_id' and value:
            return value
    username = ''
    for key, value in _parse_xml_rows(_find(files_found, 'identity_persistent_store.xml')):
        if key == 'LAST_LOGGED_IN_USERNAME' and value:
            username = value
    if username:
        for user_id, (friend_username, _display) in friends.items():
            if friend_username == username:
                return user_id
    message_columns = _table_columns(arroyo_path, 'conversation_message')
    if 'created_on_device' in message_columns:
        origin_filter = 'created_on_device = 1'
    elif 'local_message_content_id' in message_columns:
        # Older builds lack created_on_device; their schema comments describe
        # local_message_content_id as nullable if the message wasn't created on this device.
        origin_filter = 'local_message_content_id IS NOT NULL'
    else:
        return ''
    senders = {row[0] for row in _rows(
        arroyo_path,
        f'SELECT DISTINCT sender_id FROM conversation_message WHERE {origin_filter}') if row[0]}
    return senders.pop() if len(senders) == 1 else ''


def _yes_no(value):
    return 'YES' if value else 'NO'


def _stored_yes_no(value):
    '''YES or NO for a stored flag, blank when nothing was stored for it.

    That covers a column this build's table lacks (_tolerant_select substitutes NULL) and a
    row that does not exist, such as a conversation with no feed_entry row. Reporting either
    as NO would state a value the app never recorded.
    '''
    return '' if value is None else _yes_no(value)


# Conversation media external keys in cache_controller.db carry one of these prefixes; the
# rest of the store is lens, bitmoji and UI assets. Each external key is
# '<prefix>.<prefix>-<media key>', and the trailing media key is what the conversation_message
# protobuf carries, so a message can be joined to its cached file without a message id in the
# cache tables.
_CHAT_MEDIA_PREFIXES = ('chat_snap', 'snap.', 'chat_media_thumbnail')


def _blob_string_leaves(node):
    '''Every string and utf-8-decodable bytes leaf in a decoded protobuf, flattened.'''
    leaves = []
    if isinstance(node, dict):
        for value in node.values():
            leaves.extend(_blob_string_leaves(value))
    elif isinstance(node, list):
        for value in node:
            leaves.extend(_blob_string_leaves(value))
    elif isinstance(node, (bytes, bytearray)):
        try:
            leaves.append(bytes(node).decode('utf-8'))
        except UnicodeDecodeError:
            pass
    elif isinstance(node, str):
        leaves.append(node)
    return leaves


def _chat_media_index(files_found):
    '''Index the cached conversation media referenced by cache_controller.db.

    Returns (claims, ondisk):
      claims: media key -> dict(cache_key, media_type, external_key, created, deleted, size)
              for chat_snap / snap / chat_media_thumbnail claims only.
      ondisk: cache_key -> the extracted file path whose name is that cache_key.

    The media key is the trailing token of the claim's external key, which is also what the
    message protobuf carries, so the two join on that token. The on-disk file is named after
    the cache_key under files/native_content_manager/com.snap.file_manager_*_SCContent_*/.
    '''
    claims = {}
    cache_db = _find(files_found, 'cache_controller.db')
    sizes = {row[0]: row[1] for row in _rows(
        cache_db, 'SELECT CACHE_KEY, FILE_SIZE_BYTES FROM CACHE_FILE_METADATA')}
    for cache_key, external_key, created, deleted in _rows(cache_db, '''
            SELECT CACHE_KEY, EXTERNAL_KEY, CREATION_TIMESTAMP_MILLIS, DELETED_TIMESTAMP_MILLIS
            FROM CACHE_FILE_CLAIM WHERE EXTERNAL_KEY IS NOT NULL'''):
        if not external_key.startswith(_CHAT_MEDIA_PREFIXES):
            continue
        media_key = external_key.rsplit('-', 1)[-1]
        claims[media_key] = {
            'cache_key': cache_key,
            'media_type': external_key.split('.', 1)[0],
            'external_key': external_key,
            'created': created,
            'deleted': deleted,
            'size': sizes.get(cache_key),
        }
    ondisk = {}
    for file_found in files_found:
        file_found = str(file_found)
        if 'native_content_manager' in file_found and os.path.isfile(file_found):
            ondisk.setdefault(os.path.basename(file_found), file_found)
    return claims, ondisk


def _message_media_keys(decoded, claims):
    '''The claim media keys referenced by a decoded message, de-duplicated in order.'''
    if not decoded:
        return []
    seen, keys = set(), []
    for leaf in _blob_string_leaves(decoded):
        if leaf in claims and leaf not in seen:
            seen.add(leaf)
            keys.append(leaf)
    return keys


def _message_media_cell(media_keys, claims, ondisk):
    '''check_in_media each on-disk file for the message's media keys; return the LAVA cell.'''
    refs = []
    for media_key in media_keys:
        cache_key = claims[media_key]['cache_key']
        path = ondisk.get(cache_key)
        if not path:
            continue
        ref = check_in_media(path, cache_key)
        if ref:
            refs.append(ref)
    if len(refs) == 1:
        return refs[0]
    return refs if refs else ''


_MESSAGE_COLUMNS = ('creation_timestamp', 'read_timestamp', 'sender_id', 'content_type',
                    'message_content', 'message_state_type', 'is_saved', 'is_viewed_by_user',
                    'created_on_device', 'remote_media_count', 'replies_count',
                    'quoted_server_message_id', 'client_conversation_id',
                    'client_message_id', 'server_message_id')


def _message_sql(source_path):
    return _tolerant_select(source_path, 'conversation_message', _MESSAGE_COLUMNS,
                            'ORDER BY creation_timestamp')


# conversation_message primary key (client_conversation_id, client_message_id), as offsets
# into _MESSAGE_COLUMNS.
_MESSAGE_KEY = (12, 13)

_MESSAGE_HEADERS = (('Creation Timestamp', 'datetime'), ('Read Timestamp', 'datetime'),
                    'Message Direction', 'Sender Username', 'Message Text', ('Media', 'media'),
                    'Record Origin',
                    'Sender Display Name', 'Sender ID',
                    'Conversation Participants',
                    'Content Type (as stored)',
                    'Message State Type', 'Is Saved', 'Is Viewed By User', 'Created On Device',
                    'Remote Media Count', 'Replies Count', 'Quoted Server Message ID',
                    'Conversation ID', 'Client Message ID', 'Server Message ID',
                    'Recovery Method', 'Recovery Location')

_CONVERSATION_HEADERS = (('Creation Timestamp', 'datetime'), ('Last Updated Timestamp', 'datetime'),
                         ('Display Timestamp', 'datetime'), ('Tombstoned At Timestamp', 'datetime'),
                         ('Streak Expiration Timestamp', 'datetime'),
                         'Record Origin',
                         'Conversation Title',
                         'Participants', 'Participant IDs', 'Message Count', 'Streak Count',
                         'Conversation Type (as stored)', 'Send State Type', 'Feed Item Creator',
                         'Feed Item Creator ID', 'Last Chat Sender', 'Last Chat Sender ID',
                         'Tombstoned', 'Conversation ID',
                         'Recovery Method', 'Recovery Location')

# Provenance vocabulary. Record Origin is a closed two-value set so a viewer can branch on it;
# Recovery Method names the technique and is empty on live rows; Recovery Location says where in
# the evidence the row came from. Keep these strings stable, they are read by people and may be
# read by LAVA.
_ORIGIN_LIVE = 'Live'
_ORIGIN_RECOVERED = 'Recovered'
_METHOD_WAL_STATES = 'WAL committed states'
_METHOD_WAL_UNCOMMITTED = 'WAL uncommitted frames'


def _provenance(source_path, origin):
    '''The three provenance values for a live row, as (origin, method, location).'''
    del source_path
    return (origin, '', '')


def _recovered_provenance(source_path, spans):
    '''(origin, method, location) for a row read from the states spans names.'''
    name = os.path.basename(source_path) if source_path else 'database'
    parts = []
    committed, earlier = spans.get('committed'), spans.get('earlier')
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
        return (_ORIGIN_RECOVERED, _METHOD_WAL_UNCOMMITTED,
                f'{name}-wal, frames after the last commit')
    return (_ORIGIN_RECOVERED, _METHOD_WAL_STATES, '; '.join(parts))


def _by_creation(row):
    '''Sort key on the first column, tolerating rows whose timestamp is blank.

    The blank flag comes first so a datetime is never compared against a string.
    '''
    return (row[0] == '', row[0])


def _message_rows(rows, friends, participants, local_user_id, provenance, media_index):
    origin, method, location = provenance
    claims, ondisk = media_index
    data_list = []
    for row in rows:
        (created, read, sender_id, content_type, blob, state, saved, viewed, on_device,
         media_count, replies, quoted_id, conversation_id, client_message_id, server_message_id) = row
        decoded = _decode(blob)
        text = _pb_text(decoded, '4', '4', '2', '1') if content_type == 1 else ''
        media_cell = _message_media_cell(_message_media_keys(decoded, claims), claims, ondisk)
        if not local_user_id or not sender_id:
            direction = ''
        else:
            direction = 'Outgoing' if sender_id == local_user_id else 'Incoming'
        data_list.append((
            _ms_to_utc(created), _ms_to_utc(read),
            direction, _friend_name(friends, sender_id), text, media_cell,
            origin,
            _friend_name(friends, sender_id, 1), sender_id,
            participants.get(conversation_id, ('', ''))[1],
            content_type, state,
            _stored_yes_no(saved), _stored_yes_no(viewed), _stored_yes_no(on_device),
            media_count, replies, quoted_id,
            conversation_id, client_message_id, server_message_id, method, location))
    return data_list


def _conversation_rows(source_path, friends, reader, provenance, only_ids=None, locations=None):
    participants = _participants(source_path, friends, reader)
    conversations = {row[0]: row[1:] for row in reader(source_path, '''
        SELECT client_conversation_id, creation_timestamp, tombstoned_at_timestamp, send_state_type
        FROM conversation
    ''')}
    feeds = {row[0]: row[1:] for row in reader(source_path, '''
        SELECT client_conversation_id, last_updated_timestamp, display_timestamp,
               streak_expiration_timestamp_ms, conversation_title, conversation_type, streak_count,
               feedItemCreator, last_chat_sender, tombstoned
        FROM feed_entry
    ''')}
    counts = dict(reader(source_path, '''
        SELECT client_conversation_id, COUNT(*) FROM conversation_message
        GROUP BY client_conversation_id
    '''))

    wanted = set(conversations) | set(feeds)
    if only_ids is not None:
        wanted &= set(only_ids)

    data_list = []
    for conversation_id in sorted(wanted):
        origin = (locations or {}).get(conversation_id, provenance)[0]
        created, tombstoned_at, send_state = conversations.get(conversation_id, (None, None, ''))
        (updated, displayed, streak_expiry, title, conversation_type, streak, creator,
         last_sender, tombstoned) = feeds.get(conversation_id, (None,) * 9)
        data_list.append((
            _ms_to_utc(created), _ms_to_utc(updated), _ms_to_utc(displayed),
            _ms_to_utc(tombstoned_at), _ms_to_utc(streak_expiry), origin, title,
            participants.get(conversation_id, ('', ''))[1],
            participants.get(conversation_id, ('', ''))[0],
            counts.get(conversation_id, 0), streak, conversation_type, send_state,
            _friend_name(friends, creator), creator, _friend_name(friends, last_sender), last_sender,
            _stored_yes_no(tombstoned), conversation_id,
            *(locations or {}).get(conversation_id, provenance)[1:]))
    return data_list


def _removed_conversation_ids(source_path):
    '''{client_conversation_id: spans} for ids another state of the write-ahead log holds in
    conversation or feed_entry and the current state holds in neither; spans as in
    _removed_in_log.'''
    current = None
    found = {}
    with WalStates(str(source_path), include=_WAL_KINDS) as wal:
        logfunc(f'Snapchat {wal.summary()}')
        for state in wal.states():
            ids = set()
            for sql in ('SELECT client_conversation_id FROM conversation',
                        'SELECT client_conversation_id FROM feed_entry'):
                try:
                    ids |= {row[0] for row in state.connection.execute(sql)}
                except sqlite3.Error:
                    continue
            if current is None:
                current = ids
                continue
            for conversation_id in ids - current:
                spans = found.setdefault(conversation_id, {'committed': None, 'earlier': None,
                                                           'uncommitted': False})
                if state.kind == KIND_UNCOMMITTED:
                    spans['uncommitted'] = True
                    continue
                slot = 'committed' if state.kind == KIND_COMMITTED else 'earlier'
                old = spans[slot]
                spans[slot] = ((state.number, state.number) if old is None else
                               (min(old[0], state.number), max(old[1], state.number)))
    return found


@artifact_processor
def get_snapchat_arroyo_messages(context):
    '''Live conversation_message rows, plus rows another state of the write-ahead log holds.

    Both sets are in one table so the recovered rows sit in chronological context. They are
    disjoint by construction: _removed_in_log only returns keys absent from the live read.
    '''
    files_found = context.get_files_found()
    source_path = _find(files_found, 'arroyo.db')
    friends = _friends(_find(files_found, 'main.db'))
    local_user_id = _local_user_id(files_found, source_path, friends)
    media_index = _chat_media_index(files_found)

    live = _rows(source_path, _message_sql(source_path))
    data_list = _message_rows(
        live, friends, _participants(source_path, friends),
        local_user_id, _provenance(source_path, _ORIGIN_LIVE), media_index)
    if source_path:
        removed = _removed_in_log(source_path, _message_sql(source_path), _MESSAGE_KEY,
                                  {tuple(row[i] for i in _MESSAGE_KEY) for row in live})
        participants = _participants(source_path, friends, _rows_all_states) if removed else {}
        for row, spans in removed:
            data_list += _message_rows([row], friends, participants, local_user_id,
                                       _recovered_provenance(source_path, spans), media_index)
    data_list.sort(key=_by_creation)
    return _MESSAGE_HEADERS, data_list, source_path


@artifact_processor
def get_snapchat_arroyo_conversations(context):
    '''Live conversation and feed_entry rows, plus ids another state of the write-ahead log holds.'''
    files_found = context.get_files_found()
    source_path = _find(files_found, 'arroyo.db')
    friends = _friends(_find(files_found, 'main.db'))

    data_list = _conversation_rows(source_path, friends, _rows,
                                   _provenance(source_path, _ORIGIN_LIVE))
    removed = _removed_conversation_ids(source_path) if source_path else {}
    if removed:
        data_list += _conversation_rows(
            source_path, friends, _rows_all_states, (_ORIGIN_RECOVERED, '', ''), removed,
            {conversation_id: _recovered_provenance(source_path, spans)
             for conversation_id, spans in removed.items()})
    data_list.sort(key=_by_creation)
    return _CONVERSATION_HEADERS, data_list, source_path


def _media_key_to_message(arroyo_path, claims):
    '''Map each claim media key to the (conversation_id, message_id) that references it.'''
    mapping = {}
    for blob, conversation_id, message_id in _rows(arroyo_path, '''
            SELECT message_content, client_conversation_id, client_message_id
            FROM conversation_message'''):
        for media_key in _message_media_keys(_decode(blob), claims):
            mapping.setdefault(media_key, (conversation_id, message_id))
    return mapping


@artifact_processor
def get_snapchat_chat_media(context):
    '''Cached conversation media from cache_controller.db, rendered and joined to messages.'''
    files_found = context.get_files_found()
    claims, ondisk = _chat_media_index(files_found)
    cache_db = _find(files_found, 'cache_controller.db')
    key_to_message = _media_key_to_message(_find(files_found, 'arroyo.db'), claims)

    data_list = []
    for media_key, info in claims.items():
        cache_key = info['cache_key']
        path = ondisk.get(cache_key)
        media_cell = check_in_media(path, cache_key) if path else ''
        conversation_id, message_id = key_to_message.get(media_key, ('', ''))
        data_list.append((
            _ms_to_utc(info['created']), media_cell, info['media_type'],
            conversation_id, message_id, info['size'], _yes_no(path),
            _ms_to_utc(info['deleted']) if info['deleted'] else '',
            cache_key, info['external_key']))
    data_headers = (('Creation Timestamp', 'datetime'), ('Media', 'media'), 'Media Type',
                    'Conversation ID', 'Client Message ID', 'File Size (bytes)', 'On Disk',
                    ('Deleted Timestamp', 'datetime'), 'Cache Key', 'External Key')
    return data_headers, data_list, cache_db


@artifact_processor
def get_snapchat_memories(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'memories.db')
    rows = _rows(source_path, '''
        SELECT create_time, _id, snap_ids, CASE is_private WHEN 1 THEN 'YES' ELSE 'NO' END,
               cached_servlet_media_formats FROM memories_entry
    ''')
    data_list = [(_ms_to_utc(r[0]), r[1], _text_from_blob(r[2], 0x20, 0x1c), r[3],
                  _text_from_blob(r[4], 0x20, 0x1c)) for r in rows]
    data_headers = (('Timestamp', 'datetime'), 'Memory ID', 'Snap ID', 'Is Private', 'Media Format')
    return data_headers, data_list, source_path


@artifact_processor
def get_snapchat_meo(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'memories.db')
    rows = _rows(source_path,
                 'SELECT user_id, hashed_passcode, master_key, master_key_iv FROM memories_meo_confidential')
    data_list = [(r[0], r[1], _decrypt_meo_code(r[1]), r[2], r[3]) for r in rows]
    data_headers = ('User ID', 'Hashed Passcode', 'Passcode', 'Master Key', 'Master Key IV')
    return data_headers, data_list, source_path


@artifact_processor
def get_snapchat_snap_media(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'memories.db')
    rows = _rows(source_path, '''
        SELECT create_time, memories_snap._id, media_id, memories_entry_id, time_zone_id, format,
               width, height, duration,
               CASE has_overlay_image WHEN 1 THEN 'YES' ELSE 'NO' END,
               overlay_size, overlay_redirect_info,
               CASE front_facing WHEN 1 THEN 'YES' ELSE 'NO' END, size,
               CASE has_location WHEN 1 THEN 'YES' ELSE 'NO' END, latitude, longitude,
               snap_create_user_agent, thumbnail_size, thumbnail_redirect_info
        FROM memories_snap JOIN memories_media ON memories_media._id = media_id
    ''')
    data_list = [(_ms_to_utc(r[0]),) + tuple(r[1:]) for r in rows]
    data_headers = (('Create Time', 'datetime'), 'ID', 'Media ID', 'Memories Entry ID', 'Time Zone ID',
                    'Format', 'Width', 'Height', 'Duration', 'Has Overlay', 'Overlay Size',
                    'Overlay Info', 'Front Facing', 'Size', 'Has Location Info', 'Latitude',
                    'Longitude', 'Snap User Agent', 'Thumbnail Size', 'Thumbnail Info')
    return data_headers, data_list, source_path


def _parse_xml_rows(xml_file):
    data_list = []
    if not xml_file:
        return data_list
    try:
        root = ET.parse(xml_file).getroot()
    except (ET.ParseError, OSError, ValueError):
        return data_list
    for node in root:
        name = node.attrib.get('name', '')
        value = node.attrib.get('value', node.text)
        if name in _XML_UNIX_KEYS and value:
            try:
                value = datetime.datetime.fromtimestamp(
                    int(value) / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
            except (ValueError, TypeError, OverflowError, OSError):
                pass
        data_list.append((name, value))
    return data_list


@artifact_processor
def get_snapchat_identity(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'identity_persistent_store.xml')
    return ('Key', 'Value'), _parse_xml_rows(source_path), source_path


@artifact_processor
def get_snapchat_login_signup(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'LoginSignupStore.xml')
    return ('Key', 'Value'), _parse_xml_rows(source_path), source_path


_SESSION_SECONDS_SUFFIX = '_TIMESTAMP_SEC'


@artifact_processor
def get_snapchat_user_session(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'user_session_shared_pref.xml')
    data_list = []
    for key, value in _parse_xml_rows(source_path):
        if key.endswith(_SESSION_SECONDS_SUFFIX) and value:
            try:
                value = datetime.datetime.fromtimestamp(
                    int(value), datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
            except (ValueError, TypeError, OverflowError, OSError):
                pass
        data_list.append((key, value))
    return ('Key', 'Value'), data_list, source_path


@artifact_processor
def get_snapchat_core_preferences(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'core.db')
    data_list = []
    value_columns = ('booleanValue', 'intValue', 'longValue', 'floatValue',
                     'doubleValue', 'stringValue')
    for row in _rows(source_path, f'''
            SELECT key, {', '.join(value_columns)} FROM Preferences ORDER BY key'''):
        key = row[0]
        value = value_type = ''
        for name, column_value in zip(value_columns, row[1:]):
            if column_value is not None:
                value, value_type = column_value, name
                break
        data_list.append((key, value, value_type))
    data_headers = ('Key', 'Value', 'Value Column')
    return data_headers, data_list, source_path


@artifact_processor
def get_snapchat_core_user_store(context):
    files_found = context.get_files_found()
    source_path = _find(files_found, 'core.db')
    data_list = []
    for rowid, item_key, int_value, real_value, boolean_value, text_value, blob_value in _rows(
            source_path, '''
            SELECT _id, itemKey, intVal, realVal, booleanVal, textVal, blobVal
            FROM SnapUserStore ORDER BY _id'''):
        decoded_key = _decode(item_key)
        group = _pb_text(decoded_key, '1', '1')
        user_id = _pb_text(decoded_key, '1', '2')
        store = _pb_text(decoded_key, '3', '2')
        value = value_type = ''
        for name, column_value in (('intVal', int_value), ('realVal', real_value),
                                   ('booleanVal', boolean_value), ('textVal', text_value)):
            if column_value is not None:
                value, value_type = column_value, name
                break
        if not value_type and blob_value is not None:
            value, value_type = f'{len(blob_value)} byte blob', 'blobVal'
        data_list.append((group, user_id, store, value, value_type, rowid))
    data_headers = ('Group', 'User ID', 'Store', 'Value (as stored)', 'Value Column',
                    'Row ID')
    return data_headers, data_list, source_path
