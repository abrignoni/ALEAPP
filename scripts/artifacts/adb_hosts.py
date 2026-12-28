__artifacts_v2__ = {
    "adb_hosts": {
        "name": "ADB Hosts",
        "description": "Public keys in the device's misc/adb/adb_keys file, with the username "
                       "and hostname comment recorded beside a key where one was written.",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-11-21",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per line of adb_keys that holds text. If more than one adb_keys file "
                 "is matched, only the first is read. ADB Public Key is the first token of "
                 "the line. Username and Hostname are the comment after it, split at the first "
                 "@; a comment with no @ is reported whole as Username, and a line with no "
                 "comment leaves both blank. A comment that is only @ also leaves both blank, so "
                 "two blank cells do not show that the line had no comment. The platform writes "
                 "each line as the connecting program sent it (frameworks/base "
                 "AdbDebuggingManager.java writeKeys at tag android-14.0.0_r1). The comment is "
                 "that program's own statement of user and host. It is not an identification. "
                 "AOSP adb (packages/modules/adb at tag android-14.0.0_r1) builds it from the "
                 "login name and the host name, takes each from an environment variable when "
                 "one is set, and leaves a name it cannot read empty (sysdeps/env.cpp "
                 "GetLoginNameUTF8 and GetHostNameUTF8). Older AOSP adb wrote a fixed "
                 "placeholder word instead (system/core adb/adb_auth_host.cpp get_user_info). "
                 "At tag android-7.1.1_r1 it did so for either name it could not read; on "
                 "Windows it read only the HOSTNAME and LOGNAME environment variables, so "
                 "without them both names are the placeholder. At tag android-9.0.0_r1 it wrote "
                 "the placeholder as the host when it could not read the host name, and did the "
                 "same, with the user part left empty, when it could not read the login name. "
                 "At each of these three tags the key file adb generates ends in a comment. "
                 "At the two older tags adb sends adbkey.pub as it finds it, so a file "
                 "made or edited by another program is sent unchanged. Which program and "
                 "version wrote each line is not established. The same key appears in ADB "
                 "Authorizations (adb_temp_keys.xml) when that file holds it, which gives the "
                 "last connection time stored for it. The key can be compared with the first "
                 "token of a computer's adbkey.pub: adb writes the same base64 key there "
                 "(client/auth.cpp line 99 and crypto/rsa_2048_key.cpp CalculatePublicKey at "
                 "tag android-14.0.0_r1). This was not tested against a known computer, and the "
                 "comment can differ. At that tag adb rebuilds the line each time it sends the "
                 "key: the key from the private key, the comment from the login and host names "
                 "at that moment (client/auth.cpp adb_auth_get_userkey). On the 14 images in "
                 "sample_data, rerun on 2026-12-12, each non-empty line gave one row (16 in "
                 "all), 3 lines had no comment, 12 of the 13 comments held a placeholder word in "
                 "place of one or both names, and 14 of the 16 keys were also in that image's "
                 "adb_temp_keys.xml.",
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
        # Each line is a public key followed, where the connecting program supplied one, by
        # whitespace and a comment.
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
