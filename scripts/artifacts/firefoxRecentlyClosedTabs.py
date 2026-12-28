__artifacts_v2__ = {
    "get_firefoxRecentlyClosedTabs": {
        "name": "Firefox - Recently Closed Tabs",
        "description": "Firefox recently closed tabs (created_at time, title, URL and the pages in the tab's history) from each recently_closed_tabs database.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per tab in the recently_closed_tabs table. Tab Pages lists the addresses in the tab's own back and forward list, in stored order, from the file in files/mozac.feature.recentlyclosed named with the tab's uuid; which page was showing is not marked, and it is blank when there is no such file. The folder and the file name are set by the code at https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/mobile/android/android-components/components/browser/session-storage/src/main/java/mozilla/components/browser/session/storage/FileEngineSessionStateStorage.kt#L55-L62, and the same file writes it. Created At is the created_at column of the recently_closed_tabs table. It is read as milliseconds since 1970 UTC and shown as UTC. In Mozilla's android-components source, the action that updates a tab's lastAccess takes System.currentTimeMillis as its default value (https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/android-components/components/browser/state/src/main/java/mozilla/components/browser/state/action/BrowserAction.kt#L390-L394). The HTML report, the TSV and the LAVA database keep the milliseconds. A value of 0 or less is shown blank. No row on the images run holds one. The 0 case was exercised only by a unit test with made-up values. A negative value was not exercised. The column name does not say what the time marks. In the same source the row is built with createdAt = lastAccess (https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/android-components/components/feature/recentlyclosed/src/main/java/mozilla/components/feature/recentlyclosed/db/RecentlyClosedTabEntity.kt#L45-L52), and lastAccess is documented there as the last time the tab was selected (https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/android-components/components/browser/state/src/main/java/mozilla/components/browser/state/state/recover/RecoverableTab.kt#L31). The same file gives lastAccess a default of 0 (https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/android-components/components/browser/state/src/main/java/mozilla/components/browser/state/state/recover/RecoverableTab.kt#L47), so a stored 0 can be that default and is not taken as a time. It is shown blank, not as 1970-01-01. That commit is from June 2024; other app versions were not read. The three files cited do not describe the value as the time the tab was closed or opened. On pixel7a_a14 the one row's Created At is 100.7 seconds after the only history visit places.sqlite holds for the same URL; one row cannot show what the time marks. Browser is the app's package name, so Tor Browser and other browsers built on Firefox for Android are listed too. The databases of every Android user are read, and a row that several copies of one database share is listed once. On the images in sample_data every row came from org.mozilla.firefox and Android user 0.",
        "paths": ('*/databases/recently_closed_tabs*',
                  '*/files/mozac.feature.recentlyclosed/*'),
        "output_types": "standard",
        "multiline_columns": ["Tab Pages"],
        "artifact_icon": "globe",
        "sample_data": {
            "hickman_a13": "Android 13 | 1 row",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 1 row",
        },
    }
}

import datetime
import json
import os
import re

from scripts.artifacts.firefox import gecko_rows, tab_pages
from scripts.artifacts.storagePathViews import canonical_path, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc


def _ms_to_utc(value):
    """created_at milliseconds as UTC, keeping the milliseconds; blank for 0, which is not a time."""
    try:
        ms = int(value)
    except (TypeError, ValueError):
        return ''
    if ms <= 0:
        return ''
    try:
        return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(milliseconds=ms)
    except OverflowError:
        return ''


def _app(context, path):
    """The app folder a file is in, the same for every storage view of it."""
    return re.split('/(?:files|databases)/', canonical_path(context.get_relative_path(path))[0])[0]


@artifact_processor
def get_firefoxRecentlyClosedTabs(context):
    pages = {}
    state_files = []
    for path in unique_files(context, keep_differing_views=True):
        path = str(path).replace('\\', '/')
        folder, marker, uuid = path.partition('/files/mozac.feature.recentlyclosed/')
        if not marker or not os.path.isfile(path):
            continue
        try:
            with open(path, encoding='utf-8') as handle:
                state = json.load(handle)
        except (OSError, ValueError) as error:
            logfunc(f'Firefox: could not read {context.get_relative_path(path)}: {error}')
            continue
        pages.setdefault((_app(context, path), uuid), {})[folder] = '\n'.join(tab_pages(state))
        state_files.append(path)

    def tab_state(path, row):
        """The pages of a tab from the files beside this copy of the database, else from another copy."""
        found = pages.get((_app(context, path), row[3]), {})
        return (found.get(path.rsplit('/databases/', 1)[0], next(iter(found.values()), '')),)

    rows, sources = gecko_rows(context, 'recently_closed_tabs',
                               'SELECT created_at, title, url, uuid FROM recently_closed_tabs', tab_state)
    data_list = [(_ms_to_utc(created_at), title, url, visited, browser, user)
                 for created_at, title, url, _uuid, visited, browser, user in rows]

    data_headers = (
        ('Created At', 'datetime'),
        'Title',
        'URL',
        'Tab Pages',
        'Browser',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources + state_files)
