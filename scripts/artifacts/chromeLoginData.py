__artifacts_v2__ = {
    "get_chromeLoginData": {
        "name": "Chromium - Login Data",
        "description": "Rows of the logins table of the Login Data database of Chromium based browsers, with the stored password value decrypted where it carries the v10 prefix and the result passes a padding and text check.",
        "author": "@abrignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-03-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Created Time is date_created read as microseconds since 1601-01-01 UTC, shown to the second. "
                 "Chromium binds the column that way: "
                 "https://github.com/chromium/chromium/blob/f944233df11d0ed7beaef976919b6df3bf95e23d/components/password_manager/core/browser/password_store/login_database.cc#L240 "
                 "and "
                 "https://github.com/chromium/chromium/blob/f944233df11d0ed7beaef976919b6df3bf95e23d/sql/statement.cc#L43 "
                 ". A stored 0 is shown blank. The same file converts a database of schema version 8 or lower "
                 "from seconds since 1970 (lines 823 to 833); this artifact does not handle such a database. "
                 "Password: at Chromium tag 120.0.6099.230 the build for Android uses os_crypt_posix.cc, which "
                 "encrypts with AES-128-CBC under a key derived from a fixed text (PBKDF2, one iteration), an "
                 "initialization vector of 16 spaces, and the prefix v10: "
                 "https://github.com/chromium/chromium/blob/cd2ca78927de15f20169009a0799d02aa5120b4c/components/os_crypt/sync/os_crypt_posix.cc#L39-L55 "
                 "and "
                 "https://github.com/chromium/chromium/blob/cd2ca78927de15f20169009a0799d02aa5120b4c/components/os_crypt/sync/BUILD.gn#L40-L41 "
                 ". Other Chromium versions and other browsers were not read. A v10 value is decrypted with "
                 "that key and shown only when the PKCS#7 padding is valid and the result is UTF-8 text; a "
                 "wrong key passes the padding test about once in 256 values, so the check lowers that risk "
                 "and does not remove it. Password Status says what was done with each stored value: blank "
                 "when password_value is empty, otherwise decrypted, not decrypted with the reason, or no v10 "
                 "prefix with the number of stored bytes. A value without the v10 prefix is not shown; "
                 "os_crypt_posix.cc reads such a value as clear text (lines 115 to 124). On the tested images "
                 "42 rows were reported on 8 images: password_value was empty on 34, a v10 value that passed "
                 "both checks on 7, and a v10 value that failed the padding check on 1; date_created was 0 on "
                 "9 and a 1601 microsecond value on 33. The padding failure was seen on that one row; the "
                 "other not decrypted outcomes and the no prefix outcome were exercised with constructed "
                 "values only. Last Used Time is date_last_used, which Chromium describes as when the user "
                 "last used the login to log in to the site, updated after a successful form submission; it "
                 "defaults to the created time, except for logins migrated from an older preferred flag "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/components/password_manager/core/browser/password_form.h#L349-L356), "
                 "so a value close to Created Time does not show a later login. On the 4 tested rows with a "
                 "value it was within a minute of Created Time. Password Modified Time is "
                 "date_password_modified, when the password value was last changed "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/components/password_manager/core/browser/password_form.h#L364); "
                 "a database upgraded from a schema version below 30 had it filled with the created time "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/components/password_manager/core/browser/password_store/login_database.cc#L856-L859). "
                 "Both are stored the way date_created is "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/components/password_manager/core/browser/password_store/login_database.cc#L263-L267), "
                 "and a stored 0 is shown blank. Federation URL is federation_url as stored: the origin of the "
                 "identity provider used for a federated login "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/components/password_manager/core/browser/password_form.h#L415). "
                 "A database whose table lacks one of these columns gives a blank. Browser Name comes from the "
                 "app package by a text match: brave, microsoft (shown as Edge), opera and android.chrome. The "
                 "app_sbrowser folder is shown as Samsung Internet. A store in an app_webview folder is shown "
                 "by its package name, also when the package is a browser's. Any other app is shown by its "
                 "package name, or Unknown when the path has none. Android User is the user in the path (0 for "
                 "data/data) and is blank for a file outside an app data folder.",
        "paths": ('*/app_chrome/Default/Login Data*', '*/app_sbrowser/Default/Login Data*', '*/app_opera/Login Data*', '*/app_webview/Default/Login Data*'),
        "output_types": "standard",
        "artifact_icon": "key",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 0 rows",
            "pixel7a_a14": "Android 14 | 3 rows",
            "samsungs20_a13": "Android 13 | com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 0 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 1 row",
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 3 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 12 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 8 rows",
            "pixel3_a12": "Android 12 | 12 rows",
            "russell_a14": "Android 14 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "sharon_a13": "Android 13 | 2 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    }
}

import datetime
import os
import sqlite3

from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, artifact_processor
from scripts.artifacts.chrome import browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files


_EPOCH_1601 = datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)


def decrypt(ciphertxt, key=b"peanuts"):
    '''Returns (password text, status) for a stored password_value.

    Only a value carrying the v10 prefix is decrypted, with the fixed key
    Chromium's os_crypt_posix.cc uses. The text is returned only when the
    PKCS#7 padding is valid and the result is UTF-8.'''
    if not ciphertxt:
        return '', ''
    if isinstance(ciphertxt, str):
        ciphertxt = ciphertxt.encode('utf-8', 'surrogateescape')
    if not ciphertxt.startswith(b'v10'):
        return '', f'No v10 prefix, not decrypted ({len(ciphertxt)} bytes stored)'
    ciphertxt = ciphertxt[3:]
    if len(ciphertxt) == 0 or len(ciphertxt) % 16 != 0:
        return '', 'Not decrypted: length is not a multiple of the AES block size'
    salt = b"saltysalt"
    derived_key = PBKDF2(key, salt, 0x10, 1)
    iv = b" "*0x10
    cipher = AES.new(derived_key, AES.MODE_CBC, IV=iv)
    plaintxt_pad = cipher.decrypt(ciphertxt)
    pad = plaintxt_pad[-1]
    if pad < 1 or pad > 16 or plaintxt_pad[-pad:] != bytes([pad]) * pad:
        return '', 'Not decrypted: padding not valid with the fixed key'
    try:
        plaintxt = plaintxt_pad[:-pad].decode('utf-8')
    except UnicodeDecodeError:
        return '', 'Not decrypted: result is not UTF-8 text'
    return plaintxt, 'Decrypted (v10, fixed key)'


def stored_time(value):
    '''A stored time as microseconds since 1601-01-01 UTC, to the second.'''
    if not isinstance(value, int) or value <= 0:
        return ''
    try:
        return _EPOCH_1601 + datetime.timedelta(seconds=value // 1000000)
    except OverflowError:
        return ''


@artifact_processor
def get_chromeLoginData(context):
    files_found = unique_files(context)
    all_data = []

    data_headers = ['Created Time', 'Username', 'Password', 'Password Status', 'Origin URL', 'Blacklisted by User',
                    'Last Used Time', 'Password Modified Time', 'Federation URL']
    lava_data_headers = data_headers.copy()
    for index in (0, 6, 7):
        lava_data_headers[index] = (lava_data_headers[index], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']

    report_files = []

    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'Login Data':  # skip -journal and other files
            continue
        if 'app_sbrowser' not in file_found and '.magisk' in file_found and 'mirror' in file_found:
            continue  # Skip sbin/.magisk/mirror/data/.. , it should be duplicate data
        browser_name = browser_label(file_found)
        user = android_user(context.get_relative_path(file_found))

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue

        # One unreadable database must not end the artifact: a Login Data file
        # left with a non-empty rollback journal cannot be read through a
        # read-only handle, because SQLite has to write to replay and clear it.
        try:
            cursor = db.cursor()
            columns = {row[1] for row in cursor.execute('PRAGMA table_info(logins)')}
            # Older schemas lack some of these; a missing one is read as NULL
            last_used, modified, federation = (
                name if name in columns else 'NULL'
                for name in ('date_last_used', 'date_password_modified', 'federation_url'))
            cursor.execute(f'''
        SELECT
        username_value,
        password_value,
        date_created,
        origin_url,
        blacklisted_by_user,
        {last_used},
        {modified},
        {federation}
        FROM logins
        ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} login data in {file_found}: {ex}')
            continue
        finally:
            db.close()

        if len(all_rows) > 0:
            report_files.append(file_found)

            data_list = []
            for row in all_rows:
                password, password_status = decrypt(row[1])
                data_list.append((stored_time(row[2]), row[0], password, password_status, row[3], row[4],
                                  stored_time(row[5]), stored_time(row[6]), row[7] or ''))

            data_list = [row + (browser_name, user) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Login Data available')

    return all_data_headers, all_data, '\n'.join(report_files)
