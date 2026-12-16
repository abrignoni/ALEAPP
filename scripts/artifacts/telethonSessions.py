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
type and length. (The whole database, keys included, is still held in memory
while it is read, and the cases below where a copy is written to disk hold it
there until it has been read.)

Sessions are read from ``.session`` files anywhere in the extraction, and from
``.session`` members of zips under a ``Telegram/Telegram Files`` or
``Telegram/Telegram Documents`` folder, the folders Telegram clients saved such
zips in on the real extractions this parser was checked against (the paths
only are recorded here; nothing from them is in this repository). Other zips,
those in ``Download`` among them, are not opened. A zip may hold several
entries of one name: each is read.

Recovery is left to SQLite and the shared reader, scripts/sqlite_journal.py.
A staged ``.session`` is read with read_sqlite_with_rollback: SQLite applies a
``-wal`` beside it, and the helper rolls a hot journal back on a temporary copy
and logs which state it read. A zip member with no ``-wal``, ``-shm`` or
``-journal`` member beside it is read into memory (at most 64 MiB, stored or
deflated only) and opened with sqlite3 deserialize, so nothing is written to
disk. A member with any of them is written, with them, to a temporary folder
that is removed once it has been read, and read there with the same helper.
The paths match a session's ``-wal``, ``-shm`` and ``-journal`` only so that the
seeker stages them beside it; a sidecar is never opened on its own.
"""

__artifacts_v2__ = {
    "get_telethon_sessions": {
        "name": "Telethon - Sessions",
        "description": "Telethon session files: the Telegram data centre address and port each names, "
                       "and the type and length of its authorisation keys",
        "author": "@prcharan592",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the sessions table of each Telethon session found: files named "
                 "*.session anywhere in the extraction, and .session members of zips under a Telegram/Telegram Files or "
                 "Telegram/Telegram Documents folder (Source File names a zip member as <zip>!/<member>; when a "
                 "zip holds several entries of one name, each is read and named <zip>!/<member> (zip entry N), N "
                 "being its position in the zip). A .session file is read only when "
                 "it is a SQLite database holding both a sessions and an entities table; other programs also "
                 "use the extension, and a .session that is not read is logged with the reason. Auth Key Status and Temp Auth Key Status give only the stored value's type "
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
                 "without quoting them; the other values of its row and session are unaffected. "
                 "A staged session is read through scripts/sqlite_journal.py: SQLite applies its -wal, and a hot "
                 "rollback journal is rolled back on a temporary copy, which is read only if it passes SQLite's "
                 "integrity check, otherwise the file as found if that passes, and otherwise the session is not "
                 "read; the run log says which state was read, and a rolled-back read is the state before the "
                 "unfinished write only when the journal belongs to that write. A .session member of a zip with "
                 "no -wal, -shm or -journal member beside it is read in memory; one with any of them is written "
                 "with them to a temporary folder, read there the same way, and the folder removed. A zip member "
                 "over 64 MiB, one compressed other than stored or deflate, one holding fewer bytes than the zip "
                 "records, an encrypted member, a sidecar member that cannot be read, one whose temporary copy "
                 "cannot be made, one of several entries of a name whose sidecar cannot be matched to it, "
                 "a member whose name holds a NUL, a .session file or member that is not SQLite, and "
                 "a database SQLite cannot read are logged and left out. Zips elsewhere, in Download among them, "
                 "are not opened. Files are found the way ALEAPP's seekers match Android evidence, case for case: "
                 "Telethon's sqlite.py appends a lower-case .session to any session name that does not "
                 "already end in it, so a file renamed afterwards to .SESSION is not found; "
                 "member names inside a zip are compared whatever their case, and a member's -wal, -shm or -journal "
                 "is its exact name followed by the suffix in any case, names being compared as the zip stores "
                 "them (a backslash is not taken for a slash). "
                 "A session's -wal, -shm and -journal are matched only so they are staged beside it; "
                 "none is read on its own, and one without its database is logged and passed over. "
                 "Every .session file and zip examined is named in the source path, whether or not it held a "
                 "Telethon session. Where the extraction holds one file under more than one storage path "
                 "(/data/data and /data/user/0, say), a copy whose main file is byte identical to another's but "
                 "lacks a -wal or -journal that copy has is logged and not read; other copies whose database, "
                 "-wal or -journal differ are each read, and a row they share is listed once, under the first "
                 "copy read. Validation boundary: built from "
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
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the entities table of each Telethon session found, read from the same "
                 "files as Telethon - Sessions. An entity cached by several sessions is listed once per "
                 "session, and Session Name and Source File say which. A session whose entity rows cannot be "
                 "read is logged and its entities are left out; its "
                 "Telethon - Sessions row is kept. A stored text value that is not valid UTF-8 is shown with "
                 "U+FFFD in place of the bytes that do not decode; the row and the session's other rows are kept. "
                 "Rows are entities the client resolved, not a contact list. The access hash column is not read. Entity ID is the marked id "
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

import filecmp
import math
import os
import shutil
import sqlite3
import tempfile
import zipfile
import zlib
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import canonical_path, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, is_sqlite_sidecar, logfunc
from scripts.sqlite_journal import UnsoundDatabaseError, read_sqlite_with_rollback

_SQLITE_HEADER = b'SQLite format 3\x00'
_SESSION_SUFFIX = '.session'
#: A session file is tens of KB. Nothing near this size is one, and a zip member
#: is held in memory whole, so the bound also caps what one member costs.
MAX_MEMBER_BYTES = 64 * 1024 * 1024
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# What reading a zip member can raise: a damaged archive (BadZipFile, EOFError, and
# zlib.error from deflate), an encrypted member (RuntimeError), I/O or argument errors,
# and a damaged ZIP64 offset too large to seek to (OverflowError). Only stored and
# deflated members are read (see _read_member).
_ZIP_ERRORS = (zipfile.BadZipFile, zlib.error, EOFError, OSError, RuntimeError, NotImplementedError, ValueError,
               OverflowError)

_SIDECAR_SUFFIXES = ('-wal', '-shm', '-journal')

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
            logfunc(f'Telethon: {where} is SQLite without a sessions and an entities table, not read')
            return None
        session_columns = _columns(cursor, 'sessions')
        entity_columns = _columns(cursor, 'entities')
        if 'dc_id' not in session_columns or 'id' not in entity_columns:
            logfunc(f'Telethon: {where} has sessions and entities tables without the dc_id and id columns '
                    'Telethon writes, not read')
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


def _error_detail(error):
    """An exception for the log without any file name it carries.

    An OSError's str() includes the absolute path it was raised for, which would put the
    examiner's own case folder in the log; the log names the evidence by its relative path.
    """
    if isinstance(error, OSError):
        return f'{type(error).__name__}: {error.strerror}' if error.strerror else type(error).__name__
    return f'{type(error).__name__}: {error}'


def _error_text(error):
    """A SQLite error for the log, without the stored value Python quotes on a UTF-8 decode failure."""
    if isinstance(error, sqlite3.OperationalError) and 'decode' in str(error).lower():
        return 'a stored text value is not valid UTF-8'
    return str(error)


def _read_member(archive, info, where):
    """A member's bytes, or None (logged) when it is too large or cannot be read.

    Only stored and deflated members are read: zipfile inflates a deflated member no
    further than asked, so the read below bounds what it costs, while its bzip2, LZMA
    and Zstandard readers decompress each input chunk whole, which no read size limits.
    """
    if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
        logfunc(f'Telethon: {where} not read: compression method {info.compress_type} is not stored or '
                'deflate, and its decompressed size cannot be bounded')
        return None
    if info.file_size > MAX_MEMBER_BYTES:
        logfunc(f'Telethon: {where} not read: {info.file_size} bytes, over the {MAX_MEMBER_BYTES} byte limit')
        return None
    try:
        with archive.open(info) as handle:
            data = handle.read(MAX_MEMBER_BYTES + 1)
    except _ZIP_ERRORS as error:
        logfunc(f'Telethon: {where} could not be read from its zip: {_error_detail(error)}')
        return None
    if len(data) > MAX_MEMBER_BYTES:
        # The size the zip records was smaller than what it holds.
        logfunc(f'Telethon: {where} not read: holds more than the {MAX_MEMBER_BYTES} byte limit')
        return None
    if len(data) != info.file_size:
        # A deflate stream can end, and pass its CRC, short of the size the zip records.
        logfunc(f'Telethon: {where} not read: the zip records {info.file_size} bytes and it holds {len(data)}')
        return None
    return data


def _read_in_memory(data, where):
    """What a database image holds, read from memory without writing it anywhere, or None (logged)."""
    if not hasattr(sqlite3.Connection, 'deserialize'):
        logfunc(f'Telethon: {where} not read: this Python\'s sqlite3 cannot open a database from memory')
        return None
    image = bytearray(data)
    # An in-memory database cannot be in WAL mode; bytes 18 and 19 of the header
    # are the read and write format versions, 2 for WAL and 1 for rollback. With
    # no -wal beside it, the file alone is what there is to read.
    if image[18:20] == b'\x02\x02':
        image[18:20] = b'\x01\x01'
    db = sqlite3.connect(':memory:')
    try:
        db.deserialize(bytes(image))
        db.execute('PRAGMA query_only = 1')
    except sqlite3.Error as error:
        db.close()
        logfunc(f'Telethon: could not open {where}: {error}')
        return None
    try:
        return _read_session(db, where)
    finally:
        db.close()


def _reader(where, calls):
    """A reader for read_sqlite_with_rollback, counting its calls in calls[0].

    Its first query is outside _read_session, whose own error handling would otherwise
    take the error a hot journal raises for the helper to see.
    """
    def read(db):
        calls[0] += 1
        db.execute('SELECT count(*) FROM sqlite_master').fetchone()
        return _read_session(db, where)
    return read


def _read_with_sidecars(path, where):
    """What the database at path holds, read through scripts/sqlite_journal.py, or None (logged).

    SQLite reads a -wal beside the file itself; the helper rolls a hot journal back on a
    temporary copy and logs which state it read.
    """
    calls = [0]
    try:
        content, _journal = read_sqlite_with_rollback(path, _reader(where, calls), f'Telethon: {where}')
    except UnsoundDatabaseError as error:
        logfunc(f'Telethon: {where} not read: {error}')
        return None
    except sqlite3.Error as error:
        logfunc(f'Telethon: could not read {where}: {_error_text(error)}')
        return None
    except OSError as error:
        # The helper copies the file to a temporary folder for a hot journal.
        logfunc(f'Telethon: could not read {where}: {_error_detail(error)}')
        return None
    if not calls[0]:
        # The helper returns nothing, without calling the reader, when SQLite cannot open the file.
        logfunc(f'Telethon: {where} could not be opened by SQLite, not read')
    return content


def _zip_sessions(path, container):
    """(where, session name, content) for each SQLite .session member of the zip at path.

    content is None for a member that is not a Telethon session or could not be read.
    """
    try:
        archive = zipfile.ZipFile(path)
    except _ZIP_ERRORS as error:
        logfunc(f'Telethon: {container} could not be opened as a zip: {_error_detail(error)}')
        return
    with archive:
        try:
            # A zip can hold several entries of one name; keep each, with its position.
            # Sidecars are indexed once by (exact database name, lower-cased suffix): a file
            # system that ignores case can hold UPPER.SESSION beside UPPER.SESSION-WAL.
            # Names are the archive's own (orig_filename): ZipInfo.filename cuts a name at a NUL
            # and, on Windows, turns backslashes into slashes, so a\b.session-wal would pair
            # with a/b.session there and not elsewhere.
            by_name = {}
            sidecar_index = {}
            for position, info in enumerate(archive.infolist(), 1):
                name = info.orig_filename
                if not name:
                    # ZipInfo.is_dir() indexes the name in older Pythons, so an empty one is passed over first.
                    logfunc(f'Telethon: {container}: zip entry {position} has an empty name, not read')
                    continue
                if '\x00' in name:
                    logfunc(f'Telethon: {container}: zip entry {position} has a NUL in its name, not read')
                    continue
                if info.is_dir():
                    continue
                by_name.setdefault(name, []).append((position, info))
                for suffix in _SIDECAR_SUFFIXES:
                    if name[-len(suffix):].lower() == suffix:
                        key = (name[:-len(suffix)], suffix)
                        sidecar_index.setdefault(key, []).append((position, info))
        except _ZIP_ERRORS as error:
            logfunc(f'Telethon: {container} could not be listed: {_error_detail(error)}')
            return
        for (database, _suffix), found in sorted(sidecar_index.items()):
            # As for staged files: a session's sidecar with no database of its exact name is not read.
            if database.lower().endswith(_SESSION_SUFFIX) and database not in by_name:
                for position, info in found:
                    logfunc(f'Telethon: {container}!/{info.orig_filename} (zip entry {position}) has no database '
                            'beside it, not read')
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
                for suffix in _SIDECAR_SUFFIXES:
                    found = sidecar_index.get((name, suffix), [])
                    if len(found) == 1 and len(entries) == 1:
                        sidecars[suffix] = found[0][1]
                    elif found:
                        ambiguous = True
                        logfunc(f'Telethon: {where} not read: the zip holds {len(entries)} entries named {name} '
                                f'and {len(found)} {suffix} entries for that name, so which belongs to which is '
                                'ambiguous')
                if not ambiguous:
                    yield where, _session_name(name), _zip_session(archive, info, sidecars, where)


def _session_name(name):
    """A file name without its .session extension (matched in any case).

    name is a staged file's base name, or a zip member's name as stored, which the zip
    format divides with '/' only: a backslash is part of the name, as it is on POSIX.
    """
    name = name.rsplit('/', 1)[-1]
    return name[:-len(_SESSION_SUFFIX)] if name.lower().endswith(_SESSION_SUFFIX) else name


def _zip_session(archive, info, sidecars, where):
    """What one .session entry holds, or None (logged).

    Without sidecars it is read in memory. With a -wal, -shm or -journal it is written,
    with them, to a temporary folder that is removed once it has been read, and read
    there through scripts/sqlite_journal.py like a staged file.
    """
    data = _read_member(archive, info, where)
    if data is None:
        return None
    if not data.startswith(_SQLITE_HEADER):
        logfunc(f'Telethon: {where} is not a plain SQLite database, not read')
        return None
    if not sidecars:
        return _read_in_memory(data, where)
    members = {}
    for suffix, sidecar in sidecars.items():
        members[suffix] = _read_member(archive, sidecar, where + suffix)
        if members[suffix] is None:
            logfunc(f'Telethon: {where} not read: its {suffix} could not be read from the zip')
            return None
    try:
        folder = tempfile.mkdtemp(prefix='telethon-')
    except OSError as error:
        logfunc(f'Telethon: {where} not read: no temporary folder for it and its sidecars: '
                f'{_error_detail(error)}')
        return None
    try:
        copy = os.path.join(folder, 'member.session')
        try:
            for suffix, content in (('', data), *members.items()):
                with open(copy + suffix, 'wb') as handle:
                    handle.write(content)
        except OSError as error:
            logfunc(f'Telethon: {where} not read: it and its sidecars could not be written to a temporary '
                    f'folder: {_error_detail(error)}')
            return None
        return _read_with_sidecars(copy, where)
    finally:
        _remove_folder(folder, where)


def _remove_folder(folder, where):
    """Remove a temporary folder, logging it by path when that fails, as it holds a session's keys."""
    try:
        shutil.rmtree(folder)
    except OSError as error:
        logfunc(f'Telethon: the temporary copy of {where} could not be removed ({_error_detail(error)}); '
                f'delete {folder} by hand')


def _file_session(path, where):
    """What a staged .session file holds, or None when it is not SQLite or could not be read."""
    try:
        with open(path, 'rb') as handle:
            header = handle.read(len(_SQLITE_HEADER))
    except OSError as error:
        logfunc(f'Telethon: could not read {where}: {_error_detail(error)}')
        return None
    if header != _SQLITE_HEADER:
        # Another program's .session file, or an encrypted or damaged one.
        logfunc(f'Telethon: {where} is not a plain SQLite database, not read')
        return None
    return _read_with_sidecars(path, where)


#: Sidecars that hold what the main file does not, and the size up to which one holds
#: nothing: a -wal of only its 32-byte header, or an empty -journal. The -shm is an index
#: SQLite rebuilds from the -wal.
_CONTENT_SIDECARS = (('-wal', 32), ('-journal', 0))


def _sidecar_content(path):
    """{suffix: path} of the content sidecars beside a database that hold something."""
    held = {}
    for suffix, empty_size in _CONTENT_SIDECARS:
        try:
            if os.path.getsize(path + suffix) > empty_size:
                held[suffix] = path + suffix
        except OSError:
            pass
    return held


def _same_file(first, second):
    try:
        return filecmp.cmp(first, second, shallow=False)
    except OSError:
        return False


def _complete_views(candidates):
    """(kept, dropped): candidates split on whether another storage view holds the database more completely.

    unique_files keeps each storage view whose state differs, so a copy beside its -wal and
    a copy of the same file without it are both kept. When the main files are byte
    identical and one copy has every content sidecar the other has, the same, and more,
    the other is the same file copied without part of its state: it is left out, logged.
    Copies whose sidecars differ otherwise are both read.
    """
    groups = {}
    for relative, path in candidates:
        if path.lower().endswith(_SESSION_SUFFIX):
            groups.setdefault(canonical_path(relative)[0], []).append((relative, path))
    dropped = set()
    for copies in groups.values():
        for relative, path in copies:
            mine = _sidecar_content(path)
            for other_relative, other in copies:
                theirs = _sidecar_content(other)
                if (other != path and other not in dropped and len(theirs) > len(mine)
                        and all(suffix in theirs and _same_file(held, theirs[suffix])
                                for suffix, held in mine.items())
                        and _same_file(path, other)):
                    logfunc(f'Telethon: {relative} not read: {other_relative} is the same database with '
                            f'{", ".join(sorted(set(theirs) - set(mine)))} beside it')
                    dropped.add(path)
                    break
    return ([(relative, path) for relative, path in candidates if path not in dropped],
            [(relative, path) for relative, path in candidates if path in dropped])


def _member_identity(where):
    """What names a session within its file: a zip member's path and entry position, or nothing.

    where is the relative path of a staged file, or of a zip followed by '!/' and the
    member (with ' (zip entry N)' for one of several entries of a name).
    """
    return where.split('!/', 1)[1] if '!/' in where else ''


def _union_views(context, rows_by_path, source):
    """Rows of every file read, with a row two storage views of one file share listed once.

    union_view_rows compares rows without their Source File, which differs between views
    of one file only in the storage prefix. Within a zip it also names the member, so the
    member's identity is compared as a hidden last value: rows of a/bot.session in one
    view of a zip and of b/bot.session in another are different sessions, both kept.
    """
    tagged = [(path, [tuple(row) + (_member_identity(row[source]),) for row in rows])
              for path, rows in rows_by_path.items()]
    return [row[:-1] for row in union_view_rows(context, tagged, ignore=(source,))]


def telethon_sessions(context):
    """(session name, where, source path, content) for every Telethon session found, in path order.

    Before the sessions of each file examined (a .session file or a zip) comes one
    (None, None, source path, None), so a file is recorded as examined even when it holds
    no Telethon session or is a storage view set aside for a more complete one.
    """
    candidates = []
    sidecars = []
    # Every copy of a database whose state differs (its bytes, or its -wal or -journal) is
    # kept, so a copy whose sidecars hold committed or uncommitted changes is not set aside
    # for a storage view of it that has none; union_view_rows reports the rows they share once.
    found_files = {str(found) for found in context.get_files_found()}
    for path in unique_files(context, keep_differing_views=True):
        if not os.path.isfile(path):
            continue
        relative = str(context.get_relative_path(path))
        if os.sep != '/':
            # Only the host's own separator: on POSIX a backslash is part of a file name.
            relative = relative.replace(os.sep, '/')
        lowered = path.lower()
        if is_sqlite_sidecar(path):
            # Read only through its database, never on its own.
            sidecars.append((relative, path))
        elif lowered.endswith(_SESSION_SUFFIX) or lowered.endswith('.zip'):
            candidates.append((relative, path))
    candidates, set_aside = _complete_views(candidates)
    for _relative, path in sorted(set_aside):
        yield None, None, path, None  # examined, logged, and not read
    for relative, path in sorted(sidecars):
        if path.rsplit('-', 1)[0] not in found_files:
            logfunc(f'Telethon: {relative} has no database beside it, not read')
    for relative, path in sorted(candidates):
        yield None, None, path, None
        if path.lower().endswith('.zip'):
            found = _zip_sessions(path, relative)
        else:
            found = [(relative, _session_name(os.path.basename(path)), _file_session(path, relative))]
        for where, name, content in found:
            if content is not None:
                yield name, where, path, content


def _source_path(sources):
    return '\n'.join(dict.fromkeys(sources))


@artifact_processor
def get_telethon_sessions(context):
    data_headers = (('Update State Date', 'datetime'), 'Session Name', 'DC ID', 'Server Address', 'Port',
                    'Auth Key Status', 'Temp Auth Key Status', 'Takeout ID', 'Schema Version',
                    'Entities Cached', 'Source File')
    rows_by_path = {}
    sources = []
    for name, where, path, content in telethon_sessions(context):
        sources.append(path)
        data_list = rows_by_path.setdefault(path, [])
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
    return data_headers, _union_views(context, rows_by_path, len(data_headers) - 1), _source_path(sources)


@artifact_processor
def get_telethon_entities(context):
    data_headers = (('Cached At', 'datetime'), 'Entity ID', 'Entity Kind', 'Entity Name', 'Username',
                    'Entity Phone', 'Session Name', 'Source File')
    rows_by_path = {}
    sources = []
    for name, where, path, content in telethon_sessions(context):
        sources.append(path)
        data_list = rows_by_path.setdefault(path, [])
        if content is None:
            continue
        for entity_id, entity_name, username, phone, date in content['entities'] or ():
            data_list.append((
                _utc(date), entity_id, _entity_kind(entity_id), entity_name or '', username or '',
                '' if phone is None else str(phone), name, where))
    return data_headers, _union_views(context, rows_by_path, len(data_headers) - 1), _source_path(sources)
