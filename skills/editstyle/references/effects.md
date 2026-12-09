# Structured effects · version 1

Use a single `editstyle-effects` fence inside an `## Effects` section. It contains
JSON, not commands. The reader returns `effect_recipe` after validation. Plain
Markdown and untagged examples remain readable but are not executable recipes.
See the bundled `muhan-sangsa-reaction` preset for a complete example.

- `version`: integer `1`; `trigger`: `user-selected-reaction-cut`.
- `parameterOrigin`: `authored-trial-values`, `estimated-from-reference`, or
  `user-specified`. This is a label, not proof. Keep evidence in `## Evidence`.
- `effects`: 1–8 entries. `scale` uses `anchor` (`subject-face` or `frame-center`),
  2–16 keyframes with strictly increasing `offsetSec` (starting at 0) and
  `scaleRelativeToBase` (1 = unchanged), plus `holdUntil: end-of-reaction-shot`.
- `text-overlay` uses `offsetSec`, positive `durationSec`,
  `position: lower-center`, and `exampleText`. Use new text from the target edit.

Offsets are seconds from the target selection, not the reference video. Plan
using absolute timeline frames, end exclusive, and the real FPS as a string
(e.g. `30000/1001`). Offsets round to the nearest frame, with ties rounded up.
The planner skips scale keys that collide or fall outside the selection and
clips captions at the end frame. It reports the result as a proposal only.

The plan does not specify OpenFilm's storage format. In OpenFilm, inspect the
chosen shot and map the requested face anchor and relative scale to supported
editor controls. Do not silently substitute a frame-center anchor for a face.
Maintain existing audio and captions unless asked to change them. Confirm the
actual keyframes, subject framing, caption placement, and caption readability
in the resulting copy. Without supported tools or readback, report unapplied
or unverified effects instead of claiming a successful application.
