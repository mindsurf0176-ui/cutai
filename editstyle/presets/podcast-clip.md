# Podcast Clip

> Source: custom — inspired by Lex Fridman, Joe Rogan, 숏클립 highlights
> Author: CutAI Community
> CutAI EDITSTYLE v1

## Rhythm
- **Pacing**: slow (4 cuts/min) — let the conversation breathe
- **Average cut length**: 12s (±5s) — long takes for dialogue
- **Pacing curve**: constant — steady, conversational flow
- **Silence tolerance**: 2.0s — pauses are natural in conversation

## Transitions
- **Jump cut**: 95% — clean cuts between speakers/angles
- **Fade**: 5% — only for opening/closing
- **Dissolve**: 0%
- **Wipe**: 0%
- **Transition duration**: 0.1s

## Visual
- **Color temperature**: neutral — clean, studio look
- **Saturation**: 1.0 (natural)
- **Contrast**: 1.0
- **Brightness**: +0.0

## Audio
- **BGM**: no — dialogue is everything
- **Speech ratio**: 95% — pure conversation
- **Fade in/out**: 1s

## Subtitles
- **Enabled**: yes
- **Position**: center — larger, attention-grabbing for clips
- **Size**: large
- **Language**: auto

## Patterns
- **Cold open**: yes — the most provocative/interesting quote first
- **Intro**: speaker names overlay (3s)
- **Segments**: follow the conversation's natural topic shifts

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": false,
    "cutInternalSilence": false,
    "noiseDb": -42,
    "minSilenceSec": 2.0
  },
  "transitions": {
    "fadeInSec": 0.1,
    "fadeOutSec": 0.1,
    "defaultCut": "hard"
  },
  "visual": {
    "brightness": 1.0,
    "contrast": 1.0,
    "saturate": 1.0
  },
  "audio": {
    "fadeInSec": 1.0,
    "fadeOutSec": 1.0
  },
  "captions": {
    "enabled": true,
    "preset": "bold",
    "position": "middle"
  }
}
```
- **Outro**: cut at the punchline or insight peak, no fade

## Rules
- ❌ Don't cut mid-sentence — always cut at natural pauses
- ❌ No BGM — distracts from dialogue
- ❌ No color grading beyond neutral — keep it clean
- ✅ Always include subtitles (accessibility + social media reach)
- ✅ Keep speaker transitions tight (< 0.3s gap)
- ✅ Hook with the strongest quote in the first 3 seconds
