__artifacts_v2__ = {
    "get_telegramMessages": {
        "name": "Telegram - Messages",
        "description": (
            (
            'Parses Telegram messages from the cache4.db messages_v2 table, or the older messages table '
            'where a database has no messages_v2, including Telegram-layout clients under other packages. '
            'Message text is decoded from the TL-serialised message blob stored in the data column; the '
            'timestamp, direction and read state are read from the table\'s own columns. System events '
            'such as calls, screenshot notifications and auto-delete timer changes are named, with the '
            'detail they carry. Messages whose blob uses a constructor this parser does not cover are '
            'still reported, with that constructor named in the message column. A message whose blob '
            'cannot be walked is still reported from the table\'s columns. A message whose key (mid and '
            'uid, or mid alone in the older table) another readable state in the database\'s write-ahead '
            'log holds and the current state does not is reported too, as a Recovered row.'
        )
        ),
        "author": "Alexis Brignoni, John Hyla, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-03",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            (
            'The data column holds a TL-serialised TLRPC message object. Each cache4.db matched at files/ '
            'or at files/account1 to files/account3 of an org.telegram.messenger package is read, one '
            'copy per package, Android user and folder: the same file under data/data, data/user/<n> or '
            'data_mirror/data_ce/<volume>/<n> is read once. When more than one database is read, a Source '
            'File column names the database of each row, and names are resolved inside the row\'s own '
            'database. The account folder is a location in the extraction and is not by itself proof of '
            'which account the rows belong to. Reading more than one database was checked on constructed '
            'databases and, on samsung_a166u_a16_known_20261116, on an image: four databases were read, '
            'the Source File column was present, and all 138 rows came from files/cache4.db. The client '
            'keeps the databases of account slots 1 to 3 under files/account1 to files/account3. '
            'Reference: Telegram-Android, \'MessagesStorage.java (database directory per account)\', '
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L309-L313. '
            'The message constructors and their field order are taken from the open-source Telegram '
            'Android client; constructors from layer 179 onward read a second flags integer before the '
            'message id, which this parser accounts for. The constructors 0x3ae56482, 0x95ef6f2b and '
            '0x7600b9d3 can carry a sender rank string ahead of the dialog peer, and the last two a '
            'further peer ahead of the reply header; both are stepped over. On '
            'samsung_a166u_a16_known_20261116 134 of the 138 rows are stored under 0x7600b9d3 and none '
            'was logged as a walk that could not be completed. dragna_pixel9a_a16 holds 17 records under '
            '0x3ae56482 and 320 under 0x95ef6f2b, and none of them was logged that way. Six '
            'older constructors differ in fields that sit ahead of the text, and are read '
            'as the client\'s own readers read them. 0xbce383d2, 0x58ae39c9 and 0xf52e6b7f read via_bot_id '
            'as a 32-bit integer where the newer constructors this parser covers read 64 bits. 0xf52e6b7f '
            'also reads from_id as a bare 32-bit user id and reply_to as a bare 32-bit message id. '
            '0x1e4c8a69 and 0xa66c7efc read from_boosts_applied after from_id. 0xa4e97f37 is read with '
            'the layout of 0x2357bf25, the class the client maps it to. No image listed in sample_data '
            'holds a message stored under any of those six constructors, so these layouts are verified '
            'against the client source and by round-trip tests, not against an image. Reference: '
            'Telegram-Android, \'TL_legacy_message.java (TL_message_layer118 readParams)\', '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/tl/legacy/TL_legacy_message.java#L3091-L3104. '
            'Reference: Telegram-Android, \'TL_legacy_message.java (via_bot_id in TL_message_layer131 and '
            'TL_message_layer123)\', '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/tl/legacy/TL_legacy_message.java#L2835 '
            'and '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/tl/legacy/TL_legacy_message.java#L2970. '
            'Reference: Telegram-Android, \'TL_legacy_message.java (from_boosts_applied in '
            'TL_message_layer176 and TL_message_layer175)\', '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/tl/legacy/TL_legacy_message.java#L2080 '
            'and '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/tl/legacy/TL_legacy_message.java#L2243. '
            'Reference: Telegram-Android, \'TLRPC.java (Message.fromConstructor)\', '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L57589-L57591. '
            'Seventeen further message classes are read from their readers in the client\'s TLRPC.java: '
            'the four before layer 118 (0x452c0e65, 0x44f9b43d, 0x90dddc11, 0xc09be45f), which read the '
            'same fields ahead of the text as 0xf52e6b7f; ten older ones (0xc992e15c, 0x5ba66c13, '
            '0x2bebfa86, 0xf07814c8, 0xc3060325, 0xa7ab1991, 0x567699b3, 0x22eb6aba, 0xa367e716, '
            '0x05f46804); and the three secret chat classes (0x555555fa, 0x555555f9, 0x555555f8), which '
            'read a ttl integer after the message id. The two TL_messageEmpty constructors (0x90a6ca84, '
            '0x83e5de54) are reported as \'[Empty message record]\'. On samsung_a166u_a16_known_20261116 2 '
            'records are stored under the secret chat class 0x555555fa, each walked to its text, and 2 '
            'service records (0x7a800e0a) of the same chat carry an action, 0x555555f7, that this parser '
            'has no reader for, reported as \'[Unrecognised action 0x555555f7]\'. pixel3_a11 holds 27 '
            'records under 0x452c0e65, each walked to its text. '
            'No image listed in sample_data holds a record under the other seventeen of those '
            'constructors, so they are verified against the client source and by round-trip tests, not '
            'against an image. Where a record\'s media object carries its own caption the client uses that '
            'caption as the message text; this parser does not read media objects, so for such a record '
            'the Message column holds the record\'s text field only. Reference: Telegram-Android, '
            '\'TLRPC.java (Message.fromConstructor, the classes it names)\', '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L57517-L57616. '
            'Reference: Telegram-Android, \'TLRPC.java (caption taken from the media, '
            'TL_message_layer117)\', '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L58530-L58537. '
            'Forward and reply headers are stepped over field by field using the same source, so '
            'forwarded messages and replies are decoded structurally. A reply that carries inline reply '
            'media, quoted entities or a poll option holds a further object tree this parser does not '
            'implement; for those, and for any header constructor not covered, the text is instead '
            'located by searching the blob for the row\'s own date value, which sits immediately before '
            'the text, and is accepted only when it is a well-formed TL string that decodes as strict '
            'UTF-8. The same fallback is used when a structural walk ends on a date that disagrees with '
            'the date column. Text that neither route recovers is reported as not recovered rather than '
            'guessed at. A reply or forward that was walked to its text and whose text is empty has an '
            'empty Message; the not recovered labels are used only where the walk stopped before the '
            'text. A record whose walk cannot be completed, because a field is not what the layout '
            'expects or the record ends early, is still reported: the timestamp, dialog, direction, read '
            'state and message id are the table\'s own columns, the text is looked for after the row\'s '
            'date value as above, and where that finds nothing the Message column reads \'[Message not '
            'decoded]\'. Each such record is named in the run log. No record on the images listed in '
            'sample_data ended its walk that way, so this handling is exercised by tests on constructed '
            'records, not on an image. Sender ID is the from_id read from the record, for a service '
            'message as for a message. Every from_id read on the images listed in sample_data is a user; a '
            'from_id that is a chat or channel peer is reported as the dialog id the client builds from '
            'it, the stored id made negative, and was checked on constructed records only. Reference: '
            'Telegram-Android, \'DialogObject.java (getPeerDialogId)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L71-L82. '
            'The three secret chat message classes hold only the low 32 bits of the sender\'s user id. '
            'Where those bits match the account\'s own id or the user id in the enc_chats row of that chat, '
            'and only one of them, Sender ID is that full id. Otherwise it is the stored 32-bit value, '
            'which can be negative and may not be the full user id, so it is not looked up and Sender '
            'is blank. Reference: Telegram-Android, '
            '\'TLRPC.java (TL_message_secret, from_id read and written as Int32)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L61106-L61150. '
            'On an '
            'incoming row whose record holds no from_id, Sender ID is the dialog id; in a group or '
            'channel dialog that is the id of the chat. On those images each incoming row in a user '
            'dialog whose record holds a from_id holds the dialog id there. On an incoming row where '
            'from_id was not reached (a missing record or one under 8 bytes, an unrecognised constructor, '
            'an empty message record, a walk that could not be completed, or a service header that ends '
            'before from_id) Sender ID is the dialog id when the dialog id is a user id by the client\'s '
            'own test, a positive value with neither the secret chat bit nor the folder bit set, and is '
            'blank otherwise. An outgoing row with no from_id read has a blank Sender ID. Reference: '
            'Telegram-Android, \'DialogObject.java (isUserDialog, isEncryptedDialog)\', '
            'https://github.com/DrKLO/Telegram/blob/f2908b14133bbffbf7ab04f641ecb5bfaf533242/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L105-L111. '
            'All eight TL_messageService constructors are recognised; their header is walked the same '
            'way, its from_id is read, and the action that follows is named from the client\'s own action '
            'constructors, so system events such as a phone call, a screenshot notification, a cleared '
            'history or an auto-delete timer change are identified rather than reported as an unlabelled '
            'service message. Detail fields are read for the actions that carry them, including the '
            'outcome and duration of a call and the new value of an auto-delete timer; an action with no '
            'reader implemented is reported by name alone. When the client stored the message\'s media at '
            'a known location it appends that path to the record as a trailing string, which is reported '
            'as the recorded media path; it is the path the app wrote, and the file is linked only when '
            'it is still present in the extraction. On the nine images listed in sample_data before '
            'hickman_a13 was added Recorded Media Path held a value on some rows and no file of the '
            'recorded name is in those images\' archives. Media File is also filled, when the recorded '
            'media path linked no file, from file_to_path.db beside the cache4.db (files/ for the first '
            'account, files/account1 to account3 for slots 1 to 3; no image tested holds rows under '
            'account1 to account3, so the slot folders are taken from the client source and were not '
            'exercised). The client writes its paths_by_dialog_id table twice for a download: the temp '
            'file and the parts file when the download starts, and the final file when it finishes, each '
            'with the dialog id and the message id its getId() returns, which for a message with an '
            'ephemeral anchor is the anchor\'s id (no image tested was checked for that case). Reference: '
            'Telegram-Android, \'FilePathDatabase.java (saveFileDialogId)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/FilePathDatabase.java#L394-L416; '
            '\'FileLoader.java (getFileMetadataFromParent, didFinishLoadingFile)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/FileLoader.java#L45-L83 '
            'and '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/FileLoader.java#L1004-L1012; '
            '\'FileLoadOperation.java (start)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/FileLoadOperation.java#L1208-L1211. '
            'A recorded file is linked to the row whose dialog id and message id are the same, a recorded '
            'link and not a match on name, and is found by the device path it was given: '
            '/storage/emulated/<user>/ is the extraction\'s data/media/<user>/ or '
            'mnt/pass_through/<n>/emulated/<user>/, and /data/user/<user>/ its data/user/<user>/, or '
            'data/data for user 0. Every recorded path on the images tested is under /storage/emulated/0 '
            'or /storage/emulated/10 and was found under data/media; the pass_through view was checked on '
            'a constructed copy only, and no image holds a recorded /data/user path. Only files under the '
            'package\'s cache and files/Telegram folders and the public '
            'Android/media/org.telegram.messenger/Telegram folder are looked for, so an empty cell does '
            'not show the file is absent. Entries with message id 0, which the client writes for stories, '
            'are not read, and a recorded file whose dialog and message id match no message row is not '
            'reported (11 present files on dragna_pixel9a_a16). Downloaded Files on Device lists every '
            'recorded file found in the extraction for the row: names not ending in .temp first, files '
            'outside cache/ before those in it, then path order, with a 0-byte file marked \'(0 bytes)\'. '
            'Media File shows the first listed file that is not empty and whose first bytes are an image, '
            'a video or audio (scripts/filetype.py); the others are only listed, and a file that is none '
            'of those is listed and not shown, as the .tgs files on 1 row of kevin_pocox7_a15 and 1 of '
            'pixel7a_a14 are. On dragna_pixel9a_a16 the table holds 937 paths, 917 with a message id '
            'other than 0; they name 448 dialog and message pairs, 136 of which are among the 554 message '
            'rows, and 25 of those rows have a recorded file in the extraction: 23 show it, 2 list only '
            '0-byte .temp files. Media File was filled on 2 rows of hc_pixel8pro_a16, 2 of '
            'hc_pixel8pro_a17, 5 of anne_a15, 2 of pixel7a_a14, 1 of russell_a14 and 28 of '
            'kevin_pocox7_a15, and on 1 row of kevin_pocox7_a15 and 1 of pixel7a_a14 it holds a file '
            'whose name is not the recorded media path\'s. On hickman_a13 file_to_path.db has no '
            'paths_by_dialog_id table (an older client), so nothing is linked there and the run log says '
            'so. Reference: Telegram-Android, \'TL_legacy_message.java (TL_message layer constructors)\', '
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/tgnet/tl/legacy/TL_legacy_message.java. '
            'Reference: Telegram-Android, \'generated TlGen_MessageReplyHeader.kt, '
            'TlGen_MessageFwdHeader.kt, TlGen_Message.kt and TlGen_MessageAction.kt (header field order, '
            'flag bits, service constructors and action constructors)\', '
            'https://github.com/DrKLO/Telegram/tree/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj_AppTests/src/androidTest/kotlin/org/telegram/tgnet/model/generated '
            'Record Origin. Live rows come from a normal read of messages_v2 or, for a database without '
            'it, of the older messages table, whose key is mid alone. Recovered rows do not: their (mid, '
            'uid) key, the primary key of messages_v2, is held by another state in the database\'s '
            'write-ahead log and absent from the current one. A row whose key the current state still '
            'holds is not reported, whatever its older versions held. Recovery Method and Recovery '
            'Location are filled in only on Recovered rows. Why a Recovered row is absent is not '
            'established here. States are read by scripts/sqlite_wal.py: each readable earlier committed '
            'state of the log\'s current generation (states the reader cannot rebuild exactly are skipped '
            'and counted in the run log; state n is the database after the first n committed '
            'transactions, and state 0 the database file without its log), the previous generation\'s '
            'left-over frames where its checks pass, and frames after the last commit where SQLite\'s '
            'quick_check passes. A Recovered row is reported once, as the newest committed state holding '
            'its key stored it, else the previous generation\'s newest left-over commit, else the frames '
            'after the last commit, and is decoded and named the same way as a Live row, with names '
            'looked up in the current users, chats and enc_chats tables. Recovery Location names the '
            'committed '
            'states the key was read in, with their first and last numbers, and the previous log '
            'generation with the first and last numbers of its left-over commits; for a key read only '
            'after the last commit it names the log\'s frames after the last commit. Recovery Method is '
            'WAL committed states, or WAL uncommitted frames for a key read only after the last commit. '
            'The previous-generation and uncommitted-frame paths were not exercised on the images listed '
            'in sample_data or by the unit test. Recovered rows were returned on kevin_pocox7_a15 (4), '
            'hc_pixel8pro_a16 (4), hc_pixel8pro_a17 (4), hickman_a13 (2), pixel3_a12 (2) and pixel3_a11 '
            '(4), every one from committed states of the current generation; one on kevin_pocox7_a15 was '
            'read in state 0 only. The 4 on hickman_a13 and pixel3_a12 have an empty Message and no '
            'Recorded Media Path, as 5 and 18 Live rows on those images do. On the other images Record '
            'Origin held Live on every row and Recovery Method and Recovery Location were empty on every '
            'row. On the images listed in sample_data, each database whose log held left-over frames of a '
            'previous generation had none of those commits read (on one other image 13 of 267 such '
            'commits of one database were read, with no Recovered row); on '
            'samsung_a166u_a16_known_20261116 that database held 830 such frames, none of its 125 commits '
            'read, and the reader reported that the database file may already hold part of the current '
            'log. Chat is the name the same database holds for the dialog: from users for a user, from '
            'chats for a group or channel, whose dialog id is the chats id made negative, and from '
            'enc_chats for a secret chat, whose dialog id is the low 32 bits of the enc_chats id with '
            'bit 62 set. users and enc_chats store a name and username as name;;;username, shown here as '
            'name (@username), and this parser adds (secret chat) after a name from enc_chats. Sender '
            'is looked up the same way '
            'from Sender ID, so an incoming post with no from_id in a channel or group shows the '
            'name of that channel or group; an outgoing one has a blank Sender. The cited client '
            'writes the names in these three tables in lower case. '
            'Chat is blank where the table has no row for the id or an empty name. Reference: '
            'Telegram-Android, \'DialogObject.java (getDialogId, makeEncryptedDialogId)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L61-L69 '
            'and '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L113-L115. '
            'Reference: Telegram-Android, \'MessagesStorage.java (the enc_chats write, '
            'formatUserSearchName, the users write and the chats write)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L10803-L10805, '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L10877-L10900, '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L10972-L10973 '
            'and '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L11111-L11117. '
            'The dialog whose id equals the account '
            'owner\'s own user id is the chat with the owner, which the client titles Saved Messages; this '
            'parser writes Saved Messages in the Chat column for it, a label and not a stored value. The '
            'own user id is read from the user record under the user key of the userconf* preference file '
            'in the same package folder as the database (as the Telegram client names them: '
            'userconfing.xml for the first account, userconfig1.xml to userconfig3.xml for slots 1 to 3). '
            'The slot is the number in the file name, and a name with no number is slot 0; a client under '
            'another package may name these files differently, and files/account4 is matched to slot 4. '
            'With no such file in that folder, or a user record this parser does not decode, the chat '
            'keeps the users-table name, so a Chat that is not Saved Messages does not establish that the '
            'dialog is not the owner\'s own. On pixel3_a12 the user record is stored under a constructor '
            'this parser does not decode, so no row is labelled there. Labelling a '
            'row of account slots 1 to 3 was not exercised on an image: on '
            'samsung_a166u_a16_known_20261116 userconfig1.xml to userconfig3.xml held no user record, and '
            'the slot mapping is covered by a unit test on constructed paths. For a client under another '
            'package, staging of userconfig1.xml to userconfig3.xml and their slot mapping are covered by '
            'unit tests on constructed files, with the record decoder replaced; no scanned image holds such '
            'files under another package. Direction is Outgoing when '
            'the out column is nonzero and Incoming otherwise, and does not establish who wrote a Saved '
            'Messages row: on samsung_a166u_a16_known_20261116 the one row in that chat had out 0 and so '
            'showed Incoming. Reference: Telegram-Android, \'MessageObject.java (isOutOwner: a dialog id '
            'equal to the client user id is owned without the out value)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/MessageObject.java#L9892-L9898. '
            'Reference: Telegram-Android, \'DialogObject.java (SavedMessages title for the self user)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L151-L152. '
            'Reference: Telegram-Android, \'UserConfig.java (user key decoded to clientUserId; '
            'getPreferences names userconfing and userconfig+account)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/UserConfig.java#L366-L416. '
            'Telegram-layout clients under other packages: this artifact also reads a cache4.db at files/ '
            'or files/account1 to files/account4 of any other package when it holds the dialogs and users '
            'tables and a messages_v2 or messages table, and files/account4 of an org.telegram.messenger '
            'package too (no image listed in sample_data holds one); the other Telegram artifacts read '
            'org.telegram.messenger packages only. When a database has no messages_v2 table its older '
            'messages table is read, keyed on mid alone for recovery. pixel3_a11, an '
            'org.telegram.messenger install that keeps only the older table, gives 41 rows from it, 4 of '
            'them Recovered from the write-ahead log; before the older table was read it gave none. Two message '
            'classes of a client whose code is under org.potato (version 2.47.200101, version code 13892, '
            'decompiled with jadx 1.5.6) are read as that code reads them (org/potato/tgnet/d0.java). '
            '0x81FF9C4A (d0.java:16772-16805) reads flags, a second flags integer, the id, from_id as an '
            'Int32 under bit 8, the peer, a forward header under bit 2, via_bot_id and reply_to_msg_id as '
            'Int32s under bits 11 and 3, then the date and the text; its forward header is not walked, so '
            'the text of a forwarded message is looked for after the row\'s date. 0x8C75C832 '
            '(d0.java:20140-20165) is a service message whose from_id follows the second flags integer '
            'and the id; its action is read as for Telegram\'s own constructors, and the client\'s phone '
            'call action reads the same fields as Telegram\'s (d0.java:11512 onward). Thirteen of the 34 '
            'action constructors the client\'s reader names (d0.java:15710) have no name in this parser '
            'and are shown as Unrecognised action with the constructor id; two of them, 0x20b8d9b3 and '
            '0xc559c2b8, each carry one Int32 id (org/potato/tgnet/u.java:4963-4979, '
            'd0.java:34085-34100). In the test data those two were on 10 rows each, and 0x555555f7 on 2. '
            'Its peers are the 32-bit Telegram classes (d0.java:38551). In the test data 230 of 235 '
            '0x81FF9C4A records were walked to the text, 5 forwarded ones fell back to the date search '
            'and 1 of those found text, and every record with an empty text carried the media flag (bit '
            '9). 19 more records of that client are under the secret chat class 0x555555fa: 13 were '
            'walked to the text, and 6 carry a date that differs from the date column and are shown as '
            'Message text not recovered. Media files of other packages are not indexed; a recorded path is '
            'still matched by file name against the org.telegram.messenger files in the extraction, and '
            'no row of the test data linked one. Recorded Media Path is read only where the path is the '
            'last field of the record; the client\'s 0x81FF9C4A reader takes further fields after it '
            '(d0.java:16847-16883), and none of the 235 such records in the test data gave one, while 4 '
            'rows under 0x555555fa did. The deleted column of that client\'s messages table and the '
            'deleted flag its reader takes from bit 30 were 0 on every row of the test data and are not '
            'reported; the older table on pixel3_a11 has no deleted column. Source File names the '
            'database when several are read. '
            'Conversation Key is the Android user, the package, the folder that held the database '
            '(files for the first account, account1 to account3 for the others, and account4 where a '
            'database is found there) and the Dialog ID, joined by colons. LAVA\'s conversation view '
            'groups on it, so one dialog id held by two accounts or two Android users stays two '
            'conversations. A database under data/data is given user 0. Where the path is not one of '
            'the known app storage locations, the folders above the package stand in place of the '
            'user. On every image listed in sample_data all rows came from one database, so this '
            'separation was checked on constructed databases only. The view puts a row on the sent '
            'side when Direction is Outgoing and on the received side otherwise. A Saved Messages row '
            'whose out column is 0 is therefore shown as received, while the client\'s isOutOwner, '
            'cited above, treats a row of that chat that is not a forward as the owner\'s own whatever '
            'out holds. In the cited version, the client\'s handler for new message updates sets out to '
            'true on a message of that chat that is not scheduled. The one row of that chat on '
            'samsung_a166u_a16_known_20261116 held 0, and why was not established. Direction does not '
            'show who wrote a row of that chat. Reference: Telegram-Android, \'MessagesController.java '
            '(out set where dialog_id is the client user id)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java#L18731-L18737. '
            'Message Note says why a row has no message text. Message is then empty or holds a label '
            'this parser wrote. The values are Service message, Text not recovered, Record not decoded, '
            'Unrecognised record, Empty record, and No text read, where the record\'s text field is '
            'empty or there is no record to read. A No text read record can still hold text this parser '
            'does not read: a rich message, as on 17 rows of dragna_pixel9a_a16, or a caption inside a '
            'media object. On the images listed in sample_data only Service message and No text read '
            'occur; the other four were checked on constructed records. It is blank on a row with '
            'message text. By default LAVA\'s conversation view shows it under the message, with '
            'Recovery Method on Recovered rows. Reference: Telegram-Android, \'TLRPC.java (rich_message '
            'read under flags2 bit 13)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L60305-L60307.'
        )
        ),
        "paths": ('*/files/cache4.db*',
                  '*/files/account[1234]/cache4.db*',
                  '*/shared_prefs/userconfi[gn]*.xml',
                  '*/org.telegram.messenger*/files/file_to_path.db*',
                  '*/org.telegram.messenger*/files/account[123]/file_to_path.db*',
                  '*/org.telegram.messenger*/shared_prefs/userconf*.xml',
                  '*/org.telegram.messenger*/cache/**',
                  '*/org.telegram.messenger*/files/Telegram/**',
                  '*/Android/media/org.telegram.messenger*/Telegram/**'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "anne_a15": "240 rows",
            "dragna_pixel9a_a16": "554 rows",
            "hc_pixel8pro_a16": "10 rows (4 Recovered)",
            "hickman_a13": "29 rows (2 Recovered)",
            "hc_pixel8pro_a17": "17 | 10 rows (4 Recovered)",
            "kevin_pocox7_a15": "1613 rows (4 Recovered)",
            "pixel3_a11": "41 rows (4 Recovered), from the older messages table",
            "pixel3_a12": "78 rows (2 Recovered)",
            "pixel7a_a14": "34 rows",
            "russell_a14": "51 rows",
            "russell_pixel6a_a13": "3 rows",
            "samsung_a166u_a16_known_20261116": "16 | 138 rows, 1 in Saved Messages",
            "sharon_a14": "1 row",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Chat",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender",
                "mediaColumn": "Media File",
                "extraColumns": ["Message Note", "Recovery Method"]
            }
        },
    },
    "get_telegramPushMessages": {
        "name": "Telegram - Push Messages",
        "description": (
            "Parses the cache4.db unread_push_messages table, where the client keeps a message "
            "that arrived as a push notification. Rows whose (uid, mid) "
            "key another readable state in the database's write-ahead log holds and the current "
            "state does not are reported too, as Recovered rows. In messages_v2 says whether the "
            "same message is also in the current messages_v2 table."
        ),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'The client writes a row from putPushMessage for a message that reached it as a push '
            "notification, from Firebase or Huawei push (the client's flag for both is named FCM). "
            'Its source deletes rows when messages are read (by dialog, up to the read message id or '
            'date), every row up to the date of the newest unread incoming messages_v2 message when '
            'the notifications are reloaded, the rows of messages the server reports deleted in a '
            'push, and story reaction rows through deleteAllStoryReactionPushMessages and '
            "processSeenStoryReactions. Reference: Telegram-Android, 'MessagesStorage.java "
            "(unread_push_messages: CREATE TABLE, putPushMessage, deletes)', "
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L669'
            ', '
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L1360'
            ', '
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L1367-L1410'
            ', '
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L3901'
            ', '
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L8173-L8185'
            ' and '
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L14263.'
            " Reference: Telegram-Android, 'MessagesController.java (deleteMessagesByPush)', "
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java#L17622.'
            " Reference: Telegram-Android, 'NotificationsController.java (processSeenStoryReactions)', "
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/NotificationsController.java#L761.'
            " Reference: Telegram-Android, 'PushListenerController.java (Firebase or Huawei push)', "
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/PushListenerController.java#L96-L97.'
            ' Columns, from the same writer and from the push handler that builds the message: '
            "Timestamp is date, the push message's time in seconds as the push handler stamped it; "
            'whether that is when the push was sent or received is not established here. Dialog ID '
            'is uid, the dialog id (negative for a group or channel). Notification Text is fm, the '
            'text the client built for the notification. Name is name: the first argument of the '
            "push for most pushes, the second argument for a CHAT_ push, and the client's "
            'SecretChatName string for an ENCRYPTED_MESSAGE push. User Name is uname, the '
            "client's localUserName (not an @username): the first argument of a CHAT_ push or of a "
            'star gift push, otherwise empty. On both images with rows, every Notification Text '
            'began with User Name where User Name was set and with Name where it was not. Message is '
            'the text field of the TL message serialised in the data column, decoded as Telegram - '
            'Messages decodes it; the push handler sets it to a second text when it builds one (the '
            "message body for a text push, a label such as the client's word for a photo for a media "
            'push) and to the notification text otherwise. Reaction Flag is is_reaction as stored. '
            'The writer stores the sum of two flags, a reaction push and a story reaction push, and '
            'the reader takes 1 as a reaction and 2 as a story reaction; at this commit the push '
            'handler never sets both flags, so a story reaction push is stored as 1 as well, and the '
            'value alone does not tell the two apart. Reaction Flag is blank on a database whose '
            'table predates that column, as Topic ID (topicId, the value MessageObject.getTopicId '
            'gives the push message: the forum topic id when the push names one) is. Flags is '
            'reported as stored: bit 1 is set when the push handler marks the push local, for the '
            'grouped-message keys (MESSAGES, MESSAGE_FWDS, MESSAGE_PHOTOS, MESSAGE_VIDEOS, '
            'MESSAGE_PLAYLIST, MESSAGE_DOCS and their CHAT_ and CHANNEL_ forms), MESSAGE_GIFTCODE, '
            'MESSAGE_GIVEAWAY, MESSAGE_GIVEAWAY_STARS and ENCRYPTED_MESSAGE, and bit 2 for a push '
            'whose key starts with CHANNEL_. The random column holds the push random id and is not '
            "reported. Reference: Telegram-Android, 'PushListenerController.java (name, userName and "
            "message text of a push; reaction flags)', "
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/PushListenerController.java#L513-L534'
            ' and '
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/PushListenerController.java#L1446-L1497.'
            " Reference: Telegram-Android, 'MessagesStorage.java (is_reaction written and read)', "
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L1405'
            ' and '
            'https://github.com/DrKLO/Telegram/blob/3de37c8cfb039452be7398909461da6288babf15/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L3939-L3941.'
            " In messages_v2 is Yes when the current messages_v2 table of the same database holds "
            'the same (mid, uid) key, No when it does not, and blank when the database has no '
            'messages_v2 table; the blank case was not exercised on an image. A No does not establish that the message was '
            'deleted: why it is absent is not established here. Each cache4.db matched at files/ or '
            'at files/account1 to files/account3 of an org.telegram.messenger package is read once '
            'per package, Android user and folder, as Telegram - Messages reads them, with a Source '
            'File column when more than one is read. Record Origin, Recovery Method and Recovery '
            'Location follow Telegram - Messages: a Recovered row is a key another state of the '
            "write-ahead log holds and the current state does not, read by scripts/sqlite_wal.py, "
            "reported once as the newest state holding it stored it. Why a Recovered row is absent "
            'from the current state is not established here. On anne_a15 the artifact returned 281 '
            'rows, 1 Live and 280 Recovered, all in one dialog with a negative id, so Dialog ID and Name held '
            'one value on every row; 132 of the Recovered rows had In messages_v2 No. Every '
            'Recovered row there was last held by committed state 35 and absent from state 36, the current one, so the last commit in '
            'the log removed them; 274 were already in the database file (state 0). On '
            'kevin_pocox7_a15 it returned 2 Recovered rows from one dialog with a positive id, both In '
            'messages_v2 Yes, with User Name empty. Reaction Flag held 0, Flags held 0 and Topic ID '
            'held 0 on every row of both images, so the reaction values, the flag bits and a forum '
            'topic are taken from the client source only. A state written before the migration that '
            'added topicId or is_reaction cannot be read with the current columns and contributes '
            'no rows. The '
            'previous-generation and uncommitted-frame paths were not exercised on the images '
            'listed in sample_data, nor was a table that predates topicId and is_reaction with '
            'rows in it (hickman_a13, pixel3_a11, pixel3_a12 and russell_pixel6a_a13 have such a '
            'table, empty in every state read); that path is exercised by a unit test.'
        ),
        "paths": ('*/org.telegram.messenger*/files/cache4.db*',
                  '*/org.telegram.messenger*/files/account1/cache4.db*',
                  '*/org.telegram.messenger*/files/account2/cache4.db*',
                  '*/org.telegram.messenger*/files/account3/cache4.db*'),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "anne_a15": "281 rows (280 Recovered)",
            "hc_pixel8pro_a16": "0 rows",
            "hc_pixel8pro_a17": "0 rows",
            "hickman_a13": "0 rows",
            "kevin_pocox7_a15": "2 rows (2 Recovered)",
            "pixel3_a11": "0 rows",
            "pixel3_a12": "0 rows",
            "pixel7a_a14": "0 rows",
            "russell_a14": "0 rows",
            "russell_pixel6a_a13": "0 rows",
            "samsungs20_a13": "0 rows",
            "sharon_a14": "0 rows",
        },
    },
    "get_telegramContacts": {
        "name": "Telegram - Contacts",
        "description": (
            "Reports selected user_contacts_v7 entries and the existing per-main user_phones_v7 "
            "lookup. The uid column is reported as stored, without resolving a Telegram user or "
            "establishing contact or account identity."
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-03",
        "last_update_date": "2026-10-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'Both tables store their values as plain text. They are joined on the key column, so one '
            'contact can carry several phone numbers. A phone row whose deleted column is set is not '
            'listed. Imported is the integer the table stores, reported as stored. The uid column holds '
            'the contact id the client assigned to the device contact when it read the address book '
            '(contact_id in the client source). The output column uid (as stored) directly projects '
            'user_contacts_v7.uid. The client-local contact_id interpretation is retained historical '
            'research, not independently verified vendor semantics; no Telegram-user resolution or '
            "identity claim is made by this label. Reference: Telegram-Android, 'MessagesStorage.java "
            "(user_contacts_v7 insert)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L8306-L8318'
            ' This artifact now reads every admitted exact cache4.db main in the supplied input order, at'
            ' the direct files path or the explicitly bounded account1, account2 and account3 '
            'subdirectories. The subdirectory spelling is a source location, not proof of account '
            'identity or a complete version-specific storage layout. Each main keeps its own phone lookup'
            ' and contact query; observations from repeated inputs and aliases are retained without '
            'deduplication or cross-database joins. The Source File column is appended only when returned'
            ' rows combine more than one distinct contributing relative input origin; the artifact source'
            ' lists contributing mains in first-contribution order. Empty or query-failing inputs '
            'contribute no origin unless their contacts query actually returns rows. The existing truthy '
            'deleted-phone exclusion, duplicate phone sequence, falsey name rendering and ORDER BY fname '
            'are unchanged; equal-name ordering is unspecified. The historical client-source/identity '
            'interpretation above has not been independently verified against vendor Java or private '
            'samples by this correction. Original contribution credited to Alexis Brignoni. This '
            'header-only correction preserves all six native cells, conditional multi-origin Source File '
            'column, SQL, phone-key lookup and truthy deleted exclusion, falsey name rendering, '
            'input/contact occurrences and ordering, contributing-source union and all eleven sibling '
            'artifacts. No timestamp is introduced. Typed values, missing/NULL interpretation, vendor '
            'meaning and source/account association remain unresolved research or existing behavior.'
        ),
        "paths": (
            '*/org.telegram.messenger*/files/cache4.db*',
            '*/org.telegram.messenger*/files/account1/cache4.db*',
            '*/org.telegram.messenger*/files/account2/cache4.db*',
            '*/org.telegram.messenger*/files/account3/cache4.db*',
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "address-book",
        "sample_data": {
            "anne_a15": "4 rows",
            "hc_pixel8pro_a16": "1 row",
            "hc_pixel8pro_a17": "17 | 1 row",
            "kevin_pocox7_a15": "9 rows",
            "pixel7a_a14": "4 rows",
            "russell_pixel6a_a13": "1 row",
            "sharon_a14": "15 rows",
        },
    },
    "get_telegramUsers": {
        "name": "Telegram - Users",
        "description": (
            (
            'Reports users-table entries from each cache4.db read, including the existing display-name '
            'and username rendering, a converted positive status time and the stored status value. Status'
            ' Time does not establish a last-seen event or distinguish a status expiry.'
        )
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-03",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'The query selects uid, name and status from users in each cache4.db read. The existing name '
            "rendering splits on ';;;', strips the first component as Display Name and the final "
            'component as Username when more than one exists; intermediate components are not separately '
            'reported. Status Value preserves the selected status value. Status Time (existing '
            'conversion) keeps the existing expression: a truthy status greater than zero is passed to '
            'convert_unix_ts_to_utc, otherwise the time cell is blank. That helper converts through int '
            'and magnitude-based unit divisions before applying a UTC epoch; this label correction does '
            'not verify the stored unit or temporal meaning. It does not identify last activity, '
            'distinguish online expiry from offline last-online time, or resolve a user/account identity.'
            ' The query has no ORDER BY, filter, join or deduplication; returned duplicate rows remain. '
            'Each cache4.db matched at files/ or at files/account1 to files/account3 of an '
            'org.telegram.messenger package is read, one copy per package, Android user and folder: the '
            'same file under data/data, data/user/<n> or data_mirror/data_ce/<volume>/<n> is read once. '
            'When more than one database is read, a Source File column names the database of each row, '
            "and names are resolved inside the row's own database. The account folder is a location in "
            'the extraction and is not by itself proof of which account the rows belong to. Reading more '
            'than one database was checked on constructed databases only (2026-10-09). Historical notes '
            "described users.name as display name and username separated by ';;;', status as the cached "
            "status object's expires value, negative sentinels -100/-101/-102 for recently/last week/last"
            ' month and -1000/-1001/-1002 when by_me, and positive times as either offline last-online '
            'time or online expiry. Those client/version/constructor/sentinel interpretations and sample '
            'counts are retained as unverified historical research, not established by this correction. '
            "Reference retained for research: Telegram-Android, 'MessagesStorage.java (users insert)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L10666-L10675.'
            ' Original contribution credited to Alexis Brignoni. Unsupported value types, conversion '
            'range/unit limits, source/account association and client-status interpretation remain '
            'separate research limits.'
        ),
        "paths": (
            '*/org.telegram.messenger*/files/cache4.db*',
            '*/org.telegram.messenger*/files/account1/cache4.db*',
            '*/org.telegram.messenger*/files/account2/cache4.db*',
            '*/org.telegram.messenger*/files/account3/cache4.db*',
        ),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "111 rows",
            "hc_pixel8pro_a16": "48 rows",
            "hc_pixel8pro_a17": "17 | 80 rows",
            "kevin_pocox7_a15": "523 rows",
            "pixel7a_a14": "46 rows",
            "russell_pixel6a_a13": "2 rows",
            "samsungs20_a13": "4 rows",
            "sharon_a14": "8 rows",
        },
    },
    "get_telegramChats": {
        "name": "Telegram - Chats",
        "description": (
            "Parses the Telegram chat list from the dialogs table of cache4.db, including the chat's name from the users, chats or enc_chats table where it has one, the time of the last activity, unread counts and whether the chat is pinned or filed in the archive folder."
        ),
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-03",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'The did column is the dialog id. A user\'s is the users id, a group\'s or channel\'s is the '
            'chats id made negative, and a secret chat\'s is the low 32 bits of the enc_chats id with '
            'bit 62 set, and Chat is the name from that table. users and enc_chats store a name and '
            'username as name;;;username, shown here as name (@username), and this parser adds '
            '(secret chat) after a name from enc_chats. A folder entry, whose id has bit 61 set, has no '
            'name in these tables (makeFolderDialogId, '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L30-L32). The '
            'client writes these names in lower case (source in the notes of Telegram - Messages). '
            'Chat is blank where the table has no row for the id or an empty name. On '
            'anne_a15 the 1 row with a negative Dialog ID and on kevin_pocox7_a15 the 4 such rows have '
            'a name from chats. Reference: Telegram-Android, \'DialogObject.java (getDialogId, '
            'makeEncryptedDialogId)\', '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L61-L69 '
            'and '
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L113-L115. A folder_id '
            'of 1 is labelled Archived and any other value Main; that mapping is not sourced here. The '
            'message count is taken from the messages_v2 rows carrying the same dialog id, or from the '
            'messages rows in a database without a messages_v2 table. Each cache4.db'
            ' matched at files/ or at files/account1 to files/account3 of an org.telegram.messenger '
            'package is read, one copy per package, Android user and folder: the same file under '
            'data/data, data/user/<n> or data_mirror/data_ce/<volume>/<n> is read once. When more than '
            'one database is read, a Source File column names the database of each row, and names are '
            "resolved inside the row's own database. The account folder is a location in the extraction "
            'and is not by itself proof of which account the rows belong to. Reading more than one '
            'database was checked on constructed databases and, on samsung_a166u_a16_known_20261116, on '
            'an image: four databases were read, the Source File column was present, and three of them '
            'added no rows, so all 3 rows came from files/cache4.db. The dialog whose id equals the '
            "account owner's own user id is the chat with the owner, which the client titles Saved "
            'Messages; this parser writes Saved Messages in the Chat column for it, read from the user '
            'record of the userconf* preference file in the same package folder. On '
            'samsung_a166u_a16_known_20261116 one of the 3 rows is that dialog and reads Saved Messages; '
            'with no such file the dialog keeps the users-table name. Reference: Telegram-Android, '
            "'DialogObject.java (SavedMessages title for the self user)', "
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/DialogObject.java#L151-L152.'
        ),
        "paths": (
            '*/org.telegram.messenger*/files/cache4.db*',
            '*/org.telegram.messenger*/files/account1/cache4.db*',
            '*/org.telegram.messenger*/files/account2/cache4.db*',
            '*/org.telegram.messenger*/files/account3/cache4.db*',
            '*/org.telegram.messenger*/shared_prefs/userconf*.xml',
        ),
        "output_types": "standard",
        "artifact_icon": "messages",
        "sample_data": {
            "pixel3_a11": "Android 11 | org.telegram.messenger vc 20657 | 4 rows, messages table (no messages_v2)",
            "anne_a15": "6 rows",
            "hc_pixel8pro_a16": "1 row",
            "hc_pixel8pro_a17": "17 | 1 row",
            "kevin_pocox7_a15": "42 rows",
            "pixel7a_a14": "4 rows",
            "russell_pixel6a_a13": "1 row",
            "samsung_a166u_a16_known_20261116": "16 | 3 rows, 1 Saved Messages",
            "sharon_a14": "1 row",
        },
    },
    "get_telegramAccounts": {
        "name": "Telegram - Accounts",
        "description": (
            "Reports the existing decoded user-record and per-file configuration projections from "
            "selected Telegram userconf XML files, including lastContactsSyncTime through the "
            "existing datetime conversion and the stored last_call_phone_number value. These keys "
            "alone do not establish a contacts-sync event or a dialled call."
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-04",
        "last_update_date": "2026-11-16",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'Telegram supports several accounts on one device; slot 0 is stored in userconfing.xml, '
            'spelled that way by the client, and slots 1 to 3 in userconfig1.xml through userconfig3.xml.'
            ' The user key holds a base64-encoded TL user record, decoded here for the account id, names,'
            ' username and phone number. Three record constructors are read (0x215C4438, 0x31774388 and '
            '0xB1B8CC83, the current base TL_user, read on samsung_a166u_a16_known_20261116). Reference: '
            "Telegram-Android, 'TLRPC.java (TL_user readParams: flags, flags2, id:long, access_hash, "
            "names)', "
            'https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L22059-L22111.'
            ' A '
            'slot whose record uses another constructor is reported with those fields blank, or not '
            'reported at all when it also holds no passcode hash and no last_call_phone_number value. A '
            'passcode is in use when passcodeHash1 holds a value; passcodeType 0 is a PIN and 1 is a '
            'password. The client keeps these keys, autoLockIn and useFingerprint in userconfing.xml only'
            ' and they apply to the whole app, so the Passcode, Auto-Lock and useFingerprint (as stored) '
            'cells of a slot 1 to 3 row do not describe that slot. The useFingerprint (as stored) column '
            'is the stored value of that key, blank when the key is absent. Earlier research on the cited'
            ' client source read an absent key as defaulting to true; that reading was not rechecked '
            'here. The stored hash and salt are not reported, only whether they are present. The '
            'lastContactsSyncTime (stored value) column is the stored key passed through the existing '
            'integer/magnitude-normalizing UTC conversion when nonzero; zero, missing and invalid integer'
            ' text still render blank. The datetime annotation and conversion are unchanged. Historical '
            'references below state: The client sets it to the current time on a contacts sync and also '
            'to 23 hours before the current time when no value exists, so it is not by itself the time of'
            ' a sync. The last_call_phone_number (as stored) column retains the existing XML-derived key '
            'value, including existing attribute/text/empty fallback behavior, without inferring call '
            'direction or an event. The historical CallReceiver reference below attributes that key to an'
            ' incoming ringing number; vendor-version applicability is not verified by this header '
            'correction. The key was present in userconfing.xml on hc_pixel8pro_a16, hc_pixel8pro_a17, '
            'kevin_pocox7_a15, pixel7a_a14, russell_pixel6a_a13 and sharon_a14 and absent on '
            'samsungs20_a13 (counted on runs of 3 Oct 2026). Reference: Telegram-Android, '
            "'SharedConfig.java (passcodeHash1, passcodeType, autoLockIn)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/SharedConfig.java#L60-L61'
            ' and '
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/SharedConfig.java#L432-L444.'
            " Reference: Telegram-Android, 'UserConfig.java (preference file names)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/UserConfig.java#L412-L416.'
            " Reference: Telegram-Android, 'UserConfig.java (lastContactsSyncTime default)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/UserConfig.java#L304.'
            " Reference: Telegram-Android, 'CallReceiver.java', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/CallReceiver.java#L22-L30'
            ' Historical vendor defaults/global configuration/private sample observations and remaining '
            'constructor/source semantics are not newly verified or repaired. Original contribution '
            'credited to Alexis Brignoni; cited Telegram-Android research retained.'
        ),
        "paths": ('*/org.telegram.messenger*/shared_prefs/userconf*.xml',),
        "output_types": "standard",
        "artifact_icon": "user-circle",
        "sample_data": {
            "hc_pixel8pro_a16": "1 row",
            "hc_pixel8pro_a17": "17 | 1 row",
            "kevin_pocox7_a15": "1 row",
            "pixel7a_a14": "1 row",
            "russell_pixel6a_a13": "1 row",
            "samsung_a166u_a16_known_20261116": "16 | 1 row, User ID decoded from a 0xB1B8CC83 user record",
            "samsungs20_a13": "1 row",
            "sharon_a14": "1 row",
        },
    },
    "get_telegramPeerDetails": {
        "name": "Telegram - Peer Details",
        "description": (
            (
            'Reports selected user_settings entries with existing user-name and TL-prefix enrichment. The'
            ' pinned column is reported as stored; this report does not establish pin activity, state or '
            'ownership.'
        )
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-04",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'The info column holds a TL user full record. Across the record versions this parser covers, '
            'the about field follows the id and precedes the nested objects, so it is read directly; '
            'blocked is flag bit 0 (mask value 1) and needs no field read. Fields that sit after the '
            'nested settings and notification objects, such as the common chat count, are not read '
            'because those objects are not implemented. Names are resolved from the users table. The '
            'pinned (as stored) column is the user_settings pinned value as the table stores it, with no '
            'Yes or No rendering; what a value means is not established here. Historical research '
            "attributes this column to the record's pinned message id; that vendor attribution is "
            'retained but not independently verified here. Reference: Telegram-Android, '
            "'MessagesStorage.java (user_settings insert)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L7294-L7299.'
            " Reference: Telegram-Android, 'generated TlGen_UserFull.kt (record layout and flag bits)', "
            'https://github.com/DrKLO/Telegram/tree/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj_AppTests/src/androidTest/kotlin/org/telegram/tgnet/model/generated'
            ' The decoder/profile/blocked-layout claims and client-source links above are retained '
            'historical research, not newly verified. Each cache4.db matched at files/ or at '
            'files/account1 to files/account3 of an org.telegram.messenger package is read, one copy per '
            'package, Android user and folder: the same file under data/data, data/user/<n> or '
            'data_mirror/data_ce/<volume>/<n> is read once. When more than one database is read, a Source'
            " File column names the database of each row, and names are resolved inside the row's own "
            'database. The account folder is a location in the extraction and is not by itself proof of '
            'which account the rows belong to. Reading more than one database was checked on constructed '
            'databases only (2026-10-09). Peer/name association and constructor/version meanings remain '
            'unresolved. Original contribution credited to Alexis Brignoni.'
        ),
        "paths": (
            '*/org.telegram.messenger*/files/cache4.db*',
            '*/org.telegram.messenger*/files/account1/cache4.db*',
            '*/org.telegram.messenger*/files/account2/cache4.db*',
            '*/org.telegram.messenger*/files/account3/cache4.db*',
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "address-book",
        "sample_data": {
            "anne_a15": "6 rows",
            "hc_pixel8pro_a16": "2 rows",
            "hc_pixel8pro_a17": "17 | 2 rows",
            "kevin_pocox7_a15": "45 rows",
            "pixel7a_a14": "3 rows",
            "russell_pixel6a_a13": "2 rows",
            "samsungs20_a13": "1 row",
            "sharon_a14": "3 rows",
        },
    },
    "get_telegramChatDetails": {
        "name": "Telegram - Chat Details",
        "description": (
            (
            'Reports the existing cached chat_settings_v2 description and count projection from each '
            'cache4.db read. The partial TL decoder uses explicit 32-bit ID reads for two verified '
            'layer132 constructors; other recognized paths and reported fields keep their existing '
            'handling.'
        )
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-04",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'The info column is passed to the existing partial TL chat/channel decoder; names are '
            'resolved from chats and the output Chat ID remains the SQL uid, not the discarded inner TL '
            'id. Two explicit constructors use a signed 32-bit inner ID read: channelFull layer132 '
            '0x2f532f3c and chatFull layer132 0x49a0a5d9. Their readParams and serializeToStream '
            'declarations at Telegram-Android commit 45ab8f4308496e1f01026a97fcdb0d58a5274474 both use '
            'Int32 for that wire field despite inherited Java long storage. The selected channel class '
            'reads and writes kicked_count followed by banned_count under the same FLAG_2, with optional '
            'participants_count FLAG_0, admins_count FLAG_1 and online_count FLAG_13; the current '
            'paired-count projection is retained. The selected basic-chat class reads about then nested '
            'participants rather than these scalar counts; the existing early return after about is '
            'retained. These are bounded published-source layout observations, not proof of the app '
            'version or complete object validity in an acquired database. The other 44 recognized '
            'constructors keep the existing 64-bit ID read and have not been layout-certified by this '
            'correction; possible older no-banned layouts remain unverified. Fields after nested '
            'photo/notification/participants objects are not decoded, and the existing TL '
            'string/truncation/replacement and error behavior remain unchanged. Each cache4.db matched at'
            ' files/ or at files/account1 to files/account3 of an org.telegram.messenger package is read,'
            ' one copy per package, Android user and folder: the same file under data/data, data/user/<n>'
            ' or data_mirror/data_ce/<volume>/<n> is read once. When more than one database is read, a '
            "Source File column names the database of each row, and names are resolved inside the row's "
            'own database. The account folder is a location in the extraction and is not by itself proof '
            'of which account the rows belong to. Reading more than one database was checked on '
            'constructed databases only (2026-10-09). Historical notes recorded five tested records '
            '(Anne1 and Kevin4) on 3 Oct 2026 as channelFull layer225(4) and layer204(1). Those '
            'counts/version associations and private samples are historical, not revalidated by these '
            'source exceptions. Original contribution credited to Alexis Brignoni; Telegram-Android '
            'research retained. Verified source references: '
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L11713-L11969'
            ' and '
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/tgnet/TLObject.java#L15-L54.'
            ' Historical generated-layout reference retained: '
            'https://github.com/DrKLO/Telegram/tree/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj_AppTests/src/androidTest/kotlin/org/telegram/tgnet/model/generated.'
            ' TLObject flag constants match the numeric masks used locally; its external BitwiseUtils '
            'implementation was not independently verified. Source/account association, unsupported '
            'constructors, partial decoding, count meanings and broader version coverage remain research '
            'limits.'
        ),
        "paths": (
            '*/org.telegram.messenger*/files/cache4.db*',
            '*/org.telegram.messenger*/files/account1/cache4.db*',
            '*/org.telegram.messenger*/files/account2/cache4.db*',
            '*/org.telegram.messenger*/files/account3/cache4.db*',
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users-group",
        "sample_data": {
            "anne_a15": "1 row",
            "kevin_pocox7_a15": "4 rows",
        },
    },
    "get_telegramSaveToGallery": {
        "name": "Telegram - Save to Gallery Settings",
        "description": (
            "Reports the selected mainconfig.xml save-to-gallery preference renderings for private "
            "chats, groups and channels, plus the legacy setting when present. Video Size Limit "
            "preserves each nonempty decoded string; absent or empty decoded limits are labeled "
            "without inferring a client default, numeric unit or saved state."
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-04",
        "last_update_date": "2026-10-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Keys are <prefix>_save_gallery_photo, <prefix>_save_gallery_video and "
                 "<prefix>_save_gallery_limitVideo, where the prefix is user, groups or channels. Video "
                 "Size Limit reports a nonempty decoded string unchanged, including '0' and whitespace; an"
                 " absent key or empty decoded value is shown as 'Not stored or empty (decoded value)'. "
                 "This does not distinguish absence from explicit empty XML or establish a numeric unit or"
                 " applied client default. The existing XML value-attribute-or-text fallback and last "
                 "duplicate key assignment remain unchanged. Save Photos and Save Videos keep their "
                 "existing exact-'true' Yes/otherwise No rendering and absent-key 'Not set (app default, "
                 "off)' wording; that wording is not newly verified by this correction. Successful XML "
                 "parsing emits the three category rows; presence of save_gallery adds the existing"
                 " legacy row. Only the first selected mainconfig.xml is read; per-chat exceptions and "
                 "other preference states are not added. Historical notes cited a default of false for "
                 "photo/video and 104,857,600 bytes (100 MB) for limitVideo, and described older "
                 "save_gallery migration. Those client/version/default/unit claims and historical sample "
                 "counts have not been independently verified here. Reference retained for research: "
                 "Telegram-Android, 'SaveToGallerySettingsHelper.java (preference key names and "
                 "defaults)', "
                 "https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/SaveToGallerySettingsHelper.java#L161-L167."
                 " Original contribution credited to Alexis Brignoni. Missing-versus-empty/raw XML "
                 "representation, flag semantics, source/account association and client defaults remain "
                 "research limits.",
        "paths": ('*/org.telegram.messenger*/shared_prefs/mainconfig.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "3 rows",
            "hc_pixel8pro_a16": "3 rows",
            "hc_pixel8pro_a17": "17 | 3 rows",
            "kevin_pocox7_a15": "3 rows",
            "pixel7a_a14": "3 rows",
            "russell_pixel6a_a13": "3 rows",
            "samsungs20_a13": "3 rows",
            "sharon_a14": "3 rows",
        },
    },
    "get_telegramChannelMembers": {
        "name": "Telegram - Channel & Group Members",
        "description": (
            "Parses the channel and group membership Telegram cached, from the channel_users_v2 table of cache4.db, reporting the chat, the member and the date value stored with each row, which the client sets from the time it cached the list, with names resolved from the users and chats tables."
        ),
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-05",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'The dialog id, user id and date columns are stored as plain integers and are reported as '
            'such. The client sets date to the time it cached the participant list and lowers it by one '
            'second for each participant in list order, so it is not the date a member joined. Reference:'
            " Telegram-Android, 'MessagesStorage.java (updateChannelUsers)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/MessagesStorage.java#L7063-L7084.'
            ' The data column holds a TL channel participant record; the creator constructor is named '
            'where it appears and any other constructor is reported by its id rather than guessed at. The'
            ' membership cached here is what the client had retrieved, which is not necessarily the full '
            'member list of the chat. Each cache4.db matched at files/ or at files/account1 to '
            'files/account3 of an org.telegram.messenger package is read, one copy per package, Android '
            'user and folder: the same file under data/data, data/user/<n> or '
            'data_mirror/data_ce/<volume>/<n> is read once. When more than one database is read, a Source'
            " File column names the database of each row, and names are resolved inside the row's own "
            'database. The account folder is a location in the extraction and is not by itself proof of '
            'which account the rows belong to. Reading more than one database was checked on constructed '
            'databases only (2026-10-09).'
        ),
        "paths": (
            '*/org.telegram.messenger*/files/cache4.db*',
            '*/org.telegram.messenger*/files/account1/cache4.db*',
            '*/org.telegram.messenger*/files/account2/cache4.db*',
            '*/org.telegram.messenger*/files/account3/cache4.db*',
        ),
        "output_types": "standard",
        "artifact_icon": "users-group",
        "sample_data": {
            "anne_a15": "32 rows",
            "kevin_pocox7_a15": "64 rows",
        },
    },
    "get_telegramChatHints": {
        "name": "Telegram - Chat Hint Entries",
        "description": (
            "Reports the selected cache4.db chat_hints table entries with existing name enrichment "
            "and date conversion, ordered by stored rating descending. The stored rating and type do "
            "not establish chat frequency, use, scale or ownership."
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-05",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'The did, rating and date columns are stored as plain values. The type column is reported as '
            'stored because its values are not documented in the client source that was checked. The '
            'rating value is reported as stored. What it measures and its scale are not established. '
            'Artifact naming describes table entries only, not frequent chat events. Each cache4.db '
            'matched at files/ or at files/account1 to files/account3 of an org.telegram.messenger '
            'package is read, one copy per package, Android user and folder: the same file under '
            'data/data, data/user/<n> or data_mirror/data_ce/<volume>/<n> is read once. When more than '
            'one database is read, a Source File column names the database of each row, and names are '
            "resolved inside the row's own database. The account folder is a location in the extraction "
            'and is not by itself proof of which account the rows belong to. Reading more than one '
            'database was checked on constructed databases only (2026-10-09). Negative/zero/missing dates'
            ' remain blank under the existing policy; table/schema/version coverage, rating/type '
            'meanings, name/peer association and source-state selection remain unresolved. Original '
            'contribution credited to Alexis Brignoni; historical client-source and private sample '
            'observations are retained but not newly verified.'
        ),
        "paths": (
            '*/org.telegram.messenger*/files/cache4.db*',
            '*/org.telegram.messenger*/files/account1/cache4.db*',
            '*/org.telegram.messenger*/files/account2/cache4.db*',
            '*/org.telegram.messenger*/files/account3/cache4.db*',
        ),
        "output_types": "standard",
        "artifact_icon": "star",
        "sample_data": {
            "anne_a15": "4 rows",
            "hc_pixel8pro_a16": "1 row",
            "hc_pixel8pro_a17": "17 | 1 row",
            "pixel7a_a14": "1 row",
            "russell_pixel6a_a13": "1 row",
            "sharon_a14": "1 row",
        },
    },
    "get_telegramVoipLogs": {
        "name": "Telegram - VoIP Call Logs",
        "description": (
            "Parses the per-call WebRTC logs Telegram writes under cache/voip_logs. Each log "
            "is named for the call it belongs to, so the file records a call id and the span of "
            "its logged timestamps, independently of the message "
            "history."
        ),
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-05",
        "last_update_date": "2026-11-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": "The client names each log <call id>.log and each statistics log <call id>_stats.log "
                 "(Reference: Telegram-Android, 'VoIPHelper.java (getLogFilePath)', "
                 "https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/ui/Components/voip/VoIPHelper.java#L795-L816)."
                 " A phone call service message may carry the same id. That link was not checked here. The "
                 "timestamps inside the log carry no time zone. In the client source at this commit the log "
                 "writer formats them with localtime_r, so as device local time (Reference: Telegram-Android, "
                 "'LogSinkImpl.cpp', "
                 "https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/jni/voip/tgcalls/LogSinkImpl.cpp#L50-L63)."
                 " They are reported as recorded and only their difference is used for the logged span. Log "
                 "Last Modified (UTC) is the modification time the extraction records for the log file as "
                 "seconds since 1970 UTC: a zip member's NTFS or extended timestamp field, a tar member's "
                 "time, the file system time of a disk image, or the file's own time for a folder input. When "
                 "the tool reads no UTC modification time, Log Last Modified (UTC) is blank. If the input "
                 "holds a date and time with no zone, Log Last Modified (no zone, as stored) shows it as text,"
                 " with no zone conversion. That is the case for a FAT directory entry, an exFAT directory "
                 "entry (its stored UTC offset is not applied or shown here) and a zip entry from which no UTC"
                 " modification time is read, for example one with only its DOS date and time, or with an "
                 "extra field whose modification time is missing, 0 or unreadable. Which zone such a reading "
                 "is in is not established. A recorded time of 0 is treated as no time. Both columns are blank"
                 " when the input holds neither. A zip entry's DOS date and time is shown as decoded, with no "
                 "validity check, so an unset one reads 1980-00-00 00:00:00. Log Last Modified (no zone, as "
                 "stored) had no value on any row of the registered images in sample_data on a run of "
                 "2026-11-23. The reading was exercised on constructed FAT32, exFAT and DOS-only zip inputs "
                 "under two examiner time zones. The UTC column was blank, the no-zone column showed the value"
                 " decoded separately from the input for each file, and it did not change with the zone. On "
                 "pixel7a_a14 the log's zip member carries an extended timestamp. The logged span is the "
                 "difference between the first and last timestamp in the log and is not a call duration. "
                 "Approach adapted from a Telegram parser contributed by WriteBlocked in ALEAPP pull request "
                 "716.",
        "paths": ('*/org.telegram.messenger*/cache/voip_logs/*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "pixel7a_a14": "1 row",
        },
    },
    "get_telegramAutoDownload": {
        "name": "Telegram - Auto-Download Settings",
        "description": (
            (
            'Parses the Telegram media auto-download configuration from the mainconfig.xml shared '
            'preferences file. Reports each stored mobilePreset, wifiPreset, roamingPreset, preset0, '
            'preset1 and preset2 string: the enabled flag, the media types set for each category of chat '
            'and the size limits. Current Preset Key (as stored) is the stored currentMobilePreset, '
            'currentWifiPreset or currentRoamingPreset value for that network, blank when the key is '
            'absent. This report does not decide which string was in effect.'
        )
        ),
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-03",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            'Each preset is an underscore-separated string. The first four values are auto-download masks'
            ' for contacts, other private chats, groups and channels in that order, and each mask is a '
            'bit field of photo 1, audio 2, video 4 and document 8. The next four values are the photo, '
            'video, document and audio size limits in bytes, followed by preload video, preload music and'
            " the enabled flag. Reference: Telegram-Android, 'DownloadController.java (Preset string "
            "layout and AUTODOWNLOAD_TYPE masks)', "
            'https://github.com/DrKLO/Telegram/blob/45ab8f4308496e1f01026a97fcdb0d58a5274474/TMessagesProj/src/main/java/org/telegram/messenger/DownloadController.java.'
            ' Preference Key names the stored key a row was read from. A key that is absent or does not '
            'hold at least eleven underscore-separated values that read as integers gives no rows. Earlier research on the '
            'cited DownloadController source read the client as applying preset0, preset1 or preset2 when'
            " the current preset value for a network is 0, 1 or 2 and the network's own string otherwise,"
            ' with 3 as the value used when the key is absent; that reading was not rechecked for this '
            'change, so both the strings and the current preset values are reported as stored. Only the '
            'first matched mainconfig.xml is read.'
        ),
        "paths": ('*/org.telegram.messenger*/shared_prefs/mainconfig.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "download",
        "sample_data": {
            "anne_a15": "24 rows",
            "hc_pixel8pro_a16": "24 rows",
            "hc_pixel8pro_a17": "24 rows",
            "kevin_pocox7_a15": "24 rows",
            "pixel7a_a14": "24 rows",
            "russell_pixel6a_a13": "24 rows",
            "samsungs20_a13": "24 rows",
            "sharon_a14": "24 rows",
        },
    },
}

import base64
import datetime
import io
import os
import re
import sqlite3
import struct
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, logfunc, convert_unix_ts_to_utc, \
    get_sqlite_db_records, get_file_path, check_in_media, does_table_exist_in_db
from scripts.filetype import guess_mime
from scripts.sqlite_wal import (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED,
                                rows_not_in_current)


# --- TL deserialisation ------------------------------------------------------
# Telegram stores message objects in the data column using the TL wire format:
# a 4-byte little-endian constructor id followed by the object's fields.

_PEER_USER = 0x59511722
_PEER_CHAT = 0x36C6019A
_PEER_CHANNEL = 0xA2A5371E
# Layer 132 and older wrote the peer id as an Int32 under its own constructor.
# A device on an older Telegram build stores messages with these, and reading
# them as the 64-bit form misaligns every field that follows.
_PEER_USER_LEGACY = 0x9DB1BC6D
_PEER_CHAT_LEGACY = 0xBAD0E5BB
_PEER_CHANNEL_LEGACY = 0xBDDDE532

# TL_message constructors that read a second flags integer before the id:
# the current TL_message in TLRPC.java (0x7600B9D3, layer 227 on) and
# TL_legacy_message.java, classes TL_message_layer179 and newer. 0xA4E97F37 is
# not a class of its own: Message.TLdeserialize in TLRPC.java maps it to
# TL_message_layer179 beside 0x2357BF25, so it is read with that layout.
_MSG_WITH_FLAGS2 = {
    0x7600B9D3,
    0x95EF6F2B, 0x3AE56482, 0x9CB490E9, 0xB92F76CF, 0x9815CEC8,
    0xEABCDD4D, 0x96FDBBE9, 0x94345242, 0xBDE09C2E, 0x2357BF25,
    0xA4E97F37,
}
# Constructors that write from_rank (flags2 bit 12) after from_boosts_applied:
# TL_message_layer224, TL_message_layer226 and the current TL_message.
_MSG_WITH_FROM_RANK = {0x3AE56482, 0x95EF6F2B, 0x7600B9D3}
# Constructors that write guestchat_via_from (flags2 bit 19) after
# via_business_bot_id: TL_message_layer226 and the current TL_message.
_MSG_WITH_GUESTCHAT = {0x95EF6F2B, 0x7600B9D3}

# TL_message constructors without the second flags integer.
_MSG_NO_FLAGS2 = {
    0xA66C7EFC, 0x1E4C8A69, 0x76BEC211, 0x38116EE0, 0x85D6CBE2,
    0xBCE383D2, 0x58AE39C9, 0xF52E6B7F,
    0x452C0E65, 0x44F9B43D, 0x90DDDC11, 0xC09BE45F,
}
_MSG_ALL = _MSG_WITH_FLAGS2 | _MSG_NO_FLAGS2
# Constructors that read from_boosts_applied (flags bit 29) after from_id:
# TL_message_layer175 and TL_message_layer176 as well as every constructor
# that reads the second flags integer.
_MSG_WITH_FROM_BOOSTS = _MSG_WITH_FLAGS2 | {0xA66C7EFC, 0x1E4C8A69}
# Constructors that read saved_peer_id (flags bit 28) after peer_id:
# TL_message_layer173 and newer. The older readers have no such field.
_MSG_WITH_SAVED_PEER = _MSG_WITH_FLAGS2 | {0xA66C7EFC, 0x1E4C8A69, 0x76BEC211}
# TL_message_layer118 and the four classes before it in TLRPC.java
# (TL_message_layer117, TL_message_layer104, TL_message_layer72 and
# TL_message_layer68) read the same fields ahead of the text.
_MSG_LAYER118_AND_OLDER = {0xF52E6B7F, 0x452C0E65, 0x44F9B43D, 0x90DDDC11, 0xC09BE45F}
# TL_message_layer131, TL_message_layer123 and those read via_bot_id as an
# Int32; every newer constructor reads an Int64.
_MSG_VIA_BOT_INT32 = {0xBCE383D2, 0x58AE39C9} | _MSG_LAYER118_AND_OLDER
# TL_message_layer118 and older read from_id as a bare Int32 user id, with no
# peer constructor in front of it, and reply_to as a bare Int32
# reply_to_msg_id in place of a MessageReplyHeader object.
_MSG_BARE_FROM_AND_REPLY = _MSG_LAYER118_AND_OLDER

# Older message classes and the secret chat classes, as the fields their
# readers in TLRPC.java take before the date and the text. 'from' is a bare
# Int32 user id; a trailing '?' marks a field read only under its flag bit
# (from: 8, fwd: 2, via: 11, reply: 3). 'fwd_peer' is a Peer and an Int32
# date, 'fwd_user' an Int32 user id and an Int32 date, 'bool' a 4-byte Bool.
_OLD6 = ('flags', 'int32', 'from', 'peer', 'fwd_user?', 'reply?')
_SECRET = ('flags', 'int32', 'int32', 'from', 'peer')          # id, then ttl
_MSG_OLD_LAYOUTS = {
    0xC992E15C: ('flags', 'int32', 'from?', 'peer', 'fwd_peer?', 'via?', 'reply?'),  # TL_message_layer47
    0x5BA66C13: ('flags', 'int32', 'from?', 'peer', 'fwd_peer?', 'reply?'),   # TL_message_old7
    0x2BEBFA86: _OLD6,                                           # TL_message_old6
    0xF07814C8: _OLD6,                                           # TL_message_old5
    0xC3060325: _OLD6,                                           # TL_message_old4
    0xA7AB1991: _OLD6,                                           # TL_message_old3
    0x567699B3: ('flags', 'int32', 'from', 'peer'),              # TL_message_old2
    0x22EB6ABA: ('int32', 'from', 'peer', 'bool', 'bool'),       # TL_message_old
    0xA367E716: ('flags', 'int32', 'fwd_user', 'from', 'peer'),  # TL_messageForwarded_old2
    0x05F46804: ('int32', 'fwd_user', 'from', 'peer', 'bool', 'bool'),  # TL_messageForwarded_old
    0x555555FA: _SECRET,                                         # TL_message_secret
    # A Telegram-layout client with its code under org.potato: the reader for 0x81FF9C4A reads
    # flags, flags2, id, from_id (Int32, bit 8), the peer, a forward header this parser has no
    # reader for (bit 2), then
    # via_bot_id (Int32, bit 11) and reply_to_msg_id (Int32, bit 3) before the date and text.
    0x81FF9C4A: ('flags', 'int32', 'int32', 'from?', 'peer', 'fork_fwd?', 'via?', 'reply?'),
    0x555555F9: _SECRET,                                         # TL_message_secret_layer72
    0x555555F8: _SECRET,                                         # TL_message_secret_old
}
_OLD_FLAG_BITS = {'from?': 1 << 8, 'fwd_peer?': 1 << 2, 'fwd_user?': 1 << 2, 'fork_fwd?': 1 << 2,
                  'via?': 1 << 11, 'reply?': 1 << 3}
# TL_messageEmpty and TL_messageEmpty_layer122: an id and at most a peer.
_MSG_EMPTY = {0x90A6CA84, 0x83E5DE54}

# What a walk over a record that does not match the layout it was read with
# raises: a short read, an index past the end, or a peer constructor that is
# not one.
_WALK_ERRORS = (struct.error, IndexError, UnicodeDecodeError, ValueError)

# Every TL_messageService constructor defined by the client.
_MSG_SERVICE = {
    0x8C75C832,   # service class of the org.potato Telegram-layout client
    0x7A800E0A,   # TL_messageService
    0xD3D28540,   # TL_messageService_layer204
    0x2B085862,   # TL_messageService_layer195
    0x286FA604,   # TL_messageService_layer123
    0x9E19A1F6,   # TL_messageService_layer118
    0xC06B9607,   # TL_messageService_layer48
    0x1D86F70E,   # TL_messageService_old2
    0x9F8D60BB,   # TL_messageService_old
}

# Forward headers, as (constructor: (flag, kind) steps). A flag of 0 marks an
# unconditional field. Every field is a scalar, string or peer, so a forward
# header can always be stepped over.
_FWD_HEADERS = {
    0x4E4DF4BB: (   # TL_messageFwdHeader
        (1, 'peer'), (32, 'string'), (0, 'int32'), (4, 'int32'), (8, 'string'),
        (16, 'peer'), (16, 'int32'), (256, 'peer'), (512, 'string'),
        (1024, 'int32'), (64, 'string'),
    ),
    0x5F777DCE: (   # TL_messageFwdHeader_layer169
        (1, 'peer'), (32, 'string'), (0, 'int32'), (4, 'int32'), (8, 'string'),
        (16, 'peer'), (16, 'int32'), (64, 'string'),
    ),
}

# Reply headers. 'media', 'entities' and 'bytes' mark fields whose payload is a
# further object tree this parser does not implement; hitting one stops the
# structural walk and the text is recovered by anchoring on the date instead.
_REPLY_HEADERS = {
    0x1B97DD66: (   # TL_messageReplyHeader
        (16, 'int32'), (1, 'peer'), (32, 'fwd'), (256, 'media'), (2, 'int32'),
        (64, 'string'), (128, 'entities'), (1024, 'int32'), (2048, 'int32'),
        (4096, 'bytes'),
    ),
    0x6917560B: (   # TL_messageReplyHeader_layer223
        (16, 'int32'), (1, 'peer'), (32, 'fwd'), (256, 'media'), (2, 'int32'),
        (64, 'string'), (128, 'entities'), (1024, 'int32'), (2048, 'int32'),
    ),
    0xAFBC09DB: (   # TL_messageReplyHeader_layer207
        (16, 'int32'), (1, 'peer'), (32, 'fwd'), (256, 'media'), (2, 'int32'),
        (64, 'string'), (128, 'entities'), (1024, 'int32'),
    ),
    0x6EEBCABD: (   # TL_messageReplyHeader_layer166
        (16, 'int32'), (1, 'peer'), (32, 'fwd'), (256, 'media'), (2, 'int32'),
        (64, 'string'), (128, 'entities'),
    ),
    0xA6D57763: (   # TL_messageReplyHeader_layer165; the id is unconditional
        (0, 'int32'), (1, 'peer'), (2, 'int32'),
    ),
}

# Story reply headers carry no flags field.
_REPLY_STORY_HEADERS = {
    0x0E5AF939: (('peer',), ('int32',)),    # TL_messageReplyStoryHeader
    0x9C98BFC1: (('int64',), ('int32',)),   # TL_messageReplyStoryHeader_layer173
}


class _TLReader:
    """Minimal reader for the TL wire format."""

    def __init__(self, data):
        self.stream = io.BytesIO(data)

    def read_int32(self):
        return struct.unpack('<i', self.stream.read(4))[0]

    def read_uint32(self):
        return struct.unpack('<I', self.stream.read(4))[0]

    def read_int64(self):
        return struct.unpack('<q', self.stream.read(8))[0]

    def read_string(self):
        length = self.stream.read(1)[0]
        if length < 254:
            data = self.stream.read(length)
            consumed = length + 1
        else:
            length = int.from_bytes(self.stream.read(3), 'little')
            data = self.stream.read(length)
            consumed = length + 4
        self.stream.read((4 - consumed % 4) % 4)   # TL pads to a 4-byte boundary
        return data.decode('utf-8', 'replace')

    def read_peer(self):
        constructor = self.read_uint32()
        if constructor in (_PEER_USER, _PEER_CHAT, _PEER_CHANNEL):
            return self.read_int64()
        if constructor in (_PEER_USER_LEGACY, _PEER_CHAT_LEGACY,
                           _PEER_CHANNEL_LEGACY):
            return self.read_int32()
        raise ValueError(f'unexpected peer constructor {constructor:#x}')

    def read_from_id(self):
        """A from_id as the client's dialog id: negative for a group or channel peer."""
        position = self.stream.tell()
        constructor = self.read_uint32()
        self.stream.seek(position)
        value = self.read_peer()
        if constructor in (_PEER_USER, _PEER_USER_LEGACY):
            return value
        return -value


# Service message headers, as (reads_flags, steps) up to but excluding the
# action. Layouts from the client's generated TL model.
_SERVICE_HEADERS = {
    0x7A800E0A: (True, ((0, 'int32'), (256, 'peer'), (0, 'peer'),
                        (268435456, 'peer'), (8, 'reply'), (0, 'int32'))),
    0xD3D28540: (True, ((0, 'int32'), (256, 'peer'), (0, 'peer'),
                        (8, 'reply'), (0, 'int32'))),
    0x2B085862: (True, ((0, 'int32'), (256, 'peer'), (0, 'peer'),
                        (8, 'reply'), (0, 'int32'))),
    0x286FA604: (True, ((0, 'int32'), (256, 'peer'), (0, 'peer'),
                        (8, 'reply'), (0, 'int32'))),
    0x9E19A1F6: (True, ((0, 'int32'), (256, 'int32'), (0, 'peer'),
                        (8, 'int32'), (0, 'int32'))),
    0xC06B9607: (True, ((0, 'int32'), (256, 'int32'), (0, 'peer'), (0, 'int32'))),
    0x1D86F70E: (True, ((0, 'int32'), (0, 'int32'), (0, 'peer'), (0, 'int32'))),
    0x9F8D60BB: (False, ((0, 'int32'), (0, 'int32'), (0, 'peer'), (0, 'int32'),
                         (0, 'int32'), (0, 'int32'))),
    # The org.potato client's service class reads flags2 and the id before from_id, so its
    # sender is the third step (the optional third element names the sender's step).
    0x8C75C832: (True, ((0, 'int32'), (0, 'int32'), (256, 'int32'), (0, 'peer'),
                        (8, 'int32'), (0, 'int32')), 2),
}

# Human labels for every TL_messageAction constructor the client defines.
_ACTION_NAMES = {
    0x031224c3: 'Joined chat by invite link',
    0x08557637: 'Star gift',
    0x0d999256: 'Topic created',
    0x15cefd00: 'User added to chat',
    0x16605e3e: 'Managed bot created',
    0x26077b99: 'Star gift unique',
    0x2a9fadc5: 'Giveaway results',
    0x2c8f2a25: 'Suggest birthday',
    0x2e3ae60e: 'Star gift unique',
    0x2ffe2f7a: 'Conference call',
    0x31518e9b: 'Requested peer',
    0x31c48347: 'Gift code',
    0x332ba9ed: 'Giveaway launch',
    0x34f762f3: 'Star gift unique',
    0x399674dc: 'Poll delete answer',
    0x3c134d7b: 'Auto-delete timer changed',
    0x3e2793ba: 'No forwards request',
    0x40699cd0: 'Payment sent',
    0x41b3e202: 'Payment refunded',
    0x45d5b021: 'Gift stars',
    0x4717e8a5: 'Star gift',
    0x4792929b: 'Screenshot taken',
    0x47dd8079: 'Web view data sent me',
    0x488a7337: 'User added to chat',
    0x48e91302: 'Gift premium',
    0x502f92f7: 'Invited to group call',
    0x5060a3f4: 'Chat wallpaper changed',
    0x51bdb021: 'Group upgraded to supergroup',
    0x56d03994: 'Gift code',
    0x57de635e: 'Profile photo suggested',
    0x5d20bae8: 'Change community',
    0x5e3cfc4b: 'User added to chat',
    0x678c2e09: 'Gift code',
    0x69f916f8: 'Suggested post refund',
    0x6c6274fa: 'Gift premium',
    0x70ef8294: 'Contact joined Telegram',
    0x73ada76b: 'Star gift purchase offer declined',
    0x76b9f11a: 'Invited to group call',
    0x774278d4: 'Star gift purchase offer',
    0x7a0d7f42: 'Group call',
    0x7fcb13a8: 'Chat photo changed',
    0x80e11a7f: 'Phone call',
    0x84b88578: 'Paid messages price',
    0x87e2f155: 'Giveaway results',
    0x8f31b327: 'Payment sent me',
    0x92a72876: 'Game score',
    0x94bd38ed: 'Message pinned',
    0x95728543: 'Star gift unique',
    0x95d2ac92: 'Channel created',
    0x95ddcf69: 'Suggested post success',
    0x95e3f807: 'Chat photo removed',
    0x95e3fbef: 'Chat photo removed',
    0x96163f56: 'Payment sent',
    0x98e0d697: 'Proximity alert triggered',
    0x9bb3ef44: 'Star gift',
    0x9da1cd6c: 'Poll append answer',
    0x9fbab604: 'History cleared',
    0xa43f30cc: 'User removed from chat',
    0xa6638b9a: 'Group created',
    0xa80f51e4: 'Giveaway launch',
    0xa8a3c699: 'Gift ton',
    0xaa1afbfd: 'Auto-delete timer changed',
    0xaa786345: 'Chat theme changed',
    0xaba0f5c6: 'Gift premium',
    0xabe9affe: 'Bot allowed',
    0xac1f1fcd: 'Paid messages refunded',
    0xacdfcb81: 'Star gift unique',
    0xb00c47a2: 'Prize stars',
    0xb055eaee: 'Migrated from group',
    0xb07ed085: 'New creator pending',
    0xb18a431c: 'Topic edited',
    0xb2ae9b0c: 'User removed from chat',
    0xb3a07661: 'Group call scheduled',
    0xb4c38cb5: 'Web view data sent',
    0xb5a1ce5a: 'Chat title changed',
    0xb6aef7b0: 'Empty action',
    0xb91bbd3a: 'Chat theme changed',
    0xbc44a927: 'Chat wallpaper changed',
    0xbcd71419: 'Paid messages price',
    0xbd47cbad: 'Group created',
    0xbf7d6572: 'Content protection toggled',
    0xc0787d6d: 'Set same chat wall paper',
    0xc0944820: 'Topic edited',
    0xc516d679: 'Bot allowed',
    0xc624b16e: 'Payment sent',
    0xc7edbc83: 'Todo append tasks',
    0xc83d6aec: 'Gift premium',
    0xcc02aa6d: 'Boost apply',
    0xcc7c5c89: 'Todo completions',
    0xd2cfdb0e: 'Gift code',
    0xd8f4f0a7: 'Star gift',
    0xd95c6154: 'Telegram Passport data sent',
    0xdb596550: 'Star gift',
    0xe1037f92: 'Group upgraded to supergroup',
    0xe188503b: 'Chat owner changed',
    0xe6c31522: 'Star gift unique',
    0xe7e75f97: 'Attach menu bot allowed',
    0xea2c31d3: 'Star gift',
    0xea3948e9: 'Migrated from group',
    0xebbca3cb: 'Joined chat by request',
    0xee7a1596: 'Suggested post approval',
    0xf24de7fa: 'Star gift',
    0xf3f25f76: 'Contact joined Telegram',
    0xf89cf5e8: 'Joined chat by invite link',
    0xfae69f56: 'Custom action',
    0xfe77345d: 'Requested peer',
    0xffa00ccc: 'Payment sent me',
}

# TlGen_Vector writes this constructor, then a count, then the elements.
_VECTOR = 0x1CB5C415

# InputGroupCall variants carried by TL_messageActionInviteToGroupCall.
_INPUT_GROUP_CALLS = {
    0xD8AA840F: ('int64', 'int64'),   # TL_inputGroupCall: id, access_hash
    0xFE06823F: ('string',),          # TL_inputGroupCallSlug: slug
    0x8C10603F: ('int32',),           # TL_inputGroupCallInviteMessage: msg_id
}

# Bare constructors carried by TL_messageActionPhoneCall.
_DISCARD_REASONS = {
    0x85E42301: 'missed',
    0xE095C1A0: 'disconnected',
    0x57ADC690: 'hung up',
    0xFAF7E8C9: 'busy',
}

# Payload readers for the actions that carry detail worth reporting. Each entry
# is (flags?, steps); a step of (flag, kind, label) with flag 0 is unconditional.
_ACTION_PAYLOADS = {
    0xB5A1CE5A: (False, ((0, 'string', 'title'),)),                  # ChatEditTitle
    0xBD47CBAD: (False, ((0, 'string', 'title'),
                         (0, 'vector-int64', 'members'))),           # ChatCreate
    0xA6638B9A: (False, ((0, 'string', 'title'),
                         (0, 'vector-int32', 'members'))),           # ChatCreate_layer132
    0x15CEFD00: (False, ((0, 'vector-int64', 'users'),)),            # ChatAddUser
    0x488A7337: (False, ((0, 'vector-int32', 'users'),)),            # ChatAddUser_layer132
    0x502F92F7: (False, ((0, 'groupcall', 'call'),
                         (0, 'vector-int64', 'users'))),             # InviteToGroupCall
    0x76B9F11A: (False, ((0, 'groupcall', 'call'),
                         (0, 'vector-int32', 'users'))),             # InviteToGroupCall_layer132
    0xA43F30CC: (False, ((0, 'int64', 'user'),)),                    # ChatDeleteUser
    0x031224C3: (False, ((0, 'int64', 'inviter'),)),                 # ChatJoinedByLink
    0xFAE69F56: (False, ((0, 'string', 'message'),)),                # CustomAction
    0x92A72876: (False, ((0, 'int64', 'game'), (0, 'int32', 'score'))),  # GameScore
    0x3C134D7B: (True, ((0, 'int32', 'timer seconds'),)),                  # SetMessagesTTL
    0x80E11A7F: (True, ((0, 'int64', 'call id'), (1, 'reason', 'outcome'),
                        (2, 'int32', 'duration seconds'))),          # PhoneCall
    0x98E0D697: (False, ((0, 'peer', 'from'), (0, 'peer', 'to'),
                         (0, 'int32', 'metres'))),                   # GeoProximityReached
    0xC624B16E: (True, ((0, 'string', 'currency'), (0, 'int64', 'amount'))),  # PaymentSent
}


def _read_action_payload(reader, constructor):
    """Read the detail fields of an action, when one is implemented for it."""
    entry = _ACTION_PAYLOADS.get(constructor)
    if entry is None:
        return ''
    reads_flags, steps = entry
    flags = reader.read_uint32() if reads_flags else 0
    parts = []
    for flag, kind, label in steps:
        if flag and not flags & flag:
            continue
        if kind == 'int32':
            value = reader.read_int32()
        elif kind == 'int64':
            value = reader.read_int64()
        elif kind == 'string':
            value = reader.read_string()
        elif kind == 'peer':
            value = reader.read_peer()
        elif kind == 'reason':
            value = _DISCARD_REASONS.get(reader.read_uint32(), 'unknown')
        elif kind in ('vector-int64', 'vector-int32'):
            if reader.read_uint32() != _VECTOR:
                return ', '.join(parts)
            count = reader.read_int32()
            if count < 0 or count > 10000:
                return ', '.join(parts)
            read = reader.read_int64 if kind == 'vector-int64' else reader.read_int32
            members = [str(read()) for _ in range(count)]
            if not members:
                continue
            value = ', '.join(members)
        elif kind == 'groupcall':
            fields = _INPUT_GROUP_CALLS.get(reader.read_uint32())
            if fields is None:
                return ', '.join(parts)
            values = []
            for field in fields:
                if field == 'int64':
                    values.append(str(reader.read_int64()))
                elif field == 'int32':
                    values.append(str(reader.read_int32()))
                else:
                    values.append(reader.read_string())
            value = values[0] if values else ''
        else:
            return ''
        if kind == 'string' and not value:
            continue
        parts.append(f'{label} {value}')
    return ', '.join(parts)


def _decode_service(reader, constructor, result):
    """Walk a service message header into result: its from_id and its action.

    result is filled as the walk goes, so a header that cannot be walked to
    its end still gives the fields read before that point. In every header
    but one the second field is from_id; result['sender'] is set once that slot
    has been passed, to None when the record's flags say it holds no from_id. An
    entry with a third element names the step that holds from_id.
    """
    entry = _SERVICE_HEADERS.get(constructor)
    if entry is None:
        return
    reads_flags, steps = entry[0], entry[1]
    sender_at = entry[2] if len(entry) > 2 else 1
    flags = reader.read_uint32() if reads_flags else 0
    for position, (flag, kind) in enumerate(steps):
        value = None
        if flag and not flags & flag:
            pass
        elif kind == 'int32':
            value = reader.read_int32()
        elif kind == 'peer':
            value = reader.read_from_id() if position == sender_at else reader.read_peer()
        elif kind == 'reply':
            if not _skip_reply_header(reader):
                return
        if position == sender_at:
            result['sender'] = value
    action = reader.read_uint32()
    name = _ACTION_NAMES.get(action)
    if name is None:
        result['action'] = f'Unrecognised action {action:#010x}'
        return
    try:
        detail = _read_action_payload(reader, action)
    except (struct.error, IndexError, UnicodeDecodeError, ValueError):
        detail = ''
    result['action'] = f'{name} ({detail})' if detail else name


def _attach_path(blob):
    """The local media path the client appends when it stores a message.

    Telegram writes the message record and then the attachment path as a
    trailing TL string, so the path is read from the end of the blob. Walking
    forward to it would require decoding the media objects, which this parser
    does not implement. A candidate is accepted only when its length byte, its
    contents and the TL padding account for the blob exactly to its final byte,
    which is what distinguishes the real trailing field from a coincidental
    run of bytes.
    """
    if not isinstance(blob, bytes) or len(blob) < 6:
        return ''
    end = len(blob)
    while end > 0 and blob[end - 1] == 0:        # TL pads to a 4-byte boundary
        end -= 1
    for length in range(1, 255):
        start = end - length
        marker = start - 1
        if marker < 0:
            break
        if blob[marker] != length:
            continue
        consumed = length + 1
        if marker + consumed + ((4 - consumed % 4) % 4) != len(blob):
            continue
        try:
            text = blob[start:end].decode('utf-8')
        except UnicodeDecodeError:
            continue
        if text.startswith('/'):
            return text
    return ''


def _skip_fields(reader, flags, steps):
    """Step over a flag-driven field list. False when a field is not implemented."""
    for flag, kind in steps:
        if flag and not flags & flag:
            continue
        if kind == 'int32':
            reader.read_int32()
        elif kind == 'int64':
            reader.read_int64()
        elif kind == 'string':
            reader.read_string()
        elif kind == 'peer':
            reader.read_peer()
        elif kind == 'fwd':
            if not _skip_fwd_header(reader):
                return False
        else:                       # media, entities, bytes
            return False
    return True


def _skip_fwd_header(reader):
    """Step over a MessageFwdHeader. False when the constructor is unknown."""
    constructor = reader.read_uint32()
    steps = _FWD_HEADERS.get(constructor)
    if steps is None:
        return False
    return _skip_fields(reader, reader.read_uint32(), steps)


def _skip_reply_header(reader):
    """Step over a MessageReplyHeader. False when it cannot be fully stepped."""
    constructor = reader.read_uint32()
    story = _REPLY_STORY_HEADERS.get(constructor)
    if story is not None:
        for (kind,) in story:
            if kind == 'peer':
                reader.read_peer()
            elif kind == 'int64':
                reader.read_int64()
            else:
                reader.read_int32()
        return True
    steps = _REPLY_HEADERS.get(constructor)
    if steps is None:
        return False
    return _skip_fields(reader, reader.read_uint32(), steps)


def _text_after_date(blob, start, date):
    """Recover the message text of a blob whose header could not be walked.

    A forward or reply header nests further optional objects, so the offset of
    the text cannot be reached by walking the structure without implementing
    those objects as well. The date field sits immediately before the text and
    its value is known independently, from the row's own date column, so the
    text is located by finding that value and reading the string that follows.
    The candidate is accepted only when it is a well-formed TL string that
    decodes as strict UTF-8, and the first match is used; when nothing
    validates the text is reported as unavailable rather than guessed at.
    """
    if not date:
        return None
    needle = struct.pack('<i', date)
    position = blob.find(needle, start)
    while position != -1:
        try:
            reader = _TLReader(blob[position + 4:])
            length = blob[position + 4]
            if length < 254 and position + 5 + length <= len(blob):
                candidate = blob[position + 5:position + 5 + length]
                candidate.decode('utf-8')          # strict: rejects a bad offset
                return reader.read_string()
        except (UnicodeDecodeError, IndexError, struct.error):
            pass
        position = blob.find(needle, position + 1)
    return None


def _decode_old_message(reader, blob, constructor, date):
    """Walk one of the _MSG_OLD_LAYOUTS records, positioned after its constructor."""
    flags = 0
    sender = None
    forwarded = False
    reply = False
    for kind in _MSG_OLD_LAYOUTS[constructor]:
        if kind == 'flags':
            flags = reader.read_uint32()
            continue
        bit = _OLD_FLAG_BITS.get(kind)
        if bit is not None and not flags & bit:
            continue
        kind = kind.rstrip('?')
        if kind == 'from':
            sender = reader.read_int32()
        elif kind == 'peer':
            reader.read_peer()
        elif kind == 'fwd_peer':
            reader.read_peer()
            reader.read_int32()
            forwarded = True
        elif kind == 'fwd_user':
            reader.read_int32()
            reader.read_int32()
            forwarded = True
        elif kind == 'fork_fwd':
            # A forward header this parser has no reader for: the text is looked for
            # after the row's date, as for other headers that cannot be walked.
            return {'sender': sender, 'forwarded': True,
                    'text': _text_after_date(blob, reader.stream.tell(), date)}
        else:                       # int32, bool, via, reply: four bytes each
            reader.read_int32()
            reply = reply or kind == 'reply'
    stored_date = reader.read_int32()
    if date and stored_date != date:
        return {'sender': sender, 'forwarded': forwarded, 'reply': reply,
                'text': _text_after_date(blob, 0, date)}
    return {'sender': sender, 'date': stored_date, 'text': reader.read_string(),
            'forwarded': forwarded, 'reply': reply, 'structural': True}


def _decode_message_blob(blob, date=None):
    """Decode a messages_v2 data blob.

    Returns a dict with the sender id and message text when the constructor is
    known. Messages carrying a forward or reply header fall back to
    _text_after_date, because those headers nest further optional objects.
    """
    if not isinstance(blob, bytes) or len(blob) < 8:
        return {}
    reader = _TLReader(blob)
    constructor = reader.read_uint32()
    if constructor in _MSG_SERVICE:
        service = {'service': True}
        try:
            _decode_service(reader, constructor, service)
        except _WALK_ERRORS:
            pass
        return service
    if constructor in _MSG_EMPTY:
        return {'empty': True}
    if constructor in _MSG_OLD_LAYOUTS:
        return _decode_old_message(reader, blob, constructor, date)
    if constructor not in _MSG_ALL:
        return {'unknown': constructor}

    flags = reader.read_uint32()
    flags2 = reader.read_uint32() if constructor in _MSG_WITH_FLAGS2 else 0
    reader.read_int32()                                  # message id
    sender = None
    if flags & (1 << 8):
        if constructor in _MSG_BARE_FROM_AND_REPLY:
            sender = reader.read_int32()                 # from_id, a bare user id
        else:
            sender = reader.read_from_id()
    if constructor in _MSG_WITH_FROM_BOOSTS and flags & (1 << 29):
        reader.read_int32()                              # from_boosts_applied
    if constructor in _MSG_WITH_FROM_RANK and flags2 & (1 << 12):
        reader.read_string()                             # from_rank
    reader.read_peer()                                   # peer_id
    if constructor in _MSG_WITH_SAVED_PEER and flags & (1 << 28):
        reader.read_peer()                               # saved_peer_id
    forwarded = bool(flags & (1 << 2))
    if forwarded:
        position = reader.stream.tell()
        if not _skip_fwd_header(reader):
            return {'sender': sender, 'forwarded': True,
                    'text': _text_after_date(blob, position, date)}
    if flags & (1 << 11):
        if constructor in _MSG_VIA_BOT_INT32:
            reader.read_int32()                          # via_bot_id
        else:
            reader.read_int64()                          # via_bot_id
    if constructor in _MSG_WITH_FLAGS2 and flags2 & 1:
        reader.read_int64()                              # via_business_bot_id
    if constructor in _MSG_WITH_GUESTCHAT and flags2 & (1 << 19):
        reader.read_peer()                               # guestchat_via_from
    reply = bool(flags & (1 << 3))
    if reply and constructor in _MSG_BARE_FROM_AND_REPLY:
        reader.read_int32()                              # reply_to_msg_id
    elif reply:
        position = reader.stream.tell()
        if not _skip_reply_header(reader):
            return {'sender': sender, 'reply': True,
                    'text': _text_after_date(blob, position, date)}
    stored_date = reader.read_int32()
    if date and stored_date != date:
        # The walk drifted; the date column is authoritative, so fall back.
        return {'sender': sender, 'forwarded': forwarded, 'reply': reply,
                'text': _text_after_date(blob, 0, date)}
    return {'sender': sender, 'date': stored_date, 'text': reader.read_string(),
            'forwarded': forwarded, 'reply': reply, 'structural': True}


def _decode_message_row(blob, date=None):
    """_decode_message_blob for one table row, which must not cost the table.

    A record that does not match the layout its constructor is read with ends
    the walk with one of _WALK_ERRORS. The row is still reported from the
    table's own columns: the text is looked for after the row's date value,
    and the error is returned so the caller can log it.
    """
    try:
        return _decode_message_blob(blob, date)
    except _WALK_ERRORS as exc:
        return {'undecoded': f'{type(exc).__name__}: {exc}',
                'text': _text_after_date(blob, 0, date)}


_SECRET_CHAT_BIT = 0x4000000000000000


_SECRET_MESSAGES = frozenset((0x555555FA, 0x555555F9, 0x555555F8))


def _secret_chat_users(db_file):
    """Map a secret chat's dialog id to the user id its enc_chats row names."""
    if not does_table_exist_in_db(db_file, 'enc_chats'):
        return {}
    return {_SECRET_CHAT_BIT | (uid & 0xFFFFFFFF): user for uid, user in
            get_sqlite_db_records(db_file, 'SELECT uid, user FROM enc_chats') or []}


def _is_secret_message(blob):
    """Whether a record is of a secret chat class, which cuts from_id to 32 bits."""
    return bool(blob) and len(blob) >= 4 and struct.unpack_from('<I', blob)[0] in _SECRET_MESSAGES


def _full_user_id(cut_id, candidates):
    """The one candidate user id whose low 32 bits are cut_id, or None."""
    matches = {user for user in candidates
               if user is not None and user & 0xFFFFFFFF == cut_id & 0xFFFFFFFF}
    return matches.pop() if len(matches) == 1 else None


def _is_user_dialog(dialog_id):
    """Whether a dialog id names a user, as the client's DialogObject.isUserDialog.

    A group or channel dialog id is negative. A secret chat and a folder are
    positive with bit 62 or bit 61 set, and neither is a user id.
    """
    if not isinstance(dialog_id, int) or dialog_id <= 0:
        return False
    return not dialog_id & 0x6000000000000000


# --- shared helpers ----------------------------------------------------------

def _split_user_name(name):
    """users.name stores 'display name;;;username'."""
    if not name:
        return '', ''
    parts = name.split(';;;')
    display = parts[0].strip() if parts else ''
    username = parts[-1].strip() if len(parts) > 1 else ''
    return display, username


def _user_label(name):
    """'Display name (@username)' from a stored user name, or the display name alone."""
    display, username = _split_user_name(name)
    return f'{display} (@{username})' if username else display


def _name_lookup(db_file):
    """Map a dialog id to a display name, using the users, chats and enc_chats tables.

    The client names a user's dialog by the user id, a group's or channel's by its id made
    negative, and a secret chat's by its id with bit 62 set (DialogObject.java, getDialogId and
    makeEncryptedDialogId), while each table holds its own id without the sign or the bit. The
    keys are the dialog ids, so a user and a group with the same number keep their own names.
    """
    names = {}
    for uid, name in get_sqlite_db_records(db_file, 'SELECT uid, name FROM users') or []:
        names[uid] = _user_label(name)
    if does_table_exist_in_db(db_file, 'chats'):
        for uid, name in get_sqlite_db_records(db_file, 'SELECT uid, name FROM chats') or []:
            if name:
                names[-uid] = name
    if does_table_exist_in_db(db_file, 'enc_chats'):
        for uid, name in get_sqlite_db_records(db_file, 'SELECT uid, name FROM enc_chats') or []:
            label = _user_label(name)
            if label:
                names[_SECRET_CHAT_BIT | (uid & 0xFFFFFFFF)] = f'{label} (secret chat)'
    return names


# --- artifacts ---------------------------------------------------------------

_ACCOUNT_DIRS = ('account1', 'account2', 'account3')
# The opt-in path (_cache4_mains with any_package) also admits account4, which a
# Telegram-layout client may use; the artifacts pinned to the official package do not.
_ALL_ACCOUNT_DIRS = _ACCOUNT_DIRS + ('account4',)


def _android_user(prefix):
    """The Android user a package folder belongs to, from the folders above it.

    data/data, data/user/<n> and data_mirror/data_ce/<volume>/<n> are views of
    one user's storage. Any other location is kept apart under its own path.
    """
    if prefix[-2:] == ['data', 'data']:
        return '0'
    if len(prefix) >= 2 and prefix[-2] == 'user' and prefix[-1].isdigit():
        return prefix[-1]
    if len(prefix) >= 3 and prefix[-3] == 'data_ce' and prefix[-1].isdigit():
        return prefix[-1]
    return '/'.join(prefix)


def _is_telegram_layout(db_file):
    """True when a cache4.db holds the dialogs and users tables and a messages table."""
    return (does_table_exist_in_db(db_file, 'dialogs') and does_table_exist_in_db(db_file, 'users')
            and (does_table_exist_in_db(db_file, 'messages_v2')
                 or does_table_exist_in_db(db_file, 'messages')))


def _cache4_mains(context, any_package=False):
    """(staged path, path in the extraction) of each cache4.db to read.

    A database is admitted at <package>/files/ or <package>/files/account1 to
    account3 (account4 with any_package) of an org.telegram.messenger package, and one copy is kept per
    package, Android user and folder, in the order the files were found. With
    any_package, a database of another package is admitted too when it has the
    Telegram tables (_is_telegram_layout).
    """
    relative_of = getattr(context, 'get_relative_path', None)
    mains = []
    seen = set()
    for found in context.get_files_found():
        path = str(found)
        relative = relative_of(path) if relative_of else path
        parts = str(relative).replace('\\', '/').split('/')
        if parts[-1] != 'cache4.db':
            continue
        if len(parts) >= 3 and parts[-2] == 'files':
            package_at, folder = len(parts) - 3, ''
        elif len(parts) >= 4 and parts[-2] in (_ALL_ACCOUNT_DIRS if any_package
                                               else _ACCOUNT_DIRS) and parts[-3] == 'files':
            package_at, folder = len(parts) - 4, parts[-2]
        else:
            continue
        package = parts[package_at]
        if not package.startswith('org.telegram.messenger') and not (
                any_package and _is_telegram_layout(path)):
            continue
        key = (_android_user(parts[:package_at]), package, folder)
        if key in seen:
            continue
        seen.add(key)
        mains.append((path, str(relative)))
    return mains


def _conversation_prefix(relative):
    """'<Android user>:<package>:<folder>' of a cache4.db that _cache4_mains admitted.

    These are the three values _cache4_mains keeps databases apart by, so no two databases that
    are read share a prefix. The folder is files, or account1 to account4.
    """
    parts = str(relative).replace('\\', '/').split('/')
    package_at = len(parts) - (3 if parts[-2] == 'files' else 4)
    return f'{_android_user(parts[:package_at])}:{parts[package_at]}:{parts[-2]}'


def _own_user_ids(context):
    """Own user id per Telegram account, read from the userconf* preference files.

    The client stores the signed-in user's own TL user record under the 'user'
    key of a shared-preferences file: userconfing.xml for account slot 0 and
    userconfig1.xml to userconfig3.xml for slots 1 to 3. The record is decoded
    by the same reader the Accounts artifact uses. The result is keyed by the
    package root and the account slot, so a database is matched to the file in
    its own container. Reference: Telegram-Android, 'UserConfig.java
    (getPreferences, "userconfing" for account 0, "userconfig" + account
    otherwise)',
    https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/messenger/UserConfig.java#L412-L416.
    """
    own = {}
    for found in context.get_files_found():
        path = str(found).replace('\\', '/')
        base = path.rsplit('/', 1)[-1]
        if not (base.startswith('userconf') and base.endswith('.xml')):
            continue
        marker = '/shared_prefs/' + base
        if not path.endswith(marker):
            continue
        root = path[:-len(marker)]
        digits = ''.join(ch for ch in base if ch.isdigit())
        slot = int(digits) if digits else 0
        try:
            xml_root = ET.parse(str(found)).getroot()
        except ET.ParseError:
            continue
        values = {element.get('name'): (element.get('value') or element.text or '')
                  for element in xml_root}
        uid = _decode_account_user(values.get('user', '')).get('id')
        if uid:
            own.setdefault(root, {})[slot] = uid
    return own


def _own_id_for_db(db_file, own_ids):
    """The account owner's own user id for a cache4.db, or None when unknown.

    The database's own container and account folder decide which userconf* file
    holds the owner: files/cache4.db is slot 0, files/account1 to
    files/account3 are slots 1 to 3.
    """
    parts = str(db_file).replace('\\', '/').split('/')
    if parts[-1] != 'cache4.db':
        return None
    if len(parts) >= 3 and parts[-2] == 'files':
        slot, root = 0, '/'.join(parts[:-2])
    elif len(parts) >= 4 and parts[-2] in _ALL_ACCOUNT_DIRS and parts[-3] == 'files':
        slot, root = _ALL_ACCOUNT_DIRS.index(parts[-2]) + 1, '/'.join(parts[:-3])
    else:
        return None
    return own_ids.get(root, {}).get(slot)


def _rows_per_main(context, data_headers, rows_of, any_package=False):
    """Run rows_of(db_file) over each cache4.db; name the database when several are read."""
    mains = _cache4_mains(context, any_package)
    data_list = []
    for db_file, relative in mains:
        rows = rows_of(db_file)
        if len(mains) > 1:
            rows = [tuple(row) + (relative,) for row in rows]
        data_list.extend(rows)
    if len(mains) > 1:
        data_headers += ('Source File',)
    return data_headers, data_list, '\n'.join(db_file for db_file, _ in mains)


# messages_v2 is keyed on PRIMARY KEY(mid, uid). A row whose key another state in the
# write-ahead log holds and the current state does not is reported as Recovered.
_MESSAGES_SQL = 'SELECT mid, uid, date, out, read_state, data FROM messages_v2'
_MESSAGE_KEY = (0, 1)
# The older messages table, which a Telegram-layout client may keep in place of messages_v2,
# is keyed on mid alone. It is read only when the database has no messages_v2 table.
_LEGACY_MESSAGES_SQL = 'SELECT mid, uid, date, out, read_state, data FROM messages'
_LEGACY_MESSAGE_KEY = (0,)
_WAL_KINDS = (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED)
_ORIGIN_LIVE = 'Live'
_ORIGIN_RECOVERED = 'Recovered'
_METHOD_WAL_STATES = 'WAL committed states'
_METHOD_WAL_UNCOMMITTED = 'WAL uncommitted frames'


def _recovery_location(name, spans):
    """(method, location) for a key read in the states spans names."""
    parts = []
    committed, earlier = spans['committed'], spans['earlier']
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
        return _METHOD_WAL_UNCOMMITTED, f'{name}-wal, frames after the last commit'
    return _METHOD_WAL_STATES, '; '.join(parts)


def _removed_messages(db_file, live_keys, query=_MESSAGES_SQL, key_columns=_MESSAGE_KEY,
                      label='Telegram - Messages'):
    """Rows of query whose key another state in the write-ahead log holds and the current
    state does not, read through scripts/sqlite_wal.py (messages_v2 unless told otherwise).

    Returns [(row, method, location)], one per key: the row as the newest state holding the
    key stored it (a committed state before the previous log generation before the frames
    after the last commit).
    """
    try:
        _columns, found, wal = rows_not_in_current(str(db_file), query,
                                                   key_columns=key_columns, include=_WAL_KINDS)
    except (sqlite3.Error, OSError) as ex:
        logfunc(f'{label}: write-ahead log not read for {os.path.basename(db_file)}: {ex}')
        return []
    if wal.log:
        logfunc(f'{label}: {wal.summary()}')
    by_key = {}
    for item in found:
        key = tuple(item.values[i] for i in key_columns)
        if key in live_keys:
            continue
        rank = ((2, item.last_state) if item.first_state is not None else
                (1, item.earlier_generation[1]) if item.earlier_generation else (0, 0))
        entry = by_key.setdefault(key, {'row': item.values, 'rank': rank, 'committed': None,
                                        'earlier': None})
        if rank > entry['rank']:
            entry['row'], entry['rank'] = item.values, rank
        for slot, span in (('committed', (item.first_state, item.last_state)
                            if item.first_state is not None else None),
                           ('earlier', item.earlier_generation)):
            if span:
                old = entry[slot]
                entry[slot] = span if old is None else (min(old[0], span[0]), max(old[1], span[1]))
    name = os.path.basename(str(db_file))
    return [(entry['row'], *_recovery_location(name, entry)) for entry in by_key.values()]


@artifact_processor
def get_telegramMessages(context):
    data_headers = (
        ('Timestamp', 'datetime'),
        'Direction',
        'Sender',
        'Chat',
        'Message',
        ('Media File', 'media'),
        'Message Note',
        'Dialog ID',
        'Sender ID',
        'Record Origin',
        'Recorded Media Path',
        'Read State',
        'Message ID',
        'Recovery Method',
        'Recovery Location',
        'Downloaded Files on Device',
        'Conversation Key',
    )
    own_ids = _own_user_ids(context)
    device_index = _device_path_index(context)
    _FILE_TO_PATH_READ.clear()
    def rows_of(db_file):
        data_list = []
        names = _name_lookup(db_file)
        secret_users = _secret_chat_users(db_file)
        own_id = _own_id_for_db(db_file, own_ids)
        conversation_prefix = _conversation_prefix(context.get_relative_path(db_file))
        downloads = _downloads_by_message(db_file, device_index, context)

        # Basename index of whatever media directories the extraction carried.
        media_index = {}
        for found in context.get_files_found():
            path = str(found)
            normalized = path.replace('\\', '/')
            if '/org.telegram.messenger' not in normalized:
                continue
            if '/cache/' not in normalized and '/files/Telegram/' not in normalized:
                continue
            if os.path.isfile(path):
                media_index.setdefault(normalized.rsplit('/', 1)[-1], path)

        if does_table_exist_in_db(db_file, 'messages_v2'):
            query, key_columns = _MESSAGES_SQL, _MESSAGE_KEY
        else:
            query, key_columns = _LEGACY_MESSAGES_SQL, _LEGACY_MESSAGE_KEY
        live = [tuple(row) for row in get_sqlite_db_records(db_file, query) or []]
        records = [(row, _ORIGIN_LIVE, '', '') for row in live]
        records.extend((row, _ORIGIN_RECOVERED, method, location) for row, method, location
                       in _removed_messages(db_file, {tuple(row[i] for i in key_columns)
                                                      for row in live},
                                            query=query, key_columns=key_columns))
        records.sort(key=lambda record: (record[0][2] is None, record[0][2] or 0))
        for (mid, uid, date, out, read_state, blob), origin, method, location in records:
            decoded = _decode_message_row(blob, date)
            text = decoded.get('text') or ''
            note = '' if text else 'No text read'
            if decoded.get('service'):
                note = 'Service message'
                action = decoded.get('action')
                text = f'[{action}]' if action else '[Service message]'
            elif decoded.get('unknown') is not None:
                note = 'Unrecognised record'
                text = f"[Unrecognised message constructor {decoded['unknown']:#010x}]"
            elif decoded.get('empty'):
                note = 'Empty record'
                text = '[Empty message record]'
            elif 'sender' in decoded and not decoded.get('structural') and not text:
                # The walk stopped before the text and the search after the date
                # found none. A walked record whose text is empty stays empty.
                note = 'Text not recovered'
                if decoded.get('forwarded'):
                    text = '[Forwarded message, text not recovered]'
                elif decoded.get('reply'):
                    text = '[Reply, text not recovered]'
                else:
                    text = '[Message text not recovered]'
            elif decoded.get('undecoded'):
                logfunc(f'Telegram - Messages: message {mid} in dialog {uid} could not be '
                        f"walked ({decoded['undecoded']}); the row is reported from the "
                        'table columns'
                        + (', with the text found after its date' if text else ''))
                if not text:
                    note = 'Record not decoded'
                    text = '[Message not decoded]'
            sender_id = decoded.get('sender')
            sender_known = True
            if sender_id is not None and _is_secret_message(blob):
                full_id = _full_user_id(sender_id, (own_id, secret_users.get(uid)))
                # A cut id is not looked up: it can equal another user's or a group's id.
                sender_known = full_id is not None
                if sender_known:
                    sender_id = full_id
            if sender_id is None and not out:
                # The record gave no from_id. Where the walk read past the from_id
                # slot the dialog id is used. Where it did not, the dialog id is
                # used only when it names a user: in a group or channel it names
                # the chat.
                if 'sender' in decoded or _is_user_dialog(uid):
                    sender_id = uid
            attach = _attach_path(blob)
            media_ref = ''
            if attach:
                local = media_index.get(attach.replace('\\', '/').rsplit('/', 1)[-1])
                if local:
                    media_ref = check_in_media(file_path=local)
            downloaded = downloads.get((uid, mid), [])
            if not media_ref:
                renderable = next((local for local, _, size in downloaded
                                   if size and _is_playable_media(local)), None)
                if renderable:
                    media_ref = check_in_media(file_path=renderable) or ''

            chat_name = ('Saved Messages' if own_id is not None and uid == own_id
                         else names.get(uid, ''))
            data_list.append((
                convert_unix_ts_to_utc(date),
                'Outgoing' if out else 'Incoming',
                names.get(sender_id, '') if sender_known else '',
                chat_name,
                text,
                media_ref,
                note,
                uid,
                sender_id if sender_id is not None else '',
                origin,
                attach,
                read_state,
                mid,
                method,
                location,
                '\n'.join(relative + ('' if size else ' (0 bytes)')
                          for _, relative, size in downloaded),
                f'{conversation_prefix}:{uid}',
            ))
        return data_list

    headers, data_list, sources = _rows_per_main(context, data_headers, rows_of, any_package=True)
    if _FILE_TO_PATH_READ:
        sources = '\n'.join([sources] + sorted(_FILE_TO_PATH_READ)) if sources else \
            '\n'.join(sorted(_FILE_TO_PATH_READ))
    return headers, data_list, sources


# /mnt/pass_through/<n>/emulated/<user>/ is another view of /data/media/<user>/ (as in
# exoplayerCachedMedia.py).
_FILE_TO_PATH_READ = set()
_PASS_THROUGH_VIEW = re.compile(r'(^|/)mnt/pass_through/\d+/emulated/(\d+)/')
_SHARED_STORAGE = re.compile(r'(?:^|/)data/media/(\d+)/(.+)$')
_APP_STORAGE = re.compile(r'(?:^|/)data/(?:data|user/(\d+))/(org\.telegram\.messenger[^/]*/.+)$')


def _is_playable_media(path):
    """Whether a file's own bytes are an image, a video or audio (scripts/filetype.py)."""
    try:
        with open(path, 'rb') as handle:
            head = handle.read(8192)
    except OSError:
        return False
    mime = guess_mime(head) or ''
    return mime.split('/', 1)[0] in ('image', 'video', 'audio')


def _device_path(relative):
    """The path the device itself gave a file found in the extraction, or None."""
    path = _PASS_THROUGH_VIEW.sub(lambda m: f'{m.group(1)}data/media/{m.group(2)}/',
                                  str(relative).replace('\\', '/'))
    match = _SHARED_STORAGE.search(path)
    if match:
        return f'/storage/emulated/{match.group(1)}/{match.group(2)}'
    match = _APP_STORAGE.search(path)
    if match:
        return f'/data/user/{match.group(1) or 0}/{match.group(2)}'
    return None


def _device_path_index(context):
    """{device path: staged path} for the files this artifact found."""
    index = {}
    for found in context.get_files_found():
        path = str(found)
        if not os.path.isfile(path):
            continue
        device = _device_path(context.get_relative_path(path))
        if device:
            index.setdefault(device, path)
    return index


def _downloads_by_message(db_file, device_index, context):
    """{(dialog id, message id): [(staged path, extraction path, size)]} from the
    file_to_path.db beside a cache4.db, for the recorded files that are present.

    The client writes paths_by_dialog_id for a download twice: the temp and
    parts files when it starts (FileLoadOperation.java start) and the final
    file when it finishes (FileLoader.java didFinishLoadingFile), each with
    MessageObject.getDialogId() and getId() (FilePathDatabase.java
    saveFileDialogId, FileLoader.java getFileMetadataFromParent). A story is
    written with message id 0 and is not a message. Files whose name does not
    end in .temp come first, files outside cache/ before those in it.
    """
    path = os.path.join(os.path.dirname(str(db_file)), 'file_to_path.db')
    if not os.path.isfile(path):
        return {}
    if not does_table_exist_in_db(path, 'paths_by_dialog_id'):
        logfunc('Telegram - Messages: file_to_path.db has no paths_by_dialog_id table '
                '(an older client), so no download is linked to a message from it')
        return {}
    rows = get_sqlite_db_records(
        path, 'SELECT path, dialog_id, message_id FROM paths_by_dialog_id '
              'WHERE message_id != 0') or []
    found = {}
    for recorded, dialog_id, message_id in rows:
        recorded = str(recorded or '')
        if recorded.startswith('/sdcard/'):
            recorded = '/storage/emulated/0/' + recorded[len('/sdcard/'):]
        elif recorded.startswith('/data/data/'):
            recorded = '/data/user/0/' + recorded[len('/data/data/'):]
        local = device_index.get(recorded)
        if local:
            found.setdefault((dialog_id, message_id), []).append(
                (local, str(context.get_relative_path(local)).replace('\\', '/'),
                 os.path.getsize(local)))
    for files in found.values():
        files.sort(key=lambda item: (item[1].endswith('.temp'), '/cache/' in item[1], item[1]))
    _FILE_TO_PATH_READ.add(path)
    return found


# unread_push_messages is keyed on PRIMARY KEY(uid, mid). topicId and is_reaction were added
# by later migrations, so the query names only the columns the database has.
_PUSH_COLUMNS = ('uid', 'mid', 'date', 'data', 'fm', 'name', 'uname', 'flags', 'topicId',
                 'is_reaction')
_PUSH_KEY = (0, 1)


def _push_query(db_file):
    """The SELECT for unread_push_messages, or None when the database has no such table."""
    present = {row[1] for row in get_sqlite_db_records(
        db_file, 'PRAGMA table_info(unread_push_messages)') or []}
    if not present:
        return None
    return 'SELECT ' + ', '.join(column if column in present else 'NULL'
                                 for column in _PUSH_COLUMNS) + ' FROM unread_push_messages'


@artifact_processor
def get_telegramPushMessages(context):
    data_headers = (
        ('Timestamp', 'datetime'),
        'Dialog ID',
        'Name',
        'User Name',
        'Notification Text',
        'Message',
        'In messages_v2',
        'Record Origin',
        'Reaction Flag',
        'Flags',
        'Topic ID',
        'Message ID',
        'Recovery Method',
        'Recovery Location',
    )

    def rows_of(db_file):
        query = _push_query(db_file)
        if query is None:
            return []
        has_messages = bool(list(get_sqlite_db_records(
            db_file, "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'messages_v2'")
                                 or []))
        in_messages = {(uid, mid) for mid, uid in get_sqlite_db_records(
            db_file, 'SELECT mid, uid FROM messages_v2') or []} if has_messages else set()
        live = [tuple(row) for row in get_sqlite_db_records(db_file, query) or []]
        records = [(row, _ORIGIN_LIVE, '', '') for row in live]
        records.extend((row, _ORIGIN_RECOVERED, method, location) for row, method, location
                       in _removed_messages(db_file, {row[:2] for row in live}, query,
                                            _PUSH_KEY, 'Telegram - Push Messages'))
        records.sort(key=lambda record: (record[0][2] is None, record[0][2] or 0))
        data_list = []
        for (uid, mid, date, blob, notification, name, user_name, flags, topic,
             reaction), origin, method, location in records:
            decoded = _decode_message_row(blob, date) if blob else {}
            if decoded.get('undecoded'):
                logfunc(f'Telegram - Push Messages: message {mid} in dialog {uid} could not be '
                        f"walked ({decoded['undecoded']})")
            data_list.append((
                convert_unix_ts_to_utc(date),
                uid,
                name or '',
                user_name or '',
                notification or '',
                decoded.get('text') or '',
                ('Yes' if (uid, mid) in in_messages else 'No') if has_messages else '',
                origin,
                reaction if reaction is not None else '',
                flags,
                topic if topic is not None else '',
                mid,
                method,
                location,
            ))
        return data_list

    return _rows_per_main(context, data_headers, rows_of)


@artifact_processor
def get_telegramContacts(context):
    data_headers = (
        "uid (as stored)",
        'First Name',
        'Last Name',
        'Phone Numbers',
        'Imported',
        'Device Contact Key',
    )
    data_list = []
    origins = []
    contributors = []
    for db_file in context.get_files_found():
        relative = context.get_relative_path(db_file)
        parts = relative.replace('\\', '/').split('/')
        if not parts or parts[-1] != 'cache4.db':
            continue
        if len(parts) >= 3 and parts[-2] == 'files':
            package = parts[-3]
        elif len(parts) >= 4 and parts[-2] in ('account1', 'account2', 'account3') and parts[-3] == 'files':
            package = parts[-4]
        else:
            continue
        if not package.startswith('org.telegram.messenger'):
            continue
        phones = {}
        for key, phone, deleted in get_sqlite_db_records(
                db_file, 'SELECT key, phone, deleted FROM user_phones_v7') or []:
            if deleted:
                continue
            phones.setdefault(key, []).append(phone)
        query = 'SELECT key, uid, fname, sname, imported FROM user_contacts_v7 ORDER BY fname'
        contributed = False
        for key, uid, fname, sname, imported in get_sqlite_db_records(db_file, query) or []:
            data_list.append((
                uid,
                fname or '',
                sname or '',
                ', '.join(phones.get(key, [])),
                imported,
                key,
            ))
            origins.append(relative)
            contributed = True
        if contributed:
            contributors.append(db_file)
    if len(set(origins)) > 1:
        data_headers += ('Source File',)
        data_list = [row + (origin,) for row, origin in zip(data_list, origins)]
    return data_headers, data_list, '\n'.join(dict.fromkeys(contributors))


@artifact_processor
def get_telegramUsers(context):
    data_headers = (
        ("Status Time (existing conversion)", 'datetime'),
        'User ID',
        'Display Name',
        'Username',
        'Status Value',
    )
    def rows_of(db_file):
        data_list = []
        for uid, name, status in get_sqlite_db_records(
                db_file, 'SELECT uid, name, status FROM users') or []:
            display, username = _split_user_name(name)
            last_seen = convert_unix_ts_to_utc(status) if status and status > 0 else ''
            data_list.append((last_seen, uid, display, username, status))
        return data_list

    return _rows_per_main(context, data_headers, rows_of)


@artifact_processor
def get_telegramChats(context):
    data_headers = (
        ('Last Activity', 'datetime'),
        'Dialog ID',
        'Chat',
        'Messages Stored',
        'Unread Count',
        'Pinned',
        'Folder',
    )
    own_ids = _own_user_ids(context)
    def rows_of(db_file):
        data_list = []
        names = _name_lookup(db_file)
        own_id = _own_id_for_db(db_file, own_ids)
        counts = {}
        table = 'messages_v2' if does_table_exist_in_db(db_file, 'messages_v2') else 'messages'
        for uid, total in get_sqlite_db_records(
                db_file, f'SELECT uid, count(*) FROM {table} GROUP BY uid') or []:
            counts[uid] = total

        query = '''SELECT did, date, unread_count, pinned, folder_id
                   FROM dialogs ORDER BY date DESC'''
        for did, date, unread, pinned, folder_id in get_sqlite_db_records(db_file, query) or []:
            chat_name = ('Saved Messages' if own_id is not None and did == own_id
                         else names.get(did, ''))
            data_list.append((
                convert_unix_ts_to_utc(date),
                did,
                chat_name,
                counts.get(did, 0),
                unread,
                'Yes' if pinned else '',
                'Archived' if folder_id == 1 else 'Main',
            ))
        return data_list

    return _rows_per_main(context, data_headers, rows_of)


# TL_user constructors whose prefix is flags, flags2, id, then the optional
# access hash, names, username and phone. TL_user_layer184, TL_user_layer218 and the
# current base TL_user. Reference: Telegram-Android, 'TLRPC.java (class TL_user,
# constructor 0xB1B8CC83, readParams flags, flags2, id:long, access_hash, names)',
# https://github.com/DrKLO/Telegram/blob/21f7d109da6ab3506c9e9577f98c6a38771ab335/TMessagesProj/src/main/java/org/telegram/tgnet/TLRPC.java#L22059-L22111.
_USER_RECORDS = {0x215C4438, 0x31774388, 0xB1B8CC83}

_PASSCODE_TYPES = {0: 'PIN', 1: 'Password'}


def _decode_account_user(raw):
    """Decode the base64 TL user record stored under the 'user' key."""
    try:
        blob = base64.b64decode(raw)
    except (ValueError, TypeError):
        return {}
    if len(blob) < 16:
        return {}
    reader = _TLReader(blob)
    if reader.read_uint32() not in _USER_RECORDS:
        return {}
    try:
        flags = reader.read_uint32()
        reader.read_uint32()                       # flags2
        user = {'id': reader.read_int64()}
        if flags & 1:
            reader.read_int64()                    # access_hash
        for bit, name in ((2, 'first_name'), (4, 'last_name'),
                          (8, 'username'), (16, 'phone')):
            if flags & bit:
                user[name] = reader.read_string()
        return user
    except (struct.error, IndexError, UnicodeDecodeError):
        return {}


@artifact_processor
def get_telegramAccounts(context):
    data_headers = (
        ("lastContactsSyncTime (stored value)", 'datetime'),
        'Account Slot',
        'User ID',
        'First Name',
        'Last Name',
        'Username',
        'Phone',
        'Passcode',
        'Auto-Lock',
        'useFingerprint (as stored)',
        "last_call_phone_number (as stored)",
    )
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        path = str(file_found)
        name = os.path.basename(path.replace('\\', '/'))
        if not name.startswith('userconf') or not name.endswith('.xml'):
            continue
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as err:
            logfunc(f'Telegram accounts: could not parse {path}: {err}')
            continue
        values = {element.get('name'): (element.get('value') or element.text or '')
                  for element in root}
        user = _decode_account_user(values.get('user', ''))
        digits = ''.join(ch for ch in name if ch.isdigit())
        slot = digits if digits else '0'

        if not user and not values.get('passcodeHash1') \
                and not values.get('last_call_phone_number'):
            continue                                # an unused account slot

        passcode_hash = values.get('passcodeHash1', '')
        if passcode_hash:
            kind = _PASSCODE_TYPES.get(_as_int(values.get('passcodeType')), 'Unknown')
            passcode = f'Set ({kind})'
        else:
            passcode = 'Not set'
        auto_lock = _as_int(values.get('autoLockIn'))
        sync = _as_int(values.get('lastContactsSyncTime'))

        data_list.append((
            convert_unix_ts_to_utc(sync) if sync else '',
            slot,
            user.get('id', ''),
            user.get('first_name', ''),
            user.get('last_name', ''),
            user.get('username', ''),
            user.get('phone', ''),
            passcode,
            f'{auto_lock} seconds' if auto_lock else '',
            values.get('useFingerprint', ''),
            values.get('last_call_phone_number', ''),
        ))
        sources.append(path)

    return data_headers, data_list, '\n'.join(sources) if sources else ''


def _as_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


# TL user full records whose prefix is flags, then optionally flags2, then the
# id and the about string. Layouts from the generated TlGen_UserFull.kt.
_USER_FULL_FLAGS2 = {
    0x06CBE645, 0x22FF3E85, 0xCC997720, 0x1F58E369, 0x979D2376, 0x4D975BBC,
    0xD2234EA0, 0x99E78045, 0x29DE80BE, 0x7E63CE1F, 0x3FD81E28, 0xC577B5AD,
    0xA02BC13E,
}
_USER_FULL_NO_FLAGS2 = {
    0xCF366521, 0x8C72EA81, 0xC4B1FC3F, 0xF8D32AED, 0x93EADB53, 0x4FE1CC86,
    0xB9B12C6C,
}
_USER_FULL = _USER_FULL_FLAGS2 | _USER_FULL_NO_FLAGS2


def _decode_user_full(blob):
    """Read the about text and blocked flag from a TL user full record."""
    if not isinstance(blob, bytes) or len(blob) < 12:
        return {}
    reader = _TLReader(blob)
    constructor = reader.read_uint32()
    if constructor not in _USER_FULL:
        return {'unknown': constructor}
    try:
        flags = reader.read_uint32()
        if constructor in _USER_FULL_FLAGS2:
            reader.read_uint32()
        reader.read_int64()                              # id
        about = reader.read_string() if flags & 2 else ''
        return {'about': about, 'blocked': bool(flags & 1)}
    except (struct.error, IndexError, UnicodeDecodeError):
        return {}


@artifact_processor
def get_telegramPeerDetails(context):
    data_headers = (
        'User ID',
        'Name',
        'Username',
        'Bio',
        'Blocked',
        "pinned (as stored)",
    )
    def rows_of(db_file):
        data_list = []
        names = {}
        for uid, name in get_sqlite_db_records(db_file, 'SELECT uid, name FROM users') or []:
            names[uid] = _split_user_name(name)

        query = 'SELECT uid, info, pinned FROM user_settings'
        for uid, blob, pinned in get_sqlite_db_records(db_file, query) or []:
            decoded = _decode_user_full(blob)
            if decoded.get('unknown') is not None:
                bio = f"[Unrecognised record {decoded['unknown']:#010x}]"
                blocked = ''
            else:
                bio = decoded.get('about', '')
                blocked = 'Yes' if decoded.get('blocked') else 'No' if decoded else ''
            display, username = names.get(uid, ('', ''))
            data_list.append((uid, display, username, bio, blocked, pinned))
        return data_list

    return _rows_per_main(context, data_headers, rows_of)


# TL chat/channel full records, grouped by the shape of the readable prefix.
# A: flags, flags2, id, about, then the counts.
# B: flags, id, about, then the counts.
# C: flags, id, about only, which is the basic group record.
_CHAT_FULL_A = {
    0x0F2BCB6F,
    0x44C054A7,
    0x52D6806B,
    0x723027BD,
    0x9FF3B858,
    0xA04E8D3A,
    0xBBAB348D,
    0xE07429DE,
    0xE4E0B29D,
    0xEA68A619,
    0xF2355507,
}
_CHAT_FULL_B = {
    0x03648977,
    0x10916653,
    0x17F45FCF,
    0x1C87A71A,
    0x2548C037,
    0x2D895C74,
    0x2F532F3C,
    0x548C3F93,
    0x56662E2E,
    0x59CFF963,
    0x76AF5481,
    0x7A7DE4F7,
    0x95CB5F57,
    0x97BEE562,
    0x9882E516,
    0x9E341DDF,
    0xC3D5512F,
    0xE13C3D20,
    0xE9B27A17,
    0xEF3A6ACD,
    0xF0E6672A,
    0xFAB31AA3,
}
_CHAT_FULL_C = {
    0x0DC8C181,
    0x1B7C9DB3,
    0x22A235DA,
    0x2633421B,
    0x46A6FFB4,
    0x49A0A5D9,
    0x4DBDC099,
    0x8A1E2983,
    0xC9D31138,
    0xCBB7A507,
    0xD18EE226,
    0xF06C4018,
    0xF3474AF6,
}
_CHAT_FULL = _CHAT_FULL_A | _CHAT_FULL_B | _CHAT_FULL_C


def _decode_chat_full(blob):
    """Read the description and member counts from a chat or channel record."""
    if not isinstance(blob, bytes) or len(blob) < 12:
        return {}
    reader = _TLReader(blob)
    constructor = reader.read_uint32()
    if constructor not in _CHAT_FULL:
        return {'unknown': constructor}
    try:
        flags = reader.read_uint32()
        if constructor in _CHAT_FULL_A:
            reader.read_uint32()                         # flags2
        reader.read_int32() if constructor in (0x2F532F3C, 0x49A0A5D9) else reader.read_int64()  # pylint: disable=expression-not-assigned
        record = {'about': reader.read_string()}
        if constructor in _CHAT_FULL_C:
            return record                                # basic group: no counts
        if flags & 1:
            record['participants'] = reader.read_int32()
        if flags & 2:
            record['admins'] = reader.read_int32()
        if flags & 4:
            record['kicked'] = reader.read_int32()
            record['banned'] = reader.read_int32()
        if flags & 8192:
            record['online'] = reader.read_int32()
        return record
    except (struct.error, IndexError, UnicodeDecodeError):
        return {}


@artifact_processor
def get_telegramChatDetails(context):
    data_headers = (
        'Chat ID',
        'Chat',
        'Description',
        'Participants',
        'Administrators',
        'Removed',
        'Banned',
        'Online',
    )
    def rows_of(db_file):
        data_list = []
        names = {}
        try:
            for uid, name in get_sqlite_db_records(
                    db_file, 'SELECT uid, name FROM chats') or []:
                names[uid] = name or ''
        except Exception:      # pylint: disable=broad-except
            pass

        query = 'SELECT uid, info FROM chat_settings_v2'
        for uid, blob in get_sqlite_db_records(db_file, query) or []:
            record = _decode_chat_full(blob)
            if record.get('unknown') is not None:
                description = f"[Unrecognised record {record['unknown']:#010x}]"
            else:
                description = record.get('about', '')
            data_list.append((
                uid,
                names.get(uid, ''),
                description,
                record.get('participants', ''),
                record.get('admins', ''),
                record.get('kicked', ''),
                record.get('banned', ''),
                record.get('online', ''),
            ))
        return data_list

    return _rows_per_main(context, data_headers, rows_of)


# SaveToGallerySettingsHelper.java: one settings group per category of chat.
_GALLERY_PREFIXES = (('user', 'Private chats'), ('groups', 'Groups'),
                     ('channels', 'Channels'))
_GALLERY_DEFAULT = 'Not set (app default, off)'


@artifact_processor
def get_telegramSaveToGallery(context):
    data_headers = (
        'Chat Category',
        'Save Photos',
        'Save Videos',
        'Video Size Limit',
    )
    data_list = []
    xml_file = get_file_path(context.get_files_found(), 'mainconfig.xml')
    if not xml_file:
        return data_headers, data_list, ''
    try:
        root = ET.parse(xml_file).getroot()
    except ET.ParseError as err:
        logfunc(f'Telegram save to gallery: could not parse {xml_file}: {err}')
        return data_headers, data_list, xml_file
    values = {element.get('name'): (element.get('value') or element.text or '')
              for element in root}

    def flag(key):
        if key not in values:
            return _GALLERY_DEFAULT
        return 'Yes' if values[key] == 'true' else 'No'

    for prefix, label in _GALLERY_PREFIXES:
        limit_key = f'{prefix}_save_gallery_limitVideo'
        limit = values.get(limit_key, '')
        data_list.append((
            label,
            flag(f'{prefix}_save_gallery_photo'),
            flag(f'{prefix}_save_gallery_video'),
            limit if limit else 'Not stored or empty (decoded value)',
        ))
    if 'save_gallery' in values:
        data_list.append((
            'All chats (legacy setting)',
            'Yes' if values['save_gallery'] == 'true' else 'No', '', '',
        ))
    return data_headers, data_list, xml_file


# Channel participant constructors seen in the corpus. Only the creator form is
# present in the client's generated model; anything else is reported by id.
_CHANNEL_PARTICIPANTS = {0x2FE601D3: 'Creator'}


@artifact_processor
def get_telegramChannelMembers(context):
    data_headers = (
        ('Date', 'datetime'),
        'Chat ID',
        'Chat',
        'User ID',
        'User',
        'Role',
    )
    def rows_of(db_file):
        data_list = []
        names = _name_lookup(db_file)
        query = 'SELECT did, uid, date, data FROM channel_users_v2 ORDER BY did, date'
        for did, uid, date, blob in get_sqlite_db_records(db_file, query) or []:
            role = ''
            if isinstance(blob, bytes) and len(blob) >= 4:
                constructor = struct.unpack('<I', blob[:4])[0]
                role = _CHANNEL_PARTICIPANTS.get(constructor, f'{constructor:#010x}')
            data_list.append((
                convert_unix_ts_to_utc(date) if date else '',
                did,
                names.get(did, ''),
                uid,
                names.get(uid, ''),
                role,
            ))
        return data_list

    return _rows_per_main(context, data_headers, rows_of)


@artifact_processor
def get_telegramChatHints(context):
    data_headers = (
        ('Date', 'datetime'),
        'Chat ID',
        'Chat',
        'Rating (as stored)',
        'Type (as stored)',
    )
    def rows_of(db_file):
        data_list = []
        names = _name_lookup(db_file)
        query = 'SELECT did, type, rating, date FROM chat_hints ORDER BY rating DESC'
        for did, kind, rating, date in get_sqlite_db_records(db_file, query) or []:
            # chat_hints has been seen holding a negative date, which is not a Unix
            # timestamp and made the conversion raise, losing every row of the
            # artifact. What such a value means is not established, so it is left
            # blank rather than guessed at, and the other columns still report.
            try:
                timestamp = convert_unix_ts_to_utc(date) if date and date > 0 else ''
            except (ValueError, OSError, OverflowError):
                timestamp = ''
            data_list.append((
                timestamp,
                did,
                names.get(did, ''),
                rating,
                kind,
            ))
        return data_list

    return _rows_per_main(context, data_headers, rows_of)


# Telegram writes one WebRTC log per call under cache/voip_logs, named for the
# call id. Entries look like: 2024-1-31 12:36:34:849 <file>: (line N): <text>
_VOIP_ENTRY = re.compile(r'^(\d{4})-(\d+)-(\d+) (\d+):(\d+):(\d+):(\d+)')


def _voip_log_span(path):
    """First and last entry times in a voip log, as recorded (device local)."""
    first = last = None
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as handle:
            for line in handle:
                match = _VOIP_ENTRY.match(line)
                if not match:
                    continue
                stamp = datetime.datetime(*[int(match.group(i)) for i in range(1, 7)])
                if first is None:
                    first = stamp
                last = stamp
    except OSError:
        return None, None
    return first, last


def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file.

    The staged copy's own time is not used: for a FAT, exFAT or DOS-only zip reading it is
    that reading placed in the examiner's time zone.
    """
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    # a reading with no zone comes before the older field, which is never read as its UTC time
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


@artifact_processor
def get_telegramVoipLogs(context):
    data_headers = (
        ('Log Last Modified (UTC)', 'datetime'),
        'Log Last Modified (no zone, as stored)',
        'Call ID',
        'Logged Span (seconds)',
        'First Entry (device local time)',
        'Last Entry (device local time)',
        'Log Size (bytes)',
        'Stats Log Present',
        'Log File',
    )
    data_list = []
    sources = []
    seeker = context.get_seeker()

    logs, stats = {}, set()
    for found in context.get_files_found():
        path = str(found)
        name = os.path.basename(path.replace('\\', '/'))
        if '/voip_logs/' not in path.replace('\\', '/') or not os.path.isfile(path):
            continue
        if name.endswith('_stats.log'):
            stats.add(name[:-len('_stats.log')])
        elif name.endswith('.log'):
            logs[name[:-len('.log')]] = path

    for call_id, path in sorted(logs.items()):
        first, last = _voip_log_span(path)
        span = int((last - first).total_seconds()) if first and last else ''
        # The times the extraction records for the file, not the staged copy's own
        recorded, no_zone = _file_times(seeker, path)
        modified = convert_unix_ts_to_utc(int(recorded)) if recorded else ''
        try:
            size = os.path.getsize(path)
        except OSError:
            size = ''
        data_list.append((
            modified,
            no_zone,
            call_id,
            span,
            first.strftime('%Y-%m-%d %H:%M:%S') if first else '',
            last.strftime('%Y-%m-%d %H:%M:%S') if last else '',
            size,
            'Yes' if call_id in stats else '',
            context.get_relative_path(path),
        ))
        sources.append(path)

    return data_headers, data_list, '\n'.join(sources) if sources else ''


# DownloadController.java: mask index is the chat category, mask bits the media type.
_MASK_CATEGORIES = ('Contacts', 'Other private chats', 'Groups', 'Channels')
_MASK_TYPES = ((1, 'Photos'), (2, 'Audio'), (4, 'Videos'), (8, 'Documents'))
_PRESET_KEYS = (
    ('mobilePreset', 'Mobile data', 'currentMobilePreset'),
    ('wifiPreset', 'Wi-Fi', 'currentWifiPreset'),
    ('roamingPreset', 'Roaming', 'currentRoamingPreset'),
    ('preset0', '', ''),
    ('preset1', '', ''),
    ('preset2', '', ''),
)


def _describe_mask(mask):
    enabled = [label for bit, label in _MASK_TYPES if mask & bit]
    return ', '.join(enabled) if enabled else 'None'


@artifact_processor
def get_telegramAutoDownload(context):
    data_headers = (
        'Preference Key',
        'Network',
        'Current Preset Key (as stored)',
        'Auto-Download Enabled',
        'Chat Category',
        'Media Auto-Downloaded',
        'Photo Size Limit',
        'Video Size Limit',
        'Document Size Limit',
    )
    data_list = []
    xml_file = get_file_path(context.get_files_found(), 'mainconfig.xml')
    if not xml_file:
        return data_headers, data_list, ''

    try:
        root = ET.parse(xml_file).getroot()
    except ET.ParseError as err:
        logfunc(f'Telegram auto-download: could not parse {xml_file}: {err}')
        return data_headers, data_list, xml_file

    values = {element.get('name'): (element.get('value') or element.text or '')
              for element in root}

    for key, network, current_key in _PRESET_KEYS:
        raw = values.get(key, '')
        parts = raw.split('_')
        if len(parts) < 11:
            continue
        try:
            masks = [int(parts[index]) for index in range(4)]
            sizes = [int(parts[index]) for index in range(4, 8)]
            enabled = int(parts[10]) == 1
        except ValueError:
            continue
        for index, category in enumerate(_MASK_CATEGORIES):
            data_list.append((
                key,
                network,
                values.get(current_key, '') if current_key else '',
                'Yes' if enabled else 'No',
                category,
                _describe_mask(masks[index]),
                sizes[0],
                sizes[1],
                sizes[2],
            ))
    return data_headers, data_list, xml_file
