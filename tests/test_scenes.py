"""Scene planning contract and CLI smoke tests using reviewed synthetic events."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from editstyle.catalog import get_style, read_style
from editstyle.scenes import plan_scenes

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'examples' / 'muhan-sangsa-scene-target.json'
STYLE = 'muhan-sangsa-reaction'
PATTERN = 'reply-pause-reaction'


class SceneTests(unittest.TestCase):
    def setUp(self):
        self.style = get_style(STYLE)
        self.target = json.loads(TARGET.read_text(encoding='utf-8'))

    def plan(self):
        return plan_scenes(self.style, self.target, PATTERN, allow_trial=True)

    def reply(self):
        return self.plan()['groups'][0]

    def effects(self):
        return self.reply()['candidates'][1]['effects']['operations']

    def test_proposal_uses_selected_cut_and_target_text(self):
        group = self.reply()
        self.assertEqual(group['selectedShotId'], 'reaction-b')
        self.assertEqual(group['candidates'][0]['status'], 'not-selected')
        scale, caption = self.effects()
        self.assertEqual([key['frame'] for key in scale['keyframes']], [110, 115])
        self.assertEqual((caption['startFrame'], caption['endFrameExclusive']), (114, 147))
        self.assertEqual(caption['text'], '계획표만 홀로 완성')
        self.assertNotIn('exampleText', caption)
        result = self.plan()
        for key in ('shots', 'utterances', 'judgments'):
            self.target[key].reverse()
        self.assertEqual(self.plan(), result)

    def test_candidate_requires_opt_in(self):
        with self.assertRaisesRegex(ValueError, 'trial'):
            plan_scenes(self.style, self.target, PATTERN)

    def test_gap_boundaries_are_inclusive_without_rounding(self):
        self.target['fps'] = '30'
        self.target['shots'][0]['frames'][1] = 97
        self.target['shots'][1]['frames'] = [97, 112]
        self.target['shots'][2]['frames'][0] = 112
        self.assertEqual([c['gapMs'] for c in self.reply()['candidates']], ['100', '600'])
        self.assertEqual(self.reply()['selectedShotId'], 'reaction-b')
        self.target['fps'] = '30000/1001'
        self.assertEqual(self.reply()['selectedShotId'], 'reaction-a')

    def test_unknown_competitor_and_missing_coverage_abstain(self):
        self.target['judgments'].pop(0)
        self.assertEqual(self.reply()['status'], 'unknown')
        self.target['judgments'][0]['reaction'] = 'no'
        self.target['judgments'][0]['strength'] = 'unknown'
        self.target['speechReviewed'] = [[60, 94], [95, 170]]
        self.target['judgments'].insert(0, {'replyId': 'reply', 'shotId': 'reaction-a',
            'reaction': 'yes', 'strength': 'subtle', 'evidenceRefs': ['known']})
        self.assertEqual(self.reply()['candidates'][0]['reason'], 'speech-unreviewed')
        self.target['speechReviewed'] = [[60, 94], [94, 170]]
        self.assertEqual(self.reply()['selectedShotId'], 'reaction-a')
        self.target['shots'].pop(1)
        self.target['judgments'].pop(0)
        self.assertEqual(self.reply()['reason'], 'picture-unreviewed')

    def test_speech_overlap_and_next_utterance_exclude_candidates(self):
        self.target['utterances'].append({'id': 'overlap', 'frames': [92, 96], 'unexpected': 'no'})
        self.assertEqual(self.reply()['candidates'][0]['reason'], 'intervening-speech')
        self.target['utterances'].pop()
        self.target['utterances'][1]['frames'][0] = 109
        self.assertEqual(self.reply()['selectedShotId'], 'reaction-a')

    def test_clipped_candidate_window_abstains(self):
        self.target['selection'][1] = 111
        self.target['speechReviewed'] = [[60, 111]]
        self.target['utterances'].pop()
        self.target['shots'] = self.target['shots'][:3]
        self.target['shots'][2]['frames'][1] = 111
        self.assertEqual(self.reply()['reason'], 'window-clipped')

    def test_lock_and_unsupported_do_not_fall_back(self):
        self.target['shots'][2]['locked'] = True
        result = self.reply()
        self.assertEqual(result['selectedShotId'], 'reaction-b')
        self.assertEqual(result['candidates'][1]['effects']['reason'], 'locked-shot')
        self.assertNotIn('effects', result['candidates'][0])
        self.target['shots'][2]['locked'] = False
        self.target['judgments'][1]['scaleCheck'] = 'unsupported'
        self.target['judgments'][1]['captionCheck'] = 'caption-conflict'
        self.assertEqual([op['status'] for op in self.effects()], ['unsupported', 'skipped'])

    def test_caption_needs_approval_and_sufficient_time(self):
        item = self.target['judgments'][1]
        item.pop('approvedCaption')
        self.assertEqual(self.effects()[1]['reason'], 'caption-approval-required')
        item['approvedCaption'] = '길게' * 16
        self.assertEqual(self.effects()[1]['reason'], 'caption-too-short')
        item.pop('scaleCheck')
        self.assertEqual(self.effects()[0]['status'], 'needs-input')

    def test_frame_end_hold_is_not_elided(self):
        self.target['shots'][2]['frames'][1] = 116
        self.target['shots'][3]['frames'][0] = 116
        self.target['judgments'].append({'replyId': 'reply', 'shotId': 'next-shot', 'reaction': 'no',
                                         'strength': 'unknown', 'evidenceRefs': ['unrelated']})
        self.assertEqual(self.effects()[0]['status'], 'skipped')

    def test_invalid_reference_and_invalid_types(self):
        self.target['judgments'][1]['shotId'] = 'invented'
        with self.assertRaisesRegex(ValueError, 'unknown reply or shot'):
            self.plan()
        self.target['version'] = True
        with self.assertRaisesRegex(ValueError, 'integer'):
            self.plan()

    def test_markdown_validation_and_untagged_example(self):
        markdown = self.style['markdown']
        bad = markdown.replace('"minGapMs": 100', '"minGapMs": 100, "minGapMs": 101')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            read_style(bad)
        self.assertNotIn('scene_recipe', read_style(markdown.replace('```editstyle-scenes', '```json')))
        with self.assertRaisesRegex(ValueError, 'require an Effects recipe'):
            read_style(markdown.replace('```editstyle-effects', '```json'))
        with self.assertRaisesRegex(ValueError, 'evidence'):
            read_style(markdown.replace('"maturity": "candidate"', '"maturity": "corroborated"'))

    def test_cli_produces_same_plan(self):
        result = subprocess.run(
            [sys.executable, '-m', 'editstyle.catalog', 'plan-scenes', STYLE, str(TARGET),
             '--pattern', PATTERN, '--allow-trial'], cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), self.plan())
