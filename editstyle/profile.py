"""Portable structured profile blocks (`editstyle-profile`) for EDITSTYLE.md."""

from __future__ import annotations

import math
import re

from editstyle.effects import _require, read_tagged_json

PROFILE_GROUPS = ("pacing", "transitions", "motion", "captions", "audio", "visual")
HEX_COLOR = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
RGB_COLOR = re.compile(
    r"^rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})"
    r"(?:\s*,\s*(0|1|0?\.\d+|1\.0+))?\s*\)$"
)


def _finite_number(value, minimum: float, maximum: float, field: str) -> None:
    _require(
        type(value) in (int, float) and math.isfinite(value) and minimum <= value <= maximum,
        f"Expected {field} between {minimum} and {maximum}",
    )


def _exact_int(value, minimum: int, maximum: int, field: str) -> None:
    _require(
        type(value) is int and minimum <= value <= maximum,
        f"Expected integer {field} between {minimum} and {maximum}",
    )


def _exact_bool(value, field: str) -> None:
    _require(type(value) is bool, f"Expected boolean for {field}")


def _choice(value, allowed: tuple[str, ...], field: str) -> None:
    _require(
        isinstance(value, str) and value in allowed,
        f"Expected {field} to be one of {', '.join(allowed)}",
    )


def _check_keys(obj, allowed: set[str], group: str) -> None:
    _require(isinstance(obj, dict) and bool(obj), f"{group} must be a non-empty object")
    unknown = set(obj) - allowed
    _require(not unknown, f"Unsupported fields in {group}: {', '.join(sorted(unknown))}")


def _validate_hex_color(value, field: str) -> None:
    _require(isinstance(value, str) and HEX_COLOR.fullmatch(value) is not None, f"Invalid hex color for {field}")


def _validate_background_color(value, field: str) -> None:
    _require(isinstance(value, str), f"Invalid background color for {field}")
    if value == "none" or HEX_COLOR.fullmatch(value) is not None:
        return
    match = RGB_COLOR.fullmatch(value)
    _require(match is not None, f"Invalid background color for {field}")
    r, g, b = (int(match.group(1)), int(match.group(2)), int(match.group(3)))
    _require(0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255, f"RGB channel out of range in {field}")
    alpha = match.group(4)
    if alpha is not None:
        _require(0.0 <= float(alpha) <= 1.0, f"Alpha out of range in {field}")


def _validate_pacing(pacing: dict) -> None:
    _check_keys(
        pacing,
        {
            "trimSilence", "cutInternalSilence", "noiseDb", "minSilenceSec",
            "padStartSec", "padEndSec", "internalGapSec", "tailBreathSec", "sceneGapSec",
        },
        "pacing",
    )
    for key in ("trimSilence", "cutInternalSilence"):
        if key in pacing:
            _exact_bool(pacing[key], f"pacing.{key}")
    bounds = {
        "noiseDb": (-80, -10),
        "minSilenceSec": (0.05, 10),
        "padStartSec": (0, 2),
        "padEndSec": (0, 2),
        "internalGapSec": (0, 2),
        "tailBreathSec": (0, 5),
        "sceneGapSec": (0, 5),
    }
    for key, (lo, hi) in bounds.items():
        if key in pacing:
            _finite_number(pacing[key], lo, hi, f"pacing.{key}")


def _validate_transitions(transitions: dict) -> None:
    _check_keys(transitions, {"fadeInSec", "fadeOutSec", "defaultCut", "dissolveSec"}, "transitions")
    for key in ("fadeInSec", "fadeOutSec"):
        if key in transitions:
            _finite_number(transitions[key], 0, 10, f"transitions.{key}")
    if "defaultCut" in transitions:
        _choice(transitions["defaultCut"], ("hard", "dissolve"), "transitions.defaultCut")
    if "dissolveSec" in transitions:
        _finite_number(transitions["dissolveSec"], 0, 5, "transitions.dissolveSec")


def _validate_motion(motion: dict) -> None:
    _check_keys(motion, {"stillMotion", "kenBurnsScale", "kenBurnsPanPx"}, "motion")
    if "stillMotion" in motion:
        _choice(
            motion["stillMotion"],
            ("none", "auto", "zoom-in", "zoom-out", "pan-left", "pan-right"),
            "motion.stillMotion",
        )
    if "kenBurnsScale" in motion:
        pair = motion["kenBurnsScale"]
        _require(isinstance(pair, list) and len(pair) == 2, "motion.kenBurnsScale must be [start, end]")
        _finite_number(pair[0], 0.5, 3.0, "motion.kenBurnsScale[0]")
        _finite_number(pair[1], 0.5, 3.0, "motion.kenBurnsScale[1]")
    if "kenBurnsPanPx" in motion:
        _finite_number(motion["kenBurnsPanPx"], 0, 300, "motion.kenBurnsPanPx")


def _validate_captions(captions: dict) -> None:
    _check_keys(
        captions,
        {
            "enabled", "preset", "position", "linePercent", "maxCharsLandscape",
            "maxCharsPortrait", "fontSizePx", "fontWeight", "color", "background",
        },
        "captions",
    )
    if "enabled" in captions:
        _exact_bool(captions["enabled"], "captions.enabled")
    if "preset" in captions:
        _choice(
            captions["preset"],
            ("default", "shorts-bold", "clean-bottom", "cinematic-soft", "bold", "clean", "highlight"),
            "captions.preset",
        )
    if "position" in captions:
        _choice(captions["position"], ("bottom", "middle", "top"), "captions.position")
    if "linePercent" in captions:
        _finite_number(captions["linePercent"], 5, 95, "captions.linePercent")
    int_bounds = {
        "maxCharsLandscape": (6, 80),
        "maxCharsPortrait": (4, 40),
        "fontSizePx": (16, 120),
        "fontWeight": (100, 900),
    }
    for key, (lo, hi) in int_bounds.items():
        if key in captions:
            _exact_int(captions[key], lo, hi, f"captions.{key}")
    if "color" in captions:
        _validate_hex_color(captions["color"], "captions.color")
    if "background" in captions:
        _validate_background_color(captions["background"], "captions.background")


def _validate_audio(audio: dict) -> None:
    _check_keys(audio, {"targetLufs", "bgmVolume", "duckTo", "fadeInSec", "fadeOutSec"}, "audio")
    bounds = {
        "targetLufs": (-36, -6),
        "bgmVolume": (0, 1),
        "duckTo": (0, 1),
        "fadeInSec": (0, 10),
        "fadeOutSec": (0, 10),
    }
    for key, (lo, hi) in bounds.items():
        if key in audio:
            _finite_number(audio[key], lo, hi, f"audio.{key}")


def _validate_visual(visual: dict) -> None:
    _check_keys(
        visual,
        {"aspectRatio", "framing", "brightness", "contrast", "saturate", "hueDeg"},
        "visual",
    )
    if "aspectRatio" in visual:
        _choice(visual["aspectRatio"], ("9:16", "16:9", "1:1", "4:5", "3:4", "preserve"), "visual.aspectRatio")
    if "framing" in visual:
        _choice(visual["framing"], ("fill", "fit"), "visual.framing")
    bounds = {
        "brightness": (0.2, 2.5),
        "contrast": (0.2, 2.5),
        "saturate": (0, 3.0),
        "hueDeg": (-180, 180),
    }
    for key, (lo, hi) in bounds.items():
        if key in visual:
            _finite_number(visual[key], lo, hi, f"visual.{key}")


_VALIDATORS = {
    "pacing": _validate_pacing,
    "transitions": _validate_transitions,
    "motion": _validate_motion,
    "captions": _validate_captions,
    "audio": _validate_audio,
    "visual": _validate_visual,
}


def validate_profile(profile: dict) -> dict:
    """Validate an editstyle-profile JSON object without filling missing fields."""
    _require(isinstance(profile, dict), "Profile must be a JSON object")
    allowed = {"version", "parameterOrigin", *PROFILE_GROUPS}
    unknown = set(profile) - allowed
    _require(not unknown, f"Unsupported profile fields: {', '.join(sorted(unknown))}")
    _require("version" in profile and "parameterOrigin" in profile, "Profile requires version and parameterOrigin")
    _exact_int(profile["version"], 1, 1, "version")
    _choice(
        profile["parameterOrigin"],
        ("authored-trial-values", "estimated-from-reference", "user-specified"),
        "parameterOrigin",
    )
    present_groups = [name for name in PROFILE_GROUPS if name in profile]
    _require(bool(present_groups), "Profile must include at least one section (pacing, transitions, motion, captions, audio, or visual)")
    for name in present_groups:
        _VALIDATORS[name](profile[name])
    return profile


def read_profile(sections: list[dict]) -> dict | None:
    """Read and validate the optional `editstyle-profile` fence inside `## Profile`."""
    profile = read_tagged_json(sections, "profile", "editstyle-profile")
    if profile is not None:
        validate_profile(profile)
    return profile
