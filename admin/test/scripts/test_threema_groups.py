"""Threema reads groups, distribution lists and distribution list messages of threema4.db.

The table layouts are copied from the public images pixel7a_a14 (Threema database version 97, the owner's
database) and pixel3_a12 (version 66, the second user's older one), where these tables exist with no row; every
value is an invented example. The databases are plaintext SQLite files; the Threema module's key lookup
and SQLCipher open are replaced so they open the plaintext file, and everything else (container pairing,
schema-tolerant selects, body decoding) is the Threema module's own code. The cases are the path patterns (a decoy
beside them), the owner's database under
/data/data and /data/user/0 (read once), a second Android user under /data/user/10 with the older layout (columns
missing, logged), a createdAt written as a number (digit text in the VARCHAR column) and as a date text, a
membership row with no identity (blank) and isActive as stored where the member table has it, exact rows, a
distribution list message with media (decrypted by uid as for Threema - Messages, here not on the device), the
distribution list message files Threema - Media resolves, and a database that does not open (skipped, still
cited).
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import Threema

OWNER_SCHEMA = '''
    CREATE TABLE `contacts` (`identity` VARCHAR ,`publicKey` BLOB ,`firstName` VARCHAR ,`lastName`
    VARCHAR ,`publicNickName` VARCHAR ,`verificationLevel` INTEGER ,`state` VARCHAR DEFAULT 'ACTIVE'
    NOT NULL ,`androidContactId` VARCHAR ,`featureLevel` INTEGER DEFAULT 0 NOT NULL ,`idColorIndex`
    INTEGER ,`avatarExpires` BIGINT,`isWork` TINYINT DEFAULT 0,`type` INT DEFAULT 0,`profilePicBlobID`
    BLOB DEFAULT NULL,`dateCreated` BIGINT DEFAULT 0,"acquaintanceLevel" TINYINT DEFAULT
    0,`isRestored` TINYINT DEFAULT 0,`isArchived` TINYINT DEFAULT 0,`readReceipts` TINYINT DEFAULT
    0,`typingIndicators` TINYINT DEFAULT 0,`forwardSecurityState` TINYINT DEFAULT 0, `lastUpdate`
    INTEGER, `syncState` INTEGER NOT NULL DEFAULT 0,PRIMARY KEY (`identity`) );
    CREATE TABLE `m_group` (`id` INTEGER PRIMARY KEY AUTOINCREMENT , `apiGroupId` VARCHAR , `name`
    VARCHAR , `creatorIdentity` VARCHAR , `createdAt` VARCHAR , `synchronizedAt` BIGINT , `deleted`
    SMALLINT , `isArchived` TINYINT DEFAULT 0, `groupDesc` VARCHAR DEFAULT NULL,
    `changedGroupDescTimestamp` VARCHAR DEFAULT NULL, `lastUpdate` INTEGER, `colorIndex` INTEGER
    DEFAULT 0 NOT NULL);
    CREATE TABLE `group_member` (`id` INTEGER PRIMARY KEY AUTOINCREMENT , `identity` VARCHAR ,
    `groupId` INTEGER );
    CREATE TABLE `distribution_list` (`id` INTEGER PRIMARY KEY AUTOINCREMENT , `name` VARCHAR ,
    `createdAt` VARCHAR, `isArchived` TINYINT DEFAULT 0 , `isHidden` TINYINT DEFAULT 0 , `lastUpdate`
    INTEGER);
    CREATE TABLE `distribution_list_member`(`id` INTEGER PRIMARY KEY AUTOINCREMENT , `identity`
    VARCHAR , `distributionListId` INTEGER , `isActive` SMALLINT NOT NULL);
    CREATE TABLE `distribution_list_message`(`id` INTEGER PRIMARY KEY AUTOINCREMENT ,`uid` VARCHAR
    ,`apiMessageId` VARCHAR ,`distributionListId` INTEGER NOT NULL ,`identity` VARCHAR ,`outbox`
    SMALLINT ,`type` INTEGER ,`correlationId` VARCHAR ,`body` VARCHAR ,`caption` VARCHAR ,`isRead`
    SMALLINT ,`isSaved` SMALLINT ,`isQueued` TINYINT ,`state` VARCHAR ,`postedAtUtc` BIGINT
    ,`createdAtUtc` BIGINT ,`modifiedAtUtc` BIGINT ,`isStatusMessage` SMALLINT ,`quotedMessageId`
    VARCHAR ,`messageContentsType` TINYINT ,`messageFlags` INT ,`deliveredAtUtc` DATETIME ,`readAtUtc`
    DATETIME ,`forwardSecurityMode` TINYINT DEFAULT 0 ,`displayTags` TINYINT DEFAULT 0 , `editedAtUtc`
    DATETIME, `deletedAtUtc` DATETIME);
    INSERT INTO contacts (identity, firstName, lastName, publicNickName)
        VALUES ('AAAA1111', 'Ann', 'Lee', NULL), ('BBBB2222', NULL, NULL, 'bobby');
    INSERT INTO m_group (id, apiGroupId, name, creatorIdentity, createdAt, groupDesc, lastUpdate)
        VALUES (1, 'abc123', 'Hikers', 'AAAA1111', 1700000000000, 'weekend walks', 1700000100000);
    INSERT INTO group_member (identity, groupId) VALUES ('AAAA1111', 1), ('BBBB2222', 1), (NULL, 1);
    INSERT INTO distribution_list (id, name, createdAt) VALUES (7, 'Neighbours', '2023-11-14 10:00:00'),
        (8, 'Cousins', 1700000000000);
    INSERT INTO distribution_list_member (identity, distributionListId, isActive) VALUES ('BBBB2222', 7, 1),
        ('AAAA1111', 7, 0);
    INSERT INTO distribution_list_message (id, uid, distributionListId, outbox, type, body, caption, state,
                                           isRead, createdAtUtc, postedAtUtc)
        VALUES (1, 'u-1', 7, 1, 0, 'see you', NULL, 'STATE_X', 1, 1700000000000, 1700000001000),
               (2, '0a1b2c3d-4e5f-6071-8293-a4b5c6d7e8f9', 7, 1, 1, NULL, 'photo', NULL, 0, 1700000002000, NULL),
               (3, 'u-3', 9, 0, 0, 'hi', NULL, NULL, 0, 1700000003000, NULL);
'''
OLD_SCHEMA = '''
    CREATE TABLE `contacts` (`identity` VARCHAR ,`publicKey` BLOB ,`firstName` VARCHAR ,`lastName`
    VARCHAR ,`publicNickName` VARCHAR ,`verificationLevel` INTEGER ,`state` VARCHAR DEFAULT 'ACTIVE'
    NOT NULL ,`androidContactId` VARCHAR ,`threemaAndroidContactId` VARCHAR ,`isSynchronized` SMALLINT
    DEFAULT 0 ,`featureLevel` INTEGER DEFAULT 0 NOT NULL ,`color` INTEGER ,`avatarExpires`
    BIGINT,`isWork` TINYINT DEFAULT 0,`type` INT DEFAULT 0,`profilePicSent` BIGINT DEFAULT
    0,`dateCreated` BIGINT DEFAULT 0,`isHidden` TINYINT DEFAULT 0,`isRestored` TINYINT DEFAULT
    0,`isArchived` TINYINT DEFAULT 0,`readReceipts` TINYINT DEFAULT 0,`typingIndicators` TINYINT
    DEFAULT 0,PRIMARY KEY (`identity`) );
    CREATE TABLE `m_group` (`id` INTEGER PRIMARY KEY AUTOINCREMENT , `apiGroupId` VARCHAR , `name`
    VARCHAR , `creatorIdentity` VARCHAR , `createdAt` VARCHAR , `synchronizedAt` BIGINT , `deleted`
    SMALLINT , `isArchived` TINYINT DEFAULT 0, `groupKind` INT DEFAULT 0 );
    CREATE TABLE `group_member` (`id` INTEGER PRIMARY KEY AUTOINCREMENT , `identity` VARCHAR ,
    `groupId` INTEGER , `isActive` SMALLINT NOT NULL );
    CREATE TABLE `distribution_list` (`id` INTEGER PRIMARY KEY AUTOINCREMENT , `name` VARCHAR ,
    `createdAt` VARCHAR, `isArchived` TINYINT DEFAULT 0 );
    CREATE TABLE `distribution_list_member`(`id` INTEGER PRIMARY KEY AUTOINCREMENT , `identity`
    VARCHAR , `distributionListId` INTEGER , `isActive` SMALLINT NOT NULL);
    CREATE TABLE `distribution_list_message`(`id` INTEGER PRIMARY KEY AUTOINCREMENT ,`uid` VARCHAR
    ,`apiMessageId` VARCHAR ,`distributionListId` INTEGER NOT NULL ,`identity` VARCHAR ,`outbox`
    SMALLINT ,`type` INTEGER ,`correlationId` VARCHAR ,`body` VARCHAR ,`caption` VARCHAR ,`isRead`
    SMALLINT ,`isSaved` SMALLINT ,`isQueued` TINYINT ,`state` VARCHAR ,`postedAtUtc` BIGINT
    ,`createdAtUtc` BIGINT ,`modifiedAtUtc` BIGINT ,`isStatusMessage` SMALLINT ,`quotedMessageId`
    VARCHAR ,`messageContentsType` TINYINT ,`messageFlags` INT );
    INSERT INTO m_group (id, apiGroupId, name, creatorIdentity, createdAt)
        VALUES (3, 'def456', 'Old', 'CCCC3333', 1600000000000);
    INSERT INTO group_member (identity, groupId, isActive) VALUES (NULL, 3, 1), ('CCCC3333', 3, 0);
'''


class ThreemaGroupsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, schema, package='ch.threema.app'):
        path = self.root / prefix / package / 'databases' / 'threema4.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.executescript(schema)
        con.close()
        return str(path)

    def _run(self, function, paths, unopened=()):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())

        def open_db(path, _key):
            return None if path in unopened else sqlite3.connect(path)

        with mock.patch.object(Threema, '_SQLCIPHER_AVAILABLE', True), \
                mock.patch.object(Threema, '_keys', return_value=[b'key']), \
                mock.patch.object(Threema, '_open_decrypted_db', side_effect=open_db), \
                mock.patch.object(Threema, 'logfunc') as log:
            result = getattr(Threema, function).__wrapped__(context)
        return result, log

    def test_path_patterns_are_anchored_on_the_package(self):
        for key in ('threema_groups', 'threema_distribution_list_messages'):
            patterns = Threema.__artifacts_v2__[key]['paths']
            matches = lambda path, patterns=patterns: any(fnmatch.fnmatch(path, p) for p in patterns)
            self.assertTrue(matches('/data/data/ch.threema.app/databases/threema4.db'), key)
            self.assertTrue(matches('/data/user/10/ch.threema.app.work/databases/threema4.db-wal'), key)
            self.assertTrue(matches('/data/data/ch.threema.app/files/key.dat'), key)
            self.assertFalse(matches('/data/data/com.example.chat/databases/threema4.db'), key)
        messages = Threema.__artifacts_v2__['threema_distribution_list_messages']['paths']
        for media in ('/data/data/ch.threema.app/files/user-data/.message-files/.0123456789abcdef0123456789abcdef',
                      '/sdcard/Android/data/ch.threema.app/files/data/.0123456789abcdef0123456789abcdef_T'):
            self.assertTrue(any(fnmatch.fnmatch(media, p) for p in messages), media)

    def _paths(self):
        owner = self._db('data/data', OWNER_SCHEMA)
        return owner, [owner, self._db('data/user/0', OWNER_SCHEMA), self._db('data/user/10', OLD_SCHEMA)]

    def test_groups_and_lists_owner_views_once_and_second_user(self):
        owner, paths = self._paths()
        (headers, rows, source), log = self._run('threema_groups', paths)

        self.assertEqual(headers[0], ('Created', 'datetime'))
        self.assertEqual(headers[2:6], ('Android User', 'Kind', 'Local ID', 'Group API ID'))
        self.assertEqual(headers[13:], ('Source File',))
        self.assertEqual(len(rows), 4)
        group, distribution, cousins, old = [r[:-1] for r in rows]
        self.assertEqual(str(group[0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(str(group[1])[:19], '2023-11-14 22:15:00')
        # every membership row counts; one with no identity is blank; this layout has no isActive
        self.assertEqual(group[2:], ('0', 'Group', 1, 'abc123', 'Hikers', 'Ann Lee (AAAA1111)', 3, 'Ann Lee (AAAA1111), bobby (BBBB2222), ',
                                     'weekend walks', '', ''))
        self.assertEqual(distribution, (None, None, '0', 'Distribution list', 7, '', 'Neighbours', '', 2,
                                        'bobby (BBBB2222) (isActive 1), Ann Lee (AAAA1111) (isActive 0)', '', '', '2023-11-14 10:00:00'))
        self.assertEqual(str(cousins[0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(cousins[2:], ('0', 'Distribution list', 8, '', 'Cousins', '', 0, '', '', '', ''))
        self.assertEqual(str(old[0])[:19], '2020-09-13 12:26:40')
        self.assertIsNone(old[1])
        self.assertEqual(old[2:], ('10', 'Group', 3, 'def456', 'Old', 'CCCC3333', 2,
                                   ' (isActive 1), CCCC3333 (isActive 0)', '', '', ''))
        self.assertEqual(source.split('\n'), [owner, paths[2]])
        self.assertIn('no lastUpdate, groupDesc, userState', str(log.call_args_list))

    def test_distribution_list_messages(self):
        _owner, paths = self._paths()
        (headers, rows, _), _log = self._run('threema_distribution_list_messages', paths)

        self.assertEqual(headers[27:], ('Source File', 'Conversation Key'))
        self.assertEqual(headers[7:15], ('Direction', 'Sender', 'Message', ('Media', 'media'), 'Android User',
                                         'Distribution List', 'Distribution List ID', 'Message ID'))
        self.assertEqual(len(rows), 3)
        text, image, orphan = [r[:-2] for r in rows]
        self.assertEqual(str(text[0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(text[1:5], (None,) * 4)
        self.assertEqual(str(text[5])[:19], '2023-11-14 22:13:21')
        self.assertIsNone(text[6])
        self.assertEqual(text[7:], ('Sent', 'Local account', 'see you', '', '0', 'Neighbours', 7, 1, 'Text',
                                    'see you', '', None, None, None, None, 'STATE_X', 'Yes',
                                    'Distribution list: Neighbours (#7)', '', None))
        self.assertEqual(image[7:15], ('Sent', 'Local account', 'photo', '', '0', 'Neighbours', 7, 2))
        self.assertEqual((image[15], image[24], image[25]),
                         ('Image', 'Distribution list: Neighbours (#7)', 'Not on device'))
        # a list no longer stored keeps its stored id
        self.assertEqual(orphan[7:15], ('Received', '', 'hi', '', '0', '', 9, 3))
        self.assertEqual(orphan[24], 'Distribution list #9')

    def test_same_list_id_in_personal_and_work_stays_separate(self):
        paths = [self._db('data/data', OWNER_SCHEMA, package)
                 for package in ('ch.threema.app', 'ch.threema.app.work')]
        sources = {pathlib.Path(path).relative_to(self.root).as_posix() for path in paths}
        (_, groups, _), _ = self._run('threema_groups', paths)
        self.assertEqual({r[-1] for r in groups if r[4] == 7}, sources)
        (headers, messages, _), _ = self._run('threema_distribution_list_messages', paths)
        view = Threema.__artifacts_v2__['threema_distribution_list_messages']['data_views']['conversation']
        key = headers.index(view['conversationDiscriminatorColumn'])
        rows = [r for r in messages if r[13] == 7]
        self.assertEqual(len(rows), 4)
        self.assertEqual(len({r[key] for r in rows}), 2)
        self.assertEqual({r[-2] for r in rows}, sources)
        for source in sources:
            self.assertEqual(len({r[key] for r in rows if r[-2] == source}), 1)

    def test_creator_and_sender_keep_the_stored_identity(self):
        path = self._db('data/data', OWNER_SCHEMA + """
            UPDATE contacts SET firstName = 'Ann', lastName = 'Lee', publicNickName = NULL;
            UPDATE distribution_list_message SET identity = 'BBBB2222' WHERE outbox = 0;
        """)
        (_, groups, _), _ = self._run('threema_groups', [path])
        (_, messages, _), _ = self._run('threema_distribution_list_messages', [path])
        self.assertEqual(groups[0][7], 'Ann Lee (AAAA1111)')
        self.assertEqual(messages[-1][7:9], ('Received', 'Ann Lee (BBBB2222)'))

    def test_namesakes_keep_both_membership_ids(self):
        path = self._db('data/data', OWNER_SCHEMA + """
            UPDATE contacts SET firstName = 'Ann', lastName = 'Lee', publicNickName = NULL;
        """)
        (_, groups, _), _ = self._run('threema_groups', [path])
        self.assertIn('Ann Lee (AAAA1111)', groups[0][9])
        self.assertIn('Ann Lee (BBBB2222)', groups[0][9])

    def test_media_resolves_distribution_list_message_files(self):
        owner, _paths = self._paths()
        con = sqlite3.connect(owner)
        con.row_factory = sqlite3.Row
        try:
            with mock.patch.object(Threema, 'logfunc'):
                messages = Threema._media_owners(con.cursor(), {})[0]  # pylint: disable=protected-access
        finally:
            con.close()
        created, belongs, text = messages['0a1b2c3d4e5f60718293a4b5c6d7e8f9']
        self.assertEqual((str(created)[:19], belongs, text),
                         ('2023-11-14 22:13:22', 'Distribution list: Neighbours (#7)', 'photo'))

    def test_a_database_that_does_not_open_is_skipped_and_still_cited(self):
        owner, paths = self._paths()
        (_, rows, source), _log = self._run('threema_groups', paths, unopened=(owner,))
        self.assertEqual([row[2] for row in rows], ['10'])
        self.assertEqual(source.split('\n'), [owner, paths[2]])


if __name__ == '__main__':
    unittest.main()
