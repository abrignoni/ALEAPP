__artifacts_v2__ = {
    "get_network_tracking_areas": {
        "name": "Mobile Network Tracking Areas",
        "description": "Mobile networks and area codes (tracking or location area) recorded while the phone used "
                       "mobile data, from the bandwidth statistics Android's phone service keeps in its shared "
                       "preferences.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Meanings are from AOSP's LinkBandwidthEstimator (tags android-14.0.0_r1 and, where stated, "
                 "android-13.0.0_r1), which keeps a running count of download and upload speed samples for each network, network type and area: "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#1202 (counts), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#1160 (entry name), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#1082 (area code), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#684 (area and total), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#441 (screen on and mobile data in use), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#669 (enough data), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#1043 (area change), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#101 (unknown area, Android 14), "
                 "https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/"
                 "telephony/java/android/telephony/CellInfo.java#40 (2147483647), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#975 (NR_NSA), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/7167c3c4a2ea259566d8bcca408533f063fc5907/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#1139 (unknown area, Android 13), "
                 "https://android.googlesource.com/platform/frameworks/opt/telephony/+/7167c3c4a2ea259566d8bcca408533f063fc5907/"
                 "src/java/com/android/internal/telephony/data/LinkBandwidthEstimator.java#1113 (area code 0, Android 13)\n"
                 "Network is the operator's MCC and MNC. Area Code (TAC or LAC) is the tracking area code (TAC) for "
                 "LTE and 5G and the location area code (LAC) for GSM, WCDMA and TD-SCDMA. An area code identifies a "
                 "network area, not a position.\n"
                 "Download Samples and Upload Samples add up the counts of every signal level. They count speed "
                 "samples, not visits or connections. The code takes them only while the screen is on, mobile data "
                 "is the default route and enough data moves, so a missing area does not mean the phone was not "
                 "there. These entries have no time and no SIM slot, so a row does not say when the phone was in "
                 "the area or which SIM was used.\n"
                 "Network Type is as stored. In the code NR_NSA is an LTE connection with 5G added, so an area can "
                 "have both an LTE and an NR_NSA row. The code does not start a new sample when only the area "
                 "changes, so a sample begun in one area can be counted under the next.\n"
                 "For each network and type the store also keeps a total under an unknown area code (-1 in the "
                 "Android 13 code read, 2147483647 in Android 14). It is left out, because on every tested image it "
                 "equals the sum of the areas. Where it is the only entry it is reported with a blank area code. No "
                 "tested image has such a row. The Android 14 code counts a sample twice there when it has no area. "
                 "In the Android 13 code an area code of 0 can mean the area was not known. The speed totals are "
                 "not reported.\n"
                 "Android User held 0 on every row of the tested images.",
        "paths": ('*/com.android.phone/shared_prefs/com.android.phone_preferences.xml',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "map",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 2 rows",
            "anne_a15": "Android 15 | 38 rows",
            "cookbook_a11": "Android 11 | 0 rows (the file has no such statistics)",
            "dragna_pixel9a_a16": "Android 16 | 19 rows",
            "falken_a326u_a13": "Android 13 | 2 rows",
            "galaxys10_a10": "Android 10 | 0 rows (the file has no such statistics)",
            "hc_pixel8pro_a16": "Android 16 | 15 rows",
            "kevin_pocox7_a15": "Android 15 | 7 rows",
            "pixel3_a12": "Android 12 | 3 rows",
            "pixel7a_a14": "Android 14 | 18 rows",
            "russell_a14": "Android 14 | 35 rows",
            "russell_pixel6a_a13": "Android 13 | 12 rows",
            "s20fe_a13": "Android 13 | 0 rows (the file has no such statistics)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows (the file has no such statistics)",
            "samsung_a166u_a16_known_20261117": "Android 16 | 1 row",
            "samsunga53_a14": "Android 14 | 2 rows",
            "samsungs20_a13": "Android 13 | 3 rows",
            "sharon_a13": "Android 13 | 4 rows",
            "sharon_a14": "Android 14 | 16 rows",
        },
    },
}

import re
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import store_user, union_view_rows, unique_files
from scripts.ilapfuncs import abxread, artifact_processor, checkabx, logfunc

COUNT_KEY = re.compile(r'Plmn(.*?)Rat(.*)Tac(-?\d+)Link([01])Level\d+Count')
UNKNOWN_AREAS = {'-1', '2147483647'}


def _area_counts(root):
    """{(network, type, area): [upload, download]} with the unknown area codes joined under a blank area."""
    counts = {}
    for entry in root.iter('int'):
        match = COUNT_KEY.fullmatch(entry.get('name') or '')
        if not match:
            continue
        network, network_type, area, link = match.groups()
        area = '' if area in UNKNOWN_AREAS else area
        counts.setdefault((network, network_type, area), [0, 0])[int(link)] += int(entry.get('value'))
    return counts


def _preferences(path, relative):
    """The root element of a shared preferences file, text or binary XML, or None when it cannot be read."""
    try:
        return abxread(path, False).getroot() if checkabx(path) else ET.parse(path).getroot()
    except (ET.ParseError, OSError, ValueError, EOFError, IndexError, KeyError, NotImplementedError) as error:
        logfunc(f'Could not read {relative}: {type(error).__name__}')
    # abxread raises AbxDecodeError, a class defined inside the function, so it cannot be named here.
    except Exception as error:  # pylint: disable=broad-except
        if type(error).__name__ != 'AbxDecodeError':
            raise
        logfunc(f'Could not read {relative}: {type(error).__name__}')
    return None


@artifact_processor
def get_network_tracking_areas(context):
    headers = ('Network (MCC and MNC)', 'Network Type', 'Area Code (TAC or LAC)', ('Download Samples', 'number'),
               ('Upload Samples', 'number'), 'Android User')
    file_rows = {}
    for path in map(str, unique_files(context, keep_differing_views=True)):
        relative = context.get_relative_path(path)
        root = _preferences(path, relative)
        if root is None:
            continue
        try:
            counts = _area_counts(root)
        except (TypeError, ValueError) as error:
            logfunc(f'Could not read {relative}: {type(error).__name__}')
            continue
        with_areas = {(network, network_type) for network, network_type, area in counts if area}
        file_rows[path] = [(network, network_type, area, download, upload, store_user(relative))
                           for (network, network_type, area), (upload, download) in sorted(counts.items())
                           if area or (network, network_type) not in with_areas]
    return headers, union_view_rows(context, file_rows.items()), '\n'.join(file_rows)
