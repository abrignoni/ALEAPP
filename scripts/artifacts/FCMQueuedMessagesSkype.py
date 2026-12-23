"""
Copyright 2022, CCL Forensics

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
__artifacts_v2__ = {
    "get_fcm_skype": {
        "name": "FCM - Skype and Teams Messages",
        "description": "Messages, shared locations, group changes and calls in the queued Skype and Teams push records",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com), @AlexisBrignoni, Claude",
        "creation_date": "2022-01-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Skype is com.skype.raider and Teams is com.microsoft.teams. Records with "
                 "eventType 200, 201, 302, 305 or 306 are listed as messages, 107 as calls and 110 "
                 "as call notices. No published source for these numbers is recorded here; of them "
                 "the images listed in sample_data hold 200, 107 and 110. The other records, among "
                 "them eventType 308, 405, 1304, 1306 and 1400 on those images, carry no message "
                 "text and are left to FCM Dump. The 110 record on pixel3_a12 gives the reason "
                 "AcceptedByOtherInstance, so a call notice is not always a missed call; it holds "
                 "no conversation, which is taken from the call record with the same call ID. "
                 "Content is the text of the message with its markup removed. A location shared in "
                 "Skype is a location element, whose latitude and longitude are whole numbers a "
                 "million times the value in the map link beside them. A location shared in Teams "
                 "is not in the message text, which is blank, but in a card beside it; Latitude "
                 "and Longitude come from that card's map link and Content from its text. The "
                 "point is the one that was sent, which need not be where the sender was. "
                 "isUserLocation is reported as stored. A group change (topic, picture, joining, "
                 "members added or removed) gives the new value or the people, and the initiator. "
                 "No image has a record of members added or removed, so that reading is not "
                 "checked against one. The payload is cut short on two records of hickman_a13; "
                 "what comes before the cut is read and Metadata says so. Original Timestamp is "
                 "originalarrivaltime for a message. For a call it is pnhTime when the record has "
                 "one: the two call records on pixel3_a12 have none, so the column is blank on "
                 "them and that reading is not checked against a record. A time in another form "
                 "than an ISO time is given as stored in Metadata. Records are read from the "
                 "store's table and log files without resolving its current state, so a record a "
                 "later deletion marker removed is still listed. A record found in more than one "
                 "file of a store, or in more than one storage copy of it, is listed once. FCM "
                 "Timestamp is the number in the queue record's key, read as microseconds since "
                 "1970-01-01 and shown in UTC; what event it marks is not established. Android "
                 "User is the user whose Google Play services data holds the store. A row is a "
                 "record in the queued-messages store for the app. Whether the app received it or "
                 "showed it is not established.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "multiline_columns": ["Sender", "Content", "Metadata"],
        "output_types": "all",
        "artifact_icon": "message",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 6 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms vc 263933035 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.gms vc 243233038 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms vc 262634035 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 262031035 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 1 row",
            "pixel3_a12": "Android 12 | com.google.android.gms vc 214516044 | 5 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 1 row",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
            "cookbook_a11": "Android 11 | com.google.android.gms | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.gms | 0 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "s20fe_a13": "Android 13 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
    "get_fcm_skype_notifications": {
        "name": "FCM - Skype and Teams Notifications",
        "description": "Skype and Teams push records with eventType 404, which carry a title and a message",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-01-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "No image listed in sample_data has a record this artifact reads, so its payload "
                 "fields come from the module as first written and are not checked against a "
                 "record. Records are read from the store's table and log files without resolving "
                 "its current state, so a record a later deletion marker removed is still listed. "
                 "A record found in more than one file of a store, or in more than one storage "
                 "copy of it, is listed once. FCM Timestamp is the number in the queue record's "
                 "key, read as microseconds since 1970-01-01 and shown in UTC; what event it marks "
                 "is not established. Android User is the user whose Google Play services data "
                 "holds the store. A row is a record in the queued-messages store for the app. "
                 "Whether the app received it or showed it is not established.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms vc 263933035 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.gms vc 243233038 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms vc 262634035 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 262031035 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms vc 214516044 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
            "cookbook_a11": "Android 11 | com.google.android.gms | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.gms | 0 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "s20fe_a13": "Android 13 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    }
}

import datetime
import html
import json
import re
import urllib.parse
import xml.etree.ElementTree as etree
from html.parser import HTMLParser

from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor, logfunc

_APP_IDS = {"com.skype.raider": "Skype", "com.microsoft.teams": "Teams"}
MESSAGE_TYPES = ("200", "201", "302", "305", "306")
CALL_TYPE = "107"
CALL_NOTICE_TYPE = "110"
NOTIFICATION_TYPE = "404"

STARTS_WITH_NUMBER = re.compile(r"^\d{1,2}:")
ISO_TIME = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?Z")
# The map link of a Teams location card: ...rtp=adr.~pos.<latitude>_<longitude>
CARD_POSITION = re.compile(r"~pos\.(-?\d+(?:\.\d+)?)_(-?\d+(?:\.\d+)?)")
JSON_KEY = re.compile(r'[\s,]*"([^"\\]*)"\s*:\s*')
CARD_TEXT = re.compile(r'\\*"text\\*"\s*:\s*\\*"(.*?)\\*"\s*[,}]')
GROUP_CHANGES = {"topicupdate": "Group topic", "pictureupdate": "Group picture",
                 "joiningenabledupdate": "Joining enabled"}


class _TextParser(HTMLParser):
    """Collects the text of a message, with a line break for each block and the alt text of images."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in ("div", "p", "br"):
            self.parts.append("\n")
        elif tag == "img":
            self.parts.append(dict(attrs).get("alt") or "")


def _iso(value):
    """A UTC datetime from an ISO time, which some records wrap in quotes and give seven decimals."""
    match = ISO_TIME.search(str(value or ""))
    if not match:
        return ""
    micros = int((match.group(2) or "0")[:6].ljust(6, "0"))
    try:
        moment = datetime.datetime.strptime(match.group(1), "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return ""
    return moment.replace(microsecond=micros, tzinfo=datetime.timezone.utc)


def _unread_time(value):
    """The stored value of a time that is not the ISO time _iso reads, so that it is not lost."""
    return [f"Original Timestamp (as stored): {value}"] if value and not _iso(value) else []


def _unix_ms(value):
    try:
        moment = datetime.datetime(1970, 1, 1) + datetime.timedelta(milliseconds=int(value))
    except (OverflowError, TypeError, ValueError):
        return str(value or "")
    return moment.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " UTC"


def _payload(raw):
    """(top-level values, text after them, whether it was cut short) of a JSON object."""
    try:
        return json.loads(raw), "", False
    except json.JSONDecodeError:
        pass
    decoder = json.JSONDecoder()
    values = {}
    position = raw.find("{") + 1
    while position and (key := JSON_KEY.match(raw, position)):
        try:
            values[key.group(1)], position = decoder.raw_decode(raw, key.end())
        except json.JSONDecodeError:
            return values, raw[key.start():], True
    return values, "", True


def _plain(text):
    parser = _TextParser()
    parser.feed(str(text or ""))
    parser.close()
    return re.sub(r"\n\s*\n+", "\n", "".join(parser.parts)).strip()


def _location(element):
    """(content, latitude, longitude, metadata) of a Skype location element."""
    try:
        latitude = int(element.get("latitude")) / 1000000
        longitude = int(element.get("longitude")) / 1000000
    except (TypeError, ValueError):
        latitude = longitude = ""
    place = (element.get("address") or element.get("shortAddress")
             or "".join(element.itertext())).strip()
    metadata = []
    if element.get("isUserLocation"):
        metadata.append(f"isUserLocation: {element.get('isUserLocation')}")
    if stamp := _unix_ms(element.get("timeStamp")):
        metadata.append(f"Location Time: {stamp}")
    return f"Shared location: {place}", latitude, longitude, metadata


def _content(text):
    """(content, latitude, longitude, metadata) of a message's content."""
    text = str(text or "")
    if not text.startswith("<"):
        return html.unescape(text.replace("<em>", "").replace("</em>", "")), "", "", []
    try:
        element = etree.fromstring(text)
    except etree.ParseError:
        return _plain(text), "", "", []
    if element.tag == "location":
        return _location(element)
    if element.tag == "URIObject":
        lines = ["".join(element.itertext()).strip(), f"URI: {element.get('uri')}",
                 f"Doc ID: {element.get('doc_id')}", f"Type: {element.get('type')}"]
        for name, label in (("FileSize", "File Size"), ("OriginalName", "Original Name")):
            found = element.find(name)
            if found is not None:
                lines.append(f"{label}: {found.get('v')}")
        return "\n".join(line for line in lines if line), "", "", []
    if element.tag in GROUP_CHANGES or element.tag in ("addmember", "deletemember"):
        if element.tag in GROUP_CHANGES:
            lines = [f"{GROUP_CHANGES[element.tag]}: {element.findtext('value', '')}"]
        else:
            label = "Member added" if element.tag == "addmember" else "Member removed"
            lines = [f"{label}: {target.text}" for target in element.findall("target")]
        lines.append(f"Initiator: {element.findtext('initiator', '')}")
        if stamp := _unix_ms(element.findtext("eventtime")):
            lines.append(f"Event Time: {stamp}")
        return "\n".join(lines), "", "", []
    return _plain(text), "", "", []


def _texts(item):
    """Every value named text in a card, in its order."""
    if isinstance(item, dict):
        for key, value in item.items():
            if key == "text" and isinstance(value, str):
                yield value
            else:
                yield from _texts(value)
    elif isinstance(item, list):
        for value in item:
            yield from _texts(value)


def _unescaped(text):
    """Text cut out of JSON that was itself stored as a JSON string, with both sets of escapes undone."""
    for _ in range(2):
        try:
            text = json.loads(f'"{text}"')
        except json.JSONDecodeError:
            break
    return text


def _card(payload, rest):
    """(text, latitude, longitude) of the card beside a Teams message, also when it was cut short."""
    properties = payload.get("properties")
    card = str(properties.get("cards") or "") if isinstance(properties, dict) else rest
    try:
        texts = list(_texts(json.loads(card)))
    except json.JSONDecodeError:
        texts = [_unescaped(text) for text in CARD_TEXT.findall(card)]
    lines = []
    for line in texts:
        if line.strip() and line not in lines:
            lines.append(line)
    position = CARD_POSITION.search(card)
    if not position:
        return "\n".join(lines), "", ""
    return "Shared location: " + ", ".join(lines), float(position.group(1)), float(position.group(2))


def _message(rec, app_name):
    values = rec.key_values
    payload, rest, cut_short = _payload(values["rawPayload"])
    content, latitude, longitude, extra = _content(payload.get("content"))
    card, card_latitude, card_longitude = _card(payload, rest)
    if card:
        content = "\n".join(part for part in (content, card) if part)
    if latitude == "":
        latitude, longitude = card_latitude, card_longitude
    metadata = [f"{label}: {payload[key]}" for label, key in (
        ("ID", "id"), ("Client Message ID", "clientmessageid"), ("Thread Topic", "threadtopic"),
        ("Message type", "messagetype")) if payload.get(key)]
    metadata.extend(extra)
    metadata.extend(_unread_time(payload.get("originalarrivaltime")))
    if cut_short:
        metadata.append("The payload was cut short")
    sender = str(payload.get("from") or values.get("senderId") or "").rsplit("/contacts/", maxsplit=1)[-1]
    name = payload.get("imdisplayname") or values.get("displayName")
    return (rec.timestamp, _iso(payload.get("originalarrivaltime")), app_name,
            STARTS_WITH_NUMBER.sub("", values.get("conversationId") or "", count=1),
            values.get("recipientId"), f"{name}\n{sender}" if name else sender, content,
            latitude, longitude, "\n".join(metadata), rec.key, rec.user)


def _call(rec, app_name, calls):
    values = rec.key_values
    if values.get("eventType") == CALL_TYPE:
        name = urllib.parse.unquote(values.get("displayName") or "")
        content = "Call"
        metadata = [f"Is video call?: {values.get('videoCall')}"]
        conversation, caller = values.get("convoId") or "", values.get("callerId") or ""
    else:
        conversation, caller, name = calls.get((rec.user, values.get("callId")), ("", "", ""))
        conversation = values.get("conversationId") or conversation
        caller = values.get("callerMri") or caller
        content = "Call notice"
        metadata = [f"Reason: {values.get('reason')}"]
    if values.get("callId"):
        metadata.append(f"Call ID: {values['callId']}")
    metadata.extend(_unread_time(values.get("pnhTime")))
    return (rec.timestamp, _iso(values.get("pnhTime")), app_name,
            STARTS_WITH_NUMBER.sub("", conversation, count=1), values.get("recipientId"),
            f"{name}\n{caller}" if name else caller, content, "", "", "\n".join(metadata), rec.key, rec.user)


@artifact_processor
def get_fcm_skype(context):
    records, source = fcm_records(context, _APP_IDS)
    calls = {(rec.user, rec.key_values.get("callId")): (
                 rec.key_values.get("convoId") or "", rec.key_values.get("callerId") or "",
                 urllib.parse.unquote(rec.key_values.get("displayName") or ""))
             for rec in records if rec.key_values.get("eventType") == CALL_TYPE}
    data_list = []
    for rec in records:
        event_type = rec.key_values.get("eventType")
        try:
            if event_type in MESSAGE_TYPES:
                data_list.append(_message(rec, _APP_IDS[rec.package]))
            elif event_type in (CALL_TYPE, CALL_NOTICE_TYPE):
                data_list.append(_call(rec, _APP_IDS[rec.package], calls))
        except (AttributeError, KeyError, ValueError, TypeError) as exc:
            logfunc(f"Skype/Teams FCM: could not parse a record with eventType {event_type}: "
                    f"{type(exc).__name__}")
    data_headers = (('FCM Timestamp', 'datetime'), ('Original Timestamp', 'datetime'), 'App',
                    'Conversation ID', 'Recipient', 'Sender', 'Content', ('Latitude', 'latitude'),
                    ('Longitude', 'longitude'), 'Metadata', 'FCM Key', 'Android User')
    return data_headers, data_list, source


@artifact_processor
def get_fcm_skype_notifications(context):
    records, source = fcm_records(context, _APP_IDS)
    data_list = [(rec.timestamp, _APP_IDS[rec.package], rec.key_values.get("title"),
                  rec.key_values.get("msg"), rec.key_values.get("recipientId"),
                  rec.key_values.get("link"), rec.key, rec.user)
                 for rec in records if rec.key_values.get("eventType") == NOTIFICATION_TYPE]
    data_headers = (('FCM Timestamp', 'datetime'), 'App', 'Title', 'Message', 'Recipient', 'Link',
                    'FCM Key', 'Android User')
    return data_headers, data_list, source
