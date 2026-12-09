# Shorts Punchy

> Source: Montic built-in preset — punchy 9:16 vertical shorts with aggressive silence jump cuts and bold captions
> Author: Montic
> EDITSTYLE v1

## Rhythm
- **Pacing**: fast — trim leading/trailing and internal silences (`-34 dB`, `0.25s` minimum silence)
- **Padding**: `0.04s` lead-in, `0.08s` lead-out, `0.04s` internal gap, `0.12s` tail breath

## Transitions
- **Jump cut**: default hard cut between speech spans
- **Fade in/out**: `0.12s`

## Visual
- **Aspect ratio**: `9:16` (`fill` framing)
- **Still motion**: Ken Burns `1.0` → `1.12` (`28px` pan)

## Audio
- **Target loudness**: `-14 LUFS`

## Subtitles
- **Enabled**: yes (`shorts-bold` style, `line: 78%`, `48px` weight `800`, max `14` portrait / `20` landscape chars per line)

## Rules
- Keep speech spans tight without clipping consonant beginnings or sentence endings.
- Do not overwrite locked tracks or manually locked subtitle cues.

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": true,
    "cutInternalSilence": true,
    "noiseDb": -34,
    "minSilenceSec": 0.25,
    "padStartSec": 0.04,
    "padEndSec": 0.08,
    "internalGapSec": 0.04,
    "tailBreathSec": 0.12,
    "sceneGapSec": 0
  },
  "transitions": {
    "fadeInSec": 0.12,
    "fadeOutSec": 0.12,
    "defaultCut": "hard"
  },
  "motion": {
    "stillMotion": "auto",
    "kenBurnsScale": [1, 1.12],
    "kenBurnsPanPx": 28
  },
  "visual": {
    "aspectRatio": "9:16",
    "framing": "fill"
  },
  "audio": {
    "targetLufs": -14
  },
  "captions": {
    "enabled": true,
    "preset": "shorts-bold",
    "position": "bottom",
    "linePercent": 78,
    "maxCharsLandscape": 20,
    "maxCharsPortrait": 14,
    "fontSizePx": 48,
    "fontWeight": 800,
    "color": "#ffffff",
    "background": "rgba(12, 12, 18, 0.78)"
  }
}
```
