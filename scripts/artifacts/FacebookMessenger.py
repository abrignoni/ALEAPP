__artifacts_v2__ = {
    "get_fb_user_id": {
        "name": "Facebook Messenger - User ID",
        "description": "Facebook user ID stored in the threads_db2-uid file",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "User ID is the text of the threads_db2-uid file. The threads_db2 chat artifact "
                 "uses it to tell outgoing from incoming. Each non-empty line of each file read is "
                 "a row. A storage copy that reads differently from the preferred one is read too. "
                 "Each of the 11 images with a row held one.",
        "paths": ('*/*threads_db2-uid',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.orca vc 335215725 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.orca vc 343213368 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.facebook.orca | 1 row",
            "hickman_a13": "Android 13 | com.facebook.orca | 1 row",
            "pixel3_a11": "Android 11 | com.facebook.orca | 1 row",
            "pixel3_a12": "Android 12 | com.facebook.orca | 1 row",
            "pixel7a_a14": "Android 14 | com.facebook.orca vc 323609457 | 1 row",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.facebook.orca | 1 row",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.facebook.orca | 1 row",
            "sharon_a13": "Android 13 | com.facebook.orca | 1 row",
            "sharon_a14": "Android 14 | com.facebook.orca vc 324209509 | 1 row",
        },
    },
    "get_fb_msys_chats": {
        "name": "Facebook Messenger - Chats (msys_database)",
        "description": "Facebook/Messenger chat messages (msys_database)",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows that are the same record found in more than one place are merged. App names "
                 "the app folder or folders whose database held the row, and Android User the user "
                 "they belong to. Account ID is the number in the database file name, "
                 "msys_database_<number>. A row only an update rollback copy holds, or holds with "
                 "any value different, is listed with Android User blank. No image run had one. A "
                 "storage copy of a file that reads differently from the preferred one is read "
                 "too. An extraction holding both the Facebook app and Messenger can carry a copy "
                 "of msys_database in each sandbox; the join in this query can also emit the same "
                 "row more than once from a single copy. Merging is keyed on row content within "
                 "the same evidence root, storage class, Android user and account, not on package "
                 "name, so a record present in only one of the copies read is kept: on one tested "
                 "image the two copies held 11 and 13 contacts and the merged result is 13. Sender "
                 "is the contacts name whose id equals the message's sender_id and is blank when "
                 "contacts holds no such row; the messages table declares no foreign key from "
                 "sender_id to contacts. On cookbook_a11 the Messenger copy held 36 messages, 3 of "
                 "them from senders with no contacts row. Direction is Outgoing when sender_id "
                 "equals the facebook_user_id stored in the _user_info table of the same database "
                 "and Incoming otherwise, and is blank when that table cannot be read. On the 16 "
                 "database copies read from anne_a15, cookbook_a11, hc_pixel8pro_a16, "
                 "hc_pixel8pro_a17, pixel3_a12, pixel7a_a14, samsungs20_a13, sharon_a13 and "
                 "sharon_a14, _user_info held one row and its facebook_user_id equalled the number "
                 "in the database file name; on the seven of those images that carry a "
                 "threads_db2-uid file it also equalled that file's content. Signed CDN links (the "
                 "Attachment URL column) are excluded from the key, which means two genuinely "
                 "different items would merge if they matched on every other reported column. "
                 "Attachment Title Text holds attachments.title_text, Attachment Subtitle Text "
                 "holds attachments.subtitle_text and Attachment CTA Native URL holds "
                 "attachment_ctas.native_url, each as stored; what the app puts in them is not "
                 "established. On pixel7a_a14 the two stored native_url values were each a pair of "
                 "decimal numbers separated by a comma. The conversation view groups rows by "
                 "Conversation Key. Conversation Key is the Android user, the Account ID and the "
                 "Thread Key joined by the parser, so two users or accounts holding the same "
                 "thread keep separate conversations.",
        "paths": ('*/msys_database*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038, com.facebook.orca vc 335215725 | 2 rows",
            "cookbook_a11": "Android 11 | com.facebook.katana vc 447626370, com.facebook.orca vc 317412704 | 36 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277, com.facebook.orca vc 343213368 | 0 rows",
            "pixel7a_a14": "Android 14 | com.facebook.orca vc 323609457 | 26 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094, com.facebook.orca vc 337415659 | 0 rows",
            "sharon_a13": "Android 13 | com.facebook.katana vc 443010651, com.facebook.orca vc 312804954 | 8 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791, com.facebook.orca vc 324209509 | 14 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Thread Key",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Sender"
            }
        },
    },
    "get_fb_msys_client_chats": {
        "name": "Facebook Messenger - Chats (msys_database client_messages)",
        "description": "Facebook/Messenger chat messages held in the client_messages table of "
                       "msys_database, with the attachment file when a store key or a hash the "
                       "store records names a file found in the media bank.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Reads client_messages from msys_database in the Messenger sandbox "
                 "(com.facebook.orca/databases) and the Facebook app sandbox "
                 "(com.facebook.katana/app_mib_msys). Unless another image is named, the "
                 "observations in these notes are from anne_a15, hc_pixel8pro_a16, pixel7a_a14 and "
                 "sharon_a14. On those four every client_threads row had transport_key "
                 "AdvancedCrypto. The messages table of the same database is read by the Chats "
                 "(msys_database) artifact, and the two tables are not merged. client_messages has "
                 "no offline_threading_id column. advanced_crypto_transport_messages records one "
                 "on each of its rows, and only some client_messages rows have a row there. None "
                 "of those values equalled a messages.offline_threading_id on these images "
                 "(messages was empty on hc_pixel8pro_a16). On sharon_a14 the Facebook copy held 1 "
                 "client_messages row with the same text and time as a messages row; no other "
                 "image had one. Message Timestamp is client_messages.authoritative_ts_ms read as "
                 "milliseconds since the Unix epoch in UTC, or display_ts_ms where "
                 "authoritative_ts_ms is not positive. On these images authoritative_ts_ms was "
                 "positive on every row whose display_ts_ms was, so the fallback never applied. On "
                 "hickman_a13 and pixel3_a12 authoritative_ts_ms was null on 3 and 2 rows with a "
                 "positive display_ts_ms, so Message Timestamp is display_ts_ms on those rows. On "
                 "the 35 rows of the database copies read that also have a reverb_db "
                 "local_message_persistence_store row, joined through "
                 "advanced_crypto_transport_messages.offline_threading_id, authoritative_ts_ms "
                 "equalled that row's message_timestamp_ms on all 35. display_ts_ms equalled "
                 "authoritative_ts_ms wherever both were positive, except 2 rows of the Messenger "
                 "copy on hc_pixel8pro_a16 that differ by less than a second; on hickman_a13 8 "
                 "rows and on pixel3_a12 3 rows differ, by up to 1455 ms. display_ts_ms is "
                 "declared NOT NULL. Some rows carry the signed 64-bit minimum or that value plus "
                 "one there, with authoritative_ts_ms null (on hickman_a13 and pixel3_a12 "
                 "authoritative_ts_ms holds the same value), and they are reported with no Message "
                 "Timestamp. On these images every row holding the minimum plus one carried "
                 "Messenger's end-to-end encryption notice as its text and every row holding the "
                 "minimum carried no text and a message_content_type of 4. On pixel3_a12 the 2 "
                 "rows holding the minimum plus one carried no text and a message_content_type of "
                 "4. None of them has an advanced_crypto_transport_messages row, so they cannot be "
                 "joined to reverb_db this way; reverb_db is not read. Message Timestamp is filled "
                 "on 16 of 20 rows on hc_pixel8pro_a16, 28 of 49 on anne_a15, 22 of 26 on "
                 "pixel7a_a14 and 3 of 14 on sharon_a14. Local Send Timestamp is local_send_ts_ms "
                 "read the same way. It was set on 7, 6, 10 and 1 rows of those images, every one "
                 "of them Outgoing, and equalled authoritative_ts_ms to the millisecond on each; "
                 "what the app records there is not established. It can be set in one copy and not "
                 "the other. sender_contact_pk is a foreign key to client_contacts, a key local to "
                 "the file. Sender ID is fb_transport_contacts.server_contact_id for that key, "
                 "blank when the key maps to more than one; on these images it equalled "
                 "_user_info.facebook_user_id on the account's own rows and a contacts.id on every "
                 "row. Sender is contacts.name for that id, else client_contacts.displayed_name. "
                 "contacts.name was found for every row on these images, and displayed_name was "
                 "empty on every sender row on three of the four, so it would have given no name "
                 "there. Direction is Outgoing when Sender ID equals _user_info.facebook_user_id "
                 "and Incoming otherwise, and blank when either is missing or _user_info does not "
                 "hold exactly one row. client_threads.pk is assigned locally and differs between "
                 "the two copies of one conversation, and client_threads.thread_key held -1 on "
                 "every thread, so the conversation view groups rows by Conversation Key, which "
                 "holds Thread Participant IDs, the server_contact_id values of the thread's "
                 "client_participants rows, sorted as text. Two threads with the same participants "
                 "would share a value; none did on these images. Thread Name is thread_name, else "
                 "default_thread_name; thread_name was empty on every thread. Reply To Text is "
                 "reply_message_text as stored and was empty on every row except 1 on pixel7a_a14. "
                 "One row is reported per attachment; no message on these images had more than "
                 "one. Attachment Persisted Path is client_attachment_store_keys.persisted_path "
                 "for the attachment: the key whose content_token equals the attachment's "
                 "content_token, else its preview_content_token, else the first key stored for the "
                 "attachment. Every attachment with store keys had a key for each of the two "
                 "tokens, so the content_token key was the one reported on these images. The file "
                 "is looked up at files/bankAndEcho/ plus that path in the same app container and "
                 "Android user, not by file name. When that container holds no file at the path, "
                 "the same path is looked up in the other app's container (Messenger for a "
                 "Facebook app copy, the Facebook app for a Messenger copy) in the same evidence "
                 "root, storage class and Android user. An examiner reported a private extraction "
                 "in which a Facebook app copy recorded store keys whose files were only under the "
                 "Messenger sandbox; this lookup has not been run on that extraction. On anne_a15, "
                 "hc_pixel8pro_a16, samsung_a166u_a16_known_20261116 and sharon_a14 no store key "
                 "names a file found only in the other app's container, so no file is linked this "
                 "way on them; the lookup is covered by constructed test stores only. 6 "
                 "attachments carried a path and 5 of those files were in the images; the Facebook "
                 "app copies held no store keys. An attachment with no store key is matched by a "
                 "hash the store records for it: "
                 "advanced_crypto_transport_attachments.plaintext_hash, a 32-byte BLOB keyed by "
                 "client_attachment_pk, which the schema declares a foreign key to "
                 "client_attachments, and each plaintext_hash in the "
                 "client_attachments.metadata_v2 JSON object, stored in standard base64. Both are "
                 "written in URL-safe base64 without padding to compare them with file names. The "
                 "file used is one named att. or prev. plus that value and an extension, in the "
                 "same container and in the account folder named by the store's own "
                 "msys_database_<id> file name, att. first; Attachment Persisted Path then stays "
                 "blank. This found 1 GIF on each of hc_pixel8pro_a16 and hc_pixel8pro_a17, where "
                 "its attachment has no store key and a NULL metadata_v2, and 2 images on each of "
                 "samsung_a166u_a16_known_20261116 and samsung_a166u_a16_known_20261117, where "
                 "metadata_v2 held the same hashes as the transport table. metadata_v2 held a "
                 "plaintext_hash only on those two images. On every attachment that had a store "
                 "key and a file named by one of its hashes (on anne_a15, pixel7a_a14, "
                 "hc_pixel8pro_a16, hc_pixel8pro_a17 and the two samsung_a166u images), the att. "
                 "file the hash named was a file a store key named. On anne_a15 the hash also "
                 "named a prev. file that no store key names. The Facebook app copies' hashes "
                 "named files only in the Messenger container, and a hash links only within the "
                 "store's own container, so no file is linked from a Facebook app copy on these "
                 "images; a merged row takes its image from the Messenger copy. Every file found "
                 "under media_bank/AdvancedCrypto/<account>/persistent, linked or not, is listed "
                 "in Facebook Messenger - Media Bank, among them the 1 file on hc_pixel8pro_a16, "
                 "the 1 on anne_a15 and the 2 preview files on pixel7a_a14 that no reported store "
                 "key names. Attachment Size is client_attachments.filesize as stored. It equalled "
                 "the byte count of the found file on the 5 attachments carrying both on the four "
                 "images, and differed on 2 of 2 on pixel3_a12 and 3 of 3 on each samsung_a166u "
                 "image; what the value measures is not established. Attachment Type (as stored) "
                 "is attachment_type with no sourced meaning; values 1, 2, 3 and 7 were seen, and "
                 "the 6 rows with 7 had no MIME type and no store key. A row read from both copies "
                 "with every compared value equal is reported once with both apps in App, within "
                 "one evidence root, storage class and Android user. A message two accounts hold "
                 "is listed once for each. A row merges only with a row from another file, one to "
                 "one, so identical rows of one file are all kept, and Local Send Timestamp, "
                 "Attachment and Attachment Persisted Path are left out of the comparison; "
                 "Attachment and its path are taken together from one copy: the copy with more of "
                 "the two filled, and on a tie the copy with a found file; if both are equal, the "
                 "first file read is kept. Rows differing in any other value are reported once per "
                 "copy: on sharon_a14 the Messenger copy holds one client_participants row fewer "
                 "for one conversation and names it differently, so its 2 rows appear from each "
                 "copy, and on hc_pixel8pro_a16 1 message carrying the same offline_threading_id "
                 "in both copies has different text in each and appears from each copy. Two "
                 "further pairs of rows, one per copy, have no recorded id linking them: on "
                 "hc_pixel8pro_a16 the same sender, thread and text with times 526 ms apart, and "
                 "on anne_a15 the same sender, thread and time with different text. Whether each "
                 "pair is one message is not established. Not read: client_reactions_v2 (rows on "
                 "pixel7a_a14 and sharon_a14), edit history, polls, the is_edited, is_forwarded, "
                 "is_hidden and is_tombstoned flags (0 on every row), the bankAndEcho/echo folder "
                 "and reverb_db. App names the app folder or folders whose database held the row. "
                 "Account ID is the number in the database file name, msys_database_<number>. A "
                 "row only an update rollback copy holds, or holds with any value different, is "
                 "listed with Android User blank. No image run had one. Conversation Key is the "
                 "Android user, the Account ID and the Thread Participant IDs joined by the "
                 "parser, so two users or accounts holding the same thread keep separate "
                 "conversations.",
        "paths": (
            '*/com.facebook.orca/databases/msys_database_*',
            '*/com.facebook.katana/app_mib_msys/*/msys_database_*',
            '*/com.facebook.orca/files/bankAndEcho/media_bank/AdvancedCrypto/*/persistent/*',
            '*/com.facebook.katana/files/bankAndEcho/media_bank/AdvancedCrypto/*/persistent/*',
        ),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038, com.facebook.orca vc 335215725 | 49 rows",
            "cookbook_a11": "Android 11 | com.facebook.katana vc 447626370, com.facebook.orca vc 317412704 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277, com.facebook.orca vc 343213368 | 20 rows",
            "hc_pixel8pro_a17": "Android 17 | com.facebook.katana vc 473224492, com.facebook.orca vc 344211717 | 20 rows",
            "hickman_a13": "Android 13 | com.facebook.orca vc 304612195 | 20 rows",
            "pixel3_a11": "Android 11 | com.facebook.orca vc 243644802 | 0 rows",
            "pixel3_a12": "Android 12 | com.facebook.orca vc 297217591 | 14 rows",
            "pixel7a_a14": "Android 14 | com.facebook.orca vc 323609457 | 26 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.facebook.katana vc 707414481, com.facebook.orca vc 347415280 | 169 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.facebook.katana vc 707414481, com.facebook.orca vc 347415280 | 169 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094, com.facebook.orca vc 337415659 | 0 rows",
            "sharon_a13": "Android 13 | com.facebook.katana vc 443010651, com.facebook.orca vc 312804954 | 0 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791, com.facebook.orca vc 324209509 | 14 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Thread Participant IDs",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Sender",
                "mediaColumn": "Attachment",
            }
        },
    },
    "facebook_messenger_media_bank": {
        "name": "Facebook Messenger - Media Bank",
        "description": "The files in the media bank under files/bankAndEcho of the Messenger and "
                       "Facebook app sandboxes, one row each, with the msys_database attachment "
                       "a store key or a recorded hash links it to.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per file found under "
                 "files/bankAndEcho/media_bank/AdvancedCrypto/<account>/persistent/ in the "
                 "Messenger (com.facebook.orca) and Facebook app (com.facebook.katana) sandboxes, "
                 "or one row per linking client_attachments row when more than one links it. The "
                 "Messenger and Facebook app copies of one attachment are separate rows, so a file "
                 "linked from both stores is listed once for each. No file was linked to more than "
                 "one on the eight images holding media bank files. Copies of one file under "
                 "/data/data, /data/user/0 and data_mirror are reported once. Linked By says how "
                 "the file is tied to a client_attachments row of an msys_database in the same "
                 "evidence root, storage class and Android user. The store is in the same app "
                 "container, except for the last basis below. 'store key persisted_path': that "
                 "attachment's client_attachment_store_keys.persisted_path equals the file's path "
                 "under files/bankAndEcho/. 'advanced_crypto_transport_attachments "
                 "plaintext_hash': the file is named att. or prev., 43 characters and an "
                 "extension, and those characters equal the plaintext_hash BLOB of an "
                 "advanced_crypto_transport_attachments row for that attachment "
                 "(client_attachment_pk, which the schema declares a foreign key to "
                 "client_attachments), written in URL-safe base64 without padding. 'metadata_v2 "
                 "plaintext_hash': the same for a plaintext_hash in the attachment's "
                 "client_attachments.metadata_v2 JSON object, converted from standard base64. A "
                 "hash names no folder, so a hash link also requires the account folder in the "
                 "file's path to equal the id in the store's msys_database_<id> file name. 'store "
                 "key persisted_path, other app sandbox': a store key of an msys_database in the "
                 "other app's container (the Facebook app for a Messenger file, Messenger for a "
                 "Facebook app file), in the same evidence root, storage class and Android user, "
                 "records the file's path, and that other container holds no file at the path. A "
                 "hash link is never made across the two containers. No such link was made on "
                 "anne_a15, hc_pixel8pro_a16, samsung_a166u_a16_known_20261116 and sharon_a14. "
                 "Several bases are joined with '; '. A file nothing links is reported with the "
                 "attachment columns blank. Name Hash Matches Content is Yes when those 43 "
                 "characters equal the URL-safe base64 SHA-256 of the file's bytes, No when they "
                 "do not, and blank for a file not named that way. Message Timestamp, Thread "
                 "Participant IDs and Sender ID are read for the linked attachment's message as in "
                 "Facebook Messenger - Chats (msys_database client_messages), and were filled on "
                 "every linked row on these images. Attachment PK is client_attachments.pk, a key "
                 "local to the file, and Attachment Size is client_attachments.filesize as stored. "
                 "Account ID is the account folder in the file's path and held one value per "
                 "image. App and Android User are those of the folder the media file is in. A file "
                 "that cannot be read is logged and listed with no File Size and no Name Hash "
                 "Matches Content. Thread Participant IDs held one value on every image on its "
                 "linked rows: every linked file on an image is tied to a message in a thread with "
                 "the same participants. Linked By and Attachment MIME Type each held one value on "
                 "hickman_a13, pixel3_a12 and pixel7a_a14, and Name Hash Matches Content held Yes "
                 "on every pixel7a_a14 row. Measured on the eight images holding media bank files, "
                 "30 files: 10 linked by store key only (the 8 on hickman_a13 and pixel3_a12, "
                 "named <time>.att.<uuid>.jpg or <time>.prev.<uuid>.jpg in dated subfolders, and 1 "
                 "file with no extension on each hc_pixel8pro image), 7 by store key and the "
                 "transport hash, 2 by all three, 3 by the transport hash alone (1 GIF on each "
                 "hc_pixel8pro image and 1 prev. file on anne_a15) and 8 by both hashes without a "
                 "store key (on the two samsung_a166u images); every file was linked. Name Hash "
                 "Matches Content was Yes on 17 of the 20 files named with a hash and No on 3 "
                 "prev. files, 1 on anne_a15 and 1 on each samsung_a166u image; each of the three "
                 "carries the hash of the att. file of the same attachment, which is also in the "
                 "media bank. Attachment Size equalled the linked att. file's byte count, where "
                 "both are present, except on pixel3_a12 (2 of 2) and the three attachments on "
                 "each samsung_a166u image; what the value measures is not established. No file "
                 "was found under com.facebook.katana/files/bankAndEcho on these images. Not read: "
                 "the media bank staging folders and "
                 "com.facebook.katana/files/mib_msys/<account>/media_bank, which held no file with "
                 "data on these images, the bankAndEcho/echo folder, bankAndEcho/mms_media_manager "
                 "and bankAndEcho/mms_media_key_store (1 file on each samsung_a166u image).",
        "paths": (
            '*/com.facebook.orca/databases/msys_database_*',
            '*/com.facebook.katana/app_mib_msys/*/msys_database_*',
            '*/com.facebook.orca/files/bankAndEcho/media_bank/AdvancedCrypto/*/persistent/*',
            '*/com.facebook.katana/files/bankAndEcho/media_bank/AdvancedCrypto/*/persistent/*',
        ),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.orca vc 335215725 | 2 rows",
            "cookbook_a11": "Android 11 | com.facebook.orca vc 317412704 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.orca vc 343213368 | 3 rows",
            "hc_pixel8pro_a17": "Android 17 | com.facebook.orca vc 344211717 | 3 rows",
            "hickman_a13": "Android 13 | com.facebook.orca vc 304612195 | 4 rows",
            "pixel3_a11": "Android 11 | com.facebook.orca vc 243644802 | 0 rows",
            "pixel3_a12": "Android 12 | com.facebook.orca vc 297217591 | 4 rows",
            "pixel7a_a14": "Android 14 | com.facebook.orca vc 323609457 | 4 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.facebook.orca vc 347415280 | 5 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.facebook.orca vc 347415280 | 5 rows",
            "samsungs20_a13": "Android 13 | com.facebook.orca vc 337415659 | 0 rows",
            "sharon_a13": "Android 13 | com.facebook.orca vc 312804954 | 0 rows",
            "sharon_a14": "Android 14 | com.facebook.orca vc 324209509 | 0 rows",
        },
    },
    "get_fb_msys_calls": {
        "name": "Facebook Messenger - Calls (msys_database)",
        "description": "Facebook/Messenger call log (msys_database)",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows that are the same record found in more than one place are merged. App names "
                 "the app folder or folders whose database held the row, and Android User the user "
                 "they belong to. Account ID is the number in the database file name, "
                 "msys_database_<number>. A row only an update rollback copy holds, or holds with "
                 "any value different, is listed with Android User blank. No image run had one. A "
                 "storage copy of a file that reads differently from the preferred one is read "
                 "too. An extraction holding both the Facebook app and Messenger can carry a copy "
                 "of msys_database in each sandbox; the join in this query can also emit the same "
                 "row more than once from a single copy. Merging is keyed on row content within "
                 "the same evidence root, storage class, Android user and account, not on package "
                 "name, so a record present in only one of the copies read is kept: on one tested "
                 "image the two copies held 11 and 13 contacts and the merged result is 13. Every "
                 "reported column except App takes part in the merge key, so a call two accounts "
                 "hold is listed once for each. Rows come from the call_log table. Call Direction "
                 "shows Outgoing for a stored call_direction of 1 and Incoming for 2. Video Call "
                 "shows Yes for a stored call_media_type of 2. The Has Been Seen (as stored) "
                 "column holds call_log.has_been_seen without a label; its meaning and any "
                 "answered-call interpretation are not established. No source for the direction "
                 "and media mappings was found and they were not tested against known calls, so "
                 "what each stored value means is not established. On pixel7a_a14 (8 rows) and "
                 "hc_pixel8pro_a16 (2 rows) the 3 rows with has_been_seen 0 all carried a Call "
                 "Duration above zero. Party Name is the contacts name whose id equals the call's "
                 "thread_key. It was filled on 4 of 8 rows on pixel7a_a14 and on 0 of 2 rows on "
                 "hc_pixel8pro_a16. Thread Participants names the call thread's members in the "
                 "participants table other than the account (the id in the database's name, "
                 "msys_database_<id>), each by contact name, else nickname, with the member id, "
                 "sorted and joined with ', '. The table holds a thread's members as stored now, "
                 "not at the time of the call; the column is blank when the table cannot be read, "
                 "and a member row with no id is not named. On hickman_a13 Party Name was blank on "
                 "its 3 calls and Thread Participants named a member on all 3; on pixel7a_a14 it "
                 "named a member on all 8 calls, 4 of them with Party Name blank. Every call "
                 "thread there held the account and one other member. On hc_pixel8pro_a16 it named "
                 "a member on both calls. The same was also seen on a private sample.",
        "paths": ('*/msys_database*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038, com.facebook.orca vc 335215725 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277, com.facebook.orca vc 343213368 | 2 rows",
            "hc_pixel8pro_a17": "Android 17 | com.facebook.katana vc 473224492, com.facebook.orca vc 344211717 | 2 rows",
            "hickman_a13": "Android 13 | 3 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | com.facebook.orca vc 323609457 | 8 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094, com.facebook.orca vc 337415659 | 0 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791, com.facebook.orca vc 324209509 | 0 rows",
        },
    },
    "get_fb_reverb_deleted_messages": {
        "name": "Facebook Messenger - Deleted Messages (reverb_db)",
        "description": "Rows of the local_message_persistence_store_deleted_messages table in reverb_db, "
                       "read from the Messenger and Facebook app sandboxes: the message time and the "
                       "deletion time each row records, with the thread id and offline threading ids "
                       "as stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Reads local_message_persistence_store_deleted_messages from reverb_db in the "
                 "Messenger sandbox (com.facebook.orca/databases) and the Facebook app sandbox "
                 "(com.facebook.katana/app_mib_msys), one row per record. The table name is the "
                 "only source for calling these deleted messages. No image listed in sample_data "
                 "has a row, so what action writes one is not established. On the images listed in "
                 "sample_data the table has no column named for message text. "
                 "deleted_message_payload and deletion_message_payload are not decoded. The SQLite "
                 "length() of each is reported, which is a byte count for a BLOB value, so a "
                 "filled payload is visible. Deletion Timestamp and Message Timestamp convert "
                 "deletion_timestamp_ms and message_timestamp_ms as Unix milliseconds. A NULL, "
                 "zero or negative value is shown blank. In the images listed in sample_data, "
                 "message_timestamp_ms in reverb_db's live local_message_persistence_store table "
                 "equalled client_messages.authoritative_ts_ms in the msys_database beside it on "
                 "every joined row: 39 rows across 6 files on 4 images, 22 distinct offline "
                 "threading ids, joined through advanced_crypto_transport_messages. samsungs20_a13 "
                 "had no live rows. That is a different table from the one this artifact reads. No "
                 "row on these images tests either time column of the deleted messages table. "
                 "Thread ID, the offline threading ids, Top-level Offline Threading ID, "
                 "Supplemental Key and Local Only (as stored) are reported as stored, and a NULL "
                 "is shown blank. What each identifies is not established. Account ID is the "
                 "number in the reverb_db_<id>.db file name; it equalled "
                 "_user_info.facebook_user_id of the msys_database_<id> beside it on 9 of 9 files "
                 "on these images. A storage view of a file that reads differently from the "
                 "preferred copy is read too. A record read from more than one file is reported "
                 "once with every app in App, within one evidence root, storage class and Android "
                 "user, when every reported value other than Deletion Timestamp and Deletion "
                 "Message Payload Size is equal, Account ID included. Each file gives at most one "
                 "row to a merged record, so identical rows of one file are all kept, and a row "
                 "whose Deletion Timestamp and Deletion Message Payload Size match exactly is "
                 "paired before one whose values differ. An examiner reported a private extraction "
                 "in which the Messenger and Facebook app copies of the same records differed in "
                 "deletion_timestamp_ms on most of them and in the length of "
                 "deletion_message_payload on some, with message_timestamp_ms, thread_id, "
                 "offline_threading_id and deletion_offline_threading_id equal. Whether the "
                 "remaining columns were equal was not reported, and this merge has not been run "
                 "on that extraction. Which copy holds the time of the deletion is not "
                 "established, so neither value is dropped: the merged row shows the values of the "
                 "first file read, whose app is the first named in App, and Differing Values in "
                 "Other Copies lists, for each other file whose value differs, "
                 "deletion_timestamp_ms as stored (milliseconds), the deletion_message_payload "
                 "length, or both, with the path of that file in the extraction. A stored NULL is "
                 "written as NULL. It is blank when the copies agree. The table was present and "
                 "empty on every image listed in sample_data, so no column of this artifact has "
                 "been seen filled on these images.",
        "paths": (
            '*/com.facebook.orca/databases/reverb_db_*',
            '*/com.facebook.katana/app_mib_msys/*/reverb_db_*',
        ),
        "output_types": "standard",
        "artifact_icon": "trash-2",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038, com.facebook.orca vc 335215725 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277, com.facebook.orca vc 343213368 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.facebook.katana vc 473224492, com.facebook.orca vc 344211717 | 0 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094, com.facebook.orca vc 337415659 | 0 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791, com.facebook.orca vc 324209509 | 0 rows",
        },
    },
    "get_fb_msys_contacts": {
        "name": "Facebook Messenger - Contacts (msys_database)",
        "description": "Facebook/Messenger contacts (msys_database)",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows that are the same record found in more than one place are merged. App names "
                 "the app folder or folders whose database held the row, and Android User the user "
                 "they belong to. Account ID is the number in the database file name, "
                 "msys_database_<number>. A row only an update rollback copy holds, or holds with "
                 "any value different, is listed with Android User blank. No image run had one. A "
                 "storage copy of a file that reads differently from the preferred one is read "
                 "too. An extraction holding both the Facebook app and Messenger can carry a copy "
                 "of msys_database in each sandbox. Merging is keyed on row content within the "
                 "same evidence root, storage class, Android user and account, not on package "
                 "name, so a record present in only one of the copies read is kept: on one tested "
                 "image the two copies held 11 and 13 contacts and the merged result is 13. Signed "
                 "CDN links (the Profile Pic URL column) are excluded from the key, which means "
                 "two genuinely different items would merge if they matched on every other "
                 "reported column. Friendship Status (as stored) is the friendship_status integer "
                 "as the database holds it. No source for the meaning of its values was found, so "
                 "no label is applied. The stored values on the five images listed in sample_data "
                 "were 0, 1, 3, 4 and 5; 0 was held by 12 contact rows across the copies read, 9 "
                 "of them the row of the account the database is named for and 3 of them not. "
                 "Birthday Timestamp (as stored) is birthday_timestamp as the database holds it, "
                 "and Birthdate (MM-DD) is the month and day of that value read as Unix seconds in "
                 "UTC. The database records no time zone for the value. On the five images listed "
                 "in sample_data all 78 stored values (35 contact rows held none) fell in 1970 at "
                 "midnight in the America/Los_Angeles zone, and the UTC month and day equalled the "
                 "month and day of that midnight on all 78. A value stored as midnight in a zone "
                 "east of UTC would show as the previous day; none was seen.",
        "paths": ('*/msys_database*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038, com.facebook.orca vc 335215725 | 22 rows",
            "cookbook_a11": "Android 11 | com.facebook.katana vc 447626370, com.facebook.orca vc 317412704 | 248 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277, com.facebook.orca vc 343213368 | 3 rows",
            "hc_pixel8pro_a17": "Android 17 | com.facebook.katana vc 473224492, com.facebook.orca vc 344211717 | 3 rows",
            "hickman_a13": "Android 13 | com.facebook.orca | 2 rows",
            "pixel3_a12": "Android 12 | com.facebook.orca | 3 rows",
            "pixel7a_a14": "Android 14 | com.facebook.orca vc 323609457 | 2 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.facebook.katana vc 707414481, com.facebook.orca vc 347415280 | 2 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.facebook.katana vc 707414481, com.facebook.orca vc 347415280 | 2 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094, com.facebook.orca vc 337415659 | 1 row",
            "sharon_a13": "Android 13 | com.facebook.katana vc 443010651, com.facebook.orca vc 312804954 | 13 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791, com.facebook.orca vc 324209509 | 35 rows",
        },
    },
    "get_fb_threads_chats": {
        "name": "Facebook Messenger - Chats (threads_db2)",
        "description": "Chat messages held in threads_db2, with the direction, sender, text and "
                       "the first attachment or share",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows were seen on three images: 26 on hickman_a13, 27 on pixel3_a11 and 34 on "
                 "pixel3_a12. Direction is Outgoing when Sender ID equals the text of the "
                 "threads_db2-uid file beside the database and Incoming otherwise; it is blank "
                 "when that file is missing or the message has no sender ID. A rollback copy with "
                 "no such file beside it takes the live file's. It was filled on all 87 rows. "
                 "Message is blank on 32 of the 87 rows, and each of those holds an attachment "
                 "name, a share or a Sticker ID (as stored in sticker_id, 1 row on each pixel3 "
                 "image). Only the first attachment and the first share of a message are reported. "
                 "Messages with msg_type -1 are not reported, and messages carrying "
                 "generic_admin_message_extensible_data are in Facebook Messenger - Calls and "
                 "Admin Messages (threads_db2). Message Reaction Timestamp is read from whichever "
                 "of four column spellings the database carries. reaction_timestamp is read as "
                 "Unix seconds: the 3 values on hickman_a13, the only reactions seen, fall 31 to "
                 "49 seconds after their messages when read that way. The other three spellings "
                 "end in _ms and are read as Unix milliseconds on the name alone. None was present "
                 "on the images run, so that reading is untested. The conversation view groups "
                 "messages by Conversation Key, the Android user and the Thread Key joined by the "
                 "parser, so two users holding the same thread keep separate conversations.",
        "paths": ('*/*threads_db2', '*/*threads_db2-*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Thread Key",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender Name"
            }
        },
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277 | 0 rows",
            "hickman_a13": "Android 13 | com.facebook.orca | 26 rows",
            "pixel3_a11": "Android 11 | com.facebook.orca | 27 rows",
            "pixel3_a12": "Android 12 | com.facebook.orca | 34 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094 | 0 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791 | 0 rows",
        },
    },
    "get_fb_threads_calls": {
        "name": "Facebook Messenger - Calls and Admin Messages (threads_db2)",
        "description": "Messages in threads_db2 that carry admin metadata, with the event name, "
                       "the message sender, the caller_id and callee_id the metadata holds and the "
                       "duration as stored.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows are the messages whose generic_admin_message_extensible_data is not NULL "
                 "and whose thread is in the threads table. A row is a call only when its metadata "
                 "says so: on hickman_a13 (4 rows), pixel3_a11 (8) and pixel3_a12 (8) Event (as "
                 "stored) held one_on_one_call_ended on all 20. Metadata Caller Name and Metadata "
                 "Callee Name are thread_users.name for the metadata's caller_id and callee_id, "
                 "and are blank when the table holds no name for the ID. On all 20 rows the two "
                 "keys held the same ID and the message's Sender ID was the other member of the "
                 "thread, so who placed each call is not established from these fields. Message "
                 "Timestamp is timestamp_ms read as Unix milliseconds. Derived Timestamp is that "
                 "time less call_duration read as seconds; no source for the unit of call_duration "
                 "was found, so whether it is the start of the call is not established. Duration "
                 "HH:MM:SS shows call_duration on the same unsourced reading as seconds and wraps "
                 "after 24 hours. Call Duration (as stored) holds the value itself. Video (as "
                 "stored) is the metadata's video value as SQLite returns it: a JSON true or false "
                 "shows as 1 or 0. Admin Metadata (as stored) keeps the original form. Sender ID "
                 "is sender.user_key without its first nine characters (FACEBOOK:). The complete "
                 "metadata and sender JSON are reported as stored; a row whose JSON cannot be read "
                 "is kept with the extracted columns blank, and the log says how many there were.",
        "paths": ('*/*threads_db2', '*/*threads_db2-*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277 | 0 rows",
            "hickman_a13": "Android 13 | com.facebook.orca | 4 rows",
            "pixel3_a11": "Android 11 | com.facebook.orca | 8 rows",
            "pixel3_a12": "Android 12 | com.facebook.orca | 8 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094 | 0 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791 | 0 rows",
        },
    },
    "get_fb_threads_contacts": {
        "name": "Facebook Messenger - Contacts (threads_db2)",
        "description": "Users held in the thread_users table of threads_db2",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows were seen on hickman_a13 (2), pixel3_a11 (3) and pixel3_a12 (3). Is "
                 "Messenger User (as stored) holds is_messenger_user without a label, preserving "
                 "NULL and unknown values. It held 1 on all 8 rows and what it means is not "
                 "established. Friendship Status and Contact Relationship Status are reported as "
                 "stored.",
        "paths": ('*/*threads_db2', '*/*threads_db2-*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana vc 465218038 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.facebook.katana vc 472143277 | 0 rows",
            "hickman_a13": "Android 13 | com.facebook.orca | 2 rows",
            "pixel3_a11": "Android 11 | com.facebook.orca | 3 rows",
            "pixel3_a12": "Android 12 | com.facebook.orca | 3 rows",
            "samsungs20_a13": "Android 13 | com.facebook.katana vc 467618094 | 0 rows",
            "sharon_a14": "Android 14 | com.facebook.katana vc 454415791 | 0 rows",
        },
    }
}

import base64
import datetime
import hashlib
import json
import os
import re
import sqlite3

from scripts.artifacts.storagePathViews import (android_user, canonical_path, snapshot_key, unique_files,
                                               union_view_rows, without_snapshot_repeats)
from scripts.context import Context
from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc, null_absent_columns, open_sqlite_db_readonly, is_sqlite_sidecar


def _str_to_utc(value):
    """Parse a 'YYYY-MM-DD HH:MM:SS' UTC string (from SQL datetime()) into an aware datetime."""
    if not value:
        return ''
    try:
        return datetime.datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S').replace(
            tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return ''


def _namespace(relative_path):
    """Partition copies by evidence root, storage class and Android user."""
    key, _rank = canonical_path(relative_path)
    if '\x00' in key:
        return key.split('\x00', 2)[0:2]
    # An unrecognized path cannot prove a shared storage/user namespace.
    return ['unknown', str(relative_path)]


def _src(file_found, _seeker):
    # The evidence relative path for a row. The framework's reducer, not a hand-rolled
    # replace with a fallback that would publish the staged path.
    return Context.get_relative_path(file_found)


def _q(cursor, sql):
    try:
        cursor.execute(sql)
        return cursor.fetchall()
    except sqlite3.Error as error:
        # Stores of other app versions lack some tables and columns; that is not a fault.
        if 'no such' not in str(error):
            logfunc(f'Facebook Messenger: a database could not be read in full: {error}')
        return []


def _apps(source):
    """The Facebook packages holding the '; ' joined evidence relative paths of a row."""
    found = []
    for path in str(source).split('; '):
        app = next((part for part in reversed(re.split(r'[\\/]', path)) if part.startswith('com.facebook.')), '')
        if app and app not in found:
            found.append(app)
    return '; '.join(found)


def _accounts(source):
    """The account IDs in the msys_database_<id> names of a row's '; ' joined paths."""
    found = (_STORE_ACCOUNT.match(re.split(r'[\\/]', path)[-1]) for path in str(source).split('; '))
    return '; '.join(dict.fromkeys(match.group(1) for match in found if match))


def _app_and_user(data_list, account=False):
    """Replace the source paths, last in each row, with the app or apps and the Android user.
    With account, the account ID the store is named for comes first.

    Rows are merged only within one Android user, so the first path answers for the user.
    """
    return [tuple(row[:-1]) + ((_accounts(row[-1]),) if account else ())
            + (_apps(row[-1]), android_user(str(row[-1]).split('; ', maxsplit=1)[0]))
            for row in data_list]


def _with_conversation_key(data_list, thread_index, account=False):
    """Add, before the account ID, app and user that end each row, the value a conversation is
    grouped by. Two Android users or two accounts can hold the same thread, and each keeps its
    own conversation."""
    tail = 3 if account else 2
    rows = []
    for row in data_list:
        scope = [f'user {row[-1]}' if row[-1] else '', row[-3] if account else '', str(row[thread_index] or '')]
        rows.append((*row[:-tail], ' | '.join(part for part in scope if part), *row[-tail:]))
    return rows


def _merge_by_source(data_list, volatile=()):
    '''Collapse rows that are the same record found in more than one app sandbox.

    The Facebook app and Messenger keep the same MSYS mailbox, and an extraction holding
    both carries a copy in each app's own sandbox
    (com.facebook.katana/app_mib_msys/v2/<uid>/ and com.facebook.orca/databases/). Without
    this the same message is reported once per copy.

    Rows are keyed on their content within a proven evidence-root/storage-user namespace
    and the account the store is named for,
    rather than filtered by package name, so a record
    present in only one of the sandboxes is kept. The source path, which is last,
    is excluded from the key and the paths of every copy are joined, so the row still
    records each location the record was found in.

    volatile holds the indexes of columns that legitimately differ between copies of the
    same record and so must not take part in the key. Each app requests its own signed
    CDN link for the same attachment or profile picture, and on the tested images those
    links were the only difference: across the two copies of an eleven contact store the
    profile picture URL differed on nine and every other column matched, and across eight
    shared messages the attachment URL differed on one. The first copy's value is kept.
    '''
    skip = set(volatile)
    merged = {}
    order = []
    for row in without_snapshot_repeats(data_list):
        key = (tuple(_namespace(row[-1])), _accounts(row[-1]),
               tuple(value for index, value in enumerate(row[:-1]) if index not in skip))
        if key not in merged:
            merged[key] = list(row)
            order.append(key)
            continue
        existing = str(merged[key][-1] or '')
        addition = str(row[-1] or '')
        if addition and addition not in existing.split('; '):
            merged[key][-1] = f'{existing}; {addition}' if existing else addition
    return [tuple(merged[key]) for key in order]


@artifact_processor
def get_fb_user_id(context):
    files_found = unique_files(context, keep_differing_views=True)
    seeker = context.get_seeker()
    file_rows = []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('threads_db2-uid'):
            continue
        rel = _src(file_found, seeker)
        rows = []
        file_rows.append((file_found, rows))
        try:
            with open(file_found, 'r', encoding='utf-8', errors='replace') as dat:
                for line in dat:
                    uid = line.strip()
                    if uid:
                        rows.append((uid, rel))
        except OSError:
            continue

    data_list = _app_and_user(without_snapshot_repeats(
        union_view_rows(context, file_rows, ignore=(1,))))
    data_headers = ('User ID', 'App', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def get_fb_msys_chats(context):
    files_found = unique_files(context, keep_differing_views=True)
    seeker = context.get_seeker()
    data_list = []
    sources = []
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.basename(file_found).startswith('msys_database_'):
            continue
        rel = _src(file_found, seeker)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        sources.append(file_found)
        cursor = db.cursor()
        # The account id this database records for itself. This artifact's path pattern
        # does not return the threads_db2-uid file, and the Facebook app's sandbox has none.
        uid_rows = _q(cursor, 'SELECT facebook_user_id FROM _user_info')
        fb_uid = str(uid_rows[0][0]) if len(uid_rows) == 1 and uid_rows[0][0] is not None else ''
        rows = _q(cursor, '''
        SELECT
            datetime(messages.timestamp_ms/1000,'unixepoch'),
            contacts.name,
            messages.sender_id,
            messages.thread_key,
            messages.text,
            attachments.title_text,
            attachments.subtitle_text,
            attachments.filename,
            attachments.playable_url_mime_type,
            attachments.playable_url,
            attachment_ctas.native_url,
            reactions.reaction,
            datetime(reactions.reaction_creation_timestamp_ms/1000,'unixepoch'),
            CASE
                WHEN messages.is_admin_message = 1 THEN "Yes"
                WHEN messages.is_admin_message = 0 THEN "No"
                ELSE messages.is_admin_message
            END,
            messages.message_id
        FROM messages
        LEFT JOIN contacts ON contacts.id = messages.sender_id
        LEFT JOIN attachments ON attachments.message_id = messages.message_id
        LEFT JOIN attachment_ctas ON messages.message_id = attachment_ctas.message_id
        LEFT JOIN reactions ON reactions.message_id = messages.message_id
        ORDER BY messages.timestamp_ms ASC
        ''')
        for row in rows:
            if fb_uid and row[2] is not None:
                direction = 'Outgoing' if str(row[2]) == fb_uid else 'Incoming'
            else:
                direction = ''
            data_list.append((
                _str_to_utc(row[0]),
                _str_to_utc(row[12]),
                direction,
                row[1],
                row[3],
                row[4],
                row[2],
                row[5],
                row[6],
                row[7],
                row[8],
                row[9],
                row[10],
                row[11],
                row[13],
                row[14],
                rel,
            ))
        db.close()

    data_headers = (
        ('Message Timestamp', 'datetime'),
        ('Reaction Timestamp', 'datetime'),
        'Direction',
        'Sender',
        'Thread Key',
        'Message',
        'Sender ID',
        'Attachment Title Text',
        'Attachment Subtitle Text',
        'Attachment Name',
        'Attachment Type',
        'Attachment URL',
        'Attachment CTA Native URL',
        'Reaction',
        'Is Admin Message',
        'Message ID',
        'Conversation Key', 'Account ID', 'App',
        'Android User',
    )
    # index 11 is Attachment URL, a per-app signed CDN link
    return data_headers, _with_conversation_key(_app_and_user(
        _merge_by_source(data_list, volatile=(11,)), account=True), 4, account=True), '\n'.join(sources)


def _container_key(relative_path):
    """(evidence root, storage class and user, package) of a path under an app data
    directory, or None when the path is not under one."""
    key, _rank = canonical_path(relative_path)
    parts = key.split('\x00')
    if len(parts) != 3:
        return None
    package = parts[2].lstrip('/').split('/', 1)[0]
    return (parts[0], parts[1], package)


_MEDIA_BANK_ROOT = '/files/bankAndEcho/'


def _media_bank_index(files_found):
    """{(container, path under bankAndEcho): staged file} for the media bank files found.

    client_attachment_store_keys.persisted_path is relative to the app's
    files/bankAndEcho/ folder, so a file is found by that folder's container and the
    recorded path, never by its file name alone.
    """
    index = {}
    for file_found in files_found:
        file_found = str(file_found)
        relative = Context.get_relative_path(file_found).replace('\\', '/')
        if _MEDIA_BANK_ROOT not in relative:
            continue
        container = _container_key(relative)
        if container is None:
            continue
        persisted = relative.split(_MEDIA_BANK_ROOT, 1)[1]
        index.setdefault((container, persisted), file_found)
    return index


# The Facebook app and Messenger keep copies of one mailbox. A store key the Facebook app's
# copy records can name a file that is under the Messenger sandbox's files/bankAndEcho/ and
# not under its own.
_SIBLING_PACKAGE = {'com.facebook.orca': 'com.facebook.katana',
                    'com.facebook.katana': 'com.facebook.orca'}


def _sibling_container(container):
    """The other app's container in the same evidence root, storage class and user."""
    if container is None or container[2] not in _SIBLING_PACKAGE:
        return None
    return (container[0], container[1], _SIBLING_PACKAGE[container[2]])


def _media_by_store_key(container, persisted, media_index):
    """The staged file at a store key's recorded path, else None.

    The file is looked up in the store's own container first. Only when that container
    holds no file at the path is the same path looked up in the other app's container,
    within the same evidence root, storage class and Android user.
    """
    if container is None or not persisted:
        return None
    media_file = media_index.get((container, persisted))
    if media_file is not None:
        return media_file
    sibling = _sibling_container(container)
    return media_index.get((sibling, persisted)) if sibling else None


# A media bank file named att.<hash>.<ext> or prev.<hash>.<ext>, where <hash> is 43
# characters of URL-safe base64 without padding (the length of a SHA-256). Only this form
# is linked by a recorded hash; other names are linked by a store key or not at all.
_HASH_NAMED_FILE = re.compile(r'^(att|prev)\.([A-Za-z0-9_-]{43})\.[A-Za-z0-9]+$')
_STORE_ACCOUNT = re.compile(r'^msys_database_(\d+)$')
_TRANSPORT_HASH_BASIS = 'advanced_crypto_transport_attachments plaintext_hash'
_METADATA_HASH_BASIS = 'metadata_v2 plaintext_hash'
_STORE_KEY_BASIS = 'store key persisted_path'
_SIBLING_STORE_KEY_BASIS = 'store key persisted_path, other app sandbox'


def _store_account(file_found):
    """The account id in a store file name, msys_database_<id>, else None."""
    match = _STORE_ACCOUNT.match(os.path.basename(str(file_found)))
    return match.group(1) if match else None


def _media_bank_account(persisted_path):
    """The account folder of a path under bankAndEcho, media_bank/<transport>/<account>/..."""
    parts = persisted_path.split('/')
    if len(parts) >= 4 and parts[0] == 'media_bank':
        return parts[2]
    return None


def _url_safe_bytes(value):
    """A 32-byte BLOB as URL-safe base64 without padding, the form a file name carries."""
    if isinstance(value, bytes) and len(value) == 32:
        return base64.urlsafe_b64encode(value).decode('ascii').rstrip('=')
    return None


def _url_safe_text(value):
    """A standard base64 string as URL-safe base64 without padding."""
    if not isinstance(value, str) or not value:
        return None
    return value.replace('+', '-').replace('/', '_').rstrip('=')


def _attachment_hashes(cursor):
    """{attachment pk: [(URL-safe hash, basis), ...]} from the hashes a store records.

    advanced_crypto_transport_attachments.plaintext_hash is a BLOB keyed by
    client_attachment_pk, declared a foreign key to client_attachments (pk).
    client_attachments.metadata_v2, where present, is a JSON object whose entries can
    carry plaintext_hash in standard base64. A value of another type or shape gives none.
    """
    hashes = {}

    def add(attachment_pk, value, basis):
        if value and (value, basis) not in hashes.setdefault(attachment_pk, []):
            hashes[attachment_pk].append((value, basis))

    tables = {row[0] for row in _q(cursor, "SELECT name FROM sqlite_master WHERE type='table'")}
    if 'advanced_crypto_transport_attachments' in tables:
        for attachment_pk, value in _q(cursor, '''
                SELECT client_attachment_pk, plaintext_hash
                FROM advanced_crypto_transport_attachments ORDER BY pk'''):
            add(attachment_pk, _url_safe_bytes(value), _TRANSPORT_HASH_BASIS)
    columns = {row[1] for row in _q(cursor, 'PRAGMA table_info(client_attachments)')}
    if 'metadata_v2' in columns:
        for attachment_pk, metadata in _q(
                cursor, 'SELECT pk, metadata_v2 FROM client_attachments ORDER BY pk'):
            if not isinstance(metadata, str) or not metadata:
                continue
            try:
                parsed = json.loads(metadata)
            except ValueError:
                continue
            if not isinstance(parsed, dict):
                continue
            for _slot, entry in sorted(parsed.items()):
                if isinstance(entry, dict):
                    add(attachment_pk, _url_safe_text(entry.get('plaintext_hash')),
                        _METADATA_HASH_BASIS)
    return hashes


def _hash_named_index(media_index):
    """{(container, account, hash): [staged file, ...]} for att. and prev. files, att.
    first, so a lookup by a recorded hash stays inside one container and account."""
    index = {}
    for (container, persisted), media_file in media_index.items():
        match = _HASH_NAMED_FILE.match(persisted.rsplit('/', 1)[-1])
        account = _media_bank_account(persisted)
        if not match or account is None:
            continue
        index.setdefault((container, account, match.group(2)), []).append(
            (match.group(1) != 'att', persisted, media_file))
    return {key: [media_file for _order, _path, media_file in sorted(files)]
            for key, files in index.items()}


def _media_by_hash(hashes, container, account, hash_index):
    """The first att., else prev., file named by one of an attachment's recorded hashes."""
    if container is None or account is None:
        return None
    found = []
    for value, _basis in hashes:
        for media_file in hash_index.get((container, account, value), []):
            if media_file not in found:
                found.append(media_file)
    found.sort(key=lambda path: not os.path.basename(path).startswith('att.'))
    return found[0] if found else None


def _store_people(cursor):
    """(account user id, {client contact pk: Facebook user id}, {thread pk: {user ids}}).

    client_messages.sender_contact_pk and client_participants.contact_pk are foreign keys
    to client_contacts (pk), a key local to the file. fb_transport_contacts maps that key
    to the Facebook user id; a key mapping to more than one id is left out.
    """
    uid_rows = _q(cursor, 'SELECT facebook_user_id FROM _user_info')
    fb_uid = str(uid_rows[0][0]) if len(uid_rows) == 1 and uid_rows[0][0] is not None else ''
    server_id = {}
    for client_pk, server_pk in _q(
            cursor, 'SELECT client_contact_pk, server_contact_id FROM fb_transport_contacts'):
        server_id.setdefault(client_pk, set()).add(server_pk)
    server_id = {k: str(next(iter(v))) for k, v in server_id.items() if len(v) == 1}
    participants = {}
    for thread_pk, contact_pk in _q(
            cursor, 'SELECT thread_pk, contact_pk FROM client_participants'):
        if contact_pk in server_id:
            participants.setdefault(thread_pk, set()).add(server_id[contact_pk])
    return fb_uid, server_id, participants


def _store_keys(cursor):
    """{attachment pk: [(content token, persisted path), ...]} in stored order."""
    store_keys = {}
    for attachment_pk, token, persisted in _q(cursor, '''
            SELECT attachment_pk, content_token, persisted_path
            FROM client_attachment_store_keys
            WHERE persisted_path IS NOT NULL AND persisted_path <> ''
            ORDER BY rowid'''):
        store_keys.setdefault(attachment_pk, []).append((token, persisted))
    return store_keys


def _sha256_url_safe(file_path):
    """URL-safe base64 SHA-256 without padding of a file's bytes, and its size."""
    digest = hashlib.sha256()
    size = 0
    with open(file_path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            digest.update(chunk)
            size += len(chunk)
    return base64.urlsafe_b64encode(digest.digest()).decode('ascii').rstrip('='), size


def _ms_to_utc(value):
    """A positive millisecond Unix time as an aware UTC datetime, else ''."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(value / 1000, tz=datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _merge_across_copies(data_list, volatile=()):
    """Report a record held in both mailbox copies once.

    A row merges only into a row read from a different file, and each kept row takes at
    most one row from each other file, so two identical rows read from one file are both
    kept. volatile holds groups of column indexes left out of the comparison. A group is
    filled as a whole from the merged row when that row has more of the group's values,
    so values that belong together (a media file and its path) always come from one
    copy. Source File, last, lists every file.
    """
    groups = [tuple(group) for group in volatile]
    skip = {index for group in groups for index in group}

    def filled(row, group):
        # The group's first column decides a tie, so a copy whose media file was found
        # wins over a copy that holds only a path to a file that is not there.
        return (sum(row[index] not in ('', None) for index in group),
                row[group[0]] not in ('', None))

    kept = []
    by_key = {}
    for row in without_snapshot_repeats(data_list):
        source = row[-1]
        key = (tuple(_namespace(source)), _accounts(source),
               tuple(v for i, v in enumerate(row[:-1]) if i not in skip))
        target = None
        for candidate in by_key.get(key, []):
            if source not in candidate['sources']:
                target = candidate
                break
        if target is None:
            entry = {'row': list(row), 'sources': [source]}
            kept.append(entry)
            by_key.setdefault(key, []).append(entry)
            continue
        target['sources'].append(source)
        for group in groups:
            if filled(row, group) > filled(target['row'], group):
                for index in group:
                    target['row'][index] = row[index]
    for entry in kept:
        entry['row'][-1] = '; '.join(entry['sources'])
    return [tuple(entry['row']) for entry in kept]


@artifact_processor
def get_fb_msys_client_chats(context):
    files_found = unique_files(context, keep_differing_views=True)
    media_index = _media_bank_index(files_found)
    hash_index = _hash_named_index(media_index)
    data_list = []
    sources = []
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.basename(file_found).startswith('msys_database_'):
            continue
        rel = Context.get_relative_path(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        cursor = db.cursor()
        if not _q(cursor, "SELECT 1 FROM sqlite_master WHERE type='table' AND name='client_messages'"):
            db.close()
            continue
        sources.append(file_found)
        container = _container_key(rel)
        account = _store_account(file_found)

        fb_uid, server_id, participants = _store_people(cursor)
        contact_names = {}
        for contact_id, name in _q(cursor, 'SELECT id, name FROM contacts'):
            if name:
                contact_names.setdefault(str(contact_id), name)
        store_keys = _store_keys(cursor)
        attachment_hashes = _attachment_hashes(cursor)

        message_columns = {row[1] for row in _q(cursor, 'PRAGMA table_info(client_messages)')}
        optional = {name: f'client_messages.{name}' if name in message_columns else 'NULL'
                    for name in ('authoritative_ts_ms', 'local_send_ts_ms')}
        query = f'''
            SELECT
                client_messages.display_ts_ms,
                {optional['authoritative_ts_ms']},
                {optional['local_send_ts_ms']},
                client_messages.sender_contact_pk,
                client_contacts.displayed_name,
                client_messages.text,
                client_messages.reply_message_text,
                client_messages.thread_pk,
                client_threads.thread_name,
                client_threads.default_thread_name,
                client_attachments.pk,
                client_attachments.attachment_type,
                client_attachments.mime_type,
                client_attachments.filesize,
                client_attachments.content_token,
                client_attachments.preview_content_token
            FROM client_messages
            LEFT JOIN client_contacts ON client_contacts.pk = client_messages.sender_contact_pk
            LEFT JOIN client_threads ON client_threads.pk = client_messages.thread_pk
            LEFT JOIN client_attachments ON client_attachments.message_pk = client_messages.pk
            ORDER BY client_messages.display_ts_ms, client_messages.pk,
                client_attachments.attachment_index, client_attachments.pk
        '''
        try:
            rows = cursor.execute(query).fetchall()
        except sqlite3.Error as error:
            logfunc(f'Facebook Messenger client_messages: could not read {rel}: {error}')
            rows = []
        for row in rows:
            (display_ts, authoritative_ts, local_send_ts, sender_pk, sender_name, text, reply_text, thread_pk, thread_name,
             default_thread_name, attachment_pk, attachment_type, mime_type, filesize,
             content_token, preview_token) = row
            sender_id = server_id.get(sender_pk, '')
            if fb_uid and sender_id:
                direction = 'Outgoing' if sender_id == fb_uid else 'Incoming'
            else:
                direction = ''
            persisted = ''
            candidates = store_keys.get(attachment_pk, []) if attachment_pk is not None else []
            for wanted in (content_token, preview_token):
                persisted = next((p for t, p in candidates if wanted and t == wanted), '')
                if persisted:
                    break
            if not persisted and candidates:
                persisted = candidates[0][1]
            media_file = _media_by_store_key(container, persisted, media_index)
            if media_file is None and not candidates and attachment_pk is not None:
                # No store key: a media bank file named after a hash the store records
                # for this attachment, in the same container and account folder.
                # Attachment Persisted Path is the store key's, so it stays blank.
                media_file = _media_by_hash(
                    attachment_hashes.get(attachment_pk, []), container, account, hash_index)
            media_ref = ''
            if media_file:
                media_ref = check_in_media(media_file, os.path.basename(media_file)) or ''
            data_list.append((
                _ms_to_utc(authoritative_ts) or _ms_to_utc(display_ts),
                _ms_to_utc(local_send_ts),
                direction,
                contact_names.get(sender_id, '') or sender_name or '',
                ', '.join(sorted(participants.get(thread_pk, ()))),
                text or '',
                media_ref,
                reply_text or '',
                thread_name or default_thread_name or '',
                sender_id,
                mime_type or '',
                '' if attachment_type is None else attachment_type,
                '' if filesize is None else filesize,
                persisted,
                rel,
            ))
        db.close()

    data_headers = (
        ('Message Timestamp', 'datetime'),
        ('Local Send Timestamp', 'datetime'),
        'Direction',
        'Sender',
        'Thread Participant IDs',
        'Message',
        ('Attachment', 'media'),
        'Reply To Text',
        'Thread Name',
        'Sender ID',
        'Attachment MIME Type',
        'Attachment Type (as stored)',
        ('Attachment Size', 'number'),
        'Attachment Persisted Path',
        'Conversation Key', 'Account ID', 'App',
        'Android User',
    )
    # Local Send Timestamp (1), Attachment (6) and Attachment Persisted Path (13) can be
    # recorded in one mailbox copy and not the other, so they do not decide a merge. The
    # media file and its path are one group, so both always come from the same copy.
    return data_headers, _with_conversation_key(_app_and_user(
        _merge_across_copies(data_list, volatile=((1,), (6, 13))), account=True), 4, account=True), '\n'.join(sources)


@artifact_processor
def facebook_messenger_media_bank(context):
    files_found = unique_files(context, keep_differing_views=True)
    data_headers = (
        ('Message Timestamp', 'datetime'),
        ('Media', 'media'),
        'File Name',
        ('File Size', 'number'),
        'Name Hash Matches Content',
        'Linked By',
        'Attachment PK',
        'Attachment MIME Type',
        ('Attachment Size', 'number'),
        'Thread Participant IDs',
        'Sender ID',
        'Account ID',
        'App',
        'Android User',
    )
    media_index = _media_bank_index(
        file_found for file_found in files_found if os.path.isfile(str(file_found)))
    if not media_index:
        return data_headers, [], ''

    # The stores a media bank file can be linked from: those in the same app container.
    stores = {}
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.basename(file_found).startswith('msys_database_'):
            continue
        container = _container_key(Context.get_relative_path(file_found))
        if container is None:
            continue
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        cursor = db.cursor()
        if not _q(cursor, "SELECT 1 FROM sqlite_master WHERE type='table' AND name='client_attachments'"):
            db.close()
            continue
        _fb_uid, server_id, participants = _store_people(cursor)
        message_columns = {row[1] for row in _q(cursor, 'PRAGMA table_info(client_messages)')}
        authoritative = ('client_messages.authoritative_ts_ms'
                         if 'authoritative_ts_ms' in message_columns else 'NULL')
        attachments = {}
        try:
            attachment_rows = cursor.execute(f'''
                SELECT client_attachments.pk, client_attachments.mime_type,
                    client_attachments.filesize, {authoritative},
                    client_messages.display_ts_ms, client_messages.thread_pk,
                    client_messages.sender_contact_pk
                FROM client_attachments
                LEFT JOIN client_messages ON client_messages.pk = client_attachments.message_pk
                ORDER BY client_attachments.pk''').fetchall()
        except sqlite3.Error as error:
            logfunc(f'Facebook Messenger media bank: could not read the attachments of '
                    f'{Context.get_relative_path(file_found)}: {error}')
            attachment_rows = []
        for attachment_pk, mime_type, filesize, authoritative_ts, display_ts, thread_pk, sender_pk in attachment_rows:
            attachments[attachment_pk] = (
                _ms_to_utc(authoritative_ts) or _ms_to_utc(display_ts),
                mime_type or '',
                '' if filesize is None else filesize,
                ', '.join(sorted(participants.get(thread_pk, ()))),
                server_id.get(sender_pk, ''),
            )
        # Reverse maps, built once per store, so each file is a lookup rather than a scan.
        by_path = {}
        for attachment_pk, keys in _store_keys(cursor).items():
            for _token, persisted in keys:
                if attachment_pk not in by_path.setdefault(persisted, []):
                    by_path[persisted].append(attachment_pk)
        by_hash = {}
        for attachment_pk, values in _attachment_hashes(cursor).items():
            for value, basis in values:
                by_hash.setdefault(value, []).append((attachment_pk, basis))
        db.close()
        stores.setdefault(container, []).append({
            'file': file_found,
            'account': _store_account(file_found),
            'attachments': attachments,
            'by_path': by_path,
            'by_hash': by_hash,
        })

    data_list = []
    used = []
    for (container, persisted), media_file in sorted(media_index.items(), key=lambda item: item[1]):
        file_name = persisted.rsplit('/', 1)[-1]
        account = _media_bank_account(persisted) or ''
        match = _HASH_NAMED_FILE.match(file_name)
        source = Context.get_relative_path(media_file)
        matches = ''
        try:
            content_hash, file_size = _sha256_url_safe(media_file)
        except OSError as error:
            # One unreadable file is logged and listed without a size or hash check.
            logfunc(f'Facebook Messenger media bank: could not read {source}: {error.strerror}')
            content_hash, file_size = None, ''
        if match and content_hash is not None:
            matches = 'Yes' if content_hash == match.group(2) else 'No'
        media_ref = check_in_media(media_file, file_name) or ''

        links = []
        sibling = _sibling_container(container)
        # A store of the other app links this file by its store key only when that app's
        # own container holds no file at the recorded path.
        sibling_stores = (stores.get(sibling, [])
                          if sibling is not None and (sibling, persisted) not in media_index else [])
        for store in stores.get(container, []):
            linked = {}
            # A store key records the whole path, account folder included.
            for attachment_pk in store['by_path'].get(persisted, []):
                linked.setdefault(attachment_pk, []).append(_STORE_KEY_BASIS)
            # A hash names no folder, so it links only within the store's own account.
            if match and store['account'] is not None and store['account'] == account:
                for attachment_pk, basis in store['by_hash'].get(match.group(2), []):
                    if basis not in linked.setdefault(attachment_pk, []):
                        linked[attachment_pk].append(basis)
            for attachment_pk, basis in linked.items():
                links.append((store, attachment_pk, '; '.join(basis)))
        for store in sibling_stores:
            for attachment_pk in store['by_path'].get(persisted, []):
                links.append((store, attachment_pk, _SIBLING_STORE_KEY_BASIS))

        if not links:
            data_list.append(('', media_ref, file_name, file_size, matches, '', '', '', '', '',
                              '', account, source))
            continue
        linked_rows = []
        for store, attachment_pk, basis in links:
            if store['file'] not in used:
                used.append(store['file'])
            timestamp, mime_type, size, thread, sender = store['attachments'].get(
                attachment_pk, ('', '', '', '', ''))
            # Attachment PK is local to its store; Linked By says when that store is the other
            # app's. A second storage copy of one store repeats its links, which are listed once.
            row = (timestamp, media_ref, file_name, file_size, matches, basis,
                   attachment_pk, mime_type, size, thread, sender, account, source)
            if row not in linked_rows:
                linked_rows.append(row)
        data_list.extend(linked_rows)

    return data_headers, _app_and_user(data_list), '\n'.join(
        [media_file for media_file in sorted(media_index.values())] + used)


def _thread_members(cursor, account):
    """{thread_key: text} naming each thread's members in participants other than the account: contact name,
    else nickname, with the member id; sorted and deduplicated, so every copy of a store gives the same text."""
    members = {}
    for thread_key, contact_id, nickname, name in _q(cursor, '''
            SELECT participants.thread_key, participants.contact_id, participants.nickname, contacts.name
            FROM participants LEFT JOIN contacts ON contacts.id = participants.contact_id'''):
        # a row with no member id names nobody
        if contact_id is not None and str(contact_id) != account:
            label = name or nickname
            members.setdefault(thread_key, set()).add(f'{label} ({contact_id})' if label else str(contact_id))
    return {key: ', '.join(sorted(names)) for key, names in members.items()}


@artifact_processor
def get_fb_msys_calls(context):
    files_found = unique_files(context, keep_differing_views=True)
    seeker = context.get_seeker()
    data_list = []
    sources = []
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.basename(file_found).startswith('msys_database_'):
            continue
        rel = _src(file_found, seeker)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        sources.append(file_found)
        cursor = db.cursor()
        rows = _q(cursor, '''
        SELECT
            datetime(call_log.call_timestamp_ms/1000,'unixepoch'),
            strftime('%H:%M:%S',call_log.call_duration, 'unixepoch'),
            contacts.name,
            CASE call_log.call_direction WHEN 1 THEN "Outgoing" WHEN 2 THEN "Incoming" END,
            CASE call_log.call_media_type WHEN 2 THEN "Yes" ELSE "" END,
            call_log.has_been_seen,
            call_log.thread_key
        FROM call_log
        LEFT JOIN contacts ON contacts.id = call_log.thread_key
        ''')
        members = _thread_members(cursor, _store_account(file_found))
        for row in rows:
            data_list.append((_str_to_utc(row[0]), row[1], row[2], members.get(row[6], ''), row[3], row[4], row[5],
                              row[6], rel))
        db.close()

    data_headers = (('Call Timestamp', 'datetime'), 'Call Duration', 'Party Name',
                    'Thread Participants', 'Call Direction',
                    'Video Call', 'Has Been Seen (as stored)', 'Thread Key', 'Account ID', 'App', 'Android User')
    return data_headers, _app_and_user(_merge_by_source(data_list), account=True), '\n'.join(sources)


def _merge_recording_differences(data_list, differing):
    """Report a record held in more than one file once, keeping what the copies disagree on.

    data_list holds (row, raw values) pairs; a row's Source File is last. differing maps a
    column index to the stored column name it shows. Those columns are left out of the
    comparison. A row merges only into a row read from a different file, one per file, so
    two identical rows of one file are both kept; a row whose differing values match
    exactly is chosen before one whose values differ. The merged row shows the first file's
    values; for each later file whose value in a differing column is not the same, the
    column name, that file's value as stored and the file are listed in the column added
    before Source File. Source File lists every file.
    """
    pairs = without_snapshot_repeats([(raw, *row) for row, raw in data_list])
    kept = []
    by_key = {}
    for raw, *row in pairs:
        source = row[-1]
        key = (tuple(_namespace(source)),
               tuple(v for i, v in enumerate(row[:-1]) if i not in differing))
        free = [c for c in by_key.get(key, []) if source not in c['sources']]
        # A copy whose differing columns match exactly is taken before one that differs,
        # so a record is not paired with another record of the same file.
        target = next((c for c in free
                       if all(raw[i] == c['raw'][i] for i in differing)), None)
        if target is None:
            target = free[0] if free else None
        if target is None:
            entry = {'row': row, 'raw': raw, 'sources': [source], 'notes': []}
            kept.append(entry)
            by_key.setdefault(key, []).append(entry)
            continue
        target['sources'].append(source)
        changed = [f'{name} {"NULL" if raw[index] is None else raw[index]}'
                   for index, name in differing.items() if raw[index] != target['raw'][index]]
        if changed:
            target['notes'].append(f"{', '.join(changed)} in {source}")
    return [tuple(entry['row'][:-1]) + ('; '.join(entry['notes']), '; '.join(entry['sources']))
            for entry in kept]


@artifact_processor
def get_fb_reverb_deleted_messages(context):
    # A storage view that reads differently from the preferred copy is read too, and a
    # record both hold is merged below.
    files_found = unique_files(context, keep_differing_views=True)
    data_list = []
    sources = []
    query = '''
        SELECT deletion_timestamp_ms, message_timestamp_ms, thread_id, offline_threading_id,
            deletion_offline_threading_id, {toplevel}, {supplemental}, is_local_only_message,
            length(deleted_message_payload), {deletion_payload}
        FROM local_message_persistence_store_deleted_messages
        ORDER BY deletion_timestamp_ms, pk
    '''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.basename(file_found).startswith('reverb_db_'):
            continue
        rel = Context.get_relative_path(file_found)
        account = os.path.basename(file_found)[len('reverb_db_'):]
        account = account[:-3] if account.endswith('.db') else account
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        cursor = db.cursor()
        columns = {row[1] for row in _q(
            cursor, 'PRAGMA table_info(local_message_persistence_store_deleted_messages)')}
        if not columns:
            db.close()
            continue
        sources.append(file_found)
        optional = {
            'toplevel': 'toplevel_offline_threading_id',
            'supplemental': 'supplemental_key',
            'deletion_payload': 'deletion_message_payload',
        }
        filled_query = query.format(**{
            key: (f'length({column})' if key == 'deletion_payload' else column)
            if column in columns else 'NULL'
            for key, column in optional.items()})
        try:
            rows = cursor.execute(filled_query).fetchall()
        except sqlite3.Error as error:
            logfunc(f'Facebook Messenger reverb_db deleted messages: could not read {rel}: {error}')
            rows = []
        for (deletion_ts, message_ts, thread_id, offline_id, deletion_offline_id, toplevel_id,
             supplemental_key, local_only, payload_size, deletion_payload_size) in rows:
            data_list.append(((
                _ms_to_utc(deletion_ts),
                _ms_to_utc(message_ts),
                account,
                '' if thread_id is None else str(thread_id),
                '' if offline_id is None else str(offline_id),
                '' if deletion_offline_id is None else str(deletion_offline_id),
                '' if toplevel_id is None else str(toplevel_id),
                '' if supplemental_key is None else str(supplemental_key),
                '' if local_only is None else local_only,
                '' if payload_size is None else payload_size,
                '' if deletion_payload_size is None else deletion_payload_size,
                rel,
            ), {0: deletion_ts, 10: deletion_payload_size}))
        db.close()

    data_headers = (
        ('Deletion Timestamp', 'datetime'),
        ('Message Timestamp', 'datetime'),
        'Account ID',
        'Thread ID',
        'Offline Threading ID',
        'Deletion Offline Threading ID',
        'Top-level Offline Threading ID',
        'Supplemental Key',
        'Local Only (as stored)',
        ('Deleted Message Payload Size', 'number'),
        ('Deletion Message Payload Size', 'number'),
        'Differing Values in Other Copies',
        'App',
        'Android User',
    )
    # The copies of one record were seen to differ in deletion_timestamp_ms and in the
    # length of deletion_message_payload, so those two do not decide a merge, and each
    # copy's own value stays in the row.
    return data_headers, _app_and_user(_merge_recording_differences(data_list, {
        0: 'deletion_timestamp_ms',
        10: 'deletion_message_payload length',
    })), '\n'.join(sources)


@artifact_processor
def get_fb_msys_contacts(context):
    files_found = unique_files(context, keep_differing_views=True)
    seeker = context.get_seeker()
    data_list = []
    sources = []
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.basename(file_found).startswith('msys_database_'):
            continue
        rel = _src(file_found, seeker)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        sources.append(file_found)
        cursor = db.cursor()
        rows = _q(cursor, '''
        SELECT
            id, name, normalized_name_for_search, username, profile_picture_large_url,
            email_address, phone_number,
            CASE is_messenger_user WHEN 0 THEN "" WHEN 1 THEN "Yes" END,
            friendship_status,
            substr(datetime(birthday_timestamp,'unixepoch'),6,5),
            birthday_timestamp
        FROM contacts
        ''')
        for row in rows:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8],
                              row[9], row[10], rel))
        db.close()

    data_list = [(row[9], row[10], *row[:9], row[-1]) for row in data_list]
    data_headers = ('Birthdate (MM-DD)', 'Birthday Timestamp (as stored)',
                    'Facebook ID', 'Name', 'Normalized Name', 'User Name', 'Profile Pic URL',
                    'Email Address', 'Phone Number', 'Is Messenger User',
                    'Friendship Status (as stored)', 'Account ID', 'App', 'Android User')
    # index 6 is Profile Pic URL, a per-app signed CDN link
    return data_headers, _app_and_user(_merge_by_source(data_list, volatile=(6,)), account=True), '\n'.join(sources)


_REACTION_TS_COLUMNS = ('reaction_timestamp', 'reaction_timestamp_ms',
                        'reaction_creation_timestamp_ms', 'reaction_creation_time_ms')


def _reaction_ts_expr(cursor):
    """Pick the reaction-timestamp spelling this database carries.

    Four spellings have been reported across threads_db2 generations
    (community report, PR #638). Only reaction_timestamp has been seen in a
    database here, and it held Unix seconds: the three on hickman_a13 are 31 to 49
    seconds after the messages they belong to. The other three name milliseconds. A
    database with none of the four reports the reaction with no time.
    """
    try:
        cols = {row[1] for row in cursor.execute('PRAGMA table_info(message_reactions)')}
    except sqlite3.Error:
        cols = set()
    for name in _REACTION_TS_COLUMNS:
        if name in cols:
            divisor = '/1000' if name.endswith('_ms') else ''
            return f"datetime(message_reactions.{name}{divisor},'unixepoch')"
    return 'NULL'


def _threads_stores(context):
    """[(path, account id)] of every threads_db2 found, with the id its threads_db2-uid file holds."""
    accounts = {}
    paths = []
    beside = {}
    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        base = os.path.basename(file_found)
        if base.endswith('threads_db2'):
            paths.append(file_found)
        elif base.endswith('threads_db2-uid'):
            try:
                with open(file_found, 'r', encoding='utf-8', errors='replace') as handle:
                    uid = handle.read().strip()
            except OSError:
                continue
            if uid:
                beside[file_found] = uid
                accounts.setdefault(canonical_path(_src(file_found, None))[0], uid)

    def account(path):
        # The file beside the database answers first. One left out because it reads the same
        # as another storage copy or the live file is answered for by that one.
        if f'{path}-uid' in beside:
            return beside[f'{path}-uid']
        relative = _src(path, None)
        keys = (canonical_path(relative)[0], snapshot_key(relative))
        return next((accounts[f'{key}-uid'] for key in keys if f'{key}-uid' in accounts), '')

    return [(path, account(path)) for path in paths]


def _direction(account, sender_id):
    if not account or sender_id in (None, ''):
        return ''
    return 'Outgoing' if str(sender_id) == account else 'Incoming'


@artifact_processor
def get_fb_threads_chats(context):
    file_rows = []
    primary = '''
        SELECT
            CASE messages.timestamp_ms WHEN 0 THEN ''
                ELSE datetime(messages.timestamp_ms/1000,'unixepoch') END,
            json_extract(messages.sender, '$.name'),
            substr(json_extract(messages.sender, '$.user_key'),10),
            messages.thread_key,
            messages.text,
            messages.snippet,
            json_extract(messages.attachments, '$[0].filename'),
            json_extract(messages.shares, '$[0].name'),
            json_extract(messages.shares, '$[0].description'),
            json_extract(messages.shares, '$[0].href'),
            {sticker},
            message_reactions.reaction,
            {reaction_ts},
            messages.msg_id
        FROM messages, threads
        LEFT JOIN message_reactions ON message_reactions.msg_id = messages.msg_id
        WHERE messages.thread_key=threads.thread_key
            AND generic_admin_message_extensible_data IS NULL AND msg_type != -1
        ORDER BY messages.thread_key, messages.timestamp_ms
        '''
    fallback = '''
        SELECT
            CASE messages.timestamp_ms WHEN 0 THEN ''
                ELSE datetime(messages.timestamp_ms/1000,'unixepoch') END,
            json_extract(messages.sender, '$.name'),
            substr(json_extract(messages.sender, '$.user_key'),10),
            messages.thread_key,
            messages.text,
            json_extract(messages.attachments, '$[0].filename'),
            json_extract(messages.shares, '$[0].name'),
            json_extract(messages.shares, '$[0].description'),
            json_extract(messages.shares, '$[0].href'),
            {sticker},
            message_reactions.reaction,
            {reaction_ts},
            messages.msg_id
        FROM messages, threads
        LEFT JOIN message_reactions ON message_reactions.msg_id = messages.msg_id
        WHERE messages.thread_key=threads.thread_key
            AND generic_admin_message_extensible_data IS NULL AND msg_type != -1
        ORDER BY messages.thread_key, messages.timestamp_ms
        '''
    for file_found, account in _threads_stores(context):
        rel = _src(file_found, None)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        data_list = []
        file_rows.append((file_found, data_list))
        cursor = db.cursor()
        reaction_ts = _reaction_ts_expr(cursor)
        columns = {row[1] for row in _q(cursor, 'PRAGMA table_info(messages)')}
        sticker = 'messages.sticker_id' if 'sticker_id' in columns else 'NULL'
        try:
            cursor.execute(primary.format(reaction_ts=reaction_ts, sticker=sticker))
            rows, has_snippet = cursor.fetchall(), True
        except sqlite3.Error:
            rows, has_snippet = _q(cursor, fallback.format(reaction_ts=reaction_ts, sticker=sticker)), False
        for row in rows:
            if not has_snippet:
                row = (*row[:5], '', *row[5:])
            data_list.append((_str_to_utc(row[0]), _str_to_utc(row[12]), _direction(account, row[2]),
                              row[1], row[3], row[4], row[2], *row[5:12], row[13], rel))
        db.close()

    data_list = _with_conversation_key(_app_and_user(without_snapshot_repeats(
        union_view_rows(context, file_rows, ignore=(15,)))), 4)
    data_headers = (('Timestamp', 'datetime'), ('Message Reaction Timestamp', 'datetime'), 'Direction',
                    'Sender Name', 'Thread Key', 'Message', 'Sender ID', 'Snippet', 'Attachment Name',
                    'Share Name', 'Share Description', 'Share Link', 'Sticker ID', 'Message Reaction', 'Message ID',
                    'Conversation Key', 'App', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def get_fb_threads_calls(context):
    file_rows = []
    for file_found, _account in _threads_stores(context):
        rel = _src(file_found, None)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        data_list = []
        file_rows.append((file_found, data_list))
        cursor = db.cursor()
        rows = _q(cursor, '''
        SELECT
            datetime(messages.timestamp_ms/1000,'unixepoch'),
            datetime((messages.timestamp_ms/1000)-(CASE WHEN json_valid(messages.generic_admin_message_extensible_data) THEN json_extract(messages.generic_admin_message_extensible_data, '$.call_duration') END),'unixepoch'),
            messages.timestamp_ms,
            messages.msg_id,
            messages.thread_key,
            CASE WHEN json_valid(messages.sender) THEN json_extract(messages.sender, '$.name') END,
            substr(CASE WHEN json_valid(messages.sender) THEN json_extract(messages.sender, '$.user_key') END,10),
            CASE WHEN json_valid(messages.generic_admin_message_extensible_data) THEN json_extract(messages.generic_admin_message_extensible_data, '$.caller_id') END,
            CASE WHEN json_valid(messages.generic_admin_message_extensible_data) THEN json_extract(messages.generic_admin_message_extensible_data, '$.call_duration') END,
            strftime('%H:%M:%S',CASE WHEN json_valid(messages.generic_admin_message_extensible_data) THEN json_extract(messages.generic_admin_message_extensible_data, '$.call_duration') END, 'unixepoch'),
            CASE WHEN json_valid(messages.generic_admin_message_extensible_data) THEN json_extract(messages.generic_admin_message_extensible_data, '$.video') END,
            messages.generic_admin_message_extensible_data,
            messages.sender,
            CASE WHEN json_valid(messages.generic_admin_message_extensible_data) THEN json_extract(messages.generic_admin_message_extensible_data, '$.event') END,
            CASE WHEN json_valid(messages.generic_admin_message_extensible_data) THEN json_extract(messages.generic_admin_message_extensible_data, '$.callee_id') END,
            json_valid(messages.generic_admin_message_extensible_data),
            CASE WHEN messages.sender IS NOT NULL AND NOT json_valid(messages.sender) THEN 1 ELSE 0 END
        FROM messages, threads
        WHERE messages.thread_key=threads.thread_key AND generic_admin_message_extensible_data NOT NULL
        ORDER BY messages.thread_key
        ''')
        invalid_metadata = sum(not row[15] for row in rows)
        invalid_sender = sum(row[16] for row in rows)
        if invalid_metadata or invalid_sender:
            logfunc(f'Messenger admin metadata: preserved {invalid_metadata} rows with invalid '
                    f'metadata JSON and {invalid_sender} rows with invalid sender JSON in {rel}')
        names = {str(user_key)[9:]: name for user_key, name in _q(
            cursor, "SELECT user_key, name FROM thread_users WHERE user_key LIKE 'FACEBOOK:%'")}
        for row in rows:
            caller, event, callee = row[7], row[13], row[14]
            data_list.append((
                _str_to_utc(row[0]), _str_to_utc(row[1]), event, row[5], row[6],
                names.get(str(caller)) or '', caller, names.get(str(callee)) or '', callee, row[9], row[8], row[10],
                row[3], row[4], row[2], row[11], row[12], rel))
        db.close()

    data_list = _app_and_user(without_snapshot_repeats(
        union_view_rows(context, file_rows, ignore=(17,))))
    data_headers = (('Message Timestamp', 'datetime'), ('Derived Timestamp', 'datetime'),
                    'Event (as stored)', 'Sender Name', 'Sender ID', 'Metadata Caller Name',
                    'Metadata Caller ID', 'Metadata Callee Name', 'Metadata Callee ID', 'Duration HH:MM:SS', 'Call Duration (as stored)',
                    'Video (as stored)', 'Message ID', 'Thread Key',
                    'Message Timestamp MS (as stored)', 'Admin Metadata (as stored)',
                    'Sender JSON (as stored)', 'App', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def get_fb_threads_contacts(context):
    file_rows = []
    for file_found, _account in _threads_stores(context):
        rel = _src(file_found, None)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        data_list = []
        file_rows.append((file_found, data_list))
        cursor = db.cursor()
        rows = _q(cursor, null_absent_columns(file_found, '''
        SELECT
            substr(user_key,10), first_name, last_name, username,
            json_extract(profile_pic_square, '$[0].url'),
            is_messenger_user,
            CASE is_friend WHEN 0 THEN 'No' WHEN 1 THEN 'Yes' END,
            friendship_status, contact_relationship_status
        FROM thread_users
        '''))
        for row in rows:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8],
                              rel))
        db.close()

    data_list = _app_and_user(without_snapshot_repeats(
        union_view_rows(context, file_rows, ignore=(9,))))
    data_headers = ('User ID', 'First Name', 'Last Name', 'Username', 'Profile Pic URL',
                    'Is Messenger User (as stored)', 'Is Friend', 'Friendship Status',
                    'Contact Relationship Status', 'App', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)
