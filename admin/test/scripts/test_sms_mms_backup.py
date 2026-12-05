"""The SMS and MMS backup artifacts also match the telephony provider's user_de files folder.
Only path patterns are checked; the paths are made up."""
import fnmatch
import unittest

from scripts.artifacts import smsmmsBackup as module

FOUND = 'extraction/data/user_de/10/com.android.providers.telephony/files/000000_sms_backup'
DECOY = 'extraction/data/data/com.android.providers.telephony/files/000000_sms_backup'


class UserDeFilesPattern(unittest.TestCase):
    def test_user_de_files_matches_and_the_data_files_decoy_does_not(self):
        for key in ('get_sms_from_backup', 'get_mms_from_backup'):
            paths = module.__artifacts_v2__[key]['paths']
            self.assertTrue(any(fnmatch.fnmatch(FOUND, pattern) for pattern in paths))
            self.assertFalse(any(fnmatch.fnmatch(DECOY, pattern) for pattern in paths))


if __name__ == '__main__':
    unittest.main()
