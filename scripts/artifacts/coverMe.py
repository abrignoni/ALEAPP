__artifacts_v2__ = {
    "coverme_success_logins": {
        "name": "CoverMe - Vault Logins",
        "description": "Successful logins to the CoverMe vault as the app logged them in successloginlogs: "
                       "time, stored location, password kind and counters",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per successloginlogs record of kexin.db. Login Time is the loginTime text "
                 "YYYY-MM-DD HH:MM:SS, which carries no zone and is kept as stored: on pixel3_a12 the "
                 "time of each of the 7 chat messages that also carry a Unix time (lockBeginTime) is 5 hours "
                 "behind it, so these texts read as local device time (UTC-5 there). Location is the stored "
                 "text, two numbers in brackets (filled on 1 of 3 rows; which number is the latitude is not "
                 "established). Main Password is isMainPassword as stored. The counters messageSendNum, "
                 "phoneCallTime, photoSendNum, photoReceiveNum, dataSend and dataReceive are kept as stored: 0 "
                 "on 3 of 3 rows, so what they count is not established. Authority ID is authorityId as stored "
                 "(the id of the one kexinuser record on pixel3_a12). shared_prefs/kexin.xml holds a "
                 "SecretaryLastLoginTime 19 minutes after the last row here (read as local time UTC-5), so the "
                 "table does not hold every entry to the vault.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "log-in",
        "sample_data": {
            "pixel3_a12": "Android 12 | 3 rows",
            "hickman_a13": "Android 13 | 3 rows"
        }
    },
    "coverme_failed_logins": {
        "name": "CoverMe - Failed Vault Logins",
        "description": "Failed logins to the CoverMe vault as the app logged them in failedloginlogs: time and "
                       "the failedPassword value, as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per failedloginlogs record of kexin.db. Login Time is the zoneless loginTime text, "
                 "kept as stored (read as local device time, see CoverMe - Vault Logins). Password Attempted is "
                 "failedPassword as stored: on pixel3_a12 a 4-digit text in clear. Intruder Photo is "
                 "userFaceImage as stored; it, Location and authorityId were empty on the 1 row of "
                 "pixel3_a12, although securitysettings_photo_intruder in shared_prefs/kexin.xml was "
                 "true at "
                 "extraction (CoverMe - Protection Preferences). Whether it was on at the time of the attempt "
                 "is not established.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "alert-octagon",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 0 rows"
        }
    },
    "coverme_vault_passwords": {
        "name": "CoverMe - Vault Passwords",
        "description": "The passwords of the CoverMe vault as stored in kexinuser (hashes), which one is the "
                       "main password, and the recovery fields",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per kexinuser record of kexin.db. Password Hash (as stored) is the password column: 40 "
                 "hexadecimal characters on pixel3_a12, the length of a SHA-1 digest (the algorithm and "
                 "any salt are not verified). Main Password is isMainPassword and Label is data8 as stored "
                 "(\"main\" on the 1 row). Security Question and Security Answer are reported as stored and "
                 "Voice Password says whether a voicePassword is stored: all three empty on pixel3_a12. "
                 "AES Key Length is the length in bytes of the aeskey blob (64 on the 1 row; empty when the "
                 "column holds no blob); the blob is key "
                 "material and is not reported, nor is data6 (a Base64 text of 64 characters), the setting "
                 "AesEncryptSecureCookie, or the localAesKey and rsaKeychain tables. Which of them, with the "
                 "password, opens the encrypted columns of this store is not established.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "lock",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row"
        }
    },
    "coverme_account": {
        "name": "CoverMe - Account",
        "description": "The CoverMe account record of kexin.db (myProfile): user id, CoverMe id, the encrypted "
                       "profile name and the other profile fields",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per myProfile record. User ID is userId: it equals the userid of all 21 events of "
                 "dt_event.db on pixel3_a12. CoverMe ID is kexinId. Full Name is fullName, ciphertext as "
                 "stored: on pixel3_a12 every message, subMessage, fullName, albumName, myPhone and "
                 "friendPhone value is URL-safe Base64 ending in a line break that decodes to a whole number of "
                 "16-byte blocks, the shape of a block cipher; it is not decrypted. Country ID is countryId as "
                 "stored. Other Profile Fields lists, as JSON, the non-empty columns among gender, birthday, "
                 "city, state, company, aboutme, headPath, versionCode and friendVersionCode (a BLOB value in "
                 "hexadecimal). The e-mail bound "
                 "to the account is in CoverMe - Account and Protection Settings (BindedEmail). Of the 55 "
                 "tables of kexin.db, 34 were empty on pixel3_a12 (among them calllog, smsmessage, "
                 "chatnormalsms, friend, chatgroupmember, note, photo, privatedoc, purchase). Not reported: "
                 "localAesKey and rsaKeychain (key material), virtualNumberManagerInChat (repeats the Chat ID "
                 "and Owner ID pairing of CoverMe - Chats, plus server gateway ids), tb_private_infonotification "
                 "(notice kinds with a result code), lockscreen and chatpersonalset (wallpaper and font "
                 "settings), the 60 other setting records (interface and server state), BTL_2015.db, the "
                 "Google, Firebase, Adjust and AppsFlyer analytics stores and preferences, app_config, "
                 "backup/config.back, data/country_code_*.db and the map caches. The app's own logs under "
                 "Android/data/ws.coverme.im/files/coverme/log/ and the kexin.db snapshots in "
                 "files/coverme/backup/s/*.s are not read; on pixel3_a12 the snapshots held no message, "
                 "login or call record the live database lacked.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row"
        }
    },
    "coverme_settings": {
        "name": "CoverMe - Account and Protection Settings",
        "description": "Setting records of CoverMe about the account and its protection (bound e-mail, password "
                       "and lock options, wrong logins), with the time each was written",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "The setting records of kexin.db whose key is one of 15 chosen by name: BindedEmail, "
                 "LoginBindEmailAccount, queryBindedEmail, passwordAtMd5, hasSuperPassword, "
                 "is_set_login_password_2_super_password, new_set_super_password_process_settingtable, "
                 "StrongPassword, securitysettings_hide_mode, applocksecretary, wrongLoginTime, "
                 "SecretaryFirstLoginTime, macaddress, ip2LocCityName, ip2LocCountryIso. The key is reported "
                 "as the app names it and its meaning is not established beyond the name. Written is time, "
                 "Unix milliseconds (13 digits on all 75 setting records of pixel3_a12): a key is "
                 "rewritten under a new record id when its value changes, so it is the last write. On"
                 " pixel3_a12 passwordAtMd5 holds 32 hexadecimal characters (the length of an MD5 "
                 "digest, not "
                 "verified) and macaddress 16 hexadecimal characters, which is not the form of a MAC address; "
                 "ip2Loc* are a city and a country code whose source is not established. The other 60 setting "
                 "records (guide pages, alerts, offers, server configuration) are interface or server state "
                 "and are not reported.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "pixel3_a12": "Android 12 | 15 rows",
            "hickman_a13": "Android 13 | 15 rows"
        }
    },
    "coverme_protection_prefs": {
        "name": "CoverMe - Protection Preferences",
        "description": "Protection and account preferences of CoverMe in shared_prefs/kexin.xml: intruder "
                       "photo, auto-lock, password kind, registration and last vault login",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per entry of shared_prefs/kexin.xml whose name is one of 18 chosen: "
                 "securitysettings_photo_intruder, securitysettings_auto_lock, "
                 "securitysettings_auto_lock_in_background, SecretaryAutoLockScreen, loginPasswordType, "
                 "LoginSuccessFrequency, SecretaryLastLoginTime, RegistTime, currentUserId, hasDeactivate, "
                 "deactivateUserId, isFirstLogin, directLogin, VersionName, AutoUploadPrivateContactsTime, "
                 "SecretaryLastTime4Decoy, coverme_app_normal_running_time_mark, "
                 "SecretaryVoiceMailAfterImcomingCall. Key is the name as the app writes it, Value the value as "
                 "stored and Kind the XML type (boolean, int, long, string); the meaning of a key is not "
                 "established beyond its name. Time is the value read as Unix milliseconds when it has exactly "
                 "13 digits (4 of the 18 on pixel3_a12), otherwise empty; never for currentUserId and "
                 "deactivateUserId, whose names say they are ids. On pixel3_a12 "
                 "RegistTime was a date without time and SecretaryVoiceMailAfterImcomingCall an 11-digit "
                 "number in clear, whose role is not established. The other 26 entries (purchase flags, "
                 "guides, analytics and media switches) are interface state and are not reported.",
        "paths": ('*/ws.coverme.im/shared_prefs/kexin.xml',),
        "output_types": "standard",
        "artifact_icon": "shield",
        "sample_data": {
            "pixel3_a12": "Android 12 | 19 rows",
            "hickman_a13": "Android 13 | 16 rows"
        }
    },
    "coverme_private_numbers": {
        "name": "CoverMe - Private Numbers",
        "description": "The private (second-line) phone numbers of the CoverMe account in tb_private_number, "
                       "with gainTime as stored and the expiry",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per tb_private_number record of kexin.db. Gained (gainTime, as stored) and Expires "
                 "are gainTime and expireTime, Unix milliseconds: Expires equalled the End of the calling plan "
                 "of the same number (CoverMe - Calling Plans) to the second on pixel3_a12. gainTime fell "
                 "598 days before RegistTime of shared_prefs/kexin.xml while getNumberTime and payTime were 0, "
                 "so what gainTime marks is not established. The number, its display name, country and area "
                 "code are in clear. Status, Primary, Silent, Suspended, Call Forward, Auto SMS Reply and Pay "
                 "Type are the stored numbers, not labelled. Owner is userId as stored.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 2 rows"
        }
    },
    "coverme_calling_plans": {
        "name": "CoverMe - Calling Plans",
        "description": "Calling plans of the CoverMe private numbers in tb_private_trialcall: product, period "
                       "and the stored minutes and texts counters",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per tb_private_trialcall record of kexin.db. Start and End are startTime and endTime, "
                 "Unix seconds. The minutes and texts in and out are the counters the app keeps for the plan, "
                 "not counts made here. Expiration is stored as text and is not a date; Plan Type is a stored "
                 "number.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row"
        }
    },
    "coverme_private_calls": {
        "name": "CoverMe - Private Number Calls",
        "description": "Call records of the CoverMe private numbers in tb_private_history: start, computed end, "
                       "type and length, with both numbers as stored (encrypted)",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per tb_private_history record of kexin.db. Call Time is call_time, Unix milliseconds. "
                 "Length is call_length, read as milliseconds, and Call End is computed, call_time + "
                 "call_length: on pixel3_a12 the end of the later call fell 5 ms from the app event "
                 "call_pstn_sender_end (CoverMe - App Events). Call Type is call_type as stored (1 and 3 on the "
                 "2 rows; what each value means is not established). My Number and Other Number are ciphertext "
                 "as stored and are not decrypted. calllog, smsmessage and chatnormalsms, the other call and "
                 "message tables of kexin.db, were empty on pixel3_a12 and are not reported.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "pixel3_a12": "Android 12 | 2 rows",
            "hickman_a13": "Android 13 | 2 rows"
        }
    },
    "coverme_chats": {
        "name": "CoverMe - Chats",
        "description": "Chats of CoverMe in chatgroup with their two identifiers, type, lock settings and the "
                       "span of their stored messages",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per chatgroup record of kexin.db, with the count and the first and last time (the "
                 "zoneless local text, as stored) of its chatgroupmessage records, counted here. Chat ID is "
                 "groupId and Owner ID groupOwnerId as stored: on pixel3_a12 both were phone numbers in "
                 "clear, the owner being the private number of CoverMe - Private Numbers. Group Type, Last Lock "
                 "Level and Last Lock Time are stored numbers. Name is groupName, empty on pixel3_a12. "
                 "chatgroupmember was empty.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row"
        }
    },
    "coverme_messages": {
        "name": "CoverMe - Messages",
        "description": "Messages of the CoverMe chats in chatgroupmessage: time, chat, direction, type and the "
                       "encrypted text as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per chatgroupmessage record of kexin.db. Time is the zoneless time text, kept as "
                 "stored: on pixel3_a12 it is 5 hours behind lockBeginTime on each of the 7 messages "
                 "carrying both, so it reads as local device time (UTC-5 there). Lock Begin is lockBeginTime, "
                 "Unix seconds written as a decimal text. Chat ID is the groupId of the message's chatgroup, its "
                 "chatGroupId when that record is gone. Direction is from isSelf (1 Outgoing, 0 Incoming); on "
                 "pixel3_a12 isSelf was 0 on exactly the 7 of 15 messages that carry chatterName, equal "
                 "to the Chat ID. Text is message, ciphertext as stored, not decrypted; Sub Message is "
                 "subMessage when it differs from it. Message Type, Read Flag, Remote Delete, Lock Level and "
                 "Decrypt Failed are the stored numbers of messgeType, isReadedFlag, isDeleteFromRemote, "
                 "lockLevel and aeskeyDecryptFailed, not labelled (types 100, 102 and 103 on "
                 "pixel3_a12). Message High and File Progress are messageHigh and fileProgress as "
                 "stored. Server "
                 "Message ID is jucoreMsgId. No column names a file (fileObjectId 0 on 15 of 15), so no "
                 "attachment is linked; by time alone, the 3 messages of types 102 and 103 lay within 2 seconds "
                 "of files named by a time under Android/data/ws.coverme.im/files/coverme (chat images, "
                 "compressed voice or media, locations), which are in the app's own format and are not opened "
                 "here. Conversation (Android User / Chat Group ID) joins the Android User and the message's own "
                 "chatGroupId (a message with none stands alone), not the displayed Chat ID, so the conversation view "
                 "keeps apart the chats of two Android users and the chats whose Chat ID is the same.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "message-square",
        "sample_data": {
            "pixel3_a12": "Android 12 | 15 rows",
            "hickman_a13": "Android 13 | 18 rows"
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation (Android User / Chat Group ID)",
                "textColumn": "Text (ciphertext)",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Time (local, as stored)",
                "senderColumn": "Chatter Name"
            }
        }
    },
    "coverme_hidden_album": {
        "name": "CoverMe - Hidden Album",
        "description": "Items of the CoverMe hidden album in albumdata: the stored file path, album and media "
                       "flags",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per albumdata record of kexin.db, with the name of its album (album.albumName, "
                 "ciphertext as stored). Path is imageUrl (videoUrl for a row whose videoFlag is set, imageUrl when "
                 "that is empty) as stored, "
                 "relative to Android/data/ws.coverme.im/files/coverme on shared storage; on pixel3_a12 the "
                 "file of the 1 row was there (images/hidden). The .dat file is in the app's own format and is "
                 "not opened. Received and Video Time are as stored; Album Type is a stored number.",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row"
        }
    },
    "coverme_secretary": {
        "name": "CoverMe - Secretary Notices",
        "description": "Notices of the CoverMe secretary in the secretary table: time, type, state and the "
                       "encrypted content as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per secretary record of kexin.db. Time is the time text, kept as stored (the same "
                 "zoneless format as the chat times). Content is ciphertext as stored, in a different form from "
                 "the message texts (wrapped over several lines, 16n+1 bytes decoded) and not decrypted. Type, "
                 "State, Level and Sender are the stored numbers. Number is pre5 as stored (filled on 1 of 4 "
                 "rows on pixel3_a12, the private number).",
        "paths": ('*/ws.coverme.im/databases/kexin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "bell",
        "sample_data": {
            "pixel3_a12": "Android 12 | 4 rows",
            "hickman_a13": "Android 13 | 5 rows"
        }
    },
    "coverme_app_events": {
        "name": "CoverMe - App Events",
        "description": "Events the CoverMe app logged in dt_event.db: time, category, event name and value as "
                       "stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per dt_event_list record of dt_event.db. Time is the time field of the JSON data "
                 "column, Unix milliseconds; Category, Event, Value and Index are its fields as stored, the "
                 "event names being the app's own (calls, chat screens, vault screen, server "
                 "connections on pixel3_a12). When data is not a JSON object it is shown whole in the"
                 " last column. userid, "
                 "deviceid, sign and country of the JSON are not reported. The table keeps only the latest "
                 "events: ids 225 to 245 on pixel3_a12, while sqlite_sequence reached 245.",
        "paths": ('*/ws.coverme.im/databases/dt_event.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a12": "Android 12 | 21 rows",
            "hickman_a13": "Android 13 | 61 rows"
        }
    },
}

import json
import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, logfunc, null_absent_columns,
                               open_sqlite_db_readonly)


def _utc(value, scale=1000):
    """value / scale read as Unix seconds in UTC; '' for an empty, zero or unreadable value."""
    try:
        if not value:
            return ''
        return convert_unix_ts_to_utc(int(value) / scale)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _seconds(value):
    """A Unix time in seconds stored as a decimal text, such as '1.6E9'."""
    try:
        return _utc(round(float(value) * 1000))
    except (TypeError, ValueError, OverflowError):
        return ''


def _blank(value):
    return '' if value is None else value


def _plain(row):
    return tuple(_blank(v) for v in row)


def _json(value):
    try:
        found = json.loads(value.decode('utf-8') if isinstance(value, bytes) else value)
    except (ValueError, AttributeError, TypeError, RecursionError):  # RecursionError: nested too deep
        return {}
    return found if isinstance(found, dict) else {}


def _has(db, table):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)).fetchone()


def _query(table, wanted, order, where=''):
    def query(_db):
        return f'SELECT {", ".join(wanted)} FROM "{table}"{where} ORDER BY {order}'
    return query


def _table(context, name, headers, lead, query, convert):
    """query over each Android user's database called name, each row through convert; the Android User
    column goes after the first lead (timestamp) columns. Copies of one database under several storage views
    give their shared rows once; a database goes to the source paths once it gave rows."""
    file_rows, sources = [], []
    for file_found, user in user_files(context, name, keep_differing_views=True):
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            rows = db.execute(null_absent_columns(file_found, query(db))).fetchall()
        except sqlite3.Error as ex:
            logfunc(f'CoverMe: {context.get_relative_path(file_found)} not read: {type(ex).__name__}')
            continue
        finally:
            db.close()
        converted = []
        for row in rows:
            row = tuple(convert(row))
            converted.append(row[:lead] + (user,) + row[lead:])
        file_rows.append((file_found, converted))
        if converted:
            sources.append(file_found)
    return (tuple(headers[:lead]) + ('Android User',) + tuple(headers[lead:]), union_view_rows(context, file_rows),
            '\n'.join(sources))


def _first_ms(row):
    return (_utc(row[0]),) + _plain(row[1:])


def _two_ms(row):
    return (_utc(row[0]), _utc(row[1])) + _plain(row[2:])


def _two_s(row):
    return (_utc(row[0], 1), _utc(row[1], 1)) + _plain(row[2:])


def _call(row):
    try:
        end = _utc(int(row[0]) + int(row[2])) if row[0] and row[2] is not None else ''
    except (TypeError, ValueError, OverflowError):  # OverflowError: a REAL infinity
        end = ''
    return (_utc(row[0]), end) + _plain(row[1:])


def _vault(row):
    voice, aeskey = row[6], row[7]
    return _plain(row[:6]) + ('yes' if voice else 'no', len(aeskey) if isinstance(aeskey, bytes) and aeskey else '',
                              _blank(row[8]))


_PROFILE = ('userId', 'kexinId', 'fullName', 'mobile', 'email', 'countryId', 'gender', 'birthday', 'city', 'state',
            'company', 'aboutme', 'headPath', 'versionCode', 'friendVersionCode', 'id')


def _account(row):
    other = {k: v.hex() if isinstance(v, bytes) else v for k, v in zip(_PROFILE[6:15], row[6:15])
             if v not in (None, '')}
    return _plain(row[:6]) + (json.dumps(other, ensure_ascii=False) if other else '', _blank(row[15]))


_MESSAGE = ('time', 'lockBeginTime', 'chatGroupId', 'isSelf', 'chatterName', 'messgeType', 'message', 'subMessage',
            'isReadedFlag', 'isDeleteFromRemote', 'lockLevel', 'aeskeyDecryptFailed', 'jucoreMsgId', 'messageHigh',
            'fileProgress', '_id')


def _messages_query(db):
    chat = ('(SELECT g.groupId FROM chatgroup g WHERE g.id = chatgroupmessage.chatGroupId)' if _has(db, 'chatgroup')
            else 'NULL')
    return f'SELECT {", ".join(_MESSAGE)}, {chat} FROM chatgroupmessage ORDER BY time, _id'


def _message(row):
    self_flag, text, sub = row[3], row[6], row[7]
    direction = {1: 'Outgoing', 0: 'Incoming'}.get(self_flag if isinstance(self_flag, int) else None, '')
    return ((_blank(row[0]), _seconds(row[1]), direction, _blank(row[4]), _blank(text),
             _blank(row[16]) or _blank(row[2]), _blank(row[5]), '' if sub == text else _blank(sub))
            + _plain(row[8:16]) + (_blank(self_flag), _blank(row[2])))


def _chats_query(db):
    span = ('(SELECT min(time) FROM chatgroupmessage m WHERE m.chatGroupId = chatgroup.id), '
            '(SELECT max(time) FROM chatgroupmessage m WHERE m.chatGroupId = chatgroup.id), '
            '(SELECT count(*) FROM chatgroupmessage m WHERE m.chatGroupId = chatgroup.id)'
            if _has(db, 'chatgroupmessage') else 'NULL, NULL, NULL')
    wanted = ('groupId', 'groupOwnerId', 'groupType', 'groupName', 'lastLockLevel', 'lastLockTime', 'id')
    return f'SELECT {span}, {", ".join(wanted)} FROM chatgroup ORDER BY id'


def _album_query(db):
    name = '(SELECT a.albumName FROM album a WHERE a._id = albumdata.aId)' if _has(db, 'album') else 'NULL'
    wanted = ('imageUrl', 'videoUrl', 'videoFlag', 'videoTime', 'receiveTime', 'aId', 'albumType', 'msgId', '_id')
    return f'SELECT {", ".join(wanted)}, {name} FROM albumdata ORDER BY _id'


def _album_item(row):
    path = _blank((row[1] or row[0]) if row[2] else (row[0] or row[1]))
    return (path,) + _plain(row[2:6]) + (_blank(row[9]),) + _plain(row[6:9])


def _event(row):
    doc = _json(row[0])
    return (_utc(doc.get('time')), _blank(doc.get('category')), _blank(doc.get('event')), _blank(doc.get('value')),
            _blank(doc.get('index')), _blank(row[1]), _blank(row[2]), _blank(row[3]), '' if doc else _blank(row[0]))


_LOCAL_TIME = 'Time (local, as stored)'
_SETTING_KEYS = ('BindedEmail', 'LoginBindEmailAccount', 'queryBindedEmail', 'passwordAtMd5', 'hasSuperPassword',
                 'is_set_login_password_2_super_password', 'new_set_super_password_process_settingtable',
                 'StrongPassword', 'securitysettings_hide_mode', 'applocksecretary', 'wrongLoginTime',
                 'SecretaryFirstLoginTime', 'macaddress', 'ip2LocCityName', 'ip2LocCountryIso')
_PREF_KEYS = ('securitysettings_photo_intruder', 'securitysettings_auto_lock',
              'securitysettings_auto_lock_in_background', 'SecretaryAutoLockScreen', 'loginPasswordType',
              'LoginSuccessFrequency', 'SecretaryLastLoginTime', 'RegistTime', 'currentUserId', 'hasDeactivate',
              'deactivateUserId', 'isFirstLogin', 'directLogin', 'VersionName', 'AutoUploadPrivateContactsTime',
              'SecretaryLastTime4Decoy', 'coverme_app_normal_running_time_mark',
              'SecretaryVoiceMailAfterImcomingCall')


@artifact_processor
def coverme_success_logins(context):
    return _table(context, 'kexin.db', (
        'Login Time (local, as stored)', 'Location (as stored)', 'Main Password (as stored)', 'Messages Sent',
        'Call Time (as stored)', 'Photos Sent', 'Photos Received', 'Data Sent', 'Data Received',
        'Authority ID (as stored)', 'Record ID'), 1,
        _query('successloginlogs', ('loginTime', 'location', 'isMainPassword', 'messageSendNum', 'phoneCallTime',
                                    'photoSendNum', 'photoReceiveNum', 'dataSend', 'dataReceive', 'authorityId',
                                    'id'), 'loginTime, id'), _plain)


@artifact_processor
def coverme_failed_logins(context):
    return _table(context, 'kexin.db', (
        'Login Time (local, as stored)', 'Password Attempted (as stored)', 'Intruder Photo (as stored)',
        'Location (as stored)', 'Authority ID (as stored)', 'Record ID'), 1,
        _query('failedloginlogs', ('loginTime', 'failedPassword', 'userFaceImage', 'location', 'authorityId', 'id'),
               'loginTime, id'), _plain)


@artifact_processor
def coverme_vault_passwords(context):
    return _table(context, 'kexin.db', (
        'Record ID', 'Parent ID', 'Main Password (as stored)', 'Password Hash (as stored)', 'Label (as stored)',
        'Security Question (as stored)', 'Voice Password', 'AES Key Length', 'Security Answer (as stored)'), 0,
        _query('kexinuser', ('id', 'parentId', 'isMainPassword', 'password', 'data8', 'question', 'voicePassword',
                             'aeskey', 'answer'), 'id'), _vault)


@artifact_processor
def coverme_account(context):
    return _table(context, 'kexin.db', (
        'User ID', 'CoverMe ID', 'Full Name (ciphertext)', 'Mobile', 'E-mail', 'Country ID (as stored)',
        'Other Profile Fields', 'Record ID'), 0, _query('myProfile', _PROFILE, 'id'), _account)


@artifact_processor
def coverme_settings(context):
    return _table(context, 'kexin.db', (('Written', 'datetime'), 'Key', 'Value (as stored)', 'Record ID'), 1,
                  _query('setting', ('time', 'key', 'value', 'id'), 'id',
                         ' WHERE key IN (' + ', '.join(f"'{k}'" for k in _SETTING_KEYS) + ')'), _first_ms)


@artifact_processor
def coverme_private_numbers(context):
    return _table(context, 'kexin.db', (
        ('Gained (gainTime, as stored)', 'datetime'), ('Expires', 'datetime'), 'Number', 'Display Name',
        'Country Code', 'Area Code', 'Status (as stored)', 'Primary (as stored)', 'Silent (as stored)',
        'Suspended (as stored)', 'Call Forward (as stored)', 'Forward Number', 'Auto SMS Reply (as stored)',
        'Auto SMS Text', 'Pay Type (as stored)', 'Owner (userId, as stored)', 'Record ID'), 2,
        _query('tb_private_number', ('gainTime', 'expireTime', 'phoneNumber', 'displayName', 'countryCode',
                                     'areaCode', 'status', 'primaryFlag', 'silentFlag', 'suspendFlag',
                                     'callForwardFlag', 'forwardNumber', 'autoSMSReply', 'autoSMSContent',
                                     'payType', 'userId', '_id'), '_id'), _two_ms)


@artifact_processor
def coverme_calling_plans(context):
    return _table(context, 'kexin.db', (
        ('Start', 'datetime'), ('End', 'datetime'), 'Number', 'Plan Name', 'Plan Type (as stored)', 'Product ID',
        'Minutes In', 'Minutes Out', 'Minutes Allowed', 'Texts In', 'Texts Out', 'Texts Allowed',
        'Expiration (as stored)', 'Plan ID'), 2,
        _query('tb_private_trialcall', ('startTime', 'endTime', 'phoneNumber', 'planName', 'planType', 'productId',
                                        'usedMinutesIn', 'usedMinutesOut', 'maxTotalMinutes', 'usedTextsIn',
                                        'usedTextsOut', 'maxTotalTexts', 'expiration', 'planId'), 'startTime'),
        _two_s)


@artifact_processor
def coverme_private_calls(context):
    return _table(context, 'kexin.db', (
        ('Call Time', 'datetime'), ('Call End (computed)', 'datetime'), 'Call Type (as stored)',
        'Length (ms, as stored)', 'My Number (ciphertext)', 'Other Number (ciphertext)', 'My Country Code',
        'Other Country Code', 'Owner (userId, as stored)', 'Record ID'), 2,
        _query('tb_private_history', ('call_time', 'call_type', 'call_length', 'myPhone', 'friendPhone',
                                      'my_country_code', 'friend_country_code', 'userId', '_id'),
               'call_time, _id'), _call)


@artifact_processor
def coverme_chats(context):
    return _table(context, 'kexin.db', (
        'First Message (local, as stored)', 'Last Message (local, as stored)', 'Messages', 'Chat ID', 'Owner ID',
        'Group Type (as stored)', 'Name (as stored)', 'Last Lock Level (as stored)', 'Last Lock Time (as stored)',
        'Record ID'), 2, _chats_query, _plain)


@artifact_processor
def coverme_messages(context):
    headers, rows, source = _table(context, 'kexin.db', (
        _LOCAL_TIME, ('Lock Begin', 'datetime'), 'Direction', 'Chatter Name', 'Text (ciphertext)', 'Chat ID',
        'Message Type (as stored)', 'Sub Message (ciphertext, when different)', 'Read Flag (as stored)',
        'Remote Delete (as stored)', 'Lock Level (as stored)', 'Decrypt Failed (as stored)', 'Server Message ID',
        'Message High (as stored)', 'File Progress (as stored)', 'Record ID', 'Is Self (as stored)',
        'Chat Group ID (local)'), 5,
        _messages_query, _message)
    user, record, local = headers.index('Android User'), headers.index('Record ID'), len(headers) - 1
    # the key uses the message's own chatGroupId, not the displayed Chat ID (a groupId): the two are different
    # identifier spaces; a message with no chatGroupId stands alone
    return (headers[:local] + ('Conversation (Android User / Chat Group ID)',),
            [row[:local] + (f'{row[user]} / {row[local]}' if row[local] != '' else f'{row[user]} / message {row[record]}',)
             for row in rows], source)


@artifact_processor
def coverme_hidden_album(context):
    return _table(context, 'kexin.db', (
        'Path (as stored)', 'Video (as stored)', 'Video Time (as stored)', 'Received (as stored)', 'Album ID',
        'Album Name (ciphertext)', 'Album Type (as stored)', 'Message ID', 'Record ID'), 0, _album_query,
        _album_item)


@artifact_processor
def coverme_secretary(context):
    return _table(context, 'kexin.db', (
        _LOCAL_TIME, 'Type (as stored)', 'State (as stored)', 'Level (as stored)', 'Sender (as stored)',
        'Number (as stored)', 'Content (ciphertext)', 'Record ID'), 1,
        _query('secretary', ('time', 'type', 'state', 'level', 'sender', 'pre5', 'content', 'id'), 'time, id'),
        _plain)


@artifact_processor
def coverme_app_events(context):
    return _table(context, 'dt_event.db', (
        ('Time', 'datetime'), 'Category', 'Event', 'Value', 'Index', 'App Version', 'Session ID', 'Record ID',
        'Data (as stored, when not JSON)'), 1, _query('dt_event_list', ('data', 'appVersion', 'sessionid', 'id'), 'id'),
        _event)


@artifact_processor
def coverme_protection_prefs(context):
    file_rows, sources = [], []
    for file_found, user in user_files(context, 'kexin.xml', keep_differing_views=True):
        try:
            root = ET.parse(file_found).getroot()
        except (ET.ParseError, OSError, LookupError) as ex:   # LookupError: an unknown declared encoding
            logfunc(f'CoverMe: {context.get_relative_path(file_found)} not read: {type(ex).__name__}')
            continue
        rows = []
        for entry in root:
            key = entry.get('name') or ''
            if key not in _PREF_KEYS:
                continue
            value = entry.get('value') if entry.get('value') is not None else (entry.text or '')
            timed = key not in ('currentUserId', 'deactivateUserId') and re.fullmatch(r'\d{13}', value)
            rows.append((_utc(value) if timed else '', user, key, value, entry.tag))
        file_rows.append((file_found, rows))
        if rows:
            sources.append(file_found)
    data_list = union_view_rows(context, file_rows)
    data_headers = (('Time (when Unix ms)', 'datetime'), 'Android User', 'Key', 'Value (as stored)', 'Kind')
    return data_headers, data_list, '\n'.join(sources)
