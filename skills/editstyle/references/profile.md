# Structured profile · version 1

Use a single `editstyle-profile` JSON fence inside a `## Profile` section. It stores explicit, validated numeric and preset parameters without filling missing fields with hidden defaults.

- `version`: integer `1`.
- `parameterOrigin`: `authored-trial-values`, `estimated-from-reference`, or `user-specified`.
- Include one or more optional groups; omit any field you have not observed or chosen:
  - `pacing`: `trimSilence` (boolean), `cutInternalSilence` (boolean), `noiseDb` (`-80` to `-10`), `minSilenceSec` (`0.05` to `10`), `padStartSec` (`0` to `2`), `padEndSec` (`0` to `2`), `internalGapSec` (`0` to `2`), `tailBreathSec` (`0` to `5`), `sceneGapSec` (`0` to `5`).
  - `transitions`: `fadeInSec` (`0` to `10`), `fadeOutSec` (`0` to `10`), `defaultCut` (`hard` | `dissolve`), `dissolveSec` (`0` to `5`).
  - `motion`: `stillMotion` (`none` | `auto` | `zoom-in` | `zoom-out` | `pan-left` | `pan-right`), `kenBurnsScale` (`[start, end]`, each `0.5` to `3.0`), `kenBurnsPanPx` (`0` to `300`).
  - `captions`: `enabled` (boolean), `preset` (`default` | `shorts-bold` | `clean-bottom` | `cinematic-soft` | `bold` | `clean` | `highlight`), `position` (`bottom` | `middle` | `top`), `linePercent` (`5` to `95`), `maxCharsLandscape` (`6` to `80`), `maxCharsPortrait` (`4` to `40`), `fontSizePx` (`16` to `120`), `fontWeight` (`100` to `900`), `color` (`#rgb` or `#rrggbb`), `background` (`none`, hex, or `rgb(...)` / `rgba(...)`).
  - `audio`: `targetLufs` (`-36` to `-6`), `bgmVolume` (`0` to `1`), `duckTo` (`0` to `1`), `fadeInSec` (`0` to `10`), `fadeOutSec` (`0` to `10`).
  - `visual`: `aspectRatio` (`9:16` | `16:9` | `1:1` | `4:5` | `3:4` | `preserve`), `framing` (`fill` | `fit`), `brightness` (`0.2` to `2.5`), `contrast` (`0.2` to `2.5`), `saturate` (`0` to `3.0`), `hueDeg` (`-180` to `180`).
