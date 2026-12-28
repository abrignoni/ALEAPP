__artifacts_v2__ = {
    "get_nova_momo_prefs": {
        "name": "Nova - Shared Preferences - Account & Usage",
        "description": "Extracts account info, decoded Firebase JWT data, device identifiers, and usage metrics.",
        "author": "Guilherme Guilherme",
        "creation_date": "2026-05-30",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": (
            "Values are reported as stored except that keys beginning KEY_DID_ or KEY_IS_ "
            "are shown as Yes when the stored value is true and No for any other value, "
            "key names are reformatted for display, and the Firebase ID token is shown as "
            "the email, name, user id and sign in provider from its payload; JWT payloads "
            "are base64-decoded for display without signature verification. An extraction can "
            "carry one copy of this file per Android user, and every copy is read. "
            "Android User is the Android user number taken from the path of the file the row came from; data/data is read as user 0. It is blank when the path is outside the app data layouts the module knows, such as a rollback snapshot. Every row of the committed test case reads 0; a second user was exercised on constructed paths only. "
            "Developed against the author's own installation; no registered corpus image "
            "carries this app. The committed test case is the author's own extraction of "
            "the app's private data directory."
        ),
        "paths": ("*/com.scaleup.chatai/shared_prefs/MOMO_PREF_FILE.xml",),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
    },
    "get_nova_adapty_prefs": {
        "name": "Nova - Shared Preferences - Adapty Payment",
        "description": "Extracts payment profile and installation metadata from AdaptySDKPrefs.xml.",
        "author": "Guilherme Guilherme, @AlexisBrignoni, Codex",
        "creation_date": "2026-05-30",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": (
            "Only these preference entries are read: the members of "
            "LAST_SENT_INSTALLATION_META, and from an entry named "
            "get_purchaser_info_response or PROFILE the is_test_user, total_revenue_usd, "
            "oldAppInstanceId and paywallType values of its JSON. Blank selected-field cells "
            "mean the attribute was absent from the JSON or null, a null installation member is blank as well, and stored text None is retained. An extraction can "
            "carry one copy of this file per Android user, and every copy is read. "
            "Android User is the Android user number taken from the path of the file the row came from; data/data is read as user 0. It is blank when the path is outside the app data layouts the module knows, such as a rollback snapshot. Every row of the committed test case reads 0; a second user was exercised on constructed paths only. "
            "Developed against the author's own installation; no registered corpus image "
            "carries this app. The committed test case is the author's own extraction of "
            "the app's private data directory."
        ),
        "paths": ("*/com.scaleup.chatai/shared_prefs/AdaptySDKPrefs.xml",),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "credit-card",
    },
}


import base64
import json
import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc


def _prefs_files(context, basename):
    """Every copy of basename the extraction carries, duplicate storage views removed.

    An Android extraction repeats an app's private directory under data/data,
    data/user/0 and data_mirror, and can carry a second Android user's own copy
    under data/user/<n>. unique_files collapses the first kind and keeps the
    second, so a second user's preferences are read rather than skipped.
    """
    return sorted(
        str(f) for f in unique_files(context)
        if os.path.basename(str(f)) == basename
    )


def decode_jwt(token):
    try:
        payload_b64 = token.split(".")[1]
        missing_padding = len(payload_b64) % 4
        if missing_padding:
            payload_b64 += "=" * (4 - missing_padding)
        decoded = base64.b64decode(payload_b64).decode("utf-8")
        return json.loads(decoded)
    except Exception:  # pylint: disable=broad-exception-caught
        return None


def format_key_name(key):
    name = key.replace("KEY_", "").replace("_", " ")
    return " ".join(word.capitalize() for word in name.split())


@artifact_processor
def get_nova_momo_prefs(context):
    data_headers = ("Category", "Field", "Value", "Android User")
    data_list = []
    sources = []

    for file_path in _prefs_files(context, "MOMO_PREF_FILE.xml"):
        try:
            root = ET.parse(file_path).getroot()
        except Exception as e:  # pylint: disable=broad-exception-caught
            logfunc(f"Nova account preferences - could not parse XML: {e}")
            continue
        rows = []

        for elem in root:
            name = elem.get("name")
            value = elem.get("value") if elem.get("value") is not None else elem.text
            if not name:
                continue

            if name == "KEY_USER_FIREBASE_ID_TOKEN":
                decoded = decode_jwt(value)
                if decoded:
                    for k, v in [
                        ("Email", decoded.get("email")),
                        ("Name", decoded.get("name")),
                        ("UID", decoded.get("user_id")),
                        ("Provider", decoded.get("firebase", {}).get("sign_in_provider")),
                    ]:
                        rows.append(("Account", k, v))
            elif name.startswith("KEY_DID_") or name.startswith("KEY_IS_"):
                rows.append(
                    ("Settings", format_key_name(name), "Yes" if value == "true" else "No")
                )
            else:
                rows.append(("Data", format_key_name(name), value))

        user = android_user(context.get_relative_path(file_path))
        data_list.extend(row + (user,) for row in rows)
        sources.append(file_path)

    return data_headers, data_list, "\n".join(sources)


@artifact_processor
def get_nova_adapty_prefs(context):
    data_headers = ("Category", "Field", "Value", "Android User")
    data_list = []
    sources = []

    for file_path in _prefs_files(context, "AdaptySDKPrefs.xml"):
        try:
            root = ET.parse(file_path).getroot()
        except Exception as e:  # pylint: disable=broad-exception-caught
            logfunc(f"Nova Adapty preferences - could not parse XML: {e}")
            continue
        rows = []

        for elem in root:
            name = elem.get("name")
            value = elem.get("value") if elem.get("value") is not None else elem.text
            if not name or not value:
                continue

            if name == "LAST_SENT_INSTALLATION_META":
                for k, v in json.loads(value).items():
                    rows.append(("Installation Meta", k, "" if v is None else str(v)))
            elif name in ["get_purchaser_info_response", "PROFILE"]:
                p_data = json.loads(value)
                attrs = p_data.get("data", p_data).get("attributes", p_data)
                custom = attrs.get("custom_attributes", {})
                for k, v in [
                    ("Is Test User", attrs.get("is_test_user")),
                    ("Old Instance ID", custom.get("oldAppInstanceId")),
                    ("Total Revenue", attrs.get("total_revenue_usd")),
                    ("Paywall", custom.get("paywallType")),
                ]:
                    rows.append(("Payment Profile", k, "" if v is None else str(v)))

        user = android_user(context.get_relative_path(file_path))
        data_list.extend(row + (user,) for row in rows)
        sources.append(file_path)

    return data_headers, data_list, "\n".join(sources)
