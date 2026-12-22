import os
import re
import sqlite3
from datetime import datetime, timezone

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

__artifacts_v2__ = {
    "deepseek_chat_info": {
        "name": "Deepseek Chat Info",
        "description": "Deepseek chat sessions from the chat_session_list table, with each session's updated_at value",
        "author": "RicardoBentoSantos, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-05-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": (
            "Timestamp is updated_at read as Unix seconds and shown in UTC. The unit and what "
            "updated_at marks are this parser's reading and have not been checked against a source or data: no "
            "registered corpus holds this database (20 zip listings and 24 tar indexes checked "
            "on 2026-10-04). The updated_at (as stored) column shows the value the database "
            "holds, as text. Timestamp is blank when updated_at is empty, zero, or cannot be "
            "read as Unix seconds. When an extraction holds the same database under more than one storage path and "
            "the copies differ, each is read and a row they share is reported once. A copy in a rollback folder is read "
            "as a file of its own. Android User is taken from the folder the database sits in (data/data is user 0) and is "
            "blank when that names no user."
        ),
        "paths": ('*/com.deepseek.chat/databases/deepseek_chat_*.db*',),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "message-circle"
    }
}

CHAT_DATABASE = re.compile(r'^deepseek_chat_.*\.db$')


def utc_seconds(value):
    """Unix seconds as a UTC time, or blank when there is none or it cannot be read as one."""
    try:
        seconds = float(value)
        return datetime.fromtimestamp(seconds, timezone.utc) if seconds else ''
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def read_databases(context, name, reader):
    """(rows, source paths): reader(db, file name, user) for every copy of the databases whose name matches, each row with
    the Android user added. A database that fails is logged and the others are still read."""
    file_rows = []
    for path in unique_files(context, keep_differing_views=True):
        path = str(path)
        if not name.match(os.path.basename(path)):
            continue
        relative = context.get_relative_path(path)
        user = android_user(relative)
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        rows = []
        try:
            for row in reader(db, os.path.basename(path), user):
                rows.append((*row, user))
        except sqlite3.Error as error:
            logfunc(f'Deepseek: could not read all of {relative}: {error}')
        finally:
            db.close()
        file_rows.append((path, rows))
    return union_view_rows(context, file_rows), '\n'.join(path for path, _rows in file_rows)


def _sessions(db, _name, _user):
    for chat, title, updated in db.execute('SELECT id, title, updated_at FROM chat_session_list'):
        yield utc_seconds(updated), chat, title, '' if updated is None else str(updated)


@artifact_processor
def deepseek_chat_info(context):
    data_headers = (('Timestamp', 'datetime'), 'Chat ID', 'Title', 'updated_at (as stored)', 'Android User')
    data_list, source_path = read_databases(context, CHAT_DATABASE, _sessions)
    return data_headers, data_list, source_path
