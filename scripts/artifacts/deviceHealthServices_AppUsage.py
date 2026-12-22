__artifacts_v2__ = {
    "get_Turbo_AppUsage": {
        "name": "Turbo_AppUsage",
        "description": "Times stored per app package in Device Health Services' app_usage_stats.xml. In the app versions read, each is "
                       "the time of a UsageStats activity resumed event.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-06-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Each string in the file's app_usage_stats set is a package name, a '#' and a comma separated list of "
                 "times, one row per time. The times are read as Unix milliseconds in UTC. In the app, decompiled "
                 "from the copy preinstalled on hc_pixel8pro_a16 (1.27.0, version code 10271942), and the newer one "
                 "installed on hc_pixel8pro_a17, the list holds timestamps of UsageStats events of type 1 (ACTIVITY_RESUMED, called MOVE_TO_FOREGROUND "
                 "before Android 10) from between the file's start_time_millis and end_time_millis; the two "
                 "bounds are not reported. It need not hold every such event: the app stops at a count limit and drops "
                 "packages that are no longer installed. Older versions of the app were not read. The file's "
                 "times can be older than every event UsageStats still holds, as all of them were on dragna_pixel9a_a16, "
                 "hc_pixel8pro_a16 and hc_pixel8pro_a17. "
                 "A second store of such times, app_usage_stats_cache.db, which the app uses in place of the file when a "
                 "flag is set, is not reported: on the same three images each "
                 "launch in it was already in UsageStats. Copies of the file that differ are each read, and a row "
                 "they share is reported once; this added 7 rows on pixel3_a12.",
        "paths": ('*/com.google.android.apps.turbo/shared_prefs/app_usage_stats.xml',),
        "output_types": "standard",
        "artifact_icon": "chart-bar",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.turbo | 221 rows",
            "cookbook_a11": "Android 11 | com.google.android.apps.turbo | 15 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.turbo | 76 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.turbo vc 10235989 | 744 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.turbo vc 10272287 | 794 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.turbo | 794 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.turbo | 2111 rows",
            "pixel3_a11": "Android 11 | com.google.android.apps.turbo | 1221 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.turbo | 1292 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.turbo vc 10270262 | 1677 rows",
            "russell_a14": "Android 14 | com.google.android.apps.turbo | 188 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.turbo vc 10261629 | 928 rows",
            "s20fe_a13": "Android 13 | com.google.android.apps.turbo | 383 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.google.android.apps.turbo | 1962 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.apps.turbo | 2306 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.turbo | 79 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.turbo | 232 rows",
            "sharon_a13": "Android 13 | com.google.android.apps.turbo | 155 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.turbo vc 10261629 | 79 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.turbo vc 10270697 | 1 row",
        },
    }
}

import datetime
import re
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.artifacts.storagePathViews import union_view_rows, user_files


INVALID_XML_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
BARE_AMPERSAND = re.compile(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9A-Fa-f]+);)')


def _parse_xml(file_found, label):
    """Parse XML, recovering from invalid tokens / unescaped ampersands; empty element if unparseable."""
    try:
        return ET.parse(file_found).getroot()
    except ET.ParseError:
        with open(file_found, encoding='utf-8', errors='replace') as f:
            xml = BARE_AMPERSAND.sub('&amp;', INVALID_XML_CHARS.sub('', f.read()))
        try:
            return ET.fromstring(xml)
        except ET.ParseError as ex:
            logfunc(f'Skipping unparseable XML {label}: {ex}')
            return ET.Element('empty')


def _launches(root, path):
    """(time, package) for every time in the file's app_usage_stats set."""
    rows = []
    for elem in root.iter(tag='string'):
        package, separator, times = (elem.text or '').partition('#')
        if not separator:
            continue
        for value in times.split(','):
            try:
                stamp = datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
            except (ValueError, OverflowError, OSError):
                logfunc(f'Turbo_AppUsage: a time that cannot be read was left out of {path}')
                continue
            rows.append((stamp, package))
    return rows


@artifact_processor
def get_Turbo_AppUsage(context):
    file_rows = []
    for path, user in user_files(context, 'app_usage_stats.xml', keep_differing_views=True):
        relative = context.get_relative_path(path)
        file_rows.append((path, [(*row, user) for row in _launches(_parse_xml(path, relative), relative)]))

    data_list = union_view_rows(context, file_rows)
    data_headers = (('Timestamp', 'datetime'), 'Package Name', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)
