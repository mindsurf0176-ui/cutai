# Cinematic Calm

> Source: Montic built-in preset — unhurried pacing without jump-cutting speech pauses, gentle fades and soft captions
> Author: Montic
> EDITSTYLE v1

## Rhythm
- **Pacing**: calm — preserve natural pauses without automatic silence jump cuts (`-38 dB`, `0.50s` detection threshold, `0.35s` tail breath)

## Transitions
- **Fade in/out**: `0.35s`
- **Default cut**: soft `0.50s` dissolve when scene transitions are appropriate

## Visual
- **Still motion**: gentle Ken Burns `1.0` → `1.06` (`14px` pan)

## Audio
- **Target loudness**: `-16 LUFS`

## Subtitles
- **Enabled**: yes (`cinematic-soft` style, `line: 90%`, `36px` weight `500`, max `18` portrait / `32` landscape chars per line)

## Rules
- Avoid abrupt silence jump cuts that break reflective mood.
- Keep locked tracks and existing manual edits untouched.

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": false,
    "cutInternalSilence": false,
    "noiseDb": -38,
    "minSilenceSec": 0.5,
    "padStartSec": 0.1,
    "padEndSec": 0.2,
    "internalGapSec": 0.08,
    "tailBreathSec": 0.35,
    "sceneGapSec": 0
  },
  "transitions": {
    "fadeInSec": 0.35,
    "fadeOutSec": 0.35,
    "defaultCut": "dissolve",
    "dissolveSec": 0.5
  },
  "motion": {
    "stillMotion": "auto",
    "kenBurnsScale": [1, 1.06],
    "kenBurnsPanPx": 14
  },
  "audio": {
    "targetLufs": -16
  },
  "captions": {
    "enabled": true,
    "preset": "cinematic-soft",
    "position": "bottom",
    "linePercent": 90,
    "maxCharsLandscape": 32,
    "maxCharsPortrait": 18,
    "fontSizePx": 36,
    "fontWeight": 500,
    "color": "#f5f5f5",
    "background": "rgba(0, 0, 0, 0.45)"
  }
}
```
