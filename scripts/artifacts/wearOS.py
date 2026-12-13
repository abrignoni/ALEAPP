__artifacts_v2__ = {
    "wearOSPairedWatch": {
        "name": "Wear OS - Paired Watch",
        "description": "Reads the paired watch and its connection times from the Wear OS companion "
                       "app and from the Wearable settings of Google Play services.",
        "author": "@AzkaAzkun",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": (
            "Sources: com.google.android.wearable.app shared_prefs "
            "com.google.android.wearable.app_preferences.xml, cloud_sync_settings.xml and "
            "watch_cloud_sync_status.xml, and com.google.android.gms shared_prefs wearable.xml. "
            "Values are reported as stored. Watch Name is the adb_hub_target value and Watch "
            "Address is PREF_CURRENT_DEVICE_ADDRESS; Device Type is PREF_CURRENT_DEVICE_TYPE as "
            "an integer whose meaning is not established. Node ID is the identifier in the "
            "node_is_enrolled:<id> key and Node Enrolled is that key's integer as stored. "
            "Last Cloud Connection and Last Cloud Upload are the cloud_last_active_connection "
            "and cloud_last_upload values, read as Unix milliseconds. The two notification "
            "listener times are the PREF_NOTIFICATION_LISTENER_UNBIND_TIMER_START_TIME and "
            "PREF_NOTIFICATION_LISTENER_REBIND_TIMER_START_TIME values, read as Unix "
            "milliseconds; what they record is not established. An absent key leaves its cell "
            "blank and does not show that a setting was off. "
            "Stores read but not reported: the public key, private key and network secret in "
            "wearable.xml, which are credentials; files/wearable/shared/*.pb in Google Play "
            "services; and Firebase installation and token preferences. Not covered: watch-side "
            "data, which an extraction of the phone does not hold. "
            "Tested on one extraction (Android 9, 2022); other app versions are unverified. "
            "An extraction can carry one copy of these files per Android user, and every copy is read."
        ),
        "paths": (
            "*/com.google.android.wearable.app/shared_prefs/com.google.android.wearable.app_preferences.xml",
            "*/com.google.android.wearable.app/shared_prefs/cloud_sync_settings.xml",
            "*/com.google.android.wearable.app/shared_prefs/watch_cloud_sync_status.xml",
            "*/com.google.android.gms/shared_prefs/wearable.xml",
        ),
        "output_types": "standard",
        "artifact_icon": "device-watch",
        "sample_data": {
            "2022 CTF - Android-001": "Android 9 | 1 row | one paired watch with cloud connection times",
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
            "The Android User column is uniform (0) in the tested extraction, which holds one user; it is "
            "kept for extractions that carry a second user. "
            "Tested on one extraction (Android 9, 2022); other app versions are unverified. "
            "An extraction can carry one copy of this file per Android user, and every copy is read."
        ),
        "paths": ("*/com.google.android.wearable.app/shared_prefs/muted_apps.xml",),
        "output_types": "standard",
        "artifact_icon": "bell-off",
        "sample_data": {
            "2022 CTF - Android-001": "Android 9 | 5 rows across two sets",
        },
    },
}

import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc

_NODE_PREFIX = "node_is_enrolled:"


def _read_prefs(path):
    """name -> value text for plain entries, name -> list for <set> entries."""
    values = {}
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as err:
        logfunc(f"Wear OS - could not read {os.path.basename(path)}: {err}")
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


def _ts(value):
    try:
        return convert_unix_ts_to_utc(int(value)) if value not in (None, "", "0") else ""
    except ValueError:
        return ""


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
        # wearable.xml is the only one of these names that can sit under another package
        key = "gms:" + name if "/com.google.android.gms/" in path.replace("\\", "/") else name
        prefs[key] = _read_prefs(path)
        sources.append(path)
    return grouped


@artifact_processor
def wearOSPairedWatch(context):
    data_headers = (
        "Watch Name", "Watch Address", "Device Type (as stored)", "Node ID",
        "Node Enrolled (as stored)", ("Last Cloud Connection", "datetime"),
        ("Last Cloud Upload", "datetime"), "Cloud Sync Enabled",
        "Paired Watch Supports Cloud Sync", "Notification Listener Bound",
        ("Listener Unbind Timer Start", "datetime"), ("Listener Rebind Timer Start", "datetime"),
        "Android User", "Source File",
    )
    names = ("com.google.android.wearable.app_preferences.xml", "cloud_sync_settings.xml",
             "watch_cloud_sync_status.xml", "wearable.xml")
    data_list = []
    sources = []
    for user, (prefs, paths) in sorted(_by_user(context, names).items()):
        app = prefs.get("com.google.android.wearable.app_preferences.xml", {})
        sync = prefs.get("cloud_sync_settings.xml", {})
        status = prefs.get("watch_cloud_sync_status.xml", {})
        gms = prefs.get("gms:wearable.xml", {})
        node_id, node_state = "", ""
        for key in sorted(gms):
            if key.startswith(_NODE_PREFIX):
                node_id, node_state = key[len(_NODE_PREFIX):], gms[key]
                break
        if not (app or gms):
            continue
        data_list.append((
            app.get("adb_hub_target", ""), app.get("PREF_CURRENT_DEVICE_ADDRESS", ""),
            app.get("PREF_CURRENT_DEVICE_TYPE", ""), node_id, node_state,
            _ts(gms.get("cloud_last_active_connection")), _ts(gms.get("cloud_last_upload")),
            _yes_no(sync.get("cloud_sync_toggle_status")),
            _yes_no(status.get("paired_watch_supports_cloud_sync")),
            _yes_no(app.get("PREF_IS_NOTIFICATION_LISTENER_BOUND")),
            _ts(app.get("PREF_NOTIFICATION_LISTENER_UNBIND_TIMER_START_TIME")),
            _ts(app.get("PREF_NOTIFICATION_LISTENER_REBIND_TIMER_START_TIME")),
            user, "\n".join(paths),
        ))
        sources.extend(paths)
    return data_headers, data_list, "\n".join(sources)


@artifact_processor
def wearOSMutedApps(context):
    data_headers = ("Set", "App Identifier", "Android User", "Source File")
    data_list = []
    sources = []
    for user, (prefs, paths) in sorted(_by_user(context, ("muted_apps.xml",)).items()):
        muted = prefs.get("muted_apps.xml", {})
        for set_name in sorted(muted):
            if isinstance(muted[set_name], list):
                for app_id in muted[set_name]:
                    data_list.append((set_name, app_id, user, paths[0]))
        sources.extend(paths)
    return data_headers, data_list, "\n".join(sources)
