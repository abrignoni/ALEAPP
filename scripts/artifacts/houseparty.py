__artifacts_v2__ = {
    "housepartyMessages": {
        "name": "Houseparty - Direct Messages",
        "description": "Direct messages held in the Houseparty app's Realm store, with the "
                       "time each was sent, the account that sent it, the account it was "
                       "addressed to and the message text.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Read from class_RealmNote in the app's Realm store with the vendored "
                 "realm_parser. Houseparty was a group video chat app; its publisher announced on "
                 "9 September 2021 that it would be pulled from the app stores that day and "
                 "discontinued in October 2021. Reference: Sarah Perez, 'Epic Games to shut down "
                 "Houseparty in October, including the video chat Fortnite Mode feature', "
                 "TechCrunch, "
                 "https://techcrunch.com/2021/09/09/epic-games-to-shut-down-houseparty-in-october-including-the-video-chat-fortnite-mode-feature/ "
                 "Direction is derived by comparing each message's senderId against the id of the "
                 "first row in class_RealmUser, which is the identity the store itself records; "
                 "class_RealmUser held 1 row on the tested extraction. It "
                 "is left empty when there is no account id or the message has no senderId. Sender "
                 "and Recipient show the userName class_RealmPublicUser records for that id. When "
                 "userName is empty the fullName is shown. When the store holds no name for the id, "
                 "the id is shown as stored. Neither the fullName case nor the id case was present on "
                 "the tested extraction. Facemail ID holds the id of the class_RealmFacemail row the note's facemail "
                 "link points to. The mediaId, thumbnail and watched values of that row are not "
                 "reported, and no media file is resolved. This path was not exercised on the "
                 "tested extraction: the link was null on every message and class_RealmFacemail "
                 "held no rows. "
                 "Links are followed as row positions, which is how Realm file format 9, the format of "
                 "the tested store, records them. A store in a later file format was not tested. "
                 "Sent At is the store's sentAt value in UTC, cut to whole seconds. "
                 "On the tested extraction the same row also carried sentAtSeconds, which matched "
                 "Sent At on all 7 rows, and a non-zero sentAtNanos, which is not reported. "
                 "The thread's archived and unread flags are in Houseparty - Conversations. "
                 "Conversation "
                 "names the other account in the exchange when Direction is known; when Direction "
                 "is empty it names the sender and the recipient, or only the one that is stored, "
                 "in account id order, "
                 "because neither is known to be the other party. Direction was filled on all 7 "
                 "rows of the tested extraction, where Conversation held one value; the "
                 "empty-Direction case was not present there. Conversation Key is the Android "
                 "user and the account id behind Conversation, joined by a colon. Where Direction is "
                 "empty it holds the sender and recipient ids, or only the one that is stored. For a "
                 "store in a rollback snapshot the user part also names the snapshot, so its messages are a "
                 "separate conversation from those of the live store. Where the path names no user, the "
                 "store's folder takes its place. The tested extraction had no such store. The "
                 "conversation view groups by the key, so two accounts shown under the same name are two "
                 "conversations. No two accounts had the same name on the tested extraction. "
                 "Is Unread (as stored) holds the "
                 "store's isUnread value unchanged, which was False on all 7 rows of the tested "
                 "extraction; Hidden is isHidden as stored.",
        "paths": ('*/com.herzick.houseparty/files/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "message-circle",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Conversation",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Sent At",
                "senderColumn": "Sender",
            },
        },
        "sample_data": {
            "pixel3_a11": "Android 11 | com.herzick.houseparty vc 49432 | 7 rows",
        },
    },
    "housepartyConversations": {
        "name": "Houseparty - Conversations",
        "description": "Rows of class_RealmConversation in the Houseparty store, with the "
                       "stored sentAt time, the last message text and sender, and the archived "
                       "and unread flags stored on the row.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-06",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Read from class_RealmConversation in the app's Realm store, one row per "
                 "class_RealmConversation row. Last Message At is the row's sentAt in UTC, cut to whole seconds. Last "
                 "Message Sender follows the row's lastMessageSender link, which the store's own "
                 "schema points at class_RealmPublicUser, and shows that row's userName, or its "
                 "fullName when userName is empty, or its id. "
                 "Links are followed as row positions, which is how Realm file format 9, the format of "
                 "the tested store, records them. A store in a later file format was not tested. "
                 "Archived, Has Unread Content and Last "
                 "Message Is Facemail are isArchived, hasUnreadContent and isLatestMessageFacemail "
                 "as stored. What "
                 "sets or clears them is not established. Type is an integer the store does not "
                 "explain and is reported as stored. Conversation ID is the row's id as stored. On "
                 "pixel3_a11 the store held 1 row. Its Conversation ID equalled the Account ID, in the "
                 "Contacts artifact, of the other account on all 7 class_RealmNote rows. Its "
                 "sentAt, to the whole second, and its last message equalled those of the newest "
                 "class_RealmNote row, and Archived, Has Unread Content and Last Message Is "
                 "Facemail were all False.",
        "paths": ('*/com.herzick.houseparty/files/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "message-square",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.herzick.houseparty vc 49432 | 1 row",
        },
    },
    "housepartyRooms": {
        "name": "Houseparty - Video Rooms",
        "description": "Video rooms the app recorded, with the time each was created, whether "
                       "it was locked and the media server session and host the store links "
                       "to it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Read from class_RealmRoom in the app's Realm store, with the session joined "
                 "from class_RealmRoomSession through the row's own realmRoomSession link and the "
                 "server host joined from class_RealmMediaServerEndpoint through the session's "
                 "mediaServerEndpoint link. "
                 "Links are followed as row positions, which is how Realm file format 9, the format of "
                 "the tested store, records them. A store in a later file format was not tested. "
                 "A room row records that the app held a room, not that "
                 "a call took place or who was in it. This artifact reports no participants. The "
                 "invitedUsers list on every room row and the users list on every session row were "
                 "empty on the tested extraction. The Contacts artifact reports the room id a "
                 "presence record carries, which on the tested extraction matched one room for the "
                 "class_RealmUser account. Locked is reported as stored. The "
                 "session's latestTicketString and createdAt, the endpoint's port and processId, and "
                 "the room's color and the session's videoTech and secretVersion are not reported. On "
                 "pixel3_a11 color was a # followed by six hex digits, different on each of the 4 rows, "
                 "and videoTech and secretVersion each held one value on all 4 rows; their meaning is "
                 "not established. Locking User is lockingUserId shown as the userName "
                 "class_RealmPublicUser records for it, or the fullName when userName is empty, or "
                 "the id as stored when the store holds no name for it. On the tested extraction "
                 "isLocked was False and lockingUserId was empty on all 4 rows, so Locking User is "
                 "empty. The "
                 "media server host is joined from the session's own mediaServerEndpoint link "
                 "and is the host the store records for that session, not an address the device "
                 "is shown to have reached.",
        "paths": ('*/com.herzick.houseparty/files/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "video",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.herzick.houseparty vc 49432 | 4 rows",
        },
    },
    "housepartyAccount": {
        "name": "Houseparty - Account",
        "description": "The account record in class_RealmUser of the Houseparty store, with "
                       "the user name, display name, "
                       "email address, telephone number and birthday the account held, and the "
                       "notification and privacy settings stored alongside it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Read from class_RealmUser in the app's Realm store, with the settings joined "
                 "from class_RealmUserSettings through the row's own realmUserSettings link and "
                 "the token dates from class_RealmToken matched on the account id. When more than one "
                 "token row matches, the first is reported; the tested extraction held one. "
                 "Links are followed as row positions, which is how Realm file format 9, the format of "
                 "the tested store, records them. A store in a later file format was not tested. "
                 "What a token "
                 "row represents in the app is not established. These are "
                 "values the account record held in the app; "
                 "they are not verified identifiers. Birthday is reported as the date part of the "
                 "stored UTC value; its time part is dropped on every row. On the tested extraction the "
                 "stored time was midnight UTC. "
                 "Token Created and Token Invalidated come from class_RealmToken; an "
                 "invalidatedAt value of exactly the Unix epoch (1970-01-01 00:00:00 UTC) is "
                 "reported as empty, and any other value is reported as stored. The one token "
                 "row on the tested extraction held the epoch. What the epoch means there is "
                 "not established. The token string itself is "
                 "not reported. Relevance Reason "
                 "and Notification Threshold are reported as stored.",
        "paths": ('*/com.herzick.houseparty/files/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.herzick.houseparty vc 49432 | 1 row",
        },
    },
    "housepartyContacts": {
        "name": "Houseparty - Contacts",
        "description": "Houseparty account records the app held in class_RealmPublicUser, "
                       "with the user name and display "
                       "name each carried, the lastSeen value of its presence record, and the "
                       "relationship and time-together values stored for it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Read from class_RealmPublicUser in the app's Realm store, with presence "
                 "joined from class_RealmUserPresence through the row's own userPresence link "
                 "and the relationship, together-minutes and last-interaction values joined "
                 "from class_RealmRelationshipInfo, class_RealmWithSomeoneData and "
                 "class_RealmLocalWithSomeoneData on the account id. "
                 "Links are followed as row positions, which is how Realm file format 9, the format of "
                 "the tested store, records them. A store in a later file format was not tested. "
                 "The account in "
                 "class_RealmUser "
                 "appears here as well as in the Account artifact, because the store keeps a "
                 "public record for it too. Last Seen and Room Created are the lastSeen and "
                 "roomCreatedAt values of the presence record linked to each account. What writes "
                 "them is not established, so on their own they do not show activity on this "
                 "device. "
                 "Presence Type, Relationship Status and Game Type are reported as stored. "
                 "Together Minutes and Local Minutes are activeWithSomeoneMinutes and localMinutes as "
                 "stored. The unit is taken from the field names. Last Together and Together Minutes come from class_RealmWithSomeoneData. "
                 "class_RealmLocalWithSomeoneData holds its own lastWithSomeoneAt and a "
                 "remoteActiveWithSomeoneMinutes counter, which are not reported and differed from "
                 "those values on the tested extraction. Notifications Enabled and Ghosting are "
                 "reported as stored. class_RealmContact and class_RealmLocalContact are separate "
                 "classes and are not read. Both held no rows on the tested extraction.",
        "paths": ('*/com.herzick.houseparty/files/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "users",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.herzick.houseparty vc 49432 | 2 rows",
        },
    },
    "housepartyInteractions": {
        "name": "Houseparty - Interactions",
        "description": "Rows of class_RealmInteraction in the Houseparty store, with "
                       "the from and to accounts and the stored happenedAt time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Read from class_RealmInteraction in the app's Realm store. From and To show the "
                 "userName class_RealmPublicUser records for that id, or the fullName when userName "
                 "is empty, or the id as stored when the store holds no name for it. Interaction "
                 "Type is an integer the store does not explain and is reported as stored. Its "
                 "meaning is not established, so none is asserted. A row "
                 "records that the app held an interaction, not what was said or done.",
        "paths": ('*/com.herzick.houseparty/files/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.herzick.houseparty vc 49432 | 1 row",
        },
    },
}

import os
from datetime import datetime, timezone

from scripts.artifacts.storagePathViews import store_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.realm_parser import parse_realm_file

# Only a store holding this class is this app's; a file that does not is skipped
# and logged rather than reported under Houseparty's name.
_MARKER_CLASS = 'class_RealmUser'

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _utc(value):
    """A 'YYYY-MM-DD HH:MM:SS UTC' value as an aware datetime, or '' when unusable."""
    text = str(value or '').strip()
    if not text.endswith(' UTC'):
        return ''
    try:
        return datetime.strptime(text[:-4], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
    except ValueError:
        return ''


def _date_only(value):
    """The date part of a UTC-marked value, for a value stored at midnight."""
    stamp = _utc(value)
    return stamp.strftime('%Y-%m-%d') if stamp else ''


def _text(value):
    """A displayable scalar. A list is rendered as its members, not its length."""
    if value is None:
        return ''
    if isinstance(value, bool):
        return value
    if isinstance(value, list):
        return ', '.join(str(item) for item in value)
    return value


def _stores(context):
    """Each Realm store that carries this app's marker class, duplicates removed."""
    found = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        # A `paths` match can be a directory: Realm keeps a default.realm.management
        # directory beside the store, and open() on it would end the whole artifact.
        if os.path.isdir(file_found):
            continue
        try:
            parsed = parse_realm_file(file_found)
        except Exception as error:  # pylint: disable=broad-exception-caught
            logfunc(f'Houseparty: {os.path.basename(file_found)} did not parse: {error}')
            continue
        tables = parsed.get('active') or {}
        if _MARKER_CLASS not in tables:
            logfunc(f'Houseparty: {os.path.basename(file_found)} holds no {_MARKER_CLASS}, skipped')
            continue
        if parsed.get('reason'):
            logfunc(f'Houseparty: {os.path.basename(file_found)}: {parsed["reason"]}')
        found.append((file_found, tables))
    return found


def _rows(tables, class_name):
    """Every row of ``class_name`` as a {column_name: value} dict."""
    table = tables.get(class_name)
    if not table:
        return []
    names = table['column_names']
    columns = table['columns']
    out = []
    for i in range(table['row_count']):
        row = {}
        for j, name in enumerate(names):
            values = columns.get(j)
            row[name] = values[i] if values is not None and i < len(values) else None
        out.append(row)
    return out


def _linked(rows, index):
    """The row a link column points at, or None. Links are positional row indexes."""
    if index is None or isinstance(index, bool):
        return None
    try:
        position = int(index)
    except (TypeError, ValueError):
        return None
    return rows[position] if 0 <= position < len(rows) else None


def _name_map(tables):
    """account id -> the user name class_RealmPublicUser records for it."""
    out = {}
    for row in _rows(tables, 'class_RealmPublicUser'):
        if row.get('id'):
            out[str(row['id'])] = row.get('userName') or row.get('fullName') or ''
    return out


def _who(account_id, names):
    """A user name for an account id, falling back to the id as stored."""
    key = str(account_id or '')
    if not key:
        return ''
    return names.get(key) or key


@artifact_processor
def housepartyMessages(context):
    data_headers = (
        ('Sent At', 'datetime'),
        'Direction',
        'Sender',
        'Conversation',
        'Message',
        'Facemail ID',
        'Recipient',
        'Is Unread (as stored)',
        'Hidden',
        'Message ID',
        'Conversation Key',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context):
        relative = context.get_relative_path(store)
        user = store_user(relative) or os.path.dirname(relative)
        names = _name_map(tables)
        account = _rows(tables, 'class_RealmUser')
        account_id = str(account[0]['id']) if account and account[0].get('id') else ''
        facemails = _rows(tables, 'class_RealmFacemail')
        read_any = False
        for row in _rows(tables, 'class_RealmNote'):
            sender_id = str(row.get('senderId') or '')
            recipient_id = str(row.get('recipientId') or '')
            if account_id and sender_id:
                direction = 'Outgoing' if sender_id == account_id else 'Incoming'
            else:
                direction = ''
            # The other party names the conversation; on an outgoing message that
            # is the recipient, on an incoming one it is the sender. With no
            # account id neither is known to be the other party, so both are
            # named, in id order, and one exchange stays one conversation.
            if direction:
                parties = [recipient_id if direction == 'Outgoing' else sender_id]
            else:
                parties = [party for party in sorted({sender_id, recipient_id}) if party]
            conversation = ' / '.join(_who(party, names) for party in parties)
            media = _linked(facemails, row.get('facemail'))
            data_list.append((
                _utc(row.get('sentAt')),
                direction,
                _who(sender_id, names),
                conversation,
                _text(row.get('content')),
                _text(media.get('id')) if media else '',
                _who(recipient_id, names),
                _text(row.get('isUnread')),
                _text(row.get('isHidden')),
                _text(row.get('id')),
                f"{user}:{' / '.join(parties)}",
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def housepartyConversations(context):
    data_headers = (
        ('Last Message At', 'datetime'),
        'Conversation ID',
        'Last Message Sender',
        'Last Message',
        'Archived',
        'Has Unread Content',
        'Last Message Is Facemail',
        'Type (as stored)',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context):
        public_users = _rows(tables, 'class_RealmPublicUser')
        read_any = False
        for row in _rows(tables, 'class_RealmConversation'):
            # lastMessageSender is a link into class_RealmPublicUser (store schema).
            sender = _linked(public_users, row.get('lastMessageSender'))
            if sender:
                sender_name = _text(sender.get('userName') or sender.get('fullName') or sender.get('id'))
            else:
                sender_name = ''
            data_list.append((
                _utc(row.get('sentAt')),
                _text(row.get('id')),
                sender_name,
                _text(row.get('lastMessageContent')),
                _text(row.get('isArchived')),
                _text(row.get('hasUnreadContent')),
                _text(row.get('isLatestMessageFacemail')),
                _text(row.get('type')),
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def housepartyRooms(context):
    data_headers = (
        ('Created At', 'datetime'),
        'Room ID',
        'Locked',
        'Locking User',
        'Media Server',
        'Session ID',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context):
        names = _name_map(tables)
        sessions = _rows(tables, 'class_RealmRoomSession')
        endpoints = _rows(tables, 'class_RealmMediaServerEndpoint')
        read_any = False
        for row in _rows(tables, 'class_RealmRoom'):
            session = _linked(sessions, row.get('realmRoomSession'))
            endpoint = _linked(endpoints, session.get('mediaServerEndpoint')) if session else None
            # class_RealmMediaServerEndpoint names its columns processId, host, port.
            host = _text(endpoint.get('host')) if endpoint else ''
            data_list.append((
                _utc(row.get('createdAt')),
                _text(row.get('id')),
                _text(row.get('isLocked')),
                _who(row.get('lockingUserId'), names),
                host,
                _text(session.get('id')) if session else '',
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def housepartyAccount(context):
    data_headers = (
        ('Created At', 'datetime'),
        ('Updated At', 'datetime'),
        ('Token Created', 'datetime'),
        ('Token Invalidated', 'datetime'),
        ('Birthday', 'date'),
        'Username',
        'Display Name',
        'Email',
        'Phone',
        'Account ID',
        'Private Mode',
        'Auto Ghost',
        'Auto Mute',
        'Mute Notifications',
        'Auto Sneak In',
        'Notification Threshold (as stored)',
        'Relevance Reason (as stored)',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context):
        settings_rows = _rows(tables, 'class_RealmUserSettings')
        tokens = _rows(tables, 'class_RealmToken')
        read_any = False
        for row in _rows(tables, 'class_RealmUser'):
            settings = _linked(settings_rows, row.get('realmUserSettings')) or {}
            account_id = str(row.get('id') or '')
            token = next((t for t in tokens if str(t.get('userId') or '') == account_id), {})
            invalidated = _utc(token.get('invalidatedAt'))
            # A value of exactly the Unix epoch is reported as empty; any other
            # value, including a later one in 1970, is reported as stored.
            if invalidated and invalidated == _EPOCH:
                invalidated = ''
            data_list.append((
                _utc(row.get('createdAt')),
                _utc(row.get('updatedAt')),
                _utc(token.get('createdAt')),
                invalidated,
                _date_only(row.get('birthday')),
                _text(row.get('username')),
                _text(row.get('name')),
                _text(row.get('email')),
                _text(row.get('phone')),
                account_id,
                _text(settings.get('privateMode')),
                _text(settings.get('autoGhost')),
                _text(settings.get('autoMute')),
                _text(settings.get('muteNotifications')),
                _text(settings.get('autoSneakIn')),
                _text(settings.get('notificationThreshold')),
                _text(row.get('relevanceReason')),
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def housepartyContacts(context):
    data_headers = (
        ('Last Seen', 'datetime'),
        ('Created At', 'datetime'),
        ('Latest Interaction', 'datetime'),
        ('Last Together', 'datetime'),
        ('Room Created', 'datetime'),
        'Username',
        'Display Name',
        'Account ID',
        'Presence Type (as stored)',
        'On Phone',
        'Room ID',
        'Relationship Status (as stored)',
        'Notifications Enabled',
        'Ghosting',
        'Together Minutes',
        'Local Minutes',
        'Game Type (as stored)',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context):
        presences = _rows(tables, 'class_RealmUserPresence')
        relationships = {str(r.get('userId') or ''): r
                         for r in _rows(tables, 'class_RealmRelationshipInfo')}
        together = {str(r.get('userId') or ''): r
                    for r in _rows(tables, 'class_RealmWithSomeoneData')}
        local = {str(r.get('userId') or ''): r
                 for r in _rows(tables, 'class_RealmLocalWithSomeoneData')}
        read_any = False
        for row in _rows(tables, 'class_RealmPublicUser'):
            account_id = str(row.get('id') or '')
            presence = _linked(presences, row.get('userPresence')) or {}
            relationship = relationships.get(account_id, {})
            with_someone = together.get(account_id, {})
            local_someone = local.get(account_id, {})
            data_list.append((
                _utc(presence.get('lastSeen')),
                _utc(row.get('createdAt')),
                _utc(relationship.get('latestInteractionAt')),
                _utc(with_someone.get('lastWithSomeoneAt')),
                _utc(presence.get('roomCreatedAt')),
                _text(row.get('userName')),
                _text(row.get('fullName')),
                account_id,
                _text(presence.get('type')),
                _text(presence.get('isOnPhone')),
                _text(presence.get('roomId')),
                _text(relationship.get('statusValue')),
                _text(relationship.get('notificationsEnabled')),
                _text(relationship.get('isGhosting')),
                _text(with_someone.get('activeWithSomeoneMinutes')),
                _text(local_someone.get('localMinutes')),
                _text(presence.get('gameTypeInt')),
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def housepartyInteractions(context):
    data_headers = (
        ('Happened At', 'datetime'),
        'From',
        'To',
        'Interaction Type (as stored)',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context):
        names = _name_map(tables)
        read_any = False
        for row in _rows(tables, 'class_RealmInteraction'):
            data_list.append((
                _utc(row.get('happenedAt')),
                _who(row.get('fromUserId'), names),
                _who(row.get('toUserId'), names),
                _text(row.get('interactionType')),
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)
