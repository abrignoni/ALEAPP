__artifacts_v2__ = {
    "gmailEmails": {
        "name": "Gmail - App Emails",
        "description": "Parses emails from Gmail",
        "author": "Alexis Brignoni, Patrick Dalla, @stark4n6; @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2023-01-04",
        "last_update_date": "2026-12-13",
        "requirements": "BeautifulSoup",
        "category": "Email",
        "notes": "Recipient and Recipient Name are protobuf fields 1.2 and 1.3, Reply To and "
                 "Reply To Name are 11.17 and 11.15, Subject Line is 5, Mailed By is 11.8, Signed "
                 "by is 11.9 and Timestamp is field 17 read as Unix milliseconds. What Timestamp "
                 "marks is not established, and whether field 1 holds the recipient or the "
                 "sender is not established; the Recipient headers are the module's own names. "
                 "Protobuf field positions are "
                 "not documented and were assigned from the values seen on tested images; Mailed "
                 "By and Signed by reflect stored header values and are not verified against "
                 "Authentication-Results. An absent protobuf field 11 leaves its four header "
                 "columns blank; an unrecognized field 11 type is logged and those columns "
                 "are blank while the otherwise decoded row is retained. The original protobuf "
                 "stays in the source database. Message is the readable text extracted from the stored "
                 "HTML body. Tags, comments and the text of closed style and script elements are "
                 "removed. A style or script that is never closed keeps its text. Line breaks are "
                 "placed at br and block tags. Text the message hides with styling is still reported. "
                 "Soft hyphens and the zero-width characters U+200B, U+200C, U+200D, U+FEFF and U+034F"
                 " show as a space. Other invisible characters are kept as stored. Each link is marked"
                 " [n], and Links lists the link targets by those numbers as Python's HTML parser "
                 "returns them, with character references decoded, so a target can differ from the "
                 "stored href text. Malformed HTML that the parser refuses is reported as stored. How a bare ampersand or malformed HTML is read changes between "
                 "Python versions, so Message and Links can differ between versions for such bodies. A"
                 " repeated target keeps its first number. An empty or short Message does not show the"
                 " message had no text: check the stored HTML. Removing comments and style and script "
                 "text was exercised on constructed bodies only: no body in five corpus runs (854 "
                 "rows) held a comment or such an element. "
                 "A link with no words of its "
                 "own, such as a linked image, still gets a marker, so the words just before a "
                 "marker are not always the link's text. The "
                 "unmodified body stays in the source database. The app keeps one "
                 "bigTopDataDB.<id> store per signed-in account; every matched store is read "
                 "except copies under a .magisk mirror path, across every Android user of the "
                 "device, with duplicate storage spellings (data/data, data/user/<n>, "
                 "data_mirror) collapsed first and stores read in sorted path order. A message "
                 "row with no stored protobuf is not reported; a stored protobuf that cannot be "
                 "decompressed or decoded is logged and not reported, and a decoded record with "
                 "no usable field 17 keeps its row with a blank Timestamp (neither case was seen "
                 "on a tested image). A message with more than one "
                 "attachment row appears once per attachment. Account ID is the numeric store id "
                 "as stored. The Account "
                 "column is filled only when the Java String.hashCode of an address recorded in "
                 "the same app instance's Gmail.xml equals the store id, which held for every "
                 "store in the tested images; a store with no matching recorded address keeps a "
                 "blank Account. Because the store id followed the address and not the Android "
                 "user on every tested store, Account and Account ID would not separate two "
                 "Android users' stores for one account. "
                 "Android User is the Android user id read from the store's path: 0 for data/data and the number in the path for data/user/<n> and data_mirror. It is blank for a store outside those folders, such as a rollback snapshot under misc_ce. A store that cannot be opened or queried is logged and skipped "
                 "without dropping the other accounts' rows.\n"
                 "Field 2 Addresses and Field 4 Addresses list the address entries of the "
                 "message's fields 2 and 4 (address 2, name 3, read as text) as \"Name <address>\", "
                 "one per line, in stored order; what the app uses the two fields for is not "
                 "established, and the column names say only where the values are stored. On the six "
                 "public test images run here (909 rows) field 4 held one entry on 465 rows, field 2 "
                 "on 2 rows of samsunga53_a14, and field 3, of the same shape, on none, so it is not "
                 "reported. Thread Sender, Thread Sender Name and Labels come from the thread summary "
                 "of the items row the message's items_row_id names (items.item_summary_proto), from "
                 "its entry whose field 1 is the message's server id: 2.2 and 2.3 of its field 2, and "
                 "its field 4 label ids as stored, joined by a space. On those images Thread Sender "
                 "equals Reply To on every row that has both, except 12 rows where Reply To is stored "
                 "abbreviated with '...', for which it gives the whole address, and 2 rows where Reply "
                 "To is not stored as text; Thread Sender Name is filled on 268 rows whose Reply To "
                 "Name is blank. The three are blank when the summary has no entry for the message "
                 "(1 row of the 909). The thread summary layout was also seen on a private sample.\n"
                 "Message ID is field 8 and In Reply To ID is field 9, both read as text; "
                 "both headers are the module's own names. On the "
                 "17 images in this artifact's sample_data (2,601 messages) field 8 held one value "
                 "in the <id@domain> form of an email Message-ID header on 2,594 messages. The "
                 "other 7 (6 on pixel3_a11, 1 on s20fe_a13) have no field 8 and Message ID is "
                 "blank. On userb2_a13 two stored messages hold the same value. "
                 "Field 9 was filled on 33 messages of 9 images, with one id each: on 14 it equals "
                 "the field 8 of a stored message of the same thread whose field 17 time is "
                 "earlier, and on 19 no message in the same store has that id. Field 10 held the same value as field 9 on all 33, so it is "
                 "not reported, and which email header each of the two copies is not established. "
                 "Android User was uniform on 15 of the 17 images, 0 on every row; russell_a14 and "
                 "russell_pixel6a_a13 have rows for users 0 and 10.",
        "paths": ('*/com.google.android.gm/databases/bigTopDataDB.*','*/com.google.android.gm/files/downloads/*/attachments/*/*.*','*/com.google.android.gm/shared_prefs/Gmail.xml'),
        "output_types": "standard",
        "multiline_columns": ["Message", "Links", "Field 2 Addresses", "Field 4 Addresses"],
        "artifact_icon": "inbox",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gm vc 65346694 | 200 rows",
            "cookbook_a11": "Android 11 | com.google.android.gm vc 64291995 | 201 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gm vc 65800239 | 201 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gm vc 65854395 | 202 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gm vc 65346694 | 206 rows",
            "pixel3_a11": "Android 11 | com.google.android.gm vc 62324124 | 225 rows",
            "pixel3_a12": "Android 12 | com.google.android.gm vc 62900470 | 152 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gm vc 64361093 | 206 rows",
            "s20fe_a13": "Android 13 | com.google.android.gm vc 65854395 | 4 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gm vc 65429598 | 112 rows across 2 account stores",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 207 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 28 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gm vc 65465122 | 109 rows",
            "sharon_a13": "Android 13 | com.google.android.gm vc 63927777 | 100 rows",
            "russell_a14": "Android 14 | com.google.android.gm vc 64738650 | 267 rows across 2 Android users",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gm vc 63927733 | 40 rows across 2 Android users",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 186 rows",
        },
    },
    "gmailAttachments": {
        "name": "Gmail - Attachments",
        "description": "Parses the attachment records stored inside Gmail messages, with the "
                       "files the app kept for them",
        "author": "@hennesseezz, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Email",
        "notes": "One row per attachment entry (field 14) of each message in "
                 "item_messages.zipped_message_proto. Within an entry, Attachment Name is 1.4.3, "
                 "MIME Type 1.4.4, Size 1.4.5 in bytes and SHA-256 (as stored) 1.4.6.4. Field "
                 "positions are not documented and were assigned from the values seen on the "
                 "images in sample_data, where 10 of 17 hold entries (74 entries, all of this "
                 "layout). The same 74 attachments are listed in "
                 "item_message_attachments, which has a file name, URL, cache key and "
                 "attachment_hash but no type or size column. What attachment_hash is computed "
                 "from is not established; it was not the SHA-256 of any linked file. Field 1.4.6.2 equals that table's attachment_hash on all 74; it is also "
                 "the end of the name of the folder under files/downloads/<id>/attachments that "
                 "holds the app's files for the attachment, which is how files are linked to a "
                 "row. Only files of the same app instance are linked.\n"
                 "SHA-256 (as stored) is blank when the entry has no 1.4.6.4: all 22 entries of "
                 "pixel3_a11, all 4 of galaxys10_a10 and the 4 named 'noname' on pixel3_a12. The "
                 "other 44 entries have one.\n"
                 "A linked file is hashed when its entry has a stored SHA-256. Stored Attachment shows a file whose SHA-256 equals "
                 "the stored value. Other Stored File shows a file in the attachment's folder whose "
                 "SHA-256 differs from the stored value. Stored File Not Compared shows a file "
                 "kept for an attachment with no usable stored SHA-256, or a file that could not "
                 "be read to hash it, so whether it is the attachment as recorded was not "
                 "checked. On these images 35 of the 44 entries with a SHA-256 had a matching "
                 "file. Other Stored File held 6 files: 3 pictures of document pages "
                 "named .png (samsunga53_a14 and sharon_a14) and 3 smaller JPEG files with the attachment's "
                 "own name (pixel7a_a14). Stored File Not Compared held 26 files, all on "
                 "pixel3_a11 and galaxys10_a10, each with the recorded name and size. Stored "
                 "Attachment was empty on every row of those two images. A row "
                 "without a file shows that the extraction held no file under a folder ending in "
                 "that key for the same app instance; it does not show whether the attachment was opened. A stored "
                 "file does not show that a person opened it. Stored File Paths lists every "
                 "linked file.\n"
                 "A file in those folders that no entry names is not reported: 15 on pixel3_a11 "
                 "and 14 on each of hc_pixel8pro_a16 and hc_pixel8pro_a17. Check the folders "
                 "themselves for such files.\n"
                 "Timestamp is the message's field 17 and Thread Sender its thread summary sender, both "
                 "as described in Gmail - App Emails, where Account, Account ID and Android User "
                 "are described too. Email ID is server_perm_id and Subject Line is field 5. "
                 "Android User was uniform on these images, 0 on every "
                 "row. Entries can include pictures placed in a message's body. A "
                 "message that cannot be decompressed or decoded, and an attachment entry of an "
                 "unexpected type, is logged and not reported; neither was seen on these images. Files sent as links, such as "
                 "Google Drive shares, are not covered. "
                 "The item_message_doc_attachments and pending_attachments tables, empty or absent "
                 "on these images, are not read, nor is the attachment_metadata table of the "
                 "app's metadata.<id>.db, which holds file paths with received_time_ms and "
                 "last_access_time_ms values.",
        "paths": ('*/com.google.android.gm/databases/bigTopDataDB.*','*/com.google.android.gm/files/downloads/*/attachments/*/*','*/com.google.android.gm/shared_prefs/Gmail.xml'),
        "output_types": "standard",
        "multiline_columns": ["Stored File Paths"],
        "artifact_icon": "paperclip",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows (no message has an entry)",
            "cookbook_a11": "Android 11 | com.google.android.gm vc 64291995 | 0 rows (no message has an entry)",
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 4 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gm vc 65800239 | 0 rows (no message has an entry)",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gm vc 65854395 | 0 rows (no message has an entry)",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gm vc 65346694 | 0 rows (no message has an entry)",
            "pixel3_a11": "Android 11 | com.google.android.gm vc 62324124 | 22 rows",
            "pixel3_a12": "Android 12 | com.google.android.gm vc 62900470 | 15 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gm vc 64361093 | 4 rows",
            "russell_a14": "Android 14 | com.google.android.gm vc 64738650 | 8 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gm vc 63927733 | 0 rows (no message has an entry)",
            "s20fe_a13": "Android 13 | com.google.android.gm vc 65854395 | 0 rows (no message has an entry)",
            "samsunga53_a14": "Android 14 | com.google.android.gm vc 65429598 | 7 rows across 2 account stores",
            "samsungs20_a13": "Android 13 | com.google.android.gm vc 65465122 | 4 rows",
            "sharon_a13": "Android 13 | com.google.android.gm vc 63927777 | 6 rows",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 3 rows",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 1 row",
        },
    },
    "gmailLabels": {
        "name": "Gmail - Label Details",
        "description": "Parses email label metadata from Gmail",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2023-01-04",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Email",
        "notes": "One row per label per account store. Every matched bigTopDataDB.<id> store is "
                 "read except copies under a .magisk mirror path, across every Android user of the "
                 "device, with duplicate storage spellings collapsed first and stores read in "
                 "sorted path order. Account ID is the numeric store id as stored; the Account "
                 "column is resolved from the same app instance's Gmail.xml as described in Gmail "
                 "- App Emails. "
                 "Label values are reported as stored. Because the store id followed the address "
                 "and not the Android user on every tested store, Account and Account ID would not"
                 " separate two Android users' stores for one account. "
                 "Android User is the Android user id read from the store's path: 0 for data/data and the number in the path for data/user/<n> and data_mirror. It is blank for a store outside those folders, such as a rollback snapshot under misc_ce.",
        "paths": ('*/com.google.android.gm/databases/bigTopDataDB.*','*/com.google.android.gm/shared_prefs/Gmail.xml'),
        "output_types": ["html","tsv","lava"],
        "artifact_icon": "mail",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gm vc 65346694 | 32 rows",
            "cookbook_a11": "Android 11 | com.google.android.gm vc 64291995 | 31 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 30 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gm vc 65800239 | 33 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gm vc 65854395 | 33 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gm vc 65346694 | 32 rows",
            "pixel3_a11": "Android 11 | com.google.android.gm vc 62324124 | 30 rows",
            "pixel3_a12": "Android 12 | com.google.android.gm vc 62900470 | 30 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gm vc 64361093 | 32 rows",
            "s20fe_a13": "Android 13 | com.google.android.gm vc 65854395 | 33 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gm vc 65429598 | 66 rows across 2 account stores",
            "samsungs20_a13": "Android 13 | com.google.android.gm vc 65465122 | 33 rows",
            "sharon_a13": "Android 13 | com.google.android.gm vc 63927777 | 31 rows",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 32 rows",
            "russell_a14": "Android 14 | com.google.android.gm vc 64738650 | 64 rows across 2 Android users",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gm vc 63927733 | 62 rows across 2 Android users",
            "userb2_a13": "Android 13 | com.google.android.gm vc 64855928 | 32 rows",
        },
    },
    "gmailDownloadRequests": {
        "name": "Gmail - Download Requests",
        "description": "Parses download requests from Gmail",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2023-01-04",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Email",
        "notes": "Every matched downloader.db is read, across every Android user of the device, with duplicate storage spellings collapsed first and stores read in sorted path order. Android User is the Android user id read from the database's path (0 for data/data). It is blank for a path outside the app data folders, such as a rollback snapshot.",
        "paths": ('*/com.google.android.gm/databases/downloader.db*'),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.google.android.gm vc 62632206 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.gm vc 62324124 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.gm vc 62900470 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gm vc 64361093 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gm vc 65429598 | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gm vc 63927777 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gm vc 64719072 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.gm vc 64738650 | 2 rows",
        },
    }
}

import hashlib
import os
import re
import sqlite3
import zlib
from datetime import datetime, timezone

from html.parser import HTMLParser

from bs4 import BeautifulSoup, CData, NavigableString
from bs4.builder import ParserRejectedMarkup
from bs4.element import PreformattedString, Tag

from scripts.artifacts.gmail import _parse_xml
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files
from scripts.context import Context
from scripts.ilapfuncs import open_sqlite_db_readonly, check_in_media, get_sqlite_db_records, artifact_processor, \
    decode_protobuf, logfunc, is_sqlite_sidecar

# whitespace plus the invisible padding characters observed in marketing preheaders
_WHITESPACE_RUN = re.compile(r'[\s\u00ad\u034f\u200b\u200c\u200d\ufeff]+')
_LINE_END = re.compile(r'\r\n|\r|\n')
_NON_DISPLAY_TAGS = ('script', 'style')
_CELL_TAGS = ('td', 'th')
_BLOCK_TAGS = ('address', 'article', 'aside', 'blockquote', 'center', 'dd', 'details', 'div', 'dl',
               'dt', 'fieldset', 'figcaption', 'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4',
               'h5', 'h6', 'header', 'hr', 'li', 'main', 'nav', 'ol', 'p', 'pre', 'section',
               'table', 'title', 'tr', 'ul')

# An address entry: address 2 and name 3 are text. Without a type the decoder can read a short
# text, such as a name, as a nested message
_ADDRESS = {'type': 'message', 'message_typedef': {'2': {'type': 'bytes'}, '3': {'type': 'bytes'}}}
# A message record's address fields 2 and 4, and its own id 8 and the id 9 it answers
_MESSAGE_TYPEDEF = {'2': _ADDRESS, '4': _ADDRESS, '8': {'type': 'bytes'}, '9': {'type': 'bytes'}}
# A thread summary's per-message entry: id 1, sender 2 and label ids 4
_SUMMARY_TYPEDEF = {'2': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes'}, '2': _ADDRESS,
                                                                 '4': {'type': 'bytes'}}}}

# A message record's subject 5 and attachment entry 14. The subject, name, type and hash texts are
# given a type for the same reason as an address
_ATTACHMENT_TYPEDEF = {'5': {'type': 'bytes'}, '14': {'type': 'message', 'message_typedef': {'1': {
    'type': 'message', 'message_typedef': {'4': {'type': 'message', 'message_typedef': {
        '3': {'type': 'bytes'}, '4': {'type': 'bytes'}, '6': {'type': 'message', 'message_typedef': {
            '2': {'type': 'bytes'}, '4': {'type': 'bytes'}}}}}}}}}}
_ATTACHMENT_FILE = re.compile(r'/files/downloads/[^/]+/attachments/([^/]+)/[^/]+$')
_SHA256 = re.compile(r'[0-9a-f]{64}')


class _LineBreak(NavigableString):
    """A marker placed in the parsed tree. It is not evidence text and is never emitted."""


def body_text_and_links(html_body):
    """The readable text of an HTML body plus the link targets it carries.

    Tags and the contents of closed style and script elements are dropped. A br or block element
    ends a line, table cells are separated by a space and text inside pre keeps its
    lines. Within a line, whitespace runs (including the zero-width padding marketing
    mail hides its preheader behind) collapse to one space. Each link's place in the
    text is marked [n], and the second value lists the targets by those numbers, as
    the parser returns them. A repeated target keeps its first number. A link with no words of its own,
    such as a linked image, still gets a marker, so the words just before a marker are
    not always the link's text."""
    if not html_body:
        return '', ''
    source = html_body.decode('utf-8', 'replace') if isinstance(html_body, bytes) else str(html_body)
    try:
        scan = HTMLParser()
        scan.feed(source)
        # A style or script left open holds the rest of the body. Closing it for the parse keeps
        # that text on Python versions that would otherwise drop it at the end of the input.
        open_element = scan.cdata_elem if scan.cdata_elem in _NON_DISPLAY_TAGS else None
        closer = f'</{open_element}>' if open_element else ''
        soup = BeautifulSoup(html_body + (closer.encode() if isinstance(html_body, bytes) else closer),
                             'html.parser')
    except (AssertionError, ParserRejectedMarkup):
        # Some Python versions refuse malformed markup. One body must not stop the artifact,
        # so the body is reported as stored.
        return source, ''
    for name in _NON_DISPLAY_TAGS:
        found = soup.find_all(name)
        # The scan and the tree can disagree on malformed input, so the element may be absent.
        if name == open_element and found:
            found.pop()
        for hidden in found:
            hidden.extract()
    targets = []
    numbers = {}
    for anchor in soup.find_all('a', href=True):
        href = anchor.get('href')
        if not href:
            continue
        if href not in numbers:
            targets.append(href)
            numbers[href] = len(targets)
        anchor.append(NavigableString(f' [{numbers[href]}]'))
    for tag in soup.find_all(_BLOCK_TAGS):
        tag.insert(0, _LineBreak(''))
        tag.append(_LineBreak(''))
    for tag in soup.find_all(_CELL_TAGS):
        tag.append(NavigableString(' '))
    has_pre = soup.find('pre') is not None
    lines = [[]]
    for node in soup.descendants:
        if isinstance(node, _LineBreak):
            # A block edge ends a line that has text. It never makes a blank line by itself.
            if _WHITESPACE_RUN.sub('', ''.join(lines[-1])):
                lines.append([])
            else:
                lines[-1] = []
        elif isinstance(node, Tag) and node.name == 'br':
            lines.append([])
        elif isinstance(node, NavigableString) and (
                isinstance(node, CData) or not isinstance(node, PreformattedString)):
            if has_pre and node.find_parent('pre') is not None:
                first, *rest = _LINE_END.split(str(node))
                lines[-1].append(first)
                lines.extend([line] for line in rest)
            else:
                lines[-1].append(str(node))
    kept = []
    for line in lines:
        line = _WHITESPACE_RUN.sub(' ', ''.join(line)).strip()
        if line or (kept and kept[-1]):  # one blank line at most, none at the start
            kept.append(line)
    text = '\n'.join(kept).rstrip('\n')
    links = '\n'.join(f'[{number}] {target}' for number, target in enumerate(targets, 1))
    return text, links


def _sort_key(path):
    """Evidence-relative path with one separator, so ordering is platform-independent."""
    return Context.get_relative_path(str(path)).replace('\\', '/')


def _container_of(path):
    """Storage-view aware prefix above the app's own data directory, so files from one
    Android user (or one storage volume) only pair with files from the same one."""
    key, _rank = canonical_path(_sort_key(path))
    return key.split('/com.google.android.gm/', 1)[0]


def _java_string_hash(text):
    """Java String.hashCode, the scheme the store filename suffixes follow on tested images."""
    value = 0
    for char in text:
        value = (31 * value + ord(char)) & 0xFFFFFFFF
    return value - 0x100000000 if value >= 0x80000000 else value


def _accounts_by_store_id(files_found):
    """{(container, store id): account address} from each container's Gmail.xml.

    Gmail.xml records the signed-in account addresses (the active-account value and
    the <address>-account-alias keys). A store is attributed to an address only when
    the Java String.hashCode of a recorded address equals the store's own numeric
    filename suffix; a store with no matching recorded address stays unresolved.
    """
    mapping = {}
    for file_found in files_found:
        file_found = str(file_found)
        if os.path.basename(file_found) != 'Gmail.xml':
            continue
        addresses = set()
        for child in _parse_xml(file_found):
            name = child.attrib.get('name', '')
            if name == 'active-account' and child.text:
                addresses.add(child.text)
            elif name.endswith('-account-alias') and '@' in name:
                addresses.add(name[:-len('-account-alias')])
        container = _container_of(file_found)
        for address in addresses:
            mapping[(container, str(_java_string_hash(address)))] = address
    return mapping


def _gmail_stores(files_found, basename_prefix):
    """The matched database files, one per account store, in sorted path order."""
    stores = []
    for file_found in files_found:
        file_found = str(file_found)
        base = os.path.basename(file_found)
        if is_sqlite_sidecar(file_found) or base.startswith('.'):
            continue
        if file_found.find('.magisk') >= 0 and file_found.find('mirror') >= 0:
            continue  # Skip mirror, it should be duplicate data
        if base.startswith(basename_prefix):
            stores.append(file_found)
    stores.sort(key=_sort_key)
    return stores


def _text(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return value if isinstance(value, str) else ''


def _entries(value):
    return value if isinstance(value, list) else [value] if value is not None else []


def _addresses(value):
    """Address entries ({2: address, 3: name}) as 'Name <address>', one per line, in stored order."""
    out = []
    for entry in _entries(value):
        if not isinstance(entry, dict):
            continue
        address, name = _text(entry.get('2')), _text(entry.get('3'))
        if address or name:
            out.append(f'{name} <{address}>' if name and address and name != address else address or name)
    return '\n'.join(out)


def _thread_summaries(cursor, source_file):
    """{items row_id: the entries of its thread summary}. items.item_summary_proto field 2 holds
    one entry per message of the thread: 2.1 its server id, 2.2 its sender (address 2.2.2, name
    2.2.3) and 2.4 its label ids."""
    summaries = {}
    cursor.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'items'")
    if cursor.fetchone() is None:
        return summaries
    try:
        cursor.execute('SELECT row_id, item_summary_proto FROM items')
        blobs = cursor.fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Gmail thread summaries not read in {source_file[:240]!r}: {type(ex).__name__}')
        return summaries
    for row_id, blob in blobs:
        if not blob:
            continue
        raw = bytes(blob)
        try:
            # zlib-compressed after a one-byte prefix, as zipped_message_proto, or plain
            raw = zlib.decompress(raw[1:])
        except zlib.error:
            pass
        try:
            summary, _typedef = decode_protobuf(raw, _SUMMARY_TYPEDEF)
        except Exception as ex:  # pylint: disable=broad-exception-caught
            # One undecodable summary must not cost the store its rows
            logfunc(f'Unable to decode a Gmail thread summary in {source_file[:240]!r}: {type(ex).__name__}')
            continue
        summaries[row_id] = [entry for entry in _entries(summary.get('2') if isinstance(summary, dict) else None)
                             if isinstance(entry, dict)]
    return summaries


def _summary_entry(summaries, items_row_id, server_id):
    """The entry for one message in the thread summary of the items row the message names."""
    # compared as the stored bytes: a replacement-decoded text could match another id
    wanted = server_id.encode('utf-8') if isinstance(server_id, str) else server_id
    if not isinstance(wanted, bytes) or not wanted:
        return {}
    return next((entry for entry in summaries.get(items_row_id, []) if entry.get('1') == wanted), {})


def _sha256_of(path):
    """The SHA-256 of a file, or '' when it cannot be read."""
    digest = hashlib.sha256()
    try:
        with open(path, 'rb') as stored:
            for block in iter(lambda: stored.read(1024 * 1024), b''):
                digest.update(block)
    except OSError as ex:
        logfunc(f'Unable to hash a Gmail attachment file: {type(ex).__name__}')
        return ''
    return digest.hexdigest()


def _attachment_files(files_found):
    """{container: [(attachment folder name, file path)]}, in sorted path order."""
    found = {}
    for path in sorted(map(str, files_found), key=_sort_key):
        match = _ATTACHMENT_FILE.search(_sort_key(path))
        if match and os.path.isfile(path):
            found.setdefault(_container_of(path), []).append((match.group(1), path))
    return found


def _attachment_entries(blob, where):
    """The attachment entries of one stored message: (name, type, size, SHA-256, file key)."""
    try:
        message, _typedef = decode_protobuf(zlib.decompress(bytes(blob)[1:]), _ATTACHMENT_TYPEDEF)
    except Exception as ex:  # pylint: disable=broad-exception-caught
        # One undecodable record must not cost the store its other rows
        logfunc(f'Unable to decode a Gmail message record {where}: {type(ex).__name__}; attachments not reported')
        return {}, []
    entries = []
    for entry in _entries(message.get('14')):
        part = entry.get('1') if isinstance(entry, dict) else None
        detail = part.get('4') if isinstance(part, dict) else None
        if not isinstance(detail, dict):
            logfunc(f'Unrecognized Gmail attachment entry {where}; entry not reported')
            continue
        hashes = detail.get('6') if isinstance(detail.get('6'), dict) else {}
        size = detail.get('5')
        entries.append((_text(detail.get('3')), _text(detail.get('4')), size if isinstance(size, int) else '',
                        _text(hashes.get('4')), _text(hashes.get('2'))))
    return message, entries


@artifact_processor
def gmailEmails(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = set()
    accounts = _accounts_by_store_id(files_found)

    for bigTopDataDB in _gmail_stores(files_found, 'bigTopDataDB'):
        store_name = os.path.basename(bigTopDataDB)
        account_id = store_name.split('bigTopDataDB.', 1)[1] if '.' in store_name else ''
        account = accounts.get((_container_of(bigTopDataDB), account_id), '')
        source_file = Context.get_relative_path(bigTopDataDB)

        db = open_sqlite_db_readonly(bigTopDataDB)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute('''
            select *
            from item_messages
            left join item_message_attachments on item_messages.row_id = item_message_attachments.item_messages_row_id
            ''')
            all_rows = cursor.fetchall()

            cursor.execute('''PRAGMA table_info(item_messages);''')
            columns_info = cursor.fetchall()
            summaries = _thread_summaries(cursor, source_file)
        except sqlite3.Error as ex:
            # One unreadable or drifted store must not cost the other accounts their rows
            logfunc(f'Unable to read Gmail store {source_file}: {ex}')
            continue
        finally:
            db.close()

        source_paths.add(bigTopDataDB)
        proto_col = ''
        for col_info in columns_info:
            if col_info[1] == "zipped_message_proto":
                proto_col = col_info[0]

        for row in all_rows:
            proto_blob = row[proto_col]
            if proto_blob is not None:
                arreglo = bytearray(proto_blob)
                arreglo = arreglo[1:]
                try:
                    decompressed_data = zlib.decompress(arreglo)
                    message, _typedef = decode_protobuf(decompressed_data, _MESSAGE_TYPEDEF)
                except Exception as ex:  # pylint: disable=broad-exception-caught
                    # One undecodable record must not cost the store its other rows
                    logfunc(f'Unable to decode a Gmail message record in {source_file[:240]!r} '
                            f'for server id {str(row[1])[:80]!r}: {type(ex).__name__}; '
                            'record not reported')
                    continue
                if not isinstance(message, dict):
                    logfunc(f'Unrecognized Gmail message record in {source_file[:240]!r} '
                            f'for server id {str(row[1])[:80]!r}; record not reported')
                    continue

                try:
                    timestamp = (datetime.fromtimestamp(message['17'] / 1000, timezone.utc))
                except (KeyError, TypeError, ValueError, OverflowError, OSError):
                    timestamp = ''
            else:
                continue

            serverid = row[1]
            attachname = row[15]
            attachhash = row[16]
            attachment = ''

            field_2, field_4 = _addresses(message.get('2')), _addresses(message.get('4'))
            summary = _summary_entry(summaries, row[2], serverid)
            thread_sender = summary.get('2') if isinstance(summary.get('2'), dict) else {}
            labels = [_text(label) for label in _entries(summary.get('4')) if isinstance(label, bytes)]

            if not isinstance(message.get('1'), dict):
                message = {key: value for key, value in message.items() if key != '1'}
            to = (message.get('1', '')).get('2', '') if '1' in message and '2' in message['1'] else '' #receiver
            if isinstance(to, bytes):
                to = to.decode()

            toname = (message.get('1', '')).get('3', '') if '1' in message and '3' in message['1'] else '' #receiver name
            if isinstance(toname, bytes):
                toname = toname.decode()

            header = message.get('11', {})
            if not isinstance(header, dict):
                logfunc(f'Unrecognized Gmail field 11 type {type(header).__name__} '
                        f'in {source_file[:240]!r} for server id {str(serverid)[:80]!r}; '
                        'header columns omitted')
                header = {}

            replyto = header.get('17', '') if '17' in header else '' #reply email
            if isinstance(replyto, bytes):
                replyto = replyto.decode()

            replytoname = header.get('15', b'') #reply name
            if '15' in header and isinstance(header.get('15', b''), bytes):
                replytoname = replytoname.decode()
            else:
                replytoname = header.get('15', '')

            subjectline = (message.get('5', '')) #Subject line
            if subjectline != '':
                if isinstance(subjectline, bytes):
                    subjectline = subjectline.decode()
                else:
                    subjectline = ''

            messagehtml = ''
            messagetest = (message.get('6', '')) #HTML message
            if messagetest != '':
                messagetest = message['6'].get('2','')
                if messagetest != '':
                    try:
                        if isinstance(message['6']['2'], list):
                            for x in message['6']['2']:
                                messagehtml = messagehtml + (x['3']['2'].decode())
                        else:
                            messagehtml = (message['6']['2']['3']['2'].decode())
                    except (AttributeError, KeyError, TypeError, IndexError):
                        # The body node nesting varies between app versions
                        logfunc(f'Unrecognized Gmail message body structure for server id {serverid}; body omitted')

            mailedby = (header.get('8', b'')) #mailed by
            if isinstance(header.get('8', ''), bytes):
                mailedby = mailedby.decode()
            else:
                mailedby = ''

            signedby = (header.get('9', b'')) #signed by
            if isinstance(header.get('9', ''), bytes):
                signedby = signedby.decode()
            else:
                signedby = ''

            if attachname == 'noname':
                attachname = ''
            elif attachname is None:
                attachname = ''
            elif attachhash is None:
                attachhash = ''
            else:
                for attachpath in files_found:
                    attachpath = str(attachpath)
                    if attachhash in attachpath:
                        if attachpath.endswith(attachname):
                            attachment = check_in_media(attachpath, name=attachname) or ''

            message_text, message_links = body_text_and_links(messagehtml)
            data_list.append((timestamp,account,account_id,serverid,message_text,message_links,attachment,attachname,to,toname,replyto,replytoname,subjectline,mailedby,signedby,
                              field_2,field_4,_text(thread_sender.get('2')),
                              _text(thread_sender.get('3')),' '.join(labels),_text(message.get('8')),_text(message.get('9')),
                              android_user(source_file)))

    data_headers = (('Timestamp','datetime'),'Account','Account ID','Email ID','Message','Links',('Attachment','media'),'Attachment Name','Recipient','Recipient Name','Reply To','Reply To Name','Subject Line','Mailed By','Signed by',
                    'Field 2 Addresses','Field 4 Addresses','Thread Sender',
                    'Thread Sender Name','Labels','Message ID','In Reply To ID','Android User')
    return data_headers, data_list, '\n'.join(sorted(source_paths))

@artifact_processor
def gmailAttachments(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = set()
    accounts = _accounts_by_store_id(files_found)
    stored_files = _attachment_files(files_found)

    for bigTopDataDB in _gmail_stores(files_found, 'bigTopDataDB'):
        store_name = os.path.basename(bigTopDataDB)
        account_id = store_name.split('bigTopDataDB.', 1)[1] if '.' in store_name else ''
        container = _container_of(bigTopDataDB)
        account = accounts.get((container, account_id), '')
        source_file = Context.get_relative_path(bigTopDataDB)

        db = open_sqlite_db_readonly(bigTopDataDB)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute('''
            select server_perm_id, items_row_id, zipped_message_proto
            from item_messages
            where zipped_message_proto is not null
            order by row_id
            ''')
            messages = cursor.fetchall()
            summaries = _thread_summaries(cursor, source_file)
        except sqlite3.Error as ex:
            # One unreadable or drifted store must not cost the other accounts their rows
            logfunc(f'Unable to read Gmail store {source_file}: {ex}')
            continue
        finally:
            db.close()
        source_paths.add(bigTopDataDB)

        for server_id, items_row_id, blob in messages:
            message, entries = _attachment_entries(
                blob, f'in {source_file[:240]!r} for server id {str(server_id)[:80]!r}')
            if not entries:
                continue
            try:
                timestamp = datetime.fromtimestamp(message['17'] / 1000, timezone.utc)
            except (KeyError, TypeError, ValueError, OverflowError, OSError):
                timestamp = ''
            sender = _summary_entry(summaries, items_row_id, server_id).get('2')
            sender = _text(sender.get('2')) if isinstance(sender, dict) else ''

            for name, mime_type, size, sha256, file_key in entries:
                originals, others, not_compared, paths = [], [], [], []
                for folder, path in stored_files.get(container, []) if file_key else []:
                    if folder != file_key and not folder.endswith('_' + file_key):
                        continue
                    # Without both hashes nothing shows that the file is, or is not, the attachment
                    computed = _sha256_of(path) if _SHA256.fullmatch(sha256.lower()) else ''
                    group = not_compared if not computed else originals if computed == sha256.lower() else others
                    media = check_in_media(path, name=os.path.basename(path))
                    if media:
                        group.append(media)
                    paths.append(_sort_key(path))
                data_list.append((timestamp, account, account_id, server_id, sender, _text(message.get('5')),
                                  name, mime_type, size, sha256, originals or '', others or '',
                                  not_compared or '', '\n'.join(paths), android_user(source_file)))

    data_headers = (('Timestamp', 'datetime'), 'Account', 'Account ID', 'Email ID', 'Thread Sender', 'Subject Line',
                    'Attachment Name', 'MIME Type', ('Size', 'number'), ('SHA-256 (as stored)', 'hash'),
                    ('Stored Attachment', 'media'), ('Other Stored File', 'media'), ('Stored File Not Compared', 'media'),
                    'Stored File Paths', 'Android User')
    return data_headers, data_list, '\n'.join(sorted(source_paths))

@artifact_processor
def gmailLabels(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = set()
    accounts = _accounts_by_store_id(files_found)

    for bigTopDataDB in _gmail_stores(files_found, 'bigTopDataDB'):
        store_name = os.path.basename(bigTopDataDB)
        account_id = store_name.split('bigTopDataDB.', 1)[1] if '.' in store_name else ''
        account = accounts.get((_container_of(bigTopDataDB), account_id), '')
        source_file = Context.get_relative_path(bigTopDataDB)
        source_paths.add(bigTopDataDB)

        query = '''
        select
        label_server_perm_id,
        unread_count,
        total_count,
        unseen_count
        from label_counts
        order by label_server_perm_id
        '''

        db_records = get_sqlite_db_records(bigTopDataDB, query)

        for record in db_records:
            data_list.append((account,account_id,record[0],record[1],record[2],record[3],android_user(source_file)))

    data_headers = ('Account','Account ID','Label','Unread Count','Total Count','Unseen Count','Android User')
    return data_headers, data_list, '\n'.join(sorted(source_paths))

@artifact_processor
def gmailDownloadRequests(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = set()

    for downloaderDB in _gmail_stores(files_found, 'downloader.db'):
        source_file = Context.get_relative_path(downloaderDB)
        source_paths.add(downloaderDB)

        #Get Gmail download requests
        query = '''
        select
        datetime(request_time_ms/1000,'unixepoch'),
        account_name,
        type,
        caller_id,
        url,
        target_file_path,
        target_file_size,
        priority
        from download_requests
        '''

        db_records = get_sqlite_db_records(downloaderDB, query)

        for record in db_records:
            data_list.append((record[0],record[1],record[2],record[3],record[4],record[5],record[6],record[7],android_user(source_file)))

    data_headers = (('Timestamp Requested','datetime'),'Account Name','Download Type','Caller ID','URL','Target File Path','Target File Size','Priority','Android User')
    return data_headers, data_list, '\n'.join(sorted(source_paths))
