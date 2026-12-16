# Example: storyboard for a 23-second explainer intro

## User request

> Script and voice for my "why lakes freeze from the top" video are approved. Storyboard the opening for 16:9 in the kurzgesagt-style look, and tell me what changes for the Shorts cut.

## Inputs found

- `script/script.md`:
  ```
  [B01] Every winter, a lake freezes from the top down. Why not from the bottom up?
  [B02] Water is strange. As it cools, it gets denser, until four degrees Celsius. Below that, it expands again, and the coldest water floats.
  [B03] So ice forms a lid, the fish keep swimming underneath, and spring melts it all away.
  ```
- `voice/words.json` (final take, 23 s).
- Claim check: "water is densest near 4 °C" is in `research/ledger.md` as verified.

## Step 1: skeleton

```
python3 scripts/shots_from_words.py --script script/script.md --words voice/words.json \
  --out storyboard/shots.json --mode explainer --style-skill kurzgesagt-style
aligned 100% of script words; 3 beats -> 6 shots (mode explainer: 2.0-6.0 s)
S001 B01  0.30- 4.01 (3.7s) Every winter, a lake freezes from the top down.
S002 B01  4.01- 6.45 (2.4s) Why not from the bottom up?
S003 B02  6.45-12.24 (5.8s) Water is strange. As it cools, it gets denser, until four degrees Celsius.
S004 B02 12.24-16.58 (4.3s) Below that, it expands again, and the coldest water floats.
S005 B03 16.58-20.37 (3.8s) So ice forms a lid, the fish keep swimming underneath,
S006 B03 20.37-23.02 (2.6s) and spring melts it all away.
```

## Steps 2-6: filled board (16:9)

| Shot | Time | Size / camera (motive) | Picture | Idea | Text | SFX |
| --- | --- | --- | --- | --- | --- | --- |
| S001 | 0.0-4.0 | EWS, slow crane-down 0->-120 px (enter the place) | Snowy lake at dusk; a white skin spreads across the surface from the shore inward | Lakes freeze at the surface | — | wind bed; ice creak at 2.9 |
| S002 | 4.0-6.5 | Cut to side cutaway MS, hold (question needs stillness) | Same lake in cross-section: ice on top, dark water below, a "?" ghost of ice at the bottom that flickers and fails | The bottom does not freeze | "Why not the bottom?" | soft "pop" at 4.1 |
| S003 | 6.5-12.2 | MS, push-in 100->108% (the turning point matters) | A glass of water with packed dots; as a thermometer drops, dots pack tighter; at 4 °C they stop, mark appears | Water gets denser as it cools, until 4 °C | "4 °C" (lands at 10.9) | tick per degree; stamp at 10.9 |
| S004 | 12.2-16.6 | MS hold, inner build at 14.3 | Below 4 °C dots spread out; the coldest layer rises to the top of the glass | Colder than 4 °C means lighter, so it floats | — | rising whoosh 14.3 |
| S005 | 16.6-20.4 | WS, slow pull-out (context: whole lake) | Back to the lake cross-section: ice lid on top, fish swimming in 4 °C water below | Ice insulates the water underneath | — | muffled bubble loop |
| S006 | 20.4-23.0 | WS, time-lapse; light warms from blue #2B4C7E to gold #F2B94B | Lid thins and melts, ripples return | The cycle resets each spring | — | drip, then birdsong |

Two-second no-text test: S003 reads as "dots squeeze together while the thermometer drops"; S004 reads as "cold dots rise". Both pass without text.

## 9:16 (Shorts) notes

Re-run with `--mode short` (11 shots, all <= 3 s). Changes:
- S001 becomes two shots: CU of ice spreading at the shore (0-1.2 s), then EWS lake (1.2-4.0 s).
- S003 splits at "denser," : glass top half, thermometer bottom half, stacked.
- Text stays inside y 140-1700; the "4 °C" label sits at y ~ 620.

## Approval question

"Here is the 6-shot board (storyboard/board.md). Does it say the right thing in the right order before I animate S001-S002 as the sample?"
Decision recorded in `brief.md` under `## Decisions`.
