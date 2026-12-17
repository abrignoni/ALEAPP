__artifacts_v2__ = {
    "fcm_outlook": {
        "name": "FCM-Outlook Notifications",
        "description": "Outlook Notifications from FCM",
        "author": "Alex Caithness & @jfhyla",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-17",
        "last_updated": "2025-07-31",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Not exercised: the artifact produced no rows on the ten images listed in sample_data. FCM Timestamp is the number in the queue record's key, read as microseconds since 1970-01-01 and shown in UTC. On hc_pixel8pro_a16 it was 0.02 to 0.4 seconds later than the 13-digit Unix-millisecond value in the payload fields sent_ts, push_ts and sts of three apps, in all 531 records read that carry one (528 distinct keys). What those payload values mark is not established. None of the three is Outlook. Received / Renew Time is the notification's ReceivedOrRenewTime value as stored.",
        "paths": ("*/fcm_queued_messages.ldb/*"),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "database",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    }
}

"""
Copyright 2022, CCL Forensics

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""



import json
import datetime
import pathlib
from scripts.ccl.ccl_android_fcm_queued_messages import FcmIterator
__version__ = "0.2"
__description__ = """
Reads records from the fcm_queued_messages.ldb leveldb in com.google.android.gms related to 
com.microsoft.office.outlook"""
__contact__ = "Alex Caithness (research [at] cclsolutionsgroup.com)"

from scripts.ilapfuncs import logfunc, artifact_processor


def _to_utc(value):
    """The FCM reader returns a naive datetime counted from the Unix epoch; mark it UTC."""
    if isinstance(value, datetime.datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=datetime.timezone.utc)
        return value.astimezone(datetime.timezone.utc)
    return None


@artifact_processor
def fcm_outlook(context):
    files_found = context.get_files_found()
    # we only need the input data dirs not every matching file
    in_dirs = set(pathlib.Path(x).parent for x in files_found)
    rows = []
    failures = 0
    for in_db_path in in_dirs:
        with FcmIterator(in_db_path) as record_iterator:
            for rec in record_iterator:
                if rec.package == "com.microsoft.office.outlook":
                    if rec.key_values.get("type") == "OutlookPushNotification":
                        hx_message = json.loads(rec.key_values["HxMessage"])
                        for notification in hx_message["NewMailNotifications"]:
                            rows.append([
                                _to_utc(rec.timestamp),
                                notification["ReceivedOrRenewTime"],
                                rec.key,
                                [hx_message["TenantGuid"], hx_message["MailboxGuid"]],
                                notification["Sender"],
                                notification["Topic"],
                                notification["Preview"]
                            ])
                    else:
                        failures += 1

    if failures > 0:
        logfunc(f'{failures} records could not be parsed')

    data_headers = [("FCM Timestamp", "datetime"), "Received / Renew Time", "FCM Key", "Tenant / Mailbox GUID", "Sender", "Topic", "Preview"]
    source_files = "\n".join(str(x) for x in in_dirs)


    return data_headers, rows, source_files
