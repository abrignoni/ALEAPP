__artifacts_v2__ = {
    "adb_hosts": {
        "name": "ADB Hosts",
        "description": "Public keys in the device's misc/adb/adb_keys file, with the username "
                       "and hostname comment recorded beside a key where one was written.",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-11-21",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per line of adb_keys that holds text. If more than one adb_keys file "
                 "is matched, only the first is read. ADB Public Key is the first token of "
                 "the line. Username and Hostname are the comment after it, split at the first "
                 "@; a comment with no @ is reported whole as Username, and a line with no "
                 "comment leaves both blank. The comment is written by the connecting computer's "
                 "adb and is that program's own statement of user and host, not an "
                 "identification; on the tested images most comments held a placeholder word "
                 "in place of names. The same key appears in ADB Authorizations "
                 "(adb_temp_keys.xml) when that file holds it, which gives the last connection "
                 "time stored for it. The key can be compared with the first token of a "
                 "computer's adbkey.pub: adb writes the same base64 key there (client/auth.cpp "
                 "line 99 and crypto/rsa_2048_key.cpp CalculatePublicKey, AOSP packages/modules/"
                 "adb at tag android-14.0.0_r1). This was not tested against a known computer, "
                 "and the comment can differ, because adb rebuilds it at each connection. On the 14 "
                 "images of the 23 run on 2026-12-01 that hold adb_keys, each non-empty line "
                 "gave one row (16 in all), 3 lines had no comment, and 14 of the 16 keys were "
                 "also in that image's adb_temp_keys.xml.",
        "paths": ('*/misc/adb/adb_keys'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "terminal",
        "sample_data": {
            "cookbook_a11": "Android 11 | 1 row",
            "galaxys10_a10": "Android 10 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "pixel7a_a14": "Android 14 | 1 row",
            "russell_a14": "Android 14 | 1 row",
            "s20fe_a13": "Android 13 | 1 row",
            "samsungs20_a13": "Android 13 | 1 row",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | 1 row",
            "russell_pixel6a_a13": "Android 13 | 1 row",
            "userb2_a13": "Android 13 | 1 row",
        }
    }
}


from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_txt_file_content, device_info


@artifact_processor
def adb_hosts(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "adb_keys")
    data_list = []

    for line in get_txt_file_content(source_path):
        # Each line is a public key followed, where the host's adb wrote one, by whitespace
        # and a user@hostname comment.
        parts = line.strip().split(None, 1)
        if not parts:
            continue
        comment = parts[1].strip() if len(parts) > 1 else ''
        username, _, hostname = comment.partition('@')
        if comment and 'unknown' not in comment:
            device_info("ADB Hosts", "Hosts", comment, source_path)
        data_list.append((username, hostname, parts[0]))

    data_headers = ('Username', 'Hostname', 'ADB Public Key')

    return data_headers, data_list, source_path
