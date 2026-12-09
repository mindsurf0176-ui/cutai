# vlog-casual

> Source: preset
> Author: Casual vlog editing style — quick cuts, warm colors, subtitles
> CutAI EDITSTYLE v1

## Rhythm
- **Pacing**: fast (12 cuts/min)
- **Average cut length**: 4.0s (±2.0s)
- **Pacing curve**: slow-fast-slow
- **Silence tolerance**: 0.8s

## Transitions
- **Jump cut**: 85%
- **Fade**: 10%
- **Dissolve**: 5%
- **Wipe**: 0%
- **Transition duration**: 0.3s

## Visual
- **Color temperature**: warm — friendly, everyday tone
- **Saturation**: 1.1
- **Contrast**: 1.05
- **Brightness**: +0.05

## Audio
- **BGM**: yes, 12% volume
- **Speech ratio**: 65%

## Subtitles
- **Enabled**: yes
- **Position**: bottom
- **Size**: large

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": true,
    "cutInternalSilence": true,
    "noiseDb": -38,
    "minSilenceSec": 0.8,
    "padStartSec": 0.06,
    "padEndSec": 0.12,
    "internalGapSec": 0.06,
    "tailBreathSec": 0.2
  },
  "transitions": {
    "fadeInSec": 0.3,
    "fadeOutSec": 0.3,
    "defaultCut": "hard"
  },
  "visual": {
    "brightness": 1.05,
    "contrast": 1.05,
    "saturate": 1.1
  },
  "audio": {
    "bgmVolume": 0.12
  },
  "captions": {
    "enabled": true,
    "preset": "clean-bottom",
    "position": "bottom"
  }
}
```
