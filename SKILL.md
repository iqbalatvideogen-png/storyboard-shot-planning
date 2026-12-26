---
name: storyboard-shot-planning
description: "Turns an approved narration script and its word timings into a shot-by-shot storyboard (storyboard/shots.json) with one idea per shot, timed cuts on spoken words, shot sizes, camera intent, on-screen text and sound cues. Use when the user asks to \"storyboard this\", \"make a shot list\", \"plan the shots\", \"break the script into scenes\", \"what should be on screen\", \"visualise this script\", \"animatic\", or needs to time visuals to a voiceover for an explainer, YouTube video, documentary or Short/Reel/TikTok. Includes a script that builds a starter shots.json from [B01]-tagged script.md plus words.json, shot-length rules (2-6 s explainers, 3 s or less for Shorts), the two-second no-text test and a visual metaphor finder that maps abstract concepts to concrete images."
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
- `voice/words.json` word timings `[{"w","s","e"}]`. If the final voice is not recorded yet, make a guide read (the creator reads the script into a phone, or a first ElevenLabs take), align it with `voiceover-direction/scripts/align_words.py`, and re-run after the final take. For a silent demo with burned-in CC, time the words from `examples/demo/cc.srt` instead (one cue = one shot or less).
- `brief.md`: aspect(s), target length, style skill, audience.

Optional: `story/outline.md` (acts and the one-sentence visual brief per beat; reuse them, do not reinvent), `research/ledger.md` (which claims need a source on screen), approved character bible (`character-design-consistency`).

If something is missing, ask once in a single batch: "Which aspect ratios? Which style skill? Is the voice final or scratch? Any shots you already imagine?"

## Workflow

1. **Generate the skeleton.** Run
   `python3 scripts/shots_from_words.py --script script/script.md --words voice/words.json --out storyboard/shots.json --mode explainer --style-skill <style>`
   (`--mode short` for vertical Shorts, `documentary` for slow essays). It aligns script words to timings, cuts each beat at sentence ends, clause ends and pauses, and flags shots that are too long, too short or have guessed timing. Under 85% alignment means the script and the take differ: fix the script text first.
2. **Write the visual brief of each shot** into `visual`: *"The viewer sees [object] do [action] in [place], revealing [idea]."* Start from the beat's brief in `story/outline.md`. If you cannot fill all four slots, the shot is a text card: redesign it around a physical or spatial metaphor (step 3). If you cannot fill [idea] with a single idea, split the shot. If two shots share the same idea, merge them. Tag each shot with its `act` (1-6) from the outline.
3. **Find the image.** Classify the idea with the metaphor finder (below, full table in `references/visual-metaphor-finder.md`) and pick a concrete visual structure. Prefer physical objects and actions over labelled boxes.
4. **Assign shot size and camera intent.** Wide to establish, medium to explain, close to land the point. Every move needs a motive (see Method). Each act gets its own camera position or move; the first shot of a new act names its transition (`match-cut`, `push-through`, `whip`, `wipe`; `fade` only for time passing). Leave exact easing and lens to `camera-direction-cinematics`.
5. **Budget the text.** Per beat: one main phrase or number plus at most one short support line; a shot never adds more. No decorative eyebrow tags ("01 / MODULE") or chip clutter unless the style depicts a UI, terminal or broadcast feed. Captions (CC) are not on-screen text: they live in their own band (Method, "Caption band"), and no `text_on_screen` or focal object may sit in it. Numbers that are claims must match `research/ledger.md`.
6. **Plan focus changes and builds.** Inside every shot, the focal point or framing changes every 3.5-5 s (Shorts: every 1-2 s). Write the build order in `visual`: container (0-0.3 s), main shape (0.3-1.6 s), highlight on the punch word (1.6-2.4 s, with an SFX hit), then a hold of 0.8-1.2 s. Never show everything at t = 0.
7. **Spot sound.** One SFX per visual event that the eye must catch (pop, stamp, whoosh, riser). Write the cue as `{"t": seconds, "sfx": name, "gain": 0-1}`; t is absolute timeline time.
8. **Run the checks** (Quality checklist). Fix flags from step 1.
9. **Render the board.** Fill `templates/storyboard-board.md` (one row per shot with a thumbnail sketch description, or frame grabs once samples exist). **Approval gate:** show the board, ask "Does this shot list say the right thing, in the right order, before we animate?" Record the answer in `brief.md` under `## Decisions`. Approval of the script never counts as approval of the board.
10. **Hand off.** Style skills render shots by id; `video-assembly-render` cuts them on the shot times; `sound-design-mix` reads the sfx cues.

## Method

### Shot length rules

| Format | Min | Typical | Max | Notes |
| --- | --- | --- | --- | --- |
| Explainer 16:9 | 2.0 s | 3-5 s | 6 s | Longer only for a deliberate hold on a key image (max 8 s, once per minute). |
| Short / Reel 9:16 | 0.8 s | 1.5-2.5 s | 3 s | First cut by 1.5 s. Visual change at least every 2 s even inside one shot. |
| Documentary / essay | 2.5 s | 4-6 s | 8 s | Slow push-ins carry long shots; still change framing by 10 s. |
| Hook (first 3.5 s) | 0.6 s | 1-1.5 s | 2 s | The idea is on screen by 3.5 s: paradox, divergence, myth redaction, scale shock, chokepoint zoom or cold open. Never a title card or "welcome". |

**Focus clock.** Whatever the shot length, the viewer's focal point or the framing changes every 3.5-5 s in 16:9 (every 1-2 s in Shorts). A 6 s shot therefore needs at least one inner build or move at 3.5-5 s.

**Holds.** After the punch word of a beat, hold the finished frame 0.8-1.2 s before the next cut or build. Mark it in `visual` as `hold 1.0s`. Holds count toward the focus clock, not against it.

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

### Caption band (CC)

Burned-in captions live in a reserved band; plan pictures around it.

| Aspect | Caption band (keep clear of focal objects and `text_on_screen`) | Cue rules |
|---|---|---|
| 16:9 | x 96-1824, y 860-988 | max 2 lines, about 42 characters per line, 1-6 s per cue, synced to words |
| 9:16 | x 72-1008, y 1500-1700 (platform UI sits below 1700) | max 2 lines of about 24 characters, 1-6 s per cue |

These match the CC that `video-assembly-render` and `tools/make_demo.py` burn in. If a shot's key object must sit low in frame, move it up or use a CU above the band; never let a caption cover the focal object.

### Dual aspect planning

Plan both in the same row. 16:9 favours side-by-side (left/right) comparisons; 9:16 stacks top/bottom and uses close shots. Keep text inside safe areas: 16:9 x 96-1824, y 72-988; 9:16 x 72-1008, y 140-1700. A comparison that needs width in 16:9 may become two quick shots in 9:16.

### shots.json fields

```json
{"id":"S004","beat":"B02","act":3,"start":12.24,"end":16.58,
 "visual":"The viewer sees molecules in a cooling glass pack tighter, then spread again at 4 C, revealing why ice floats. Build: glass 0-0.3s, molecules 0.3-1.6s, highlight 4 C on 'expands' 1.6-2.4s, hold 1.0s",
 "camera":"MS, push-in 100->106%, motive: reveal the turn-around point",
 "text_on_screen":"4 °C",
 "sfx":[{"t":14.10,"sfx":"pop","gain":0.7}],
 "style_skill":"kurzgesagt-style",
 "vo":"Below that, it expands again...", "aspect_notes":"9:16: stack glass above graph",
 "flags":[]}
```
Required: `id, beat, start, end, visual, camera, text_on_screen, sfx, style_skill`. Extra keys (`act`, `vo`, `flags`, `aspect_notes`, `characters`, `transition`) are allowed and ignored by renderers that do not need them. Template: `templates/shots.template.json`.

## Quality checklist

- [ ] Every beat id in script.md appears in shots.json; shots are contiguous (each `end` equals the next `start`), first starts at 0 or the agreed lead-in.
- [ ] No shot outside the length rules for its format, except listed deliberate holds.
- [ ] Every shot's `visual` is a four-slot visual brief (object, action, place, idea); no "TODO" left.
- [ ] Focal point or framing changes every 3.5-5 s (Shorts 1-2 s); builds follow container, main shape, highlight, hold 0.8-1.2 s; nothing is fully drawn at t = 0.
- [ ] Every shot has an `act`; each act has its own camera position or move, and act changes name a motivated transition.
- [ ] No focal object or `text_on_screen` in the caption band (16:9 y 860-988; 9:16 y 1500-1700).
- [ ] Each shot passes the one-idea test and the two-second no-text test.
- [ ] Text budget: max 1 primary + 1 support line; every on-screen number traced to the ledger.
- [ ] Every camera move has a written motive.
- [ ] Hook shows the idea (change, contradiction or scale) within 3.5 s; no title card.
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
- Putting the key number at the bottom of the frame where the captions will cover it.
- Decorative eyebrow labels ("01 / THE PROBLEM") on every shot. They eat the type budget and say nothing.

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
