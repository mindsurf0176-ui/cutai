# Scene patterns · version 1

`plan-scenes` chooses among existing cuts from reviewed timeline annotations. It does not transcribe, inspect footage, move cuts, generate captions, or write editor state. For a manually selected shot, use the unchanged `plan-effects` contract instead.

## Portable style

Use one `editstyle-scenes` JSON fence under `## Rules` alongside a valid [Effects recipe](effects.md) (at most one effect of each kind). Style lookup exposes it as `scene_recipe`. Fields: integer `version: 1`, portable `styleId`, positive integer `revision`, and `patterns`. Each pattern has a unique `id`, `kind: reply-pause-reaction`, `maturity: candidate|corroborated`, `timingOrigin: authored|estimated|user`, `evidenceRefs`, and inclusive integer `minGapMs` / `maxGapMs`. Evidence IDs are provenance labels pointing to the style's review notes, not automatically checked observations. Keep untested patterns `candidate`; explicitly opt into a trial. The built-in pattern is a hypothesis, not measured broadcast timing.

## Reviewed target JSON

- `version: 1`, actual timeline `fps` as a string, and `selection: [start,end)` in absolute frames.
- `speechReviewed`: `[start,end)` ranges where speech was checked. Absence of an annotation outside these ranges does not prove a gap. Include all speech in the selection, even plainly non-matching utterances.
- `utterances`: `{id, frames: [start,end), unexpected: "yes"|"no"|"unknown"}`. Use `no` for a known non-cue, including questions, and `unknown` for unassessed dialogue.
- `shots`: `{id, frames: [start,end), locked: true|false}`. Include all cuts of the selected picture track and use full shot ranges; leave enough room beyond the candidate window. Do not invent a cut or clip its start to the selected range.
- `judgments`: one per assessed `{replyId, shotId, reaction, strength, evidenceRefs}`. `reaction` is `yes|no|unknown`; `strength` is `strong|subtle|unknown`. Judge the reaction to **that** reply and cite grounded annotation IDs. An omitted pair is unknown.
- Each judgment may also carry `scaleCheck` and `captionCheck`. Use `clear` only when the editor/footage has been inspected: supported controls, safe anchor and crop (scale), or readable safe area (caption), and no conflicts with existing edits. Other values: `unknown`, `unsupported`, `tight-framing`, `missing-anchor`, `unsafe-crop`, `scale-conflict` for scale; `unknown`, `unsupported`, `no-caption-value`, `no-safe-caption-area`, `caption-conflict` for captions. Default is `unknown`. Supply `approvedCaption` only for actual approved target text. It is separate from a style's example caption.

The exact time from reply end to shot start must fit the inclusive gap window, with no intervening speech or speech overlapping the end of the reply. The next utterance closes the group. One candidate wins by reaction strength, then earlier shot start, then ID. Incomplete or ambiguous groups abstain. A lock or effect blocker on the winner is not a license to move the effect to the runner-up. Overlay duration in scene mode is rounded independently of its offset; the legacy selected-shot mode is unchanged. The reading-time check is a conservative minimum of 0.8 s and 12 non-space NFC characters per second, not a layout engine.

## Run

```sh
editstyle plan-scenes muhan-sangsa-reaction examples/muhan-sangsa-scene-target.json \
  --pattern reply-pause-reaction --allow-trial
```

The example is synthetic: it selects `reaction-b` and proposes scale keys at 110 and 115 and an overlay at `[114,147)`. With MCP use `editstyle_plan_scenes`: pass `style_id`, `pattern_id`, the target JSON object as `target`, and `allow_trial: true` for this preset. Use `saved` / `--saved` for a personal style. `groups` includes matching and abstention reasons; only the selected shot can contain an effect proposal. This output does not authorize editing: inspect the actual project, obtain approval, and read back results through supported editor tools.
