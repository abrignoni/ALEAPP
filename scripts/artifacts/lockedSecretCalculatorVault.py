__artifacts_v2__ = {
    "lkd_locked_vault_preferences": {
        "name": "Locked Secret Calculator Vault - Preferences",
        "description": "Entries of the share_locked_vault.xml preferences file of LOCKED Secret Calculator "
                       "Vault (com.lkd.calculator), with each entry name and each string value decrypted",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Following the published research on this app (theincidentalchewtoy.wordpress.com/2022/02/05/"
                 "decrypting-locked-secret-calculator-vault/ and github.com/4n6chewtoy/"
                 "LockedSecretCalculatorVault), com.lkd.calculator stores its "
                 "preferences the way the HLD vault family does (see hldPrivacySafe): in "
                 "shared_prefs/share_locked_vault.xml every entry name, and every string value, is "
                 "hexadecimal AES-128-CBC ciphertext with PKCS7 padding under the fixed key "
                 "526e7934384e693861506a59436e5549, used as both key and IV. Decryption is "
                 "hldPrivacySafe's own routine, which logs every field it cannot open with HLD's "
                 "wording ('HLD Vault: preference field ...'), also for this app's file; such a field "
                 "keeps its stored form in the (as stored) columns and an empty decrypted value. "
                 "Boolean, integer and long entries store their values unencrypted, so Value repeats "
                 "the stored value for those. A string set entry (<set>) lists its <string> members "
                 "joined with '; ', each opened as a string value; the research does not describe one. When an entry name decrypts to gesture_password and its "
                 "value is a string of digits 0 to 8, Pattern Cells draws those digits as the cells of "
                 "a 3x3 grid numbered row by row from the top left (X marks a cell present in the "
                 "string). The grid shows which cells the value names, not the order in which they are "
                 "joined, and the 0-8 numbering is the published technique's, not verified on a device. "
                 "Names such as number_password and gesture_password are the app's own, read out of the "
                 "file; no claim is made about what entering any value does. Re-implemented from the "
                 "published research and tested on files built to its format; the app version the "
                 "research examined is not stated. No image in sample_data holds com.lkd.calculator "
                 "(checked absence), so it has not been run on a file the app wrote. The app's "
                 ".locked_vault media folder and its locked_vault.db database are not read here. The "
                 "published research places the folder on shared storage, outside the package folder. It "
                 "says the database is encrypted with SQLCipher 3 and holds information on the hidden "
                 "files, browser data and notes. It decrypts media hidden with the app's Full option with "
                 "the same fixed key and IV, does not say how that media is padded, and says files hidden "
                 "with the Light option are renamed, not encrypted.",
        "paths": ('*/com.lkd.calculator/shared_prefs/share_locked_vault.xml',),
        "output_types": "standard",
        "artifact_icon": "key",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
        },
    },
}

import xml.etree.ElementTree as ET

from scripts.artifacts.hldPrivacySafe import _decrypt
from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc


def _pattern_cells(value):
    """A gesture_password digit string (cells 0-8, row by row) drawn as three rows, e.g. 'X.. X.. XXX'."""
    if not value or any(c not in '012345678' for c in value):
        return ''
    pressed = {int(c) for c in value}
    return ' '.join(''.join('X' if r * 3 + c in pressed else '.' for c in range(3)) for r in range(3))


@artifact_processor
def lkd_locked_vault_preferences(context):
    data_headers = ('Android User', 'Preference', 'Value', 'Pattern Cells', 'Preference (as stored)',
                    'Value (as stored)', 'Stored Type')
    data_list, sources = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        try:
            root = ET.parse(file_found).getroot()
        except (OSError, ET.ParseError) as ex:
            logfunc(f'Locked Vault: {relative} not read: {type(ex).__name__}')
            continue
        sources.append(file_found)
        user = android_user(relative)
        for entry in root:
            stored_name = entry.get('name', '')
            name = _decrypt(stored_name) if stored_name else ''
            if entry.tag == 'string':
                stored_value = entry.text or ''
                value = _decrypt(stored_value) if stored_value else ''
            elif entry.tag == 'set':  # a string set: its <string> members, each opened as a string value
                members = [member.text or '' for member in entry]
                stored_value = '; '.join(members)
                value = '; '.join(_decrypt(member) if member else '' for member in members)
            else:
                stored_value = entry.get('value', '')
                value = stored_value
            cells = _pattern_cells(value) if name == 'gesture_password' else ''
            data_list.append((user, name, value, cells, stored_name, stored_value, entry.tag))
    data_list.sort(key=lambda row: (row[0], row[1]))
    return data_headers, data_list, '\n'.join(sources)
