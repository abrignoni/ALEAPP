__artifacts_v2__ = {
    "developerVerifierInstalls": {
        "name": "Android Developer Verifier - App Install Metadata",
        "description": "Rows of the AppInstallMetadata table in the app_install_metadata.db of "
                       "the Android Developer Verifier app (com.google.android.verifier): one "
                       "row per session_id the store kept, with the package name and the "
                       "SHA-256 digest of a signing certificate held in the row's metadata "
                       "blob, and the row's created_at time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "The metadata column is a protobuf message whose field 1 is base64 text of a "
                 "second protobuf message; Package Name and Signing Certificate SHA-256 are "
                 "fields 1 and 2 of that message's field 2. Those two names were assigned "
                 "from the data. The app's code (version 1.0.991779013) was read for "
                 "created_at and for row removal only. On samsung_a166u_a16_known_20261116, "
                 "samsung_a166u_a16_known_20261117 and dragna_pixel9a_a16, the digest equalled "
                 "the SHA-256 of a signing certificate recorded for the same package in "
                 "packages.xml on every row whose package was listed there (17 of 17, 40 of "
                 "40 and 49 of 49). On 5, 8 and 2 of those rows the match was a past signing "
                 "certificate (pastSigs), not the current signer. Rows whose package was not "
                 "in packages.xml (1 of 18, 0 of 40 and 8 of 57) are kept, so a row can name "
                 "a package that is not in packages.xml at extraction. A row does not show "
                 "that the install completed. Created is created_at, Unix milliseconds, shown "
                 "in UTC and cut to the whole second. In version 1.0.991779013 of the app, "
                 "created_at is the clock time when the app stored the row; its relation to "
                 "the install itself is not established. On those three images, for the "
                 "packages listed in packages.xml, it was never later than the package's ut "
                 "value there, and it was within two minutes of it on 6 of 17, 29 of 40 and "
                 "44 of 49 rows; the two A166U images share 15 rows. Session ID is the "
                 "session_id column as stored. The store does not keep every row: of the 18 "
                 "rows on the first A166U image, the 3 oldest were gone from the second image "
                 "a day later and the other 15 were unchanged. In version 1.0.991779013 a "
                 "cleanup worker deletes rows whose created_at is older than a time-to-live; "
                 "the time-to-live value was not read. Other fields of the metadata blob (two "
                 "pairs of integers that read as seconds and nanoseconds, exactly 10 days "
                 "apart on all 115 rows, a 70 to 72 byte value, an 8-byte value and small "
                 "integers) are not reported, since their meaning is not established. When a "
                 "row's metadata cannot be decoded, its Package Name and Signing Certificate "
                 "SHA-256 are empty and the row is kept. Android User is the user whose "
                 "storage holds the database (0 under data/data); Android User held 0 on "
                 "every row of the three images. When the input holds more than one copy of "
                 "the database, the rows of every copy are listed together, each copy in "
                 "created_at order, and each copy is named as a source. Copies of one "
                 "user's database under the data/data and data/user/<n> spellings are both "
                 "read when they differ, and a row they share is listed once; no column says "
                 "which copy a row came from.",
        "paths": ('*/com.google.android.verifier/databases/app_install_metadata.db*',),
        "output_types": "standard",
        "artifact_icon": "shield",
        "sample_data": {
            "dragna_pixel9a_a16": "Android 16 | 57 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows (AppInstallMetadata empty)",
            "s20fe_a13": "Android 13 | 0 rows (no app_install_metadata.db)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 18 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 40 rows",
        },
    },
}

import base64
import binascii
import struct
from datetime import datetime, timedelta, timezone

from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, decode_protobuf, get_sqlite_db_records, \
    logfunc

_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# Pin the two fields that are reported, so a blob decodes the same way on every row: the
# outer field 1 is base64 text, and the inner field 2 is a message holding the package name
# and the certificate digest. Fields not named here are left to the decoder's guess and
# are not read.
_OUTER_TYPEDEF = {'1': {'name': '', 'type': 'bytes'}}
_INNER_TYPEDEF = {'2': {'name': '', 'type': 'message', 'message_typedef': {
    '1': {'name': '', 'type': 'bytes'},
    '2': {'name': '', 'type': 'bytes'},
}}}


def _install_fields(blob):
    '''(package name, certificate digest hex) from a metadata blob, or ('', '').'''
    try:
        outer, _ = decode_protobuf(bytes(blob), _OUTER_TYPEDEF)
        inner, _ = decode_protobuf(base64.b64decode(outer['1'], validate=True),
                                   _INNER_TYPEDEF)
        app = inner['2']
        package = app.get('1', b'')
        digest = app.get('2', b'')
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, binascii.Error,
            DecodeError, struct.error) as ex:
        logfunc('Android Developer Verifier - App Install Metadata: metadata not decoded '
                f'({type(ex).__name__})')
        return '', ''
    package = package.decode('utf-8', 'replace') if isinstance(package, bytes) else str(package)
    digest = digest.hex() if isinstance(digest, bytes) else ''
    return package, digest


def _created(value):
    '''created_at is Unix milliseconds (Instant.toEpochMilli in the app); whole seconds, UTC.'''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(seconds=value // 1000)
    except OverflowError:
        return ''


@artifact_processor
def developerVerifierInstalls(context):
    file_rows = []
    source_paths = []
    for file_found, user in user_files(context, 'app_install_metadata.db',
                                       keep_differing_views=True):
        source_paths.append(file_found)
        copy_rows = []
        db_records = get_sqlite_db_records(file_found, '''
            SELECT created_at, session_id, metadata
            FROM AppInstallMetadata
            ORDER BY created_at
        ''')
        for row in db_records:
            package, digest = _install_fields(row[2]) if row[2] is not None else ('', '')
            copy_rows.append((_created(row[0]), package, digest, row[1], user))
        file_rows.append((file_found, copy_rows))
    data_list = union_view_rows(context, file_rows)

    data_headers = (('Created', 'datetime'), 'Package Name',
                    ('Signing Certificate SHA-256', 'hash'), 'Session ID', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
