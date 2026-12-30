__artifacts_v2__ = {
    "deviceAdmins": {
        "name": "Device Administrators and Profile Owners",
        "description": "Device administrator and profile owner registrations by Android user",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Android stores device administrators in device_policies.xml under policies/admin. "
                 "The name attribute identifies the component. Profile owners come from root/profile-owner "
                 "in profile_owner.xml. Package comes from the package attribute when present or from the "
                 "component before the slash. The user number comes from system/users/N. The policy file "
                 "directly under system belongs to user 0. A registration does not show when the app used "
                 "a policy. This report excludes device_owner_2.xml. The layout follows DevicePolicyData "
                 "and OwnersData in AOSP android-14.0.0_r1. The cookbook_a11 files were XML and the "
                 "samsung_a166u_a16_known_20261117 files were Android binary XML (ABX). "
                 "An unpublished community report says that turning on Family Link parental controls for a "
                 "child account on a test device added an admin named com.google.android.gms.supervision/"
                 "com.google.android.gms.kids.account.receiver.ProfileOwnerReceiver to the "
                 "device_policies.xml directly under system. The report did not give the Android version or "
                 "the device model, and it has not been verified for this artifact. This entry alone does "
                 "not establish that Family Link is active, and its absence does not establish that it is not.",
        "paths": ('*/system/device_policies.xml', '*/system/users/*/device_policies.xml',
                  '*/system/users/*/profile_owner.xml'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "shield",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 1 row",
            "cookbook_a11": "Android 11 | 3 rows",
            "samsungs20_a13": "Android 13 | 3 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 3 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 1 row",
            "pixel7a_a14": "Android 14 | 0 rows"
        }
    }
}

import re
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import abxread, artifact_processor, checkabx, logfunc

_STORE = re.compile(r'(?:^|/)system/(?:users/([0-9]+)/)?(device_policies[.]xml|profile_owner[.]xml)$')


def _root(path, relative):
    try:
        return abxread(path, False).getroot() if checkabx(path) else ET.parse(path).getroot()
    # The ABX reader defines its own exception inside abxread. Isolate each file and log the failure.
    except Exception as ex:  # pylint: disable=broad-exception-caught
        logfunc(f'Device Administrators and Profile Owners: {relative} not read: {type(ex).__name__}')
        return None


@artifact_processor
def deviceAdmins(context):
    data_list, source_paths = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        match = _STORE.search(relative.replace('\\', '/'))
        if not match:
            continue
        user, filename = match.groups()
        profile = filename == 'profile_owner.xml'
        if profile and user is None:
            continue
        root = _root(file_found, relative)
        if root is None:
            continue
        if root.tag != ('root' if profile else 'policies'):
            logfunc(f'Device Administrators and Profile Owners: unexpected root in {relative}')
            continue
        source_paths.append(file_found)
        for element in root.findall('profile-owner' if profile else 'admin'):
            component = element.get('component' if profile else 'name', '')
            package = element.get('package') if profile else None
            if not package and not component:
                logfunc(f'Device Administrators and Profile Owners: missing component in {relative}')
                continue
            data_list.append((user or '0', 'profile owner' if profile else 'device admin',
                              package or component.split('/')[0], component))
    data_headers = ('Android User', 'Role', 'Package', 'Admin Component')
    return data_headers, data_list, '\n'.join(source_paths)
