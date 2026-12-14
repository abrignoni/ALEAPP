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
            "holds a value. Watch Name is the adb_hub_target value, Watch Address is "
            "PREF_CURRENT_DEVICE_ADDRESS and Device Type is PREF_CURRENT_DEVICE_TYPE, an integer whose "
            "meaning is not established; all three are reported as stored. Cloud Sync Toggle Status is "
            "cloud_sync_toggle_status and Paired Watch Supports Cloud Sync is "
            "paired_watch_supports_cloud_sync: Yes for a stored true, No for a stored false, and any "
            "other value as stored. "
            "Both were Yes on the three images with a row. On pixel3_a12 the phone's Bluetooth "
            "configuration (bt_config.conf) has a device with that address and that same name. An "
            "absent key leaves its cell blank and does not show that a setting was off. "
            "Google Play services also keeps a wearable.xml with a node id and cloud connection "
            "times. It is not read. It is present on samsunga53_a14 and russell_pixel6a_a13, which do "
            "not have this companion app and do have com.google.android.apps.wear.companion. What its "
            "values show about a paired watch is not established. "
            "muted_apps.xml is not read. On hickman_a13, pixel3_a11 and pixel3_a12 it holds two string "
            "sets, auto_muted_apps2 and key_muted_apps, each with the same one package. What puts a "
            "package in either set is not established. "
            "Not covered: the com.google.android.apps.wear.companion app and data stored on the watch "
            "itself. "
            "An extraction can carry one copy of these files per Android user, and every copy is read. "
            "Only user 0 holds these files on the tested images, so a second user's row is not exercised."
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
            "russell_pixel6a_a13": "Android 13 | 0 rows (only com.google.android.apps.wear.companion, not read)",
            "samsunga53_a14": "Android 14 | 0 rows (only com.google.android.apps.wear.companion, not read)",
        },
    },
}

import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc


def _read_prefs(path):
    """name -> value text; <set> entries are skipped."""
    values = {}
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as err:
        logfunc(f"Wear OS - could not read {os.path.basename(path)}: {type(err).__name__}")
        return values
    for elem in root:
        name = elem.get("name")
        if not name or elem.tag == "set":
            continue
        if elem.get("value") is not None:
            values[name] = elem.get("value")
        else:
            values[name] = elem.text or ""
    return values


def _yes_no(value):
    """Yes for a stored true, No for a stored false; any other value is kept as stored."""
    if value is None:
        return ""
    return {"true": "Yes", "false": "No"}.get(value, value)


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
        "Watch Name", "Watch Address", "Device Type (as stored)", "Cloud Sync Toggle Status",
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
