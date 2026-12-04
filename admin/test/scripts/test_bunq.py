"""bunq reads accessible-users-cache and monetary-account-cache of com.bunq.android.

Every cache is synthetic, written here, so no value comes from an extraction. The cases are the owner's files
under /data/data and /data/user/0 (read once), a second Android user under /data/user/10 (its own rows), two
cache folders of one user (one Source File each), the exact rows of each artifact with the keys no column shows
in Other Keys (as stored), an address, alias or amount object with a member its column does not show (kept in
Other Keys as stored), items that are not a one-key object (counted in the log), an empty IBAN alias before one with a value (the
value taken), a JSON decimal kept to its last digit, and files that are not JSON,
nested too deep or not a JSON list (logged and skipped).
"""
import json
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import bunq as module

PKG = 'com.bunq.android'
USERS = [{'UserPerson': {'id': 7, 'created': '2023-11-14 22:13:20.000000', 'updated': '2023-11-15 08:00:00.000000',
                         'display_name': 'Pat Example', 'first_name': 'Pat', 'last_name': 'Example',
                         'date_of_birth': '1990-01-01', 'nationality': 'NL', 'status': 'ACTIVE',
                         'session_timeout': 604800,
                         'address_main': {'street': 'Examplestraat', 'house_number': '1', 'postal_code': '1000 AA',
                                          'city': 'Amsterdam', 'country': 'NL'},
                         'alias': [{'type': 'EMAIL', 'value': 'pat@example.com'},
                                   {'type': 'PHONE_NUMBER', 'value': '+31000000000'}]}},
         {'not': 'one', 'key': 'item'}, 'not an object']
ACCOUNTS = [{'MonetaryAccountBank': {'id': 70, 'user_id': 7, 'created': '2023-11-14 22:13:21.000000',
                                     'updated': '2023-11-14 22:13:22.000000', 'description': 'Main',
                                     'currency': 'EUR', 'status': 'ACTIVE', 'display_name': 'P. Example',
                                     'savings_goal': None,
                                     'balance': {'value': '10.00', 'currency': 'EUR'},
                                     'daily_limit': {'value': '1000.00', 'currency': 'EUR'},
                                     'alias': [{'type': 'IBAN', 'value': 'NL00BUNQ0000000000'}]}}]


class BunqTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _app(self, prefix, folder='7'):
        files = self.root / prefix / PKG / 'files' / folder
        files.mkdir(parents=True)
        (files / 'accessible-users-cache').write_text(json.dumps(USERS), encoding='utf-8')
        (files / 'monetary-account-cache').write_text(json.dumps(ACCOUNTS), encoding='utf-8')
        return [str(files / 'accessible-users-cache'), str(files / 'monetary-account-cache')]

    def _rel(self, path):
        return pathlib.Path(path).relative_to(self.root).as_posix()

    def _run(self, name, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return getattr(module, name).__wrapped__(context)

    def test_owner_views_read_once_and_a_second_user_adds_its_rows(self):
        paths = self._app('data/data') + self._app('data/user/0') + self._app('data/user/10')
        self.assertEqual(set(module.__artifacts_v2__), {'bunq_users', 'bunq_accounts'})
        for store, name in enumerate(('bunq_users', 'bunq_accounts')):
            headers, rows, source = self._run(name, paths)
            self.assertEqual([row[headers.index('Android User')] for row in rows], ['0', '10'], name)
            self.assertEqual(source.split('\n'), [paths[store], paths[4 + store]], name)
            self.assertEqual([row[-1] for row in rows], [self._rel(paths[store]), self._rel(paths[4 + store])], name)
            self.assertFalse(any(row[-1].startswith(str(self.root)) for row in rows), name)
            self.assertTrue(all(len(row) == len(headers) for row in rows), name)

    def test_two_cache_folders_of_one_user_each_name_their_source(self):
        paths = self._app('data/data') + self._app('data/data', '8')
        _, rows, source = self._run('bunq_accounts', paths)
        self.assertEqual([row[-1] for row in rows], [self._rel(paths[1]), self._rel(paths[3])])
        self.assertEqual(source, '\n'.join([paths[1], paths[3]]))

    def test_the_rows_of_one_store(self):
        paths = self._app('data/data')
        _, rows, _ = self._run('bunq_users', paths)
        self.assertEqual(rows, [('2023-11-14 22:13:20.000000', '2023-11-15 08:00:00.000000', '0', 7, 'UserPerson',
                                 'Pat Example', 'Pat', 'Example', '1990-01-01', 'NL',
                                 'Examplestraat 1 1000 AA Amsterdam NL', '',
                                 'EMAIL: pat@example.com; PHONE_NUMBER: +31000000000', 'ACTIVE',
                                 '{"session_timeout": 604800}', self._rel(paths[0]))])
        _, rows, _ = self._run('bunq_accounts', paths)
        self.assertEqual(rows, [('2023-11-14 22:13:21.000000', '2023-11-14 22:13:22.000000', '0', 70, 7,
                                 'MonetaryAccountBank', 'Main', 'NL00BUNQ0000000000', '10.00 EUR', 'EUR', 'ACTIVE',
                                 'P. Example', '1000.00 EUR', '', 'IBAN: NL00BUNQ0000000000',
                                 '{"savings_goal": null}', self._rel(paths[1]))])

    def test_the_first_iban_with_a_value_and_a_decimal_kept_whole(self):
        cache = self.root / 'data/data' / PKG / 'files/7/monetary-account-cache'
        cache.parent.mkdir(parents=True)
        cache.write_text('[{"MonetaryAccountBank": {"id": 1, "rate": 0.1234567890123456789, "alias": '
                         '[{"type": "IBAN", "value": ""}, {"type": "IBAN", "value": "NL00BUNQ0000000001"}]}}]',
                         encoding='utf-8')
        headers, rows, _ = self._run('bunq_accounts', [str(cache)])
        self.assertEqual(rows[0][headers.index('IBAN')], 'NL00BUNQ0000000001')
        self.assertIn('0.1234567890123456789', rows[0][headers.index('Other Keys (as stored)')])

    def test_other_keys_tell_a_stored_number_from_a_stored_string(self):
        cache = self.root / 'data/data' / PKG / 'files/7/monetary-account-cache'
        cache.parent.mkdir(parents=True)
        cache.write_text('[{"MonetaryAccountBank": {"id": 1, "num": 0.125, "txt": "0.125", "list": [1.50]}}]',
                         encoding='utf-8')
        headers, rows, _ = self._run('bunq_accounts', [str(cache)])
        self.assertEqual(rows[0][headers.index('Other Keys (as stored)')],
                         '{"list": [1.50], "num": 0.125, "txt": "0.125"}')

    def test_a_number_outside_the_decimal_range_skips_only_its_file(self):
        paths = self._app('data/data')
        huge = self.root / 'data/user/10' / PKG / 'files' / '7'
        huge.mkdir(parents=True)
        (huge / 'monetary-account-cache').write_text('[{"MonetaryAccountBank": {"id": 1, "x": 1.0e99999999999999999999}}]',
                                                     encoding='utf-8')
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = self._run('bunq_accounts', [str(huge / 'monetary-account-cache'), paths[1]])
        self.assertEqual([row[headers.index('Android User')] for row in rows], ['0'])
        self.assertIn('InvalidOperation', ' '.join(call.args[0] for call in log.call_args_list))

    def test_a_number_read_as_infinity_skips_its_file(self):
        """A Python release that reads an out-of-range exponent as Infinity instead of failing (simulated here)
        still has the file skipped, the same as on a release that fails."""
        paths = self._app('data/data')
        huge = self.root / 'data/user/10' / PKG / 'files' / '7'
        huge.mkdir(parents=True)
        (huge / 'monetary-account-cache').write_text('[{"MonetaryAccountBank": {"id": 1, "x": 1.0e99999999999999999999}}]',
                                                     encoding='utf-8')
        real = module.Decimal

        class Lenient(real):  # reads an exponent as Infinity instead of failing
            def __new__(cls, value='0', context=None):
                return real.__new__(cls, 'Infinity' if isinstance(value, str) and 'e' in value else value, context)

        with mock.patch.object(module, 'logfunc') as log, mock.patch.object(module, 'Decimal', Lenient):
            headers, rows, _ = self._run('bunq_accounts', [str(huge / 'monetary-account-cache'), paths[1]])
        self.assertEqual([row[headers.index('Android User')] for row in rows], ['0'])
        self.assertIn('InvalidOperation', ' '.join(call.args[0] for call in log.call_args_list))

    def test_a_bad_file_is_logged_and_skipped(self):
        paths = self._app('data/data')
        bad = self.root / 'data/user/10' / PKG / 'files' / '7'
        bad.mkdir(parents=True)
        (bad / 'accessible-users-cache').write_text('{not json', encoding='utf-8')
        (bad / 'monetary-account-cache').write_text('{not json', encoding='utf-8')
        other = self.root / 'data/user/11' / PKG / 'files' / '7'
        other.mkdir(parents=True)
        (other / 'accessible-users-cache').write_text('{"a": 1}', encoding='utf-8')
        (other / 'monetary-account-cache').write_text('{"a": 1}', encoding='utf-8')
        deep = self.root / 'data/user/12' / PKG / 'files' / '7'
        deep.mkdir(parents=True)
        (deep / 'accessible-users-cache').write_text('[' * 200000, encoding='utf-8')
        (deep / 'monetary-account-cache').write_text('[' * 200000, encoding='utf-8')
        paths += [str(bad / 'accessible-users-cache'), str(bad / 'monetary-account-cache'),
                  str(other / 'accessible-users-cache'), str(other / 'monetary-account-cache'),
                  str(deep / 'accessible-users-cache'), str(deep / 'monetary-account-cache')]
        for name in module.__artifacts_v2__:
            with mock.patch.object(module, 'logfunc') as log:
                headers, rows, source = self._run(name, paths)
            self.assertEqual([row[headers.index('Android User')] for row in rows], ['0'], name)
            self.assertEqual(source.split('\n'), [paths[0 if name == 'bunq_users' else 1]], name)
            # the three bad files, and for the users cache the two items of USERS that are not one-key objects
            self.assertEqual(log.call_count, 4 if name == 'bunq_users' else 3, name)
            self.assertTrue(all('not read' in call.args[0] for call in log.call_args_list), name)

    def test_non_json_constants_skip_their_file_and_other_keys_too_deep_to_write_blank_only_that_cell(self):
        paths = self._app('data/data')
        for user, text in (('10', '[{"MonetaryAccountBank": {"id": 1, "x": NaN}}]'),
                           ('11', '[{"MonetaryAccountBank": {"id": 1, "x": -Infinity}}]'),
                           ('12', '[{"MonetaryAccountBank": {"id": 1, "x": ' + '[' * 600 + ']' * 600 + '}}]')):
            folder = self.root / 'data/user' / user / PKG / 'files' / '7'
            folder.mkdir(parents=True)
            (folder / 'monetary-account-cache').write_text(text, encoding='utf-8')
            paths.append(str(folder / 'monetary-account-cache'))
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = self._run('bunq_accounts', paths)
        self.assertEqual(sorted(row[headers.index('Android User')] for row in rows), ['0', '12'])
        deep_row = next(row for row in rows if row[headers.index('Android User')] == '12')
        self.assertEqual(deep_row[headers.index('Other Keys (as stored)')], '')
        self.assertEqual(len([call for call in log.call_args_list if 'not read' in call.args[0]]), 2)
        self.assertIn('Other Keys not written: RecursionError', ' '.join(call.args[0] for call in log.call_args_list))

    def test_a_malformed_item_too_deep_to_write_does_not_discard_the_valid_items(self):
        """An entry that is not a one-key object, nested deeply enough to decode but not to write, is counted and
        skipped; the valid item beside it is still reported."""
        cache = self.root / 'data/data' / PKG / 'files/7/monetary-account-cache'
        cache.parent.mkdir(parents=True)
        cache.write_text('[{"MonetaryAccountBank": {"id": 1}}, ' + '[' * 600 + ']' * 600 + ']', encoding='utf-8')
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = self._run('bunq_accounts', [str(cache)])
        self.assertEqual([row[headers.index('Account ID')] for row in rows], [1])
        self.assertEqual([call.args[0] for call in log.call_args_list],
                         [f'bunq: {self._rel(str(cache))}: 1 of 2 items not read: not a one-key object around an '
                          'object'])

    def test_items_not_read_are_counted_in_the_log(self):
        paths = self._app('data/data')
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, _ = self._run('bunq_users', paths)
        self.assertEqual(len(rows), 1)
        self.assertEqual([call.args[0] for call in log.call_args_list],
                         [f'bunq: {self._rel(paths[0])}: 2 of 3 items not read: not a one-key object around an '
                          'object'])


if __name__ == '__main__':
    unittest.main()
