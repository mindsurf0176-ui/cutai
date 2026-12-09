# Narrated Clean

> Source: Montic built-in preset — clean voiceover and explainer pacing with balanced breathing pauses
> Author: Montic
> EDITSTYLE v1

## Rhythm
- **Pacing**: balanced narration cleanup (`-36 dB`, `0.35s` minimum silence)
- **Padding**: `0.06s` lead-in, `0.12s` lead-out, `0.06s` internal gap, `0.20s` tail breath, `0.05s` scene gap

## Transitions
- **Fade in/out**: `0.20s`
- **Default cut**: hard cut

## Visual
- **Still motion**: Ken Burns `1.0` → `1.08` (`20px` pan)

## Audio
- **Target loudness**: `-14 LUFS`

## Subtitles
- **Enabled**: yes (`clean-bottom` style, `line: 88%`, `40px` weight `600`, max `17` portrait / `28` landscape chars per line)

## Rules
- Preserve short natural breaths (`< 0.35s`) between clauses for clear narration flow.
- Keep locked tracks and manual captions intact.

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": true,
    "cutInternalSilence": true,
    "noiseDb": -36,
    "minSilenceSec": 0.35,
    "padStartSec": 0.06,
    "padEndSec": 0.12,
    "internalGapSec": 0.06,
    "tailBreathSec": 0.2,
    "sceneGapSec": 0.05
  },
  "transitions": {
    "fadeInSec": 0.2,
    "fadeOutSec": 0.2,
    "defaultCut": "hard"
  },
  "motion": {
    "stillMotion": "auto",
    "kenBurnsScale": [1, 1.08],
    "kenBurnsPanPx": 20
  },
  "audio": {
    "targetLufs": -14
  },
  "captions": {
    "enabled": true,
    "preset": "clean-bottom",
    "position": "bottom",
    "linePercent": 88,
    "maxCharsLandscape": 28,
    "maxCharsPortrait": 17,
    "fontSizePx": 40,
    "fontWeight": 600,
    "color": "#f8fafc",
    "background": "rgba(15, 17, 23, 0.72)"
  }
}
```
