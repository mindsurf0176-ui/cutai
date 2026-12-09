"""Reference drafting with generated video and no external assets."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from editstyle.catalog import read_style
from editstyle.reference import reference_draft

ROOT = Path(__file__).resolve().parents[1]


class ReferenceDraftTests(unittest.TestCase):
    @patch('editstyle.reference.scene_candidates', return_value=[0.5, 1.5, 4.5])
    def test_only_candidate_intervals_are_reported(self, _detect):
        draft, count = reference_draft(Path('/private/local/clip.mp4'), '내 스타일')
        self.assertEqual(count, 3)
        self.assertEqual(read_style(draft)['name'], '내 스타일')
        self.assertIn('2.000s (not a target shot length)', draft)
        self.assertNotIn('/private/local', draft)
        self.assertNotIn('clip.mp4', draft)
        self.assertNotIn('Average cut length', draft)

    @patch('editstyle.reference.scene_candidates', return_value=[0.5])
    def test_single_candidate_does_not_produce_interval(self, _detect):
        draft, count = reference_draft(Path('clip.mp4'), 'Reference')
        self.assertEqual(count, 1)
        self.assertNotIn('Median interval', draft)


@unittest.skipUnless(shutil.which('ffmpeg'), 'FFmpeg is needed for generated-video checks')
class ReferenceCLIIntegrationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, '-m', 'editstyle.catalog', *map(str, args)],
            cwd=ROOT, env={**os.environ, 'EDITSTYLE_HOME': str(self.folder / 'library')},
            capture_output=True, check=False,
        )

    def video(self, *colors):
        path = self.folder / 'private source.mp4'
        inputs = []
        for color, duration in colors:
            inputs.extend(['-f', 'lavfi', '-i', f'color={color}:s=96x54:r=25:d={duration}'])
        concat = ['-filter_complex', f'concat=n={len(colors)}:v=1:a=0'] if len(colors) > 1 else []
        subprocess.run(
            ['ffmpeg', '-v', 'error', *inputs, *concat, '-c:v', 'mpeg4', str(path)],
            capture_output=True, check=True,
        )
        return path

    def test_real_video_draft_round_trips_through_library(self):
        video = self.video(('black', 1), ('white', 2), ('black', 1))
        original_hash = hashlib.sha256(video.read_bytes()).digest()
        path = self.folder / 'draft.md'
        result = self.cli('draft', video, '--name', '레퍼런스', '-o', path)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        self.assertEqual(summary['candidate_count'], 2)
        self.assertTrue(summary['review_required'])
        draft = path.read_text()
        self.assertIn('00:01.000, 00:03.000', draft)
        self.assertIn('2.000s (not a target shot length)', draft)
        self.assertNotIn(video.name, draft)
        self.assertEqual(json.loads(self.cli('library', 'list').stdout), [])
        result = self.cli('library', 'add', path, '--id', 'ref-draft')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b'00:03.000', self.cli('library', 'brief', 'ref-draft').stdout)
        self.assertEqual(hashlib.sha256(video.read_bytes()).digest(), original_hash)

    def test_continuous_video_is_not_an_invented_cut_length(self):
        video = self.video(('black', 1))
        path = self.folder / 'draft.md'
        result = self.cli('draft', video, '--name', 'Continuous shot', '-o', path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['candidate_count'], 0)
        self.assertIn('does not establish that the video has no cuts', path.read_text())
        self.assertNotIn('Median interval', path.read_text())

    @patch('editstyle.reference.SCAN_SECONDS', 2)
    def test_late_changes_outside_scan_are_ignored(self):
        video = self.video(('black', 1), ('white', 2), ('black', 1))
        draft, count = reference_draft(video, 'Short scan')
        self.assertEqual(count, 1)
        self.assertIn('00:01.000', draft)
        self.assertNotIn('00:03.000', draft)
        self.assertNotIn('Median interval', draft)

    def test_bad_input_leaves_no_draft_and_existing_files_are_preserved(self):
        video = self.folder / 'invalid.mp4'
        video.write_bytes(b'not a video')
        path = self.folder / 'draft.md'
        result = self.cli('draft', video, '--name', 'Invalid', '-o', path)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'Could not decode', result.stderr)
        self.assertFalse(path.exists())
        path.write_bytes(b'keep me')
        result = self.cli('draft', video, '--name', 'Invalid', '-o', path)
        self.assertIn(b'Output already exists', result.stderr)
        self.assertEqual(path.read_bytes(), b'keep me')
