__artifacts_v2__ = {
    "simplex_messages": {
        "name": "SimpleX Chat - Messages",
        "description": "Parses the chat items held in the SimpleX Chat Android encrypted database, with the "
                       "direction, the chat and the item text. Record Origin marks the messages read from "
                       "the app's own backup of that database that the live database does not hold.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude, @G33KF",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per chat item. On the two images in sample_data the database is encrypted "
                 "with SQLCipher. It is read only when the extraction also carries the key: the "
                 "passphrase is taken from the SimpleX entry of a Secrets/secrets.json carried by the "
                 "extraction, and without that file nothing is reported. A passphrase that "
                 "authenticates no page is refused, and with several Android users the key of the "
                 "database's own user is tried first, the others only when it does not open the "
                 "database. The two images each hold one files_chat.db, of Android user 0, and one "
                 "SimpleX entry, also of user 0, whose key opens it. Opening a database with another "
                 "Android user's key and refusing a wrong key were checked only on constructed inputs "
                 "made from the two images. Decryption uses the SQLCipher 4 defaults, a 4096 byte page "
                 "with 256,000 PBKDF2 iterations and HMAC-SHA512, and the reader verifies the HMAC of "
                 "every page: all 531 pages verified on anne_a15 and all 421 on kevin_pocox7_a15. A "
                 "database where only some pages verify is still read, and the log says how many did "
                 "not. This path was not exercised. Direction comes from the item_sent column, which "
                 "the app writes from the item's message direction (simplex-chat, Store/Messages.hs, "
                 "createNewChatItem_, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Messages.hs#L538-L561; "
                 "that commit is one version of the app's source and the version that wrote the "
                 "samples is not recorded here). A value of 1 is shown as Sent and 0 as Received, the "
                 "meanings the schema comment on that column gives at the same commit, where it is "
                 "declared NOT NULL "
                 "(https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/SQLite/Migrations/chat_schema.sql#L407-L408). "
                 "Every row of the two images held 1 or 0; an empty value would leave Direction and "
                 "Sender blank. Timestamp is item_ts, which the next line of that schema describes as "
                 "the broker timestamp of the creating message for a received item and created_at for "
                 "a sent one. The app's database library writes a UTC time as text with no zone "
                 "(sqlcipher-simple, utcTimeToBuilder, "
                 "https://github.com/simplex-chat/sqlcipher-simple/blob/a46bd361a19376c5211f1058908fc0ae6bf42446/Database/SQLite/Simple/Time/Implementation.hs#L142-L147), "
                 "so the stored times are read as UTC. On the two images they carry no fraction or one "
                 "of seven to nine digits, which is trimmed to microseconds. Deleted and Edited are "
                 "the flags the row carries, so a message flagged as deleted is still reported and "
                 "marked. Disappearing TTL and Disappears At are the timed_ttl and timed_delete_at "
                 "columns (Store/Messages.hs, ciTimedRow, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Messages.hs#L595-L597): "
                 "the lifetime in seconds under the setting the app names Disappearing messages "
                 "(https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Types/Preferences.hs#L63), "
                 "and the delete time, a UTC time that the app leaves empty on a received message "
                 "until it is read (Messages.hs, CITimed and contactTimedTTL, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Messages.hs#L503-L519). "
                 "A message of a direct chat stores a contact id, one of a group stores a group id and, when "
                 "received, the id of the member who sent it, and one of the user's own notes stores only a "
                 "note folder id (Store/Messages.hs, createNewChatItem_, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Messages.hs#L563-L570). "
                 "Chat is the contact's or the group's profile display name, the local display name when the "
                 "profile has none, or the stored id when no name is found. On a note row Chat is Private "
                 "notes: the database stores no name for the note folder, so this artifact writes the app's "
                 "English label for it "
                 "(https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/apps/multiplatform/common/src/commonMain/resources/MR/base/strings.xml#L77). "
                 "Sender on a received group message is the display name of the member the row names, blank "
                 "when the row holds no member id or no member record has that id. The "
                 "show_group_as_sender column is not read. Conversation Key joins the Android user, the kind of chat, its id and its "
                 "name, so two chats with one name, or one contact in two Android users' stores, stay apart "
                 "in the conversation view. Neither image has either case; both were checked only in the "
                 "unit test. A chat renamed after the backup was written has another key on the backup's "
                 "rows. "
                 "Group ID was empty on every row of anne_a15 and kevin_pocox7_a15, so group names and group "
                 "senders were checked only in the unit test, and User Mention was uniformly zero. Disappearing TTL and "
                 "Disappears At were empty on every live row of both. On the same images 3 and 2 rows "
                 "are notes, all shown as Sent. Item Content is the record's own "
                 "structured content, as stored. On the two images every row with no text was an "
                 "image, file or video message (7 and 8 rows), and Item Content is what identifies it. "
                 "Field mapping was done against two private samples provided by Mattia; no sample "
                 "data is recorded for them. Record Origin. Live rows come from files_chat.db. App "
                 "backup rows come from files_chat.db.bak, a whole encrypted copy of the database that "
                 "the app writes beside it. They are a normal read of that copy, not data rebuilt from "
                 "free space or a log. At the commits cited, three places in the app's source write "
                 "the copy: before it runs schema migrations on an existing database, an upgrade or a "
                 "downgrade (simplexmq, Agent/Store/SQLite.hs, "
                 "https://github.com/simplex-chat/simplexmq/blob/85a7fbf5381e71e605757e399791db9d58b71a1d/src/Simplex/Messaging/Agent/Store/SQLite.hs#L84, "
                 "run from "
                 "https://github.com/simplex-chat/simplexmq/blob/85a7fbf5381e71e605757e399791db9d58b71a1d/src/Simplex/Messaging/Agent/Store/Migrations.hs#L69), "
                 "before it imports an archive (simplex-chat, Archive.hs, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Archive.hs#L85) "
                 "and before it re-encrypts the database under another key, which is how the "
                 "passphrase is set, changed or removed "
                 "(https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Archive.hs#L163). "
                 "Which of them wrote the copy on either image is not established. On anne_a15 the "
                 "copy lacks the live database's newest 9 schema migrations and on kevin_pocox7_a15 "
                 "the newest 1, and each holds all the others. A record is matched on its Chat Item ID "
                 "and its stored creation time together, because an imported archive can put another "
                 "database in the live one's place. A backup message with no match is reported as App "
                 "backup. One that holds text, structured content or quoted content different from its "
                 "match is reported as Earlier version beside the live row; an empty value in the "
                 "backup does not count as different. No tested image has one, so this is covered only "
                 "by the unit test. All others are not repeated, including those that differ only in "
                 "the stored item status, the update time or a reference to another table (115 on "
                 "anne_a15 and 16 on kevin_pocox7_a15). Why a record is in the backup and not in the "
                 "live database is not established. Recovery Method and Recovery Location are filled "
                 "only on the rows from the backup. Chat on those rows, and Sender on the received "
                 "ones, are the names the backup itself holds. When no live database was read beside a "
                 "backup, every row of the backup is reported. A backup is opened with the same keys "
                 "as a live database, so one made under a passphrase that secrets.json does not carry "
                 "does not open; that is logged and the live rows are still reported. A backup that "
                 "does not open, one with no live database and one beside an unrelated live database "
                 "were checked only on constructed inputs made from the two images. A column an older "
                 "database lacks is reported empty. This was exercised only on a constructed input, "
                 "the anne_a15 backup read with no live database, and in the unit test. On "
                 "kevin_pocox7_a15 the backup adds 11 messages, and they are the only rows of the two "
                 "images with Disappearing TTL and Disappears At filled. On anne_a15 it adds none. The "
                 "app also keeps files_agent.db "
                 "(https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Options/SQLite.hs#L70-L74), "
                 "with a files_agent.db.bak on both images. This artifact reads neither. By its schema "
                 "that database holds the messaging agent's servers, connections, queues, message "
                 "deliveries, encryption ratchets and file transfers (simplexmq, "
                 "https://github.com/simplex-chat/simplexmq/blob/85a7fbf5381e71e605757e399791db9d58b71a1d/src/Simplex/Messaging/Agent/Store/SQLite/Migrations/agent_schema.sql).",
        "sample_data": {
            "anne_a15": "Android 15 | 512 rows",
            "kevin_pocox7_a15": "Android 15 | 169 rows",
        },
        "paths": (
            '*/chat.simplex.app/files_chat.db',
            '*/chat.simplex.app/files_chat.db.bak',
            '*/Secrets/secrets.json',
        ),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "data_views": {
            "conversation": {
                "directionSentValue": "Sent",
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Chat",
                "directionColumn": "Direction",
                "senderColumn": "Sender",
                "textColumn": "Message",
                "timeColumn": "Timestamp",
            }
        },
        "artifact_icon": "message-circle"
    },
    "simplex_contacts": {
        "name": "SimpleX Chat - Contacts",
        "description": "Parses the contacts held in the SimpleX Chat Android encrypted database, with the "
                       "display name and the stored chat timestamp. The contacts in the app's own backup of "
                       "that database are reported only when no live database was read beside it.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude, @G33KF",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the contacts table, read from the same encrypted database as the "
                 "messages and subject to the same requirement that the extraction carries the key. "
                 "The app also keeps a row there for the account's own profile. Is User is the is_user "
                 "column, which the app sets to 1 when it creates that row (simplex-chat, "
                 "Store/Profiles.hs, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Profiles.hs#L153-L156). "
                 "It is 1 on 1 of the 4 rows on anne_a15 and 1 of the 6 on kevin_pocox7_a15, and 0 on "
                 "the others. Last Chat is the chat_ts column. The app writes it when it creates the "
                 "contact (Store/Shared.hs, createContact_, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Shared.hs#L389-L402) "
                 "and again, with the local time of saving, when it saves a sent or received chat item "
                 "that it treats as requiring attention, or any item while the contact's chat is "
                 "marked deleted (Store/Messages.hs, updateChatTsStats, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Messages.hs#L383-L390, "
                 "called from Library/Internal.hs, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Library/Internal.hs#L2111-L2149). "
                 "It is not always the time of a message: it equalled Created on 2 of the 4 and 3 of "
                 "the 6 rows. The app's database library writes a UTC time as text with no zone "
                 "(sqlcipher-simple, utcTimeToBuilder, "
                 "https://github.com/simplex-chat/sqlcipher-simple/blob/a46bd361a19376c5211f1058908fc0ae6bf42446/Database/SQLite/Simple/Time/Implementation.hs#L142-L147), "
                 "so the stored times are read as UTC. Display Name is contact_profiles.display_name, "
                 "which the schema comment describes as the contact name set by the remote user "
                 "(https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/SQLite/Migrations/chat_schema.sql#L10). "
                 "For the account's own row it is the account's name. It falls back to the contact's "
                 "local display name when the profile has none, which no row of the two images needed. "
                 "Local Alias is the local_alias column, which the app updates through "
                 "updateContactAlias (Store/Direct.hs, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Direct.hs#L574-L585). "
                 "Full Name, Local Alias, Short Description and Incognito were empty on every row of "
                 "the two images, and Favourite, Deleted, Unread Chat and Status were uniform there. "
                 "Incognito, Favourite and Deleted are the flags the record carries. Contact Link is "
                 "the contact_link value of the contact's profile, a blob shown as text when its bytes "
                 "are printable UTF-8, as every one was on the two images, and as hexadecimal when "
                 "they are not. Field mapping was done against two private samples provided by Mattia; "
                 "no sample data is recorded for them. The app's own backup, files_chat.db.bak (see "
                 "the Messages notes), holds the same contacts as the live database on both public "
                 "images in sample_data and differs only in the last chat time of two contacts on "
                 "each, so it is not reported beside a live database, and a contact only the backup "
                 "holds is not listed here. When no live database was read beside it, its contacts are "
                 "reported and Source File names it.",
        "sample_data": {
            "anne_a15": "Android 15 | 4 rows",
            "kevin_pocox7_a15": "Android 15 | 6 rows",
        },
        "paths": (
            '*/chat.simplex.app/files_chat.db',
            '*/chat.simplex.app/files_chat.db.bak',
            '*/Secrets/secrets.json',
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "users"
    },
    "simplex_files": {
        "name": "SimpleX Chat - Files",
        "description": "Parses the file transfers recorded in the SimpleX Chat Android encrypted database, "
                       "and whether the stored file is present. Record Origin marks the records read from "
                       "the app's own backup of that database that the live database does not hold.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude, @G33KF",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per file record. File Present states whether a file of that name is in a "
                 "files/app_files folder of the app in the extraction. The match is by name only and "
                 "is not limited to the Android user the database belongs to. Both images hold one "
                 "user, so that was not exercised. On anne_a15 15 of the 20 records had one, and on "
                 "kevin_pocox7_a15 all 21 did (20 files, since two records name the same one). This "
                 "artifact does not decrypt the stored files, so no media column is offered. Key "
                 "Stored is Yes when the record holds a key, as every record did, and does not show "
                 "that the stored file is encrypted. On the two images each record carries a 32 byte "
                 "key and a 24 byte nonce as raw values, and every stored file is exactly 16 bytes "
                 "larger than the size the record states, which is consistent with a Poly1305 tag on "
                 "an XSalsa20-Poly1305 box. The scheme is not established here, and only the lengths "
                 "of the key and nonce are reported. Every record used the same transfer protocol and "
                 "Group ID was empty on all of them; the records belonged to one contact on anne_a15 "
                 "and to two on kevin_pocox7_a15. The app's database library writes a UTC time as text "
                 "with no zone (sqlcipher-simple, utcTimeToBuilder, "
                 "https://github.com/simplex-chat/sqlcipher-simple/blob/a46bd361a19376c5211f1058908fc0ae6bf42446/Database/SQLite/Simple/Time/Implementation.hs#L142-L147), "
                 "so the stored times are read as UTC. Field mapping was done against two private "
                 "samples provided by Mattia; no sample data is recorded for them. Rows from the app's "
                 "own backup, files_chat.db.bak, are marked in Record Origin and chosen as the "
                 "Messages notes describe, matched on File ID and the stored creation time; a record "
                 "both databases hold is reported once, from the live one. The figures above are for "
                 "the live rows. On kevin_pocox7_a15 the backup adds 4 records, all of voice messages, "
                 "with File Present No, and on anne_a15 it adds none.",
        "sample_data": {
            "anne_a15": "Android 15 | 20 rows",
            "kevin_pocox7_a15": "Android 15 | 25 rows",
        },
        "paths": (
            '*/chat.simplex.app/files_chat.db',
            '*/chat.simplex.app/files_chat.db.bak',
            '*/chat.simplex.app/files/app_files/*',
            '*/Secrets/secrets.json',
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "file"
    },
    "simplex_message_edits": {
        "name": "SimpleX Chat - Message Edits",
        "description": "Parses the stored versions of SimpleX Chat messages whose content was changed. The "
                       "app stores the current version as well as the earlier ones. Record Origin marks the "
                       "versions read from the app's own backup of that database that the live database does "
                       "not hold.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude, @G33KF",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per stored version of a message. When a message's content changes the app "
                 "stores a version row for the original text, if none exists yet, and one for the new "
                 "text (simplex-chat, Store/Messages.hs, addInitialAndNewCIVersions, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Messages.hs#L2445-L2466). "
                 "An update received for an item the app cannot find gets one version row only "
                 "(Library/Subscriber.hs, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Library/Subscriber.hs#L1764-L1774). "
                 "A row whose text equals Current Message Text holds the current text. On anne_a15 and "
                 "kevin_pocox7_a15 that was 4 of 9 live rows each, one for each of the 4 live messages "
                 "that have version rows. Edited, in the Messages artifact, was 1 on 3 of those 4 "
                 "messages on each image. The fourth carried a live flag of 0 and no edited flag. "
                 "Version Time is the item_version_ts the app wrote with that version: the message's "
                 "own item_ts for the first version, and for each later one the local time of a sent "
                 "edit (Library/Commands.hs, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Library/Commands.hs#L598-L607) "
                 "or the broker timestamp of a received one (Library/Subscriber.hs, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Library/Subscriber.hs#L1778-L1792). "
                 "The app's database library writes a UTC time as text with no zone (sqlcipher-simple, "
                 "utcTimeToBuilder, "
                 "https://github.com/simplex-chat/sqlcipher-simple/blob/a46bd361a19376c5211f1058908fc0ae6bf42446/Database/SQLite/Simple/Time/Implementation.hs#L142-L147), "
                 "so the stored times are read as UTC. Created and Updated were identical on every row "
                 "of the two images. Version Content is the stored structured content, as stored. "
                 "Direction is the item_sent value of the message the version belongs to, 1 shown as "
                 "Sent and 0 as Received, and is blank where no chat_items row matches the version "
                 "(not seen on the two images). Field mapping was done against two private samples "
                 "provided by Mattia; no sample data is recorded for them. Rows from the app's own "
                 "backup, files_chat.db.bak, are marked in Record Origin and chosen as the Messages "
                 "notes describe, matched on Version ID and the stored creation time; a version both "
                 "databases hold is reported once, from the live one. Current Message Text on the rows "
                 "from the backup is the backup's own text for the message. On kevin_pocox7_a15 the "
                 "backup adds 2 versions of one message, and on anne_a15 it adds none.",
        "sample_data": {
            "anne_a15": "Android 15 | 9 rows",
            "kevin_pocox7_a15": "Android 15 | 11 rows",
        },
        "paths": (
            '*/chat.simplex.app/files_chat.db',
            '*/chat.simplex.app/files_chat.db.bak',
            '*/Secrets/secrets.json',
        ),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "artifact_icon": "edit"
    },
    "simplex_reactions": {
        "name": "SimpleX Chat - Reactions",
        "description": "Parses the reactions recorded against SimpleX Chat messages, with the reaction and "
                       "its direction. Record Origin marks the reactions read from the app's own backup of "
                       "the database that the live database does not hold.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude, @G33KF",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per reaction. Direction is the reaction_sent column, 1 shown as Sent and 0 "
                 "as Received, and Reaction Time is reaction_ts, which is the broker timestamp of the "
                 "creating message for a received reaction and created_at for a sent one. Both "
                 "meanings are the schema's own comments (simplex-chat, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/SQLite/Migrations/chat_schema.sql#L533-L534). "
                 "The app's database library writes a UTC time as text with no zone (sqlcipher-simple, "
                 "utcTimeToBuilder, "
                 "https://github.com/simplex-chat/sqlcipher-simple/blob/a46bd361a19376c5211f1058908fc0ae6bf42446/Database/SQLite/Simple/Time/Implementation.hs#L142-L147), "
                 "so the stored times are read as UTC. On anne_a15 and kevin_pocox7_a15 Group ID was "
                 "empty on every row and Created and Updated were identical; on the live rows the "
                 "reactions belonged to one contact on the first and to two on the second. The 2 "
                 "backup reactions on kevin_pocox7_a15 belong to one further contact. Shared Message "
                 "ID is a blob holding the shared ID of the message reacted to. For a message it "
                 "sends, this version of the app makes that ID as 12 random bytes in base64 "
                 "(Store/Messages.hs, createNewSndMessage, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Messages.hs#L217-L219, "
                 "and Store/Shared.hs, createWithRandomId' and encodedRandomBytes, "
                 "https://github.com/simplex-chat/simplex-chat/blob/26697277545408f09bf4b9a3ef30658ee5b7d427/src/Simplex/Chat/Store/Shared.hs#L556-L576). "
                 "The ID of a received message is the one its sender's client supplied. It is shown as "
                 "text, or as hexadecimal when its bytes are not printable UTF-8. On the two images "
                 "all 23 values were 16 base64 characters. Reaction is the stored value, as stored, "
                 "which the app writes as a structured value rather than a bare character. Field "
                 "mapping was done against two private samples provided by Mattia; no sample data is "
                 "recorded for them. Rows from the app's own backup, files_chat.db.bak, are marked in "
                 "Record Origin and chosen as the Messages notes describe, matched on Reaction ID and "
                 "the stored creation time; a reaction both databases hold is reported once, from the "
                 "live one. On kevin_pocox7_a15 the backup adds 2 reactions, and on anne_a15 it adds "
                 "none.",
        "sample_data": {
            "anne_a15": "Android 15 | 10 rows",
            "kevin_pocox7_a15": "Android 15 | 13 rows",
        },
        "paths": (
            '*/chat.simplex.app/files_chat.db',
            '*/chat.simplex.app/files_chat.db.bak',
            '*/Secrets/secrets.json',
        ),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "artifact_icon": "smile"
    },
}

import hashlib
import json
import os
import re
import sqlite3
import tempfile
from datetime import datetime

from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files
from scripts.sqlcipher_decrypt import decrypt_sqlcipher_db
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_path, logfunc, null_absent_columns

_PACKAGE = 'chat.simplex.app'
_DATABASE = 'files_chat.db'
_BACKUP = 'files_chat.db.bak'
_SECRETS = 'secrets.json'
_PAYLOAD_KEY = 'databasePassword'

# SQLCipher 4 defaults. The app does not override them, and every page of the tested
# sample verified its HMAC under these values, which is what confirms them.
_PAGE_SIZE = 4096
_KDF_ITERATIONS = 256000
_HMAC = 'sha512'

_ORIGIN_LIVE = 'Live'
_ORIGIN_BACKUP = 'App backup'
_ORIGIN_EARLIER = 'Earlier version'
_METHOD_BACKUP = 'Backup database read'
_NOTES = 'Private notes'  # the app's name for the note folder

_FRACTION = re.compile(r'^(.*\.)(\d+)(.*)$')


def _timestamp(value):
    '''A stored timestamp as a datetime, or '' when it does not parse.

    The app writes a nanosecond fraction. Releases before 3.11 accept only three or six
    digits, so the fraction is trimmed to six rather than relying on a newer parser.
    '''
    if not value or not isinstance(value, str):
        return ''
    text = value.strip().replace('Z', '+00:00')
    match = _FRACTION.match(text)
    if match:
        text = f'{match.group(1)}{match.group(2)[:6]:0<6}{match.group(3)}'
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return ''


def _text(value):
    '''A stored value as text, with a stored null read as absent.'''
    return '' if value is None else str(value)


def _blob_text(value):
    '''A stored blob as text when its bytes are printable UTF-8, otherwise as hexadecimal.'''
    if not isinstance(value, bytes):
        return _text(value)
    try:
        text = value.decode('utf-8')
    except UnicodeDecodeError:
        return value.hex()
    return text if text.isprintable() else value.hex()


def _direction(item_sent):
    '''Sent for a set item_sent, Received for 0, blank where no value is stored.'''
    if item_sent is None or item_sent == '':
        return ''
    return 'Sent' if item_sent else 'Received'


def _passphrases(files_found):
    '''[(Android user, passphrase)] from the acquisition's secrets files, one per SimpleX entry.

    The key is not in the app's own storage. Without the secrets file the database cannot
    be opened, and this artifact reports nothing rather than guessing.
    '''
    found = []
    for path in files_found:
        if os.path.basename(str(path)) != _SECRETS:
            continue
        try:
            with open(str(path), 'r', encoding='utf-8') as handle:
                secrets = json.load(handle)
        except (OSError, ValueError) as error:
            logfunc(f'SimpleX Chat: could not read {_SECRETS}: {error}')
            continue
        if not isinstance(secrets, list):
            continue
        for entry in secrets:
            if not isinstance(entry, dict) or entry.get('app') != _PACKAGE:
                continue
            user = '' if entry.get('user_id') is None else str(entry.get('user_id'))
            outputs = entry.get('script_output')
            if not isinstance(outputs, list):
                continue
            for item in outputs:
                payload = item.get('payload') if isinstance(item, dict) else None
                if isinstance(payload, dict) and payload.get(_PAYLOAD_KEY):
                    key_set = (user, str(payload[_PAYLOAD_KEY]))
                    if key_set not in found:
                        found.append(key_set)
    return found


def _discard(output):
    '''Delete this module's own decrypted copy when it is refused.'''
    if os.path.exists(output):
        os.remove(output)


def _open_decrypted(database_path, passphrase):
    '''The decrypted database, or None when the passphrase does not open it.

    The decrypted copy is written under a per-file name in the system temporary
    directory, so two databases in one extraction cannot overwrite each other. A
    passphrase that authenticates no page is a wrong one and gives None, and the copy is
    read once before it is returned, so a database that does not open is never reported.
    A copy that is refused is deleted.
    '''
    digest = hashlib.sha1(str(database_path).encode()).hexdigest()[:16]
    folder = os.path.join(tempfile.gettempdir(), 'aleapp_simplex')
    os.makedirs(folder, exist_ok=True)
    output = os.path.join(folder, f'simplex_{digest}.db')
    try:
        pages, verified = decrypt_sqlcipher_db(
            database_path, passphrase, output, page_size=_PAGE_SIZE,
            kdf_iterations=_KDF_ITERATIONS, hmac_algorithm=_HMAC, kdf_algorithm=_HMAC)
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'SimpleX Chat: decryption failed for {os.path.basename(database_path)}: {error}')
        _discard(output)
        return None
    if not pages or not verified:
        _discard(output)
        return None
    if verified < pages:
        logfunc(f'SimpleX Chat: {pages - verified} of {pages} pages did not verify their '
                f'HMAC in {os.path.basename(database_path)}')
    connection = None
    try:
        connection = sqlite3.connect(f'file:{get_sqlite_db_path(output)}?mode=ro', uri=True)
        connection.execute('SELECT count(*) FROM sqlite_master').fetchone()
        return connection
    except sqlite3.Error as error:
        if connection is not None:
            connection.close()  # an open handle would block rewriting the same output file on Windows
        _discard(output)
        logfunc(f'SimpleX Chat: could not open the decrypted database: {error}')
        return None


def _databases(context):
    '''[(relative path, open decrypted database)] for each live store and app backup.

    Each store is opened with the key of its own Android user first; the other entries of
    secrets.json are tried only when that key does not open it.
    '''
    # The dedupe collapses the /data/data and /data/user/0 spellings of one file while
    # keeping a second Android user's copy, so a device with both is not counted twice.
    files = [str(f) for f in unique_files(context)]
    passphrases = _passphrases(files)
    stores = [f for f in files if os.path.basename(f) in (_DATABASE, _BACKUP)]
    if stores and not passphrases:
        logfunc('SimpleX Chat: the database is present but no key was found in a '
                'Secrets/secrets.json, so nothing could be decrypted')
        return []
    opened = []
    for path in stores:
        relative = context.get_relative_path(path)
        user = android_user(relative)
        ordered = ([k for k in passphrases if k[0] == user]
                   + [k for k in passphrases if k[0] != user])
        for key_user, passphrase in ordered:
            connection = _open_decrypted(path, passphrase)
            if connection is None:
                continue
            if key_user != user:
                logfunc(f'SimpleX Chat: {relative} was opened with the secrets.json key of '
                        f'Android user {key_user or "(not stated)"}, not of user {user}')
            opened.append((relative, connection))
            break
        else:
            logfunc(f'SimpleX Chat: no key from secrets.json opened {relative}')
    return opened


def _stores(context):
    '''[(live, backup)], each a (relative path, open database) pair or None when not read.

    A backup belongs to the live database of the same folder, whichever storage view of
    that folder each was found under.
    '''
    stores = {}
    for relative, connection in _databases(context):
        is_backup = os.path.basename(relative) == _BACKUP
        folder = os.path.dirname(canonical_path(relative)[0])
        stores.setdefault(folder, [None, None])[is_backup] = (relative, connection)
    return [tuple(pair) for pair in stores.values()]


def _rows(connection, statement):
    '''The rows a statement returns, or nothing when the table is absent.

    A backup can predate a schema upgrade, so a column it lacks is read as NULL.
    '''
    try:
        statement = null_absent_columns(
            connection.execute('PRAGMA database_list').fetchone()[2], statement)
        cursor = connection.cursor()
        cursor.execute(statement)
        return cursor.fetchall()
    except sqlite3.Error as error:
        logfunc(f'SimpleX Chat: could not read from the database: {error}')
        return []


def _contact_names(connection):
    '''{contact id: display name} for the contacts in one database.'''
    names = {}
    for contact_id, local_name, display_name in _rows(connection, '''
            SELECT c.contact_id, c.local_display_name, p.display_name
            FROM contacts c
            LEFT JOIN contact_profiles p ON p.contact_profile_id = c.contact_profile_id'''):
        names[contact_id] = _text(display_name) or _text(local_name)
    return names


def _group_names(connection):
    '''{('group', group id) or ('member', group member id): display name} in one database.'''
    names = {}
    for kind, statement in (('group', '''
            SELECT g.group_id, g.local_display_name, p.display_name
            FROM "groups" g
            LEFT JOIN group_profiles p ON p.group_profile_id = g.group_profile_id'''), ('member', '''
            SELECT m.group_member_id, m.local_display_name, p.display_name
            FROM group_members m
            LEFT JOIN contact_profiles p
                ON p.contact_profile_id = COALESCE(m.member_profile_id, m.contact_profile_id)''')):
        for record_id, local_name, display_name in _rows(connection, statement):
            names[(kind, record_id)] = _text(display_name) or _text(local_name)
    return names


def _chat(names, contact_id, group_id, note_folder_id):
    '''(kind, id, name) of the chat a message belongs to; the id is the name when none is stored.'''
    if contact_id is not None:
        return 'contact', contact_id, names.get(contact_id) or _text(contact_id)
    if group_id is not None:
        return 'group', group_id, names.get(('group', group_id)) or _text(group_id)
    if note_folder_id is not None:
        return 'notes', note_folder_id, _NOTES
    return '', '', ''


def _readings(context, statement, key, content=()):
    '''[(row, contact names, relative path, (origin, method, location))] over every store.

    key gives the positions of the record's id and stored creation time. Both are needed:
    the live database can be an imported one, where the same id is another record. Every live
    row is returned. A backup row is returned when no live row has its key, or, as an
    earlier version, when a content position holds a value that the live row does not.
    '''
    readings = []
    for live, backup in _stores(context):
        current = {}
        if live:
            relative, connection = live
            names = {**_contact_names(connection), **_group_names(connection)}
            for row in _rows(connection, statement):
                current[tuple(row[i] for i in key)] = row
                readings.append((row, names, relative, (_ORIGIN_LIVE, '', '')))
            connection.close()
        if backup:
            relative, connection = backup
            names = {**_contact_names(connection), **_group_names(connection)}
            for row in _rows(connection, statement):
                match = current.get(tuple(row[i] for i in key))
                if match is None:
                    origin = _ORIGIN_BACKUP
                elif any(row[i] not in (None, '') and row[i] != match[i] for i in content):
                    origin = _ORIGIN_EARLIER
                else:
                    continue
                readings.append((row, names, relative, (origin, _METHOD_BACKUP, _BACKUP)))
            connection.close()
    return readings


@artifact_processor
def simplex_messages(context):
    data_list = []
    source_files = []

    for row, names, relative, (origin, method, location) in _readings(context, '''
        SELECT item_ts, created_at, updated_at, item_sent, contact_id, group_id,
               item_text, item_content, item_status, item_deleted, item_edited,
               item_deleted_ts, quoted_content, quoted_sent, item_live, timed_ttl,
               timed_delete_at, user_mention, chat_item_id, group_member_id, note_folder_id
        FROM chat_items''', key=(18, 1), content=(6, 7, 12)):
        (item_ts, created_at, updated_at, item_sent, contact_id, group_id, item_text,
         item_content, item_status, item_deleted, item_edited, item_deleted_ts,
         quoted_content, quoted_sent, item_live, timed_ttl, timed_delete_at,
         user_mention, chat_item_id, group_member_id, note_folder_id) = row
        kind, chat_id, chat = _chat(names, contact_id, group_id, note_folder_id)
        received_from = {'contact': chat, 'group': names.get(('member', group_member_id), '')}.get(kind, '')
        direction = _direction(item_sent)
        source_files.append(relative)
        data_list.append((
            _timestamp(item_ts),
            _timestamp(created_at),
            _timestamp(updated_at),
            _timestamp(item_deleted_ts),
            _timestamp(timed_delete_at),
            direction,
            {'Sent': 'Account Holder', 'Received': received_from}.get(direction, ''),
            chat,
            _text(item_text),
            origin,
            _text(item_status),
            _text(item_deleted),
            _text(item_edited),
            _text(quoted_content),
            _text(quoted_sent),
            _text(item_live),
            _text(timed_ttl),
            _text(user_mention),
            _text(group_id),
            _text(item_content),
            _text(chat_item_id),
            f'{android_user(relative)}/{kind}/{chat_id}/{chat}',
            method,
            location,
            relative,
        ))

    data_list.sort(key=lambda r: (str(r[0]), str(r[-5])), reverse=True)

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Created', 'datetime'),
        ('Updated', 'datetime'),
        ('Deleted At', 'datetime'),
        ('Disappears At', 'datetime'),
        'Direction',
        'Sender',
        'Chat',
        'Message',
        'Record Origin',
        'Status (as stored)',
        'Deleted (as stored)',
        'Edited (as stored)',
        'Quoted Content (as stored)',
        'Quoted Sent (as stored)',
        'Live (as stored)',
        'Disappearing TTL (as stored)',
        'User Mention (as stored)',
        'Group ID',
        'Item Content (as stored)',
        'Chat Item ID',
        'Conversation Key',
        'Recovery Method',
        'Recovery Location',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sorted(set(source_files)))


@artifact_processor
def simplex_contacts(context):
    data_list = []
    source_files = []

    for live, backup in _stores(context):
        if live and backup:
            backup[1].close()
        relative, connection = live or backup
        for row in _rows(connection, '''
                SELECT c.created_at, c.updated_at, c.chat_ts, c.contact_id,
                       c.local_display_name, p.display_name, p.full_name, p.local_alias,
                       p.incognito, p.contact_link, p.short_descr, c.favorite, c.deleted,
                       c.contact_status, c.unread_chat, c.contact_used, c.enable_ntfs,
                       c.is_user
                FROM contacts c
                LEFT JOIN contact_profiles p ON p.contact_profile_id = c.contact_profile_id'''):
            (created_at, updated_at, chat_ts, contact_id, local_name, display_name,
             full_name, alias, incognito, contact_link, short_descr, favourite, deleted,
             status, unread, used, notifications, is_user) = row
            source_files.append(relative)
            data_list.append((
                _timestamp(chat_ts),
                _timestamp(created_at),
                _timestamp(updated_at),
                _text(display_name) or _text(local_name),
                _text(is_user),
                _text(full_name),
                _text(alias),
                _text(short_descr),
                _text(incognito),
                _text(favourite),
                _text(deleted),
                _text(status),
                _text(unread),
                _text(used),
                _text(notifications),
                _blob_text(contact_link),
                _text(contact_id),
                relative,
            ))
        connection.close()

    data_list.sort(key=lambda r: (str(r[0]), str(r[-2])), reverse=True)

    data_headers = (
        ('Last Chat', 'datetime'),
        ('Created', 'datetime'),
        ('Updated', 'datetime'),
        'Display Name',
        'Is User (as stored)',
        'Full Name',
        'Local Alias',
        'Short Description',
        'Incognito (as stored)',
        'Favourite (as stored)',
        'Deleted (as stored)',
        'Status (as stored)',
        'Unread Chat (as stored)',
        'Contact Used (as stored)',
        'Notifications (as stored)',
        'Contact Link',
        'Contact ID',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sorted(set(source_files)))


@artifact_processor
def simplex_files(context):
    data_list = []
    source_files = []

    present = {os.path.basename(str(f)) for f in unique_files(context)
               if '/app_files/' in str(f).replace('\\', '/')}

    for row, names, relative, (origin, method, location) in _readings(context, '''
        SELECT created_at, updated_at, file_name, file_path, file_size,
               ci_file_status, contact_id, group_id, protocol, cancelled,
               file_crypto_key, file_crypto_nonce, chat_item_id, file_id
        FROM files''', key=(13, 0)):
        (created_at, updated_at, file_name, file_path, file_size, status, contact_id,
         group_id, protocol, cancelled, crypto_key, crypto_nonce, chat_item_id,
         file_id) = row
        stored_name = os.path.basename(_text(file_path)) or _text(file_name)
        source_files.append(relative)
        data_list.append((
            _timestamp(created_at),
            _timestamp(updated_at),
            _text(file_name),
            'Yes' if stored_name and stored_name in present else 'No',
            origin,
            _text(file_size),
            _text(status),
            names.get(contact_id, _text(contact_id)),
            _text(protocol),
            _text(cancelled),
            'Yes' if crypto_key else 'No',
            len(crypto_key) if crypto_key else '',
            len(crypto_nonce) if crypto_nonce else '',
            _text(file_path),
            _text(group_id),
            _text(chat_item_id),
            _text(file_id),
            method,
            location,
            relative,
        ))

    data_list.sort(key=lambda r: (str(r[0]), str(r[-4])), reverse=True)

    data_headers = (
        ('Created', 'datetime'),
        ('Updated', 'datetime'),
        'File Name',
        'File Present',
        'Record Origin',
        'File Size (as stored)',
        'Transfer Status (as stored)',
        'Contact',
        'Protocol (as stored)',
        'Cancelled (as stored)',
        'Key Stored',
        'Key Length',
        'Nonce Length',
        'File Path (as stored)',
        'Group ID',
        'Chat Item ID',
        'File ID',
        'Recovery Method',
        'Recovery Location',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sorted(set(source_files)))


@artifact_processor
def simplex_message_edits(context):
    data_list = []
    source_files = []

    for row, _names, relative, (origin, method, location) in _readings(context, '''
        SELECT v.item_version_ts, v.created_at, v.updated_at, v.msg_content,
               i.item_text, i.item_sent, v.chat_item_id, v.chat_item_version_id
        FROM chat_item_versions v
        LEFT JOIN chat_items i ON i.chat_item_id = v.chat_item_id''', key=(7, 1)):
        (version_ts, created_at, updated_at, content, current_text, item_sent,
         chat_item_id, version_id) = row
        source_files.append(relative)
        data_list.append((
            _timestamp(version_ts),
            _timestamp(created_at),
            _timestamp(updated_at),
            _direction(item_sent),
            origin,
            _text(content),
            _text(current_text),
            _text(chat_item_id),
            _text(version_id),
            method,
            location,
            relative,
        ))

    data_list.sort(key=lambda r: (str(r[0]), str(r[-4])), reverse=True)

    data_headers = (
        ('Version Time', 'datetime'),
        ('Created', 'datetime'),
        ('Updated', 'datetime'),
        'Direction',
        'Record Origin',
        'Version Content (as stored)',
        'Current Message Text',
        'Chat Item ID',
        'Version ID',
        'Recovery Method',
        'Recovery Location',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sorted(set(source_files)))


@artifact_processor
def simplex_reactions(context):
    data_list = []
    source_files = []

    for row, names, relative, (origin, method, location) in _readings(context, '''
        SELECT reaction_ts, created_at, updated_at, reaction, reaction_sent,
               contact_id, group_id, shared_msg_id, chat_item_reaction_id
        FROM chat_item_reactions''', key=(8, 1)):
        (reaction_ts, created_at, updated_at, reaction, sent, contact_id, group_id,
         shared_msg_id, reaction_id) = row
        source_files.append(relative)
        data_list.append((
            _timestamp(reaction_ts),
            _timestamp(created_at),
            _timestamp(updated_at),
            'Sent' if sent else 'Received',
            _text(reaction),
            names.get(contact_id, _text(contact_id)),
            origin,
            _text(group_id),
            _blob_text(shared_msg_id),
            _text(reaction_id),
            method,
            location,
            relative,
        ))

    data_list.sort(key=lambda r: (str(r[0]), str(r[-4])), reverse=True)

    data_headers = (
        ('Reaction Time', 'datetime'),
        ('Created', 'datetime'),
        ('Updated', 'datetime'),
        'Direction',
        'Reaction (as stored)',
        'Contact',
        'Record Origin',
        'Group ID',
        'Shared Message ID',
        'Reaction ID',
        'Recovery Method',
        'Recovery Location',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sorted(set(source_files)))
