__artifacts_v2__ = {
    "huarenjie_account": {
        "name": "Huarenjie - Account",
        "description": "Signed-in account rows kept by the Huarenjie (华人街) app in the UserCurrEntity and "
                       "OaUsercurr tables of foa.db",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per UserCurrEntity and OaUsercurr row of foa.db, Table naming it. UID, Phone and Nickname "
                 "are the uid, phone and nick columns as stored (OaUsercurr has no nick column, so Nickname is "
                 "empty there); Data is the data column, a JSON text, kept whole. OaUsercurr also has a pwd column, "
                 "which is not reported. HttpResp holds cached server responses keyed by URL and sp_db the app's "
                 "settings; neither is reported. A store with neither table, and a file that is not a database, are "
                 "logged and skipped. Phone, Nickname and Data show a stored 0 as 0 and a NULL as blank. Every "
                 "copy of foa.db that reads differently is read, and the rows the copies share are reported "
                 "once. The tables and columns were seen on a private sample; no public image holds the app.",
        "paths": ('*/com.huarenjie.gj/databases/foa.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user"
    },
}

import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

_TABLES = ('UserCurrEntity', 'OaUsercurr')


def _read(db):
    """(uid, phone, nick, table, data) of each row of the account tables the store holds."""
    have = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if not have.intersection(_TABLES):
        raise sqlite3.OperationalError('no UserCurrEntity or OaUsercurr table')
    rows = []
    for table in _TABLES:
        if table not in have:
            continue
        columns = {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
        wanted = ', '.join(name if name in columns else 'NULL' for name in ('uid', 'phone', 'nick', 'data'))
        rows += [(uid, phone, nick, table, data) for uid, phone, nick, data
                 in db.execute(f'SELECT {wanted} FROM "{table}"')]
    return rows


def _blank(value):
    return '' if value is None else value


@artifact_processor
def huarenjie_account(context):
    data_headers = ('Android User', 'UID', 'Phone', 'Nickname', 'Table', 'Data')
    file_rows, sources = [], []
    for file_found, user in user_files(context, 'foa.db', keep_differing_views=True):
        relative = context.get_relative_path(file_found)
        sources.append(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            rows = _read(db)
        except sqlite3.Error as ex:
            logfunc(f'Huarenjie: {relative} not read: {type(ex).__name__}')
            continue
        finally:
            db.close()
        file_rows.append((file_found, [(user, uid, _blank(phone), _blank(nick), table, _blank(data))
                                       for uid, phone, nick, table, data in rows]))
    return data_headers, union_view_rows(context, file_rows), '\n'.join(sources)
