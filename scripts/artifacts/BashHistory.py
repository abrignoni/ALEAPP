__artifacts_v2__ = {
    "bashHistory": {
        "name": "Bash History",
        "description": "Parses distinct matched .bash_history file. Entry Order is the line number within its source; repeated command lines are retained. Android storage aliases of one history are collapsed.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2020-10-11",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "App Data Stores",
        "notes": "Original parser: Kevin Pagano (@stark4n6). A column naming the history file is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each file is a different Android user's, and Source File otherwise. Each of the three tested images with a history file held one (under three storage paths, read once), so that column was checked on constructed files only.",
        "paths": ('*/.bash_history'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "terminal",
        "sample_data": {
            "emu_a15_oss_v17": "Android 15 | com.termux | 15 rows",
            "emu_a15_oss_v6": "Android 15 | com.termux | 14 rows",
            "emu_a15_oss_v9": "Android 15 | com.termux | 14 rows",
        },
    }
}

from scripts.ilapfuncs import artifact_processor
from scripts.artifacts.storagePathViews import android_user, unique_files


def _name_store(data_headers, data_list):
    """Drop the trailing Source File column unless rows come from more than one store.

    With several stores the column becomes Android User when each store is a different
    Android user's, and stays Source File when the users do not tell the stores apart.
    """
    stores = {row[-1] for row in data_list}
    if len(stores) < 2:
        return data_headers[:-1], [row[:-1] for row in data_list]
    users = {store: android_user(store) for store in stores}
    if all(users.values()) and len(set(users.values())) == len(stores):
        return (data_headers[:-1] + ('Android User',),
                [row[:-1] + (users[row[-1]],) for row in data_list])
    return data_headers, data_list


@artifact_processor
def bashHistory(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        relative = context.get_relative_path(file_found)
        before = len(data_list)
        with open(file_found, 'r', encoding='utf-8-sig') as history:
            for counter, row in enumerate(history, 1):
                data_list.append((counter, row, relative))
        if len(data_list) > before:
            source_paths.append(relative)

    data_headers = ('Entry Order', 'Command', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(source_paths)
