__artifacts_v2__ = {
    "get_log": {
        "name": "Garmin - Matching Log Lines",
        "description": "Reports app.log lines from Garmin Connect that contain a token attribute name, with the line number and the log line. Credential values are redacted on a best-effort basis; treat the columns as raw log text.",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-23",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "One row per LF-delimited app.log line containing any of access_token, expires_in, "
                 "refresh_token, token_type, id_token or Authorization. Matching is case-sensitive "
                 "and the whole line is reported as stored, except that the value of a known "
                 "credential field (access_token, refresh_token, id_token, oauth_token, "
                 "oauth_token_secret, oauth_signature, oauth_consumer_key, or a Bearer value) is "
                 "replaced with <redacted> in both the text and the line-bytes columns. The "
                 "redaction is best effort and does not catch every token form, so treat both "
                 "columns as raw log text that can still contain credential material. On the tested "
                 "images the matching lines are OAuth 1.0 Authorization headers for Garmin API "
                 "requests: each carries a redacted oauth_token and oauth_signature and a preserved "
                 "oauth_timestamp (Unix seconds) and oauth_nonce (pixel3_a11 103 lines; pixel3_a12 "
                 "2 of 3 lines, the third a UI string). Text Decoding flags a line whose bytes are "
                 "not valid UTF-8. Android User names the user and Log File Name names the log.",
        "paths": ('*/com.garmin.android.apps.connectmobile/files/logs/app.log*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "activity",
        "sample_data": {
            "hickman_a13": "Android 13 | com.garmin.android.apps.connectmobile vc 6998 | 0 rows (log present, no matching lines)",
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 103 rows, OAuth 1.0 Authorization headers (oauth_token and oauth_signature redacted, oauth_timestamp kept)",
            "pixel3_a12": "Android 12 | com.garmin.android.apps.connectmobile vc 6255 | 3 rows (2 OAuth 1.0 Authorization headers, 1 UI string)",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows (log present, no matching lines)",
        },
    }
}

import re
from pathlib import Path

from scripts.artifacts.storagePathViews import unique_files, android_user
from scripts.ilapfuncs import artifact_processor, logfunc

ATTRIBUTES = ('access_token', 'expires_in', 'refresh_token', 'token_type', 'id_token',
              'Authorization')

# Credential fields whose value must not reach the report. oauth_timestamp, oauth_nonce,
# oauth_signature_method and oauth_version are not secrets and are left in place. Redaction is
# best effort: the quoted form covers the OAuth 1.0 Authorization header, the bare form covers
# key=value and Bearer tokens, but an unanchored token elsewhere in a line is not caught.
_QUOTED = re.compile(
    rb'(?i)((?:oauth_token|oauth_token_secret|oauth_signature|oauth_consumer_key|'
    rb'access_token|refresh_token|id_token)=")([^"]*)(")')
_BARE = re.compile(
    rb'(?i)(oauth_token|oauth_token_secret|oauth_signature|oauth_consumer_key|'
    rb'access_token|refresh_token|id_token|bearer)([ \t:="\']+)([A-Za-z0-9%._\-+/]{16,}={0,2})')


def _redact(raw_line):
    out = _QUOTED.sub(lambda m: m.group(1) + b'<redacted>' + m.group(3), raw_line)
    out = _BARE.sub(lambda m: m.group(1) + m.group(2) + b'<redacted>', out)
    return out


@artifact_processor
def get_log(context):
    data_list = []
    source_paths = []
    files = sorted(unique_files(context), key=context.get_relative_path)
    for file_found in files:
        file_found = str(file_found)
        if not Path(file_found).name.startswith('app.log'):
            continue
        relative = context.get_relative_path(file_found)
        user = android_user(relative)
        log_name = Path(file_found).name
        try:
            with open(file_found, 'rb') as stream:
                source_paths.append(file_found)
                for line_number, raw_line in enumerate(stream, 1):
                    matched = [name for name in ATTRIBUTES if name.encode('ascii') in raw_line]
                    if not matched:
                        continue
                    shown = _redact(raw_line)
                    try:
                        line = shown.decode('utf-8')
                        decoding = 'UTF-8'
                    except UnicodeDecodeError:
                        line = shown.decode('utf-8', errors='backslashreplace')
                        decoding = 'Invalid UTF-8 bytes escaped; line bytes in hex'
                    data_list.append((line_number, ', '.join(matched), line, shown.hex(),
                                      decoding, user, log_name))
        except OSError as error:
            logfunc(f'Garmin log read error for {relative}: {error.strerror or type(error).__name__}')
    data_headers = ('Line Number', 'Matched Attributes', 'Log Line',
                    'Line Bytes (hex)', 'Text Decoding', 'Android User', 'Log File Name')
    return data_headers, data_list, '\n'.join(source_paths)
