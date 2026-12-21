__artifacts_v2__ = {
    "get_build": {
        "name": "Build",
        "description": "Reads thirteen named build properties from the vendor and system "
                       "build.prop files and reports up to seven labels this module assigns "
                       "(Manufacturer, Brand, Model, Device, Build Version Release (vendor file first), "
                       "Build Version SDK (vendor file first), Version Release). A label is reported at most "
                       "once, with one value.",
        "author": "@abrignoni",
        "creation_date": "2020-03-30",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The Label column holds this module's label, not the stored property key. A label is reported at "
                 "most once, from the first file and line that carries one of its keys, vendor file first. When both "
                 "files carry a key for the same label, the vendor file's value is reported and the system file's "
                 "value is not shown here. A label with no key in the vendor file takes the system file's value. "
                 "Build Version Release (vendor file first) and Build Version SDK (vendor file first) take the first "
                 "of their two keys found, vendor file first. On galaxys10_a10, pixel7a_a14, russell_pixel6a_a13 "
                 "and samsunga53_a14 that was ro.vendor.build.version.release and ro.vendor.build.version.sdk from "
                 "the vendor file. Where the vendor file carries neither, they take the first of the same two keys "
                 "found in the system file. That case was seen on cookbook_a11, which has only the system file. The "
                 "Device Info line uses the same value. The Android version value that an artifact can check before "
                 "it parses its files is not taken from the Build Version Release (vendor file first) label. The OS "
                 "Version artifact runs first. It sets the value from the first field of the usagestats version file "
                 "when a line there has at least three fields. When that left it unset, this artifact sets it from "
                 "ro.system.build.version.release in the system file, else ro.build.version.release in the system "
                 "file. It leaves it unset when the system file has no value for either. Version Release holds "
                 "ro.system.build.version.release. On galaxys10_a10, pixel7a_a14, russell_pixel6a_a13 and "
                 "samsunga53_a14 that key was present only in the system file. The module accepts it from either "
                 "file. In AOSP android-11.0.0_r1, tools/buildinfo_common.sh takes a partition name and writes "
                 "ro.<partition>.build.version.release and ro.<partition>.build.version.sdk (lines 20 and 22, "
                 "https://android.googlesource.com/platform/build/+/9d2242d67e673ed357812999705a7b91be3a1f58/tools/buildinfo_common.sh#20). "
                 "core/Makefile at the same commit calls it with 'vendor' for the vendor build.prop and 'system' "
                 "for the system build.prop. The unqualified ro.build.version.* keys are written by "
                 "tools/buildinfo.sh. A vendor's own build system can differ. A vendor partition value is not "
                 "established here as the running system's version: on samsunga53_a14 the vendor file and the system "
                 "file carry different release and SDK values.",
        "paths": ('*/vendor/build.prop', '*/system/build.prop'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "info-circle",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 7 rows",
            "hc_pixel8pro_a16": "Android 16 | 7 rows",
            "pixel7a_a14": "Android 14 | 7 rows",
            "samsunga53_a14": "Android 14 | 7 rows",
            "sharon_a14": "Android 14 | 7 rows",
            "russell_pixel6a_a13": "Android 13 | 7 rows",
            "cookbook_a11": "Android 11 | 7 rows",
            "dragna_pixel9a_a16": "Android 16 | 7 rows",
            "hc_pixel8pro_a17": "Android 17 | 7 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 7 rows",
            "russell_a14": "Android 14 | 7 rows",
            "s20fe_a13": "Android 13 | 7 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 7 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 7 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
}

import scripts.artifacts.artGlobals

from scripts.ilapfuncs import artifact_processor, logfunc, logdevinfo

# prop key -> report label. The vendor build.prop uses the ro.*vendor* keys; the
# system build.prop carries ro.product.system.* plus the unqualified legacy
# ro.build.version.* keys.
BUILD_PROPS = {
    'ro.product.vendor.manufacturer': 'Manufacturer',
    'ro.product.system.manufacturer': 'Manufacturer',
    'ro.product.vendor.brand': 'Brand',
    'ro.product.system.brand': 'Brand',
    'ro.product.vendor.model': 'Model',
    'ro.product.system.model': 'Model',
    'ro.product.vendor.device': 'Device',
    'ro.product.system.device': 'Device',
    'ro.vendor.build.version.release': 'Build Version Release (vendor file first)',
    'ro.build.version.release': 'Build Version Release (vendor file first)',
    'ro.vendor.build.version.sdk': 'Build Version SDK (vendor file first)',
    'ro.build.version.sdk': 'Build Version SDK (vendor file first)',
    'ro.system.build.version.release': 'Version Release',
}

# keys read, in this order, for the Android version other artifacts check; only
# values from system/build.prop are used
SYSTEM_VERSION_KEYS = ('ro.system.build.version.release', 'ro.build.version.release')

# labels whose device info entry keeps its historical wording
DEVINFO_TEXT = {
    'Build Version Release (vendor file first)': 'Build version release per build.prop (vendor file first)',
    'Version Release': 'Version release',
}


@artifact_processor
def get_build(context):
    files_found = [str(x) for x in context.get_files_found()]
    # vendor/build.prop first so its values win over system/build.prop duplicates
    files_found.sort(key=lambda p: 0 if p.replace('\\', '/').endswith('/vendor/build.prop') else 1)

    data_list = []
    seen_labels = set()
    source_paths = []
    system_versions = {}

    for file_found in files_found:
        is_system = file_found.replace('\\', '/').endswith('/system/build.prop')
        with open(file_found, "r", encoding='utf-8', errors='replace') as f:
            for line in f:
                key, sep, value = line.strip().partition('=')
                if sep and is_system and key in SYSTEM_VERSION_KEYS:
                    system_versions.setdefault(key, value)
                label = BUILD_PROPS.get(key)
                if not sep or label is None or label in seen_labels:
                    continue
                seen_labels.add(label)
                data_list.append((label, value))
                if file_found not in source_paths:
                    source_paths.append(file_found)
                if label == 'Build Version Release (vendor file first)':
                    logfunc(f"Build version release per build.prop (vendor file first): {value}")
                logdevinfo(f"<b>{DEVINFO_TEXT.get(label, label)}: </b>{value}")

    # The Android version other artifacts check is the system partition's, not the
    # vendor partition's. usagestatsVersion runs first and sets it when the usagestats
    # version file is present; this only fills it when that left it unset.
    system_version = next((system_versions[k] for k in SYSTEM_VERSION_KEYS if system_versions.get(k)), None)
    if scripts.artifacts.artGlobals.versionf == 0:
        if system_version is not None:
            scripts.artifacts.artGlobals.versionf = system_version
            logfunc(f"Android version for version checks, per system/build.prop: {system_version}")
        else:
            logfunc("Android version for version checks: not set, no release value in system/build.prop")

    if not source_paths:
        source_paths.append(files_found[0])

    data_headers = ('Label', 'Value')
    return data_headers, data_list, '\n'.join(source_paths)
