# pylint: disable=E1101,W0718
__artifacts_v2__ = {
    "get_notificationHistory": {
        "name": "Android Notification History",
        "description": "Notifications recorded in the system_ce notification_history protobufs.",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-02",
        "last_update_date": "2026-12-24",
        "requirements": "",
        "category": "Device Activity",
        "notes": "History Record Time (posted_time_ms): AOSP at the android-14.0.0_r1 tag fills it "
                 "with the phone's clock at the moment it records the notification, which can be later than the "
                 "post "
                 "(https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/notification/NotificationManagerService.java#3162). "
                 "Coverage is limited to the protobuf files still present under "
                 "notification_history/history at the time of extraction, which is not the "
                 "device's full notification history. In AOSP at the android-14.0.0_r1 tag, "
                 "NotificationHistoryDatabase.prune() deletes history files whose file name "
                 "time is at or before a boundary HISTORY_RETENTION_DAYS (1) day back "
                 "(https://android.googlesource.com/platform/frameworks/base/+/"
                 "299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/"
                 "notification/NotificationHistoryDatabase.java#56 "
                 "and lines 229 to 256 of the same file). Other Android releases and vendor builds were not checked. The four Index columns are blank when the record holds no string pool index: the AOSP writer stores an index only for a string in the pool, as its position plus one (https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/notification/NotificationHistoryProtoHelper.java#257). On anne_a15, russell_a14 and sharon_a14 (371 rows) no record holds an index, so a filled Index column is not exercised on real data. Where a record holds no string of its own for Package Name, Channel Name, Channel ID or Conversation ID, the value is looked up in the file's string pool by the record's index. An index with no entry in the pool leaves the value blank and the Index column filled. That path was run only on a constructed file. Image Data Length and Image Data Offset are blank unless the icon is a data icon (Image Type 3) or the record holds the field, and Image Resource ID is blank unless the icon is a resource icon (Image Type 2) or the record holds the field. The AOSP writer stores them only for those types (writeIcon, line 227 of the same file; type numbers at https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/graphics/java/android/graphics/drawable/Icon.java#85). Image Type is the stored icon type number followed by the name of the android.graphics.drawable.Icon constant it equals (Icon.java lines 77 to 106 at the same commit): 1 bitmap, 2 resource, 3 data, 4 uri, 5 adaptive bitmap and 6 uri adaptive bitmap. Any other number is shown alone. The schema's ImageTypeEnum (core/proto/android/server/notificationhistory.proto lines 65 to 73 at the same commit) stops at 5, so the parser keeps a larger number among the record's unknown fields, and the module reads it from there. That path was run only on constructed records. Icon Image is the stored bytes of a data icon (Image Type 3), from the stored offset for the stored length, checked in as media. The bytes are not decoded or checked to be an image. The AOSP writer stores a data icon's byte array with its offset and length (writeIcon, lines 232 to 237 of NotificationHistoryProtoHelper.java), the reader rebuilds the icon from that array at that offset and length (lines 201 to 205), and AOSP documents those bytes as compressed bitmap data that BitmapFactory can decode (Icon.java lines 728 to 734). Icon Image is blank for any other icon type, when the record holds no icon bytes, when the length is 0 or less, and when the offset and length do not fit the stored bytes. Of the 39 images run, 3 held notification records (371 rows), and every icon there is Image Type 2, so Icon Image and the other type names are not exercised on real data. UID and User ID are shown as read. The AOSP writer's ProtoOutputStream does not write a zero (https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/util/proto/ProtoOutputStream.java#1061) and that writer passes UID and User ID on each record, so with that writer a 0 in UID or User ID is the value 0 with nothing written to the file. User ID is 0 and absent from the file on all 371 tested rows. Image Type is blank when the record holds no icon or the icon stores no type. Every tested record holds an icon with a type, so that was run only on constructed records.",
        "paths": ('**/system_ce/*/notification_history/history/*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "anne_a15": "Android 15 | 286 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "sharon_a14": "Android 14 | 44 rows",
        },
    },
    "get_notificationHistory_status": {
        "name": "Android Notification History - Status",
        "description": 'Reports a status label for the notification_history_enabled setting '
                       'found in each user\'s settings_secure.xml.',
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-02",
        "last_update_date": "2026-12-04",
        "requirements": "",
        "category": "Device Activity",
        "notes": "A value read as 1 is shown as Enabled and 0 as Disabled. Any "
                 "other value, and a setting element with no value attribute, is "
                 "shown as Unknown. The stored value itself is not shown. The file is read with the reader the settingsSecure artifact uses (parse_settings_root in settingsSecure.py). A plain XML file that does not parse is read again with invalid UTF-8 bytes replaced, control characters other than tab, line feed and carriage return removed, and bare ampersands escaped. A file that starts with an XML declaration is also wrapped in one root element. If it still does not parse and it holds a settings element, it is read one setting element at a time, as the settingsSecure notes describe. Otherwise the file is skipped and the log says so. No row is produced when the notification_history_enabled key is absent, when the file cannot be read at all, when the element is not a child of the file's first settings element (after its closing tag, for one), or, in a file read one element at a time, when the element does not parse, cannot be cut at the attribute names, and does not start with an id and a name followed by another attribute or the end of the tag, or sits inside a comment. None of these is by itself evidence the feature was off. An element that cannot be cut at the attribute names keeps only its id and name, so it is shown as Unknown, the same label as an element with no value attribute. No element on cookbook_a11, pixel3_a11, samsungs20_a13 or userb2_a13 took that path. It is exercised in the unit test, not on those four images. An ABX file that does not decode is written to the log and gives no row. Six files, two each on cookbook_a11, pixel3_a11 and samsungs20_a13, did not parse as a whole with this artifact's own reader and were read one element at a time. With the shared reader five of them parse after its repair pass, and the user 0 file on samsungs20_a13 is read one element at a time, all 240 elements, one of them repaired, which is not notification_history_enabled. The rows on those three images and on userb2_a13 are the same as before. In AOSP at "
                 "the android-14.0.0_r1 tag, NotificationHistoryManager reads this setting as an integer with a default of 0 and treats a non-zero integer as enabled (https://android.googlesource.com/platform/frameworks/base/+/"
                 "299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/"
                 "notification/NotificationHistoryManager.java#424). A missing value or one that is not an integer reads as the default (core/java/android/provider/Settings.java lines 3703 to 3709 and 6652 to 6655 at the same commit). Other Android releases and vendor builds were not checked. Of the 39 images run, 30 gave a row, 31 rows in all: samsungs20_a13 gave two, one for each of two users. 30 are Unknown from an element with no value attribute, including the rows on the eight sample_data keys that have one. One, russell_a14, is Enabled from a stored 1. No image run gave Disabled, so that label is not "
                 "exercised on real data.",
        "paths": ('**/system/users/*/settings_secure.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "toggle-right",
        "sample_data": {
            "anne_a15": "Android 15 | 1 row",
            "cookbook_a11": "Android 11 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "kevin_pocox7_a15": "Android 15 | 1 row",
            "pixel3_a11": "Android 11 | 1 row",
            "pixel7a_a14": "Android 14 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 2 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 1 row",
            "userb2_a13": "Android 13 | 1 row",
        },
    },
    "get_notificationHistory_snoozed": {
        "name": "Android Notification History - Snoozed",
        "description": "The child elements of snoozed-notifications in "
                       "notification_policy.xml, with the stored key and time.",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-02",
        "last_update_date": "2026-11-23",
        "requirements": "",
        "category": "Device Activity",
        "notes": "Reminder Time is the element's time attribute read as Unix "
                 "milliseconds and Snoozed Notification is its key attribute. "
                 "In AOSP at the android-14.0.0_r1 tag, SnoozeHelper.writeXml "
                 "writes the time attribute only when the value is not before "
                 "the time of writing, and also writes context elements "
                 "there "
                 "(https://android.googlesource.com/platform/frameworks/base/+/"
                 "299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/"
                 "notification/SnoozeHelper.java#464). "
                 "Other Android releases and vendor builds were not checked. "
                 "One row is reported per child element, whatever its tag. Element "
                 "is the tag as stored, Reminder Time is blank where the element has "
                 "no time attribute, and Other Attributes lists every remaining "
                 "attribute as name=value. In a binary XML (ABX) file the values are "
                 "the decoder's text rendering of the typed values, and a null value "
                 "appears as None. A plain XML file that fails to parse is read again with invalid UTF-8 bytes replaced, control characters other than tab, line feed and carriage return removed, and bare ampersands escaped, so its values can differ from the file. If the second read also fails, the file gives no rows and nothing is logged. On samsungs20_a13 the file needed the second read. "
                 "The meaning of the attributes of a context element is not "
                 "established here. On the ten sample_data keys the "
                 "snoozed-notifications element is empty, except on galaxys10_a10, "
                 "where it is absent. The ABX decoder failed on the pixel3_a12 file, so that file was not read. The failure is written to the log and any other file is still read. No image run produced a row, so no row "
                 "of this artifact, notification or context, and no Reminder Time "
                 "conversion is exercised on real data.",
        "paths": ('**/system/notification_policy.xml',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    }
}

import datetime
import os
import re
import xml.etree.ElementTree as ET

from google.protobuf.unknown_fields import UnknownFieldSet

import scripts.artifacts.notification_history_pb.notificationhistory_pb2 as notificationhistory_pb2
from scripts.ilapfuncs import artifact_processor, logfunc, abxread, checkabx, check_in_embedded_media
from scripts.artifacts.settingsSecure import parse_settings_root


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _parse_xml(file_found):
    '''Parse XML, recovering from invalid tokens (stray control chars / bare &).'''
    try:
        return ET.parse(file_found).getroot()
    except ET.ParseError:
        with open(file_found, 'r', encoding='utf-8', errors='replace') as f:
            text = f.read()
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
        text = re.sub(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9A-Fa-f]+);)', '&amp;', text)
        try:
            return ET.fromstring(text)
        except ET.ParseError:
            return ET.Element('empty')


def _setting_elements(file_found):
    '''The setting elements of a settings file, read by the shared settings reader.

    parse_settings_root reads a plain XML file that does not parse whole one setting element
    at a time and logs how. An ABX file that does not decode raises, and is logged here.
    '''
    try:
        root = parse_settings_root(file_found, 'Notification History Status')
    except Exception as ex:
        user = os.path.basename(os.path.dirname(file_found))
        logfunc(f'Notification History Status: {os.path.basename(file_found)} (user {user}) could not be read: '
                f'{type(ex).__name__}: {ex}')
        return []
    if root is None:
        return []
    # The repair pass wraps the whole text in one root, so a setting element after the closing
    # settings tag would be read too. Read only the first settings element when there is one.
    settings = root if root.tag == 'settings' else root.find('.//settings')
    if settings is not None:
        return settings.findall('setting')
    return root.findall('.//setting')


def _xml_root(file_found, multi_root):
    '''Return the XML root for either an ABX-encoded or plain-text XML file.'''
    if checkabx(file_found):
        return abxread(file_found, multi_root).getroot()
    return _parse_xml(file_found)


@artifact_processor
def get_notificationHistory_status(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = []
    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.basename(file_found).endswith('settings_secure.xml'):
            continue
        source_paths.append(file_found)
        user = os.path.basename(os.path.dirname(file_found))
        for setting in _setting_elements(file_found):
            if setting.attrib.get('name') == 'notification_history_enabled':
                value = setting.attrib.get('value')
                value = "Enabled" if value == "1" else "Disabled" if value == "0" else "Unknown"
                data_list.append((value, user))

    data_headers = ('Status', 'User')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_notificationHistory_snoozed(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = []
    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.basename(file_found).endswith('notification_policy.xml'):
            continue
        try:
            root = _xml_root(file_found, False)
        except Exception as ex:
            logfunc(f'Notification History Snoozed: {os.path.basename(file_found)} could not be read: '
                    f'{type(ex).__name__}: {ex}')
            continue
        source_paths.append(file_found)
        for elem in root:
            if elem.tag == 'snoozed-notifications':
                for child in elem:
                    other = '; '.join(f'{name}={value}' for name, value in child.attrib.items()
                                      if name not in ('time', 'key'))
                    data_list.append((_ms_to_utc(child.attrib.get('time')),
                                      child.attrib.get('key'), child.tag, other))

    data_headers = (('Reminder Time', 'datetime'), 'Snoozed Notification', 'Element',
                    'Other Attributes')
    return data_headers, data_list, '\n'.join(source_paths)


ICON_TYPE_RESOURCE = 2
ICON_TYPE_DATA = 3
# android.graphics.drawable.Icon TYPE_* constants (Icon.java lines 77 to 106 at the pinned commit).
ICON_TYPE_NAMES = {1: 'bitmap', 2: 'resource', 3: 'data', 4: 'uri', 5: 'adaptive bitmap', 6: 'uri adaptive bitmap'}


def _raw_icon_type(icon):
    '''The image_type number the record stores. The schema's enum stops at 5, so the parser keeps a
    larger number among the unknown fields instead of in image_type; it is read back from there.
    None when the icon stores no type.'''
    if icon.HasField('image_type'):
        return icon.image_type
    for field in UnknownFieldSet(icon):
        if field.field_number == 1 and field.wire_type == 0:
            return field.data
    return None


def _icon_type(value):
    '''The stored icon type followed by the name of the Icon constant it equals; blank with no icon.'''
    if value is None:
        return None
    return f'{value} ({ICON_TYPE_NAMES[value]})' if value in ICON_TYPE_NAMES else value


def _icon_image(file_found, file_name, notification):
    '''A data icon's bitmap bytes, image_data[offset:offset + length] as the AOSP reader takes them,
    checked in as media. Blank for any other icon, or when the slice does not fit the stored bytes.'''
    if not notification.HasField('icon') or _raw_icon_type(notification.icon) != ICON_TYPE_DATA:
        return ''
    data = notification.icon.image_data
    offset, length = notification.icon.image_data_offset, notification.icon.image_data_length
    if not data or offset < 0 or length <= 0 or offset + length > len(data):
        return ''
    return check_in_embedded_media(file_found, data[offset:offset + length], f'{file_name}_icon') or ''


@artifact_processor
def get_notificationHistory(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = []
    fields = ['uid', 'user_id', 'package_index', 'channel_name', 'channel_id',
              'channel_id_index', 'channel_name_index', 'conversation_id', 'conversation_id_index']
    icon_fields = ['image_type', 'image_bitmap_filename', 'image_resource_id', 'image_resource_id_package',
                   'image_data_length', 'image_data_offset', 'image_uri']

    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            # The glob also returns the enclosing history directory on some
            # extractions; only the per-notification files are protobufs.
            continue
        file_name = os.path.basename(file_found)
        if os.path.dirname(file_found) not in source_paths:
            source_paths.append(os.path.dirname(file_found))
        try:
            notification_history = notificationhistory_pb2.NotificationHistoryProto()
            with open(file_found, 'rb') as f:
                try:
                    notification_history.ParseFromString(f.read())
                except Exception as e:
                    logfunc(f'Error in the ParseFromString() function. The error message was: {e}')
                    continue

            # The string pool holds package, channel and conversation strings, indexed from 1. The AOSP reader
            # also appends each inline string to its pool as it reads. The AOSP writer's indexes all point into
            # the written pool, so that step is not needed for its files and is not repeated here.
            string_pool = {i + 1: text for i, text in enumerate(notification_history.string_pool.strings)}
            major_version = notification_history.major_version if notification_history.HasField('major_version') else None
            file_creation = _ms_to_utc(file_name)

            for notification in notification_history.notification:
                package_name = notification.package if notification.package \
                    else string_pool.get(notification.package_index, "")

                # Recover each field if present in the schema, else mark 'Error'
                values = {}
                for field in fields:
                    try:
                        values[field] = getattr(notification, field)
                    except AttributeError:
                        values[field] = 'Error'
                if notification.HasField('icon'):
                    for icon_field in icon_fields:
                        values[icon_field] = getattr(notification.icon, icon_field)
                    values['image_type'] = _raw_icon_type(notification.icon)
                else:
                    for icon_field in icon_fields:
                        values[icon_field] = None

                for text, index in (('channel_name', 'channel_name_index'), ('channel_id', 'channel_id_index'),
                                    ('conversation_id', 'conversation_id_index')):
                    if not values[text]:
                        values[text] = string_pool.get(values[index], '')

                # The writer stores an index only for a pooled string, and these icon fields only for their
                # own icon type. An unset field there reads as 0, which is not a stored value. A value the
                # record does hold is always shown, and a 0 on the field's own icon type is kept.
                for field in ('package_index', 'channel_name_index', 'channel_id_index', 'conversation_id_index'):
                    if not notification.HasField(field):
                        values[field] = None
                if notification.HasField('icon'):
                    for field, icon_type in (('image_data_length', ICON_TYPE_DATA), ('image_data_offset', ICON_TYPE_DATA),
                                             ('image_resource_id', ICON_TYPE_RESOURCE)):
                        if values['image_type'] != icon_type and not notification.icon.HasField(field):
                            values[field] = None

                posted_time = _ms_to_utc(notification.posted_time_ms) if notification.HasField('posted_time_ms') else ''
                title = notification.title if notification.HasField('title') else None
                text = notification.text if notification.HasField('text') else None

                data_list.append((
                    posted_time, file_creation, title, text, package_name, values['user_id'], values['uid'],
                    values['package_index'], values['channel_name'], values['channel_name_index'],
                    values['channel_id'], values['channel_id_index'], values['conversation_id'],
                    values['conversation_id_index'], major_version, _icon_type(values['image_type']),
                    values['image_bitmap_filename'], values['image_resource_id'],
                    values['image_resource_id_package'], values['image_data_length'],
                    values['image_data_offset'], values['image_uri'],
                    _icon_image(file_found, file_name, notification), file_name))
        except Exception as e:
            logfunc(f'Error while opening notification pb files. The error message was: "{e}"')

    data_headers = (
        ('History Record Time (posted_time_ms)', 'datetime'), ('Timestamp From Protobuf File Name', 'datetime'), 'Title', 'Text', 'Package Name', 'User ID', 'UID', 'Package Index',
        'Channel Name', 'Channel Name Index', 'Channel ID', 'Channel ID Index', 'Conversation ID',
        'Conversation ID Index', 'Major Version', 'Image Type', 'Image Bitmap Filename', 'Image Resource ID',
        'Image Resource ID Package', 'Image Data Length', 'Image Data Offset', 'Image URI', ('Icon Image', 'media'),
        'Protobuf File Name')
    return data_headers, data_list, '\n'.join(source_paths)
