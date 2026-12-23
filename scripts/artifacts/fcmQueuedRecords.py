"""Reads the records of every fcm_queued_messages.ldb store found, for the FCM artifacts.

The store is a LevelDB, so one record can sit in several table files, and an extraction can
carry the same store under more than one storage path. Each record is returned once per
Android user: a record is the same one when the time in its key, its package and its payload
are all equal. The whole key is not compared, because the reader returns the key of a record
from a .log file without its last eight characters.
"""

import datetime
import os
import re
from collections import namedtuple

from scripts.artifacts.storagePathViews import android_user, canonical_path, snapshot_key, unique_files
from scripts.ccl.ccl_android_fcm_queued_messages import FcmIterator
from scripts.ilapfuncs import logfunc

STORE_DIR = 'fcm_queued_messages.ldb'

FcmPush = namedtuple('FcmPush', 'timestamp package key key_values user')

_CACHE = {}


def _utc(value):
    """The reader returns a naive datetime counted from the Unix epoch; mark it UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=datetime.timezone.utc)
    return value.astimezone(datetime.timezone.utc)


def _user(relative):
    """The Android user of a store folder. A rollback copy names it in misc_ce/<user>/rollback."""
    snapshot = re.search(r'/misc_(?:ce|de)/(\d+)/rollback/', f'/{relative}'.replace('\\', '/'))
    return snapshot.group(1) if snapshot else android_user(relative)


def _store_dirs(context):
    """Every staged folder of a store, the preferred storage spelling of each first."""
    folders = []
    for file_found in unique_files(context, keep_differing_views=True):
        folder = os.path.dirname(str(file_found))
        if os.path.basename(folder) == STORE_DIR and os.path.isfile(file_found) and folder not in folders:
            folders.append(folder)
    return folders


def fcm_records(context, packages=None):
    """([FcmPush], store folders read as newline joined text).

    With packages, only the records of those apps are returned.
    """
    folders = _store_dirs(context)
    cache_key = tuple(folders)
    if cache_key not in _CACHE:
        records = []
        seen = set()
        for folder in folders:
            relative = context.get_relative_path(folder)
            store = snapshot_key(relative) or canonical_path(relative)[0]
            user = _user(relative)
            try:
                with FcmIterator(folder) as iterator:
                    for record in iterator:
                        identity = (store, record.key.split('%', maxsplit=1)[0], record.package,
                                    tuple(sorted(record.key_values.items())))
                        if identity in seen:
                            continue
                        seen.add(identity)
                        records.append(FcmPush(_utc(record.timestamp), record.package, record.key,
                                               record.key_values, user))
            except Exception as error:  # pylint: disable=broad-exception-caught
                # The LevelDB and protobuf readers raise many types on a damaged file. The
                # records read before the fault are kept, and so are the other stores.
                logfunc(f'FCM: could not read all of {relative}: {error}')
        _CACHE.clear()
        _CACHE[cache_key] = records
    records = _CACHE[cache_key]
    if packages is not None:
        records = [record for record in records if record.package in packages]
    return records, '\n'.join(folders)
