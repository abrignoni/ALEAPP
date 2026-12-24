"""Recent Activity: a task moved to the back is stored with a negative last_time_moved.

AOSP up to Android 11 multiplies the time by -1 when a task goes to the back (updateTaskMovement).
The sign is not part of the time. These tests use constructed task records.
"""
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
sys.path.insert(0, REPO_ROOT)

from scripts.context import Context  # noqa: E402  pylint: disable=wrong-import-position
from scripts.artifacts import recentactivity  # noqa: E402  pylint: disable=wrong-import-position

MOVED_MS = 1767225600123


class RecentTaskMovedTimeTest(unittest.TestCase):

    def test_sign_is_dropped_and_zero_is_blank(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_folder = os.path.join(tmp, 'report', 'data')
            user = os.path.join(data_folder, 'Dump', 'data', 'system_ce', '0')
            os.makedirs(os.path.join(user, 'recent_tasks'))
            files = []
            for task_id, moved in ((1, str(MOVED_MS)), (2, f'-{MOVED_MS}'), (3, '0'), (4, None)):
                path = os.path.join(user, 'recent_tasks', f'{task_id}_task.xml')
                attribute = '' if moved is None else f' last_time_moved="{moved}"'
                with open(path, 'w', encoding='utf-8') as handle:
                    handle.write(f'<task task_id="{task_id}"{attribute} />')
                files.append(path)
            Context.set_data_folder(data_folder)
            self.addCleanup(Context.clear)
            Context.set_files_found(files)
            headers, rows, _source = recentactivity.get_recentactivity.__wrapped__(Context)
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            moved = {row[names.index('Task ID')]: row[names.index('Last Time Moved')] for row in rows}
            stored = {row[names.index('Task ID')]: row[names.index('Task Attributes')] for row in rows}
        self.assertEqual(moved['1'].isoformat(timespec='milliseconds'), '2026-01-01T00:00:00.123+00:00')
        self.assertEqual(moved['2'], moved['1'])
        self.assertEqual((moved['3'], moved['4']), ('', ''))
        self.assertIn(f'-{MOVED_MS}', stored['2'])


if __name__ == '__main__':
    unittest.main()
