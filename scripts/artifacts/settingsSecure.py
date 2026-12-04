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
                 "reader's repair pass, control characters are removed first, and a setting with no value "
                 "attribute (a null value, or one kept only under valueBase64) gives a blank Value. A plain XML file that still does not parse is read one "
                 "setting element at a time, up to the closing settings tag. An element that does not parse "
                 "because an attribute value holds unescaped double quotes is cut at the attribute names, in "
                 "the order AOSP's SettingsState.writeSingleSetting writes them (id, name, value or valueBase64, "
                 "package, defaultValue or defaultValueBase64, defaultSysSet, tag or tagBase64, "
                 "preserve_in_restore; lines 929 to 942 of "
                 "https://android.googlesource.com/platform/frameworks/base/+/0d3ff311e6e80dee7fe88a2a2cfa272ce231c3c6/packages/SettingsProvider/src/com/android/providers/settings/SettingsState.java#929), "
                 "and Value is the text between its quotes as stored (an XML entity reference in it is decoded, as in any other value). Only AOSP's attribute names "
                 "are recognised: text shaped like another attribute between two of them stays in the value "
                 "before it. A value that holds an entity reference is not compared with the stored text, and a "
                 "tab or line break in it is read as a space. Neither was seen. A cut is used only when each name occurs once, in that "
                 "order, a value and its Base64 form are not both present, id, name and package are present, "
                 "defaultSysSet is present exactly when a default value is, and defaultSysSet and "
                 "preserve_in_restore hold the values the writer gives them (true or false, and true). When the element cannot be cut "
                 "that way, the row keeps Name, and Value and Package are blank; when the name "
                 "itself cannot be bounded the element gives no row. An element that does not start with id and name gives no row. The log counts "
                 "both. On samsungs20_a13 neither case occurred (the log shows 0 for both); both are "
                 "constructed in the unit test only. The log names the file, "
                 "its user folder and how many elements took each path. On samsungs20_a13 the user 0 file held "
                 "one such element, whose value and defaultValue hold JSON with unescaped quotes; all 240 "
                 "elements of that file were read and before 2026-12-04 none were. AOSP's text serializer "
                 "escapes double quotes (FastXmlSerializer.attribute, lines 187 to 197 of "
                 "https://android.googlesource.com/platform/frameworks/base/+/0d3ff311e6e80dee7fe88a2a2cfa272ce231c3c6/core/java/com/android/internal/util/FastXmlSerializer.java#187), "
                 "so why that file holds them unescaped is not established. Package is "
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
            "samsungs20_a13": "Android 13 | 381 rows",
            "sharon_a14": "Android 14 | 464 rows",
            "userb2_a13": "Android 13 | 176 rows",
        },
    }
}

import os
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
    still unparseable, a file with a settings element is read one setting element at a
    time, and any other file is skipped (None) rather than erroring the artifact.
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
            root = _settings_one_at_a_time(xml, file_found, artifact_label)
            if root is None:
                logfunc(f'{artifact_label}: skipping unparseable {file_found}: {ex}')
            return root


# The attributes of a setting element, in the order AOSP's SettingsState.writeSingleSetting writes
# them (https://android.googlesource.com/platform/frameworks/base/+/0d3ff311e6e80dee7fe88a2a2cfa272ce231c3c6/packages/SettingsProvider/src/com/android/providers/settings/SettingsState.java#929).
# A value goes under its Base64 name instead of the plain one, never both; defaultSysSet and the tag
# are written only with a default value, and preserve_in_restore only as true.
SETTING_ATTRIBUTES = ('id', 'name', 'value', 'valueBase64', 'package', 'defaultValue', 'defaultValueBase64',
                      'defaultSysSet', 'tag', 'tagBase64', 'preserve_in_restore')
# Closing tags left after the last setting element when the file ends before </settings>
# (the repair pass wraps a rootless file in <root>), and a tag cut off by the end of the file.
# A '<' cannot stand inside a well-formed attribute value, so neither can be part of a value.
CLOSING_TAG = re.compile(r'</(?!setting\b)[A-Za-z_][\w.-]*\s*>\s*')
ATTRIBUTE_START = re.compile(r'\s(' + '|'.join(SETTING_ATTRIBUTES) + r')="')
ELEMENT_START = re.compile(r'<setting\s+id="([^"<]*)"\s+name="([^"<]*)"(?=\s+[A-Za-z_][A-Za-z0-9_]*="|\s*/?>)')
EXCLUSIVE = (('value', 'valueBase64'), ('defaultValue', 'defaultValueBase64'), ('tag', 'tagBase64'))


def _settings_one_at_a_time(xml, file_found, artifact_label):
    '''Read a settings file that does not parse whole one setting element at a time.

    One element that does not parse (a value holding unescaped double quotes was seen) stops a
    whole-file parse, and it does not affect the other elements. Returns a settings element
    holding what was read, in file order, or None when the text has no settings element.
    '''
    if '<settings' not in xml or '<setting ' not in xml:
        return None
    text = re.sub(r'<!--.*?-->', '', xml, flags=re.DOTALL).split('</settings>', 1)[0]
    root = ET.Element('settings')
    repaired = blanked = unread = 0
    # Each piece runs to the next setting element: a '<' cannot stand inside a well-formed
    # attribute value, so the piece is the whole element, a '/>' inside a value included.
    for part in re.split(r'(?=<setting\s)', text)[1:]:
        fragment = _without_trailing_tags(part.strip())
        try:
            root.append(ET.fromstring(fragment))
            continue
        except ET.ParseError:
            pass
        element = _repair_quoted_values(fragment)
        if element is not None:
            repaired += 1
            root.append(element)
            continue
        element = _name_only(fragment)
        if element is not None:
            blanked += 1
            root.append(element)
        else:
            unread += 1
    user = os.path.basename(os.path.dirname(file_found))
    logfunc(f'{artifact_label}: {os.path.basename(file_found)} (user {user}) did not parse as a whole. '
            f'Read {len(root)} setting elements one at a time: {repaired} with unescaped double quotes in '
            f'an attribute value, read by AOSP\'s attribute order; {blanked} kept with only their '
            f'id and name (the element could not be cut at the attribute names); {unread} could not be read')
    return root


def _without_trailing_tags(fragment):
    '''A piece without the closing or cut-off tags after its setting element, one at a time from the end.'''
    end = len(fragment)
    while True:
        start = fragment.rfind('<', 0, end)
        # Never the element's own start: a last element cut off by the end of the file stays.
        if start <= 0:
            break
        tail = fragment[start:end]
        # A tag with no '>' was cut off by the end of the file.
        if '>' in tail and not CLOSING_TAG.fullmatch(tail):
            break
        end = start
        while end > 0 and fragment[end - 1].isspace():
            end -= 1
    return fragment[:end]


def _attribute_spans(fragment):
    '''The (name, raw value) of each attribute of a setting element, cut at AOSP's attribute names.

    Each value runs from its opening quote to the quote before the next attribute name. Returns
    None unless every name occurs once, in the writer's order, after a closing quote, and the
    names and the boolean values follow the writer's rules (see SETTING_ATTRIBUTES).
    '''
    starts = list(ATTRIBUTE_START.finditer(fragment))
    names = [match.group(1) for match in starts]
    order = [SETTING_ATTRIBUTES.index(name) for name in names]
    if not starts or not fragment.startswith('<setting') or fragment[len('<setting'):starts[0].start()].strip() \
            or len(set(names)) != len(names) or order != sorted(order):
        return None
    end = re.search(r'"\s*/>$', fragment)
    if end is None:
        return None
    spans = []
    for index, match in enumerate(starts):
        stop = starts[index + 1].start() if index + 1 < len(starts) else end.start() + 1
        if fragment[stop - 1] != '"':
            return None
        spans.append((match.group(1), fragment[match.end():stop - 1]))
    values = dict(spans)
    has_default = 'defaultValue' in values or 'defaultValueBase64' in values
    if any(a in values and b in values for a, b in EXCLUSIVE) \
            or not {'id', 'name', 'package'} <= set(values) \
            or ('defaultSysSet' in values) != has_default \
            or (('tag' in values or 'tagBase64' in values) and not has_default) \
            or values.get('defaultSysSet', 'true') not in ('true', 'false') \
            or values.get('preserve_in_restore', 'true') != 'true':
        return None
    return spans


def _repair_quoted_values(fragment):
    '''Read a setting element whose attribute values hold unescaped double quotes, or None.'''
    spans = _attribute_spans(fragment)
    if spans is None:
        return None
    rebuilt = '<setting ' + ' '.join(f'{name}="{raw.replace(chr(34), "&quot;")}"' for name, raw in spans) + ' />'
    try:
        element = ET.fromstring(rebuilt)
    except ET.ParseError:
        return None
    if list(element.attrib) != [name for name, _raw in spans]:
        return None
    for name, raw in spans:
        if '&' not in raw and element.get(name) != raw:
            return None
    return element


def _name_only(fragment):
    '''A setting element holding only the id and name of a fragment that could not be read.

    The writer puts id and name before any value, so they are the only attributes whose bounds
    are known when the values cannot be told apart.
    '''
    start = ELEMENT_START.match(fragment)
    if start is None:
        return None
    return ET.Element('setting', {'id': start.group(1), 'name': start.group(2)})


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
