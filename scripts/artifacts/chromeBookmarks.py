__artifacts_v2__ = {
    "get_chromeBookmarks": {
        "name": "Chromium - Bookmarks",
        "description": "Parses bookmark and folder entries under each root of Chromium based browser Bookmarks and AccountBookmarks files, including descendants and their immediate parent and ancestor context.",
        "author": "@abrignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-03-20",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Rows follow source, root and child-array depth-first order, not chronology. Folder rows and "
                 "duplicate occurrences are retained. Added Date keeps the existing 1601-epoch microsecond "
                 "conversion; invalid dates remain blank with the raw value. Stored IDs are input-local "
                 "context and do not establish ownership or browser visits. Integers outside SQLite range "
                 "retain their decimal text for export. Canonical alias state conflicts, broader profile "
                 "coverage and sync semantics remain unresolved. Browser Name comes from the app package by a "
                 "text match: brave, microsoft (shown as Edge), opera and android.chrome; the app_sbrowser "
                 "folder is shown as Samsung Internet, and any other app by its package name, or Unknown when "
                 "the path has none. Browser Package is the app folder in the path, which tells apart two "
                 "versions of one browser. Android User is the user in the path (0 for data/data) and is blank "
                 "for a file outside an app data folder. Root Folder Key starts with AccountBookmarks: for a "
                 "row of that file. On the four images with an Opera Bookmarks file, custom_root holds folders "
                 "by key (speedDial, unsorted, userRoot, trash) and has no children list; each is read as a "
                 "root folder and Root Folder Key gives both keys. Opera Pushed Partner (as stored) is the "
                 "opera_favorite_pushed_partner value of the entry's meta_info. No source for its meaning was "
                 "found; whether a row that has it is a bookmark the person saved is not established. All 27 "
                 "Opera links on the images in sample_data have it (10 on hickman_a13, 10 on pixel3_a11, 7 on "
                 "pixel3_a12), and the other Opera rows are one folder on each of those images and on "
                 "pixel7a_a14. Bookmarks and AccountBookmarks are the unencrypted bookmark file names in "
                 "Chromium's bookmark_constants.cc (kLocalOrSyncableBookmarksFileName and "
                 "kAccountBookmarksFileName, "
                 "https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/bookmarks/common/bookmark_constants.cc#L13-L16); "
                 "the encrypted bookmark files named in the same file (lines 17 to 26) are not read. Releases "
                 "through v2026.4.4 did not read AccountBookmarks. The Chrome AccountBookmarks files on "
                 "anne_a15, kevin_pocox7_a15, hc_pixel8pro_a16 and hc_pixel8pro_a17 were read and held only "
                 "empty root folders, so those four images produced no AccountBookmarks row; rows from that "
                 "file are exercised on Android by a unit test "
                 "(admin/test/scripts/test_chrome_bookmark_descendants.py).",
        "paths": ('*/app_chrome/Default/Bookmarks*', '*/app_chrome/Default/AccountBookmarks*', '*/app_sbrowser/Default/Bookmarks*', '*/app_opera/Bookmarks*', '*/app_webview/Default/Bookmarks*'),
        "output_types": "standard",
        "artifact_icon": "bookmark",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533 | 0 rows",
            "cookbook_a11": "Android 11 | 2 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.chrome | 0 rows",
            "hickman_a13": "Android 13 | 12 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 0 rows",
            "pixel3_a11": "Android 11 | 12 rows",
            "pixel3_a12": "Android 12 | 9 rows",
            "pixel7a_a14": "Android 14 | com.android.chrome vc 616710133, com.microsoft.emmx vc 259210005, com.opera.browser vc 1908324306 | 1 row",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | com.microsoft.emmx vc 365012523 | 4 rows",
            "sharon_a13": "Android 13 | 7 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333 | 7 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    }
}

import datetime
import json
import os

from scripts.ilapfuncs import logfunc, artifact_processor
from scripts.artifacts.chrome import _package_from_path, browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files

OPERA_PARTNER = 'opera_favorite_pushed_partner'


def _bookmark_children(node, relative, location):
    """Only arrays contain descendant occurrences; malformed metadata is not iterable."""
    children = node.get('children')
    if children is None:
        return []
    if not isinstance(children, list):
        logfunc(f'Bookmarks: non-list children in {relative[:200]} at {location[:200]}')
        return []
    return children


def _bookmark_nodes(data, relative):
    """Yield dictionary child occurrences in structural preorder without recursion."""
    if not isinstance(data, dict) or not isinstance(data.get('roots'), dict):
        logfunc(f'Bookmarks: unsupported roots object in {relative[:200]}')
        return
    roots = []
    for root_key, root in data['roots'].items():
        if isinstance(root, dict) and 'children' not in root and 'type' not in root:
            # Opera's custom_root holds folders by key (speedDial, trash, ...), not a children list
            nested = [(f'{root_key}/{key}', folder) for key, folder in root.items()
                      if isinstance(folder, dict)]
            if nested:
                roots.extend(nested)
                continue
        roots.append((root_key, root))
    for root_index, (root_key, root) in enumerate(roots):
        location = f'roots[{root_index}]'
        if not isinstance(root, dict):
            logfunc(f'Bookmarks: non-object root in {relative[:200]} at {location}')
            continue
        ancestors = [root.get('name', '')]
        children = _bookmark_children(root, relative, location)
        stack = [(children[index], root, ancestors, f'{location}.children[{index}]')
                 for index in range(len(children) - 1, -1, -1)]
        while stack:
            node, parent, names, occurrence = stack.pop()
            if not isinstance(node, dict):
                logfunc(f'Bookmarks: non-object child in {relative[:200]} at {occurrence[:200]}')
                continue
            yield root_key, node, parent, names, occurrence
            descendants = _bookmark_children(node, relative, occurrence)
            next_names = names + [node.get('name', '')]
            for index in range(len(descendants) - 1, -1, -1):
                stack.append((descendants[index], node, next_names,
                              f'{occurrence}.children[{index}]'))


def _bookmark_raw_value(value):
    """Keep oversized JSON integers losslessly exportable through SQLite TEXT."""
    if isinstance(value, int) and not -(2 ** 63) <= value < 2 ** 63:
        return str(value)
    return value


def _bookmark_date(raw, relative, location):
    """Retain the existing conversion for accepted values, including zero."""
    try:
        return datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(microseconds=int(raw))
    except (TypeError, ValueError, OverflowError):
        logfunc(f'Bookmarks: invalid date_added in {relative[:200]} at {location[:200]}; date left blank')
        return ''


@artifact_processor
def get_chromeBookmarks(context):
    files_found = unique_files(context)
    all_data = []
    sources = {}
    data_headers = [('Added Date', 'datetime'), 'Added Date (as stored)', 'URL', 'Name',
                    'Parent', 'Type', 'Browser Name', 'Folder Path (names)',
                    'Bookmark ID (as stored)', 'Parent ID (as stored)', 'Root Folder Key',
                    'Opera Pushed Partner (as stored)', 'Browser Package', 'Android User']

    for file_found in files_found:
        file_found = str(file_found)
        if os.path.basename(file_found) not in ('Bookmarks', 'AccountBookmarks'):  # skip -journal and other files
            continue
        if file_found.find('.magisk') >= 0 and file_found.find('mirror') >= 0:
            continue  # Skip sbin/.magisk/mirror/data/.. , it should be duplicate data

        browser_name = browser_label(file_found)
        relative = context.get_relative_path(file_found)
        account = 'AccountBookmarks: ' if os.path.basename(file_found) == 'AccountBookmarks' else ''
        try:
            with open(file_found, "r", encoding='utf-8') as handle:
                data = json.load(handle)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, RecursionError) as error:
            logfunc(f'Bookmarks: unavailable JSON in {relative[:200]} ({type(error).__name__}); skipping source')
            continue

        for root_key, node, parent, names, location in _bookmark_nodes(data, relative):
            raw_date = node.get('date_added', '')
            meta_info = node.get('meta_info')
            partner = meta_info.get(OPERA_PARTNER, '') if isinstance(meta_info, dict) else ''
            added_date = _bookmark_date(raw_date, relative, location)
            all_data.append((added_date, _bookmark_raw_value(raw_date),
                             _bookmark_raw_value(node.get('url', '')),
                             _bookmark_raw_value(node.get('name', '')),
                             _bookmark_raw_value(parent.get('name', '')),
                             _bookmark_raw_value(node.get('type', '')), browser_name,
                             json.dumps(names, ensure_ascii=False),
                             _bookmark_raw_value(node.get('id')),
                             _bookmark_raw_value(parent.get('id')), account + root_key,
                             _bookmark_raw_value(partner), _package_from_path(f'/{relative}'),
                             android_user(relative)))
            sources[file_found] = None

    return data_headers, all_data, '\n'.join(sources)
