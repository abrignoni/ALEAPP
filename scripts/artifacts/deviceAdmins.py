__artifacts_v2__ = {
    "deviceAdmins": {
        "name": "Device Administrators and Owners",
        "description": "Apps registered as device administrators, device owner or profile owner, per Android user, "
                       "as device_policies.xml, device_owner_2.xml and profile_owner.xml record them",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Role is \"device admin\" for each admin element of device_policies.xml (its name attribute is the "
                 "component), and \"device owner\" or \"profile owner\" for those elements of device_owner_2.xml or "
                 "profile_owner.xml. Android User is the folder the file sits in (/data/system/ is user 0, "
                 "/data/system/users/N/ is user N); for an owner, the userId attribute of the element when it has "
                 "one, else, for the device owner, that of the device-owner-context element. Package is the "
                 "package attribute of an owner, else the part of the component before \"/\". Element and "
                 "attribute names follow AOSP DevicePolicyData and OwnersData; plain XML and ABX (Android 12 and "
                 "later) are both read. The policies each admin asked for are not decoded. A listed admin is "
                 "registered, not proof that it used any of its powers; an admin removed before the extraction is "
                 "not listed. The admin and owner elements hold no time; the pending-ota-info and "
                 "policy-engine-migration elements of device_owner_2.xml are not read. A copy under a Magisk mirror "
                 "folder is skipped. A file goes "
                 "to the source paths once it gave rows; one that does not parse is logged by its error type. The "
                 "device_policy service dump of a bug report is read by Bug Report - Device Policy Admins and Bug "
                 "Report - Device Policy State.",
        "paths": ('*/system/device_policies.xml', '*/system/users/*/device_policies.xml',
                  '*/system/device_owner_2.xml', '*/system/users/*/profile_owner.xml'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "shield",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 1 row",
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

_OWNERS = {'device-owner': 'device owner', 'profile-owner': 'profile owner'}


def _root(path, relative):
    try:
        return abxread(path, False).getroot() if checkabx(path) else ET.parse(path).getroot()
    except (ET.ParseError, OSError, ValueError) as ex:
        logfunc(f'Device Administrators and Owners: {relative} not read: {type(ex).__name__}')
        return None


def _user(parts):
    return parts[-2] if len(parts) > 2 and parts[-3] == 'users' and parts[-2].isdigit() else '0'


@artifact_processor
def deviceAdmins(context):
    data_list, source_paths = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        parts = re.split(r'[\/]', relative)
        if 'mirror' in parts:
            continue  # a Magisk mirror of the same file
        root = _root(file_found, relative)
        if root is None:
            continue
        before = len(data_list)
        user = _user(parts)
        if parts[-1] == 'device_policies.xml':
            for admin in root.iter('admin'):
                component = admin.get('name', '')
                data_list.append((user, 'device admin', component.split('/')[0], component))
        else:
            context_user = next((e.get('userId') for e in root.iter('device-owner-context') if e.get('userId')), None)
            for element in root.iter():
                if element.tag in _OWNERS:
                    owner_user = (element.get('userId') or (context_user if element.tag == 'device-owner' else None)
                                  or user)
                    component = element.get('component', '')
                    data_list.append((owner_user, _OWNERS[element.tag],
                                      element.get('package') or component.split('/')[0], component))
        if len(data_list) > before:
            source_paths.append(file_found)
    data_headers = ('Android User', 'Role', 'Package', 'Admin Component')
    return data_headers, data_list, '\n'.join(source_paths)
