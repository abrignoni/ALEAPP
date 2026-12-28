__artifacts_v2__ = {
    "get_whatsapp_contacts": {
        "name": "WhatsApp - Contacts",
        "description": "Rows of WhatsApp's wa.db wa_contacts table (name columns, wa_name, jid, number and status text), excluding channel (@newsletter) and status@broadcast jids",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Reports the wa_contacts rows of wa.db, except rows whose jid ends in "
                 "@newsletter, the jid form of the chats msgstore.db's newsletter table "
                 "describes, and the row whose jid is status@broadcast. When any rows are left "
                 "out, their number is written to the run log. On the 12 tested images the "
                 "rows left out numbered 791 (781 @newsletter, 10 status@broadcast); none held "
                 "a given name, family name, display name or number, so each would have shown "
                 "its jid as Name and JID, with no Number. wa.db holds more @newsletter jids "
                 "than msgstore.db's newsletter table holds channels: 275 against 10 channels "
                 "on kevin_pocox7_a15, 191 against 5 on russell_a14, and 255 on anne_a15, "
                 "whose newsletter table is empty. The @newsletter jids with no chat in "
                 "msgstore.db appeared in no other TEXT column of wa.db or msgstore.db on any "
                 "tested image (full-text index tables were not searched). What those rows "
                 "record was not established, and an @newsletter jid in wa.db does not show "
                 "that a channel was followed. Name is given_name and family_name when either "
                 "is not null, otherwise display_name, otherwise the jid; 1,722 of the 1,809 "
                 "reported rows across the tested images showed the jid as Name. WhatsApp Name "
                 "is the wa_name column as stored, and it is never used to fill Name. It was "
                 "set on 230 of the 1,809 rows, 210 of them rows whose Name was the jid; on "
                 "the 20 rows where both it and one of given_name, family_name or display_name "
                 "were set, it differed from Name on 15. In 20 pairs of tested images, one "
                 "device's own account appeared in the other device's wa_contacts; wa_name was "
                 "set in 10 of them, and in all 10 it equalled the push_name value in the "
                 "first device's own WhatsApp preferences (startup_prefs.xml, or "
                 "com.whatsapp_preferences_light.xml on pixel3_a11 and pixel3_a12). A "
                 "published description of wa_name is 'WhatsApp name of the contact (as set in "
                 "their profile)'. Reference: Igor Mikhailov, 'WhatsApp in Plain Sight: Where "
                 "and How You Can Collect Forensic Artifacts', "
                 "https://www.group-ib.com/blog/whatsapp-forensic-artifacts/. When wa_name was "
                 "written, and whether it follows later changes to the contact's profile name, "
                 "was not established. Number is the number column as stored, with no fallback "
                 "to the jid; it was empty on 1,731 of the 1,809 rows. Status Text is the "
                 "status column as stored, and Status Timestamp is status_timestamp read as "
                 "milliseconds since 1970-01-01 UTC, shown blank where the stored value is 0. "
                 "Status Text was set on 730 of the 1,809 rows and Status Timestamp on 531, "
                 "all of them rows with a Status Text; the other 199 rows with a Status Text "
                 "stored a timestamp of 0. Of the 20 pairs of tested images above, status was "
                 "set in 15; in the 11 of those whose first device stores a my_current_status "
                 "value in its own com.whatsapp_preferences_light.xml, status equalled that "
                 "value in all 11. Where one contact carried the same Status Text on two "
                 "different tested phones with a timestamp on both (4 contacts), Status "
                 "Timestamp was identical on both. What event Status Timestamp marks was not "
                 "established. A published description of status is 'Text in the status line "
                 "of the contact'. Reference: Igor Mikhailov, 'WhatsApp in Plain Sight: Where "
                 "and How You Can Collect Forensic Artifacts', "
                 "https://www.group-ib.com/blog/whatsapp-forensic-artifacts/. Rows whose jid "
                 "ends in @g.us, @lid or @bot are reported as stored. Each Android user's "
                 "wa.db is read. Android User is the user number taken from the database's "
                 "path (data/data is user 0). It is blank when the path names no user. A copy "
                 "of the database kept from before an app update is not read when the same "
                 "user's live database is present. The run log names the copy when it differs "
                 "from the live database; one that reads the same is left out without a log "
                 "line. No tested run held one that differs; the unit test has one. A second "
                 "user can hold a second account: abrignoni/ALEAPP#443 reports one kept by "
                 "Samsung's Dual Messenger as user 95. Android User held 0 on every row of "
                 "pixel7a_a14, samsungs20_a13 and sharon_a14. On a constructed tree with "
                 "pixel7a_a14's WhatsApp as user 0 and sharon_a14's as user 95, each user gave "
                 "the rows of its own image.",
        "paths": ('*/com.whatsapp/databases/wa.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 12 rows",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 13 rows",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp vc 262907320 | 13 rows",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 19 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 3 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 4 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 72 rows",
            "russell_a14": "Android 14 | com.whatsapp vc 241676004 | 714 rows",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 1 row",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 8 rows",
            "sharon_a13": "Android 13 | com.whatsapp vc 231278007 | 333 rows",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 617 rows",
        },
    },
    "get_whatsapp_call_logs": {
        "name": "WhatsApp - Call Logs",
        "description": "WhatsApp call logs (msgstore.db)",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Whether Start Plus Duration (calculated) is when the call ended is not established. "
                 "Call Start Timestamp and Start Plus Duration (calculated) are blank where the stored call time is 0 or less. "
                 "A call whose jid is a LID jid (...@lid) is matched to wa.db contacts through "
                 "msgstore.db jid_map when that table exists. Calls that match no contact are "
                 "still reported. With no wa.db every call is still reported and an incoming "
                 "call's Caller is shown by jid; run on copies of the 12 listed images' "
                 "msgstore.db with wa.db left out, the artifact reported the same number of "
                 "calls as with it. Start Plus Duration (calculated) is not stored: it is the call's "
                 "timestamp plus its duration read as seconds. On an outgoing call Caller "
                 "reads Self and Caller JID is blank. For an incoming call that matches no "
                 "contact, or whose contact has no WhatsApp name, Caller is shown by jid. The "
                 "LID-keyed case and the no-contact case are exercised by a constructed test "
                 "(admin/test/scripts/test_whatsapp_lid_contacts.py); whether any image listed "
                 "in sample_data holds such a call is not stated here. Each Android user's "
                 "msgstore.db is read, with the wa.db of its own folder. Android User is the "
                 "user number taken from the database's path (data/data is user 0). It is "
                 "blank when the path names no user. A copy of the database kept from before "
                 "an app update is not read when the same user's live database is present. The "
                 "run log names the copy when it differs from the live database; one that "
                 "reads the same is left out without a log line. No tested run held one that "
                 "differs; the unit test has one. A second user can hold a second account: "
                 "abrignoni/ALEAPP#443 reports one kept by Samsung's Dual Messenger as user "
                 "95. Android User held 0 on every row of pixel7a_a14 and sharon_a14. "
                 "samsungs20_a13 gave no rows. On a constructed tree with pixel7a_a14's "
                 "WhatsApp as user 0 and sharon_a14's as user 95, each user gave the rows of "
                 "its own image.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*', '*/com.whatsapp/databases/wa.db*'),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp vc 262907320 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 0 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 4 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 4 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 4 rows",
            "russell_a14": "Android 14 | com.whatsapp vc 241676004 | 3 rows",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 0 rows",
            "sharon_a13": "Android 13 | com.whatsapp vc 231278007 | 1 row",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 3 rows",
        },
    },
    "get_whatsapp_messages": {
        "name": "WhatsApp - Messages",
        "description": "WhatsApp messages (legacy msgstore.db schema with messages.data)",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Legacy schema only (a messages table with a data column); modern databases "
                 "are covered by the One To One / Group Messages artifacts. Key Remote JID is "
                 "messages.key_remote_jid as stored; it is not a message identifier. Rows are "
                 "read from the messages table and wa.db is not used. Recipients lists the "
                 "group_participants jids recorded for a key_remote_jid, and shows the "
                 "key_remote_jid itself when there are none. The row whose key_remote_jid is "
                 "-1 is not reported; pixel3_a11 and pixel3_a12 each hold one such row, with "
                 "no data value. Message Timestamp and Received Timestamp are blank where the stored "
                 "value is 0 or less. A study of WhatsApp 2.11 lists received_timestamp as -1 on "
                 "messages that are not incoming (Cosimo Anglano, 'Forensic Analysis of WhatsApp "
                 "Messenger on Android Smartphones', Table 3, https://arxiv.org/abs/1507.07739). "
                 "Figures 3 and 8 of the same study show outgoing messages that store a time there. "
                 "On pixel3_a12 all 14 outgoing rows store 0 in received_timestamp. A reported row holding -1 was exercised only "
                 "on a constructed database. Rows are in timestamp order. On the listed images other than "
                 "pixel3_a11 and pixel3_a12, msgstore.db has no messages table and 0 rows are "
                 "reported. Each Android user's msgstore.db is read. Android User is the user "
                 "number taken from the database's path (data/data is user 0). It is blank "
                 "when the path names no user. A copy of the database kept from before an app "
                 "update is not read when the same user's live database is present. The run "
                 "log names the copy when it differs from the live database; one that reads "
                 "the same is left out without a log line. No tested run held one that "
                 "differs; the unit test has one. A second user can hold a second account: "
                 "abrignoni/ALEAPP#443 reports one kept by Samsung's Dual Messenger as user "
                 "95. pixel7a_a14, samsungs20_a13 and sharon_a14 gave no rows for this "
                 "artifact, so Android User was not exercised here. Reading a second user's "
                 "database was not exercised for this artifact: neither image used for the "
                 "two-user tree holds rows for it.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*', '*/com.whatsapp/databases/wa.db*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 0 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 0 rows",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 0 rows",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 10 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 23 rows",
        },
    },
    "get_whatsapp_one_to_one_messages": {
        "name": "WhatsApp - One To One Messages",
        "description": "WhatsApp messages in chats whose jid is not a group (@g.us) or channel (@newsletter) jid (modern msgstore.db schema)",
        "author": "@abrignoni, @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Message Timestamp, Received Timestamp and Final Location Timestamp are blank where the "
                 "stored value is 0 or less. "
                 "Rows are selected by the chat's jid: every message in a chat whose jid does "
                 "not end in @g.us or @newsletter. g.us is the server name the third-party "
                 "open-source client whatsmeow gives for group jids (GroupServer, "
                 "https://github.com/tulir/whatsmeow/blob/8b41cfe6d9c487e17858cf00be40e951f575dbe8/types/jid.go#L24); "
                 "no WhatsApp source for it is cited here. On the 12 listed images this "
                 "selects the same rows as message.recipient_count = 0, which this artifact "
                 "used before: every message in an @g.us chat stored a recipient_count of 1 or "
                 "more, and every message in another chat stored 0. A chat keyed by any other "
                 "jid form is reported here as stored; on the listed images the chats holding "
                 "these rows were keyed by @s.whatsapp.net and @lid jids only. Message Type "
                 "shows this module's label for message_type 0, 1, 2, 3, 5, 7, 9 and 16, for "
                 "which no source is cited here, and for 90 (Call) the label of "
                 "ANDROID_MESSAGE_TYPE in whacodes.py of the third-party b16f00t/whapa "
                 "(https://github.com/b16f00t/whapa/blob/c17ca34e570411280fa2ccd3db0b08394da246b3/libs/whacodes.py#L103), "
                 "not a WhatsApp source; other values are shown as stored. A chat keyed by a "
                 "LID jid (...@lid) is matched to wa.db contacts through msgstore.db jid_map "
                 "when that table exists. Messages whose chat matches no contact are still "
                 "reported. With no wa.db every message is still reported and the participant "
                 "is shown by jid; run on copies of the 12 listed images' msgstore.db with "
                 "wa.db left out, the artifact reported the same number of rows as with it. "
                 "When no contact matches, or the contact has no WhatsApp name, the "
                 "participant is shown by jid. Other Participant JID is the jid of the matched "
                 "wa_contacts row, otherwise the jid that jid_map links the chat's LID jid to, "
                 "otherwise the chat's jid; it is filled on incoming and outgoing rows. The "
                 "conversation view groups rows by Conversation Key and labels each "
                 "conversation with Other Participant WA User Name, so a LID-keyed chat and "
                 "the phone-number chat that jid_map links it to are shown as one "
                 "conversation, and two chats whose contacts share a WhatsApp name are shown "
                 "as two conversations. On the listed images 9 WhatsApp names were each shared "
                 "by the chats of two @s.whatsapp.net jids (1 on hc_pixel8pro_a16, 1 on "
                 "hc_pixel8pro_a17, 1 on kevin_pocox7_a15, 1 on russell_a14, 2 on sharon_a13, "
                 "3 on sharon_a14). On sharon_a14, 48 LID-keyed chats each had such a "
                 "phone-number chat. Messages in channel (newsletter) chats are not reported "
                 "here; WhatsApp - Channel Messages reports them. Content says what the row "
                 "was, from the msgstore.db tables that record it, parts joined by '; ': "
                 "message_call_log joined to call_log (voice or video, the duration and the "
                 "call_result, or that the call_log record is gone) and message_system (System "
                 "event: <what> (action type N), or the action type as stored where no label "
                 "is given). The labels are given only for the values seen on hickman_a13 and "
                 "pixel7a_a14 (action types 4, 5, 11, 12, 14, 15, 20, 67 and 129, call result "
                 "5) and are the third-party readings of SYSTEM_ACTION_TYPE and CALL_RESULT in "
                 "whacodes.py of b16f00t/whapa "
                 "(https://github.com/b16f00t/whapa/blob/c17ca34e570411280fa2ccd3db0b08394da246b3/libs/whacodes.py#L168-L213) "
                 "and of determine_metadata and _construct_call_description of "
                 "KnugiHK/WhatsApp-Chat-Exporter "
                 "(https://github.com/KnugiHK/WhatsApp-Chat-Exporter/blob/66e0161d5388b20b12503598808cc51fa0280a59/Whatsapp_Chat_Exporter/utility.py#L638-L722, "
                 "https://github.com/KnugiHK/WhatsApp-Chat-Exporter/blob/66e0161d5388b20b12503598808cc51fa0280a59/Whatsapp_Chat_Exporter/android_handler.py#L1050-L1064), "
                 "not a WhatsApp source. After those, for each table named "
                 "message_system_<name> with rows for the message, '<name>: ' and its stored "
                 "values under their own column names: a *_jid_row_id or *_lid_row_id column "
                 "as the jid it points to ('(not in jid)' when that jid row is gone), a BLOB "
                 "as its size, empty and NULL values left out. The table and column names are "
                 "WhatsApp's; this artifact gives them no further meaning. Quoted Sender and "
                 "Quoted Message are the message_quoted row of the message: Self when its "
                 "from_me is 1, else its sender jid, else the chat jid when the chat is not a "
                 "group, broadcast or channel; its text_data, else the quoted message type in "
                 "brackets. That is the quote as the replying message stores it, which can "
                 "differ from the original or outlive it. Reactions lists each "
                 "message_add_on_reaction of the message in add-on time order, as the reaction "
                 "followed by Self or the sender, read as for the quote; an empty reaction is "
                 "not listed. Media File Hash (as stored) is message_media.file_hash (a BLOB "
                 "shown as base64), reported even when the media file is not in the "
                 "extraction. A table the database lacks adds nothing, and Message stays the "
                 "stored text_data. Quotes, reactions and message_system_<name> details were "
                 "also seen on a private sample. Each Android user's msgstore.db is read, with "
                 "the wa.db of its own folder. Android User is the user number taken from the "
                 "database's path (data/data is user 0). It is blank when the path names no "
                 "user. Conversation Key is the Android User, a colon and the Other "
                 "Participant JID, so the same chat of two users stays apart in the "
                 "conversation view. It is the JID alone when Android User is blank, and blank "
                 "when the JID is blank. A copy of the database kept from before an app update "
                 "is not read when the same user's live database is present. The run log names "
                 "the copy when it differs from the live database; one that reads the same is "
                 "left out without a log line. No tested run held one that differs; the unit "
                 "test has one. A second user can hold a second account: abrignoni/ALEAPP#443 "
                 "reports one kept by Samsung's Dual Messenger as user 95. When more than one "
                 "user has a database, Media links a file only from the row's own user's "
                 "storage. A file whose path names no user is treated as user 0's. Android "
                 "User held 0 on every row of pixel7a_a14, samsungs20_a13 and sharon_a14. On a "
                 "constructed tree with pixel7a_a14's WhatsApp as user 0 and sharon_a14's as "
                 "user 95, each user gave the rows of its own image.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*', '*/com.whatsapp/databases/wa.db*', '*/WhatsApp/Media/*', '*/com.whatsapp/files/Media/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 31 rows",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 29 rows",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp vc 262907320 | 29 rows",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 154 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 0 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 0 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 73 rows",
            "russell_a14": "Android 14 | com.whatsapp vc 241676004 | 491 rows",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 71 rows",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 14 rows",
            "sharon_a13": "Android 13 | com.whatsapp vc 231278007 | 435 rows",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 788 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Other Participant WA User Name",
                "textColumn": "Message",
                "directionColumn": "Message Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Other Participant WA User Name",
                "sentMessageStaticLabel": "Local User",
                "mediaColumn": "Media"
            }
        },
    },
    "get_whatsapp_group_messages": {
        "name": "WhatsApp - Group Messages",
        "description": "WhatsApp messages in chats whose jid is a group (@g.us) jid (modern msgstore.db schema)",
        "author": "@abrignoni, @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Message Timestamp, Received Timestamp and Final Location Timestamp are blank where the "
                 "stored value is 0 or less. "
                 "Rows are selected by the chat's jid: every message in a chat whose jid ends "
                 "in @g.us. g.us is the server name the third-party open-source client "
                 "whatsmeow gives for group jids (GroupServer, "
                 "https://github.com/tulir/whatsmeow/blob/8b41cfe6d9c487e17858cf00be40e951f575dbe8/types/jid.go#L24); "
                 "no WhatsApp source for it is cited here. On the 12 listed images this "
                 "selects the same rows as message.recipient_count >= 1, which this artifact "
                 "used before. Message Type shows this module's label for message_type 0, 1, "
                 "2, 3, 5, 7, 9 and 16, for which no source is cited here, and for 90 (Call) "
                 "the third-party catalog label WhatsApp - One To One Messages describes; "
                 "other values are shown as stored. A sender keyed by a LID jid (...@lid) is "
                 "matched to wa.db contacts through msgstore.db jid_map when that table "
                 "exists. A sender that matches no contact, or has no WhatsApp name, is shown "
                 "by jid. On outgoing rows Sending Party reads Self and Sending Party JID is "
                 "blank. With no wa.db every message is still reported and incoming senders "
                 "are shown by jid; run on copies of the 12 listed images' msgstore.db with "
                 "wa.db left out, the artifact reported the same number of rows as with it. "
                 "Group JID is the raw_string of the chat's jid row. The conversation view "
                 "groups rows by Conversation Key and uses Conversation Name, the chat's "
                 "subject, as the label. Distinct group jids remain separate conversations "
                 "when their subjects match or are empty. Content, Quoted Sender, Quoted "
                 "Message, Reactions and Media File Hash (as stored) are read as the notes of "
                 "WhatsApp - One To One Messages describe. Each Android user's msgstore.db is "
                 "read, with the wa.db of its own folder. Android User is the user number "
                 "taken from the database's path (data/data is user 0). It is blank when the "
                 "path names no user. Conversation Key is the Android User, a colon and the "
                 "Group JID, so the same chat of two users stays apart in the conversation "
                 "view. It is the JID alone when Android User is blank, and blank when the JID "
                 "is blank. A copy of the database kept from before an app update is not read "
                 "when the same user's live database is present. The run log names the copy "
                 "when it differs from the live database; one that reads the same is left out "
                 "without a log line. No tested run held one that differs; the unit test has "
                 "one. A second user can hold a second account: abrignoni/ALEAPP#443 reports "
                 "one kept by Samsung's Dual Messenger as user 95. When more than one user has "
                 "a database, Media links a file only from the row's own user's storage. A "
                 "file whose path names no user is treated as user 0's. Android User held 0 on "
                 "every row of pixel7a_a14 and sharon_a14. samsungs20_a13 gave no rows. On a "
                 "constructed tree with pixel7a_a14's WhatsApp as user 0 and sharon_a14's as "
                 "user 95, each user gave the rows of its own image.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*', '*/com.whatsapp/databases/wa.db*', '*/WhatsApp/Media/*', '*/com.whatsapp/files/Media/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 7 rows",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 39 rows",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp vc 262907320 | 39 rows",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 0 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 0 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 0 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 156 rows",
            "russell_a14": "Android 14 | com.whatsapp vc 241676004 | 76 rows",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 0 rows",
            "sharon_a13": "Android 13 | com.whatsapp vc 231278007 | 2383 rows",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 4730 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Conversation Name",
                "textColumn": "Message",
                "directionColumn": "Message Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Sending Party",
                "mediaColumn": "Media"
            }
        },
    },
    "get_whatsapp_group_details": {
        "name": "WhatsApp - Group Details",
        "description": "WhatsApp group chats (chats with a subject in msgstore.db other than channels), with the group creator where wa.db records one and the group picture where the app stored one",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Reads msgstore.db's chat table joined to jid, one row per chat that carries "
                 "a subject and whose jid_row_id names a jid row; all 27 chats with a subject "
                 "on the tested images had one. The chat table is read directly rather than "
                 "through chat_view, because chat_view has no jid_row_id column on 7 of the 12 "
                 "tested images (pixel3_a11, pixel3_a12, pixel7a_a14, russell_a14, "
                 "russell_pixel6a_a13, sharon_a13, sharon_a14); on the other 5, reading chat "
                 "gives the same rows as reading chat_view. Chats keyed by a newsletter jid "
                 "(...@newsletter) also carry a subject and are not reported here; WhatsApp - "
                 "Channels reports them. Of the 27 chats with a subject on the tested images, "
                 "18 are newsletter chats (10 on kevin_pocox7_a15, 5 on russell_a14, 3 on "
                 "samsungs20_a13) and the 9 reported are groups (...@g.us). Chat Created "
                 "Timestamp is chat.created_timestamp read as milliseconds since 1970-01-01 "
                 "UTC, blank where the stored value is 0 or less. On all 9 group rows it equalled the timestamp of the chat's earliest "
                 "stored message, a system message (message_type 7, message_system action_type "
                 "11) with from_me=1. What that message records, and whether the value marks "
                 "when the group was created or when the chat was created on this device, was "
                 "not established. Creator JID is wa.db's wa_group_admin_settings.creator_jid "
                 "for the chat's jid. Creator JID held a value on 4 of the 9 group rows and "
                 "was blank for all 5 groups on pixel7a_a14, russell_a14 and sharon_a14. It is "
                 "also blank when wa.db lacks the creator_jid column, as on pixel3_a11, or "
                 "when no wa.db is found (exercised on a constructed database only). Creator "
                 "JID (via jid_map) is the jid that msgstore.db's jid_map links to a Creator "
                 "JID recorded as a LID jid (...@lid). Creator JID (via jid_map) held a value "
                 "on the 3 group rows whose Creator JID is a LID jid (anne_a15, "
                 "hc_pixel8pro_a16, hc_pixel8pro_a17), each a ...@s.whatsapp.net jid, and was "
                 "blank on the other 6. Creator JID (via jid_map) is also blank when "
                 "msgstore.db has no jid_map table (exercised on a constructed database only). "
                 "Creator WA User Name and Creator WA Number come from the wa.db wa_contacts "
                 "row whose jid equals Creator JID (via jid_map) when that holds a value, and "
                 "Creator JID otherwise. Creator WA User Name was blank on 8 of the 9 group "
                 "rows, all but anne_a15, and Creator WA Number was blank on all 9: the "
                 "matching wa_contacts row stores a name and no number on anne_a15, and no "
                 "name or number on hc_pixel8pro_a16, hc_pixel8pro_a17 and sharon_a13. Group "
                 "Picture is the file in com.whatsapp/files/Avatars, in the same app container "
                 "as the msgstore.db read, whose name is the group's jid followed by .j. Group "
                 "Picture was blank on 7 of the 9 group rows and held a value on 2 (sharon_a13 "
                 "and sharon_a14), both JPEG images. The file name is the only link between "
                 "the file and the group; when the file was written is not established. "
                 "Creator WA Profile Picture is the file in the same folder named after "
                 "Creator JID or Creator JID (via jid_map), followed by .j. Creator WA Profile "
                 "Picture was blank on every tested image, because none of the four images "
                 "with a Creator JID holds such a file; the lookup was exercised on "
                 "constructed files only. Each Android user's msgstore.db is read, with the "
                 "wa.db of its own folder. Android User is the user number taken from the "
                 "database's path (data/data is user 0). It is blank when the path names no "
                 "user. A copy of the database kept from before an app update is not read when "
                 "the same user's live database is present. The run log names the copy when it "
                 "differs from the live database; one that reads the same is left out without "
                 "a log line. No tested run held one that differs; the unit test has one. A "
                 "second user can hold a second account: abrignoni/ALEAPP#443 reports one kept "
                 "by Samsung's Dual Messenger as user 95. Android User held 0 on every row of "
                 "pixel7a_a14 and sharon_a14. samsungs20_a13 gave no rows. On a constructed "
                 "tree with pixel7a_a14's WhatsApp as user 0 and sharon_a14's as user 95, each "
                 "user gave the rows of its own image.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*', '*/com.whatsapp/databases/wa.db*',
                  '*/com.whatsapp/files/Avatars/*'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp vc 262907320 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 0 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 0 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 0 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 3 rows",
            "russell_a14": "Android 14 | com.whatsapp vc 241676004 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 0 rows",
            "sharon_a13": "Android 13 | com.whatsapp vc 231278007 | 1 row",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 1 row",
        },
    },
    "get_whatsapp_channels": {
        "name": "WhatsApp - Channels",
        "description": "WhatsApp channels with a row in msgstore.db's newsletter table",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-27",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Reads msgstore.db's newsletter table, one row per channel, joined to the "
                 "channel's chat. Chat Created Timestamp is chat.created_timestamp read as "
                 "milliseconds since 1970-01-01 UTC, blank where it is 0 or less. On the three tested images holding "
                 "channels (kevin_pocox7_a15, russell_a14, samsungs20_a13; 18 channels), each "
                 "channel's earliest stored message was one of two system messages with "
                 "from_me=1 (message_system action_type 132 and 134) carrying that same "
                 "millisecond value, and no message in the channel was older. What those two "
                 "system messages record, and whether the timestamp marks when the channel was "
                 "followed, was not established. Verified (as stored), Membership (as stored) "
                 "and Muted (as stored) are the newsletter table's integers, reported without "
                 "an interpretation. Membership (as stored) and Muted (as stored) each held "
                 "the same value, 1, on all 18 channels. Verified (as stored) held 1 on 15 "
                 "channels and 0 on 3, and held the same value, 1, on all 3 channels of "
                 "samsungs20_a13. Subscriber Count is newsletter.subscribers_count as stored. "
                 "Messages Stored counts the chat's rows in the message table. Newsletter "
                 "chats with no newsletter row are not reported: pixel7a_a14 and sharon_a14 "
                 "each hold 20, with no name, no timestamps and no messages. wa.db lists "
                 "newsletter jids for channels absent from this table (275 newsletter jids on "
                 "kevin_pocox7_a15 against its 10 channels), so a newsletter jid in wa.db does "
                 "not show that the channel was followed. wa.db's wa_newsletter_props, whose "
                 "property names are keyed by a numeric id or a two-letter code, is not "
                 "reported. Each Android user's msgstore.db is read. Android User is the user "
                 "number taken from the database's path (data/data is user 0). It is blank "
                 "when the path names no user. A copy of the database kept from before an app "
                 "update is not read when the same user's live database is present. The run "
                 "log names the copy when it differs from the live database; one that reads "
                 "the same is left out without a log line. No tested run held one that "
                 "differs; the unit test has one. A second user can hold a second account: "
                 "abrignoni/ALEAPP#443 reports one kept by Samsung's Dual Messenger as user "
                 "95. Android User held 0 on every row of samsungs20_a13. pixel7a_a14 and "
                 "sharon_a14 gave no rows. Reading a second user's database was not exercised "
                 "for this artifact: neither image used for the two-user tree holds rows for "
                 "it.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*',),
        "output_types": "standard",
        "artifact_icon": "broadcast",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp vc 262907320 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 10 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 0 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 0 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 0 rows",
            "russell_a14": "Android 14 | com.whatsapp vc 241676004 | 5 rows",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 3 rows",
            "sharon_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 0 rows",
        },
    },
    "get_whatsapp_channel_messages": {
        "name": "WhatsApp - Channel Messages",
        "description": "Messages stored in WhatsApp channel (newsletter) chats",
        "author": "@AlexisBrignoni, Claude, Codex, @G33KF",
        "creation_date": "2026-09-27",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Message Timestamp and Received Timestamp are blank where the stored value is 0 or less. "
                 "Every message in a channel (newsletter) chat in msgstore.db. Channel Name "
                 "comes from the newsletter table, falling back to the chat subject and then "
                 "the jid. On the three tested images holding channel messages "
                 "(kevin_pocox7_a15, russell_a14, samsungs20_a13; 5,217 rows), "
                 "sender_jid_row_id was 0 on every message, so msgstore.db records no author "
                 "and the channel is shown as the sender. Message Direction shows Incoming "
                 "where from_me is 0 and Outgoing where it is 1; the conversation view shows "
                 "Outgoing rows under the label Local User, which does not establish that the "
                 "account posted them. The 36 Outgoing rows on those images were all system "
                 "messages (message_type 7, message_system action_type 132 or 134), two per "
                 "channel, carrying the channel chat's created timestamp; what they record was "
                 "not established. Message Type shows this module's label for message_type 0 "
                 "(Text), 1 (Picture), 2 (Audio), 3 (Video), 5 (Static Location), 7 (System "
                 "Message), 9 (Document) and 16 (Live Location), for which no source is cited "
                 "here, and for 90 (Call) the third-party catalog label WhatsApp - One To One "
                 "Messages describes; other values are reported as stored. Server Message ID "
                 "is newsletter_message.server_message_id and is blank on the 106 rows with no "
                 "newsletter_message row; newsletter_message rows with no message row (one on "
                 "each of the three images) are not reported. Reaction From Me is "
                 "newsletter_message.reaction_from_me and held no value on any tested image. "
                 "Of the 2,276 channel messages with a message_media row, 29 recorded a local "
                 "file path, all on kevin_pocox7_a15, and all 29 render in Media; the others "
                 "record no local file. Media and Local Path To Media held no value on any row "
                 "of russell_a14 or samsungs20_a13. Reaction totals from other followers "
                 "(newsletter_message_reaction) and the channel message search index (the "
                 "message_newsletter_fts tables) are not reported. Each Android user's "
                 "msgstore.db is read. Android User is the user number taken from the "
                 "database's path (data/data is user 0). It is blank when the path names no "
                 "user. Conversation Key is the Android User, a colon and the Channel JID, so "
                 "the same chat of two users stays apart in the conversation view. It is the "
                 "JID alone when Android User is blank, and blank when the JID is blank. A "
                 "copy of the database kept from before an app update is not read when the "
                 "same user's live database is present. The run log names the copy when it "
                 "differs from the live database; one that reads the same is left out without "
                 "a log line. No tested run held one that differs; the unit test has one. A "
                 "second user can hold a second account: abrignoni/ALEAPP#443 reports one kept "
                 "by Samsung's Dual Messenger as user 95. When more than one user has a "
                 "database, Media links a file only from the row's own user's storage. A file "
                 "whose path names no user is treated as user 0's. That was not exercised on "
                 "any image. Android User held 0 on every row of samsungs20_a13. pixel7a_a14 "
                 "and sharon_a14 gave no rows. Reading a second user's database was not "
                 "exercised for this artifact: neither image used for the two-user tree holds "
                 "rows for it.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*', '*/WhatsApp/Media/*', '*/com.whatsapp/files/Media/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp vc 262907320 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 3731 rows",
            "pixel3_a11": "Android 11 | com.whatsapp vc 204815003 | 0 rows",
            "pixel3_a12": "Android 12 | com.whatsapp vc 212020004 | 0 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 0 rows",
            "russell_a14": "Android 14 | com.whatsapp vc 241676004 | 1291 rows",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 195 rows",
            "sharon_a13": "Android 13 | com.whatsapp vc 231278007 | 0 rows",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Channel Name",
                "textColumn": "Message",
                "directionColumn": "Message Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Channel Name",
                "sentMessageStaticLabel": "Local User",
                "mediaColumn": "Media"
            }
        },
    },
    "get_whatsapp_user_profile": {
        "name": "WhatsApp - User Profile",
        "description": "Values of eight keys in WhatsApp's shared_prefs XML files, one row per shared_prefs folder",
        "author": "@abrignoni, @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per com.whatsapp shared_prefs folder; the data/data, data/user/0 and "
                 "data_mirror views of one folder are read once. Name is the push_name key, User "
                 "Status my_current_status, Country Code cc, Mobile Number ph and Version version, "
                 "each as stored in com.whatsapp_preferences_light.xml or startup_prefs.xml of that "
                 "folder. Where both files of a folder hold a value for a key, the one in "
                 "com.whatsapp_preferences_light.xml is shown; on the 12 images listed for WhatsApp "
                 "- Contacts no key was held by both files, and pixel3_a11 and pixel3_a12 hold only "
                 "com.whatsapp_preferences_light.xml. Source Files names the files read for the "
                 "row. Values from two folders are not combined; none of those 12 images holds two "
                 "folders, so that case was exercised on constructed files only. "
                 "The five keys above are read from string entries only. The three Registration Screen "
                 "columns are the country_code, phone_number and verification_state keys under "
                 "com.whatsapp.registration.RegisterPhone in register_phone_prefs.xml of that folder "
                 "(string or int entries), as stored: the number the registration screen kept, which by "
                 "itself does not show that registration completed or that the number belongs to the "
                 "device user. Of the images listed here only pixel7a_a14 holds register_phone_prefs.xml; "
                 "there the registration screen number equalled cc and ph, and it was also seen on a private "
                 "sample. The verification_state values are not interpreted.",
        "paths": ('*/com.whatsapp/shared_prefs/com.whatsapp_preferences_light.xml',
                  '*/com.whatsapp/shared_prefs/startup_prefs.xml',
                  '*/com.whatsapp/shared_prefs/register_phone_prefs.xml'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp vc 252573000 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp vc 262307413 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp vc 252674000 | 1 row",
            "pixel7a_a14": "Android 14 | com.whatsapp vc 241481004 | 1 row",
            "samsungs20_a13": "Android 13 | com.whatsapp vc 253776000 | 1 row",
            "sharon_a14": "Android 14 | com.whatsapp vc 241676004 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp vc 231278007 | 1 row",
        },
    },
    "get_whatsapp_disappearing_mode": {
        "name": "WhatsApp - Default Disappearing Messages Timer",
        "description": "disappearing_mode_duration_int and disappearing_mode_timestamp from WhatsApp's "
                       "shared_prefs disappearing_mode_prefs.xml, one row per shared_prefs folder",
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-11-05",
        "last_update_date": "2026-11-06",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per com.whatsapp shared_prefs folder holding disappearing_mode_prefs.xml; "
                 "the data/data, data/user/0 and data_mirror views of one folder are read once. "
                 "Duration (seconds) is disappearing_mode_duration_int as stored; the seconds unit is "
                 "taken from the match between the help center's timer options and the counts 86400, "
                 "604800 and 7776000. Timer names that value as one of the durations WhatsApp's help "
                 "center lists for its Default message timer, which applies to new individual chats: "
                 "0 Off, 86400 24 hours, 604800 7 days, 7776000 90 days; any other whole number reads "
                 "Unrecognised with the seconds shown, and a value that is not a whole number leaves "
                 "Timer blank. "
                 "Timestamp is disappearing_mode_timestamp read as milliseconds since 1970-01-01 UTC "
                 "and is shown blank when 0. On every image listed in sample_data both keys held 0, "
                 "so on each row Timestamp is blank, Duration (seconds) is 0 and Timer reads Off; "
                 "the labels other than Off, the seconds unit of Duration, the millisecond unit of "
                 "Timestamp and what the timestamp records "
                 "were not exercised on them. That this file holds the Default message timer is read "
                 "from the key names and the help center, not shown on a listed image. Other keys in "
                 "the file and per-chat timer settings are not reported here. A file that cannot be "
                 "parsed, or holds neither key, is logged and gives no row; a missing key is shown "
                 "blank and does not show the timer was off.",
        "paths": ('*/com.whatsapp/shared_prefs/disappearing_mode_prefs.xml',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "anne_a15": "Android 15 | com.whatsapp | 1 row (duration 0)",
            "hc_pixel8pro_a16": "Android 16 | com.whatsapp | 1 row (duration 0)",
            "hc_pixel8pro_a17": "Android 17 | com.whatsapp | 1 row (duration 0)",
            "kevin_pocox7_a15": "Android 15 | com.whatsapp | 1 row (duration 0)",
            "pixel7a_a14": "Android 14 | com.whatsapp | 1 row (duration 0)",
            "russell_pixel6a_a13": "Android 13 | com.whatsapp | 1 row (duration 0)",
            "samsungs20_a13": "Android 13 | com.whatsapp | 1 row (duration 0)",
            "sharon_a14": "Android 14 | com.whatsapp | 1 row (duration 0)",
        },
    },
    "get_whatsapp_lid_map": {
        "name": "WhatsApp - LID Map",
        "description": "The phone-number jid msgstore.db's jid_map links to each LID jid (...@lid), with the wa.db WhatsApp name of that contact",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-22",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per jid_map row, in lid_row_id order: LID JID is the jid of lid_row_id, Phone JID "
                 "the jid of jid_row_id. Phone JID is this module's name for that jid; on pixel7a_a14 all 1,701 "
                 "are numeric @s.whatsapp.net jids, and no WhatsApp source for the name is cited here. WhatsApp "
                 "Name is the wa_name of the wa.db wa_contacts rows whose jid is Phone JID; when several rows "
                 "match, their distinct names are joined with a comma. It is empty without wa.db, without such a "
                 "row, or when the row holds no wa_name. A side whose jid row is gone reads 'no jid row' and the "
                 "stored row id. A msgstore.db without a jid_map table gives no row. WhatsApp - Call Logs, One To "
                 "One Messages, Group Messages and Group Details match a LID jid through the same table; this "
                 "artifact lists the links themselves. Of the images listed here only pixel7a_a14 has jid_map "
                 "rows. Each Android user's msgstore.db is read with the wa.db of its own folder, and copies of "
                 "one database under several storage views give their shared rows once. A msgstore.db goes to the "
                 "source paths once it gave rows, and its wa.db once it filled a WhatsApp Name.",
        "paths": ('*/com.whatsapp/databases/msgstore.db*', '*/com.whatsapp/databases/wa.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "link",
        "sample_data": {
            "hickman_a13": "Android 13 | com.whatsapp | 0 rows",
            "pixel3_a11": "Android 11 | com.whatsapp | 0 rows",
            "pixel3_a12": "Android 12 | com.whatsapp | 0 rows",
            "pixel7a_a14": "Android 14 | com.whatsapp | 1701 rows",
        },
    },
    "get_whatsapp_profile_photos": {
        "name": "WhatsApp - Profile Photos",
        "description": "Profile photos WhatsApp keeps in files/Avatars for contacts, groups, channels and the local account",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-06",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per file under com.whatsapp/files/Avatars whose name ends in .j; the data/data, "
                 "data/user/0 and data_mirror views of one file are read once, and a second Android user's "
                 "folder gives its own rows. The file name is the JID the photo belongs to, followed by .j; "
                 "me.j is reported as the local account (JID me as stored, Kind Own). Kind is read from the JID "
                 "suffix: s.whatsapp.net Contact, g.us Group, newsletter Channel, other suffixes as stored. "
                 "The files are the app's cached copies: a photo the contact changed or removed later may "
                 "still be here, and when a file was written is not established. On pixel7a_a14 the 42 files "
                 "were 38 contacts, 3 channels and me.j; hickman_a13 and pixel3_a12 hold one contact photo "
                 "each, in two and three storage views. Also seen on a private sample.",
        "paths": ('*/com.whatsapp/files/Avatars/*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "image",
        "sample_data": {
            "hickman_a13": "Android 13 | com.whatsapp | 1 row",
            "pixel3_a11": "Android 11 | com.whatsapp | 0 rows",
            "pixel3_a12": "Android 12 | com.whatsapp | 1 row",
            "pixel7a_a14": "Android 14 | com.whatsapp | 42 rows",
        },
    },
}

import base64
import datetime
import os
import re
import sqlite3
from xml.parsers.expat import ExpatError

import xmltodict

from scripts.ilapfuncs import artifact_processor, attach_sqlite_db_readonly, open_sqlite_db_readonly, check_in_media, \
    logfunc, is_sqlite_sidecar
from scripts.artifacts.storagePathViews import (android_user, canonical_path, snapshot_key,
                                                unique_files, union_view_rows, user_files)

# Re-used location columns shared by the one-to-one and group message queries.
_LOCATION_HEADERS = ('Shared Latitude/Starting Latitude (Live Location)',
                     'Shared Longitude/Starting Longitude (Live Location)',
                     'Duration Live Location Shared (Seconds)', 'Final Live Latitude',
                     'Final Live Longitude')

# What the message tables beside message record of each message, after Message Type.
_CONTENT_HEADERS = ('Content', 'Quoted Sender', 'Quoted Message', 'Reactions', 'Media File Hash (as stored)')
_NO_CONTENT = ('',) * len(_CONTENT_HEADERS)

# The label ANDROID_MESSAGE_TYPE of the third-party b16f00t/whapa gives message_type 90 (libs/whacodes.py:103
# at c17ca34e570411280fa2ccd3db0b08394da246b3); no WhatsApp source.
_TYPE_LABELS = {90: 'Call'}

_MESSAGE_TYPE_CASE = '''CASE
        WHEN message.message_type=0 THEN "Text"
        WHEN message.message_type=1 THEN "Picture"
        WHEN message.message_type=2 THEN "Audio"
        WHEN message.message_type=3 THEN "Video"
        WHEN message.message_type=5 THEN "Static Location"
        WHEN message.message_type=7 THEN "System Message"
        WHEN message.message_type=9 THEN "Document"
        WHEN message.message_type=16 THEN "Live Location"
        ''' + ''.join(f'WHEN message.message_type={k} THEN "{v}"\n        ' for k, v in _TYPE_LABELS.items()) + '''ELSE message.message_type
        END'''

# message_system.action_type and call_log.call_result as third-party catalogs read them, not a WhatsApp
# source, for the values seen on hickman_a13 and pixel7a_a14 only. W: SYSTEM_ACTION_TYPE and CALL_RESULT of
# b16f00t/whapa libs/whacodes.py at c17ca34e570411280fa2ccd3db0b08394da246b3; U: determine_metadata in
# Whatsapp_Chat_Exporter/utility.py and A: _construct_call_description in android_handler.py of
# KnugiHK/WhatsApp-Chat-Exporter at 66e0161d5388b20b12503598808cc51fa0280a59.
_ACTION_LABELS = {
    4: 'contact added to the group or broadcast list',  # W:170, U:653
    5: 'participant left the group',  # W:171, U:655
    11: 'group or community created',  # W:174, U:674
    12: 'contact added to the group or community',  # W:175, U:676
    14: 'user removed from the group or community',  # W:176, U:680
    15: 'group admin assigned',  # W:177, U:682
    20: 'joined through an invite link',  # U:691
    67: 'end-to-end encryption notice (start of the chat)',  # W:186, U:721
    129: "the sender is not in the user's contacts",  # W:194
}
_CALL_RESULTS = {5: 'answered'}  # W:211, A:1064


def _str_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S').replace(
            tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return ''


def _find(files_found, suffix):
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if file_found.endswith(suffix):
            return file_found
    return ''


def _media(file_path):
    if not file_path:
        return ''
    ref = check_in_media(str(file_path), name=os.path.basename(str(file_path)))
    return ref or ''


_MEDIA_USER = re.compile(r'(?:^|/)(?:(?:user)?data/media|storage/emulated|emulated)/(\d+)/')


def _after_media(path):
    """The part of a path after its Media/ folder, the form msgstore.db stores file_path in, or None."""
    _before, marker, rest = ('/' + str(path).replace('\\', '/')).partition('/Media/')
    return rest if marker else None


class _Store:
    """One Android user's database: the files of its app folder, and that user's media."""

    def __init__(self, files, media=None):
        self.files = files
        self._media = media

    def media(self, stored_path):
        """The media reference for a file_path value of this store.

        media is None when the extraction holds one store. With several, two accounts can hold
        different files of the same name, so only this user's file is linked.
        """
        if self._media is None or not stored_path:
            return _media(stored_path)
        return _media(self._media.get(_after_media(stored_path), ''))


def _user_media(context, user):
    """{path after Media/: staged file} of the shared storage and app folders of one Android user.

    A path that names no user, such as sdcard/, is taken as user 0's and gives way to one that does.
    """
    named, unnamed = {}, {}
    for path in unique_files(context):
        relative = context.get_relative_path(path).replace('\\', '/')
        rest = _after_media(relative)
        if not rest or os.path.isdir(path):
            continue
        match = _MEDIA_USER.search(relative)
        owner = match.group(1) if match else android_user(relative)
        if owner == user:
            named.setdefault(rest, path)
        elif not owner and user == '0':
            unnamed.setdefault(rest, path)
    return {**unnamed, **named}


def _app_files(path, keys):
    """The files of the app folder holding the database at path.

    A file the extraction holds only under another path of the same folder (data/data and
    data/user/0 are one) is added after those beside the database. keys is {file: canonical key}.
    """
    folder = os.path.dirname(os.path.dirname(path)) + os.sep
    files = [item for item in keys if item.startswith(folder)]
    held = {keys[item] for item in files}
    app = keys[path].rsplit('/', 2)[0] + '/'
    return files + [item for item, key in keys.items() if key.startswith(app) and key not in held]


def read_stores(context, name, reader, chat=None):
    """Run reader once per database called name, one per Android user, and add an Android User column.

    A second user holds its own copy of the app: a work profile, a Secure Folder or Samsung's Dual
    Messenger. Taking the first match reported one account and left the others out. The reader takes a
    _Store and returns (headers, rows, source path); with no database it gets one empty _Store.
    chat names the column holding the chat's JID: a Conversation Key column then keeps the same chat
    of two users apart in LAVA's conversation view.
    """
    stores, copies = [], []
    for path, user in user_files(context, name):
        live_key = snapshot_key(context.get_relative_path(path))
        (stores if live_key is None else copies).append((path, user, live_key))
    live = {canonical_path(context.get_relative_path(path))[0] for path, _user, _key in stores}
    for path, _user, live_key in copies:
        if live_key in live:
            logfunc(f'WhatsApp: a {name} copy from before an app update was not read because the live database was read. Copy: '
                    f'{context.get_relative_path(path)}')
        else:
            stores.append((path, live_key.split('\x00')[1].partition(':')[2], live_key))
    keys = {str(path): canonical_path(context.get_relative_path(path))[0] for path in context.get_files_found()}
    headers, data_list, sources = (), [], []
    for path, user, _key in stores:
        store = _Store(_app_files(path, keys), _user_media(context, user) if len(stores) > 1 else None)
        db = open_sqlite_db_readonly(path)
        if db is None:
            logfunc(f'WhatsApp: {name} could not be opened: {context.get_relative_path(path)}')
            continue
        sources.append(path)
        try:
            # The readers take a database they cannot read for one with other tables, so test it here.
            db.execute('SELECT name FROM sqlite_master').fetchall()
            headers, rows, _source = reader(store)
        except sqlite3.Error as ex:
            logfunc(f'WhatsApp: {name} not read from {context.get_relative_path(path)}: {ex}')
            continue
        finally:
            db.close()
        if chat:
            at = headers.index(chat)
            rows = [tuple(row) + (f'{user}:{row[at]}' if user and row[at] else row[at],) for row in rows]
        data_list.extend(tuple(row) + (user,) for row in rows)
    headers = headers or reader(_Store([]))[0]
    return (tuple(headers) + (('Conversation Key',) if chat else ()) + ('Android User',), data_list,
            '\n'.join(sources))


def _open_msgstore(files_found):
    """Open msgstore.db with wa.db attached as wadb (when present)."""
    msg = _find(files_found, 'msgstore.db')
    wa = _find(files_found, 'wa.db')
    if not msg:
        return None, None, '', ''
    db = open_sqlite_db_readonly(msg)
    cursor = db.cursor()
    if wa:
        try:
            cursor.execute(attach_sqlite_db_readonly(wa, 'wadb'))
        except sqlite3.Error:
            pass
    return db, cursor, msg, wa


def _run(cursor, sql):
    try:
        cursor.execute(sql)
        return cursor.fetchall()
    except sqlite3.Error as exc:
        logfunc(f'WhatsApp: query not run against this database schema, no rows read: {exc}')
        return []


def _has_table(cursor, name):
    try:
        cursor.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,))
        return cursor.fetchone() is not None
    except sqlite3.Error:
        return False


def _avatars(files_found, msgstore):
    """Map file name to path for files/Avatars in the same app container as msgstore."""
    marker = '/databases/msgstore.db'
    msgstore = str(msgstore).replace('\\', '/')
    if not msgstore.endswith(marker):
        return {}
    folder = msgstore[:-len(marker)] + '/files/Avatars/'
    avatars = {}
    for file_found in files_found:
        path = str(file_found)
        rest = path.replace('\\', '/')
        if rest.startswith(folder) and '/' not in rest[len(folder):] and not os.path.isdir(path):
            avatars[rest[len(folder):]] = path
    return avatars


def _has_column(cursor, schema, table, column):
    try:
        return column in [row[1] for row in cursor.execute(f'PRAGMA {schema}.table_info({table})')]
    except sqlite3.Error:
        return False


def _contact_jid(cursor, jid_alias):
    """Return (joins, expression) giving the jid to match wa_contacts.jid against.

    Newer msgstore.db files can key a 1:1 chat or a group sender by a LID jid
    (``...@lid``), while wa_contacts.jid holds the ``...@s.whatsapp.net`` form.
    msgstore.db's jid_map table links the two jid rows (lid_row_id -> jid_row_id).
    When jid_map is absent (older databases) the jid's own raw_string is used.
    """
    if not _has_table(cursor, 'jid_map'):
        return '', f'{jid_alias}.raw_string'
    joins = f'''LEFT JOIN jid_map ON jid_map.lid_row_id={jid_alias}._id
        LEFT JOIN jid AS mapped_jid ON mapped_jid._id=jid_map.jid_row_id'''
    return joins, f'COALESCE(mapped_jid.raw_string, {jid_alias}.raw_string)'


def _wa_contacts(cursor):
    """The wa_contacts table expression for a join, usable when wa.db is absent.

    wa_contacts lives in wa.db, attached as wadb. With no wa.db attached, a join on the bare
    table name made the whole query fail, so no row was read. An empty stand-in with the same
    columns lets the LEFT JOIN run and leaves the contact columns NULL.
    """
    if not _has_column(cursor, 'wadb', 'wa_contacts', 'jid'):
        return '(SELECT NULL AS jid, NULL AS wa_name, NULL AS rowid WHERE 0) AS wa_contacts'
    if not _has_column(cursor, 'wadb', 'wa_contacts', 'wa_name'):
        return '(SELECT jid, NULL AS wa_name, rowid FROM wadb.wa_contacts) AS wa_contacts'
    return 'wadb.wa_contacts AS wa_contacts'


def _ms_to_utc(value):
    """A millisecond Unix time as a UTC datetime; 0, empty or non-integer values give None."""
    if not isinstance(value, int) or value <= 0:
        return None
    return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(milliseconds=value)


def _call_text(video, duration, result):
    """'Voice call' or 'Video call' (A:1053), the duration as call_log stores it and the result as the catalogs
    read it."""
    parts = [{0: 'Voice call', 1: 'Video call'}.get(video, 'Call')]
    if isinstance(duration, int):
        parts.append(f'duration {duration // 3600:02}:{duration % 3600 // 60:02}:{duration % 60:02}')
    if result is not None:
        parts.append(f'{_CALL_RESULTS[result]} (call result {result})' if result in _CALL_RESULTS
                     else f'call result {result} (as stored)')
    return ', '.join(parts)


def _contents(connection):
    """{message _id: the _CONTENT_HEADERS values}: what the row was (calls, system events and the rows of
    each message_system_<name> table), the message_quoted sender and text, the message_add_on_reaction
    reactions in add-on time order and message_media.file_hash as stored (a BLOB as base64). A table the
    database lacks contributes nothing."""
    tables = {n for (n,) in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    out, quotes, reactions, hashes = {}, {}, {}, {}

    def add(row_id, text):
        out.setdefault(row_id, []).append(text)

    # A call in the chat: audio or video and the duration as call_log stores them, the result as the
    # catalogs read it; a call_log row that is gone is said so.
    if {'message_call_log', 'call_log'} <= tables:
        for row_id, found, video, duration, result in connection.execute(
                'SELECT x.message_row_id, c._id, c.video_call, c.duration, c.call_result FROM message_call_log x '
                'LEFT JOIN call_log c ON c._id = x.call_log_row_id'):
            add(row_id, _call_text(video, duration, result) if found is not None
                else 'Call: call_log holds no row with its call_log_row_id')

    def sender(alias):
        """(from_me, sender jid) select expressions for a row of message_quoted or message_add_on, and its joins:
        the sender jid, else the chat's jid when that is not a group, broadcast or channel (a one-to-one chat
        stores no sender for the other party)."""
        return (f"{alias}.from_me, COALESCE(sj.raw_string, CASE WHEN cj.raw_string NOT LIKE '%@g.us' "
                "AND cj.raw_string NOT LIKE '%@broadcast' AND cj.raw_string NOT LIKE '%@newsletter' "
                "THEN cj.raw_string END)",
                f' LEFT JOIN jid sj ON sj._id = {alias}.sender_jid_row_id'
                f' LEFT JOIN chat ch ON ch._id = {alias}.chat_row_id LEFT JOIN jid cj ON cj._id = ch.jid_row_id')

    def who(from_me, jid):
        return 'Self' if from_me == 1 else str(jid or '')

    if 'message_system' in tables:
        for row_id, action in connection.execute('SELECT message_row_id, action_type FROM message_system'):
            add(row_id, f'System event: {_ACTION_LABELS[action]} (action type {action})' if action in _ACTION_LABELS
                else f'System event, action type {action} (as stored)')
    # The event's details as WhatsApp's own message_system_<name> tables store them, each read whole: no
    # table is given a meaning of its own.
    jids = dict(connection.execute('SELECT _id, raw_string FROM jid')) if 'jid' in tables else {}
    for table in sorted(t for t in tables if t.startswith('message_system_')):
        cols = [c[1] for c in connection.execute(f'PRAGMA table_info("{table}")') if c[1] not in ('message_row_id', '_id')]
        details = {}
        for row in connection.execute(f'SELECT message_row_id, {", ".join(cols)} FROM {table} ORDER BY rowid'):
            shown = {}
            for column, value in zip(cols, row[1:]):
                if value in (None, '', b''):
                    continue
                if column.endswith(('_jid_row_id', '_lid_row_id')):
                    column = column[:-7]
                    value = jids[value] if value in jids else f'{value} (not in jid)'
                shown[column] = f'{len(value)} bytes' if isinstance(value, bytes) else str(value)
            if shown:
                details.setdefault(row[0], []).append(shown)
        for row_id, rows in details.items():
            keys = list(dict.fromkeys(k for r in rows for k in r))
            text = (f'{keys[0]} ' + ', '.join(r[keys[0]] for r in rows) if len(keys) == 1
                    else ' / '.join(', '.join(f'{k} {v}' for k, v in r.items()) for r in rows))
            add(row_id, f"{table[len('message_system_'):]}: {text}")
    if 'message_quoted' in tables:
        party, joins = sender('q')
        for row_id, from_me, jid, text, kind in connection.execute(
                f'SELECT q.message_row_id, {party}, q.text_data, q.message_type FROM message_quoted q' + joins):
            label = _TYPE_LABELS.get(kind, f'message type {kind}') if kind is not None else 'no text'
            quotes[row_id] = (who(from_me, jid), str(text) if text not in (None, '') else f'[{label}]')
    if {'message_add_on_reaction', 'message_add_on'} <= tables:
        party, joins = sender('a')
        for parent, reaction, from_me, jid in connection.execute(
                f'SELECT a.parent_message_row_id, r.reaction, {party} FROM message_add_on_reaction r '
                'JOIN message_add_on a ON a._id = r.message_add_on_row_id' + joins + ' ORDER BY a.timestamp, a._id'):
            if reaction not in (None, ''):
                reactions.setdefault(parent, []).append(f'{reaction} {who(from_me, jid)}'.strip())
    if 'message_media' in tables:
        for row_id, digest in connection.execute('SELECT message_row_id, file_hash FROM message_media'):
            if digest not in (None, '', b''):
                hashes[row_id] = base64.b64encode(digest).decode() if isinstance(digest, bytes) else str(digest)
    return {k: ('; '.join(out.get(k, ())),) + quotes.get(k, ('', '')) + ('; '.join(reactions.get(k, ())),
                                                                       hashes.get(k, ''))
            for k in set(out) | set(quotes) | set(reactions) | set(hashes)}


def _message_contents(db):
    """_contents of msgstore.db, empty when its tables cannot be read."""
    try:
        return _contents(db)
    except sqlite3.Error as exc:
        logfunc(f'WhatsApp: message content columns not read: {exc}')
        return {}


def _whatsapp_contacts(store):
    files_found = store.files
    source = _find(files_found, 'wa.db')
    data_list = []
    if source:
        db = open_sqlite_db_readonly(source)
        cursor = db.cursor()
        # wa_name is present on every tested wa.db; an older one without it still reports its rows.
        wa_name = 'WC.wa_name' if _has_column(cursor, 'main', 'wa_contacts', 'wa_name') else 'NULL'
        status = 'WC.status' if _has_column(cursor, 'main', 'wa_contacts', 'status') else 'NULL'
        status_ts = ('WC.status_timestamp' if _has_column(cursor, 'main', 'wa_contacts', 'status_timestamp')
                     else 'NULL')
        rows = _run(cursor, f'''
        SELECT
            CASE
                WHEN WC.given_name IS NULL AND WC.family_name IS NULL AND WC.display_name IS NULL THEN WC.jid
                WHEN WC.given_name IS NULL AND WC.family_name IS NULL THEN WC.display_name
                WHEN WC.given_name IS NULL THEN WC.family_name
                WHEN WC.family_name IS NULL THEN WC.given_name
                ELSE WC.given_name || " " || WC.family_name
            END,
            {wa_name},
            jid,
            WC.number,
            {status},
            {status_ts}
        FROM wa_contacts AS WC
        WHERE WC.jid NOT LIKE '%@newsletter' AND WC.jid <> 'status@broadcast'
        ''')
        for row in rows:
            data_list.append((_ms_to_utc(row[5]), row[0], row[1], row[2], row[3], row[4]))
        skipped = _run(cursor, '''
        SELECT SUM(jid LIKE '%@newsletter'), SUM(jid = 'status@broadcast') FROM wa_contacts
        ''')
        if skipped and any(skipped[0]):
            logfunc(f'WhatsApp - Contacts: not reported {skipped[0][0] or 0} channel (@newsletter) '
                    f'and {skipped[0][1] or 0} status@broadcast wa_contacts rows')
        db.close()

    data_headers = (('Status Timestamp', 'datetime'), 'Name', 'WhatsApp Name', 'JID', 'Number', 'Status Text')
    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_contacts(context):
    return read_stores(context, 'wa.db', _whatsapp_contacts)


def _whatsapp_call_logs(store):
    files_found = store.files
    db, cursor, source, _wa = _open_msgstore(files_found)
    data_list = []
    if db:
        lid_joins, contact_jid = _contact_jid(cursor, 'jid')
        contacts = _wa_contacts(cursor)
        rows = _run(cursor, f'''
        SELECT
            CASE WHEN call_log.timestamp > 0 THEN datetime(call_log.timestamp/1000,'unixepoch') END,
            CASE WHEN call_log.timestamp > 0
                THEN datetime((call_log.timestamp/1000 + call_log.duration),'unixepoch') END,
            strftime('%H:%M:%S', call_log.duration ,'unixepoch'),
            chat.subject,
            CASE WHEN call_log.from_me=0 THEN "Incoming" WHEN call_log.from_me=1 THEN "Outgoing" END,
            CASE WHEN call_log.from_me=1 THEN "Self" ELSE COALESCE(NULLIF(wa_contacts.wa_name, ''), {contact_jid}) END,
            CASE WHEN call_log.from_me=1 THEN "" ELSE COALESCE(wa_contacts.jid, {contact_jid}) END,
            CASE WHEN call_log.video_call=0 THEN "Audio" WHEN call_log.video_call=1 THEN "Video" END
        FROM call_log
        LEFT JOIN jid ON jid._id=call_log.jid_row_id
        {lid_joins}
        LEFT JOIN {contacts} ON wa_contacts.jid={contact_jid}
        LEFT JOIN chat ON chat.jid_row_id=call_log.group_jid_row_id
        ORDER BY call_log.timestamp ASC
        ''')
        for row in rows:
            data_list.append((_str_to_utc(row[0]), _str_to_utc(row[1]), row[2], row[3], row[4],
                              row[5], row[6], row[7]))
        db.close()

    data_headers = (('Call Start Timestamp', 'datetime'), ('Start Plus Duration (calculated)', 'datetime'),
                    'Call Duration', 'Group Name', 'Call Direction', 'Caller', 'Caller JID',
                    'Call Type')
    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_call_logs(context):
    return read_stores(context, 'msgstore.db', _whatsapp_call_logs)


def _whatsapp_messages(store):
    files_found = store.files
    db, cursor, source, _wa = _open_msgstore(files_found)
    data_list = []
    data_headers = (('Message Timestamp', 'datetime'), ('Received Timestamp', 'datetime'),
                    'Key Remote JID', 'Recipients', 'Direction', 'Message', 'Group Sender', 'Attachment')
    if db:
        if not _has_column(cursor, 'main', 'messages', 'data'):
            logfunc('WhatsApp - Messages: skipped modern or unsupported msgstore schema; '
                    'this artifact requires the legacy messages.data column')
            db.close()
            return data_headers, data_list, source
        # Read from the messages table itself. The query used to start from wa.db's wa_contacts
        # with an inner join, so no row was read without a wa.db and a message whose
        # key_remote_jid had no wa_contacts row was left out. wa_contacts supplied no column.
        groups = '(SELECT NULL AS gjid, NULL AS recipients WHERE 0)'
        if _has_table(cursor, 'group_participants'):
            groups = '''(SELECT gjid, group_concat(CASE WHEN jid == "" THEN NULL ELSE jid END) AS recipients
                FROM group_participants GROUP BY gjid)'''
        rows = _run(cursor, f'''
        SELECT
            CASE WHEN messages.timestamp > 0 THEN datetime(messages.timestamp/1000,'unixepoch') END,
            CASE WHEN messages.received_timestamp > 0
                THEN datetime(messages.received_timestamp/1000,'unixepoch') END,
            messages.key_remote_jid,
            CASE WHEN groups.recipients IS NULL THEN messages.key_remote_jid
                ELSE groups.recipients END,
            CASE key_from_me WHEN 0 THEN "Incoming" WHEN 1 THEN "Outgoing" END,
            messages.data,
            CASE WHEN messages.remote_resource IS NULL THEN messages.key_remote_jid
                ELSE messages.remote_resource END,
            messages.media_url
        FROM messages
        LEFT JOIN {groups} AS groups ON groups.gjid = messages.key_remote_jid
        WHERE messages.key_remote_jid <> '-1'
        ORDER BY messages.timestamp ASC, messages._id ASC
        ''')
        for row in rows:
            data_list.append((_str_to_utc(row[0]), _str_to_utc(row[1]), row[2], row[3], row[4],
                              row[5], row[6], row[7]))
        db.close()

    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_messages(context):
    return read_stores(context, 'msgstore.db', _whatsapp_messages)


def _whatsapp_one_to_one_messages(store):
    files_found = store.files
    db, cursor, source, _wa = _open_msgstore(files_found)
    data_list = []
    if db:
        lid_joins, contact_jid = _contact_jid(cursor, 'jid')
        contacts = _wa_contacts(cursor)
        rows = _run(cursor, f'''
        SELECT
            CASE WHEN message.timestamp > 0 THEN datetime(message.timestamp/1000,'unixepoch') END,
            CASE WHEN message.received_timestamp > 0
                THEN datetime(message.received_timestamp/1000,'unixepoch') END,
            COALESCE(NULLIF(wa_contacts.wa_name, ''), {contact_jid}),
            CASE WHEN message.from_me=0 THEN COALESCE(wa_contacts.jid, {contact_jid}) ELSE "" END,
            CASE WHEN message.from_me=0 THEN "Incoming" WHEN message.from_me=1 THEN "Outgoing" END,
            ''' + _MESSAGE_TYPE_CASE + f''',
            message.text_data,
            message_media.file_path,
            message_media.file_size,
            message_location.latitude,
            message_location.longitude,
            message_location.live_location_share_duration,
            message_location.live_location_final_latitude,
            message_location.live_location_final_longitude,
            CASE WHEN message_location.live_location_final_timestamp > 0
                THEN datetime(message_location.live_location_final_timestamp/1000,'unixepoch') END,
            COALESCE(wa_contacts.jid, {contact_jid}),
            message._id
        FROM message
        JOIN chat ON chat._id=message.chat_row_id
        JOIN jid ON jid._id=chat.jid_row_id
        {lid_joins}
        LEFT JOIN message_media ON message_media.message_row_id=message._id
        LEFT JOIN message_location ON message_location.message_row_id=message._id
        LEFT JOIN {contacts} ON wa_contacts.jid={contact_jid}
        WHERE COALESCE(jid.raw_string, '') NOT LIKE '%@g.us'
            AND COALESCE(jid.raw_string, '') NOT LIKE '%@newsletter'
        ORDER BY message.timestamp ASC
        ''')
        contents = _message_contents(db)
        for row in rows:
            data_list.append((_str_to_utc(row[0]), _str_to_utc(row[1]), _str_to_utc(row[14]),
                              row[4], row[2], row[6], store.media(row[7]), row[3],
                              row[5]) + contents.get(row[16], _NO_CONTENT)
                             + (row[7], row[8], row[9], row[10], row[11],
                                row[12], row[13], row[15]))
        db.close()

    data_headers = (('Message Timestamp', 'datetime'), ('Received Timestamp', 'datetime'),
                    ('Final Location Timestamp', 'datetime'), 'Message Direction',
                    'Other Participant WA User Name', 'Message', ('Media', 'media'),
                    'Sending Party JID', 'Message Type') + _CONTENT_HEADERS + ('Local Path To Media',
                    'Media File Size') + _LOCATION_HEADERS + ('Other Participant JID',)
    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_one_to_one_messages(context):
    return read_stores(context, 'msgstore.db', _whatsapp_one_to_one_messages,
                       'Other Participant JID')


def _whatsapp_group_messages(store):
    files_found = store.files
    db, cursor, source, _wa = _open_msgstore(files_found)
    data_list = []
    if db:
        lid_joins, contact_jid = _contact_jid(cursor, 'jid')
        contacts = _wa_contacts(cursor)
        rows = _run(cursor, f'''
        SELECT
            CASE WHEN message.timestamp > 0 THEN datetime(message.timestamp/1000,'unixepoch') END,
            CASE WHEN message.received_timestamp > 0
                THEN datetime(message.received_timestamp/1000,'unixepoch') END,
            chat.subject,
            CASE WHEN message.from_me=1 THEN "Self" ELSE COALESCE(NULLIF(wa_contacts.wa_name, ''), {contact_jid}) END,
            CASE WHEN message.from_me=0 THEN COALESCE(wa_contacts.jid, {contact_jid}) ELSE "" END,
            CASE WHEN message.from_me=0 THEN "Incoming" WHEN message.from_me=1 THEN "Outgoing" END,
            ''' + _MESSAGE_TYPE_CASE + f''',
            message.text_data,
            message_media.file_path,
            message_media.file_size,
            message_location.latitude,
            message_location.longitude,
            message_location.live_location_share_duration,
            message_location.live_location_final_latitude,
            message_location.live_location_final_longitude,
            CASE WHEN message_location.live_location_final_timestamp > 0
                THEN datetime(message_location.live_location_final_timestamp/1000,'unixepoch') END,
            chat_jid.raw_string,
            message._id
        FROM message
        JOIN chat ON chat._id=message.chat_row_id
        JOIN jid AS chat_jid ON chat_jid._id=chat.jid_row_id
        LEFT JOIN jid ON jid._id=message.sender_jid_row_id
        {lid_joins}
        LEFT JOIN message_media ON message_media.message_row_id=message._id
        LEFT JOIN message_location ON message_location.message_row_id=message._id
        LEFT JOIN {contacts} ON wa_contacts.jid={contact_jid}
        WHERE chat_jid.raw_string LIKE '%@g.us'
        ORDER BY message.timestamp ASC, message.rowid, chat.rowid, jid.rowid, message_media.rowid,
            message_location.rowid, wa_contacts.rowid
        ''')
        contents = _message_contents(db)
        for row in rows:
            data_list.append((_str_to_utc(row[0]), _str_to_utc(row[1]), _str_to_utc(row[15]),
                              row[5], row[3], row[2], row[7], store.media(row[8]), row[4],
                              row[6]) + contents.get(row[17], _NO_CONTENT)
                             + (row[8], row[9], row[10], row[11],
                                row[12], row[13], row[14], row[16]))
        db.close()

    data_headers = (('Message Timestamp', 'datetime'), ('Received Timestamp', 'datetime'),
                    ('Final Location Timestamp', 'datetime'), 'Message Direction',
                    'Sending Party', 'Conversation Name', 'Message', ('Media', 'media'),
                    'Sending Party JID', 'Message Type') + _CONTENT_HEADERS + ('Local Path To Media',
                    'Media File Size') + _LOCATION_HEADERS + ('Group JID',)
    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_group_messages(context):
    return read_stores(context, 'msgstore.db', _whatsapp_group_messages,
                       'Group JID')


def _whatsapp_group_details(store):
    files_found = store.files
    db, cursor, source, _wa = _open_msgstore(files_found)
    data_list = []
    if db:
        # The chat table, not chat_view: the view has no jid_row_id column on older schemas.
        # The creator columns come from wa.db and are NULL when it lacks creator_jid or is absent.
        creator = mapped = name = number = 'NULL'
        if _has_column(cursor, 'wadb', 'wa_group_admin_settings', 'creator_jid'):
            creator = ('''(SELECT creator_jid FROM wadb.wa_group_admin_settings
                WHERE wadb.wa_group_admin_settings.jid = jid.raw_string)''')
            contact = creator
            # A creator recorded by a LID jid (...@lid) is matched to wa.db contacts through
            # msgstore.db jid_map (lid_row_id -> jid_row_id) when that table exists.
            if _has_table(cursor, 'jid_map'):
                mapped = f'''(SELECT mapped_jid.raw_string FROM jid AS lid_jid
                JOIN jid_map ON jid_map.lid_row_id = lid_jid._id
                JOIN jid AS mapped_jid ON mapped_jid._id = jid_map.jid_row_id
                WHERE lid_jid.raw_string = {creator})'''
                contact = f'COALESCE({mapped}, {creator})'
            name = f'(SELECT wa_name FROM wadb.wa_contacts WHERE wadb.wa_contacts.jid = {contact})'
            number = f'(SELECT number FROM wadb.wa_contacts WHERE wadb.wa_contacts.jid = {contact})'
        rows = _run(cursor, f'''
        SELECT
            CASE WHEN chat.created_timestamp > 0 THEN datetime(chat.created_timestamp/1000,'unixepoch') END,
            chat.subject,
            {creator},
            {mapped},
            {name},
            {number},
            jid.raw_string
        FROM chat
        JOIN jid ON jid._id = chat.jid_row_id
        WHERE chat.subject NOT NULL
            AND COALESCE(jid.raw_string, '') NOT LIKE '%@newsletter'
        ORDER BY chat.created_timestamp ASC, chat._id
        ''')
        avatars = _avatars(files_found, source)
        for row in rows:
            group_picture = _media(avatars.get(f'{row[6]}.j', ''))
            creator_picture = next((_media(avatars[f'{jid}.j']) for jid in (row[2], row[3])
                                    if jid and f'{jid}.j' in avatars), '')
            data_list.append((_str_to_utc(row[0]), row[1], group_picture, row[2], row[3], row[4],
                              row[5], creator_picture))
        db.close()

    data_headers = (('Chat Created Timestamp', 'datetime'), 'Group Name', ('Group Picture', 'media'),
                    'Creator JID', 'Creator JID (via jid_map)', 'Creator WA User Name',
                    'Creator WA Number', ('Creator WA Profile Picture', 'media'))
    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_group_details(context):
    return read_stores(context, 'msgstore.db', _whatsapp_group_details)


def _newsletter_joins(cursor):
    """Return (joins, channel name expression), tolerating an absent newsletter table."""
    if not _has_table(cursor, 'newsletter'):
        return '', 'NULL'
    return ('\n        LEFT JOIN newsletter ON newsletter.chat_row_id=chat._id',
            "NULLIF(newsletter.name, '')")


def _whatsapp_channels(store):
    files_found = store.files
    db, cursor, source, _wa = _open_msgstore(files_found)
    data_list = []
    if db:
        if _has_table(cursor, 'newsletter'):
            rows = _run(cursor, '''
            SELECT
                CASE WHEN chat.created_timestamp > 0 THEN datetime(chat.created_timestamp/1000,'unixepoch') END,
                COALESCE(NULLIF(newsletter.name, ''), NULLIF(chat.subject, ''), jid.raw_string),
                jid.raw_string,
                newsletter.description,
                newsletter.invite_code,
                newsletter.verified,
                newsletter.membership,
                newsletter.muted,
                newsletter.subscribers_count,
                (SELECT COUNT(*) FROM message WHERE message.chat_row_id=chat._id)
            FROM newsletter
            JOIN chat ON chat._id=newsletter.chat_row_id
            JOIN jid ON jid._id=chat.jid_row_id
            ORDER BY chat.created_timestamp ASC
            ''')
            for row in rows:
                data_list.append((_str_to_utc(row[0]),) + tuple(row[1:]))
        db.close()

    data_headers = (('Chat Created Timestamp', 'datetime'), 'Channel Name', 'Channel JID',
                    'Description', 'Invite Code', 'Verified (as stored)', 'Membership (as stored)',
                    'Muted (as stored)', 'Subscriber Count', 'Messages Stored')
    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_channels(context):
    return read_stores(context, 'msgstore.db', _whatsapp_channels)


def _whatsapp_channel_messages(store):
    files_found = store.files
    db, cursor, source, _wa = _open_msgstore(files_found)
    data_list = []
    if db:
        joins, name = _newsletter_joins(cursor)
        server_id, reaction = "''", "''"
        if _has_table(cursor, 'newsletter_message'):
            joins += '\n        LEFT JOIN newsletter_message ON newsletter_message.message_row_id=message._id'
            server_id = 'newsletter_message.server_message_id'
            reaction = 'newsletter_message.reaction_from_me'
        rows = _run(cursor, f'''
        SELECT
            CASE WHEN message.timestamp > 0 THEN datetime(message.timestamp/1000,'unixepoch') END,
            CASE WHEN message.received_timestamp > 0
                THEN datetime(message.received_timestamp/1000,'unixepoch') END,
            CASE WHEN message.from_me=0 THEN "Incoming" WHEN message.from_me=1 THEN "Outgoing" END,
            COALESCE({name}, NULLIF(chat.subject, ''), jid.raw_string),
            message.text_data,
            message_media.file_path,
            ''' + _MESSAGE_TYPE_CASE + f''',
            jid.raw_string,
            {server_id},
            {reaction},
            message_media.file_size
        FROM message
        JOIN chat ON chat._id=message.chat_row_id
        JOIN jid ON jid._id=chat.jid_row_id{joins}
        LEFT JOIN message_media ON message_media.message_row_id=message._id
        WHERE jid.raw_string LIKE '%@newsletter'
        ORDER BY message.timestamp ASC, message._id ASC
        ''')
        for row in rows:
            data_list.append((_str_to_utc(row[0]), _str_to_utc(row[1]), row[2], row[3], row[4],
                              store.media(row[5]), row[6], row[7], row[8], row[9], row[5], row[10]))
        db.close()

    data_headers = (('Message Timestamp', 'datetime'), ('Received Timestamp', 'datetime'),
                    'Message Direction', 'Channel Name', 'Message', ('Media', 'media'),
                    'Message Type', 'Channel JID', 'Server Message ID', 'Reaction From Me',
                    'Local Path To Media', 'Media File Size')
    return data_headers, data_list, source


@artifact_processor
def get_whatsapp_channel_messages(context):
    return read_stores(context, 'msgstore.db', _whatsapp_channel_messages,
                       'Channel JID')


@artifact_processor
def get_whatsapp_user_profile(context):
    reg = 'com.whatsapp.registration.RegisterPhone.'
    keys = ('push_name', 'my_current_status', 'version', 'ph', 'cc',
            reg + 'country_code', reg + 'phone_number', reg + 'verification_state')
    # WhatsApp Business names its preferences file after its own package.
    names = ('com.whatsapp_preferences_light.xml', 'com.whatsapp.w4b_preferences_light.xml',
             'startup_prefs.xml', 'register_phone_prefs.xml')
    # One row per shared_prefs folder, so values from two copies of the app (a second Android
    # user, for one) are never combined. unique_files collapses the data/data, data/user/0 and
    # data_mirror views of one folder.
    folders = {}
    for file_found in unique_files(context):
        if os.path.basename(file_found) in names:
            folders.setdefault(os.path.dirname(file_found), []).append(file_found)

    data_list = []
    sources = []
    for paths in folders.values():
        data = {k: '' for k in keys}
        read = []
        for file_found in sorted(paths, key=os.path.basename):
            try:
                with open(file_found, encoding='utf-8') as fd:
                    xml_dict = xmltodict.parse(fd.read())
            except (OSError, ValueError):
                continue
            read.append(file_found)
            for tag, entries in (xml_dict.get('map') or {}).items():   # string, int, long, boolean
                for entry in entries if isinstance(entries, list) else [entries]:
                    if not isinstance(entry, dict):
                        continue
                    name = entry.get('@name')
                    if name not in data:
                        continue
                    # The registration screen keys come only from register_phone_prefs.xml, which gives no other key.
                    if name.startswith(reg) != (os.path.basename(file_found) == 'register_phone_prefs.xml'):
                        continue
                    if name in data and not data[name] and (tag == 'string' or name.startswith(reg)):
                        data[name] = entry.get('@value', entry.get('#text', ''))
        sources.extend(read)
        if any(data.values()):
            data_list.append((data['version'], data['push_name'], data['my_current_status'], data['cc'],
                              data['ph'], data[reg + 'country_code'], data[reg + 'phone_number'],
                              data[reg + 'verification_state'],
                              ', '.join(context.get_relative_path(p) for p in read)))

    data_headers = ('Version', 'Name', 'User Status', 'Country Code', 'Mobile Number',
                    'Registration Screen Country Code', 'Registration Screen Phone Number',
                    'Registration Screen Verification State (as stored)', 'Source Files')
    return data_headers, data_list, '\n'.join(sources)


_DISAPPEARING_TIMER_LABELS = {0: 'Off', 86400: '24 hours', 604800: '7 days', 7776000: '90 days'}


def _duration_text(seconds):
    """The WhatsApp timer option a stored duration matches; any other value is left to the seconds column."""
    if not isinstance(seconds, int):
        return ''
    return _DISAPPEARING_TIMER_LABELS.get(seconds, f'Unrecognised ({seconds} seconds)')


@artifact_processor
def get_whatsapp_disappearing_mode(context):
    data_list = []
    sources = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.basename(file_found) != 'disappearing_mode_prefs.xml':
            continue
        sources.append(file_found)
        try:
            with open(file_found, encoding='utf-8') as fd:
                xml_dict = xmltodict.parse(fd.read())
        except (OSError, ValueError, ExpatError) as ex:
            # One unreadable copy must not cost the rows of the other folders.
            logfunc(f'WhatsApp disappearing mode: could not parse {context.get_relative_path(file_found)}: '
                    f'{type(ex).__name__}')
            continue
        values = {}
        prefs = xml_dict.get('map') if isinstance(xml_dict.get('map'), dict) else {}
        for kind in ('int', 'long'):
            entries = prefs.get(kind) or []
            if isinstance(entries, dict):
                entries = [entries]
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                try:
                    values[entry.get('@name')] = int(entry.get('@value'))
                except (TypeError, ValueError):
                    values[entry.get('@name')] = entry.get('@value', '')
        if 'disappearing_mode_duration_int' not in values and 'disappearing_mode_timestamp' not in values:
            logfunc(f'WhatsApp disappearing mode: no timer keys in {context.get_relative_path(file_found)}')
            continue
        duration = values.get('disappearing_mode_duration_int', '')
        data_list.append((
            _ms_to_utc(values.get('disappearing_mode_timestamp')) or '',
            duration,
            _duration_text(duration),
            context.get_relative_path(file_found),
        ))

    data_headers = (('Timestamp', 'datetime'), 'Duration (seconds)', 'Timer', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_whatsapp_lid_map(context):
    files = [str(f) for f in context.get_files_found()]
    file_rows, sources = [], []
    for msg, user in user_files(context, 'msgstore.db', keep_differing_views=True):
        wa = [f for f in files if os.path.basename(f) == 'wa.db' and os.path.dirname(f) == os.path.dirname(msg)]
        db, cursor, _source, wa_db = _open_msgstore([msg] + wa[:1])
        rows = []
        if _has_table(cursor, 'jid_map'):
            contacts = _wa_contacts(cursor)
            # LEFT JOINs keep a jid_map row whose jid row is gone: that side shows its stored row id.
            # wa_contacts can hold more than one row for a jid, so the names are joined once per jid
            # (distinct, sorted) and each jid_map row stays one report row.
            rows = [(user,) + tuple(row) for row in _run(cursor, f'''
            SELECT COALESCE(l.raw_string, 'no jid row ' || m.lid_row_id),
                   COALESCE(p.raw_string, 'no jid row ' || m.jid_row_id),
                   c.wa_name FROM jid_map m
            LEFT JOIN jid l ON l._id = m.lid_row_id LEFT JOIN jid p ON p._id = m.jid_row_id
            LEFT JOIN (SELECT jid, group_concat(wa_name, ', ') AS wa_name FROM (
                SELECT DISTINCT wa_contacts.jid AS jid, wa_contacts.wa_name AS wa_name FROM {contacts}
                WHERE wa_contacts.wa_name IS NOT NULL ORDER BY jid, wa_name) GROUP BY jid) c
                ON c.jid = p.raw_string
            ORDER BY m.lid_row_id''')]
        db.close()
        file_rows.append((msg, rows))
        if rows:
            sources.append(msg)
        if wa_db and any(row[3] for row in rows):
            sources.append(wa_db)

    data_headers = ('Android User', 'LID JID', 'Phone JID', 'WhatsApp Name')
    return data_headers, union_view_rows(context, file_rows), '\n'.join(sources)


_AVATAR_KINDS = {'s.whatsapp.net': 'Contact', 'g.us': 'Group', 'newsletter': 'Channel'}


@artifact_processor
def get_whatsapp_profile_photos(context):
    data_list = []
    sources = []
    for file_found in sorted(unique_files(context)):
        file_found = str(file_found)
        name = os.path.basename(file_found)
        if not name.endswith('.j'):
            continue
        jid = name[:-2]
        suffix = jid.split('@')[-1]
        kind = 'Own' if jid == 'me' else _AVATAR_KINDS.get(suffix, suffix) if '@' in jid else ''
        data_list.append((android_user(context.get_relative_path(file_found)), jid, kind, _media(file_found)))
        sources.append(file_found)

    data_headers = ('Android User', 'JID', 'Kind', ('Photo', 'media'))
    return data_headers, data_list, '\n'.join(sources)
