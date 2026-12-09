"""Match reviewed dialogue/shot annotations and propose edits without editor access."""

from __future__ import annotations

import math
import re
import unicodedata
from bisect import bisect_left, bisect_right
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from itertools import accumulate
from math import ceil

from editstyle.effects import (
    _object,
    _require,
    parse_rate,
    plan_effects,
    plan_effects_seconds,
    read_tagged_json,
)

TRISTATE = ('yes', 'no', 'unknown')
STRENGTH = {'strong': 2, 'subtle': 1, 'unknown': 0}
MAX_FRAME = 10**9


def _id(value) -> str:
    _require(isinstance(value, str) and re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', value) is not None,
             'Use an ID of 1–80 letters, digits, hyphens or underscores')
    return value


def _integer(value, low: int, high: int) -> None:
    _require(type(value) is int and low <= value <= high, f'Expected an integer between {low} and {high}')


def _array(value, maximum: int) -> None:
    _require(isinstance(value, list) and len(value) <= maximum, f'Expected an array of up to {maximum} items')


def _span(value, low: int, high: int) -> tuple[int, int]:
    _require(isinstance(value, list) and len(value) == 2, 'Use [start, end) frame ranges')
    _integer(value[0], low, high - 1)
    _integer(value[1], value[0] + 1, high)
    return value[0], value[1]


def read_scene_recipe(sections: list[dict], effect_recipe: dict | None) -> dict | None:
    """Scene v1 adds a selector to an existing portable effect recipe."""
    recipe = read_tagged_json(sections, 'rules', 'editstyle-scenes')
    if recipe is None:
        return None
    _object(recipe, 'version styleId revision patterns')
    _integer(recipe['version'], 1, 1)
    _id(recipe['styleId'])
    _integer(recipe['revision'], 1, 10**6)
    _array(recipe['patterns'], 16)
    _require(bool(recipe['patterns']), 'Provide at least one scene pattern')
    ids = set()
    for pattern in recipe['patterns']:
        _object(pattern, 'id kind maturity timingOrigin evidenceRefs minGapMs maxGapMs')
        name = _id(pattern['id'])
        _require(name not in ids, 'Duplicate scene pattern ID')
        ids.add(name)
        _require(pattern['kind'] == 'reply-pause-reaction', 'Unsupported scene pattern kind')
        _require(pattern['maturity'] in ('candidate', 'corroborated'), 'Unsupported pattern maturity')
        _require(pattern['timingOrigin'] in ('authored', 'estimated', 'user'), 'Unsupported timing origin')
        _integer(pattern['minGapMs'], 0, 5000)
        _integer(pattern['maxGapMs'], pattern['minGapMs'], 5000)
        _array(pattern['evidenceRefs'], 100)
        refs = [_id(ref) for ref in pattern['evidenceRefs']]
        _require(len(set(refs)) == len(refs), 'Duplicate evidence reference')
        if pattern['maturity'] == 'corroborated' or pattern['timingOrigin'] == 'estimated':
            _require(bool(refs), 'Provide evidence references for estimated or corroborated patterns')
    _require(effect_recipe is not None, 'Scene patterns require an Effects recipe')
    kinds = [effect['kind'] for effect in effect_recipe['effects']]
    _require(len(set(kinds)) == len(kinds), 'Scene planning supports at most one effect of each kind')
    return recipe


def _events(values, low: int, high: int, *, shots: bool) -> dict:
    _array(values, 2000)
    result = {}
    for event in values:
        _object(event, 'id frames locked' if shots else 'id frames unexpected')
        name = _id(event['id'])
        _require(name not in result, 'Duplicate event ID')
        _span(event['frames'], low, high)
        if shots:
            _require(type(event['locked']) is bool, 'Set locked to true or false')
        else:
            _require(event['unexpected'] in TRISTATE, 'Use yes, no or unknown for unexpected')
        result[name] = event
    ordered = sorted(result.values(), key=lambda event: (event['frames'], event['id']))
    if shots:
        _require(all(a['frames'][1] <= b['frames'][0] for a, b in zip(ordered, ordered[1:], strict=False)),
                 'Shots must not overlap on the selected picture track')
    return {event['id']: event for event in ordered}


def _validate_target(target: dict, rate_override: Fraction | None = None):
    _object(target, 'version fps selection speechReviewed utterances shots judgments')
    _integer(target['version'], 1, 1)
    rate = rate_override if rate_override is not None else parse_rate(target['fps'])
    low, high = _span(target['selection'], 0, MAX_FRAME)
    utterances = _events(target['utterances'], low, high, shots=False)
    shots = _events(target['shots'], low, high, shots=True)
    _array(target['speechReviewed'], 2000)
    spans: list[tuple[int, int]] = []
    for start, end in sorted(_span(span, low, high) for span in target['speechReviewed']):
        if spans and start <= spans[-1][1]:
            spans[-1] = (spans[-1][0], max(end, spans[-1][1]))
        else:
            spans.append((start, end))
    _array(target['judgments'], 10_000)
    judgments = {}
    for item in target['judgments']:
        _require(isinstance(item, dict), 'Each judgment must be an object')
        optional = {'scaleCheck', 'captionCheck', 'approvedCaption'}
        _object({key: value for key, value in item.items() if key not in optional},
                'replyId shotId reaction strength evidenceRefs')
        pair = (_id(item['replyId']), _id(item['shotId']))
        _require(pair[0] in utterances and pair[1] in shots, 'Judgment references an unknown reply or shot')
        _require(pair not in judgments, 'Duplicate reply/shot judgment')
        _require(item['reaction'] in TRISTATE, 'Use yes, no or unknown for reaction')
        _require(item['strength'] in ('strong', 'subtle', 'unknown'), 'Unsupported reaction strength')
        _require(item['reaction'] == 'yes' or item['strength'] == 'unknown', 'Rate strength only for a confirmed reaction')
        _array(item['evidenceRefs'], 32)
        refs = [_id(ref) for ref in item['evidenceRefs']]
        _require(bool(refs) or item['reaction'] == 'unknown', 'Provide evidence references for an assessed reaction')
        _require(item.get('scaleCheck', 'unknown') in ('clear', 'unknown', 'tight-framing', 'missing-anchor', 'unsafe-crop', 'scale-conflict', 'unsupported'), 'Unsupported scale check')
        _require(item.get('captionCheck', 'unknown') in ('clear', 'unknown', 'no-caption-value', 'no-safe-caption-area', 'caption-conflict', 'unsupported'), 'Unsupported caption check')
        if 'approvedCaption' in item:
            text = item['approvedCaption']
            _require(isinstance(text, str) and 1 <= len(text) <= 120 and bool(text.strip()) and text.isprintable(),
                     'Provide 1–120 printable characters of approved target text')
        judgments[pair] = item
    return rate, utterances, shots, spans, judgments


def _apply_checks(result: dict, item: dict, rate: Fraction, *, is_seconds: bool) -> dict:
    operations = []
    for op in result['operations']:
        kind = op['kind']
        if op['status'] == 'skipped':
            operations.append(op)
            continue
        check = item.get('scaleCheck' if kind == 'scale' else 'captionCheck', 'unknown')
        if check != 'clear':
            status = {'unsupported': 'unsupported', 'unknown': 'needs-input', 'missing-anchor': 'needs-input'}.get(check, 'skipped')
            operations.append({'kind': kind, 'status': status, 'reason': check if check != 'unknown' else 'review-required'})
        elif kind == 'scale':
            operations.append({**op, 'easing': 'linear'})
        elif 'approvedCaption' not in item:
            operations.append({'kind': kind, 'status': 'needs-input', 'reason': 'caption-approval-required'})
        else:
            text = item['approvedCaption']
            # Conservative: NFC code points, excluding spaces. Multi-code-point clusters
            # can count as more than one and therefore get extra reading time.
            count = sum(not char.isspace() for char in unicodedata.normalize('NFC', text))
            available = (
                Fraction(round((op['endSec'] - op['startSec']) * 1000), 1000)
                if is_seconds
                else (op['endFrameExclusive'] - op['startFrame']) / rate
            )
            if available < max(Fraction(4, 5), Fraction(count, 12)):
                operations.append({'kind': kind, 'status': 'skipped', 'reason': 'caption-too-short'})
            else:
                op.pop('exampleText')
                op.pop('requiresProjectText')
                operations.append({**op, 'text': text})
    return {**result, 'operations': operations}


def _proposal(recipe: dict, shot: dict, item: dict, fps: str, rate: Fraction) -> dict:
    return _apply_checks(plan_effects(recipe, *shot['frames'], fps, scene_timing=True), item, rate, is_seconds=False)


def _proposal_seconds(recipe: dict, shot: dict, item: dict, _fps: str, rate: Fraction) -> dict:
    shot_ms = shot['frames']
    return _apply_checks(plan_effects_seconds(recipe, shot_ms[0] / 1000, shot_ms[1] / 1000), item, rate, is_seconds=True)


def _plan_scenes_core(
    style: dict,
    target: dict,
    pattern_id: str,
    *,
    allow_trial: bool = False,
    rate_override: Fraction | None = None,
    proposal_fn=_proposal,
) -> dict:
    recipe = style.get('scene_recipe')
    _require(recipe is not None, 'This style has no structured scene patterns')
    pattern = next((one for one in recipe['patterns'] if one['id'] == pattern_id), None)
    _require(pattern is not None, 'Choose a scene pattern ID from the style')
    _require(pattern['maturity'] != 'candidate' or allow_trial is True, 'Explicitly allow trial use for a candidate pattern')
    rate, utterances, shots, spans, judgments = _validate_target(target, rate_override=rate_override)
    shot_starts = [shot['frames'][0] for shot in shots.values()]
    shot_ids = list(shots)
    picture_spans: list[tuple[int, int]] = []
    for shot in shots.values():
        start, end = shot['frames']
        if picture_spans and picture_spans[-1][1] == start:
            picture_spans[-1] = (picture_spans[-1][0], end)
        else:
            picture_spans.append((start, end))
    picture_starts = [start for start, _ in picture_spans]
    utterance_starts = [event['frames'][0] for event in utterances.values()]
    speech_ends = list(accumulate((event['frames'][1] for event in utterances.values()), max))
    span_starts = [start for start, _ in spans]
    groups = []
    candidate_count = 0
    by_shot: dict[str, list[dict]] = {}
    for reply in utterances.values():
        reply_id = reply['id']
        _, reply_end = reply['frames']
        horizon = reply_end + Fraction(pattern['maxGapMs'], 1000) * rate
        nominal_end = horizon.numerator // horizon.denominator + 1  # last eligible start + 1
        following = bisect_left(utterance_starts, reply_end)
        next_start = utterance_starts[following] if following < len(utterance_starts) else nominal_end
        competing_speech_end = speech_ends[following - 1]
        limit = min(nominal_end, next_start, target['selection'][1])
        coverage = bisect_right(span_starts, reply_end) - 1
        reviewed_end = spans[coverage][1] if coverage >= 0 else reply_end
        candidates = []
        first, stop = bisect_left(shot_starts, reply_end), bisect_left(shot_starts, limit)
        candidate_count += max(0, stop - first)
        _require(candidate_count <= 10_000, 'Too many candidate pairs. Use a smaller selection.')
        for shot_id in shot_ids[first:stop]:
            shot = shots[shot_id]
            start = shot['frames'][0]
            gap_ms = (start - reply_end) * 1000 / rate
            item = judgments.get((reply_id, shot_id), {})
            strength = item.get('strength', 'unknown')
            if reply['unexpected'] == 'no' or item.get('reaction') == 'no':
                status, reason = 'no-match', 'context-not-matched'
            elif gap_ms < pattern['minGapMs']:
                status, reason = 'no-match', 'gap-too-short'
            elif competing_speech_end > reply_end:
                status, reason = 'no-match', 'intervening-speech'
            elif reply['unexpected'] == 'unknown' or item.get('reaction', 'unknown') == 'unknown':
                status, reason = 'unknown', 'context-unreviewed'
            elif start > max(reply_end, reviewed_end):
                status, reason = 'unknown', 'speech-unreviewed'
            else:
                status, reason = 'eligible', 'scene-conditions-met'
            record = {'shotId': shot_id, 'anchorFrame': start, 'gapMs': str(gap_ms), 'strength': strength,
                      'status': status, 'reason': reason, 'evidenceRefs': item.get('evidenceRefs', [])}
            candidates.append(record)
            if status in ('eligible', 'unknown'):
                by_shot.setdefault(shot_id, []).append(record)
        clipped = min(nominal_end, next_start) > target['selection'][1]
        first_eligible = reply_end + ceil(Fraction(pattern['minGapMs'], 1000) * rate)
        picture_index = bisect_right(picture_starts, first_eligible) - 1
        picture_incomplete = first_eligible < limit and (
            picture_index < 0 or picture_spans[picture_index][1] < limit
        )
        groups.append({'replyId': reply_id, 'candidates': candidates,
                       'windowClipped': clipped, 'pictureIncomplete': picture_incomplete})

    # One shot must not receive independent proposals for competing replies.
    for records in by_shot.values():
        if len(records) > 1:
            for record in records:
                record.update(status='unknown', reason='ambiguous-reply')
    for group in groups:
        candidates = group['candidates']
        eligible = [record for record in candidates if record['status'] == 'eligible']
        eligible.sort(key=lambda record: (-STRENGTH[record['strength']], record['anchorFrame'], record['shotId']))
        review_needed = any(record['status'] == 'unknown' for record in candidates)
        unknown_rank = len(eligible) > 1 and any(record['strength'] == 'unknown' for record in eligible)
        cue_possible = utterances[group['replyId']]['unexpected'] != 'no'
        clipped = cue_possible and group['windowClipped']
        incomplete = cue_possible and group['pictureIncomplete']
        if clipped or incomplete or review_needed or unknown_rank:
            reason = ('window-clipped' if clipped else
                      'picture-unreviewed' if incomplete else 'competition-unreviewed')
            group.update(status='unknown', reason=reason)
            for record in eligible:
                record.update(status='unknown', reason=reason)
        elif not eligible:
            group.update(status='no-match', reason='no-eligible-shot')
        else:
            best, *rest = eligible
            group.update(status='match', reason='selected-reaction', selectedShotId=best['shotId'])
            best.update(status='match', reason='selected-reaction')
            for record in rest:
                record.update(status='not-selected', reason='lower-ranked-reaction')
            shot = shots[best['shotId']]
            if shot['locked']:
                best['effects'] = {'status': 'skipped', 'reason': 'locked-shot', 'operations': []}
            else:
                best['effects'] = proposal_fn(style['effect_recipe'], shot, judgments[(group['replyId'], best['shotId'])], target['fps'], rate)
    return {'status': 'proposal', 'style_id': style['id'], 'styleId': recipe['styleId'],
            'revision': recipe['revision'], 'pattern': pattern, 'fps': str(rate),
            'selection': target['selection'], 'groups': groups}


def plan_scenes(style: dict, target: dict, pattern_id: str, *, allow_trial: bool = False) -> dict:
    return _plan_scenes_core(style, target, pattern_id, allow_trial=allow_trial)


def _sec_to_ms(value, low_ms: int, high_ms: int) -> int:
    _require(type(value) in (int, float) and math.isfinite(value), 'Expected a finite timestamp in seconds')
    ms = int((Decimal(str(value)) * 1000).to_integral_value(rounding=ROUND_HALF_UP))
    _integer(ms, low_ms, high_ms)
    return ms


def _span_sec(value, low_ms: int, high_ms: int) -> list[int]:
    _require(isinstance(value, list) and len(value) == 2, 'Use [start, end) second ranges')
    start = _sec_to_ms(value[0], low_ms, high_ms - 1)
    end = _sec_to_ms(value[1], start + 1, high_ms)
    return [start, end]


def plan_scenes_seconds(style: dict, target: dict, pattern_id: str, *, allow_trial: bool = False) -> dict:
    """Select one reaction cut per reply from seconds-based annotations (e.g. Montic)."""
    _object(target, 'version unit selection speechReviewed utterances shots judgments')
    _integer(target['version'], 1, 1)
    _require(target['unit'] == 'seconds', 'Use unit="seconds" for seconds-based scene planning')
    sel_ms = _span_sec(target['selection'], 0, 86_400_000)
    _array(target['speechReviewed'], 2000)
    speech_ms = [_span_sec(span, sel_ms[0], sel_ms[1]) for span in target['speechReviewed']]
    _array(target['utterances'], 2000)
    utterances = []
    for event in target['utterances']:
        _object(event, 'id seconds unexpected')
        utterances.append({
            'id': event['id'],
            'frames': _span_sec(event['seconds'], sel_ms[0], sel_ms[1]),
            'unexpected': event['unexpected'],
        })
    _array(target['shots'], 2000)
    shots = []
    for event in target['shots']:
        _object(event, 'id seconds locked')
        shots.append({
            'id': event['id'],
            'frames': _span_sec(event['seconds'], sel_ms[0], sel_ms[1]),
            'locked': event['locked'],
        })
    ms_target = {
        'version': 1,
        'fps': '1000',
        'selection': sel_ms,
        'speechReviewed': speech_ms,
        'utterances': utterances,
        'shots': shots,
        'judgments': target['judgments'],
    }
    planned = _plan_scenes_core(
        style,
        ms_target,
        pattern_id,
        allow_trial=allow_trial,
        rate_override=Fraction(1000),
        proposal_fn=_proposal_seconds,
    )
    for group in planned['groups']:
        for record in group['candidates']:
            anchor = record.pop('anchorFrame')
            record['anchorSec'] = round(anchor / 1000, 3)
    return {
        'status': planned['status'],
        'style_id': planned['style_id'],
        'styleId': planned['styleId'],
        'revision': planned['revision'],
        'pattern': planned['pattern'],
        'unit': 'seconds',
        'selection': [round(sel_ms[0] / 1000, 3), round(sel_ms[1] / 1000, 3)],
        'groups': planned['groups'],
    }
