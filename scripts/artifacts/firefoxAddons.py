__artifacts_v2__ = {
    "firefoxAddons": {
        "name": "Firefox - Add-ons",
        "description": "Add-ons listed in the extensions.json of each Gecko browser profile on the device "
                       "(run on Firefox, Fennec F-Droid and Tor Browser; any other app with a Gecko profile under "
                       "files/mozilla is read the same way and was not run): install and update times, ID, name, "
                       "version, location, enabled state, source and the UUID of the add-on's storage.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per entry in the addons array of extensions.json, for every Gecko profile found under an app's files/mozilla folder, all types (extension and theme rows were seen). App Package is the folder name before files/mozilla and Android User comes from the storage path, so each browser and each Android user keeps its own rows; the same profile seen under data/data and data/user/0 is read once. Installed and Updated are installDate and updateDate, stored as milliseconds since 1970 UTC. When an add-on is installed Firefox sets updateDate to the current time and installDate to the earlier install's date, or to the same time on a first install (https://github.com/mozilla-firefox/firefox/blob/3682546ac2c02610537306ca16849de2c24aea45/toolkit/mozapps/extensions/internal/XPIInstall.sys.mjs#L2354-L2355 for an install from a file, #L2856-L2861 for a download); a built-in add-on gets an installDate only (https://github.com/mozilla-firefox/firefox/blob/3682546ac2c02610537306ca16849de2c24aea45/toolkit/mozapps/extensions/internal/XPIInstall.sys.mjs#L4906 and #L4986), and Updated was blank on all 83 app-builtin rows of the images run. In known data (emu_a15_firefox_addons_k2_activity_20261217, Firefox 162.0.1) Installed of each of the three add-ons installed from addons.mozilla.org equalled the device time logged for the Add tap on its permission prompt, to the second; the Add to Firefox tap on the site was about 10 seconds earlier. Location, Type, Active, User Disabled and App Disabled are reported as stored. App Disabled held false on all 101 rows of the images run. In known data, switching an add-on off on its add-on page left Active false and User Disabled true (emu_a15_firefox_addons_k3_removed_disabled_20261217), and a removed add-on had no entry. Source URI is the sourceURI field as stored. It held an addons.mozilla.org download URL for the known data add-ons; for NoScript in Tor Browser it held a file URL in the app's own folder on 6 images and an https Mozilla add-on URL on 2 (cookbook_a11, pixel3_a11); it was blank on all 83 app-builtin rows. Storage UUID is the add-on's value in the extensions.webextensions.uuids pref of the same profile's prefs.js, the host of its moz-extension:// URLs (https://github.com/mozilla-firefox/firefox/blob/c32abda0190531351e22da36334f18f9e994d474/toolkit/components/extensions/Extension.sys.mjs#L343-L360) and, on the images run, the name of its storage/default/moz-extension+++<UUID> folder. It can be compared with the host of moz-extension:// URLs found elsewhere in the profile; which stores hold such URLs was not measured. Firefox removes the entry when the add-on is removed unless extensions.webextensions.keepUuidOnUninstall is set (https://github.com/mozilla-firefox/firefox/blob/c32abda0190531351e22da36334f18f9e994d474/toolkit/components/extensions/Extension.sys.mjs#L651-L654). Not read: the add-on files in extensions/*.xpi and the extensions' manifests, addons.json, addonStartup.json.lz4, extension-preferences.json, extension-settings.json and the extension-store folder.",
        "paths": ('*/files/mozilla/*/extensions.json',
                  '*/files/mozilla/*/prefs.js'),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "emu_a15_firefox_addons_k1_installed_20261217": "Android 15 | Firefox 162.0.1 | 9 rows",
            "emu_a15_firefox_addons_k2_activity_20261217": "Android 15 | Firefox 162.0.1 | 9 rows",
            "emu_a15_firefox_addons_k3_removed_disabled_20261217": "Android 15 | Firefox 162.0.1 | 8 rows",
            "pixel7a_a14": "Android 14 | Firefox | 6 rows",
            "pixel3_a12": "Android 12 | Firefox, Tor Browser | 13 rows",
            "pixel3_a11": "Android 11 | Firefox, Tor Browser | 11 rows",
            "hickman_a13": "Android 13 | Firefox, Tor Browser | 13 rows",
            "emu_a15_oss_v9": "Android 15 | Firefox, Fennec F-Droid, Tor Browser | 15 rows",
            "cookbook_a11": "Android 11 | Tor Browser | 6 rows",
            "russell_a14": "Android 14 | Tor Browser | 4 rows",
            "russell_pixel6a_a13": "Android 13 | Tor Browser | 4 rows",
            "hc_pixel8pro_a17": "Android 17 | Tor Browser | 3 rows",
        },
    },
    "firefoxAddonStorage": {
        "name": "Firefox - Add-on Storage",
        "description": "Keys and values the add-ons of a Gecko browser profile kept in three stores: "
                       "IndexedDB (browser.storage.local and any database the add-on made itself), the older "
                       "storage.js file, and browser.storage.sync records in storage-sync.sqlite. One row per key.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per stored key. Storage Area storage.local is the IndexedDB database webExtensions-storage-local, object store storage-local-data (https://github.com/mozilla-firefox/firefox/blob/c32abda0190531351e22da36334f18f9e994d474/toolkit/components/extensions/ExtensionStorageIDB.sys.mjs#L27-L28), in the add-on's storage/default/moz-extension+++<UUID> folder, read with ccl_mozilla_reader (installed with mister_skinnylegs; if it is not installed the module logs that and skips these databases, a path not run on any image). Any other IndexedDB database in that folder is reported with Storage Area IndexedDB; none was seen in the images run. Storage Area storage.local (JSON file) is the older storage.local file browser-extension-data/<add-on ID>/storage.js (https://github.com/mozilla-firefox/firefox/blob/c32abda0190531351e22da36334f18f9e994d474/toolkit/components/extensions/ExtensionStorage.sys.mjs#L186-L200 and #L522-L523); after its data is moved to IndexedDB Firefox moves it to a unique name made from storage.js.migrated (https://github.com/mozilla-firefox/firefox/blob/c32abda0190531351e22da36334f18f9e994d474/toolkit/components/extensions/ExtensionStorageIDB.sys.mjs#L712-L723). Any file there whose name starts with storage.js is read and Database holds its name; no migrated file was in the images run. Storage Area storage.sync is a record in storage-sync.sqlite (https://github.com/mozilla-firefox/firefox/blob/c32abda0190531351e22da36334f18f9e994d474/toolkit/components/extensions/ExtensionStorageSyncKinto.sys.mjs#L332), whose collection_name held default/<add-on ID>; Key and Value are the record's key and data fields, and its other fields are not reported; a record marked deleted would still be listed, and none was in the images run. Database and Object Store are blank on storage.sync rows, and Object Store on JSON file rows. Add-on ID comes from the profile's UUID map for IndexedDB rows and from the folder or collection name for the others; Name is the add-on's name in the same profile's extensions.json. Value is the stored value: text and numbers as they are, objects and arrays as JSON with keys sorted. The largest values in the images run were 1 to 2 million characters long. Key and Value are not interpreted: what a key means is up to each add-on. In known data (emu_a15_firefox_addons_k2_activity_20261217) a site switched off in Dark Reader appeared, among Dark Reader's rows, only in its storage.sync key disabledFor, a site disabled in Privacy Badger in its storage.local key settings_map, and a LeechBlock NG block set (name, sites, times) in storage.local keys such as setName1, sites1 and times1. After LeechBlock NG was removed its storage folder was gone and it had no rows (emu_a15_firefox_addons_k3_removed_disabled_20261217). Values held in a separate file of the IndexedDB .files folder are read when the file is present.",
        "paths": ('*/files/mozilla/*/extensions.json',
                  '*/files/mozilla/*/prefs.js',
                  '*/files/mozilla/*/storage-sync.sqlite*',
                  '*/files/mozilla/*/browser-extension-data/*/storage.js*',
                  '*/files/mozilla/*/storage/default/moz-extension+++*/idb/*'),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_firefox_addons_k1_installed_20261217": "Android 15 | Firefox 162.0.1 | 18 rows",
            "emu_a15_firefox_addons_k2_activity_20261217": "Android 15 | Firefox 162.0.1 | 432 rows",
            "emu_a15_firefox_addons_k3_removed_disabled_20261217": "Android 15 | Firefox 162.0.1 | 37 rows",
            "pixel7a_a14": "Android 14 | Firefox | 0 rows (no file matched the storage paths)",
            "pixel3_a12": "Android 12 | Tor Browser | 22 rows",
            "pixel3_a11": "Android 11 | Tor Browser | 10 rows",
            "hickman_a13": "Android 13 | Tor Browser | 10 rows",
            "emu_a15_oss_v9": "Android 15 | Tor Browser | 8 rows",
            "cookbook_a11": "Android 11 | Tor Browser | 6 rows",
            "russell_a14": "Android 14 | Tor Browser | 4 rows",
            "russell_pixel6a_a13": "Android 13 | Tor Browser | 4 rows",
            "hc_pixel8pro_a17": "Android 17 | Tor Browser | 9 rows",
        },
    },
}

import json
import os
import pathlib
import re
import sqlite3
import struct

from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_path,
                               logfunc, open_sqlite_db_readonly)
from scripts.artifacts.storagePathViews import android_user, unique_files

try:
    from ccl_mozilla_reader import ccl_moz_indexeddb
except ImportError:  # installed with mister_skinnylegs (requirements-msl-lock.txt)
    ccl_moz_indexeddb = None

_READ_ERRORS = (OSError, ValueError, KeyError, TypeError, EOFError, IndexError,
                struct.error, sqlite3.Error, UnicodeError)

_UUID = re.compile(r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')
_PREF_ESCAPES = {'"': '"', "'": "'", '\\': '\\', 'n': '\n', 'r': '\r'}
_HEX = '0123456789abcdefABCDEF'


def _pref_string(text, start):
    """(value, end) for the quoted string at text[start], decoded as Firefox's pref parser
    decodes it (modules/libpref/parser/src/lib.rs, get_string_token), or (None, end) when it
    is malformed."""
    quote = text[start]
    out, i, bad = [], start + 1, False
    while i < len(text):
        c = text[i]
        if c == quote:
            return (None if bad else ''.join(out)), i + 1
        if c != '\\':
            out.append(c)
            i += 1
            continue
        nxt = text[i + 1:i + 2]
        if nxt in _PREF_ESCAPES:
            out.append(_PREF_ESCAPES[nxt])
            i += 2
        elif nxt == 'x' and len(text[i + 2:i + 4]) == 2 and all(h in _HEX for h in text[i + 2:i + 4]):
            value = int(text[i + 2:i + 4], 16)
            bad = bad or value == 0
            out.append(chr(value))
            i += 4
        elif nxt == 'u' and len(text[i + 2:i + 6]) == 4 and all(h in _HEX for h in text[i + 2:i + 6]):
            value = int(text[i + 2:i + 6], 16)
            i += 6
            if 0xD800 <= value <= 0xDBFF and text[i:i + 2] == '\\u':
                low = text[i + 2:i + 6]
                if len(low) == 4 and all(h in _HEX for h in low) and 0xDC00 <= int(low, 16) <= 0xDFFF:
                    out.append(chr(0x10000 + ((value - 0xD800) << 10) + (int(low, 16) - 0xDC00)))
                    i += 6
                    continue
            if value == 0 or 0xD800 <= value <= 0xDFFF:
                bad = True
            else:
                out.append(chr(value))
        else:
            bad = True
            i += 1
    return None, i


def _pref_tokens(text):
    """Tokens of a prefs.js text as Firefox's pref parser splits it (lib.rs, get_token)."""
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in ' \t\r\n':
            i += 1
        elif c == '#' or text.startswith('//', i):
            end = text.find('\n', i)
            i = n if end < 0 else end + 1
        elif text.startswith('/*', i):
            end = text.find('*/', i + 2)
            if end < 0:
                yield 'error', ''
                return
            i = end + 2
        elif c in '"\'':
            value, i = _pref_string(text, i)
            yield ('string', value) if value is not None else ('error', '')
        elif c in '(),;':
            yield 'char', c
            i += 1
        elif c.isalnum() or c in '_-+.':
            start = i
            while i < n and (text[i].isalnum() or text[i] in '_-+.'):
                i += 1
            yield 'word', text[start:i]
        else:
            yield 'error', c
            i += 1


def string_prefs(text):
    """{name: value} for every complete user_pref("name", "string value"); statement."""
    prefs, statement = {}, []
    for token in _pref_tokens(text):
        if token == ('word', 'user_pref'):
            statement = []
        statement.append(token)
        if token != ('char', ';'):
            continue
        if (len(statement) == 7 and statement[0] == ('word', 'user_pref')
                and statement[1] == ('char', '(') and statement[2][0] == 'string'
                and statement[3] == ('char', ',') and statement[4][0] == 'string'
                and statement[5] == ('char', ')')):
            prefs[statement[2][1]] = statement[4][1]
        statement = []
    return prefs


class _ReaderPath(type(pathlib.Path())):
    """The path handed to ccl_mozilla_reader, which opens each database at as_uri().

    The standard as_uri() loses the extended-length prefix Windows needs for a path over 260
    characters (Python 3.14), or writes it in a form SQLite refuses (3.13 and earlier). An
    add-on's database can sit deeper than that, so this returns the form ALEAPP's own SQLite
    opens use.
    """

    def as_uri(self):
        return f'file:{get_sqlite_db_path(self)}'


def _norm(path):
    return str(path).replace('\\', '/')


def _profile_of(path):
    """(profile folder, rest) for a path under <...>/files/mozilla/<profile>/<rest>."""
    norm = _norm(path)
    marker = '/files/mozilla/'
    at = norm.rfind(marker)
    if at < 0:
        return None, None
    profile_and_rest = norm[at + len(marker):].split('/', 1)
    if len(profile_and_rest) != 2:
        return None, None
    return norm[:at + len(marker)] + profile_and_rest[0], profile_and_rest[1]


def _package(relative_profile):
    """The app package: the path segment just before files/mozilla."""
    parts = _norm(relative_profile).split('/')
    try:
        index = len(parts) - 1 - parts[::-1].index('files')
    except ValueError:
        return ''
    return parts[index - 1] if index >= 1 else ''


class _Profile:
    def __init__(self, folder):
        self.folder = folder
        self.files = {}
        self._uuids = None
        self._addons = None

    def uuids(self):
        """{add-on ID: UUID} from the extensions.webextensions.uuids pref; {} when absent."""
        if self._uuids is None:
            self._uuids = {}
            path = self.files.get('prefs.js')
            if path:
                try:
                    with open(path, encoding='utf-8', errors='replace') as handle:
                        mapping = json.loads(string_prefs(handle.read()).get('extensions.webextensions.uuids', '{}'))
                    if isinstance(mapping, dict):
                        self._uuids = {k: v for k, v in mapping.items()
                                       if isinstance(k, str) and isinstance(v, str) and _UUID.fullmatch(v)}
                except _READ_ERRORS:
                    logfunc(f'Firefox Add-ons: could not read the add-on UUID map in {path}')
        return self._uuids

    def addons(self):
        """The addons list of extensions.json, or None when it cannot be read."""
        if self._addons is None:
            path = self.files.get('extensions.json')
            if not path:
                return None
            try:
                with open(path, encoding='utf-8') as handle:
                    document = json.load(handle)
                addons = document.get('addons') if isinstance(document, dict) else None
                self._addons = [a for a in addons if isinstance(a, dict)] if isinstance(addons, list) else []
            except _READ_ERRORS:
                logfunc(f'Firefox Add-ons: could not read {path}')
                self._addons = []
        return self._addons

    def names(self):
        """{add-on ID: defaultLocale name}; an ID listed twice with different names gets none."""
        names, clash = {}, set()
        for addon in self.addons() or []:
            locale = addon.get('defaultLocale') if isinstance(addon.get('defaultLocale'), dict) else {}
            addon_id, name = addon.get('id'), locale.get('name')
            if not isinstance(addon_id, str) or not isinstance(name, str):
                continue
            if addon_id in names and names[addon_id] != name:
                clash.add(addon_id)
            names.setdefault(addon_id, name)
        for addon_id in clash:
            del names[addon_id]
        return names


def _profiles(files):
    profiles = {}
    for path in files:
        folder, rest = _profile_of(path)
        if folder is None:
            continue
        profile = profiles.setdefault(folder, _Profile(folder))
        if rest in ('extensions.json', 'prefs.js', 'storage-sync.sqlite'):
            profile.files[rest] = path
        elif rest.startswith('storage/default/moz-extension+++') and '/idb/' in rest:
            origin = rest.split('/')[2]
            profile.files.setdefault('idb', {}).setdefault(origin, os.path.join(
                folder, 'storage', 'default', origin, 'idb'))
        elif rest.startswith('browser-extension-data/'):
            parts = rest.split('/')
            if len(parts) == 3 and parts[2].startswith('storage.js'):
                profile.files.setdefault('json', []).append((parts[1], parts[2], path))
    return profiles


def _ms(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    return convert_unix_ts_to_utc(value / 1000)


def _cell(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (str, int, float)):
        return value
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


@artifact_processor
def firefoxAddons(context):
    data_headers = (('Installed', 'datetime'), ('Updated', 'datetime'), 'App Package', 'Android User',
                    'Add-on ID', 'Name', 'Version', 'Type', 'Location', 'Active (as stored)',
                    'User Disabled (as stored)', 'App Disabled (as stored)', 'Source URI',
                    'Storage UUID')
    data_list, sources = [], []
    profiles = _profiles(unique_files(context))
    for folder in sorted(profiles):
        profile = profiles[folder]
        addons = profile.addons()
        if addons is None:
            continue
        relative = context.get_relative_path(folder)
        package, user = _package(relative), android_user(relative + '/x')
        uuids = profile.uuids()
        for addon in addons:
            locale = addon.get('defaultLocale') if isinstance(addon.get('defaultLocale'), dict) else {}
            addon_id = addon.get('id')
            data_list.append((
                _ms(addon.get('installDate')), _ms(addon.get('updateDate')), package, user,
                _cell(addon_id), _cell(locale.get('name')), _cell(addon.get('version')),
                _cell(addon.get('type')), _cell(addon.get('location')), _cell(addon.get('active')),
                _cell(addon.get('userDisabled')), _cell(addon.get('appDisabled')),
                _cell(addon.get('sourceURI')),
                uuids.get(addon_id, '') if isinstance(addon_id, str) else ''))
        sources.append(profile.files['extensions.json'])
        if 'prefs.js' in profile.files:
            sources.append(profile.files['prefs.js'])
    return data_headers, data_list, '\n'.join(sources)


def _sync_rows(path):
    """(add-on ID, key, value) of each storage.sync record in storage-sync.sqlite."""
    db = open_sqlite_db_readonly(path)
    if db is None:
        return []
    rows = []
    try:
        for collection, record_id, record in db.execute(
                'SELECT collection_name, record_id, record FROM collection_data '
                'ORDER BY collection_name, record_id'):
            addon_id = collection.split('/', 1)[1] if isinstance(collection, str) and '/' in collection else _cell(collection)
            try:
                parsed = json.loads(record)
            except (TypeError, ValueError):
                rows.append((addon_id, _cell(record_id), _cell(record)))
                continue
            if isinstance(parsed, dict) and 'key' in parsed:
                rows.append((addon_id, _cell(parsed.get('key')), _cell(parsed.get('data'))))
            else:
                rows.append((addon_id, _cell(record_id), _cell(record)))
    finally:
        db.close()
    return rows


@artifact_processor
def firefoxAddonStorage(context):
    data_headers = ('App Package', 'Android User', 'Add-on ID', 'Name', 'Storage Area',
                    'Database', 'Object Store', 'Key', 'Value', 'Storage UUID')
    data_list, sources = [], []
    profiles = _profiles(unique_files(context))
    if ccl_moz_indexeddb is None:
        logfunc('Firefox Add-on Storage: ccl_mozilla_reader is not installed; IndexedDB stores are not read')
    for folder in sorted(profiles):
        profile = profiles[folder]
        relative = context.get_relative_path(folder)
        package, user = _package(relative), android_user(relative + '/x')
        by_uuid = {uuid.lower(): addon for addon, uuid in profile.uuids().items()}
        names = profile.names()
        used_profile_files = False
        for addon_id, file_name, path in sorted(profile.files.get('json', [])):
            try:
                with open(path, encoding='utf-8') as handle:
                    document = json.load(handle)
            except _READ_ERRORS as error:
                logfunc(f'Firefox Add-on Storage: could not read {path}: {type(error).__name__}')
                continue
            if not isinstance(document, dict):
                logfunc(f'Firefox Add-on Storage: {path} does not hold a JSON object')
                continue
            for key, value in document.items():
                data_list.append((package, user, addon_id, names.get(addon_id, ''),
                                  'storage.local (JSON file)', file_name, '', key, _cell(value),
                                  profile.uuids().get(addon_id, '')))
            sources.append(path)
            used_profile_files = True
        for origin, idb_folder in sorted(profile.files.get('idb', {}).items()):
            if ccl_moz_indexeddb is None or not os.path.isdir(idb_folder):
                continue
            uuid = origin.split('+++', 1)[1].split('^', 1)[0]
            addon_id = by_uuid.get(uuid.lower(), '')
            try:
                with ccl_moz_indexeddb.MozillaIndexedDb(_ReaderPath(idb_folder)) as idb:
                    for database in idb.databases:
                        area = ('storage.local' if database.name == 'webExtensions-storage-local'
                                else 'IndexedDB')
                        for store in database.object_stores:
                            try:
                                for record in database.iter_records_for_object_store(store):
                                    data_list.append((package, user, addon_id, names.get(addon_id, ''),
                                                      area, database.name, store.name,
                                                      _cell(record.key.value), _cell(record.value), uuid))
                            except _READ_ERRORS as error:
                                logfunc(f'Firefox Add-on Storage: stopped reading {database.name}/{store.name} '
                                        f'in {idb_folder}: {type(error).__name__}')
                        sources.append(str(database.db_path))
            except _READ_ERRORS as error:
                logfunc(f'Firefox Add-on Storage: could not read {idb_folder}: {type(error).__name__}')
                continue
            used_profile_files = used_profile_files or bool(addon_id)
        sync = profile.files.get('storage-sync.sqlite')
        if sync:
            try:
                rows = _sync_rows(sync)
            except _READ_ERRORS as error:
                logfunc(f'Firefox Add-on Storage: could not read {sync}: {type(error).__name__}')
                rows = []
            uuids = profile.uuids()
            for addon_id, key, value in rows:
                data_list.append((package, user, addon_id, names.get(addon_id, ''), 'storage.sync',
                                  '', '', key, value, uuids.get(addon_id, '')))
            sources.append(sync)
            used_profile_files = used_profile_files or bool(rows)
        if used_profile_files:
            sources.extend(profile.files[name] for name in ('prefs.js', 'extensions.json')
                           if name in profile.files)
    return data_headers, data_list, '\n'.join(sources)
