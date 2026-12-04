"""WeChat - Messages names the group member who sent a row and reads group system messages.

Structure copied from one seen on a private sample (the message, voiceinfo, userinfo and rcontact tables, the group
prefix, the appmsg document and the sysmsgtemplate document with a titled link); every value replaced with an
example value. The members of a link (memberlist) are not in what was seen: that layout is the one the module
reads, written here with example values. Plain sqlite3 stands in for the decrypted EnMicroMsg.db."""
import sqlite3
import unittest
import xml.etree.ElementTree as ET
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import weChat as module

DB_PATH = 'data/data/com.tencent.mm/MicroMsg/0123456789abcdef0123456789abcdef/EnMicroMsg.db'
T0 = 1700000000000

MESSAGE = """CREATE TABLE message ( msgId INTEGER PRIMARY KEY, msgSvrId INTEGER , type INT, status INT, isSend INT, isShowTimer INTEGER, createTime INTEGER, talker TEXT, content TEXT, imgPath TEXT, reserved TEXT, lvbuffer BLOB, transContent TEXT,transBrandWording TEXT ,talkerId INTEGER, bizClientMsgId TEXT, bizChatId INTEGER DEFAULT -1, bizChatUserId TEXT, msgSeq INTEGER, flag INT, solitaireFoldInfo BLOB, historyId TEXT)"""
VOICEINFO = """CREATE TABLE voiceinfo ( FileName TEXT PRIMARY KEY, User TEXT, MsgId INT, NetOffset INT, FileNowSize INT, TotalLen INT, Status INT, CreateTime INT, LastModifyTime INT, ClientId TEXT, VoiceLength INT, MsgLocalId INT, Human TEXT, reserved1 INT, reserved2 TEXT, MsgSource TEXT, MsgFlag INT, MsgSeq INT, MasterBufId INT, checksum INT DEFAULT 0, VoiceFlag INT DEFAULT 0, VoiceInfoExt BLOB )"""
USERINFO = """CREATE TABLE userinfo ( id INTEGER PRIMARY KEY, type INT, value TEXT )"""
RCONTACT = """CREATE TABLE rcontact (  username TEXT default ''  PRIMARY KEY ,  alias TEXT default '' ,  conRemark TEXT default '' ,  domainList TEXT default '' ,  nickname TEXT default '' ,  pyInitial TEXT default '' ,  quanPin TEXT default '' ,  showHead INTEGER default '0' ,  type INTEGER default '0' ,  uiType LONG default '0' ,  weiboFlag INTEGER default '0' ,  weiboNickname TEXT default '' ,  conRemarkPYFull TEXT default '' ,  conRemarkPYShort TEXT default '' ,  lvbuff BLOB,  verifyFlag INTEGER default '0' ,  encryptUsername TEXT default '' ,  chatroomFlag INTEGER,  deleteFlag INTEGER default '0' ,  contactLabelIds TEXT default '' ,  descWordingId TEXT default '' ,  openImAppid TEXT,  sourceExtInfo TEXT,  ticket TEXT default '' ,  usernameFlag LONG default '0' ,  contactExtra BLOB,  createTime LONG default '0' )"""

TEMPLATE = ('<sysmsg type="sysmsgtemplate"><sysmsgtemplate><content_template type="tmpl_type_profile">'
            '<plain></plain><template><![CDATA["$username$" invited $names$ to the group chat $gone$]]>'
            '</template><link_list>'
            '<link name="username" type="link_profile"><memberlist>'
            '<member><username>wxid_example01</username><nickname>Example Alice</nickname></member>'
            '</memberlist></link>'
            '<link name="names" type="link_profile"><memberlist>'
            '<member><username>wxid_example03</username><nickname>Example Carol</nickname></member>'
            '<member><username>wxid_example04</username></member>'
            '</memberlist><separator>; </separator></link>'
            '</link_list></content_template></sysmsgtemplate></sysmsg>')

APPMSG = ('wxid_example01:\n<msg><appmsg appid="" sdkver="0"><title>Example Title</title><des>Example text</des>'
          '<action>example</action><type>5</type><url>https://example.com/a</url></appmsg></msg>')

MESSAGES = [
    # msgId, isSend, talker, type, content
    (1, 0, 'example1000000001@chatroom', 1, 'wxid_example01:\nexample group text'),
    (2, 1, 'example1000000001@chatroom', 1, 'example outgoing text'),
    (3, 0, 'wxid_example02', 1, 'example private text'),
    (4, 0, 'example1000000001@chatroom', 10002, TEMPLATE),
    (5, 0, 'example1000000001@chatroom', 49, APPMSG),
    (6, 0, 'wxid_example09', 1, 'example stranger text'),
]


def database():
    connection = sqlite3.connect(':memory:')
    for statement in (MESSAGE, VOICEINFO, USERINFO, RCONTACT):
        connection.execute(statement)
    connection.executemany(
        'INSERT INTO rcontact (username, alias, nickname, conRemark, type, verifyFlag, createTime) '
        'VALUES (?, ?, ?, ?, ?, ?, ?)',
        [('wxid_example01', '', 'Example Alice nick', 'Example Alice R', 1, 0, 0),
         ('wxid_example02', '', 'Example Bob', '', 1, 0, 0),
         ('example1000000001@chatroom', '', 'Example Team', '', 2, 0, 0)])
    for msg_id, is_send, talker, kind, content in MESSAGES:
        connection.execute(
            'INSERT INTO message (msgId, type, status, isSend, createTime, talker, content) '
            'VALUES (?, ?, ?, ?, ?, ?, ?)', (msg_id, kind, 3, is_send, T0 + msg_id * 1000, talker, content))
    return connection


def run():
    context = SimpleNamespace(get_files_found=lambda: [], get_relative_path=lambda path: path)
    with mock.patch.object(module, 'unique_files', return_value=[]), \
            mock.patch.object(module, '_connections',
                              side_effect=lambda _: iter([(database(), '1', DB_PATH)])):
        return module.wechat_messages.__wrapped__(context)


def names(headers):
    return [h[0] if isinstance(h, tuple) else h for h in headers]


class WeChatGroupSenderTest(unittest.TestCase):

    def setUp(self):
        headers, rows, self.source = run()
        self.headers = names(headers)
        col = {name: i for i, name in enumerate(self.headers)}
        self.rows = {row[col['Message ID']]: {name: row[i] for name, i in col.items()} for row in rows}
        self.widths = {len(row) for row in rows}

    def test_conversation_columns_lead_the_row(self):
        self.assertEqual(self.headers[:9], ['Message Time', 'Android User', 'Direction', 'Sender',
                                            'Conversation Name', 'Message', 'Media', 'Talker', 'Sender ID'])
        self.assertEqual(self.widths, {len(self.headers)})
        self.assertEqual(self.source, DB_PATH)

    def test_the_android_user_follows_the_time(self):
        self.assertEqual({row['Android User'] for row in self.rows.values()}, {'0'})

    def test_a_received_group_row_names_its_member(self):
        row = self.rows[1]
        self.assertEqual((row['Sender'], row['Sender ID'], row['Conversation Name'], row['Talker']),
                         ('Example Alice R', 'wxid_example01', 'Example Team', 'example1000000001@chatroom'))
        self.assertEqual(row['Message'], 'example group text')
        self.assertEqual(row['Content (as stored)'], 'wxid_example01:\nexample group text')

    def test_a_sent_row_has_no_sender(self):
        row = self.rows[2]
        self.assertEqual((row['Direction'], row['Sender'], row['Sender ID'], row['Message']),
                         ('Outgoing', '', '', 'example outgoing text'))

    def test_a_private_row_is_sent_by_its_talker(self):
        self.assertEqual((self.rows[3]['Sender'], self.rows[3]['Sender ID'],
                          self.rows[3]['Conversation Name']), ('Example Bob', 'wxid_example02', 'Example Bob'))
        # No rcontact row: the id stands in for the name.
        self.assertEqual((self.rows[6]['Sender'], self.rows[6]['Conversation Name']),
                         ('wxid_example09', 'wxid_example09'))

    def test_a_group_document_is_read_after_the_member_prefix(self):
        row = self.rows[5]
        self.assertEqual((row['Sender ID'], row['Message'], row['Content Element'], row['Link']),
                         ('wxid_example01', 'Example Title - Example text', 'appmsg', 'https://example.com/a'))

    def test_a_group_system_message_reads_its_template(self):
        row = self.rows[4]
        self.assertEqual(row['Content Element'], 'sysmsgtemplate')
        # nickname, else username; the link's own separator; an unknown $name$ stays.
        self.assertEqual(row['Message'], '"Example Alice" invited Example Carol; wxid_example04 to the group chat $gone$')
        self.assertEqual(row['Sender ID'], 'example1000000001@chatroom')

    def test_a_link_without_members_gives_its_title(self):
        root = ET.fromstring('<sysmsg><sysmsgtemplate><content_template><template>$a$ pinned</template>'
                             '<link_list><link name="a" type="link_plain"><title>Example message</title></link>'
                             '</link_list></content_template></sysmsgtemplate></sysmsg>')
        self.assertEqual(module._template_text(root), 'Example message pinned')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
