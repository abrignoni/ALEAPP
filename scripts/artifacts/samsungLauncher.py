__artifacts_v2__ = {
    "samsungLauncherItems": {
        "name": "Samsung Launcher Items",
        "description": "Home screen and app screen layout of the Samsung One UI launcher "
                       "(OneUI.db, item table): each item's title, component, position, "
                       "container and hidden flag. Type and container codes are stored as "
                       "raw values and are reported as-is.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.sec.android.app.launcher/databases/OneUI.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "grid",
        "sample_data": {
            "anne_a15": "Android 15 | com.sec.android.app.launcher | 90 rows",
            "samsunga53_a14": "Android 14 | com.sec.android.app.launcher | 118 rows",
            "sharon_a14": "Android 14 | com.sec.android.app.launcher | 111 rows",
        },
    },
    "samsungLauncherLegacyItems": {
        "name": "Samsung Launcher Items (launcher.db)",
        "description": "Home screen and apps screen layout from launcher.db of the Samsung launcher: "
                       "each item's title, component, type, container, position, hidden flags and the "
                       "stored modified time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": ("Reads launcher.db of the Samsung launcher (com.sec.android.app.launcher). On the "
                  "tested Android 10, 11 and 13 images the layout was in launcher.db and no OneUI.db "
                  "was found; on the tested Android 14 image it was in OneUI.db (Samsung Launcher "
                  "Items), and that image's launcher.db had no favorites or appsTray table, so nothing "
                  "is reported from it and the run log says the table is missing. Rows come from the "
                  "favorites table (Table favorites) and the appsTray table (Table appsTray); the "
                  "favorites_easy, favorites_homeOnly, appsTray_easy and workspaceScreens tables are "
                  "not read, and the first three held no rows on the tested images. Column meanings "
                  "come from the launcher's own code, decompiled with jadx from TouchWizHome_2017.apk "
                  "on s20fe_a13 (com.sec.android.app.launcher 14.1.03.71); other launcher versions were"
                  " not read, and the names are applied to rows from every image, whatever launcher "
                  "version wrote them. Modified is the modified column. In that code the content "
                  "provider sets it to System.currentTimeMillis() on insert, bulkInsert and update "
                  "(LauncherProvider.addModifiedTime), and AppInfo, FolderInfo and HomeRestoreParser "
                  "set it the same way. Other write paths in the same code (default layout load, "
                  "RestoreDbTask, upgrade statements) change rows without setting it, so it is not "
                  "always the last write. It is blank where the column holds 0, which 14 favorites rows"
                  " on 5 of the 7 tested images with rows did, all folder or widget rows. Item Type, "
                  "Container and Hidden name the value with the constant LauncherSettings defines for "
                  "it, followed by the stored number: item types -1 non actionable, 0 application, 1 "
                  "shortcut, 2 folder, 4 app widget, 5 custom app widget, 6 deep shortcut, 7 (defined "
                  "twice, as pair apps shortcut and search action), 8 task, 9 QSB, 101 apps button, 102"
                  " stacked widget; containers -100 desktop, -101 hotseat, -102 apps (all apps), and "
                  "the other negative constants; hidden is a set of flags, 1 by XML, 2 by user, 4 by "
                  "game and 8 by TSS. On the tested images only item types 0, 2, 4 and 6, containers "
                  "-100, -101 and -102, and the hidden value 4 (on 2 rows of one image) occurred; the "
                  "other names come from the code alone. A positive Container is the _id of a folder "
                  "row in the same table, shown as Folder and that row's title; on the 7 tested images "
                  "with rows each positive container matched a folder row. A value the code does not "
                  "define is shown as the number. Component is the component= value of the favorites "
                  "intent, or the appsTray componentName. Title, Screen, Cell X, Cell Y, Rank, Widget "
                  "Provider, Profile ID and Restored are the stored values; a NULL is shown blank, and "
                  "appsTray has no cell columns. Profile ID is the serial number of the user profile "
                  "the item belongs to (ItemInfo writes it through ContentWriter with "
                  "UserCache.getSerialNumberForUser), so an item of another profile placed in this "
                  "launcher would carry another value, which Android User, the owner of the database's "
                  "folder, does not show; it held one value, 0, on every row of the tested images. "
                  "Android User is the Android user whose app data directory holds the database, read "
                  "from its path. When the extraction holds this database under more than one storage "
                  "path for the same Android user and the copies differ, every differing copy is read "
                  "and a row the copies share is reported once; no tested image had more than one copy."),
        "paths": ('*/com.sec.android.app.launcher/databases/launcher.db*',),
        "output_types": "standard",
        "artifact_icon": "grid",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 117 rows",
            "cookbook_a11": "Android 11 | 86 rows",
            "falken_a326u_a13": "Android 13 | 45 rows",
            "galaxys10_a10": "Android 10 | 79 rows",
            "s20fe_a13": "Android 13 | com.sec.android.app.launcher 14.1.03.71 | 47 rows",
            "samsungs20_a13": "Android 13 | 85 rows",
            "sharon_a13": "Android 13 | 97 rows",
            "sharon_a14": "Android 14 | 0 rows (no favorites or appsTray table)",
        },
    },
    "samsungLauncherIcons": {
        "name": "Samsung Launcher Icons",
        "description": "App icon cache of the Samsung One UI launcher (Icon.db, icon "
                       "table): the component name, label, profile_id and last_updated "
                       "values as stored (last_updated is rendered as a UTC time; what it "
                       "marks is not established).",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.sec.android.app.launcher/databases/Icon.db*',),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "anne_a15": "Android 15 | com.sec.android.app.launcher | 62 rows",
            "samsunga53_a14": "Android 14 | com.sec.android.app.launcher | 92 rows",
            "sharon_a14": "Android 14 | com.sec.android.app.launcher | 90 rows",
        },
    },
    "samsungLauncherSearchHistory": {
        "name": "Samsung Launcher Search History",
        "description": "Search text entered in the Samsung One UI launcher's search box, newest first, from "
                       "pref_search_history.xml.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-01",
        "last_update_date": "2026-11-01",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Reads pref_search_history.xml from the Samsung One UI launcher's shared_prefs (com.sec.android.app.launcher). No published source for the launcher was found; what is said here comes from its own code, decompiled with jadx from the launcher APKs on two of the tested images (version 15.1.03.75 on samsunga53_a14 and 15.0.09.1 on sharon_a14), class com.honeyspace.search.datamodel.datasources.HistoryDataManager. The file holds one string preference, pref_search_history, a JSON list of strings. In both versions the launcher adds an entry when the keyboard's Enter key is pressed in its search box, taking the text in the box and skipping an empty one, and a second code path adds a value named searchKeyword; a new entry is put first, an entry already in the list moves to the front instead of being added again, and at most 20 are kept. The code also removes a single entry and clears the list on other paths, and a backup restore path (SearchBackupAndRestoreProvider) writes the whole list from a backup. Position is the entry's place in the list, 1 first. On the add path 1 is the entry added or repeated last; a list written by a backup restore keeps the order it had in the backup. Search Keyword is the entry's string value, decoded from the XML and the JSON, with nothing trimmed or changed. The file stores no times. This was read from the code, not tested on a device: no known-data case was made, because that needs a Samsung phone. Other launcher versions were not read, and anne_a15 holds no launcher bytecode to read. Android User is the Android user whose app data directory holds the file, read from its path; when the extraction holds the file under more than one storage path of one app data directory (for example data/data, data/user/0 and data_mirror), copies with the same bytes are read once and a copy whose bytes differ is read as well. An entry the copies share at the same Position is reported once, and an entry only one copy holds, or one at a different Position, appears once per version. The files read are listed in the report's source paths. On the tested images: 17 rows on 3 of 20 images (anne_a15 9, sharon_a14 6, samsunga53_a14 2), all on Android 14 and 15; every entry was distinct within its list and none was empty. Android User held 0 on every row. The other five Samsung images (Android 10, 11 and 13) have the launcher's shared_prefs folder but no such file.",
        "paths": ('*/com.sec.android.app.launcher/shared_prefs/pref_search_history.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "search",
        "sample_data": {
            "anne_a15": "Android 15 | 9 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "emu_a15_oss2_v3": "Android 15 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 2 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 6 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
}

import json
import xml.etree.ElementTree as ET

import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, logfunc


@artifact_processor
def samsungLauncherItems(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('OneUI.db')]:
        copy_rows = []
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT title, component, type, item_position, position_x, position_y, rank,
                       container_type, container_id, hidden, profile_id, restored,
                       reference_package_name
                FROM item
                ORDER BY container_type, container_id, rank, item.rowid
            ''')

            for row in db_records:
                copy_rows.append(tuple(row))
        except sqlite3.Error as ex:
            logfunc(f'samsungLauncherItems: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        'Title',
        'Component',
        'Type',
        'Item Position',
        'Position X',
        'Position Y',
        'Rank',
        'Container Type',
        'Container ID',
        'Hidden',
        'Profile ID',
        'Restored',
        'Reference Package',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def samsungLauncherIcons(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('Icon.db')]:
        copy_rows = []
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT last_updated, label, component_name, profile_id, version
                FROM icon
                ORDER BY last_updated DESC, icon.rowid
            ''')

            for row in db_records:
                copy_rows.append((
                    convert_unix_ts_to_utc(row[0]),
                    row[1],
                    row[2],
                    row[3],
                    row[4],
                ))
        except sqlite3.Error as ex:
            logfunc(f'samsungLauncherIcons: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Last Updated', 'datetime'),
        'Label',
        'Component Name',
        'Profile ID',
        'Version',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def samsungLauncherSearchHistory(context):
    data_headers = ('Position', 'Search Keyword', 'Android User')
    file_rows, sources = [], []
    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        if not file_found.replace('\\', '/').endswith('/pref_search_history.xml'):
            continue
        relative = context.get_relative_path(file_found)
        sources.append(file_found)
        try:
            with open(file_found, 'rb') as handle:
                root = ET.fromstring(handle.read())
        except (OSError, ET.ParseError) as ex:
            logfunc(f'Samsung Launcher Search History: could not read {relative}: {type(ex).__name__}')
            continue
        stored = next((item.text for item in root.iter('string') if item.get('name') == 'pref_search_history'), None)
        if not stored:
            continue
        try:
            keywords = json.loads(stored)
        except ValueError:
            logfunc(f'Samsung Launcher Search History: {relative} holds a value that is not JSON; reported as stored')
            keywords = [stored]
        if not isinstance(keywords, list):
            keywords = [keywords]
        user = android_user(relative)
        file_rows.append((file_found, [
            (position, keyword if isinstance(keyword, str) else json.dumps(keyword), user)
            for position, keyword in enumerate(keywords, 1)]))
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(sources)


_ITEM_TYPES = {-1: 'Non actionable', 0: 'Application', 1: 'Shortcut', 2: 'Folder', 4: 'App widget',
               5: 'Custom app widget', 6: 'Deep shortcut', 7: 'Pair apps shortcut or search action',
               8: 'Task', 9: 'QSB', 101: 'Apps button', 102: 'Stacked widget'}
_CONTAINERS = {-1: 'Unknown', -100: 'Desktop', -101: 'Hotseat', -102: 'Apps', -103: 'Hotseat prediction',
               -104: 'Prediction', -105: 'Widgets tray', -106: 'Search results', -107: 'Shortcuts',
               -108: 'Settings', -109: 'Task switcher', -110: 'QSB or suggested',
               -111: 'Widgets prediction', -112: 'Bottom widgets tray', -113: 'Pin widgets',
               -114: 'Wallpapers'}
_HIDDEN_FLAGS = ((1, 'by XML'), (2, 'by user'), (4, 'by game'), (8, 'by TSS'))


def _named(value, names):
    if isinstance(value, int) and value in names:
        return f'{names[value]} ({value})'
    return '' if value is None else value


def _hidden(value):
    if not isinstance(value, int) or value == 0:
        return '' if value is None else value
    flags = [name for bit, name in _HIDDEN_FLAGS if value & bit]
    rest = value & ~sum(bit for bit, _name in _HIDDEN_FLAGS)
    if rest:
        flags.append(str(rest))
    return f"Hidden {', '.join(flags)} ({value})"


def _component(intent):
    for part in (intent or '').split(';'):
        if part.startswith('component='):
            return part[len('component='):]
    return ''


def _modified(value):
    if isinstance(value, int) and value > 0:
        return convert_unix_ts_to_utc(value / 1000)
    return ''


@artifact_processor
def samsungLauncherLegacyItems(context):
    file_rows = []
    sources = []
    for file_found in [f for f in unique_files(context, keep_differing_views=True)
                       if str(f).endswith('launcher.db')]:
        file_found = str(file_found)
        sources.append(file_found)
        copy_rows = []
        user = android_user(context.get_relative_path(file_found))
        try:
            tables = {row[0] for row in get_sqlite_db_records(
                file_found, "SELECT name FROM sqlite_master WHERE type='table'")}
        except sqlite3.Error as ex:
            logfunc(f'samsungLauncherLegacyItems: {context.get_relative_path(file_found)} not read: '
                    f'{type(ex).__name__}: {ex}')
            tables = set()
        queries = (
            ('favorites', 'SELECT _id, modified, title, intent, itemType, container, screen, cellX, '
                          'cellY, rank, hidden, appWidgetProvider, profileId, restored '
                          'FROM favorites ORDER BY container, screen, rank, _id'),
            ('appsTray', 'SELECT _id, modified, title, componentName, itemType, container, screen, '
                         'NULL, NULL, rank, hidden, NULL, profileId, restored '
                         'FROM appsTray ORDER BY container, screen, rank, _id'),
        )
        for table, query in queries:
            if table not in tables:
                logfunc(f'samsungLauncherLegacyItems: {context.get_relative_path(file_found)} has no '
                        f'{table} table')
                continue
            try:
                rows = list(get_sqlite_db_records(file_found, query))
            except sqlite3.Error as ex:
                logfunc(f'samsungLauncherLegacyItems: {table} in '
                        f'{context.get_relative_path(file_found)} not read: {type(ex).__name__}: {ex}')
                continue
            folders = {row[0]: row[2] for row in rows if row[4] == 2}
            for (_id, modified, title, intent, item_type, container, screen, cell_x, cell_y, rank,
                 hidden, provider, profile, restored) in rows:
                if isinstance(container, int) and container > 0:
                    folder = folders.get(container)
                    where = (f'Folder {folder} ({container})' if folder is not None
                             else container)
                else:
                    where = _named(container, _CONTAINERS)
                copy_rows.append((
                    _modified(modified), table, title or '',
                    _component(intent) if table == 'favorites' else (intent or ''),
                    _named(item_type, _ITEM_TYPES), where,
                    '' if screen is None else screen, '' if cell_x is None else cell_x,
                    '' if cell_y is None else cell_y, '' if rank is None else rank,
                    _hidden(hidden), provider or '', '' if profile is None else profile,
                    '' if restored is None else restored, user))
        file_rows.append((file_found, copy_rows))
    data_list = union_view_rows(context, file_rows)
    data_headers = (('Modified', 'datetime'), 'Table', 'Title', 'Component', 'Item Type',
                    'Container', 'Screen', 'Cell X', 'Cell Y', 'Rank', 'Hidden', 'Widget Provider',
                    'Profile ID', 'Restored', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
