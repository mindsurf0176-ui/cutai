# Applying styles in Montic (OpenFilm)

Montic timelines (`film.html`) are timed in **seconds** (millisecond precision), not frame indices. Frame rate is chosen only at render time.

## Planning in seconds

- For a selected clip, pass `[startSec, endSec]` to `editstyle_plan_effects_seconds` (or `editstyle plan-effects <id> --start-sec ... --end-sec ...`).
- For reviewed reaction scenes, pass `"unit": "seconds"` with `"seconds": [startSec, endSec]` ranges to `editstyle_plan_scenes_seconds` (or `editstyle plan-scenes`).

## Mapping `EDITSTYLE.md` to `film.html`

- **Protected tracks**: never modify clips or caption tracks on a `locked` track.
- **Non-destructive delivery**: prefer creating a derived timeline under `timelines/<name>/film.html` (or using a saved Studio revision) rather than overwriting the original edit.
- **Cut-draggable keyframes**: write clip motion animations as `@keyframes <clipId>--<prop>` (`scale`, `translate`, `rotate`, `opacity`) in `film.html` `<style>` with `animation: <clipId>--<prop> <dur>s linear both`.
- **Scale anchors**: if an effect requests `anchor: "subject-face"`, inspect the subject coordinates on stage and set `--fx-ax` / `--fx-ay` (px from box center). Do not silently substitute frame center.
- **Fades and BGM ducking**: store clip fades in `overrides` (`{"fade": [inSec, outSec]}` clamped inside the clip length) and BGM levels via `volume` or `overrides` `volume` keys.
- **Color adjustments**: map `visual` multipliers (`brightness`, `contrast`, `saturate`, `hueDeg`) to OpenFilm CSS custom properties (`--fx-brightness`, `--fx-contrast`, `--fx-saturate` as percentages where `1.0` = `100%`, and `--fx-hue` in `deg`) alongside `filter: ...`. Do not invent `.cube` or `.ctf` LUT files.
- **Captions**: update a copy of the WebVTT caption track (`::cue` CSS and `line:` cue setting). Never overwrite manually edited or locked captions, and never ship `exampleText` without user approval.
- **Verification**: inspect rendered output frames and loudness (`openfilm film look` / Studio preview) and report per-rule status (`proposed`, `executed_unverified`, `verified`, `unsupported`, `failed`).
