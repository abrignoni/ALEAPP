__artifacts_v2__ = {
    "get_settingsSecure": {
        "name": "settingsSecure",
        "description": "Per-user settings (name, value and owning package) parsed "
                       "from the settings_secure.xml file of each Android user.",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2020-04-02",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per setting element of the file, as Settings Global and Settings System read "
                 "theirs; before 2026-12-03 only android_id, bluetooth_name, bluetooth_address and "
                 "mock_location were kept. Those four are still rows here and the Bluetooth name and "
                 "address still go to the device information. Name and Value are as read: if the file needs the "
                 "reader's repair pass, control characters are removed first, and a setting kept only under "
                 "valueBase64 gives a blank Value. Package is "
                 "the setting's package attribute as stored, blank where the element has none; it is not "
                 "checked against the installed packages. Enabled Accessibility Services and Android "
                 "Setup Flags decode some of the same settings; this artifact lists every one as read. "
                 "On every image in sample_data Package was filled on every row.",
        "paths": ('*/system/users/*/settings_secure.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
        "sample_data": {
            "anne_a15": "Android 15 | 290 rows",
            "galaxys10_a10": "Android 10 | 213 rows",
            "hc_pixel8pro_a16": "Android 16 | 235 rows",
            "hickman_a13": "Android 13 | 157 rows",
            "kevin_pocox7_a15": "Android 15 | 392 rows",
            "pixel3_a11": "Android 11 | 237 rows",
            "pixel3_a12": "Android 12 | 149 rows",
            "pixel7a_a14": "Android 14 | 169 rows",
            "russell_pixel6a_a13": "Android 13 | 279 rows",
            "samsunga53_a14": "Android 14 | 227 rows",
            "sharon_a14": "Android 14 | 464 rows",
            "userb2_a13": "Android 13 | 176 rows",
        },
    }
}

import re
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, logfunc, logdevinfo, is_platform_windows, abxread, checkabx

# Characters that are invalid in XML 1.0 (raw control chars) and cause "not well-formed (invalid token)"
INVALID_XML_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
# A bare '&' not already part of a valid entity
BARE_AMPERSAND = re.compile(r'&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9A-Fa-f]+);)')


def parse_settings_root(file_found, artifact_label='settingsSecure'):
    '''Return the XML root, tolerating ABX, Android-11 rootless files, and invalid XML tokens.

    The settings_*.xml files occasionally contain raw control characters or unescaped
    ampersands inside setting values, which make a plain ET.parse() raise
    "not well-formed (invalid token)". We recover by sanitizing the text; if it is
    still unparseable the file is skipped (None) rather than erroring the artifact.
    '''
    if (checkabx(file_found)):
        return abxread(file_found, True).getroot()
    try:
        return ET.parse(file_found).getroot()
    except ET.ParseError:
        with open(file_found, encoding='utf-8', errors='replace') as f:
            xml = f.read()
        xml = INVALID_XML_CHARS.sub('', xml)
        xml = BARE_AMPERSAND.sub('&amp;', xml)
        # Android 11 stores these without a single enclosing root element
        if '<root>' not in xml:
            xml = re.sub(r"(<\?xml[^>]+\?>)", r"\1<root>", xml) + "</root>"
        try:
            return ET.fromstring(xml)
        except ET.ParseError as ex:
            logfunc(f'{artifact_label}: skipping unparseable {file_found}: {ex}')
            return None


@artifact_processor
def get_settingsSecure(context):
    files_found = context.get_files_found()

    slash = '\\' if is_platform_windows() else '/'
    data_list = []
    source_paths = []

    for file_found in files_found:
        file_found = str(file_found)
        parts = file_found.split(slash)
        uid = parts[-2]
        try:
            int(uid)
        except ValueError:
            continue  # uid was not a number
        if file_found.find('{0}mirror{0}'.format(slash)) >= 0:
            continue  # Skip mirror, it should be duplicate data

        root = parse_settings_root(file_found)
        if root is None:
            continue

        source_paths.append(file_found)
        for setting in root.iter('setting'):
            nme = setting.get('name')
            val = setting.get('value')
            if nme == 'bluetooth_name':
                logdevinfo(f"<b>Bluetooth name: </b>{val}")
            elif nme == 'bluetooth_address':
                logdevinfo(f"<b>Bluetooth address: </b>{val}")
            data_list.append((uid, nme, val, setting.get('package')))

    data_headers = ('User', 'Name', 'Value', 'Package')
    return data_headers, data_list, '\n'.join(source_paths)
