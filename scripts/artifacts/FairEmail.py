__artifacts_v2__ = {


    "get_fair_mail_accounts": {
        "name": "FairEmail - Accounts",
        "description": "FairEmail Accounts",
        "author": "Marco Neumann {kalinko@be-binary.de}, @AlexisBrignoni, Codex",
        "creation_date": "2025-03-08",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Email",
        "notes": "The times are Unix milliseconds read as UTC. The app sets last_connected from "
                 "Java Date milliseconds after a successful connection and sets created the same "
                 "way when the account is saved (Reference: M66B, FairEmail, "
                 "https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/ServiceSynchronize.java#L2602, "
                 "https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/FragmentAccount.java#L1168 "
                 "and #L1404). A NULL or 0 time is blank. Server Host (as stored) and Server Port "
                 "(as stored) hold account.host and account.port. The stored fields do not "
                 "establish a protocol or successful connection. The query does not limit rows to "
                 "IMAP accounts. No sample_data is recorded for this artifact. Every fairemail "
                 "database found is read, one per Android user and per storage copy that reads "
                 "differently; a database that cannot be read in full is logged and the others are "
                 "still read.",
        "paths": ('*/eu.faircode.email/databases/fairemail*'),
        "output_types": ["standard"],
        "multiline_columns": ["Signature"],
        "artifact_icon": "inbox"
    },
    "get_fair_mail_contacts": {
        "name": "FairEmail - Contacts",
        "description": "FairEmail Contacts",
        "author": "Marco Neumann {kalinko@be-binary.de}",
        "creation_date": "2025-03-08",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Email",
        "notes": "First Contacted and Last Contacted are Unix milliseconds read as UTC. For a "
                 "contact taken from a message the app sets them from that message's received "
                 "field (Reference: M66B, FairEmail, "
                 "https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/EntityContact.java#L170 "
                 "and lines 218 to 232). For a contact that was added, imported or downloaded the "
                 "app sets them to the time of that action "
                 "(https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/FragmentContacts.java#L806-L807, "
                 "https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/MicrosoftGraph.java#L174-L175). "
                 "A row does not show which. A NULL or 0 time is blank. Every fairemail database "
                 "found is read, one per Android user and per storage copy that reads differently; "
                 "a database that cannot be read in full is logged and the others are still read.",
        "paths": ('*/eu.faircode.email/databases/fairemail*'),
        "output_types": ["standard"],
        "artifact_icon": "users"
    }
    ,
    "get_fair_mail_messages": {
        "name": "FairEmail - Messages",
        "description": "FairEmail Messages",
        "author": "Marco Neumann {kalinko@be-binary.de}",
        "creation_date": "2025-11-16",
        "last_update_date": "2026-12-22",
        "requirements": "os",
        "category": "Email",
        "notes": ("The times are Unix milliseconds read as UTC. The app fills sent and received "
                  "from Java Date getTime() and stored from new Date().getTime() (Reference: M66B, "
                  "FairEmail, "
                  "https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/MessageHelper.java#L3430-L3437, "
                  "#L3154-L3161 and "
                  "https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/EntityMessage.java#L215). "
                  "Date Received is the message.received field. The app can fill it with the sent "
                  "date or with the time in a Received header "
                  "(https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/Core.java#L4766-L4788), "
                  "so it is not always the time this device received the message. A NULL or 0 time "
                  "is blank. The Sender, Recipient, CC and BCC columns list every entry of the "
                  "message's from, to, cc and bcc fields in stored order, separated by '; '. A "
                  "name column keeps an empty place for an entry that stores no name, so the nth "
                  "name belongs to the nth address. Return Path shows the first entry of the "
                  "return_path field only. An attachment file is linked when the part of its name "
                  "before the first dot equals an attachment id stored for the message; the app "
                  "names these files '<id>' or '<id>.<name>' (Reference: M66B, FairEmail, "
                  "https://github.com/M66B/FairEmail/blob/e54d23edf04068814c387b93e1d4dab8f6f6d2cc/app/src/main/java/eu/faircode/email/EntityAttachment.java#L206-L213). "
                  "No registered corpus holds this app's data, so the address listing and the "
                  "attachment matching were exercised on a constructed database built from the "
                  "app's published schema version 301, not on a device image. No sample_data is "
                  "recorded for this artifact. Every fairemail database found is read, one per "
                  "Android user and per storage copy that reads differently; a database that "
                  "cannot be read in full is logged and the others are still read. Attachment and "
                  "message files are matched only within the app folder of the database that names "
                  "them. Files beside the database are used first. A file missing there is taken "
                  "from another storage copy of the folder or, for a database in a rollback "
                  "snapshot, from the live app folder."),
        "paths": ('*/eu.faircode.email/databases/fairemail*', '*/eu.faircode.email/files/attachments/*', '*/eu.faircode.email/files/messages/*'),
        "output_types": ["standard"],
        "artifact_icon": "mail"
    }
}

# FairCode FairEmail App (eu.faircode.email)
# Author:  Marco Neumann (kalinko@be-binary.de)
#
# Tested with the following versions:
# 2024-04-20: Android 14, App: 1.2178

# Requirements: os
import json
import os
import sqlite3

from scripts.artifacts.storagePathViews import (android_user, app_folders, unique_files, union_view_rows,
                                               without_snapshot_repeats)
from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc, get_sqlite_db_records, logfunc

_PACKAGE = 'eu.faircode.email'


def _address_parts(stored):
    # message.from, to, cc and bcc each hold a JSON array of objects with an
    # "address" key and an optional "personal" key. Every entry is returned, in
    # stored order, joined with '; '. An entry without a personal name keeps an
    # empty place so the two lists stay in step.
    if stored is None:
        return None, None
    try:
        entries = json.loads(stored)
    except (TypeError, ValueError):
        return stored, None
    if not isinstance(entries, list):
        return stored, None
    addresses = []
    names = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        addresses.append(str(entry.get('address') or ''))
        names.append(str(entry.get('personal') or ''))
    if not addresses:
        return None, None
    return ('; '.join(addresses) if any(addresses) else None,
            '; '.join(names) if any(names) else None)


def _databases(context):
    """[(path, Android user)] of every fairemail database, one per user and storage copy that reads differently."""
    return [(path, android_user(context.get_relative_path(path)))
            for path in unique_files(context, keep_differing_views=True)
            if os.path.basename(path) == 'fairemail' and os.path.isfile(path)]


def _records(path, query):
    """The rows of one database. A database that cannot be read is logged and gives the rows read so far."""
    rows = []
    try:
        for row in get_sqlite_db_records(path, query):
            rows.append(row)
    except sqlite3.DatabaseError as error:
        logfunc(f'FairEmail: {path} could not be read in full, {len(rows)} rows kept: {error}')
    return rows


def _rows_once(context, file_rows, user_index=-1):
    """The rows of every copy, with the ones the copies share reported once.

    A rollback copy names no Android user, so the user, at user_index, is filled in after
    its rows are compared with those of the live file.
    """
    tagged = []
    for path, rows in file_rows:
        source = str(context.get_relative_path(path))
        compared = []
        for row in rows:
            row = list(row)
            row[user_index] = ''
            compared.append((source, *row))
        tagged.append((path, compared))
    data_list = []
    for source, *row in without_snapshot_repeats(union_view_rows(context, tagged, ignore=(0,)), source_index=0):
        row[user_index] = android_user(source)
        data_list.append(tuple(row))
    return data_list


def _data_folder(path):
    """The staged app data folder of <folder>/databases/fairemail."""
    return ('own', os.path.dirname(os.path.dirname(str(path))))


def _message_files(context):
    """The attachment files and the message files, each as {(folder, id): [paths]}.

    A file is named by an id its own database gave it. It is listed under the data folder it
    sits in, and under the app folder (Android user) its storage copies share. A copy that
    reads the same as another is left out, so records that share it get one and the same file.
    """
    preferred = set(unique_files(context))
    attachments = {}
    messages = {}
    for file_found in unique_files(context, keep_differing_views=True):
        parent = os.path.dirname(file_found)
        directory = parent.replace('\\', '/')
        if directory.endswith(f'/{_PACKAGE}/files/attachments'):
            index = attachments
        elif directory.endswith(f'/{_PACKAGE}/files/messages'):
            index = messages
        else:
            continue
        if not os.path.isfile(file_found):
            continue
        # FairEmail names an attachment file "<id>" or "<id>.<name>".
        file_id = os.path.basename(file_found).split('.', 1)[0]
        folders = [('own', os.path.dirname(os.path.dirname(parent)))]
        if file_found in preferred:
            folders.append(app_folders(context.get_relative_path(file_found), _PACKAGE)[0])
        for folder in folders:
            index.setdefault((folder, file_id), []).append(file_found)
    return attachments, messages


def _files_of(index, folders, file_id):
    """The files of an id from the first of the folders that holds any."""
    return next((index[(folder, file_id)] for folder in folders if (folder, file_id) in index), [])


def _ms_to_utc(value):
    """FairEmail stores these times as Java Date milliseconds; NULL or 0 (unset) gives None."""
    if not value:
        return None
    return convert_unix_ts_to_utc(value / 1000)


@artifact_processor
def get_fair_mail_accounts(context):
    databases = _databases(context)
    query = ('''
        SELECT
        identity.account, identity.name, identity.email, identity.display, identity.signature, account.host, account.port, account.user, account.password, account.name, account.created, account.last_connected
        FROM account
        INNER JOIN identity
        ON account.id = identity.account
    ''')

    file_rows = []
    for path, user in databases:
        rows = []
        for (account_id, name, email, display_name, signature, server, port, username, password, account_name,
             created, last_connected) in _records(path, query):
            rows.append((_ms_to_utc(created), _ms_to_utc(last_connected), account_id, name, email, display_name,
                         signature, server, port, username, password, account_name, user))
        file_rows.append((path, rows))
    data_list = _rows_once(context, file_rows)

    data_headers = (('Creation Date', 'datetime'), ('Last Connected Date', 'datetime'), 'Account ID', 'Name', 'E-Mail Address', 'Display Name', 'Signature', 'Server Host (as stored)', 'Server Port (as stored)', 'Username', 'Password', 'Account Name', 'Android User')

    return data_headers, data_list, '\n'.join(path for path, _user in databases)

@artifact_processor
def get_fair_mail_contacts(context):
    databases = _databases(context)
    query = ('''
        SELECT
        contact.id, contact.name, contact.email, contact.times_contacted, contact.first_contacted, contact.last_contacted, account.name, account.user
        FROM account
        INNER JOIN contact
        ON account.id = contact.account
    ''')

    file_rows = []
    for path, user in databases:
        rows = []
        for (contact_id, name, email, times_contacted, first_contacted, last_contacted, account_name,
             username) in _records(path, query):
            rows.append((_ms_to_utc(first_contacted), _ms_to_utc(last_contacted), contact_id, name, email,
                         times_contacted, account_name, username, user))
        file_rows.append((path, rows))
    data_list = _rows_once(context, file_rows)

    data_headers = (('First Contacted', 'datetime'), ('Last Contacted', 'datetime'), 'Contact ID', 'Contact Display Name', 'E-Mail Address', 'Times Contacted', 'Used Account Name', 'Used Account Username', 'Android User')

    return data_headers, data_list, '\n'.join(path for path, _user in databases)

@artifact_processor
def get_fair_mail_messages(context):
    databases = _databases(context)
    attachments, messages = _message_files(context)

    query = ('''
        SELECT m.id [Message ID],
        account.user [Account],
        folder.name [Folder],
        m."from" [From],
        m."to" [To],
        m."cc" [CC],
        m."bcc" [BCC],
        json_extract(return_path, '$[0].address') [Return Path],
        subject [Subject],
        sent [Timestamp Sent],
        received [Timestamp Received],
        stored [Timestamp Stored],
        seen [Read?],
        attachments [# of Attachements],
        infrastructure [Backend Infrastructure],
        (SELECT GROUP_CONCAT(attachment.id, ',') FROM attachment
         WHERE attachment.message = m.id) [Attachment IDs],
        m.preview
        FROM message m
        INNER JOIN account
        ON account.id = m.account
        INNER JOIN folder
        ON folder.id = m.folder
    ''')

    file_rows = []
    for path, user in databases:
        folders = [_data_folder(path), *app_folders(context.get_relative_path(path), _PACKAGE)]
        rows = []
        for row in _records(path, query):
            content = ''
            message_id = row[0]
            account = row[1]
            folder = row[2]
            address_from, name_from = _address_parts(row[3])
            address_to, name_to = _address_parts(row[4])
            address_cc, name_cc = _address_parts(row[5])
            address_bcc, name_bcc = _address_parts(row[6])
            return_path = row[7]
            subject = row[8]
            preview = row[16]
            sent = _ms_to_utc(row[9])
            received = _ms_to_utc(row[10])
            stored = _ms_to_utc(row[11])
            seen = row[12]
            # check if the mail has attachments, if yes - add them
            # Also inline Attachemts are linked
            attachment = ''
            if row[15] is not None:
                # Require an actual file so a matched directory is never passed to
                # check_in_media (which returns None for a directory), and only append a
                # truthy ref so no None lands in the media list -- a None serialized to
                # null in the json.dumps'd media cell crashes the LAVA viewer on hover.
                # FairEmail names an attachment file "<id>" or "<id>.<name>", so the
                # file is matched on the whole id before the first dot.
                attachment_refs = []
                for att_id in row[15].split(','):
                    for att_path in _files_of(attachments, folders, att_id):
                        ref = check_in_media(att_path, os.path.basename(att_path))
                        if ref:
                            attachment_refs.append(ref)
                if len(attachment_refs) == 1:
                    attachment = attachment_refs[0]
                elif attachment_refs:
                    attachment = attachment_refs
            infrastructure = row[14]
            for message_path in _files_of(messages, folders, str(message_id)):
                content = check_in_media(message_path, os.path.basename(message_path)) or content

            rows.append((received, sent, stored, account, folder, address_from, name_from, address_to, name_to, address_cc, name_cc, address_bcc, name_bcc, return_path, subject, preview, content, seen, attachment, infrastructure, user))
        file_rows.append((path, rows))
    data_list = _rows_once(context, file_rows)

    data_headers = (('Date Received', 'datetime'), ('Date Sent', 'datetime'), ('Date Stored', 'datetime'), 'Mail Account', 'Folder', 'Sender Address', 'Sender Name', 'Recipient Address', 'Recipient Name', 'CC Address', 'CC Name', 'BCC Address', 'BCC Name', 'Return Path', 'Subject', 'Preview', ('Content', 'media'), 'Seen', ('Attachments', 'media'), 'Infrastructure', 'Android User')

    return data_headers, data_list, '\n'.join(path for path, _user in databases)
