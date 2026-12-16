"""Builds synthetic Telethon session files for scripts/artifacts/telethonSessions.py.

Every value is invented: the phone numbers use the 555 fictional range, the names are
placeholders, and each authorisation key and access hash is a fixed marker pattern, so a
test can search every output and log line for it. The CREATE TABLE text is Telethon's own,
from telethon/sessions/sqlite.py at commit dab6bc4d4fc0c7815f6f19c6f643d9f75d2d930c, cut
down to the columns each schema version had according to that file's _upgrade_database.

Run as a script, this module writes the input zips the committed test cases were cut from:

    python admin/test/scripts/telethon_sessions_fixture.py <output folder>
"""
import io
import os
import shutil
import sqlite3
import sys
import tempfile
import zipfile

#: Dummy credentials. Long, distinctive runs so that a leak of any part is found.
AUTH_KEY = bytes.fromhex('a5') * 128 + bytes.fromhex('5a') * 128          # 256 bytes
TMP_AUTH_KEY = bytes.fromhex('c3') * 256
ACCESS_HASH = 7_123_456_789_012_345_678
OTHER_HASH = -6_987_654_321_098_765_432

#: (marked id, access hash, username, phone, name, date) - invented, like everything here.
USER = (5550100001, ACCESS_HASH, 'test_user_one', 15550100001, 'Test User One', 1_767_225_600)
USER_TWO = (5550100002, OTHER_HASH, None, 15550100002, 'Test User Two', 1_767_225_660)
GROUP = (-4000000123, 0, None, None, 'Test Group', 1_767_225_720)
CHANNEL = (-1005550100003, ACCESS_HASH, 'test_channel', None, 'Test Channel', 1_767_225_780)
SELF_MARKER = (0, 5550100001, None, None, None, 1_767_225_840)

UPDATE_DATE = 1_767_222_000
CHANNEL_STATE_DATE = 1_767_229_999

_VERSION = 'CREATE TABLE version (version integer primary key)'
_SENT_FILES = ('CREATE TABLE sent_files (md5_digest blob, file_size integer, type integer, id integer, '
               'hash integer, primary key(md5_digest, file_size, type))')
_UPDATE_STATE = 'CREATE TABLE update_state (id integer primary key, pts integer, qts integer, date integer, seq integer)'

#: version -> (sessions columns, entities columns), as _upgrade_database builds them.
SCHEMAS = {
    4: ('dc_id integer primary key, server_address text, port integer, auth_key blob',
        'id integer primary key, hash integer not null, username text, phone integer, name text'),
    6: ('dc_id integer primary key, server_address text, port integer, auth_key blob, takeout_id integer',
        'id integer primary key, hash integer not null, username text, phone integer, name text'),
    7: ('dc_id integer primary key, server_address text, port integer, auth_key blob, takeout_id integer',
        'id integer primary key, hash integer not null, username text, phone integer, name text, date integer'),
    8: ('dc_id integer primary key, server_address text, port integer, auth_key blob, takeout_id integer, '
        'tmp_auth_key blob',
        'id integer primary key, hash integer not null, username text, phone integer, name text, date integer'),
}


def _fill(con, version, entities, sessions, update_date, channel_state_date):
    session_columns, entity_columns = SCHEMAS[version]
    con.execute(_VERSION)
    con.execute(f'CREATE TABLE sessions ({session_columns})')
    con.execute(f'CREATE TABLE entities ({entity_columns})')
    con.execute(_SENT_FILES)
    con.execute(_UPDATE_STATE)
    con.execute('INSERT INTO version VALUES (?)', (version,))
    for row in sessions:
        width = session_columns.count(',') + 1
        con.execute(f'INSERT INTO sessions VALUES ({",".join("?" * width)})', row[:width])
    for entity in entities:
        width = entity_columns.count(',') + 1
        con.execute(f'INSERT INTO entities VALUES ({",".join("?" * width)})', entity[:width])
    if update_date is not None:
        con.execute('INSERT INTO update_state VALUES (0, 100, 5, ?, 7)', (update_date,))
    if channel_state_date is not None:
        con.execute('INSERT INTO update_state VALUES (5550100003, 42, 0, ?, 0)', (channel_state_date,))


def default_session(version=8, dc_id=2, tmp_key=TMP_AUTH_KEY, takeout_id=None, port=443):
    """One sessions row; make_session drops the columns past the schema version's width."""
    del version  # kept so a call names the schema the row is for
    return (dc_id, f'192.0.2.{dc_id}', port, AUTH_KEY, takeout_id, tmp_key)


def make_session(path, version=8, entities=(USER, GROUP, CHANNEL, SELF_MARKER), sessions=None,
                 update_date=UPDATE_DATE, channel_state_date=CHANNEL_STATE_DATE):
    """Write a Telethon session database in rollback-journal mode to path."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    if sessions is None:
        sessions = [default_session(version)]
    con = sqlite3.connect(path)
    try:
        _fill(con, version, entities, sessions, update_date, channel_state_date)
        con.commit()
    finally:
        con.close()


#: Files whose names contain "session" but are not Telethon sessions or their sidecars.
#: Shaped like names seen on devices (rate limiter state, shared preferences), invented here.
UNRELATED_NAMES = (
    'Api2.sessionless.ratelimiter',
    'DefaultUpdaterSession.sessionless.ratelimiter',
    'im.keyValueStore.session_pref_file.xml',
    'session.json',
    'user_session.db',
    'backup.session.bak',
    'login.sessions',
    'cache.session_store',
    'sessionstore.jsonlz4',
)


def write_unrelated(folder):
    """Write every UNRELATED_NAMES file into folder; returns their paths."""
    os.makedirs(folder, exist_ok=True)
    paths = []
    for name in UNRELATED_NAMES:
        path = os.path.join(folder, name)
        with open(path, 'wb') as handle:
            handle.write(b'placeholder, not a database')
        paths.append(path)
    return paths


def make_journal_session(path):
    """Write a schema 8 session beside a hot rollback journal.

    USER and filler sent_files rows are committed. A later transaction renames USER and
    rewrites sent_files with a small page cache, so SQLite spills changed pages into the
    database file before the transaction ends; the database and its journal are copied
    then. Read alone, the copy shows the uncommitted name; rolled back, the committed one.
    """
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    work = tempfile.mkdtemp(prefix='telethon_fixture_')
    try:
        live = os.path.join(work, 'live.session')
        con = sqlite3.connect(live, isolation_level=None)
        try:
            con.execute('PRAGMA journal_mode=DELETE')
            con.execute('PRAGMA cache_size=10')
            con.execute('PRAGMA cache_spill=1')
            con.execute('BEGIN')
            _fill(con, 8, (USER,), [default_session(8)], UPDATE_DATE, None)
            for index in range(400):
                con.execute('INSERT INTO sent_files VALUES (?,?,?,?,?)',
                            (bytes([index % 256]) * 16 + index.to_bytes(4, 'big'), index, 1, index, 0))
            con.execute('COMMIT')
            con.execute('BEGIN')
            con.execute("UPDATE entities SET name = 'Uncommitted Rename'")
            for index in range(400, 450):
                con.execute('INSERT INTO sent_files VALUES (?,?,?,?,?)',
                            (bytes([index % 256]) * 300 + index.to_bytes(4, 'big'), index, 1, index, 0))
            shutil.copyfile(live, path)
            shutil.copyfile(live + '-journal', path + '-journal')
            con.execute('ROLLBACK')
        finally:
            con.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def journal_session_bytes():
    """(database bytes, -journal bytes) of make_journal_session."""
    work = tempfile.mkdtemp(prefix='telethon_fixture_')
    try:
        path = os.path.join(work, 'x.session')
        make_journal_session(path)
        return file_bytes(path), file_bytes(path + '-journal')
    finally:
        shutil.rmtree(work, ignore_errors=True)


def make_wal_session(path, entities_in_wal=(USER_TWO,)):
    """Write a schema 8 session whose last transaction is only in path-wal.

    The -wal is copied while the writer still holds the database open with automatic
    checkpoints off, so the copy keeps committed frames the main file does not hold.
    """
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    work = tempfile.mkdtemp(prefix='telethon_fixture_')
    try:
        live = os.path.join(work, 'live.session')
        con = sqlite3.connect(live)
        try:
            con.execute('PRAGMA journal_mode=WAL')
            con.execute('PRAGMA wal_autocheckpoint=0')
            _fill(con, 8, (USER,), [default_session(8)], UPDATE_DATE, None)
            con.commit()
            con.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            for entity in entities_in_wal:
                con.execute('INSERT INTO entities VALUES (?,?,?,?,?,?)', entity)
            con.commit()
            shutil.copyfile(live, path)
            shutil.copyfile(live + '-wal', path + '-wal')
            shutil.copyfile(live + '-shm', path + '-shm')
        finally:
            con.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def unrelated_sqlite(path):
    """A SQLite .session that is not Telethon's (another program's)."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE cookies (name text, value text)')
    con.execute("INSERT INTO cookies VALUES ('placeholder', 'placeholder')")
    con.commit()
    con.close()


def file_bytes(path):
    with open(path, 'rb') as handle:
        return handle.read()


def build_zip(members):
    """A zip, as bytes, of (name, bytes) members, deflated."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in members:
            archive.writestr(name, data)
    return buffer.getvalue()


def session_bytes(version=8, **kwargs):
    work = tempfile.mkdtemp(prefix='telethon_fixture_')
    try:
        path = os.path.join(work, 'x.session')
        make_session(path, version, **kwargs)
        return file_bytes(path)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def wal_session_bytes(with_shm=False):
    """(database bytes, -wal bytes[, -shm bytes]) of make_wal_session."""
    work = tempfile.mkdtemp(prefix='telethon_fixture_')
    try:
        path = os.path.join(work, 'x.session')
        make_wal_session(path)
        found = (file_bytes(path), file_bytes(path + '-wal'))
        return found + (file_bytes(path + '-shm'),) if with_shm else found
    finally:
        shutil.rmtree(work, ignore_errors=True)


TERMUX_HOME = 'data/data/com.termux/files/home'
DOWNLOADS = 'data/media/0/Download'
TELEGRAM_FILES = 'data/media/0/Android/data/org.telegram.messenger/files/Telegram/Telegram Files'
TELEGRAM_DOCUMENTS = 'data/media/0/Android/data/org.telegram.messenger/files/Telegram/Telegram Documents'


def write_case_inputs(out_dir):
    """Write the two input zips the committed test cases were made from."""
    os.makedirs(out_dir, exist_ok=True)
    work = tempfile.mkdtemp(prefix='telethon_fixture_')
    try:
        # Case 1: sessions of three schema versions, standalone and zipped, one in WAL mode.
        root = os.path.join(work, 'mixed')
        make_session(os.path.join(root, TERMUX_HOME, '15550100001.session'), 8,
                     sessions=[default_session(8, takeout_id=5550199999)])
        make_wal_session(os.path.join(root, TERMUX_HOME, 'walbot.session'))
        make_session(os.path.join(root, DOWNLOADS, 'oldbot.session'), 6,
                     entities=(USER[:5], USER_TWO[:5]), sessions=[(4, '192.0.2.4', 80, b'', None)],
                     update_date=UPDATE_DATE + 3600)
        unrelated_sqlite(os.path.join(root, DOWNLOADS, 'browser.session'))
        make_journal_session(os.path.join(root, DOWNLOADS, 'midwrite.session'))
        with open(os.path.join(root, DOWNLOADS, 'orphan.session-wal'), 'wb') as handle:
            handle.write(b'a sidecar whose database is not here')
        write_unrelated(os.path.join(root, TERMUX_HOME, 'files'))
        write_unrelated(os.path.join(root, DOWNLOADS, 'misc'))
        db, wal, shm = wal_session_bytes(with_shm=True)
        journal_db, journal = journal_session_bytes()
        bundle = build_zip([
            ('15550100009.session', session_bytes(4, entities=(USER[:5], CHANNEL[:5]),
                                                  sessions=[default_session(4, dc_id=1)])),
            ('tdata/15550100009.session', session_bytes(8, entities=(USER,), update_date=None,
                                                        sessions=[default_session(8, tmp_key=b'')])),
            ('walcopy.session', db),
            ('walcopy.session-wal', wal),
            ('walcopy.session-shm', shm),
            ('midwrite.session', journal_db),
            ('midwrite.session-journal', journal),
            ('Api2.sessionless.ratelimiter', b'placeholder'),
            ('notes.session', b'not a database, only text'),
            ('readme.txt', b'placeholder'),
        ])
        os.makedirs(os.path.join(root, TELEGRAM_FILES), exist_ok=True)
        with open(os.path.join(root, TELEGRAM_FILES, '15550100009.zip'), 'wb') as handle:
            handle.write(bundle)
        # The same kind of bundle saved as a document, and one in Download, which is not opened.
        documents = build_zip([('15550100007/15550100007.session',
                                session_bytes(7, entities=(USER, CHANNEL), sessions=[default_session(7, dc_id=3)]))])
        os.makedirs(os.path.join(root, TELEGRAM_DOCUMENTS), exist_ok=True)
        with open(os.path.join(root, TELEGRAM_DOCUMENTS, '15550100007.zip'), 'wb') as handle:
            handle.write(documents)
        with open(os.path.join(root, DOWNLOADS, '15550100007.zip'), 'wb') as handle:
            handle.write(documents)
        _zip_tree(root, os.path.join(out_dir, 'synthetic_telethon_mixed.zip'))

        # Case 2: files that must be passed over without stopping the run, beside one good session.
        root = os.path.join(work, 'invalid')
        valid = session_bytes(8, entities=(), sessions=[], update_date=None, channel_state_date=None)
        os.makedirs(os.path.join(root, DOWNLOADS), exist_ok=True)
        with open(os.path.join(root, DOWNLOADS, 'empty.session'), 'wb') as handle:
            handle.write(valid)
        make_session(os.path.join(root, DOWNLOADS, 'good.session'), 8,
                     sessions=[default_session(8, dc_id=5, takeout_id=5550188888)])
        with open(os.path.join(root, DOWNLOADS, 'truncated.session'), 'wb') as handle:
            handle.write(session_bytes(8)[:1500])
        with open(os.path.join(root, DOWNLOADS, 'random.session'), 'wb') as handle:
            handle.write(bytes((index * 37 + 11) % 256 for index in range(4096)))
        os.makedirs(os.path.join(root, TELEGRAM_FILES), exist_ok=True)
        with open(os.path.join(root, TELEGRAM_FILES, 'broken.zip'), 'wb') as handle:
            handle.write(b'PK\x03\x04' + bytes(60))
        truncated_zip = build_zip([('cut.session', session_bytes(8))])
        with open(os.path.join(root, TELEGRAM_FILES, 'cut.zip'), 'wb') as handle:
            handle.write(truncated_zip[:len(truncated_zip) // 2])
        _zip_tree(root, os.path.join(out_dir, 'synthetic_telethon_invalid.zip'))
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _zip_tree(root, out_path):
    with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for folder, _dirs, files in sorted(os.walk(root)):
            for name in sorted(files):
                full = os.path.join(folder, name)
                archive.write(full, os.path.relpath(full, root).replace(os.sep, '/'))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    write_case_inputs(sys.argv[1])
