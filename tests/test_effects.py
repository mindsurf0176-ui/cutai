import copy
import json
import unittest

from editstyle.catalog import get_style, plan_style_effects, read_style


class EffectPlanTests(unittest.TestCase):
    def setUp(self):
        self.style = get_style('muhan-sangsa-reaction')

    def test_fractional_fps_and_short_clip(self):
        plan = plan_style_effects(self.style, 100, 140, '30000/1001')
        self.assertEqual(plan['status'], 'proposal')
        self.assertEqual(plan['parameterOrigin'], 'authored-trial-values')
        scale, overlay = plan['operations']
        self.assertEqual(scale['keyframes'][-1], {'frame': 105, 'scaleRelativeToBase': 1.12})
        self.assertEqual((overlay['startFrame'], overlay['endFrameExclusive']), (104, 137))
        self.assertTrue(overlay['requiresProjectText'])
        scale, overlay = plan_style_effects(self.style, 100, 105, '30')['operations']
        self.assertEqual(scale['status'], 'skipped')
        self.assertEqual(overlay['endFrameExclusive'], 105)
        self.assertTrue(overlay['clippedToRange'])

    def test_rejects_wrong_types_versions_and_unrecognized_fields(self):
        for changes in ({'version': True}, {'version': 2}, {'effects': []}, {'command': 'anything'}):
            recipe = {**self.style['effect_recipe'], **changes}
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                read_style('# Test\n> EDITSTYLE v1\n## Effects\n```editstyle-effects\n' + json.dumps(recipe) + '\n```')
        duplicate = self.style['markdown'].replace('"version": 1,', '"version": 1, "version": 1,')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            read_style(duplicate)
        invalid = copy.deepcopy(self.style)
        invalid['effect_recipe']['effects'][0]['keyframes'][1]['offsetSec'] = float('nan')
        with self.assertRaises(ValueError):
            plan_style_effects(invalid, 100, 140, '30')

    def test_untagged_and_nested_fences_are_inert(self):
        plain = self.style['markdown'].split('## Rules', 1)[0].replace('```editstyle-effects', '```json')
        self.assertNotIn('effect_recipe', read_style(plain))
        nested = '# Title\n> EDITSTYLE v1\n## Effects\n````md\n```editstyle-effects\ninvalid\n```\n````'
        self.assertNotIn('effect_recipe', read_style(nested))

    def test_invalid_ranges_and_frame_rates(self):
        for start, end, fps in ((1, 1, '30'), (0, 4, '0'), (0, 4, '30/0'), (True, 30, '30')):
            with self.subTest(start=start, end=end, fps=fps), self.assertRaises(ValueError):
                plan_style_effects(self.style, start, end, fps)
