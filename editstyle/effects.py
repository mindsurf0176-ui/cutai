"""Portable effect recipes and read-only frame planning."""

from __future__ import annotations

import json
import math
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)$")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _object(value, keys: str) -> None:
    _require(isinstance(value, dict) and set(value) == set(keys.split()), f"Expected fields: {keys}")


def _number(value, minimum: float, maximum: float) -> None:
    _require(type(value) in (float, int) and math.isfinite(value) and minimum <= value <= maximum,
             f"Expected a number between {minimum} and {maximum}")


def _pairs(pairs):
    result = dict(pairs)
    _require(len(result) == len(pairs), "Duplicate JSON field")
    return result


def _invalid_constant(value: str):
    raise ValueError(f"Invalid JSON number: {value}")


def load_structured_json(text: str):
    try:
        return json.loads(text, object_pairs_hook=_pairs, parse_constant=_invalid_constant)
    except RecursionError as exc:
        raise ValueError("Structured JSON is nested too deeply") from exc


def _validate(recipe: dict) -> None:
    _object(recipe, "version trigger parameterOrigin effects")
    _require(type(recipe['version']) is int and recipe['version'] == 1, "Unsupported effects version")
    _require(recipe['trigger'] in ('user-selected-reaction-cut', 'selected-clip'), "Unsupported trigger")
    _require(recipe['parameterOrigin'] in ('authored-trial-values', 'estimated-from-reference', 'user-specified'),
             "Unsupported parameter origin")
    effects = recipe['effects']
    _require(isinstance(effects, list) and 1 <= len(effects) <= 8, "Provide 1–8 effects")
    for effect in effects:
        _require(isinstance(effect, dict), "Each effect must be an object")
        if effect.get('kind') == 'scale':
            _object(effect, 'kind anchor keyframes holdUntil')
            _require(effect['anchor'] in ('subject-face', 'frame-center'), "Unsupported scale anchor")
            _require(effect['holdUntil'] in ('end-of-reaction-shot', 'end-of-clip'), "Unsupported keyframe hold")
            frames = effect['keyframes']
            _require(isinstance(frames, list) and 2 <= len(frames) <= 16, "Provide 2–16 keyframes")
            previous = -1
            for frame in frames:
                _object(frame, 'offsetSec scaleRelativeToBase')
                _number(frame['offsetSec'], 0, 30)
                _number(frame['scaleRelativeToBase'], 0.1, 4)
                _require(frame['offsetSec'] > previous, "Keyframe offsets must increase")
                previous = frame['offsetSec']
            _require(frames[0]['offsetSec'] == 0, "First keyframe must begin at the anchor")
        elif effect.get('kind') == 'text-overlay':
            _object(effect, 'kind offsetSec durationSec position exampleText')
            _number(effect['offsetSec'], 0, 30)
            _number(effect['durationSec'], 0.01, 30)
            _require(effect['position'] in ('lower-center', 'center', 'upper-center'), "Unsupported text position")
            text = effect['exampleText']
            _require(isinstance(text, str) and 1 <= len(text.strip()) <= 120 and text.isprintable(),
                     "Example text must be 1–120 printable characters")
        else:
            raise ValueError("Unsupported effect kind")


def read_tagged_json(sections: list[dict], heading: str, tag: str):
    """Read only an explicit tagged fence in the matching section."""
    blocks = []
    for section in sections:
        if section['heading'].casefold() != heading:
            continue
        opening = None
        tagged = False
        for line in section['content'].splitlines():
            match = FENCE.fullmatch(line)
            if opening is None and match:
                opening, info = match.groups()
                tagged = info.strip() == tag
                if tagged:
                    blocks.append([])
            elif opening is not None:
                if (match and not match[2].strip() and match[1][0] == opening[0]
                        and len(match[1]) >= len(opening)):
                    opening = None
                    tagged = False
                elif tagged:
                    blocks[-1].append(line)
        _require(not tagged, f'Close the {tag} fence')
    if not blocks:
        return None
    _require(len(blocks) == 1, f'Use one {tag} block per style')
    parsed = load_structured_json('\n'.join(blocks[0]))
    _require(isinstance(parsed, dict), f'The {tag} block must be a JSON object')
    return parsed


def read_effects(sections: list[dict]) -> dict | None:
    recipe = read_tagged_json(sections, 'effects', 'editstyle-effects')
    if recipe is not None:
        _validate(recipe)
    return recipe


def parse_rate(fps: str) -> Fraction:
    _require(isinstance(fps, str) and bool(re.fullmatch(r'[0-9]{1,8}(?:/[1-9][0-9]{0,7}|\.[0-9]{1,8})?', fps)),
             'Use an FPS such as 30 or 30000/1001')
    rate = Fraction(fps)
    _require(1 <= rate <= 240, 'FPS must be between 1 and 240')
    return rate


def plan_effects(recipe: dict, start_frame: int, end_frame: int, fps: str, *, scene_timing: bool = False) -> dict:
    _validate(recipe)
    _require(type(start_frame) is int and type(end_frame) is int and 0 <= start_frame < end_frame <= 10**9,
             'Choose a non-empty frame range: start inclusive, end exclusive')
    rate = parse_rate(fps)

    def at(seconds: Decimal) -> int:
        frames = Fraction(seconds) * rate
        return start_frame + (2 * frames.numerator + frames.denominator) // (2 * frames.denominator)

    def as_decimal(value) -> Decimal:
        return Decimal(str(value))

    operations = []
    for effect in recipe['effects']:
        if effect['kind'] == 'scale':
            frames = [
                {'frame': at(as_decimal(k['offsetSec'])), 'scaleRelativeToBase': k['scaleRelativeToBase']}
                for k in effect['keyframes']
            ]
            times = [k['frame'] for k in frames]
            if times[-1] >= end_frame - int(scene_timing) or len(times) != len(set(times)):
                operations.append({'kind': 'scale', 'status': 'skipped', 'reason': 'Keyframes do not fit the selected range and frame rate.'})
            else:
                operations.append({'kind': 'scale', 'status': 'proposed', 'anchor': effect['anchor'],
                                   'keyframes': frames, 'holdUntilFrameExclusive': end_frame})
        else:
            offset = as_decimal(effect['offsetSec'])
            duration = as_decimal(effect['durationSec'])
            start = at(offset)
            intended_end = start + at(duration) - start_frame if scene_timing else at(offset + duration)
            end = min(end_frame, intended_end)
            if start >= end:
                operations.append({'kind': 'text-overlay', 'status': 'skipped', 'reason': 'No caption frames fit in the selected range.'})
            else:
                operations.append({'kind': 'text-overlay', 'status': 'proposed', 'startFrame': start,
                                   'endFrameExclusive': end, 'position': effect['position'],
                                   'exampleText': effect['exampleText'], 'requiresProjectText': True,
                                   'clippedToRange': intended_end > end_frame})
    return {'status': 'proposal', 'parameterOrigin': recipe['parameterOrigin'],
            'target': {'startFrame': start_frame, 'endFrameExclusive': end_frame, 'fps': str(rate)},
            'operations': operations}


def _ms_decimal(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)


def plan_effects_seconds(recipe: dict, start_sec: float, end_sec: float) -> dict:
    """Plan effects in seconds (millisecond precision) for FPS-independent timelines like Montic."""
    _validate(recipe)
    _require(
        type(start_sec) in (int, float) and math.isfinite(start_sec)
        and type(end_sec) in (int, float) and math.isfinite(end_sec),
        'Choose finite start and end times in seconds',
    )
    start_d = _ms_decimal(start_sec)
    end_d = _ms_decimal(end_sec)
    _require(
        Decimal('0') <= start_d < end_d <= Decimal('86400'),
        'Choose a non-empty time range in seconds (0 <= start < end <= 86400)',
    )
    clip_len_d = end_d - start_d
    operations = []
    for effect in recipe['effects']:
        if effect['kind'] == 'scale':
            offset_ds = [_ms_decimal(k['offsetSec']) for k in effect['keyframes']]
            frames = [
                {
                    'offsetSec': float(offset_d),
                    'atSec': float(start_d + offset_d),
                    'scaleRelativeToBase': k['scaleRelativeToBase'],
                }
                for k, offset_d in zip(effect['keyframes'], offset_ds, strict=False)
            ]
            if offset_ds[-1] >= clip_len_d or len(offset_ds) != len(set(offset_ds)):
                operations.append({
                    'kind': 'scale',
                    'status': 'skipped',
                    'reason': 'Keyframes do not fit the selected range.',
                })
            else:
                operations.append({
                    'kind': 'scale',
                    'status': 'proposed',
                    'anchor': effect['anchor'],
                    'keyframes': frames,
                    'holdUntilSec': float(end_d),
                    'monticMotion': {
                        'scale': [
                            {'t': k['offsetSec'], 'v': k['scaleRelativeToBase'], 'ease': 'linear'}
                            for k in frames
                        ],
                    },
                })
        else:
            offset_d = _ms_decimal(effect['offsetSec'])
            dur_d = _ms_decimal(effect['durationSec'])
            start_text_d = start_d + offset_d
            intended_end_d = start_text_d + dur_d
            end_text_d = min(end_d, intended_end_d)
            if start_text_d >= end_text_d:
                operations.append({
                    'kind': 'text-overlay',
                    'status': 'skipped',
                    'reason': 'No caption duration fits in the selected range.',
                })
            else:
                operations.append({
                    'kind': 'text-overlay',
                    'status': 'proposed',
                    'startSec': float(start_text_d),
                    'endSec': float(end_text_d),
                    'durationSec': float(end_text_d - start_text_d),
                    'position': effect['position'],
                    'exampleText': effect['exampleText'],
                    'requiresProjectText': True,
                    'clippedToRange': intended_end_d > end_d,
                })
    return {
        'status': 'proposal',
        'unit': 'seconds',
        'parameterOrigin': recipe['parameterOrigin'],
        'target': {'startSec': float(start_d), 'endSec': float(end_d), 'durationSec': float(clip_len_d)},
        'operations': operations,
    }
