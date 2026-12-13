__artifacts_v2__ = {
    "wearOSPairedWatch": {
        "name": "Wear OS - Paired Watch",
        "description": "The watch set as current device in the Wear OS companion app "
                       "(com.google.android.wearable.app): name, address and cloud sync settings.",
        "author": "@AzkaAzkun",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": (
            "Sources: com.google.android.wearable.app shared_prefs "
            "com.google.android.wearable.app_preferences.xml, cloud_sync_settings.xml and "
            "watch_cloud_sync_status.xml. A row is written only when PREF_CURRENT_DEVICE_ADDRESS "
            "holds a value. Values are reported as stored. Watch Name is the adb_hub_target value and "
            "Watch Address is PREF_CURRENT_DEVICE_ADDRESS. On pixel3_a12 the phone's Bluetooth "
            "configuration (bt_config.conf) has a device with that address and that same name. Device "
            "Type is PREF_CURRENT_DEVICE_TYPE as an integer whose meaning is not established. An "
            "absent key leaves its cell blank and does not show that a setting was off. "
            "Google Play services also keeps a wearable.xml with a node id and cloud connection "
            "times. It is not read: it holds them on images that do not have this companion "
            "app too (samsunga53_a14, russell_pixel6a_a13), so it does not show that a watch was paired. "
            "Not covered: the newer companion app (com.google.android.apps.wear.companion) and "
            "watch-side data, which an extraction of the phone does not hold. "
            "An extraction can carry one copy of these files per Android user, and every copy is read."
        ),
        "paths": (
            "*/com.google.android.wearable.app/shared_prefs/com.google.android.wearable.app_preferences.xml",
            "*/com.google.android.wearable.app/shared_prefs/cloud_sync_settings.xml",
            "*/com.google.android.wearable.app/shared_prefs/watch_cloud_sync_status.xml",
        ),
        "output_types": "standard",
        "artifact_icon": "device-watch",
        "sample_data": {
            "hickman_a13": "Android 13 | 1 row",
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "russell_pixel6a_a13": "Android 13 | 0 rows (companion app not installed)",
            "samsunga53_a14": "Android 14 | 0 rows (companion app not installed)",
        },
    },
    "wearOSMutedApps": {
        "name": "Wear OS - Muted Notification Apps",
        "description": "Lists the app identifiers in the muted-app sets of the Wear OS companion app.",
        "author": "@AzkaAzkun",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": (
            "Source: com.google.android.wearable.app shared_prefs/muted_apps.xml. One row per "
            "entry of each set. Set is the name of the set in the file (key_muted_apps or "
            "auto_muted_apps2). The file does not record who or what added an entry or when, so "
            "an entry's presence does not establish that a user muted it. Package names from "
            "other platforms can appear. shared_prefs/auto_muted_apps.xml repeats the automatic "
            "set and is not read. friendly_app_names.xml, which maps identifiers to display names, "
            "is not read. "
            "On hickman_a13, pixel3_a11 and pixel3_a12 the one entry of each set is the same package in both sets. "
            "Android User is 0 on every row of the tested images. "
            "An extraction can carry one copy of this file per Android user, and every copy is read."
        ),
        "paths": ("*/com.google.android.wearable.app/shared_prefs/muted_apps.xml",),
        "output_types": "standard",
        "artifact_icon": "bell-off",
        "sample_data": {
            "hickman_a13": "Android 13 | 2 rows",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 2 rows",
        },
    },
}

import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

def _read_prefs(path):
    """name -> value text for plain entries, name -> list for <set> entries."""
    values = {}
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as err:
        logfunc(f"Wear OS - could not read {os.path.basename(path)}: {type(err).__name__}")
        return values
    for elem in root:
        name = elem.get("name")
        if not name:
            continue
        if elem.tag == "set":
            values[name] = [child.text or "" for child in elem]
        elif elem.get("value") is not None:
            values[name] = elem.get("value")
        else:
            values[name] = elem.text or ""
    return values


def _yes_no(value):
    if value is None:
        return ""
    return "Yes" if value == "true" else "No"


def _by_user(context, basenames):
    """{android user: ({basename: values}, [paths])} for the named preference files."""
    grouped = {}
    for path in unique_files(context):
        path = str(path)
        name = os.path.basename(path)
        if name not in basenames:
            continue
        user = android_user(context.get_relative_path(path))
        prefs, sources = grouped.setdefault(user, ({}, []))
        prefs[name] = _read_prefs(path)
        sources.append(path)
    return grouped


@artifact_processor
def wearOSPairedWatch(context):
    data_headers = (
        "Watch Name", "Watch Address", "Device Type (as stored)", "Cloud Sync Enabled",
        "Paired Watch Supports Cloud Sync", "Android User",
    )
    names = ("com.google.android.wearable.app_preferences.xml", "cloud_sync_settings.xml",
             "watch_cloud_sync_status.xml")
    data_list = []
    sources = []
    for user, (prefs, paths) in sorted(_by_user(context, names).items()):
        sources.extend(paths)
        app = prefs.get("com.google.android.wearable.app_preferences.xml", {})
        if not app.get("PREF_CURRENT_DEVICE_ADDRESS"):
            continue
        data_list.append((
            app.get("adb_hub_target", ""), app["PREF_CURRENT_DEVICE_ADDRESS"],
            app.get("PREF_CURRENT_DEVICE_TYPE", ""),
            _yes_no(prefs.get("cloud_sync_settings.xml", {}).get("cloud_sync_toggle_status")),
            _yes_no(prefs.get("watch_cloud_sync_status.xml", {}).get("paired_watch_supports_cloud_sync")),
            user,
        ))
    return data_headers, data_list, "\n".join(sources)


@artifact_processor
def wearOSMutedApps(context):
    data_headers = ("Set", "App Identifier", "Android User")
    data_list = []
    sources = []
    for user, (prefs, paths) in sorted(_by_user(context, ("muted_apps.xml",)).items()):
        muted = prefs.get("muted_apps.xml", {})
        for set_name in sorted(muted):
            if isinstance(muted[set_name], list):
                for app_id in muted[set_name]:
                    data_list.append((set_name, app_id, user))
        sources.extend(paths)
    return data_headers, data_list, "\n".join(sources)
