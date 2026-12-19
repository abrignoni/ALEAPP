"""Builds synthetic PhonePe (com.phonepe.app) app data for the artifacts that decode a store:
PhonePe Transaction History Cache, Notifications and App Events.

Every value is invented. The files are written here by encoders that share no code with
scripts/artifacts/phonepe.py, so a case cut from this data checks the parser's decoding against an
independent encoding, not against itself: the queue files are laid out from Square Tape's documented
QueueFile format, the DataStore file from the protobuf wire format, and the message
payloads as base64 of JSON. The table and key names are the ones the parser reads. What an installed
app writes was observed on one device and is described in the artifacts' notes; this data says
nothing about it.

Cases the device data did not exercise are built on purpose: a queue whose ring wraps inside an
element's data and inside an element's length, a queue element that is not JSON, a queue whose header
counts more elements than it holds, a file that is not a queue, a payload that is not base64, a message whose topic has no topic row, and sync instructions
that PhonePe Notifications must not report.

    python admin/test/scripts/phonepe_stores_fixture.py <output.zip | output folder>

A folder must be empty or not exist yet. The zip is the input for make_test_data.py:

    python admin/test/scripts/make_test_data.py phonepe --case 2 --input <output.zip>
"""
import base64
import json
import pathlib
import sqlite3
import struct
import sys
import tempfile
import zipfile

ROOT = 'Dump/data/data/com.phonepe.app'
USER = 'USYNTH000001'
MEMBER_TIME = (2026, 12, 14, 0, 0, 0)


# ---- protobuf wire format ---------------------------------------------------------------------------

def varint(number):
    out = bytearray()
    while True:
        byte = number & 0x7F
        number >>= 7
        out.append(byte | (0x80 if number else 0))
        if not number:
            return bytes(out)


def delimited(field, payload):
    return varint(field << 3 | 2) + varint(len(payload)) + payload


def integer(field, number):
    return varint(field << 3) + varint(number)


def preference(key, value):
    """One DataStore preferences entry: preferences(1){ key(1), value(2){ boolean(1) | integer(3) | string(5) } }."""
    if isinstance(value, bool):
        body = integer(1, int(value))
    elif isinstance(value, int):
        body = integer(3, value)
    else:
        body = delimited(5, value.encode('utf-8'))
    return delimited(1, delimited(1, key.encode('utf-8')) + delimited(2, body))


# ---- Square Tape QueueFile --------------------------------------------------------------------------

def queue_file(elements, length=4096, versioned=True, first=None, declared=None):
    """A queue file of ``length`` bytes holding ``elements``, the first one written at ``first``.

    With ``declared`` the header counts that many elements; the one after ``elements`` then has only
    its length written, the file length, as a file imaged in the middle of a write could hold.

    Versioned header (32 bytes): 0x80000001, file length (8), element count (4), first and last element
    positions (8 each). Legacy header (16 bytes): file length, element count, first and last position (4
    each). Each element is its length (4 bytes) and its data, written into a ring: the byte after the
    last one of the file is the first one after the header.
    """
    header = 32 if versioned else 16
    if sum(4 + len(element) for element in elements) > length - header:
        raise ValueError('the elements do not fit the data area')
    data = bytearray(length)
    position = start = header if first is None else first
    last = 0
    written = [struct.pack('>i', len(element)) + element for element in elements]
    if declared is not None:
        written.append(struct.pack('>i', length))
    for item in written:
        last = position
        for byte in item:
            data[position] = byte
            position += 1
            if position == length:
                position = header
    if not elements:
        start = 0
    count = len(elements) if declared is None else declared
    if versioned:
        struct.pack_into('>IqIqq', data, 0, 0x80000001, length, count, start, last)
    else:
        struct.pack_into('>iiii', data, 0, length, count, start, last)
    return bytes(data)


def event(app, category, event_type, device_time, time=None, **event_data):
    data = {'device_time': device_time, 'adjusted_device_time': device_time + 500, 'userId': USER}
    data.update(event_data)
    return {'eventId': device_time, 'app': app, 'eventSchemaVersion': 'v2',
            'time': device_time + 501 if time is None else time, 'id': f'event-{device_time}',
            'category': category, 'eventType': event_type, 'groupingKey': f'group-{device_time}',
            'eventData': data}


def wrapped(item):
    return {'type': 'Event', 'value': item}


def as_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


# ---- BullhornDatabase -------------------------------------------------------------------------------

def envelope(topic, payload, created, message_id):
    """A messageDataStore data value: the message with its payload as base64 of JSON."""
    text = payload if isinstance(payload, str) else base64.b64encode(as_bytes(payload)).decode()
    return json.dumps({
        'message': {'id': message_id, 'serverId': f'server-{message_id}', 'topicId': topic, 'payload': text,
                    'created': created, 'updated': created + 20},
        'alterMessageId': False, 'serverOperationId': f'operation-{message_id}', 'date': created + 19,
        'operation': 'CREATE'})


def notification(message_id, sent, intent, placements=(), sync=(), addressed=USER):
    payload = {
        'messageId': message_id, 'groupingKey': message_id, 'source': {'type': 'PHONEPE'},
        'data': {
            'placements': [
                {'scope': scope, 'expiresAt': sent + 3600000, 'template': {
                    'templateId': 'TITLE_MESSAGE', 'templateParams': {'value': dict(
                        {'title': title}, **({'message': message} if message is not None else {}))}}}
                for scope, title, message in placements],
            'campaignId': f'CM-{message_id}', 'syncSections': list(sync), 'communicationIntent': intent},
        'sentAt': sent, 'expiresAt': sent + 3600000, 'version': 2}
    if addressed:
        payload['authorisedFor'] = addressed
    return payload


def instruction(instruction_id, system, operation, key, metadata=None):
    payload = {'id': instruction_id, 'system': system, 'operation': operation, 'key': key}
    if metadata is not None:
        payload['metadata'] = metadata
    return payload


def bullhorn(path):
    user_notices = f'CONSUMER_{USER}@zencast'
    user_instructions = f'CONSUMER_{USER}@instructions'
    topics = [  # (topicId, subSystemType, messageStorageType)
        (user_notices, 'ZENCAST', 'MAILBOX'), ('CONSUMER_synthetic_broadcast@zencast', 'ZENCAST', 'GLOBAL'),
        (user_instructions, 'APP_INSTRUCTION', 'MAILBOX'), ('CONSUMER_global@instructions', 'APP_INSTRUCTION', 'GLOBAL'),
        ('GPsynthetic0001', 'P2P', 'MAILBOX'),
    ]
    base = 1765000000000  # 2025-12-06 05:46:40 UTC
    rows = [
        envelope(user_notices, notification(
            'N-1', base, 'TRANSACTIONAL', [('DRAWER', 'Money Received', 'Synthetic Payer sent you Rs.10')],
            [{'type': 'all', 'params': {'p': 'TSYNTH0001', 'metaId': USER, 'ts': str(base)}}]), base + 400, 'm1'),
        envelope(user_notices, notification(
            'N-2', base + 60000, 'INFORMATIONAL',
            [('INBOX', 'Synthetic inbox text', None), ('DRAWER', 'Synthetic drawer title', 'Synthetic drawer text'),
             ('BUBBLE', 'Synthetic inbox text', None)]), base + 60400, 'm2'),
        envelope(user_notices, notification('N-3', base + 120000, 'TRANSACTIONAL', [], [{'type': 'reminder'}]),
                 base + 120400, 'm3'),
        envelope(user_notices, notification(
            'N-4', base + 180000, 'PROMOTIONAL', [('DRAWER', 'Synthétique ₹ offer', '<b>Markup</b> kept as stored')]),
            base + 180400, 'm4'),
        # A topic stored as GLOBAL: left out and counted.
        envelope('CONSUMER_synthetic_broadcast@zencast', notification(
            'N-5', base + 240000, 'PROMOTIONAL', [('DRAWER', 'Broadcast', 'To every subscriber')], addressed=None),
            base + 240400, 'm5'),
        # A topic with no topic row: kept.
        envelope('CONSUMER_unlisted@zencast', notification(
            'N-6', base + 300000, 'INFORMATIONAL', [('INBOX', 'Topic without a topic row', None)]),
            base + 300400, 'm6'),
        envelope(user_instructions, instruction(
            'I-1', 'P2P', 'SYNC', 'message_sync', {'createdAt': base + 1000, 'topicId': 'GPsynthetic0001'}),
            base + 1000, 'm7'),
        envelope(user_instructions, instruction(
            'I-2', 'PAYMENTS', 'SYNC', 'cached_upi_number_vpa',
            {'cachedUpiNumberVpa': 'synthetic@upi', 'mapperResolutionTime': base + 2000}), base + 2000, 'm8'),
        envelope(user_instructions, instruction('I-3', 'CORE', 'SYNC', 'topic_sync'), base + 3000, 'm9'),
        envelope(user_instructions, instruction('I-4', 'SMARAN', 'DELETE', 'smaran_entity_deleted', {}),
                 base + 4000, 'm10'),
        envelope('CONSUMER_global@instructions', instruction('I-5', 'CATALOGUE', 'SYNC', 'get_billers'),
                 base + 5000, 'm11'),
        # A chat message and a subscription notice: neither artifact reports them.
        envelope('GPsynthetic0001', {
            'source': {'sourceType': 'GROUP_MEMBER', 'groupMemberId': 'member-1'}, 'messageId': 'C-1',
            'threadId': 'GPsynthetic0001', 'content': {'contentType': 'TEXT_MESSAGE', 'message': 'synthetic'}},
            base + 6000, 'm12'),
        envelope('core-topic', {'topicDetails': [{'id': 'GPsynthetic0001'}], 'type': 'TOPIC_SUBSCRIBED'},
                 base + 7000, 'm13'),
        # A payload that is not base64 of JSON, and a data value that is not JSON.
        envelope(user_notices, 'not base64 !!', base + 8000, 'm14'),
        'not json',
    ]
    connection = sqlite3.connect(path)
    connection.execute(
        'CREATE TABLE `topic` (`topicId` TEXT NOT NULL, `subSystemType` TEXT NOT NULL, `messageStorageType` TEXT, '
        '`topicCreatedTimeStamp` INTEGER NOT NULL, `topicUpdateTimeStamp` INTEGER NOT NULL, PRIMARY KEY(`topicId`))')
    connection.execute('CREATE TABLE `messageDataStore` (`messageId` TEXT NOT NULL, `data` TEXT, PRIMARY KEY(`messageId`))')
    connection.executemany('INSERT INTO topic VALUES (?, ?, ?, 1700000000000, 1700000000000)', topics)
    connection.executemany('INSERT INTO messageDataStore VALUES (?, ?)',
                           [(f'row-{number}', data) for number, data in enumerate(rows, 1)])
    connection.commit()
    connection.close()


# ---- the tree ---------------------------------------------------------------------------------------

def transaction_list():
    tstore = {
        'amount': 12300, 'globalPaymentId': 'GSYNTH0001',
        'to': [{'name': 'Synthetic Payee', 'fullVpa': 'payee@upi', 'phone': '9000000001', 'type': 'VPA', 'amount': 12300}],
        'context': {'message': 'synthetic note', 'transferMode': 'PEER_TO_PEER'}, 'responseCode': 'SUCCESS'}
    received = {
        'amount': 4500, 'from': [{'name': 'Synthetic Payer', 'vpa': 'payer@upi', 'type': 'VPA'}],
        'context': {'transferMode': 'PEER_TO_PEER'}}
    instruments = [{'type': 'ACCOUNT', 'amount': 12300, 'accountNumber': 'XXXXXXXX01', 'vpa': 'owner@upi',
                    'utr': '000000000001', 'accountId': 'A1'}]
    return {'txnList': [
        {'transactionId': 'TSYNTH0001', 'type': 'SENT_PAYMENT', 'transactionIdType': 'TSYNTH0001_SENT_PAYMENT',
         'tstoreData': json.dumps(tstore), 'state': 'COMPLETED', 'unitId': 'TSYNTH0001', 'userTxnMeta': '{}',
         'paymentReference': 'PSYNTH0001', 'instruments': json.dumps(instruments),
         'timestampCreated': 1765000000000, 'timestampUpdated': 1765000005000, 'showOnHistory': True,
         'contactData': '+919000000001', 'name': 'Synthetic Payee', 'cbsName': 'SYNTHETIC PAYEE NAME',
         'contactDisplayName': 'Payee In Phonebook', 'connectionId': 'connection-1'},
        {'transactionId': 'TSYNTH0002', 'type': 'RECEIVED_PAYMENT', 'transactionIdType': 'TSYNTH0002_RECEIVED_PAYMENT',
         'tstoreData': json.dumps(received), 'state': 'COMPLETED', 'unitId': 'TSYNTH0002', 'userTxnMeta': '{}',
         'paymentReference': 'PSYNTH0002', 'instruments': '[]', 'timestampCreated': 1765000100000,
         'timestampUpdated': 1765000100500, 'showOnHistory': False},
    ]}


def tree():
    """{path under the app data folder: bytes} of every file of the fixture."""
    base = 1765100000000  # 2025-12-07 09:33:20 UTC
    files = {}

    # Queue files. Legacy header, events under the {'type': 'Event'} wrapper.
    files['cache/phonepe_event_cache'] = queue_file([
        as_bytes(wrapped(event('synthetic_app', 'LOAD', 'HEALTH_EVENT', base, appState='BACKGROUND',
                               selectedTabOnHome='None', currentNetwork='WIFI', mobileDataType='unknown'))),
        b'not json',
        as_bytes(wrapped(event('synthetic_app', 'General', 'ACTIVITY_VISITED', base + 1000, appState='FOREGROUND',
                               selectedTabOnHome='HOME', currentNetwork='MOBILE_DATA', mobileDataType='4G'))),
    ], versioned=False)
    # An event naming the SMS it was logged for, with fields Event Details lists and fields it leaves out.
    files['cache/phonepe_event_cache_batch'] = queue_file([as_bytes(wrapped(event(
        'synthetic_app', 'NEXUS_EDGE', 'NEXUS_EDGE_BILL_DETECTED', base + 1500, appState='BACKGROUND',
        currentNetwork='MOBILE_DATA', smsId='4242', sender='XY-SYNTHB-S', timeReceived='1765099990000',
        providerId='SYNTHPROVIDER', categoryId='MR', contactId='9000000009', templateId='T-1',
        overdueBill=False, error_code=None, nested={'a': 1}, deviceId='synthetic-device', userId=USER)))],
        versioned=False)
    # A batch wrapper, and events whose time is 0.
    files['cache/Login_SDK_pp_event_cache_batch'] = queue_file([as_bytes({
        'type': 'SizeTimeBatch', 'value': {'maxBatchSize': 25, 'dataCollection': {'dataCollection': [
            wrapped(event('loginSDK', 'Session', 'TOKEN_REFRESH_API_INIT', base + 2000, time=0, isForeground=True)),
            wrapped(event('loginSDK', 'Session', 'TOKEN_REFRESH_SUCCESS', base + 3000, time=0, isForeground=False)),
        ]}}})], versioned=False)
    # Not a queue: the first four bytes are not a file length.
    files['cache/Login_SDK_pp_event_cache'] = b'This file is text and not a queue file. ' * 4
    # Versioned header, bare events, and a ring that wraps. In the first file the first element starts
    # 60 bytes before the end of the file, so its data continues after the header. In the second the
    # first element ends 2 bytes before the end, so the next element's 4 byte length is split 2 + 2.
    ring = as_bytes({'eventType': 'RING_DATA_WRAPS', 'eventData': {
        'adjusted_device_time': base + 4000, 'device_time': base + 3500}})
    files['files/foxtrot_uil_data_v2'] = queue_file([ring, as_bytes(event(
        'synthetic_app', 'NOTIFICATIONS', 'NOTIFICATION_RECEIVED', base + 5000, appState='BACKGROUND',
        notificationId='N-1'))], length=1024, first=1024 - 60)
    lead = as_bytes({'eventType': 'RING_LEAD', 'eventData': {
        'adjusted_device_time': base + 5900, 'device_time': base + 5400}})
    tail = as_bytes({'eventType': 'RING_LENGTH_WRAPS', 'eventData': {
        'adjusted_device_time': base + 6000, 'device_time': base + 5500}})
    files['files/dash_uil_data_v2'] = queue_file([lead, tail], length=512, first=512 - 2 - 4 - len(lead))
    # A header that counts 3 elements where 2 can be read: the third has a length but no data.
    files['files/midwrite_uil_data_v2'] = queue_file([as_bytes({'eventType': f'MIDWRITE_{n}', 'eventData': {
        'adjusted_device_time': base + 7000 + n, 'device_time': base + 6500 + n}}) for n in (1, 2)],
        length=512, declared=3)

    # DataStore: the transaction list beside values of other types.
    files['files/datastore/txn_history_initial_batch_store.preferences_pb'] = (
        preference('page_offset', 7) + preference('txn_list_key', json.dumps(transaction_list()))
        + preference('synthetic_flag', True))

    # BullhornDatabase is written by bullhorn(); see write().

    return files


def write(target):
    target = pathlib.Path(target)
    files = tree()
    with tempfile.TemporaryDirectory() as folder:
        database = pathlib.Path(folder) / 'BullhornDatabase'
        bullhorn(database)
        files['databases/BullhornDatabase'] = database.read_bytes()
    if target.suffix == '.zip':
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
            for name in sorted(files):
                archive.writestr(zipfile.ZipInfo(f'{ROOT}/{name}', MEMBER_TIME), files[name])
        return
    if target.exists() and any(target.iterdir()):
        raise SystemExit(f'{target} is not empty')
    for name, data in files.items():
        path = target / ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    write(sys.argv[1])
