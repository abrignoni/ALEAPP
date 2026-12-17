__artifacts_v2__ = {
    "chromiumExtensions": {
        "name": "Chromium - Extensions",
        "description": "Browser extensions recorded in the Preferences file of any Android app profile under app_*/Default, which covers Chromium-based browsers such as Samsung Internet and Ultimatum and also matches embedded WebView profiles of other apps: first install and last update times, ID, name, version, install location, whether it came from the web store, the stored state and the reasons it is disabled.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads the extensions.settings dictionary (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/browser/pref_names.h#L70-L72) of the Preferences file of each Android app profile at <package>/app_<name>/Default/Preferences, any package. Embedded WebView profiles of other apps match the same pattern; none held this dictionary on the 12 real images run. One row per entry that records an install location. Entries whose location is COMPONENT (5) or EXTERNAL_COMPONENT (10), which the source describes as parts of the browser itself (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/common/mojom/manifest.mojom#L30-L32, https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/common/mojom/manifest.mojom#L42-L45), are not reported; the run log counts them. No Secure Preferences file was in the file listings of 34 registered Android images (29 of them hold an app_*/Default profile) or in the Ultimatum known data, so none is read. Location values are named after the ManifestLocation enum (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/common/mojom/manifest.mojom#L18-L46), written in upper case without the k prefix. Disable Reasons values are named after the DisableReason enum (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/browser/disable_reason.h#L25-L75) without the DISABLE_ prefix; its two deprecated values (32 and 2097152) are shown as unknown. From Web Store and Installed By Default are the entry's from_webstore and was_installed_by_default values (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/browser/extension_prefs.cc#L2348-L2350). Samsung Internet's source was not read, so its values are named with the same tables on the key names alone, and the time conversion on its rows rests on the shared key names and was not checked against known data. Disable Reasons was stored as a list by Ultimatum 147 (the cited source writes a list, https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/browser/extension_prefs.cc#L2343-L2344) and as one number by Samsung Internet on anne_a15; the number is read as a bitmask, and each list value and each set bit is named. First Install Time and Last Update Time are stored as decimal strings of microseconds since 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/base/time/time.h#L6-L7). Chromium sets both from its clock when it records an install, and keeps the first install time on an update (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/browser/extension_prefs.cc#L1477-L1515, https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/browser/extension_prefs.cc#L2354-L2361). On the known data the first install time was 5 to 30 seconds later than the tap on Add to Chrome, and First Install Time and Last Update Time were identical on every row (no update was made in the test). State (as stored) is the entry's state value as stored: Ultimatum 147 wrote none, so the column was blank on its rows, and Samsung Internet wrote 0 on its one reported row; its meaning is not established here. Browser is Chrome, Brave, Edge or Opera when the package name contains that vendor's string, and the package name otherwise; the Edge test is the string microsoft, so another Microsoft app's profile would be labelled Edge. Known data: emu_a15_ultimatum_ext_k0 to k3 (Android 15 emulator, Ultimatum 147.0.7727.93, a Chromium-based browser, with Dark Reader, LeechBlock NG and uBlock Origin Lite installed from the Chrome Web Store, no account). There Location was INTERNAL (1), From Web Store Yes and Installed By Default No on every row, and Browser and Android User held one value each (one browser, user 0). After Dark Reader was switched off on the extensions page its Disable Reasons was USER_ACTION (1). After LeechBlock NG was removed its entry was gone at the next capture, 28 seconds later; a missing row therefore does not establish that an extension was never installed. On the 12 real images run, Chrome's Preferences held no extensions.settings dictionary on any of them. Samsung Internet's profile was on 9 of them: it held one non-component entry on anne_a15 (From Web Store Yes, Disable Reasons USER_ACTION (1)), only component entries on 4 and no dictionary on 4. Edge held one component entry on samsungs20_a13 and no dictionary on pixel7a_a14. Brave held no dictionary.",
        "paths": ('*/app_*/Default/Preferences',),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "emu_a15_ultimatum_ext_k0_baseline_20261217": "Android 15, Ultimatum 147.0.7727.93 | 0 rows (one component entry, not reported)",
            "emu_a15_ultimatum_ext_k1_installed_20261217": "Android 15, Ultimatum 147.0.7727.93 | 3 rows",
            "emu_a15_ultimatum_ext_k2_activity_20261217": "Android 15, Ultimatum 147.0.7727.93 | 3 rows",
            "emu_a15_ultimatum_ext_k3_removed_disabled_20261217": "Android 15, Ultimatum 147.0.7727.93 | 2 rows",
            "anne_a15": "Android 15, Samsung Internet | 1 row",
            "cookbook_a11": "Android 11 | 0 rows (Samsung Internet held only component entries)",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows (Samsung Internet held only a component entry)",
            "sharon_a13": "Android 13 | 0 rows (Samsung Internet held only a component entry)",
            "sharon_a14": "Android 14 | 0 rows (Samsung Internet held only a component entry)",
            "samsungs20_a13": "Android 13 | 0 rows (Edge held only a component entry)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (no Preferences held extensions.settings)",
            "hc_pixel8pro_a17": "Android 17 | 0 rows (no Preferences held extensions.settings)",
            "s20fe_a13": "Android 13 | 0 rows (no Preferences held extensions.settings)",
            "samsunga53_a14": "Android 14 | 0 rows (no Preferences held extensions.settings)",
            "pixel7a_a14": "Android 14 | 0 rows (no Preferences held extensions.settings)",
            "kevin_pocox7_a15": "Android 15 | 0 rows (no Preferences held extensions.settings)",
        },
    },
    "chromiumExtensionStorage": {
        "name": "Chromium - Extension Storage",
        "description": "Keys and values in the per-extension local, sync and managed settings stores of Chromium-based browsers on Android, one row per key, including keys whose newest record is a deletion.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads, for each Android app profile at <package>/app_<name>/Default (any package), the folders that hold each extension's local, synced and managed settings: Local Extension Settings/<id>, Sync Extension Settings/<id> and Managed Extension Settings/<id> (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/extensions/common/constants.h#L122-L142). Each is a LevelDB database, read with the LevelDB reader in scripts/vendor/ccl. Storage Area is local, sync or managed after the folder. Chromium writes each value as JSON text (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/value_store/leveldb_value_store.cc#L289-L293), and Value (JSON as stored) shows that text, so a string keeps its quotes; bytes that are not valid UTF-8 are replaced, and none were on the known data. Keys are shown as the extension named them; the extensions' own code was not read. One row per key, from the key's newest record still in the .log and .ldb files; every store on the known data held only a .log file, so the .ldb path is unexercised. State is Live; Deleted, value kept when the newest record is a deletion and an earlier value is still in the files; or Deleted, key only when none is. No run produced a Deleted, key only row, and no managed row: the managed folders on the known data held no records. Earlier values of a live key are not shown, and records survive only until LevelDB compaction removes them (https://github.com/google/leveldb/blob/068d5ee1a3ac40dabd00d211d5013af44be55bea/doc/impl.md#L104). Name is the manifest name from the profile's Preferences, blank when Preferences has no entry for the ID. On the known data, with no account signed in, the sync folder was still written, so a row there does not show that anything was synced. Not read: Extension State, Extension Rules, DNR Extension Rules, Extension Scripts, Extension Cookies, Sync App Settings, the Extensions folder (the installed code) and data under chrome-extension origins in IndexedDB, Local Storage or Service Worker. The known data held no IndexedDB folder; its Local Storage and Service Worker stores were not examined for extension data. Known data: emu_a15_ultimatum_ext_k1 to k3 (Android 15 emulator, Ultimatum 147.0.7727.93, a Chromium-based browser, no account). Dark Reader 4.9.135 kept its site list in the sync area: disabledFor held the test site once it was added in Dark Reader's settings, and the sync area grew from 5 keys at k1 to 22 at k2. LeechBlock NG 1.8 kept 383 local keys at k2, among them setName1, sites1, times1, days1 and blockRE1 for the block set made in the test. uBlock Origin Lite had no filteringModeDetails key at k1 and had one at k2, after its default filtering mode was changed; five of its keys, named css.specific.<list> with values up to about 580 KB, were Live at k1 and Deleted, value kept at k2 and k3. After LeechBlock NG was removed its folders were gone, so it had no row at k3. Browser and Android User held one value each on the known data (one browser, user 0); a test tree holding the k2 profile as user 0 under two path spellings, the k3 profile as user 10 and a copy of the profile outside app_* gave 427 plus 44 rows, split by user. None of the 12 real images run held any of these folders, and none was in the file listings of 34 registered Android images, so every row recorded comes from the known data.",
        "paths": ('*/app_*/Default/Preferences',
                  '*/app_*/Default/Local Extension Settings/*',
                  '*/app_*/Default/Sync Extension Settings/*',
                  '*/app_*/Default/Managed Extension Settings/*'),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_ultimatum_ext_k0_baseline_20261217": "Android 15, Ultimatum 147.0.7727.93 | 0 rows (no extension settings folder)",
            "emu_a15_ultimatum_ext_k1_installed_20261217": "Android 15, Ultimatum 147.0.7727.93 | 26 rows",
            "emu_a15_ultimatum_ext_k2_activity_20261217": "Android 15, Ultimatum 147.0.7727.93 | 427 rows",
            "emu_a15_ultimatum_ext_k3_removed_disabled_20261217": "Android 15, Ultimatum 147.0.7727.93 | 44 rows",
            "anne_a15": "Android 15, Samsung Internet | 0 rows (no extension settings folder)",
            "cookbook_a11": "Android 11 | 0 rows (no extension settings folder)",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows (no extension settings folder)",
            "sharon_a13": "Android 13 | 0 rows (no extension settings folder)",
            "sharon_a14": "Android 14 | 0 rows (no extension settings folder)",
            "samsungs20_a13": "Android 13 | 0 rows (no extension settings folder)",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (no extension settings folder)",
            "hc_pixel8pro_a17": "Android 17 | 0 rows (no extension settings folder)",
            "s20fe_a13": "Android 13 | 0 rows (no extension settings folder)",
            "samsunga53_a14": "Android 14 | 0 rows (no extension settings folder)",
            "pixel7a_a14": "Android 14 | 0 rows (no extension settings folder)",
            "kevin_pocox7_a15": "Android 15 | 0 rows (no extension settings folder)",
        },
    },
}

import json
import struct

from scripts.artifacts.chrome import _webkit_to_utc, get_browser_name
from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.vendor.ccl import ccl_leveldb

_READ_ERRORS = (OSError, ValueError, TypeError, KeyError, IndexError, EOFError, struct.error, UnicodeError)

# extensions/common/mojom/manifest.mojom, lines 18 to 46, chromium 33f34ef179f55596f6c2fc8a55878b7ccf6276e4.
_LOCATIONS = {
    0: 'INVALID_LOCATION', 1: 'INTERNAL', 2: 'EXTERNAL_PREF', 3: 'EXTERNAL_REGISTRY',
    4: 'UNPACKED', 5: 'COMPONENT', 6: 'EXTERNAL_PREF_DOWNLOAD', 7: 'EXTERNAL_POLICY_DOWNLOAD',
    8: 'COMMAND_LINE', 9: 'EXTERNAL_POLICY', 10: 'EXTERNAL_COMPONENT',
}
_COMPONENT_LOCATIONS = (5, 10)

# extensions/browser/disable_reason.h, lines 25 to 75, chromium 33f34ef179f55596f6c2fc8a55878b7ccf6276e4.
_DISABLE_REASONS = {
    1 << 0: 'USER_ACTION', 1 << 1: 'PERMISSIONS_INCREASE', 1 << 2: 'RELOAD',
    1 << 3: 'UNSUPPORTED_REQUIREMENT', 1 << 4: 'SIDELOAD_WIPEOUT', 1 << 8: 'NOT_VERIFIED',
    1 << 9: 'GREYLIST', 1 << 10: 'CORRUPTED', 1 << 11: 'REMOTE_INSTALL',
    1 << 13: 'EXTERNAL_EXTENSION', 1 << 14: 'UPDATE_REQUIRED_BY_POLICY',
    1 << 15: 'CUSTODIAN_APPROVAL_REQUIRED', 1 << 16: 'BLOCKED_BY_POLICY', 1 << 19: 'REINSTALL',
    1 << 20: 'NOT_ALLOWLISTED', 1 << 22: 'PUBLISHED_IN_STORE_REQUIRED_BY_POLICY',
    1 << 23: 'UNSUPPORTED_MANIFEST_VERSION', 1 << 24: 'UNSUPPORTED_DEVELOPER_EXTENSION',
    1 << 25: 'UNKNOWN', 1 << 26: 'BLOCKED_BY_CLOUD_POLICY_CHECK', 1 << 27: 'BY_ANOTHER_EXTENSION',
}

# extensions/common/constants.h, lines 122 to 142, chromium 33f34ef179f55596f6c2fc8a55878b7ccf6276e4.
_AREAS = {'Local Extension Settings': 'local', 'Sync Extension Settings': 'sync',
          'Managed Extension Settings': 'managed'}

_LIVE, _DELETED_VALUE, _DELETED_KEY = 'Live', 'Deleted, value kept', 'Deleted, key only'


def _norm(path):
    return str(path).replace('\\', '/')


def _split(path):
    """(profile folder, rest) for a path under <...>/app_<name>/Default/<rest>."""
    norm = _norm(path)
    at = norm.rfind('/Default/')
    if at < 0 or '/app_' not in norm[:at]:
        return None, None
    return norm[:at + len('/Default')], norm[at + len('/Default/'):]


class _Profile:
    def __init__(self, folder):
        self.folder = folder
        self.preferences = None
        self.stores = {}
        self._settings = None

    def settings(self):
        """The extensions.settings dictionary of the profile's Preferences, {} when absent, or None
        when the file cannot be read."""
        if self._settings is None and self.preferences:
            try:
                with open(self.preferences, encoding='utf-8') as handle:
                    document = json.load(handle)
            except _READ_ERRORS as error:
                logfunc(f'Chromium Extensions: could not read {self.preferences}: {type(error).__name__}')
                return None
            extensions = document.get('extensions') if isinstance(document, dict) else None
            settings = extensions.get('settings') if isinstance(extensions, dict) else None
            self._settings = settings if isinstance(settings, dict) else {}
        return self._settings

    def names(self):
        """{extension ID: manifest name} from Preferences."""
        names = {}
        for extension_id, entry in (self.settings() or {}).items():
            manifest = entry.get('manifest') if isinstance(entry, dict) else None
            if isinstance(manifest, dict) and isinstance(manifest.get('name'), str):
                names[extension_id] = manifest['name']
        return names


def _profiles(files):
    profiles = {}
    for path in files:
        folder, rest = _split(path)
        if folder is None:
            continue
        profile = profiles.setdefault(folder, _Profile(folder))
        if rest == 'Preferences':
            profile.preferences = str(path)
            continue
        parts = rest.split('/')
        if len(parts) >= 3 and parts[0] in _AREAS and len(parts[1]) == 32:
            profile.stores.setdefault((parts[0], parts[1]), folder + '/' + parts[0] + '/' + parts[1])
    return profiles


def _time(value):
    """A Preferences time: a decimal string of microseconds since 1601-01-01 UTC."""
    try:
        micros = int(value)
    except (TypeError, ValueError):
        return ''
    if micros <= 0:
        return ''
    try:
        return _webkit_to_utc(micros)
    except (ValueError, OverflowError):
        return ''


def _label(table, value):
    if isinstance(value, bool) or not isinstance(value, int):
        return '' if value is None else str(value)
    return f'{table[value]} ({value})' if value in table else f'unknown ({value})'


def _disable_reasons(value):
    """Name each reason of a stored list (newer releases) or bitmask (older releases)."""
    if value is None:
        return ''
    names = []
    for item in value if isinstance(value, list) else [value]:
        if isinstance(item, bool) or not isinstance(item, int):
            names.append(str(item))
            continue
        if item == 0:
            names.append('NONE (0)')
        for bit in range(64):
            if item & (1 << bit):
                names.append(f'{_DISABLE_REASONS.get(1 << bit, "unknown")} ({1 << bit})')
    return ', '.join(names)


def _yes_no(value):
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    return '' if value is None else str(value)


def _where(context, profile):
    relative = context.get_relative_path(profile.folder)
    return get_browser_name(profile.folder + '/x'), android_user(relative + '/x')


@artifact_processor
def chromiumExtensions(context):
    data_headers = (('First Install Time', 'datetime'), ('Last Update Time', 'datetime'), 'Browser',
                    'Android User', 'Extension ID', 'Name', 'Version', 'Location', 'From Web Store',
                    'Installed By Default', 'State (as stored)', 'Disable Reasons')
    data_list, sources = [], []
    profiles = _profiles(unique_files(context))
    for folder in sorted(profiles):
        profile = profiles[folder]
        browser, user = _where(context, profile)
        settings = profile.settings()
        if settings is None:
            continue
        sources.append(profile.preferences)
        components = 0
        for extension_id, entry in sorted(settings.items()):
            if not isinstance(entry, dict) or entry.get('location') is None:
                continue
            if entry.get('location') in _COMPONENT_LOCATIONS:
                components += 1
                continue
            manifest = entry.get('manifest') if isinstance(entry.get('manifest'), dict) else {}
            data_list.append((
                _time(entry.get('first_install_time')), _time(entry.get('last_update_time')),
                browser, user, extension_id, manifest.get('name', ''), manifest.get('version', ''),
                _label(_LOCATIONS, entry.get('location')), _yes_no(entry.get('from_webstore')),
                _yes_no(entry.get('was_installed_by_default')),
                '' if entry.get('state') is None else str(entry.get('state')),
                _disable_reasons(entry.get('disable_reasons'))))
        if components:
            logfunc(f'Chromium Extensions: {components} component entries in '
                    f'{context.get_relative_path(profile.preferences)} not reported')
    return data_headers, data_list, '\n'.join(sources)


def _newest(folder, context):
    """[(key, state, value)] with the newest record of each key; value is the newest put still in
    the files (None when no put of the key is left)."""
    newest, puts = {}, {}
    try:
        database = ccl_leveldb.RawLevelDb(folder)
    except _READ_ERRORS as error:
        logfunc(f'Chromium Extension Storage: could not open {context.get_relative_path(folder)}: '
                f'{type(error).__name__} {error}')
        return None
    try:
        for record in database.iterate_records_raw():
            key = bytes(record.user_key)
            if key not in newest or record.seq > newest[key][0]:
                newest[key] = (record.seq, record.state)
            if record.state == ccl_leveldb.KeyState.Live:
                if key not in puts or record.seq > puts[key][0]:
                    puts[key] = (record.seq, bytes(record.value or b''))
    except _READ_ERRORS as error:
        logfunc(f'Chromium Extension Storage: stopped reading {context.get_relative_path(folder)} after '
                f'{len(newest)} keys: {type(error).__name__} {error}')
    finally:
        database.close()
    rows = []
    for key in sorted(newest):
        state = newest[key][1]
        value = puts[key][1] if key in puts else None
        if state == ccl_leveldb.KeyState.Live:
            rows.append((key, _LIVE, value))
        else:
            rows.append((key, _DELETED_VALUE if value is not None else _DELETED_KEY, value))
    return rows


def _text(raw):
    if raw is None:
        return ''
    return raw.decode('utf-8', errors='replace')


@artifact_processor
def chromiumExtensionStorage(context):
    data_headers = ('Browser', 'Android User', 'Extension ID', 'Name', 'Storage Area', 'Key',
                    'Value (JSON as stored)', 'State')
    data_list, sources = [], []
    profiles = _profiles(unique_files(context))
    for folder in sorted(profiles):
        profile = profiles[folder]
        browser, user = _where(context, profile)
        names = profile.names()
        for (area_folder, extension_id), store in sorted(profile.stores.items()):
            rows = _newest(store, context)
            if rows is None:
                continue
            sources.append(store)
            for key, state, value in rows:
                data_list.append((browser, user, extension_id, names.get(extension_id, ''),
                                  _AREAS[area_folder], _text(key), _text(value), state))
    return data_headers, data_list, '\n'.join(sources)
