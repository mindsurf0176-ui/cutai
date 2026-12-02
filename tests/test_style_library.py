"""Personal style library round trips, including the public CLI."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from editstyle.library import MAX_BYTES, StyleLibrary, make_brief

STYLE = '# 차분한 인터뷰\r\n\r\n> EDITSTYLE v1\r\n\r\n## Rules\r\n- Keep pauses.\r\n\r\n## Custom\r\n```md\r\n예시\r\n```'
ROOT = Path(__file__).resolve().parent.parent


class StyleLibraryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.home = self.folder / 'library'
        self.library = StyleLibrary(self.home)

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, '-m', 'editstyle.catalog', 'library', *map(str, args)],
            cwd=ROOT, env={**os.environ, 'EDITSTYLE_HOME': str(self.home)},
            capture_output=True, check=False,
        )

    def test_create_import_search_reuse_and_share(self):
        self.assertEqual(json.loads(self.cli('list').stdout), [])
        personal = self.folder / 'mine.md'
        created = self.cli('new', '내 스타일', '-o', personal)
        self.assertEqual(created.returncode, 0, created.stderr)
        self.assertIn(b'## Rhythm', personal.read_bytes())
        saved = self.cli('add', personal, '--id', 'mine')
        self.assertEqual(saved.returncode, 0, saved.stderr)
        shared = self.folder / 'received.md'
        shared.write_bytes(STYLE.encode())
        imported = self.cli('add', shared, '--id', 'calm-interview')
        self.assertEqual(imported.returncode, 0, imported.stderr)
        shared.unlink()
        self.assertEqual(json.loads(self.cli('list', '인터뷰 pauses').stdout), [
            {'id': 'calm-interview', 'name': '차분한 인터뷰'},
        ])
        brief = self.folder / 'brief.md'
        result = self.cli('brief', 'calm-interview', '--goal', '3분 인터뷰', '-o', brief)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('3분 인터뷰'.encode(), brief.read_bytes())
        self.assertIn(b'````markdown', brief.read_bytes())
        self.assertIn(STYLE.encode(), brief.read_bytes())
        self.assertEqual(self.cli('export', 'calm-interview').stdout, STYLE.encode())
        exported = self.folder / 'shared.md'
        result = self.cli('export', 'calm-interview', '-o', exported)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(exported.read_bytes(), STYLE.encode())
        recipient = StyleLibrary(self.folder / 'recipient')
        recipient.add('shared', exported.read_bytes().decode())
        self.assertEqual(recipient.get('shared')['markdown'], STYLE)

    def test_collision_and_invalid_replacement_leave_saved_file_unchanged(self):
        self.library.add('test', STYLE)
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.library.add('test', STYLE.replace('Keep pauses.', 'Cut all pauses.'))
        with self.assertRaisesRegex(ValueError, 'Missing blockquote'):
            self.library.add('test', '# Not a style', replace=True)
        self.assertEqual(self.library.get('test')['markdown'], STYLE)
        self.library.add('test', STYLE.replace('Keep pauses.', 'Check pauses.'), replace=True)
        self.assertIn('Check pauses.', self.library.get('test')['markdown'])
        self.assertEqual(list(self.home.iterdir()), [self.home / 'test.md'])

    def test_output_and_id_boundaries(self):
        target = self.folder / 'existing.md'
        target.write_bytes(b'Keep me')
        result = self.cli('new', 'New style', '-o', target)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'Output already exists', result.stderr)
        self.assertEqual(target.read_bytes(), b'Keep me')
        for invalid in ('../escape', 'with/slash', 'CON', 'con', 'a--b', 'x' * 65):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.library.add(invalid, STYLE)
        self.home.mkdir()
        (self.home / 'linked.md').symlink_to(target)
        self.assertEqual(self.library.list(), [])
        with self.assertRaisesRegex(ValueError, 'not a regular file'):
            self.library.get('linked')
        self.assertEqual(target.read_bytes(), b'Keep me')

    def test_rejects_oversize_input_and_empty_goal(self):
        enormous = self.folder / 'enormous.md'
        enormous.write_bytes(b'a' * (MAX_BYTES + 1))
        response = self.cli('add', enormous, '--id', 'test')
        self.assertEqual(response.returncode, 2)
        self.assertIn(b'exceeds 400,000 bytes', response.stderr)
        self.assertFalse(self.home.exists())
        with self.assertRaisesRegex(ValueError, 'Project goal'):
            make_brief(STYLE, ' ')
