---
name: storyboard-shot-planning
description: >-
  Turns an approved narration script and its word timings into a shot-by-shot storyboard
  (storyboard/shots.json) with one idea per shot, timed cuts on spoken words, shot sizes,
  camera intent, on-screen text and sound cues. Use when the user asks to "storyboard this",
  "make a shot list", "plan the shots", "break the script into scenes", "what should be on
  screen", "visualise this script", "animatic", or needs to time visuals to a voiceover for an
  explainer, YouTube video, documentary or Short/Reel/TikTok. Includes a script that builds a
  starter shots.json from [B01]-tagged script.md plus words.json, shot-length rules (2-6 s
  explainers, 3 s or less for Shorts), the two-second no-text test and a visual metaphor finder
  that maps abstract concepts to concrete images.
---

# Storyboard Shot Planning

Convert a locked script into a timed list of shots that a style skill can animate without guessing. Every shot carries one idea, starts on a spoken word, and passes the two-second no-text test. The output is `storyboard/shots.json`, the contract every render skill reads.

## When to use

- A script is approved and voice timings exist (or a scratch track can make them).
- The user asks for a shot list, storyboard, animatic, beat sheet with visuals, or "what goes on screen".
- An existing edit feels like a slideshow and needs re-cutting into ideas.
- You need to plan both 16:9 and 9:16 versions from one narration.

## When not to use

- The story is not settled yet: use `story-architecture` (outline) or `retention-scriptwriting` (script) first.
- Choosing a look: use `video-explainer` or the style skill itself (`kurzgesagt-style`, `vox-style`, ...). This skill plans content, not palette.
- Detailed camera grammar for a single shot: hand off to `camera-direction-cinematics`.
- Character acting and gait: hand off to `walk-cycle-character-motion`.
- Type-only Shorts where words are the picture: `kinetic-typography-style` plans its own beats from words.json.

## Inputs

Required:
- `script/script.md` with beat ids `[B01]`, `[B02]`... one paragraph per beat.
- `voice/words.json` word timings `[{"w","s","e"}]`. If the final voice is not recorded yet, make a scratch track (edge-tts is fine for timing only, see `voiceover-direction`) and re-run after the real take.
- `brief.md`: aspect(s), target length, style skill, audience.

Optional: `story/outline.md` (visual opportunities), `research/ledger.md` (which claims need a source on screen), approved character bible (`character-design-consistency`).

If something is missing, ask once in a single batch: "Which aspect ratios? Which style skill? Is the voice final or scratch? Any shots you already imagine?"

## Workflow

1. **Generate the skeleton.** Run
   `python3 scripts/shots_from_words.py --script script/script.md --words voice/words.json --out storyboard/shots.json --mode explainer --style-skill <style>`
   (`--mode short` for vertical Shorts, `documentary` for slow essays). It aligns script words to timings, cuts each beat at sentence ends, clause ends and pauses, and flags shots that are too long, too short or have guessed timing. Under 85% alignment means the script and the take differ: fix the script text first.
2. **Name the idea of each shot.** For every shot write one sentence: "The viewer sees X do Y, which shows Z." If you cannot fill Z with a single idea, split the shot. If two shots share the same Z, merge them.
3. **Find the image.** Classify the idea with the metaphor finder (below, full table in `references/visual-metaphor-finder.md`) and pick a concrete visual structure. Prefer physical objects and actions over labelled boxes.
4. **Assign shot size and camera intent.** Wide to establish, medium to explain, close to land the point. Every move needs a motive (see Method). Leave exact easing and lens to `camera-direction-cinematics`.
5. **Budget the text.** At most one primary phrase or number plus one short support line per shot. Numbers that are claims must match `research/ledger.md`.
6. **Spot sound.** One SFX per visual event that the eye must catch (pop, stamp, whoosh, riser). Write the cue as `{"t": seconds, "sfx": name, "gain": 0-1}`; t is absolute timeline time.
7. **Run the checks** (Quality checklist). Fix flags from step 1.
8. **Render the board.** Fill `templates/storyboard-board.md` (one row per shot with a thumbnail sketch description, or frame grabs once samples exist). **Approval gate:** show the board, ask "Does this shot list say the right thing, in the right order, before we animate?" Record the answer in `brief.md` under `## Decisions`. Approval of the script never counts as approval of the board.
9. **Hand off.** Style skills render shots by id; `video-assembly-render` cuts them on the shot times; `sound-design-mix` reads the sfx cues.

## Method

### Shot length rules

| Format | Min | Typical | Max | Notes |
| --- | --- | --- | --- | --- |
| Explainer 16:9 | 2.0 s | 3-5 s | 6 s | Longer only for a deliberate hold on a key image (max 8 s, once per minute). |
| Short / Reel 9:16 | 0.8 s | 1.5-2.5 s | 3 s | First cut by 1.5 s. Visual change at least every 2 s even inside one shot. |
| Documentary / essay | 2.5 s | 4-6 s | 8 s | Slow push-ins carry long shots; still change framing by 10 s. |
| Hook (first 3 s) | 0.6 s | 1-1.5 s | 2 s | Two or three cuts or one strong pattern interrupt. |

A visual change inside a shot (new element builds in, camera move, highlight) resets the viewer's attention clock like a soft cut. Use builds to keep a 6 s shot alive instead of splitting an idea in two. Hook patterns, whole-video rhythm and beat-to-shot ratios: `references/hook-and-pacing-patterns.md`.

### Cut placement

- Cut on the **onset** of the word that introduces the new idea, not on the end of the previous sentence. The script does this by ending each shot where the next starts.
- For emphasis, land the visual hit 2-4 frames (0.07-0.13 s) *before* the stressed word; the eye reads before the ear.
- After a punchline, hold 0.8-1.2 s before the next cut so the idea lands.
- Never cut inside a number or name being spoken.

### One idea per shot

A shot is one sentence of meaning. Test: say what the shot shows in under 12 words without "and". "Ice floats because it is less dense" passes. "Ice floats and lakes freeze from the top" is two shots.

### The two-second no-text test

Mentally (or literally, by hiding the text layer) watch the shot for 2 seconds without any words or narration. The relationship must still read: bigger vs smaller, before vs after, this causes that, here vs there. If all that remains is a labelled rectangle, redesign the shot around a physical metaphor. Text then confirms the picture instead of carrying it.

### Visual metaphor finder (short form)

| Concept type | Visual structure | Example image |
| --- | --- | --- |
| Cause and effect | Chain reaction: object A physically pushes B | Dominoes, gears, water flowing downhill |
| Comparison A vs B | Side-by-side split, same scale, one difference highlighted | Two glasses filled to different levels |
| Change over time | Line that draws itself, or one object ageing in place | A plant growing in time-lapse beside a calendar |
| Scale / magnitude | Familiar object next to the unfamiliar, then camera pull-out | A grain of rice, then a stadium of rice |
| Process / pipeline | Conveyor or path with stations | Parcel moving through sorting stations |
| Hidden mechanism | Cutaway or x-ray reveal | Peeling the wall off a machine |
| Probability / risk | Many small units sorted into bins | 100 dots, 7 turn red |
| Trade-off | Balance scale or seesaw | Weight added to one pan tips the other |
| Bottleneck | Wide flow forced through a narrow gap | Funnel, traffic merging to one lane |
| Feedback loop | Circle of arrows with an object riding it | Snowball rolling and growing |
| Network / connection | Nodes and edges lighting in sequence | City lights joining by roads |
| Myth vs fact | The myth image, then a physical correction | A stamp "MYTH" breaks, real image beneath |

Full table with 30 concept types, anti-patterns and per-style notes: `references/visual-metaphor-finder.md`.

### Shot sizes and motivated camera (planning level)

| Size | Use for | Typical length |
| --- | --- | --- |
| Extreme wide (EWS) | Scale, place, "where are we" | 3-6 s |
| Wide (WS) | Whole system, all actors visible | 3-5 s |
| Medium (MS) | Explanation, one actor + one object | 2-5 s |
| Close-up (CU) | The key detail, the number, the reaction | 1-3 s |
| Insert / extreme close-up | Proof: the label, the crack, the gauge | 0.8-2 s |

Camera intent words for `camera`: `hold` (weight), `push-in` (this matters), `pull-out` (context / scale), `pan` or `track` (journey, follow), `crane-up` (reveal), `orbit` (study an object), `whip` (energy transition). Write as `"MS, slow push-in 100->108%, motive: the number matters"`. Precise easing lives in `camera-direction-cinematics`.

### Continuity rules

- **Screen direction:** progress, time and "forward" move left to right in 16:9 and bottom to top in 9:16. Keep a traveller's direction constant across cuts unless the story turns.
- **Colour meaning:** once a colour means something (red = loss), it keeps that meaning for the whole video.
- **Object identity:** the same object keeps the same shape, colour and screen side across shots (see `character-design-consistency` for characters).
- **Return shots:** reuse an earlier framing to signal "back to the main thread".

### Dual aspect planning

Plan both in the same row. 16:9 favours side-by-side (left/right) comparisons; 9:16 stacks top/bottom and uses close shots. Keep text inside safe areas: 16:9 x 96-1824, y 72-988; 9:16 x 72-1008, y 140-1700. A comparison that needs width in 16:9 may become two quick shots in 9:16.

### shots.json fields

```json
{"id":"S004","beat":"B02","start":12.24,"end":16.58,
 "visual":"Glass of water cooling; molecules pack tighter, then spread at 4 C",
 "camera":"MS, push-in 100->106%, motive: reveal the turn-around point",
 "text_on_screen":"4 °C",
 "sfx":[{"t":14.10,"sfx":"pop","gain":0.7}],
 "style_skill":"kurzgesagt-style",
 "vo":"Below that, it expands again...", "aspect_notes":"9:16: stack glass above graph",
 "flags":[]}
```
Required: `id, beat, start, end, visual, camera, text_on_screen, sfx, style_skill`. Extra keys (`vo`, `flags`, `aspect_notes`, `characters`, `transition`) are allowed and ignored by renderers that do not need them. Template: `templates/shots.template.json`.

## Quality checklist

- [ ] Every beat id in script.md appears in shots.json; shots are contiguous (each `end` equals the next `start`), first starts at 0 or the agreed lead-in.
- [ ] No shot outside the length rules for its format, except listed deliberate holds.
- [ ] Every shot's `visual` names a concrete object or action; no "TODO" left.
- [ ] Each shot passes the one-idea test and the two-second no-text test.
- [ ] Text budget: max 1 primary + 1 support line; every on-screen number traced to the ledger.
- [ ] Every camera move has a written motive.
- [ ] Hook (first 3 s) shows a change or contradiction before the first full sentence ends.
- [ ] Screen direction and colour meanings are consistent across the board.
- [ ] Both aspects planned when the brief asks for both.
- [ ] Board approved and the decision recorded in `brief.md`.

## Common mistakes

- Cutting on sentence ends instead of the new idea's first word (the picture lags the voice).
- One shot per paragraph: 15-second static shots in an explainer.
- Illustrating the words literally ("money" -> dollar sign) instead of the relationship ("money moves from A to B").
- Text that repeats the narration verbatim. Put the number or the key noun on screen, not the sentence.
- Camera moves with no motive, added "to keep it moving".
- Planning only 16:9 and cropping later.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Alignment under 85% | The take differs from script.md. Update script.md to what was actually said, or re-run with the transcript as script. |
| Many `timing-guessed` flags | Numbers or names transcribed differently ("4" vs "four" is handled; "CO2" vs "C O two" is not). Edit words.json spelling to match. |
| Shot too long but it is one idea | Keep it; add an inner build (second element, highlight, camera move) at the midpoint and note it in `visual`. |
| Shot too short | Merge with neighbour unless it is a deliberate punch (hook, reveal, stamp). |
| Voice re-recorded after approval | Re-run the script into a new file, then carry `visual/camera/text/sfx` over by beat id and order; re-check lengths. |
| Board feels repetitive | Check the shot-size column: alternate sizes; never three identical sizes in a row unless it is a deliberate rhythm. |

## Works with

- Receives from: `retention-scriptwriting` (script.md), `voiceover-direction` (voice.wav, words.json), `story-architecture` (outline), `deep-topic-research` / `source-verification` (ledger).
- Hands off to: any style skill (renders shots by id), `camera-direction-cinematics` (exact moves), `walk-cycle-character-motion` (acting/gait shots), `character-design-consistency` (cast references), `kinetic-typography-style` (type shots), `sound-design-mix` (sfx cues), `video-assembly-render` (edit), `video-quality-review` (QA).
- Orchestrated by: `video-explainer`.
