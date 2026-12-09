# Shorts / Reels

> Source: custom — optimized for YouTube Shorts, TikTok, Instagram Reels
> Author: CutAI Community
> CutAI EDITSTYLE v1

## Rhythm
- **Pacing**: fast (18 cuts/min) — maximum retention, zero dead time
- **Average cut length**: 2.5s (±1s) — ultra-short attention spans
- **Pacing curve**: fast-slow — hook hard, then vary to keep interest
- **Silence tolerance**: 0.3s — any silence = viewer swipe

## Transitions
- **Jump cut**: 80% — fast, clean energy
- **Fade**: 0%
- **Dissolve**: 5%
- **Wipe**: 15% — creative wipes for visual punch
- **Transition duration**: 0.15s

## Visual
- **Color temperature**: warm — inviting, scroll-stopping
- **Saturation**: 1.25 (pop off the feed)
- **Contrast**: 1.2
- **Brightness**: +0.08

## Audio
- **BGM**: yes, trending / upbeat, 15% volume — always have a backing track
- **Speech ratio**: 70% — fast narration with music underneath
- **Fade in/out**: 0.5s

## Subtitles
- **Enabled**: yes
- **Position**: center — must be visible on mobile
- **Size**: large — readable on small screens
- **Language**: auto

## Patterns
- **Cold open**: yes — THE hook. First 1s determines if they stay
- **Intro**: none — every second counts, skip intros entirely
- **Segments**: one clear topic, no tangents
- **Outro**: CTA in last 2s or loop-friendly ending

## Rules
- ❌ NEVER exceed 60s total duration
- ❌ No scene longer than 5s — keep it moving
- ❌ No slow fades or dissolves — too slow for shorts
- ❌ No intro/brand animation — wastes precious seconds
- ✅ Hook in first 1 second (text overlay or dramatic statement)
- ✅ Subtitles are MANDATORY (80% of shorts are watched muted)
- ✅ End with a loop point or strong CTA
- ✅ Keep aspect ratio 9:16 aware (center-frame important content)

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": true,
    "cutInternalSilence": true,
    "noiseDb": -34,
    "minSilenceSec": 0.3,
    "padStartSec": 0.04,
    "padEndSec": 0.08,
    "internalGapSec": 0.04,
    "tailBreathSec": 0.12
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
    "framing": "fill",
    "brightness": 1.08,
    "contrast": 1.2,
    "saturate": 1.25
  },
  "audio": {
    "bgmVolume": 0.15,
    "fadeInSec": 0.5,
    "fadeOutSec": 0.5
  },
  "captions": {
    "enabled": true,
    "preset": "shorts-bold",
    "position": "middle",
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
