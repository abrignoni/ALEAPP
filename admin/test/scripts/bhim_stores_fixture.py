"""Builds synthetic BHIM (in.org.npci.upiapp) app data for the artifacts in scripts/artifacts/bhim.py.

Every account, person, id, amount and time is invented; status and event names, the app version and
the locale are the app's own constants. Nothing here shares code with the parser:

- files/default.realm is written and encrypted by Realm's own JavaScript SDK (the realm package,
  run under Node.js). The classes the parser reads are declared with the property names and types
  the app's Realm declares; the classes it does not read (ChatSchema apart from its list,
  TxnHistoryMetadataV1, BBPSBiller) are cut down. A case cut from this data therefore checks the
  parser's page decryption against Realm Core's encryption and the repository's Realm reader
  against a file the SDK produced, not against an encoder written to match them.
- shared_prefs/BHIMPreferences.xml is plain XML holding the Realm key the SDK was given.
- databases/MOEInteractions is built with sqlite3 from the two CREATE TABLE statements the
  MoEngage SDK uses for BATCH_DATA and DATAPOINTS.

Two Android users are built, each with its own Realm key, so a Realm read with the other user's key
does not decrypt. Cases a device did not show are built on purpose: a transaction held only by the
list class, one held only by the details class, a details row whose payLoad is not JSON, a received
payment, a bill payment, a transaction re-written after it was first stored and one deleted (so the
embedded objects' keys stop matching their row positions), UPI Circle, chat and people rows, a
MoEngage batch that is not JSON, one with no event list, and DATAPOINTS rows, one of them an event without a
time of its own.

The Realm SDK does not write the same bytes twice, so a rebuilt zip differs from the committed
case zips in its two default.realm members while holding the same objects.

    python admin/test/scripts/bhim_stores_fixture.py <output.zip> [path to node_modules/realm]

Needs Node.js 16 or later on PATH and the realm package (npm install realm@12.14.2); its folder is
the second argument, or the BHIM_FIXTURE_REALM environment variable. The zip is the input for
make_test_data.py:

    python admin/test/scripts/make_test_data.py bhim --case 1 --input <output.zip>
"""
import base64
import json
import os
import pathlib
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

MEMBER_TIME = (2026, 12, 23, 0, 0, 0)
PACKAGE = 'in.org.npci.upiapp'

# Writes one encrypted Realm from a JSON job: {path, key: [64 bytes], steps: [...]}. Each step runs
# in its own write transaction, in order, so objects are created, replaced and deleted the way
# separate app writes would do it.
NODE_PROGRAM = r'''
for (const name of ['fetch', 'Headers', 'Request', 'Response', 'AbortSignal', 'AbortController'])
  if (!globalThis[name]) globalThis[name] = function () {};
const fs = require('fs');
const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const Realm = require(job.realm);
const party = (name, extra) => ({name, embedded: true, properties: Object.assign(
  {vpa: 'string?', name: 'string?'}, extra)});
const flags = name => ({name, embedded: true, properties: {cctxn: 'bool?', isERupiiTxn: 'bool?',
  isPrepaidRecharge: 'bool?', isICDRequested: 'bool?', isOfflineTxn: 'bool?'}});
const bill = name => ({name, embedded: true, properties: {billerName: 'string?', status: 'string?'}});
const listed = (name, payer, payee, info, billName) => ({name, primaryKey: 'id', properties: {
  id: 'string', payerInfo: payer + '?', payeeInfo: payee + '?', txnInfo: info + '?', bill: billName + '?',
  status: 'string?', txnCategory: 'string?', billStatus: 'string?', type: 'string?',
  txnInitiationType: 'string?', amount: 'string?', purpose: 'string?', createdAt: 'string?',
  updatedAt: 'string?', expiry: 'string?', selfInitiated: 'bool'}});
const details = name => ({name, primaryKey: 'id', properties: {id: 'string', payLoad: 'string?',
  purpose: 'string?', payeeVpa: 'string?', payeeName: 'string?', createdAt: 'date?', updatedAt: 'date?',
  payerVpa: 'string?', amount: 'double?', status: 'string?', type: 'string?', isCCTxn: 'bool?',
  isERupiiTxn: 'bool?', selfInitiated: 'bool?', maskedAccountNumber: 'string?'}});
const payerExtra = {bankName: 'string?', bankIIN: 'string?', maskedAccountNumber: 'string?',
  role: 'string?', secondaryUserName: 'string?'};
const payeeExtra = {code: 'string?', bankIIN: 'string?', verifiedVpa: 'bool?'};
const schema = [
  party('PayerInfo', payerExtra), party('PayeeInfo', payeeExtra), flags('TxnInfo'), bill('Bill'),
  party('CirclePayerInfo', Object.assign({secondaryUserVpa: 'string?'}, payerExtra)),
  party('CirclePayeeInfo', payeeExtra), flags('CircleTxnInfo'), bill('CircleBill'),
  listed('TransactionSchema', 'PayerInfo', 'PayeeInfo', 'TxnInfo', 'Bill'),
  listed('UPICircleTransactionSchema', 'CirclePayerInfo', 'CirclePayeeInfo', 'CircleTxnInfo', 'CircleBill'),
  details('TransactionDetailsV1'), details('UpiCircle_Details'),
  {name: 'ChatTransactionSchema', primaryKey: 'id', properties: {id: 'string', purpose: 'string?',
    payeeVpa: 'string?', payeeName: 'string?', payerBankName: 'string?', payeeBankName: 'string?',
    payeeMaskedAccountNumber: 'string?', payerMaskedAccountNumber: 'string?', payeeCode: 'string?',
    payeeVerifiedVpa: 'bool?', payeeBankIIN: 'string?', payerVpa: 'string?', payerName: 'string?',
    payerCode: 'string?', payerVerifiedVpa: 'bool?', payerRole: 'string?',
    payerSecondaryUserName: 'string?', payerBankIIN: 'string?', selfInitiated: 'bool?',
    txnInitiationType: 'string?', isPrepaidRecharge: 'bool?', isCCTxn: 'bool?', isICDRequested: 'bool?',
    createdAt: 'string?', updatedAt: 'date?', expiry: 'date?', amount: 'double?', status: 'string?',
    billStatus: 'string?', type: 'string?', custRef: 'string?', remarks: 'string?'}},
  {name: 'ChatSchema', primaryKey: 'id', properties: {id: 'string', txnsCount: 'int?',
    reqChkTxnCheckPoint1: 'int?', lastTxnSync: 'string?', transactions: 'ChatTransactionSchema[]'}},
  {name: 'PeopleSchema', primaryKey: 'id', properties: {id: 'string', registeredName: 'string?',
    vpa: 'string?', type: 'string?', number: 'string?', isFavourite: 'bool?', isRecent: 'bool?',
    isNewVpa: 'bool?'}},
  {name: 'TxnHistoryMetadataV1', primaryKey: 'id', properties: {id: 'string', totalTxnCount: 'string?',
    lastTxnSync: 'string?', isInitialSyncDone: 'bool?'}},
  {name: 'BBPSBiller', primaryKey: 'id', properties: {id: 'string', name: 'string?',
    categoryName: 'string?'}},
];
const dates = new Set(['createdAt', 'updatedAt', 'expiry']);
const dated = new Set(['TransactionDetailsV1', 'UpiCircle_Details']);
function revive(cls, object) {
  const out = Object.assign({}, object);
  for (const name of Object.keys(out)) {
    const isDate = dates.has(name) && (dated.has(cls) || (cls === 'ChatTransactionSchema' && name !== 'createdAt'));
    if (isDate && typeof out[name] === 'string') out[name] = new Date(out[name]);
  }
  if (cls === 'ChatSchema') out.transactions = (out.transactions || []).map(t => revive('ChatTransactionSchema', t));
  return out;
}
const realm = new Realm({path: job.path, schema, schemaVersion: 1, encryptionKey: Int8Array.from(job.key)});
for (const step of job.steps) {
  realm.write(() => {
    if (step.op === 'delete') realm.delete(realm.objectForPrimaryKey(step.cls, step.id));
    else realm.create(step.cls, revive(step.cls, step.object), step.op === 'replace' ? 'all' : 'never');
  });
}
realm.close();
process.exit(0);
'''


# ---- invented records ---------------------------------------------------------------------------

def party(vpa, name, **extra):
    return dict({'vpa': vpa, 'name': name}, **extra)


def payload(txn_id, payer, payee, amount, status, created, updated, reference, **extra):
    """A details payLoad with the keys the app's own payloads carry (a subset)."""
    body = {
        'id': txn_id, 'payerVpa': payer['vpa'], 'payeeVpa': payee['vpa'],
        'payerInfo': {'vpa': payer['vpa'], 'bankName': payer.get('bankName'),
                      'maskedAccountNumber': payer.get('maskedAccountNumber'), 'name': payer['name'],
                      'bankIIN': payer.get('bankIIN'), 'secondaryUserName': payer.get('secondaryUserName'),
                      'secondaryUserVpa': payer.get('secondaryUserVpa'), 'role': payer.get('role')},
        'payeeInfo': {'vpa': payee['vpa'], 'name': payee['name'], 'code': payee.get('code'), 'isMerchant': True},
        'txnInfo': {'custRef': reference, 'mc': payee.get('code'), 'tr': f'ORDER-{txn_id[-4:]}',
                    'pn': payee['name'].upper(), 'pa': payee['vpa'], 'am': amount, 'cu': 'INR',
                    'geoCode': {'latitude': '12.50', 'longitude': '77.25'}},
        'selfInitiated': True, 'mode': 'UPI', 'amount': amount, 'upiRequestId': f'SYNTHREQ{txn_id[-4:]}',
        'type': 'PAY', 'status': status,
        'npciResponse': {'result': status, 'Ref': [
            {'type': 'PAYER', 'addr': payer['vpa'], 'IFSC': 'SYNT0000001', 'accType': 'SAVINGS',
             'regName': payer['name'].replace(' ', '')},
            {'type': 'PAYEE', 'addr': payee['vpa'], 'IFSC': 'SYNT0000002', 'accType': 'CURRENT',
             'regName': f'{payee["name"]} Registered'}]},
        'remarks': 'synthetic remark', 'currency': 'INR', 'txnInitiationType': 'INTENT', 'billStatus': None,
        'custRef': reference, 'createdAt': created, 'updatedAt': updated,
    }
    body.update(extra)
    return body


def listed(txn_id, payer, payee, amount, status, created, updated, **extra):
    row = {'id': txn_id, 'payerInfo': payer, 'payeeInfo': payee,
           'txnInfo': {'isICDRequested': False}, 'bill': None, 'status': status, 'type': 'PAY',
           'txnInitiationType': 'INTENT', 'amount': amount, 'purpose': '00', 'createdAt': created,
           'updatedAt': updated, 'selfInitiated': True}
    row.update(extra)
    return row


def details(body, **extra):
    row = {'id': body['id'], 'payLoad': json.dumps(body), 'purpose': '00', 'payeeVpa': body['payeeVpa'],
           'payeeName': body['payeeInfo']['name'], 'createdAt': body['createdAt'],
           'updatedAt': body['updatedAt'], 'payerVpa': body['payerVpa'], 'amount': float(body['amount']),
           'status': body['status'], 'type': body['type'], 'selfInitiated': body['selfInitiated'],
           'maskedAccountNumber': body['payerInfo']['maskedAccountNumber']}
    row.update(extra)
    return row


def create(cls, obj):
    return {'op': 'create', 'cls': cls, 'object': obj}


def first_user_steps():
    owner = party('asha.synth@upi', 'ASHA SYNTHETIC', bankName='Synthetic Bank', bankIIN='999001',
                  maskedAccountNumber='XXXXXXXX01')
    shop = party('shop.synth@upi', 'Synthetic Stores', code='5999')
    bus = party('bus.synth@upi', 'Synthetic Travels', code='4111')
    friend = party('ravi.synth@upi', 'RAVI SYNTHETIC', bankName='Example Bank', bankIIN='999002',
                   maskedAccountNumber='XXXXXXXX02')
    power = party('power.synth@upi', 'Synthetic Power Board', code='4899')
    steps = []

    paid = payload('SYNTHTXN0000000000000000000001', owner, shop, '250.5', 'SUCCESS',
                   '2026-01-05T04:30:10.125Z', '2026-01-05T04:30:11.500Z', '900000000001')
    steps += [create('TransactionSchema', listed(paid['id'], owner, shop, '250.5', 'SUCCESS',
                                                 paid['createdAt'], paid['updatedAt'])),
              create('TransactionDetailsV1', details(paid))]

    failed = payload('SYNTHTXN0000000000000000000002', owner, bus, '1200.0', 'FAILURE',
                     '2026-01-06T10:00:00.000Z', '2026-01-06T10:00:00.900Z', '900000000002')
    failed['npciResponse']['errCode'] = 'SYNTH_E1'
    steps += [create('TransactionSchema', listed(failed['id'], owner, bus, '1200.0', 'FAILURE',
                                                 failed['createdAt'], failed['updatedAt'])),
              create('TransactionDetailsV1', details(failed))]

    # A transaction stored and then deleted: its embedded objects' keys are never reused.
    steps += [create('TransactionSchema', listed('SYNTHTXN0000000000000000000008', owner, shop, '1.0', 'SUCCESS',
                                                 '2026-01-06T11:00:00.000Z', '2026-01-06T11:00:01.000Z'))]

    received = payload('SYNTHTXN0000000000000000000003', friend, owner, '75.0', 'SUCCESS',
                       '2026-01-07T12:15:00.250Z', '2026-01-07T12:15:02.000Z', '900000000003',
                       type='COLLECT', selfInitiated=False, txnInitiationType='COLLECT')
    steps += [create('TransactionSchema', listed(received['id'], friend, owner, '75.0', 'SUCCESS',
                                                 received['createdAt'], received['updatedAt'], type='COLLECT',
                                                 txnInitiationType='COLLECT', selfInitiated=False)),
              create('TransactionDetailsV1', details(received))]

    # Held by the list class only.
    steps += [create('TransactionSchema', listed('SYNTHTXN0000000000000000000004', owner, friend, '10.0', 'SUCCESS',
                                                 '2026-01-08T08:00:00.000Z', '2026-01-08T08:00:01.000Z'))]

    # Held by the details class only.
    orphan = payload('SYNTHTXN0000000000000000000005', owner, shop, '999.99', 'SUCCESS',
                     '2026-01-09T09:09:09.090Z', '2026-01-09T09:09:10.000Z', '900000000005')
    orphan['remarks'] = 'cut emoji \ud83d'  # half of a surrogate pair, as a sliced string leaves it
    steps += [create('TransactionDetailsV1', details(orphan))]

    # A bill payment whose details payLoad is not JSON.
    steps += [create('TransactionSchema', listed('SYNTHTXN0000000000000000000006', owner, power, '640.0', 'SUCCESS',
                                                 '2026-01-10T06:00:00.000Z', '2026-01-10T06:00:03.000Z',
                                                 bill={'billerName': 'Synthetic Power Board', 'status': 'BILL-PAID'},
                                                 billStatus='PAID', txnCategory='BILL')),
              create('TransactionDetailsV1', {'id': 'SYNTHTXN0000000000000000000006', 'payLoad': 'not json',
                                              'payeeVpa': power['vpa'], 'payeeName': power['name'],
                                              'createdAt': '2026-01-10T06:00:00.000Z',
                                              'updatedAt': '2026-01-10T06:00:03.000Z', 'payerVpa': owner['vpa'],
                                              'amount': 640.0, 'status': 'SUCCESS', 'type': 'PAY',
                                              'selfInitiated': True, 'maskedAccountNumber': 'XXXXXXXX01'})]

    # Stored as pending, then written again as a whole: the embedded objects are replaced by new ones.
    steps += [create('TransactionSchema', listed('SYNTHTXN0000000000000000000007', owner, bus, '88.0', 'PENDING',
                                                 '2026-01-11T15:00:00.000Z', '2026-01-11T15:00:00.500Z')),
              {'op': 'replace', 'cls': 'TransactionSchema',
               'object': listed('SYNTHTXN0000000000000000000007', owner, bus, '88.0', 'SUCCESS',
                                '2026-01-11T15:00:00.000Z', '2026-01-11T15:00:09.000Z')},
              {'op': 'delete', 'cls': 'TransactionSchema', 'id': 'SYNTHTXN0000000000000000000008'}]

    # No time and no payer on the list row.
    steps += [create('TransactionSchema', {'id': 'SYNTHTXN0000000000000000000009', 'payeeInfo': shop,
                                           'status': 'PENDING', 'type': 'PAY', 'amount': 'not a number',
                                           'selfInitiated': True})]

    delegate = party('asha.synth@upi', 'ASHA SYNTHETIC', bankName='Synthetic Bank', bankIIN='999001',
                     maskedAccountNumber='XXXXXXXX01', role='PRIMARY', secondaryUserName='KIRAN SYNTHETIC',
                     secondaryUserVpa='kiran.synth@upi')
    circle = payload('SYNTHCIR0000000000000000000001', delegate, shop, '45.0', 'SUCCESS',
                     '2026-02-01T05:00:00.000Z', '2026-02-01T05:00:02.000Z', '900000000101')
    circle['npciResponse']['errCode'] = 'SYNTH_E2'
    steps += [create('UPICircleTransactionSchema', listed(circle['id'], delegate, shop, '45.0', 'SUCCESS',
                                                          circle['createdAt'], circle['updatedAt'])),
              create('UpiCircle_Details', details(circle)),
              create('UPICircleTransactionSchema', listed('SYNTHCIR0000000000000000000002', delegate, bus, '60.0',
                                                          'FAILURE', '2026-02-02T05:00:00.000Z',
                                                          '2026-02-02T05:00:01.000Z',
                                                          bill={'billerName': 'Synthetic Water Board',
                                                                'status': 'BILL-DUE'}))]

    chat = {'payerVpa': owner['vpa'], 'payerName': owner['name'], 'payerBankName': 'Synthetic Bank',
            'payerMaskedAccountNumber': 'XXXXXXXX01', 'payeeVpa': friend['vpa'], 'payeeName': friend['name'],
            'payeeBankName': 'Example Bank', 'payeeMaskedAccountNumber': 'XXXXXXXX02', 'selfInitiated': True,
            'txnInitiationType': 'PAY', 'status': 'SUCCESS', 'type': 'PAY'}
    steps += [create('ChatSchema', {'id': friend['vpa'], 'txnsCount': 2, 'transactions': [
        dict(chat, id='SYNTHCHT0000000000000000000001', createdAt='2026-03-01T07:00:00.000Z',
             updatedAt='2026-03-01T07:00:02.000Z', amount=20.0, custRef='900000000201', remarks='lunch',
             payerRole='PRIMARY', payerSecondaryUserName='KIRAN SYNTHETIC', payeeCode='5999',
             billStatus='PAID'),
        dict(chat, id='SYNTHCHT0000000000000000000002', createdAt='1 March 2026', amount=30.0,
             custRef='900000000202', remarks='tea', payerVpa=friend['vpa'], payerName=friend['name'],
             payerBankName='Example Bank', payerMaskedAccountNumber='XXXXXXXX02', payeeVpa=owner['vpa'],
             payeeName=owner['name'], payeeBankName='Synthetic Bank', payeeMaskedAccountNumber='XXXXXXXX01',
             expiry='2026-03-03T00:00:00.000Z'),
    ]})]

    steps += [create('PeopleSchema', {'id': 'SYNTHPPL0001', 'registeredName': 'RAVI SYNTHETIC',
                                      'vpa': 'ravi.synth@upi', 'type': 'VPA', 'number': '910000000002',
                                      'isFavourite': True, 'isRecent': True, 'isNewVpa': False}),
              create('PeopleSchema', {'id': 'SYNTHPPL0002', 'registeredName': 'MEENA SYNTHETIC',
                                      'vpa': 'meena.synth@upi', 'type': 'VPA', 'isFavourite': False,
                                      'isRecent': True}),
              create('PeopleSchema', {'id': 'SYNTHPPL0003'}),
              create('TxnHistoryMetadataV1', {'id': 'SYNTHMETA', 'totalTxnCount': '9'}),
              create('BBPSBiller', {'id': 'SYNTHBILLER1', 'name': 'Synthetic Power Board',
                                    'categoryName': 'Electricity'})]
    return steps


def second_user_steps():
    owner = party('kiran.synth@upi', 'KIRAN SYNTHETIC', bankName='Example Bank', bankIIN='999002',
                  maskedAccountNumber='XXXXXXXX09')
    shop = party('books.synth@upi', 'Synthetic Books', code='5192')
    paid = payload('SYNTHTXN0000000000000000000101', owner, shop, '300.0', 'SUCCESS',
                   '2026-04-01T04:00:00.000Z', '2026-04-01T04:00:01.000Z', '900000000301')
    return [create('TransactionSchema', listed(paid['id'], owner, shop, '300.0', 'SUCCESS',
                                               paid['createdAt'], paid['updatedAt'])),
            create('TransactionDetailsV1', details(paid)),
            create('PeopleSchema', {'id': 'SYNTHPPL0101', 'registeredName': 'ASHA SYNTHETIC',
                                    'vpa': 'asha.synth@upi', 'type': 'VPA', 'isFavourite': True})]


# ---- the files ----------------------------------------------------------------------------------

def realm_file(folder, realm_module, key, steps):
    """The bytes of an encrypted Realm written by the SDK."""
    target = pathlib.Path(folder) / 'default.realm'
    job = pathlib.Path(folder) / 'job.json'
    program = pathlib.Path(folder) / 'write_realm.js'
    job.write_text(json.dumps({'realm': str(realm_module), 'path': str(target), 'key': list(key),
                               'steps': steps}), encoding='utf-8')
    program.write_text(NODE_PROGRAM, encoding='utf-8')
    subprocess.run(['node', str(program), str(job)], check=True)
    return target.read_bytes()


def preferences(values):
    entries = ''.join(f'    <string name="{name}">{escape(value, {chr(34): "&quot;"})}</string>\n'
                      for name, value in values.items())
    return f"<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n<map>\n{entries}</map>\n".encode('utf-8')


def event(action, time_ms, local, attributes='{}', **extra):
    return dict({'EVENT_ACTION': action, 'EVENT_ATTRS': attributes, 'EVENT_G_TIME': str(time_ms),
                 'EVENT_L_TIME': local}, **extra)


def batch(events, session_id, start, request):
    return json.dumps({'viewsCount': len(events), 'viewsInfo': events,
                       'meta': {'bid': f'synthetic-{session_id}', 'request_time': request,
                                'session': {'session_id': session_id, 'start_time': start}},
                       'identifiers': {'moe_user_id': 'synthetic-user'}})


def moengage(folder, batches, datapoints):
    path = pathlib.Path(folder) / 'MOEInteractions'
    connection = sqlite3.connect(path)
    connection.execute('CREATE TABLE BATCH_DATA ( _id INTEGER PRIMARY KEY, batch_data TEXT, '
                       'retry_count INTEGER, retry_reason TEXT )')
    connection.execute('CREATE TABLE DATAPOINTS ( _id INTEGER PRIMARY KEY, gtime INTEGER, details TEXT  )')
    connection.executemany('INSERT INTO BATCH_DATA (batch_data, retry_count, retry_reason) VALUES (?, ?, ?)',
                           batches)
    connection.executemany('INSERT INTO DATAPOINTS (gtime, details) VALUES (?, ?)', datapoints)
    connection.commit()
    connection.close()
    return path.read_bytes()


def build(realm_module):
    """{zip member: bytes} for both Android users."""
    key_one = bytes(range(1, 65))
    key_two = bytes(range(101, 165))
    files = {}
    with tempfile.TemporaryDirectory() as work:
        one, two = pathlib.Path(work) / 'one', pathlib.Path(work) / 'two'
        one.mkdir()
        two.mkdir()
        root = f'Dump/data/data/{PACKAGE}'
        files[f'{root}/files/default.realm'] = realm_file(one, realm_module, key_one, first_user_steps())
        files[f'{root}/shared_prefs/BHIMPreferences.xml'] = preferences({
            'mobileNumber': '910000000001', 'vpa': 'asha.synth@upi',
            'customerId': 'SYNTHCUSTOMER000000000000000001', 'bankName': 'Synthetic Bank', 'bankCode': '999001',
            'deviceId': '00000000synth001', 'appVersion': '4.0.17.1', 'languagePref': 'en_US',
            'referralCode': 'SYNTH1', 'passcodeSet': 'true', 'biometricSet': 'false',
            'isLocationPermissionGranted': 'false',
            'store': json.dumps({'countryCode': '91', 'gdprConsent': True,
                                 'gdprCreatedAt': '2026-01-05T10:00:30.000Z'}),
            'lastTransactionTimeStamp': '1768143600000', 'directTokenExpiry': '2026-01-12T15:00:00.000Z',
            'nextLoginTime': '2026-01-11T20:45:00', 'userUniqueId': 'synthetic-unique-id-0001',
            'base64EncryptionKey': base64.b64encode(key_one).decode('ascii'),
        })
        files[f'{root}/databases/MOEInteractions'] = moengage(one, [
            (batch([event('EVENT_ACTION_ACTIVITY_START', 1767587400000, '5:1:2026:10:0:0'),
                    event('INSTALL', 1767587402000, '5:1:2026:10:0:2',
                          '{"VERSION":1,"INSTALLED_TIME":1767587402000,"os":"ANDROID"}'),
                    event('MOE_APP_EXIT', 1767587460000, '5:1:2026:10:1:0')],
                   'synthetic-session-1', '2026-01-05T04:30:00.000Z', '2026-01-05T04:31:05.000Z'), 3, '[-9001]'),
            (batch([event('UPDATE', 1768143600000, '11:1:2026:20:30:0', '{"VERSION_FROM":1,"VERSION_TO":2}',
                          EVENT_ATTRS_CUST='{"timestamp":[{"UPDATED_ON":1768143600000}]}')],
                   'synthetic-session-2', '2026-01-11T15:00:00.000Z', '2026-01-11T15:00:10.000Z'), 0, '[]'),
            ('not json', 0, '[]'),
            (json.dumps({'viewsCount': 0, 'meta': {}}), 0, '[]'),
        ], [
            (1768147200000, json.dumps(event('EVENT_ACTION_ACTIVITY_START', 1768147200000, '11:1:2026:21:30:0'))),
            (1768147201000, 'not json'),
            # An event that carries no time of its own: only the table's gtime column has one.
            (1768147202000, json.dumps({'EVENT_ACTION': 'SYNTH_EVENT_WITHOUT_TIME', 'EVENT_ATTRS': '{}'})),
        ])
        root = f'Dump/data/user/10/{PACKAGE}'
        files[f'{root}/files/default.realm'] = realm_file(two, realm_module, key_two, second_user_steps())
        files[f'{root}/shared_prefs/BHIMPreferences.xml'] = preferences({
            'mobileNumber': '910000000009', 'vpa': 'kiran.synth@upi',
            'passcodeSet': 'false', 'biometricSet': 'false', 'isLocationPermissionGranted': 'true',
            'base64EncryptionKey': base64.b64encode(key_two).decode('ascii'),
        })
        files[f'{root}/databases/MOEInteractions'] = moengage(two, [
            (batch([event('EVENT_ACTION_ACTIVITY_START', 1775016000000, '1:4:2026:9:30:0')],
                   'synthetic-session-9', '2026-04-01T04:00:00.000Z', '2026-04-01T04:00:30.000Z'), 0, '[]'),
        ], [])
    return files


def write(target, realm_module):
    files = build(realm_module)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            archive.writestr(zipfile.ZipInfo(name, MEMBER_TIME), files[name])
    print(f'wrote {len(files)} files to {target}')


def main():
    realm_module = sys.argv[2] if len(sys.argv) == 3 else os.environ.get('BHIM_FIXTURE_REALM')
    if len(sys.argv) not in (2, 3) or not realm_module:
        raise SystemExit(__doc__)
    write(sys.argv[1], realm_module)


if __name__ == '__main__':
    main()
