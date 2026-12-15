"""Telethon session files (``<name>.session``).

Telethon, the Python Telegram client library, keeps a signed-in account in a
SQLite file named ``<session>.session``. Its schema is defined in Telethon's
sessions/sqlite.py, read at commit dab6bc4d4fc0c7815f6f19c6f643d9f75d2d930c
(v1 branch, after release v1.42.0):
https://github.com/LonamiWebs/Telethon/blob/dab6bc4d4fc0c7815f6f19c6f643d9f75d2d930c/telethon/sessions/sqlite.py#L73-L112
The tables are ``version``, ``sessions`` (data centre, address, port,
authorisation key, takeout id and, from schema 8, a temporary authorisation
key), ``entities`` (users, groups and channels the client resolved, with their
access hash), ``sent_files`` and ``update_state``. Columns were added between
schema versions (L124-L162 there): ``update_state`` in 4, ``sessions.takeout_id``
in 5, ``entities.date`` in 7 and ``sessions.tmp_auth_key`` in 8. Columns are
looked up with PRAGMA table_info, so a column a file lacks is reported blank.

The file holds the account's authorisation key, which is enough to act as that
account. No query selects either key or any entity access hash, so none reaches
a row, the source path or a log line: the queries ask SQLite only for each key's
type and length. (Reading a zip member, or a session with a hot journal, does
hold the whole database, keys included, in memory while it is opened.)

Sessions are read from ``.session`` files anywhere in the extraction, and from
``.session`` members of zips under a ``Telegram/Telegram Files`` or
``Telegram/Telegram Documents`` folder, the folders Telegram clients saved such
zips in on the real extractions this parser was checked against (the paths
only are recorded here; nothing from them is in this repository). Other zips,
those in ``Download`` among them, are not opened. A zip member is read
into memory (at most 64 MiB) and opened with sqlite3 deserialize, so no copy of
it is written to disk; a ``-wal`` member beside it is applied in memory, up to
its last committed transaction whose salts and checksums verify. The rebuilt
database is held to the same 64 MiB. A zip may hold several entries of one
name: each is read. A session whose -wal or journal exists but cannot be read,
or cannot be matched to it alone, is logged and not read, since its main file
alone may hold uncommitted or stale content.

The paths match a session's ``-wal``, ``-shm`` and ``-journal`` only so that the
seeker stages them beside it; a sidecar is never opened on its own. SQLite
reads a staged file's ``-wal`` and ``-shm`` through the database. A hot
rollback journal makes a read-only open fail, so a session with one, staged
or in a zip, is read in memory with the journal rolled back the way SQLite
would roll it back (https://www.sqlite.org/fileformat2.html#the_rollback_journal).
A hot journal whose first header is cut short or invalid, or with a record that
is missing or fails its checksum, is not played back in part: that session is
logged and not read. A -wal whose page size is not the database's is not applied
and its session is not read.
A zip's ``-shm`` member is not needed to apply its ``-wal`` and is not read.
"""

__artifacts_v2__ = {
    "get_telethon_sessions": {
        "name": "Telethon - Sessions",
        "description": "Telethon session files: the Telegram data centre address and port each names, "
                       "and the type and length of its authorisation keys",
        "author": "@prcharan592",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the sessions table of each Telethon session found: files named "
                 "*.session anywhere in the extraction, and .session members of zips under a Telegram/Telegram Files or "
                 "Telegram/Telegram Documents folder (Source File names a zip member as <zip>!/<member>; when a "
                 "zip holds several entries of one name, each is read and named <zip>!/<member> (zip entry N), N "
                 "being its position in the zip). A .session file is read only when "
                 "it is a SQLite database holding both a sessions and an entities table; other programs also "
                 "use the extension. Auth Key Status and Temp Auth Key Status give only the stored value's type "
                 "and length in bytes: neither key is copied into the report, and entity access hashes are "
                 "not read. In Telethon's source (sessions/sqlite.py at commit "
                 "dab6bc4d4fc0c7815f6f19c6f643d9f75d2d930c, _update_session_table) an empty key is written as a "
                 "zero-length blob, and the temporary key is written only when the client is created with "
                 "store_tmp_auth_key_on_disk; 'column absent' means the file's schema predates the column. "
                 "Update State Date is the date column of the update_state row with id 0, which Telethon "
                 "writes from its account-wide update state (client/telegrambaseclient.py, "
                 "_save_states_and_entities, same commit); the rows for channels are not used, because that "
                 "code writes the time of saving into them. Schema Version is the value in the version table. "
                 "Schema 8 (tmp_auth_key) is on Telethon's v1 branch after its latest tagged release, v1.42.0, "
                 "which writes schema 7. "
                 "Entities Cached counts the rows of the entities table. A session file whose sessions "
                 "table is empty gives one row with Auth Key Status 'no row in sessions table', and one whose sessions "
                 "table cannot be read one row with 'sessions table "
                 "could not be read', its entities still listed. A stored text value that is not valid UTF-8 "
                 "is shown with U+FFFD in place of the bytes that do not decode, and the run log counts such values "
                 "without quoting them; the other values of its row and session are unaffected. A -wal whose format version is not 3007000, or whose "
                 "page size is not the database's, is not replayed and its session is not read. A session is "
                 "logged and not read when its -wal or journal would make it larger than 64 MiB, when its -wal "
                 "or journal exists but cannot be read, when it has both a non-empty -wal and a hot rollback journal "
                 "(which recovery applies cannot be established), or when a zip holds more than one entry of its name or "
                 "its sidecar's name so that the sidecar cannot be matched to it: its main file alone could show "
                 "a transaction that never committed, or miss one that did. A zip member over 64 MiB, an encrypted "
                 "or unsupported-compression member, and a database SQLite cannot read are logged and left "
                 "out. Zips elsewhere, in Download among them, are not opened. Files are found the way ALEAPP's "
                 "seekers match Android evidence, case for case: "
                 "Telethon's sqlite.py appends a lower-case .session to any session name that does not "
                 "already end in it, so a file renamed afterwards to .SESSION is not found; "
                 "member names inside a zip are compared whatever their case, and a member's -wal or -journal "
                 "is its exact name followed by the suffix in any case. "
                 "A session's -wal, -shm and -journal are matched only so they are staged beside it; "
                 "none is read on its own, and one without its database is logged and passed over. A hot "
                 "rollback journal (staged or in a zip) is rolled back in memory as SQLite would roll it back, and, "
                 "as in scripts/sqlite_journal.py, the result is read only if it passes SQLite's integrity check, "
                 "otherwise the file as found if that passes, and otherwise the session is not read. A journal "
                 "whose first header is cut short or invalid, or with a record that is missing, names page 0 or fails "
                 "its checksum, is not played back in part: "
                 "the session is logged and not read, as the pages after that record may hold an uncommitted "
                 "change. The run "
                 "log says which state was read, and a rolled-back read is the state before the unfinished "
                 "write only when the journal belongs to that write. A -wal in a zip is applied in memory. Validation boundary: built from "
                 "Telethon's source; run on synthetic databases (schemas 4, 6, 7 and 8) and on two real "
                 "extractions whose sessions were all schema 7 files inside zips, with no -wal or -journal. On "
                 "those, Port, Auth Key Status, Temp Auth Key Status and Schema Version each held one value "
                 "on every row, and Takeout ID was empty on every row; WAL and journal handling and the other "
                 "schemas are covered by the synthetic databases only.",
        "paths": ('*.session', '*.session-wal', '*.session-shm', '*.session-journal',
                  '*/Telegram/Telegram Files/*.zip', '*/Telegram/Telegram Documents/*.zip'),
        "output_types": "standard",
        "artifact_icon": "key",
    },
    "get_telethon_entities": {
        "name": "Telethon - Entities",
        "description": "Rows of the entities table of Telethon session files (the users, groups and channels "
                       "the client resolved), with the session that holds each",
        "author": "@prcharan592",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the entities table of each Telethon session found, read from the same "
                 "files as Telethon - Sessions. An entity cached by several sessions is listed once per "
                 "session, and Session Name and Source File say which. A session whose entity rows cannot be "
                 "read is logged and its entities are left out; its "
                 "Telethon - Sessions row is kept. A stored text value that is not valid UTF-8 is shown with "
                 "U+FFFD in place of the bytes that do not decode; the row and the session's other rows are kept. Rows are entities the client "
                 "resolved, not a contact list. The access hash column is not read. Entity ID is the marked id "
                 "as stored; Entity Kind is derived from it as Telethon's utils.resolve_id does (commit "
                 "dab6bc4d4fc0c7815f6f19c6f643d9f75d2d930c): zero or more is a user, below -1000000000000 a "
                 "channel, otherwise a basic group. Telethon's _save_states_and_entities (same commit) writes "
                 "a row with id 0 as a marker for the signed-in account itself, so id 0 is reported as "
                 "'own account marker'; that code is first in release tag v1.28.0, so files written by "
                 "earlier releases do not have the row. Username is lower-cased by Telethon before it is stored. Cached At "
                 "is the date column, which Telethon sets to the clock of the computer running it each time "
                 "it writes the row (process_entities, insert or replace), so an earlier time is not kept; "
                 "it is blank for files whose schema predates the column (before 7). Telethon's upgrade to "
                 "schema 6 deleted every cached entity. Validation boundary: built from Telethon's source; run on "
                 "synthetic databases and on two real extractions (schema 7 sessions inside zips, with users, "
                 "channels and the id 0 marker but no basic groups).",
        "paths": ('*.session', '*.session-wal', '*.session-shm', '*.session-journal',
                  '*/Telegram/Telegram Files/*.zip', '*/Telegram/Telegram Documents/*.zip'),
        "output_types": "standard",
        "artifact_icon": "users",
    },
}

import math
import os
import sqlite3
import struct
import zipfile
import zlib
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, is_sqlite_sidecar, logfunc, open_sqlite_db_readonly
from scripts.sqlite_journal import integrity_ok

_SQLITE_HEADER = b'SQLite format 3\x00'
_SESSION_SUFFIX = '.session'
#: A session file is tens of KB. Nothing near this size is one, and a member
#: is held in memory whole, so the bound also caps what one member costs.
MAX_MEMBER_BYTES = 64 * 1024 * 1024
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# What reading a zip member can raise: a damaged archive (BadZipFile, EOFError, and
# each codec's own error: zlib.error for deflate, OSError for bzip2, LZMAError for
# LZMA and, from Python 3.14, ZstdError for Zstandard), an encrypted member
# (RuntimeError), a compression method zipfile does not implement
# (NotImplementedError), and I/O or argument errors.
_ZIP_ERRORS = [zipfile.BadZipFile, zlib.error, EOFError, OSError, RuntimeError,
               NotImplementedError, ValueError]
try:
    import lzma
    _ZIP_ERRORS.append(lzma.LZMAError)
except ImportError:  # Python built without lzma: zipfile cannot read LZMA members either
    pass
try:
    from compression import zstd  # Python 3.14 and later
    _ZIP_ERRORS.append(zstd.ZstdError)
except ImportError:
    pass
_ZIP_ERRORS = tuple(_ZIP_ERRORS)

_JOURNAL_MAGIC = bytes.fromhex('d9d505f920a163d7')
_JOURNAL_SUFFIX = '-journal'

_WAL_MAGIC = (0x377F0682, 0x377F0683)
_WAL_FORMAT = 3007000  # the only WAL format version SQLite writes and reads

# A non-empty -wal beside a hot journal: which recovery applies cannot be established
# from the files, and a stale journal over committed WAL pages can still look sound.
_COMPETING = ('Telethon: {where} not read: it has both a -wal and a hot rollback journal, so which recovery '
              'applies cannot be established')
_WAL_HEADER = 32
_WAL_FRAME_HEADER = 24

# Column -> SQL that reads it, per table. A credential column is only ever selected
# through typeof() and length(), so no query returns its value.
_SESSION_COLUMNS = (
    ('dc_id', '"dc_id", typeof("dc_id")'),
    ('server_address', '"server_address", typeof("server_address")'),
    ('port', '"port", typeof("port")'),
    ('takeout_id', '"takeout_id", typeof("takeout_id")'),
    ('auth_key', 'typeof("auth_key"), length(CAST("auth_key" AS BLOB))'),
    ('tmp_auth_key', 'typeof("tmp_auth_key"), length(CAST("tmp_auth_key" AS BLOB))'),
)
_ENTITY_COLUMNS = ('id', 'name', 'username', 'phone', 'date')


def _utc(value):
    """A stored Unix time in seconds as a UTC datetime, or '' when there is none."""
    if value is None or isinstance(value, (bytes, bytearray)):
        return ''
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return ''
    if not math.isfinite(seconds) or seconds <= 0:
        return ''
    try:
        return _EPOCH + timedelta(seconds=int(seconds))
    except OverflowError:
        return ''


def _key_status(present, kind, length):
    """What a credential column holds, without its value."""
    if not present:
        return 'column absent'
    if kind == 'null':
        return 'NULL'
    if not length:
        return 'empty (0 bytes)'
    if kind == 'blob':
        return f'present ({length} bytes)'
    return f'present ({kind}, {length} bytes)'


def _entity_kind(entity_id):
    """The peer type a marked id names, as Telethon's utils.resolve_id derives it."""
    if isinstance(entity_id, bool) or not isinstance(entity_id, int):
        return ''
    if entity_id == 0:
        return 'own account marker'
    if entity_id > 0:
        return 'user'
    return 'channel' if -entity_id > 1000000000000 else 'group'


def _columns(cursor, table):
    return {row[1].lower() for row in cursor.execute(f'PRAGMA table_info("{table}")')}


def _read_session(db, where):
    """What one database holds, or None when it is not a Telethon session.

    Every query names its columns; a column the schema lacks reads as NULL.
    """
    cursor = db.cursor()
    try:
        tables = {row[0].lower() for row in cursor.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")}
        if not {'sessions', 'entities'} <= tables:
            return None
        session_columns = _columns(cursor, 'sessions')
        entity_columns = _columns(cursor, 'entities')
        if 'dc_id' not in session_columns or 'id' not in entity_columns:
            return None
    except sqlite3.Error as error:
        logfunc(f'Telethon: could not read {where}: {_error_text(error)}')
        return None
    finally:
        cursor.close()
    # The session fields, the summary values and the entity rows are each read apart, so an
    # error in one cannot take the others with it; text is decoded value by value.
    # A part that could not be read is None.
    sessions = None
    cursor = db.cursor()
    try:
        select = []
        for name, sql in _SESSION_COLUMNS:
            if name in session_columns:
                select.append(sql)
            else:
                select.append('NULL, NULL')
        sessions = []
        rows = _fetch_text_as_bytes(db, f'SELECT {", ".join(select)} FROM sessions ORDER BY "dc_id"')
        rows, damaged = _decode_rows(rows, 4)
        if damaged:
            logfunc(f'Telethon: {where}: {damaged} sessions value(s) not valid UTF-8, '
                    'shown with U+FFFD in place of the bytes that do not decode')
        for row in rows:
            dc_id, server, port, takeout, key_type, key_len, tmp_type, tmp_len = row
            # typeof() is TEXT, so it arrives as bytes like every other TEXT value here.
            key_type, tmp_type = (kind.decode('ascii') if isinstance(kind, bytes) else kind
                                  for kind in (key_type, tmp_type))
            sessions.append({
                'dc_id': dc_id, 'server': server, 'port': port, 'takeout': takeout,
                'auth_key': _key_status('auth_key' in session_columns, key_type, key_len),
                'tmp_auth_key': _key_status('tmp_auth_key' in session_columns, tmp_type, tmp_len),
            })
    except sqlite3.Error as error:
        sessions = None
        logfunc(f'Telethon: the sessions table of {where} could not be read: {_error_text(error)}')
    finally:
        cursor.close()
    summary = {'entity_count': None, 'version': None, 'update_date': None}
    queries = (
        ('entity_count', 'entities', (), 'SELECT count(*) FROM entities'),
        ('version', 'version', ('version',), 'SELECT max("version") FROM version'),
        ('update_date', 'update_state', ('id', 'date'), 'SELECT "date" FROM update_state WHERE "id" = 0'),
    )
    for key, table, needed, sql in queries:
        if table not in tables:
            continue
        cursor = db.cursor()
        try:
            # SQLite reads a double-quoted name that is not a column as a string literal,
            # so a query is run only when every column it names exists.
            if not set(needed) <= _columns(cursor, table):
                continue
            found = cursor.execute(sql).fetchone()
            summary[key] = found[0] if found else None
        except sqlite3.Error as error:
            logfunc(f'Telethon: {key.replace("_", " ")} of {where} could not be read: {_error_text(error)}')
        finally:
            cursor.close()
    entities = None
    cursor = db.cursor()
    try:
        select = ', '.join(f'"{name}", typeof("{name}")' if name in entity_columns else 'NULL, NULL'
                           for name in _ENTITY_COLUMNS)
        rows = _fetch_text_as_bytes(db, f'SELECT {select} FROM entities ORDER BY "id"')
        entities, damaged = _decode_rows(rows, len(_ENTITY_COLUMNS))
        if damaged:
            logfunc(f'Telethon: {where}: {damaged} entities value(s) not valid UTF-8, '
                    'shown with U+FFFD in place of the bytes that do not decode')
    except sqlite3.Error as error:
        logfunc(f'Telethon: the entities of {where} could not be read: {_error_text(error)}')
    finally:
        cursor.close()
    return {'sessions': sessions, 'entities': entities, **summary}


def _fetch_text_as_bytes(db, sql):
    """All rows of sql with TEXT values as stored bytes, so one undecodable value cannot fail the query."""
    previous = db.text_factory
    db.text_factory = bytes
    try:
        return db.execute(sql).fetchall()
    finally:
        db.text_factory = previous


def _decode_rows(rows, pairs):
    """rows whose first pairs columns are (value, typeof(value)) pairs, each pair made one value,
    and how many TEXT values were not valid UTF-8.

    A TEXT value is decoded on its own, so one that is not valid UTF-8 shows U+FFFD in place
    of the bytes that do not decode and leaves every other value as it is. A BLOB stays bytes.
    The columns after the pairs are passed through.
    """
    damaged = 0
    out = []
    for row in rows:
        values = []
        for index in range(pairs):
            value, kind = row[2 * index], row[2 * index + 1]
            if isinstance(kind, bytes):
                kind = kind.decode('ascii')
            if kind == 'text' and isinstance(value, bytes):
                try:
                    value = value.decode('utf-8')
                except UnicodeDecodeError:
                    damaged += 1
                    value = value.decode('utf-8', 'replace')
            values.append(value)
        out.append(tuple(values) + tuple(row[2 * pairs:]))
    return out, damaged


def _error_text(error):
    """A SQLite error for the log, without the stored value Python quotes on a UTF-8 decode failure."""
    if isinstance(error, sqlite3.OperationalError) and 'decode' in str(error).lower():
        return 'a stored text value is not valid UTF-8'
    return str(error)


def _wal_checksum(data, big_endian, first=0, second=0):
    """SQLite's WAL checksum over data, a multiple of 8 bytes long, continuing from (first, second)."""
    words = struct.unpack(('>' if big_endian else '<') + f'{len(data) // 4}I', data)
    for index in range(0, len(words), 2):
        first = (first + words[index] + second) & 0xFFFFFFFF
        second = (second + words[index + 1] + first) & 0xFFFFFFFF
    return first, second


def apply_wal(database, wal):
    """The database bytes with the committed frames of wal applied, and how many frames that was.

    Frames are read as https://www.sqlite.org/fileformat2.html#the_write_ahead_log
    defines them, up to the first whose salts or checksum do not verify, and
    applied through the last commit frame before it. Frames after that commit
    belong to a transaction that had not committed and are not applied.

    Raises ValueError when the header's format version is not 3007000, which SQLite
    refuses, when its page size is not the database header's, so the -wal belongs to
    another database, and when a frame to apply would make the database larger than
    MAX_MEMBER_BYTES, so a frame's page number cannot make this allocate more
    memory than the input limit allows.
    """
    if len(wal) < _WAL_HEADER:
        return database, 0
    magic, wal_version, page_size, _sequence, salt1, salt2, sum1, sum2 = struct.unpack('>8I', wal[:_WAL_HEADER])
    if magic not in _WAL_MAGIC or page_size < 512 or page_size > 65536 or page_size & (page_size - 1):
        return database, 0
    big_endian = bool(magic & 1)
    if _wal_checksum(wal[:24], big_endian) != (sum1, sum2):
        return database, 0
    if wal_version != _WAL_FORMAT:
        raise ValueError(f'its -wal has format version {wal_version}, not {_WAL_FORMAT}, so SQLite would not '
                         'replay it')
    if len(database) >= 18:
        # The database header's page size (bytes 16 and 17, big-endian; 1 means 65536).
        database_page_size = struct.unpack('>H', database[16:18])[0]
        database_page_size = 65536 if database_page_size == 1 else database_page_size
        if database_page_size != page_size:
            raise ValueError(f'its -wal has page size {page_size} and the database {database_page_size}, so the '
                             '-wal does not belong to it')
    running = (sum1, sum2)
    frames = []
    committed = 0
    offset = _WAL_HEADER
    while offset + _WAL_FRAME_HEADER + page_size <= len(wal):
        page_no, commit_size, frame_salt1, frame_salt2, frame_sum1, frame_sum2 = struct.unpack(
            '>6I', wal[offset:offset + _WAL_FRAME_HEADER])
        page = wal[offset + _WAL_FRAME_HEADER:offset + _WAL_FRAME_HEADER + page_size]
        if (frame_salt1, frame_salt2) != (salt1, salt2) or page_no == 0:
            break
        running = _wal_checksum(wal[offset:offset + 8], big_endian, *running)
        running = _wal_checksum(page, big_endian, *running)
        if running != (frame_sum1, frame_sum2):
            break
        frames.append((page_no, page, commit_size))
        if commit_size:
            committed = len(frames)
        offset += _WAL_FRAME_HEADER + page_size
    if not committed:
        return database, 0
    for page_no, _page, commit_size in frames[:committed]:
        if page_no * page_size > MAX_MEMBER_BYTES or commit_size * page_size > MAX_MEMBER_BYTES:
            raise ValueError(f'its -wal would make the database larger than the {MAX_MEMBER_BYTES} byte limit')
    image = bytearray(database)
    size = None
    for page_no, page, commit_size in frames[:committed]:
        start = (page_no - 1) * page_size
        if len(image) < start:
            image.extend(bytes(start - len(image)))
        image[start:start + page_size] = page
        if commit_size:
            size = commit_size * page_size
    del image[size:]
    return bytes(image), committed


def is_hot_journal(journal):
    """True when SQLite would treat journal as hot: it holds bytes and its first is not zero.

    A database staged beside such a journal cannot be opened read-only.
    """
    return bool(journal) and journal[0] != 0


def rollback_journal(database, journal):
    """The database bytes with a hot rollback journal played back, how many pages that restored,
    and whether every record the journal holds was played back.

    Follows SQLite's pager_playback (pager.c): each journal header carries the record
    count, checksum nonce, original page count, sector size and page size; the first
    header's page count truncates the database; each record (page number, original
    page, checksum) is written back until a record is incomplete, names page 0, or
    fails its checksum.

    SQLite ends playback quietly at such a record, and discards a journal whose first
    header does not verify. Here the third value is False when a hot journal's first
    header is cut short, lacks the magic or gives an invalid sector or page size, when
    any later header gives an invalid size, and when a record a header declares is
    missing, or a record names page 0 or fails its checksum: the pages it would have
    restored were not, so the result may still hold an uncommitted change. A journal that
    is not hot (empty, or its first byte zero) restores nothing and is complete.

    Raises ValueError when a record to restore would make the database larger than
    MAX_MEMBER_BYTES, so a record's page number cannot make this allocate more memory
    than the input limit allows.
    """
    image = bytearray(database)
    restored = 0
    complete = True
    offset = 0
    first = True
    if is_hot_journal(journal) and not (len(journal) >= 28 and journal[:8] == _JOURNAL_MAGIC):
        return bytes(image), 0, False
    while offset + 28 <= len(journal) and journal[offset:offset + 8] == _JOURNAL_MAGIC:
        records, nonce, original_pages, sector, page_size = struct.unpack('>5I', journal[offset + 8:offset + 28])
        if page_size == 1:
            page_size = 65536
        if (page_size < 512 or page_size > 65536 or page_size & (page_size - 1)
                or sector < 32 or sector > 65536 or sector & (sector - 1)):
            complete = False
            break
        if original_pages * page_size > MAX_MEMBER_BYTES:
            raise ValueError(f'its journal would make the database larger than the {MAX_MEMBER_BYTES} byte limit')
        record_size = 4 + page_size + 4
        offset += sector
        if records == 0xFFFFFFFF:
            records = (len(journal) - offset) // record_size
        if first:
            del image[original_pages * page_size:]
            first = False
        stop = False
        for _ in range(records):
            if offset + record_size > len(journal):
                complete = False  # a declared record is missing or cut short
                stop = True
                break
            page_no = struct.unpack('>I', journal[offset:offset + 4])[0]
            page = journal[offset + 4:offset + 4 + page_size]
            checksum = struct.unpack('>I', journal[offset + 4 + page_size:offset + record_size])[0]
            expected = nonce
            for index in range(page_size - 200, 0, -200):
                expected += page[index]
            if page_no == 0 or (expected & 0xFFFFFFFF) != checksum:
                complete = False
                stop = True
                break
            offset += record_size
            if page_no > original_pages:
                continue
            if page_no * page_size > MAX_MEMBER_BYTES:
                raise ValueError(f'its journal would make the database larger than the {MAX_MEMBER_BYTES} byte limit')
            start = (page_no - 1) * page_size
            if len(image) < start + page_size:
                image.extend(bytes(start + page_size - len(image)))
            image[start:start + page_size] = page
            restored += 1
        if stop or records == 0:
            break
        offset = -(-offset // sector) * sector  # the next header starts on a sector boundary
    return bytes(image), restored, complete


def _image_sound(image):
    """True when SQLite's integrity check passes on a database image held in memory."""
    db = _open_in_memory(image, None)
    if db is None:
        return False
    try:
        return integrity_ok(db)
    finally:
        db.close()


def _recover_journal(data, journal, where):
    """The database image to read after its hot journal, or None (logged) when neither state is sound.

    Follows scripts/sqlite_journal.read_sqlite_with_rollback, which this cannot call because it
    copies the database to disk: the rolled-back image is used only if it passes SQLite's
    integrity check, otherwise the file as found if that passes, and otherwise nothing.
    A journal that could not be played back in full is not read either way: the pages it
    did not restore may hold an uncommitted change that would pass the integrity check.
    Raises ValueError from rollback_journal when the journal would exceed the size limit.
    """
    rolled, restored, complete = rollback_journal(data, journal)
    if not complete:
        logfunc(f'Telethon: {where} not read: its rollback journal could not be played back in full '
                '(a header or record is missing, invalid or fails its checksum), so the database may hold an '
                'uncommitted change')
        return None
    if _image_sound(rolled):
        logfunc(f'Telethon: {where} had a pending rollback journal; read in memory after rolling '
                f'it back ({restored} page(s))')
        return rolled
    if _image_sound(data):
        logfunc(f'Telethon: {where} had a rollback journal that did not roll back to a sound database; '
                'read as found, with the journal ignored')
        return data
    logfunc(f'Telethon: {where} not read: neither the rolled-back database nor the file as found '
            'passed the integrity check')
    return None


def _read_member(archive, info, where):
    """A member's bytes, or None (logged) when it is too large or cannot be read."""
    if info.file_size > MAX_MEMBER_BYTES:
        logfunc(f'Telethon: {where} not read: {info.file_size} bytes, over the {MAX_MEMBER_BYTES} byte limit')
        return None
    try:
        with archive.open(info) as handle:
            data = handle.read(MAX_MEMBER_BYTES + 1)
    except _ZIP_ERRORS as error:
        logfunc(f'Telethon: {where} could not be read from its zip: {type(error).__name__}: {error}')
        return None
    if len(data) > MAX_MEMBER_BYTES:
        # The size the zip records was smaller than what it holds.
        logfunc(f'Telethon: {where} not read: holds more than the {MAX_MEMBER_BYTES} byte limit')
        return None
    return data


def _open_in_memory(data, where):
    """A read-only in-memory connection on a database image, or None (logged)."""
    if not hasattr(sqlite3.Connection, 'deserialize'):
        if where is not None:
            logfunc(f'Telethon: {where} not read: this Python\'s sqlite3 cannot open a database from memory')
        return None
    image = bytearray(data)
    # An in-memory database cannot be in WAL mode; bytes 18 and 19 of the header
    # are the read and write format versions, 2 for WAL and 1 for rollback.
    if image[18:20] == b'\x02\x02':
        image[18:20] = b'\x01\x01'
    db = sqlite3.connect(':memory:')
    try:
        db.deserialize(bytes(image))
        db.execute('PRAGMA query_only = 1')
    except sqlite3.Error as error:
        db.close()
        if where is not None:
            logfunc(f'Telethon: could not open {where}: {error}')
        return None
    return db


def _zip_sessions(path, container):
    """(where, connection) for each SQLite .session member of the zip at path."""
    try:
        archive = zipfile.ZipFile(path)
    except _ZIP_ERRORS as error:
        logfunc(f'Telethon: {container} could not be opened as a zip: {type(error).__name__}: {error}')
        return
    with archive:
        try:
            # A zip can hold several entries of one name; keep each, with its position.
            # Sidecars are indexed once by (exact database name, lower-cased suffix): a file
            # system that ignores case can hold UPPER.SESSION beside UPPER.SESSION-WAL.
            by_name = {}
            sidecar_index = {}
            for position, info in enumerate(archive.infolist(), 1):
                if not info.filename:
                    # ZipInfo.is_dir() indexes the name, so an empty one would raise IndexError.
                    logfunc(f'Telethon: {container}: zip entry {position} has an empty name, not read')
                    continue
                if info.is_dir():
                    continue
                by_name.setdefault(info.filename, []).append((position, info))
                for suffix in ('-wal', _JOURNAL_SUFFIX):
                    if info.filename[-len(suffix):].lower() == suffix:
                        key = (info.filename[:-len(suffix)], suffix)
                        sidecar_index.setdefault(key, []).append((position, info))
        except _ZIP_ERRORS as error:
            logfunc(f'Telethon: {container} could not be listed: {type(error).__name__}: {error}')
            return
        for name in sorted(by_name):
            if not name.lower().endswith(_SESSION_SUFFIX):
                continue
            entries = by_name[name]
            for position, info in entries:
                where = f'{container}!/{name}'
                if len(entries) > 1:
                    where += f' (zip entry {position})'
                sidecars = {}
                ambiguous = False
                for suffix in ('-wal', _JOURNAL_SUFFIX):
                    found = sidecar_index.get((name, suffix), [])
                    if len(found) == 1 and len(entries) == 1:
                        sidecars[suffix] = found[0][1]
                    elif found:
                        ambiguous = True
                        logfunc(f'Telethon: {where} not read: the zip holds {len(entries)} entries named {name} '
                                f'and {len(found)} {suffix} entries for that name, so which belongs to which is '
                                'ambiguous and its recovery would be incomplete')
                if ambiguous:
                    continue
                db = _zip_session(archive, info, sidecars, where)
                if db is not None:
                    yield where, _session_name(name), db


def _session_name(path):
    """The file name of a session without its .session extension (matched in any case)."""
    name = path.replace('\\', '/').rsplit('/', 1)[-1]
    return name[:-len(_SESSION_SUFFIX)] if name.lower().endswith(_SESSION_SUFFIX) else name


def _zip_session(archive, info, sidecars, where):
    """A read-only in-memory connection on one .session entry, with its sidecars applied, or None."""
    data = _read_member(archive, info, where)
    if data is None:
        return None
    if not data.startswith(_SQLITE_HEADER):
        logfunc(f'Telethon: {where} is not a plain SQLite database, not read')
        return None
    wal = journal = None
    if '-wal' in sidecars:
        wal = _read_member(archive, sidecars['-wal'], where + '-wal')
        if wal is None:
            logfunc(f'Telethon: {where} not read: its -wal could not be read, so its recovery would be incomplete')
            return None
    if _JOURNAL_SUFFIX in sidecars:
        journal = _read_member(archive, sidecars[_JOURNAL_SUFFIX], where + _JOURNAL_SUFFIX)
        if journal is None:
            logfunc(f'Telethon: {where} not read: its rollback journal could not be read, so its recovery '
                    'would be incomplete')
            return None
    hot = journal is not None and is_hot_journal(journal)
    if hot and wal:
        logfunc(_COMPETING.format(where=where))
        return None
    try:
        if wal is not None:
            data, applied = apply_wal(data, wal)
            logfunc(f'Telethon: {where}: {applied} committed frame(s) of its -wal applied in memory')
        if hot:
            data = _recover_journal(data, journal, where)
            if data is None:
                return None
    except ValueError as error:
        logfunc(f'Telethon: {where} not read: {error}')
        return None
    return _open_in_memory(data, where)


def _read_bounded(path, where):
    """A file's bytes, or None (logged) when it is over the size limit or cannot be read."""
    try:
        with open(path, 'rb') as handle:
            data = handle.read(MAX_MEMBER_BYTES + 1)
    except OSError as error:
        logfunc(f'Telethon: could not read {where}: {error}')
        return None
    if len(data) > MAX_MEMBER_BYTES:
        logfunc(f'Telethon: {where} not read: over the {MAX_MEMBER_BYTES} byte limit')
        return None
    return data


def _file_session(path, where):
    """A read-only connection on a .session file that is a SQLite database, or None.

    The database is opened by SQLite in place, which reads its -wal and -shm, unless a
    hot rollback journal is beside it: then it is read into memory and rolled back there.
    """
    try:
        with open(path, 'rb') as handle:
            header = handle.read(len(_SQLITE_HEADER))
    except OSError as error:
        logfunc(f'Telethon: could not read {where}: {error}')
        return None
    if header != _SQLITE_HEADER:
        return None  # not SQLite: another program's .session file, or an encrypted one
    journal_path = path + _JOURNAL_SUFFIX
    if os.path.isfile(journal_path):
        journal = _read_bounded(journal_path, where + _JOURNAL_SUFFIX)
        if journal is None:
            logfunc(f'Telethon: {where} not read: its rollback journal could not be read, so its recovery '
                    'would be incomplete')
            return None
        if is_hot_journal(journal):
            wal_path = path + '-wal'
            if os.path.isfile(wal_path) and os.path.getsize(wal_path) > 0:
                logfunc(_COMPETING.format(where=where))
                return None
            data = _read_bounded(path, where)
            if data is None:
                return None
            try:
                data = _recover_journal(data, journal, where)
            except ValueError as error:
                logfunc(f'Telethon: {where} not read: {error}')
                return None
            return None if data is None else _open_in_memory(data, where)
    return open_sqlite_db_readonly(path)


def telethon_sessions(context):
    """(session name, where, source path, content) for every Telethon session found, in path order.

    Before the sessions of each file examined (a .session file or a zip) comes one
    (None, None, source path, None), so a file is recorded as examined even when it holds
    no Telethon session.
    """
    candidates = []
    sidecars = []
    for path in unique_files(context):
        if not os.path.isfile(path):
            continue
        relative = str(context.get_relative_path(path)).replace('\\', '/')
        lowered = path.lower()
        if is_sqlite_sidecar(path):
            # Read only through its database, never on its own.
            sidecars.append((relative, path))
        elif lowered.endswith(_SESSION_SUFFIX) or lowered.endswith('.zip'):
            candidates.append((relative, path))
    databases = {path for _relative, path in candidates}
    for relative, path in sorted(sidecars):
        if path.rsplit('-', 1)[0] not in databases:
            logfunc(f'Telethon: {relative} has no database beside it, not read')
    for relative, path in sorted(candidates):
        yield None, None, path, None
        if path.lower().endswith('.zip'):
            opened = _zip_sessions(path, relative)
        else:
            db = _file_session(path, relative)
            opened = [(relative, _session_name(relative), db)] if db is not None else []
        for where, name, db in opened:
            try:
                content = _read_session(db, where)
            finally:
                db.close()
            if content is None:
                continue
            yield name, where, path, content


def _source_path(sources):
    return '\n'.join(dict.fromkeys(sources))


@artifact_processor
def get_telethon_sessions(context):
    data_headers = (('Update State Date', 'datetime'), 'Session Name', 'DC ID', 'Server Address', 'Port',
                    'Auth Key Status', 'Temp Auth Key Status', 'Takeout ID', 'Schema Version',
                    'Entities Cached', 'Source File')
    data_list = []
    sources = []
    for name, where, path, content in telethon_sessions(context):
        sources.append(path)
        if content is None:
            continue
        version = '' if content['version'] is None else content['version']
        count = '' if content['entity_count'] is None else content['entity_count']
        if not content['sessions']:
            # Telethon writes one sessions row when it opens a file; a file without one, or
            # whose sessions table could not be read, is still listed, so its entities are
            # not left without a session row.
            status = 'no row in sessions table' if content['sessions'] == [] else 'sessions table could not be read'
            data_list.append((_utc(content['update_date']), name, '', '', '', status, '', '', version, count, where))
        for session in content['sessions'] or ():
            data_list.append((
                _utc(content['update_date']), name, session['dc_id'], session['server'] or '',
                '' if session['port'] is None else session['port'], session['auth_key'],
                session['tmp_auth_key'], '' if session['takeout'] is None else session['takeout'],
                version, count, where))
    return data_headers, data_list, _source_path(sources)


@artifact_processor
def get_telethon_entities(context):
    data_headers = (('Cached At', 'datetime'), 'Entity ID', 'Entity Kind', 'Entity Name', 'Username',
                    'Entity Phone', 'Session Name', 'Source File')
    data_list = []
    sources = []
    for name, where, path, content in telethon_sessions(context):
        sources.append(path)
        if content is None:
            continue
        for entity_id, entity_name, username, phone, date in content['entities'] or ():
            data_list.append((
                _utc(date), entity_id, _entity_kind(entity_id), entity_name or '', username or '',
                '' if phone is None else str(phone), name, where))
    return data_headers, data_list, _source_path(sources)
