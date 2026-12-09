# cinematic

> Source: preset
> Author: Cinematic editing style — slow pacing, desaturated tones, dramatic transitions
> CutAI EDITSTYLE v1

## Rhythm
- **Pacing**: slow (6 cuts/min)
- **Average cut length**: 6.0s (±3.0s)
- **Pacing curve**: slow-fast-slow
- **Silence tolerance**: 2.0s

## Transitions
- **Jump cut**: 50%
- **Fade**: 30%
- **Dissolve**: 15%
- **Wipe**: 5%
- **Transition duration**: 1.0s

## Visual
- **Color temperature**: cool — cinematic, moody feel
- **Saturation**: 0.8
- **Contrast**: 1.2
- **Brightness**: -0.10

## Audio
- **BGM**: yes, 20% volume
- **Speech ratio**: 40%

## Subtitles
- **Enabled**: no
- **Position**: bottom
- **Size**: medium

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": false,
    "cutInternalSilence": false,
    "noiseDb": -38,
    "minSilenceSec": 2.0
  },
  "transitions": {
    "fadeInSec": 0.5,
    "fadeOutSec": 0.5,
    "defaultCut": "dissolve",
    "dissolveSec": 1.0
  },
  "motion": {
    "stillMotion": "auto",
    "kenBurnsScale": [1, 1.06],
    "kenBurnsPanPx": 14
  },
  "visual": {
    "brightness": 0.9,
    "contrast": 1.2,
    "saturate": 0.8
  },
  "audio": {
    "bgmVolume": 0.2
  },
  "captions": {
    "enabled": false,
    "preset": "cinematic-soft",
    "position": "bottom"
  }
}
```
