"""bunq reads accessible-users-cache and monetary-account-cache of com.bunq.android.

Every cache is synthetic, written here, so no value comes from an extraction. The cases are the owner's files
under /data/data and /data/user/0 (read once), a second Android user under /data/user/10 (its own rows), two
cache folders of one user (one Source File each), the exact rows of each artifact with the keys no column shows
in Other Keys (as stored), an address, alias or amount object with a member its column does not show (kept in
Other Keys as stored), items that are not a one-key object (counted in the log), and files that are not JSON,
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
