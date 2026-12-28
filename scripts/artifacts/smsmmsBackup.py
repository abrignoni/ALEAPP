__artifacts_v2__ = {
    "get_mms_from_backup": {
        "name": "SMS and MMS Backup - MMS",
        "description": "MMS messages from the telephony provider's backup files, in an adb backup archive or in the provider's files folder in user_de",
        "author": "@ydkhatri, @G33KF, Claude",
        "creation_date": "2024-08-15",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "date_sent is read from the backup file as Unix seconds and shown in UTC. What sets it is not "
                 "established. "
                 "In an adb backup archive, d_f is the app's device-protected files folder. On the device that "
                 "folder is data/user_de/<n>/com.android.providers.telephony/files/, also reachable as "
                 "data_mirror/data_de/<volume>/<n>/com.android.providers.telephony/files/; the same *_backup "
                 "files are read there, decoded the same way, and one copy is kept when both views hold it. "
                 "Source File identifies which backup supplied each message when several backups contribute. "
                 "Conversations group messages by the backup folder and correspondent, including across views of the same folder. "
                 "TelephonyBackupAgent writes these files during a backup and deletes each one once it is "
                 "handed to the backup "
                 "(https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/TelephonyBackupAgent.java#596), "
                 "and the restore service deletes each file it has restored "
                 "(https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/TelephonyBackupAgent.java#682), "
                 "so an extraction rarely holds one in that folder. "
                 "From Local User is Yes when Message Box is Sent, Drafts, Outbox or Failed, No when it is Inbox and "
                 "blank for any other value. Local User means this phone's side of the conversation, not an "
                 "identified person. The AOSP Messaging app takes the sent, outbox and failed MMS it reads as outgoing (https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/action/SyncMessageBatch.java#236). It does not read drafts (https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/sms/MmsUtils.java#159). Drafts is Yes here because AOSP describes that box as the MMS app's drafts folder (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#2409). "
                 "The backup agent asks the provider for MMS messages without naming a box "
                 "(https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/TelephonyBackupAgent.java#461), so a message that was not sent can be in the file. "
                 "In LAVA's conversation view (LAVA main f1bd8c8, 2026-12-24) every message whose From Local "
                 "User is not Yes is shown as received, under its Recipients if it has any. That includes the "
                 "ones where From Local User is blank. No image listed here has a row, so From Local User was run on made-up backup files only.",
        "paths": ('*/com.android.providers.telephony/d_f/*_backup',
                  '*/user_de/*/com.android.providers.telephony/files/*_backup',
                  '*/data_mirror/data_de/*/*/com.android.providers.telephony/files/*_backup'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Recipients",
                "textColumn": "Body",
                "directionColumn": "From Local User",
                "directionSentValue": "Yes",
                "timeColumn": "Date",
                "senderColumn": "Recipients",
                "sentMessageStaticLabel": "Local User",
                "extraColumns": ["Message Box"]
            }
        },
    },
    "get_sms_from_backup": {
        "name": "SMS and MMS Backup - SMS",
        "description": "SMS messages from the telephony provider's backup files, in an adb backup archive or in the provider's files folder in user_de",
        "author": "@ydkhatri, @G33KF, Claude",
        "creation_date": "2024-08-15",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "date_sent need not be when a text was sent. In the AOSP Messaging app a received text gets the service-centre time carried in the message (https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/sms/MmsUtils.java#1035 and https://android.googlesource.com/platform/frameworks/base/+/1cdfff555f4a21f71ccc978290e2e212e2f8b168/telephony/java/com/android/internal/telephony/SmsMessageBase.java#214), and a sent text gets this phone's clock when a delivery report "
                 "arrives "
                 "(https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/action/ProcessDeliveryReportAction.java#66). "
                 "It is blank for a stored 0. Google Messages and the messaging apps of phone makers were not "
                 "read. "
                 "In an adb backup archive, d_f is the app's device-protected files folder. On the device that "
                 "folder is data/user_de/<n>/com.android.providers.telephony/files/, also reachable as "
                 "data_mirror/data_de/<volume>/<n>/com.android.providers.telephony/files/; the same *_backup "
                 "files are read there, decoded the same way, and one copy is kept when both views hold it. "
                 "Source File identifies which backup supplied each message when several backups contribute. "
                 "Conversations group messages by the backup folder and correspondent, including across views of the same folder. "
                 "TelephonyBackupAgent writes these files during a backup and deletes each one once it is "
                 "handed to the backup "
                 "(https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/TelephonyBackupAgent.java#596), "
                 "and the restore service deletes each file it has restored "
                 "(https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/TelephonyBackupAgent.java#682), "
                 "so an extraction rarely holds one in that folder. "
                 "From Local User is Yes when Direction is Sent, Draft, Outbox, Failed or Queued, No when it is Received and "
                 "blank for any other value. Local User means this phone's side of the conversation, not an "
                 "identified person. AOSP counts sent, outbox, failed and queued as outgoing (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#585). It leaves drafts out of that list; Draft is Yes here because AOSP describes that box as the drafts in the SMS app (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#716). "
                 "The backup agent asks the provider for SMS messages without naming a box "
                 "(https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/TelephonyBackupAgent.java#459), so a message that was not sent can be in the file. "
                 "In LAVA's conversation view (LAVA main f1bd8c8, 2026-12-24) every message whose From Local "
                 "User is not Yes is shown as received, under its Address if it has one. That includes the "
                 "ones where From Local User is blank. No image listed here has a row, so From Local User was run on made-up backup files only.",
        "paths": ('*/com.android.providers.telephony/d_f/*_backup',
                  '*/user_de/*/com.android.providers.telephony/files/*_backup',
                  '*/data_mirror/data_de/*/*/com.android.providers.telephony/files/*_backup'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Address",
                "textColumn": "Body",
                "directionColumn": "From Local User",
                "directionSentValue": "Yes",
                "timeColumn": "Date",
                "senderColumn": "Address",
                "sentMessageStaticLabel": "Local User",
                "extraColumns": ["Direction"]
            }
        },
    }
}

import datetime
import json
import posixpath
import zlib

from scripts.artifacts.storagePathViews import canonical_path, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

# Backup agent code defined here:
# https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/TelephonyBackupAgent.java

EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)

MMS_BOX = {'0': 'All messages', '1': 'Inbox', '2': 'Sent', '3': 'Drafts', '4': 'Outbox', '5': 'Failed'}
# Telephony.Sms type values stored in the backup XML
SMS_TYPE = {'1': 'Received', '2': 'Sent', '3': 'Draft', '4': 'Outbox', '5': 'Failed', '6': 'Queued'}


# The boxes that hold this phone's own messages, sent or not
LOCAL_USER_BOXES = ('Sent', 'Draft', 'Drafts', 'Outbox', 'Failed', 'Queued')


def _from_local_user(box):
    """Yes for the local user's own boxes, No for the inbox, else blank.

    LAVA's conversation view takes one value as the sent one, so the boxes are folded here."""
    if box in LOCAL_USER_BOXES:
        return 'Yes'
    return 'No' if box in ('Inbox', 'Received') else ''


def ReadUnixTimeMs(unix_time):
    '''Returns tz-aware UTC datetime from epoch milliseconds, or '' on error.'''
    if unix_time not in ('0', 0, None, ''):
        try:
            return EPOCH + datetime.timedelta(seconds=float(unix_time) / 1000)
        except (ValueError, OverflowError, TypeError) as ex:
            logfunc("ReadUnixTimeMs() Failed to convert " + str(unix_time) + " Error: " + str(ex))
    return ''


def ReadUnixTime(unix_time):
    '''Returns tz-aware UTC datetime from epoch seconds, or '' on error.'''
    if unix_time not in ('0', 0, None, ''):
        try:
            return EPOCH + datetime.timedelta(seconds=float(unix_time))
        except (ValueError, OverflowError, TypeError) as ex:
            logfunc("ReadUnixTime() Failed to convert " + str(unix_time) + " Error: " + str(ex))
    return ''


def read_messages_from_backup(file_found):
    logfunc(f'Processing file {file_found}')
    with open(file_found, 'rb') as f:
        file_content = f.read()
    if file_content[0:1] != b'\x78':  # not zlib compressed
        logfunc('Not the right format!')
        return []
    try:
        data = zlib.decompress(file_content)
    except zlib.error as ex:
        logfunc(str(ex))
        return []
    try:
        return json.loads(data.decode('utf8', 'ignore'))
    except json.JSONDecodeError as ex:
        logfunc(str(ex))
        return []


def _backup_files(context, suffix):
    return [file_found for file_found in unique_files(context)
            if file_found.endswith(suffix) and 'mirror' not in
            context.get_relative_path(file_found).replace('\\', '/').split('/')]


def _backup_source(context, file_found):
    relative = context.get_relative_path(file_found).replace('\\', '/')
    folder = posixpath.dirname(relative)
    # Partition-root exports can start directly at user_de.
    view = 'data/' + folder if folder.startswith('user_de/') else folder
    scope, _ = canonical_path(view)
    return relative, scope.replace('\x00', '')


@artifact_processor
def get_mms_from_backup(context):
    data_list = []
    sources = []
    for file_found in _backup_files(context, 'mms_backup'):
        source, folder = _backup_source(context, file_found)
        messages = read_messages_from_backup(file_found)
        if messages:
            sources.append(file_found)
        for mms in messages:
            recipients = ', '.join(mms.get('recipients', []))
            body = mms.get('mms_body', '')
            box = MMS_BOX.get(mms.get('msg_box', ''), mms.get('msg_box', ''))
            data_list.append((
                ReadUnixTime(mms.get('date', 0)),
                ReadUnixTime(mms.get('date_sent', 0)),
                _from_local_user(box),
                recipients,
                body,
                box,
                mms.get('ct_l', ''),
                mms.get('sub', ''),
                mms.get('read', ''),
                str(mms.get('mms_addresses', [])),
                mms.get('tr_id', ''),
                mms.get('v', ''),
                mms.get('m_type', ''),
                source,
                json.dumps([folder, recipients], ensure_ascii=False),
            ))

    data_headers = (
        ('Date', 'datetime'),
        ('date_sent', 'datetime'),
        'From Local User',
        'Recipients',
        'Body',
        'Message Box',
        'Content Location',
        'Subject',
        'Read',
        'MMS Addresses',
        'Transaction ID',
        'MMS Version',
        'Message Type',
        'Source File',
        'Conversation Key',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_sms_from_backup(context):
    data_list = []
    sources = []
    for file_found in _backup_files(context, 'sms_backup'):
        source, folder = _backup_source(context, file_found)
        messages = read_messages_from_backup(file_found)
        if messages:
            sources.append(file_found)
        for sms in messages:
            address = sms.get('address', '')
            body = sms.get('body', '')
            box = SMS_TYPE.get(sms.get('type', ''), sms.get('type', ''))
            data_list.append((
                ReadUnixTimeMs(sms.get('date', 0)),
                ReadUnixTimeMs(sms.get('date_sent', 0)),
                _from_local_user(box),
                address,
                body,
                box,
                sms.get('read', ''),
                sms.get('type', ''),
                ', '.join(sms.get('recipients', [])),
                sms.get('status', ''),
                source,
                json.dumps([folder, address], ensure_ascii=False),
            ))

    data_headers = (('Date', 'datetime'), ('date_sent', 'datetime'), 'From Local User', ('Address', 'phonenumber'), 'Body', 'Direction', 'Read', 'Type', 'recipients', 'Status', 'Source File', 'Conversation Key')
    return data_headers, data_list, '\n'.join(sources)
