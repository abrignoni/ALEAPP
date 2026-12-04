"""WeChat: each account database is opened with its own key and every artifact keeps its rows apart by account and
by Android user.

Structure copied from one seen on a private sample (the CREATE TABLE statements of message, rcontact,
rconversation, userinfo, chatroom, RemittanceRecord, voiceinfo and SnsInfo, the protobuf field numbers and types of
SnsInfo.content, SnsInfo.attrBuf and chatroom.roomdata, and the XML layout of the location and transfer messages);
every value replaced with an example value. Two things were not in what was seen and are written here the way the
module reads them: the VoIPBubbleMsg document of a call, and the receiveTime column of RemittanceRecord (the one
seen has none). Plain sqlite3 stands in for the decrypted EnMicroMsg.db where the key is not what is tested."""
# pylint: disable=protected-access
import hashlib
import importlib.util
import os
import pathlib
import shutil
import sqlite3
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import weChat  # pylint: disable=wrong-import-position

MESSAGE = """CREATE TABLE message ( msgId INTEGER PRIMARY KEY, msgSvrId INTEGER , type INT, status INT, isSend INT, isShowTimer INTEGER, createTime INTEGER, talker TEXT, content TEXT, imgPath TEXT, reserved TEXT, lvbuffer BLOB, transContent TEXT,transBrandWording TEXT ,talkerId INTEGER, bizClientMsgId TEXT, bizChatId INTEGER DEFAULT -1, bizChatUserId TEXT, msgSeq INTEGER, flag INT, solitaireFoldInfo BLOB, historyId TEXT)"""
RCONTACT = """CREATE TABLE rcontact (  username TEXT default ''  PRIMARY KEY ,  alias TEXT default '' ,  conRemark TEXT default '' ,  domainList TEXT default '' ,  nickname TEXT default '' ,  pyInitial TEXT default '' ,  quanPin TEXT default '' ,  showHead INTEGER default '0' ,  type INTEGER default '0' ,  uiType LONG default '0' ,  weiboFlag INTEGER default '0' ,  weiboNickname TEXT default '' ,  conRemarkPYFull TEXT default '' ,  conRemarkPYShort TEXT default '' ,  lvbuff BLOB,  verifyFlag INTEGER default '0' ,  encryptUsername TEXT default '' ,  chatroomFlag INTEGER,  deleteFlag INTEGER default '0' ,  contactLabelIds TEXT default '' ,  descWordingId TEXT default '' ,  openImAppid TEXT,  sourceExtInfo TEXT,  ticket TEXT default '' ,  usernameFlag LONG default '0' ,  contactExtra BLOB,  createTime LONG default '0' )"""
RCONVERSATION = """CREATE TABLE rconversation (  msgCount INTEGER default '0' ,  username TEXT default ''  PRIMARY KEY ,  unReadCount INTEGER default '0' ,  chatmode INTEGER default '0' ,  status INTEGER default '0' ,  isSend INTEGER default '0' ,  conversationTime LONG default '0' ,  content TEXT default '' ,  msgType TEXT default '' ,  customNotify TEXT default '' ,  showTips INTEGER default '0' ,  flag LONG default '0' ,  digest TEXT default '' ,  digestUser TEXT default '' ,  hasTrunc INTEGER default '0' ,  parentRef TEXT,  attrflag INTEGER default '0' ,  editingMsg TEXT default '' ,  atCount INTEGER default '0' ,  sightTime LONG default '0' ,  unReadMuteCount INTEGER default '0' ,  lastSeq LONG,  UnDeliverCount INTEGER,  UnReadInvite INTEGER,  firstUnDeliverSeq LONG,  editingQuoteMsgId LONG default '0' ,  hasTodo INTEGER default '0' ,  hbMarkRed INTEGER default '0' ,  remitMarkRed INTEGER default '0' ,  hasSpecialFollow INTEGER default '0' )"""
USERINFO = """CREATE TABLE userinfo ( id INTEGER PRIMARY KEY, type INT, value TEXT )"""
CHATROOM = """CREATE TABLE chatroom (  chatroomname TEXT default ''  PRIMARY KEY ,  addtime LONG,  memberlist TEXT,  displayname TEXT,  chatroomnick TEXT,  roomflag INTEGER,  roomowner TEXT,  roomdata BLOB,  isShowname INTEGER,  selfDisplayName TEXT,  style INTEGER,  chatroomdataflag INTEGER,  modifytime LONG,  chatroomnotice TEXT,  xmlChatroomnotice TEXT,  chatroomVersion INTEGER,  chatroomnoticeEditor TEXT,  chatroomnoticePublishTime LONG,  chatroomNoticeNew INTEGER,  chatroomLocalVersion LONG,  chatroomStatus INTEGER default '0' ,  memberCount INTEGER default '-1' ,  chatroomfamilystatusmodifytime LONG default '0' ,  associateOpenIMRoomName TEXT,  openIMRoomMigrateStatus INTEGER default '0' ,  saveByteVersion TEXT,  handleByteVersion TEXT,  roomInfoDetailResByte BLOB,  oldChatroomVersion INTEGER,  localChatRoomWatchMembers BLOB,  spamStatus INTEGER default '0' ,  compactFlag LONG default '0' )"""
REMITTANCE = """CREATE TABLE RemittanceRecord (  transferId TEXT PRIMARY KEY ,  locaMsgId LONG,  receiveStatus INTEGER default '-1' ,  isSend INTEGER,  talker TEXT,  invalidtime LONG,  receiverName TEXT,  hasClicked INTEGER)"""
VOICEINFO = """CREATE TABLE voiceinfo ( FileName TEXT PRIMARY KEY, User TEXT, MsgId INT, NetOffset INT, FileNowSize INT, TotalLen INT, Status INT, CreateTime INT, LastModifyTime INT, ClientId TEXT, VoiceLength INT, MsgLocalId INT, Human TEXT, reserved1 INT, reserved2 TEXT, MsgSource TEXT, MsgFlag INT, MsgSeq INT, MasterBufId INT, checksum INT DEFAULT 0, VoiceFlag INT DEFAULT 0, VoiceInfoExt BLOB )"""
SNSINFO = """CREATE TABLE SnsInfo (  snsId LONG,  userName TEXT,  localFlag INTEGER,  createTime INTEGER,  head INTEGER,  localPrivate INTEGER,  type INTEGER,  sourceType INTEGER,  likeFlag INTEGER,  pravited INTEGER,  stringSeq TEXT,  withTa TEXT,  withTaHasOther INTEGER,  content BLOB,  attrBuf BLOB,  postBuf BLOB,  subType INTEGER,  serverExtFlag INTEGER)"""

UIN = '1000000007'


def account_dir(uin):
    return hashlib.md5(f'mm{uin}'.encode()).hexdigest()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def varint(number):
    out = bytearray()
    while True:
        byte = number & 0x7f
        number >>= 7
        out.append(byte | (0x80 if number else 0))
        if not number:
            return bytes(out)


def pb_int(field, number):
    return varint(field << 3) + varint(number)


def pb_bytes(field, data):
    return varint(field << 3 | 2) + varint(len(data)) + data


def pb_float(field, value):
    return varint(field << 3 | 5) + struct.pack('<f', value)


def make_db(path, imei, uin):
    """An EnMicroMsg.db keyed as the application keys it, holding the userinfo row that names its uin."""
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = weChat.sqlcipher.connect(str(path))  # pylint: disable=no-member
    connection.execute(f"PRAGMA key = '{weChat._db_key(imei, uin)}';")
    for pragma in weChat._CIPHER_PRAGMAS:
        connection.execute(pragma)
    connection.execute(USERINFO)
    connection.execute('INSERT INTO userinfo (id, type, value) VALUES (2, 3, ?)', (f'example_{uin}',))
    connection.commit()
    connection.close()


class Context:
    def __init__(self, root, files):
        self.root, self.files = root, [str(f) for f in files]

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(pathlib.Path(path).relative_to(self.root)).replace('\\', '/')


@unittest.skipUnless(weChat._SQLCIPHER_AVAILABLE, 'sqlcipher3 not installed')
class KeyPerAccountTest(unittest.TestCase):
    def test_each_account_opens_with_its_own_uin_and_imei(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            home = root / 'data/data/com.tencent.mm'
            other = root / 'data/user/10/com.tencent.mm'
            files = [
                home / 'shared_prefs/auth_info_key_prefs.xml',
                home / 'shared_prefs/app_brand_global_sp.xml',
                home / 'shared_prefs/WLOGIN_DEVICE_INFO.xml',
                other / 'shared_prefs/auth_info_key_prefs.xml',
                home / f'MicroMsg/{account_dir(-111)}/EnMicroMsg.db',   # current account, hex IMEI
                home / f'MicroMsg/{account_dir(222)}/EnMicroMsg.db',    # earlier account, fallback
                home / f'MicroMsg/{account_dir(333)}/EnMicroMsg.db',    # uin stored nowhere
                other / f'MicroMsg/{account_dir(-111)}/EnMicroMsg.db',  # same uin, other user: not this one
                other / f'MicroMsg/{account_dir(444)}/EnMicroMsg.db',   # second Android user
            ]
            write(files[0], '<map><int name="_auth_uin" value="-111" /></map>')
            write(files[1], '<map><set name="uin_set"><string>222</string><string>-111</string></set>'
                            '<string name="last_count">333</string></map>')
            write(files[2], f'<map><string name="imei">{"A0123456789abcde".encode().hex()}</string></map>')
            write(files[3], '<map><string name="_auth_uin">444</string></map>')
            make_db(files[4], 'A0123456789abcde', '-111')
            make_db(files[5], weChat._FALLBACK_IMEI, '222')
            make_db(files[6], weChat._FALLBACK_IMEI, '333')
            make_db(files[7], weChat._FALLBACK_IMEI, '-111')
            make_db(files[8], weChat._FALLBACK_IMEI, '444')

            context = Context(root, files)
            weChat._logged.clear()
            with patch.object(weChat, 'logfunc') as log:
                opened = {}
                for _ in range(2):  # a second artifact logs nothing new
                    for connection, uin, db_path in weChat._connections(context):
                        stored = connection.execute('SELECT value FROM userinfo WHERE id = 2').fetchone()[0]
                        connection.close()
                        opened[db_path] = (uin, stored)
            self.assertEqual(opened, {str(files[4]): ('-111', 'example_-111'), str(files[5]): ('222', 'example_222'),
                                      str(files[8]): ('444', 'example_444')})
            messages = [call.args[0] for call in log.call_args_list]
            self.assertEqual(len(messages), 2, messages)
            self.assertIn(context.get_relative_path(files[6]), messages[0])  # 333 is stored, but not under a uin name
            self.assertIn(context.get_relative_path(files[7]), messages[1])  # user 10 has no IMEI that opens a -111 one

    def test_a_database_no_key_opens_is_logged_once_in_plain_words(self):
        """#2148: the expected non-open names the database, once, and neither SQLite's text, nor a key, nor an id."""
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            home = root / 'data/data/com.tencent.mm'
            prefs = home / 'shared_prefs/auth_info_key_prefs.xml'
            database = home / f'MicroMsg/{account_dir(UIN)}/EnMicroMsg.db'
            write(prefs, f'<map><int name="_auth_uin" value="{UIN}" /></map>')
            make_db(database, 'A0123456789abcde', UIN)  # keyed with an IMEI that nothing in the extraction holds
            context = Context(root, [prefs, database])
            weChat._logged.clear()
            with patch.object(weChat, 'logfunc') as log:
                for _ in range(4):  # the artifacts that each open it
                    self.assertEqual(list(weChat._connections(context)), [])
            messages = [call.args[0] for call in log.call_args_list]
            shown = context.get_relative_path(database)
        self.assertEqual(len(messages), 1, messages)
        self.assertIn(shown, messages[0])
        for private in (weChat._db_key(weChat._FALLBACK_IMEI, UIN), UIN, weChat._FALLBACK_IMEI, str(root)):
            self.assertNotIn(private, messages[0])
        self.assertNotIn('not a database', messages[0].lower())
        validator = REPO_ROOT / 'admin/scripts/validate_sample_data.py'
        if validator.exists():  # the validator reads such a line as a caught database error
            spec = importlib.util.spec_from_file_location('validate_sample_data', validator)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.assertIsNone(module.CAUGHT_ERROR_RE.search(messages[0]), messages[0])

    def test_imei_candidates(self):
        self.assertEqual(weChat._imei_candidates('41424344'), ['41424344', 'ABCD', weChat._FALLBACK_IMEI])
        self.assertEqual(weChat._imei_candidates('358240051111110'), ['358240051111110', weChat._FALLBACK_IMEI])
        self.assertEqual(weChat._imei_candidates(''), [weChat._FALLBACK_IMEI])


class SpecialCharacterPathTest(unittest.TestCase):
    """A URI such as f"file:{path}?mode=ro" ends the path at the first '#' or '?': the database is opened by a
    percent-quoted URI, so a folder named "case #1?x" still reads and no stray "case " file appears."""

    def test_wechat_opens_database_by_quoted_uri(self):
        root = tempfile.mkdtemp()
        try:
            # '?' cannot be in a Windows file name; '#' alone already cuts an unquoted URI.
            folder = os.path.join(root, 'case #1' if os.name == 'nt' else 'case #1?x')
            account = os.path.join(folder, account_dir('12345'))
            os.makedirs(account)
            path = os.path.join(account, 'EnMicroMsg.db')
            with sqlite3.connect(path) as db:
                db.execute(USERINFO)
                db.execute("INSERT INTO userinfo (id, type, value) VALUES (2, 3, 'example_12345')")
            db.close()
            # Plain sqlite3 stands in for sqlcipher3: both parse the URI the same way,
            # and plain SQLite ignores the cipher pragmas, so the open reaches the file.
            with patch.object(weChat, 'sqlcipher', sqlite3, create=True):
                connection = weChat._open_database(path, '12345', ['example'])
            self.assertIsNotNone(connection)
            try:
                self.assertEqual(connection.execute('SELECT value FROM userinfo').fetchall(), [('example_12345',)])
            finally:
                connection.close()
            self.assertFalse(os.path.exists(os.path.join(root, 'case ')), 'the URI was cut at # or ?')
        finally:
            shutil.rmtree(root, ignore_errors=True)


def transfer(sender, receiver):
    return ('<msg><appmsg appid="" sdkver="0"><title>Example title</title><des>Example description</des><action></action>'
            '<type>2000</type><content></content><url></url><thumburl></thumburl><lowurl></lowurl><extinfo></extinfo>'
            '<wcpayinfo><paysubtype>1</paysubtype><feedesc>Example amount</feedesc><transcationid></transcationid>'
            '<transferid>example_transfer_01</transferid><invalidtime>0</invalidtime><begintransfertime>0'
            '</begintransfertime><effectivedate>0</effectivedate><pay_memo>Example memo</pay_memo>'
            f'<receiver_username>{receiver}</receiver_username><payer_username>{sender}</payer_username>'
            '</wcpayinfo></appmsg></msg>')


CALL = ('<voipmsg><VoIPBubbleMsg><msg>Example call 00:05</msg><duration>5</duration><room_type>0</room_type>'
        '<missed_call>0</missed_call></VoIPBubbleMsg></voipmsg>')
LOCATION = ('<msg><location x="1.5" y="2.5" label="Example label" poiname="Example place" scale="16" maptype="0" '
            'poiid="" infourl=""/></msg>')
THE_TIME = 1700000000000


def account_tables(key, receive_time=False):
    """One account's EnMicroMsg.db: it knows wxid_example10 under its own remark, holds transfer
    example_transfer_01 with its own status, and rows in each table the artifacts read; receive_time: a
    RemittanceRecord that has the receiveTime column (the one seen has none)."""
    con = sqlite3.connect(':memory:')
    for statement in (RCONTACT, USERINFO, VOICEINFO, RCONVERSATION, MESSAGE, REMITTANCE, CHATROOM):
        con.execute(statement)
    if receive_time:
        con.execute('ALTER TABLE RemittanceRecord ADD COLUMN receiveTime LONG')
    con.executemany(
        'INSERT INTO rcontact (username, alias, nickname, conRemark, type, verifyFlag, createTime) '
        'VALUES (?, ?, ?, ?, ?, ?, ?)',
        [('wxid_example10', '', 'Example X', f'remark {key}', 3, 0, THE_TIME)])
    con.executemany('INSERT INTO userinfo (id, type, value) VALUES (?, 3, ?)',
                    [(2, f'wxid_example_{key}'), (4, f'Example Name {key}')])
    con.execute('INSERT INTO rconversation (conversationTime, username, msgCount, unReadCount, digest, digestUser, '
                "status) VALUES (?, 'wxid_example10', 1, 0, 'example digest', '', 0)", (THE_TIME,))
    for msg_id, (kind, content) in enumerate(
            ((50, CALL), (48, LOCATION), (419430449, transfer('wxid_example10', 'wxid_example11'))), 1):
        con.execute('INSERT INTO message (msgId, type, status, isSend, createTime, talker, content, imgPath) '
                    "VALUES (?, ?, 3, 0, ?, 'wxid_example10', ?, '')", (msg_id, kind, THE_TIME, content))
    con.execute("INSERT INTO RemittanceRecord (transferId, receiveStatus) VALUES ('example_transfer_01', ?)",
                (1 if key == 'a' else 2,))
    if receive_time:
        con.execute('UPDATE RemittanceRecord SET receiveTime = ?', (THE_TIME + 100000,))
    member = pb_bytes(1, b'wxid_example10') + pb_int(3, 0) + pb_bytes(4, b'wxid_example11')
    con.execute('INSERT INTO chatroom (chatroomname, memberlist, roomowner, memberCount, roomdata) '
                "VALUES ('example1000000001@chatroom', 'wxid_example10', 'wxid_example10', 1, ?)",
                (pb_bytes(1, member) + pb_int(2, 1),))
    return con


def sns_database(path):
    """SnsMicroMsg.db: one post by wxid_example10 with a text, one like and one comment on it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(SNSINFO)
    content = (pb_bytes(1, b'example_post') + pb_bytes(2, b'wxid_example10') + pb_int(3, 0) + pb_int(4, 1700000000)
               + pb_bytes(5, b'example post text'))
    like = pb_bytes(1, b'wxid_example10') + pb_bytes(2, b'Example Nick') + pb_int(3, 0) + pb_int(4, 1) + pb_int(6, 1700000100)
    comment = (pb_bytes(1, b'wxid_example11') + pb_bytes(2, b'Example Other') + pb_int(3, 0) + pb_int(4, 2)
               + pb_bytes(5, b'example comment') + pb_int(6, 1700000200) + pb_bytes(9, b'wxid_example10'))
    attr = (pb_int(1, 1000000007) + pb_bytes(2, b'wxid_example10') + pb_int(4, 1700000000)
            + pb_bytes(9, like) + pb_bytes(12, comment))
    con.execute('INSERT INTO SnsInfo (snsId, userName, createTime, type, sourceType, content, attrBuf) '
                'VALUES (1000000007, ?, 1700000000, 1, 0, ?, ?)', ('wxid_example10', content, attr))
    con.commit()
    con.close()


ARTIFACTS = ('wechat_messages', 'wechat_contacts', 'wechat_conversations', 'wechat_account', 'wechat_calls',
             'wechat_payments', 'wechat_locations', 'wechat_moments', 'wechat_moments_reactions',
             'wechat_group_members')


def columns(headers):
    return [h if isinstance(h, str) else h[0] for h in headers]


SOURCES = {}


def run_all(root, files, connections):
    got = {}
    with patch.object(weChat, '_connections', connections), \
            patch.object(weChat, 'unique_files', return_value=files), patch.object(weChat, 'logfunc'):
        for name in ARTIFACTS:
            headers, rows, sources = getattr(weChat, name).__wrapped__(Context(root, files))
            got[name] = (columns(headers), rows)
            SOURCES[name] = sources.split('\n')
    return got


class AccountsApartTest(unittest.TestCase):
    """Two accounts, the second under the cloned-app user 999, both know wxid_example10 under their own remark:
    every row takes the name, the transfer record and the Account ID and Name of its own account folder, and
    carries the Android user whose storage holds it."""

    def setUp(self):
        weChat._logged.clear()

    def test_each_row_reads_its_own_account_and_user(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            folder = {'a': root / f'data/data/com.tencent.mm/MicroMsg/{account_dir(UIN)}',
                      'b': root / f'data/user/999/com.tencent.mm/MicroMsg/{account_dir(UIN)}'}
            files = []
            for k in 'ab':
                sns_database(folder[k] / 'SnsMicroMsg.db')
                files += [folder[k] / 'EnMicroMsg.db', folder[k] / 'SnsMicroMsg.db']

            def connections(_context):
                for k in 'ab':
                    yield account_tables(k, receive_time=k == 'b'), k, str(folder[k] / 'EnMicroMsg.db')

            got = run_all(root, files, connections)

        accounts = {'wxid_example_a': '0', 'wxid_example_b': '999'}
        for name, (headers, rows) in got.items():
            if name == 'wechat_account':  # the same uin under two users: only the Android user tells them apart
                self.assertEqual(sorted((r[headers.index('Android User')], r[headers.index('Account UIN')])
                                        for r in rows), [('0', 'a')] * 2 + [('999', 'b')] * 2)
                self.assertEqual(headers[0], 'Android User')
                continue
            self.assertEqual(tuple(headers[-2:]), ('Account ID', 'Account Name'), name)
            self.assertEqual({len(r) for r in rows}, {len(headers)}, name)
            self.assertEqual(sorted({r[-2:] for r in rows}), [('wxid_example_a', 'Example Name a'),
                                                              ('wxid_example_b', 'Example Name b')], name)
            user = headers.index('Android User')
            self.assertEqual({(r[-2], r[user]) for r in rows}, set(accounts.items()), name)
            # The time column leads; the Android user follows it, or leads a table with no time column.
            self.assertEqual(user, 0 if name in ('wechat_account', 'wechat_group_members') else 1, name)

        def value(name, column):
            headers, rows = got[name]
            return sorted(((r[headers.index(column)], r[-2]) for r in rows), key=lambda pair: (str(pair[0]), pair[1]))
        for name in ('wechat_calls', 'wechat_locations', 'wechat_payments'):
            self.assertEqual(value(name, 'Sender'), [('remark a', 'wxid_example_a'), ('remark b', 'wxid_example_b')], name)
            self.assertEqual(value(name, 'Conversation Name'),
                             [('remark a', 'wxid_example_a'), ('remark b', 'wxid_example_b')], name)
        self.assertEqual(value('wechat_messages', 'Sender')[::3],
                         [('remark a', 'wxid_example_a'), ('remark b', 'wxid_example_b')])
        self.assertEqual(value('wechat_payments', 'Record Status (as stored)'),
                         [(1, 'wxid_example_a'), (2, 'wxid_example_b')])
        # Only the account whose RemittanceRecord has receiveTime has a Record Receive Time.
        self.assertEqual([bool(v) for v, _ in value('wechat_payments', 'Record Receive Time')], [False, True])
        self.assertEqual(value('wechat_payments', 'Memo'), [('Example memo', 'wxid_example_a'),
                                                           ('Example memo', 'wxid_example_b')])
        self.assertEqual(value('wechat_calls', 'Call Summary'),
                         [('Example call 00:05', 'wxid_example_a'), ('Example call 00:05', 'wxid_example_b')])
        self.assertEqual(value('wechat_locations', 'Latitude'), [('1.5', 'wxid_example_a'), ('1.5', 'wxid_example_b')])
        self.assertEqual(value('wechat_contacts', 'Remark'), [('remark a', 'wxid_example_a'),
                                                             ('remark b', 'wxid_example_b')])
        self.assertEqual(value('wechat_conversations', 'Digest'), [('example digest', 'wxid_example_a'),
                                                                  ('example digest', 'wxid_example_b')])
        self.assertEqual(value('wechat_moments', 'Author Name'), [('remark a', 'wxid_example_a'),
                                                                 ('remark b', 'wxid_example_b')])
        # Both accounts talk to wxid_example10: the conversation view groups by Conversation Key, which
        # keeps their histories apart where Talker alone would merge them.
        headers, rows = got['wechat_messages']
        talker, key, user = (headers.index(c) for c in ('Talker', 'Conversation Key', 'Android User'))
        self.assertEqual({r[talker] for r in rows}, {'wxid_example10'})
        self.assertEqual(sorted({r[key] for r in rows}), [f'0/{account_dir(UIN)}/wxid_example10',
                                                         f'999/{account_dir(UIN)}/wxid_example10'])
        self.assertEqual({r[key].split('/')[0] for r in rows if r[user] == '999'}, {'999'})
        # Names and account values of the Moments rows come from EnMicroMsg.db: it is a listed source.
        enriching = {f'data/data/com.tencent.mm/MicroMsg/{account_dir(UIN)}/EnMicroMsg.db',
                     f'data/user/999/com.tencent.mm/MicroMsg/{account_dir(UIN)}/EnMicroMsg.db'}
        for name in ('wechat_moments', 'wechat_moments_reactions'):
            self.assertTrue(enriching <= set(SOURCES[name]), name)
            self.assertEqual(len(SOURCES[name]), len(set(SOURCES[name])), name)
        self.assertEqual(value('wechat_moments', 'Text'), [('example post text', 'wxid_example_a'),
                                                          ('example post text', 'wxid_example_b')])
        self.assertEqual(value('wechat_moments_reactions', 'Kind'),
                         [('Comment', 'wxid_example_a'), ('Comment', 'wxid_example_b'),
                          ('Like', 'wxid_example_a'), ('Like', 'wxid_example_b')])
        self.assertEqual(value('wechat_moments_reactions', 'Post Author Name'),
                         [('remark a', 'wxid_example_a')] * 2 + [('remark b', 'wxid_example_b')] * 2)
        self.assertEqual(value('wechat_moments_reactions', 'Reply To Name'),
                         [('', 'wxid_example_a'), ('', 'wxid_example_b'),
                          ('remark a', 'wxid_example_a'), ('remark b', 'wxid_example_b')])
        self.assertEqual(value('wechat_group_members', 'Member Name'), [('remark a', 'wxid_example_a'),
                                                                       ('remark b', 'wxid_example_b')])
        self.assertEqual(value('wechat_group_members', 'Group Owner'), [('Yes', 'wxid_example_a'),
                                                                       ('Yes', 'wxid_example_b')])
        self.assertEqual(value('wechat_group_members', 'Field 4 Account ID (as stored)'),
                         [('wxid_example11', 'wxid_example_a'), ('wxid_example11', 'wxid_example_b')])


def reduced_tables():
    """An EnMicroMsg.db whose rcontact lacks conRemark and verifyFlag and whose message lacks imgPath, status and
    msgId, with no userinfo, voiceinfo or RemittanceRecord table: the rows that are there must still be reported."""
    con = sqlite3.connect(':memory:')
    con.executescript('''
        CREATE TABLE rcontact (username TEXT, alias TEXT, nickname TEXT, type INTEGER, createTime LONG);
        CREATE TABLE message (type INT, isSend INT, createTime INTEGER, talker TEXT, content TEXT);''')
    con.execute("INSERT INTO rcontact VALUES ('wxid_example10', '', 'Example X', 3, ?)", (THE_TIME,))
    con.execute("INSERT INTO message VALUES (1, 0, ?, 'wxid_example10', 'example text')", (THE_TIME,))
    con.execute("INSERT INTO message VALUES (419430449, 0, ?, 'wxid_example10', ?)",
                (THE_TIME, transfer('wxid_example10', 'wxid_example11')))
    return con


PATH = 'data/data/com.tencent.mm/MicroMsg/0123456789abcdef0123456789abcdef/EnMicroMsg.db'
PLAIN = SimpleNamespace(get_relative_path=lambda path: path, get_files_found=list)


def run_one(name, make):
    """The artifact's headers and rows over a database made by make() (each read opens it afresh), and the lines it
    logged."""
    with patch.object(weChat, '_connections', lambda _context: iter([(make(), '1', PATH)])), \
            patch.object(weChat, 'unique_files', return_value=[]), patch.object(weChat, 'logfunc') as log:
        headers, rows, _ = getattr(weChat, name).__wrapped__(PLAIN)
    return columns(headers), rows, [call.args[0] for call in log.call_args_list]


class MissingPiecesTest(unittest.TestCase):
    """A column a table lacks reads blank and its rows are kept; a table that is missing gives no rows and one log
    line with the type of the cause, not SQLite's words."""

    def setUp(self):
        weChat._logged.clear()

    def test_rows_survive_missing_columns_and_tables(self):
        headers, rows, _ = run_one('wechat_messages', reduced_tables)
        self.assertEqual(len(rows), 2)
        self.assertEqual({r[headers.index('Image Path (as stored)')] for r in rows}, {''})
        self.assertEqual(sorted(r[headers.index('Message')] for r in rows),
                         ['Example title - Example description', 'example text'])
        headers, rows, _ = run_one('wechat_contacts', reduced_tables)
        self.assertEqual([(r[headers.index('Nickname')], r[headers.index('Remark')]) for r in rows],
                         [('Example X', '')])
        headers, rows, log = run_one('wechat_payments', reduced_tables)
        self.assertEqual([(r[headers.index('Memo')], r[headers.index('Record Status (as stored)')]) for r in rows],
                         [('Example memo', '')])
        self.assertEqual(len(log), len(set(log)))  # each finding once
        self.assertTrue(log)  # the missing tables are named
        for text in log:
            self.assertNotIn('no such', text.lower())

    def test_a_time_that_does_not_convert_leaves_its_cell_blank_and_the_row(self):
        def make():
            con = sqlite3.connect(':memory:')
            con.execute(MESSAGE)
            for msg_id, created in enumerate((THE_TIME, 'example, not a time', 1e300, -5e300), 1):
                con.execute('INSERT INTO message (msgId, type, status, isSend, createTime, talker, content) '
                            "VALUES (?, 48, 3, 0, ?, 'wxid_example10', ?)", (msg_id, created, LOCATION))
            return con
        _, rows, log = run_one('wechat_locations', make)
        self.assertEqual(len(rows), 4)
        self.assertEqual(sorted(bool(r[0]) for r in rows), [False, False, False, True])  # one row converts
        converted = [text for text in log if 'did not convert' in text]
        self.assertEqual(len(converted), 2, converted)  # one line per kind of error, never one per row
        self.assertTrue(any('TypeError' in text for text in converted))
        self.assertTrue(any('OverflowError' in text for text in converted))
        self.assertFalse(any('not a time' in text for text in converted))

    def test_an_opaque_value_is_left_blank_except_the_account_ids(self):
        def make():
            con = sqlite3.connect(':memory:')
            con.execute(USERINFO)
            con.executemany('INSERT INTO userinfo (id, type, value) VALUES (?, 3, ?)',
                            [(2, 'wxid_example_a_long_account_id_01'), (4, 'Example Name'), (6, '1000000001'),
                             (93, 'ExampleOpaqueValue0123456789abc'), (101, 'Example text value')])
            return con
        headers, rows, _ = run_one('wechat_account', make)
        self.assertEqual(headers, ['Android User', 'Field ID (as stored)', 'Value', 'Account UIN'])
        self.assertEqual([(r[1], r[2]) for r in rows], [(2, 'wxid_example_a_long_account_id_01'), (4, 'Example Name'),
                                                        (6, '1000000001'), (93, ''), (101, 'Example text value')])

    def test_logs_carry_the_type_of_an_error_not_its_text(self):
        with patch.object(weChat, 'logfunc') as log:
            self.assertIsNone(weChat._xml_root('<msg><unclosed>'))
        self.assertEqual(len(log.call_args_list), 1)
        self.assertIn('ParseError', log.call_args[0][0])
        self.assertNotIn('line 1', log.call_args[0][0])


class MomentFieldsTest(unittest.TestCase):
    def test_text_place_coordinates_and_media_count(self):
        content = (pb_bytes(5, b'example post text')
                   + pb_bytes(6, pb_float(1, 121.5) + pb_float(2, 31.25) + pb_bytes(3, b'Example City')
                              + pb_bytes(4, b'Example Place') + pb_bytes(5, b'Example Road'))
                   + pb_bytes(8, pb_bytes(5, pb_bytes(1, b'example_media_1') + pb_int(2, 2))
                              + pb_bytes(5, pb_bytes(1, b'example_media_2') + pb_int(2, 2))))
        self.assertEqual(weChat._moment_fields(content),
                         ('example post text', 31.25, 121.5, 'Example City | Example Place | Example Road', 2))


class ProfilePictureTest(unittest.TestCase):
    """The format of a cached avatar is read by scripts.filetype, not by a list kept here."""

    def test_only_an_image_is_checked_in(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            digest = hashlib.md5(b'wxid_example10').hexdigest()
            folder = root / 'MicroMsg' / account_dir(UIN) / 'avatar' / digest[:2] / digest[2:4]
            folder.mkdir(parents=True)
            png = folder / f'user_hd_{digest}.png'
            png.write_bytes(b'\x89PNG\r\n\x1a\n' + b'\x00' * 32)
            database = str(root / 'MicroMsg' / account_dir(UIN) / 'EnMicroMsg.db')
            found = {os.path.normcase(str(png)): str(png)}
            with patch.object(weChat, 'check_in_media', side_effect=lambda path, name: name):
                self.assertEqual(weChat._avatar(found, database, 'wxid_example10'), png.name)
                png.write_bytes(b'example, not an image' * 4)
                self.assertEqual(weChat._avatar(found, database, 'wxid_example10'), '')


if __name__ == '__main__':
    unittest.main()
