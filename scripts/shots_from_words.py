#!/usr/bin/env python3
"""Build a starter storyboard/shots.json from a beat-tagged script and word timings.

Inputs
  script.md   narration with beat ids, one paragraph per beat:  [B01] First line of narration...
  words.json  [{"w": "word", "s": 0.00, "e": 0.31}, ...]  (seconds, float)

Output
  shots.json  [{id, beat, start, end, visual, camera, text_on_screen, sfx, style_skill, vo, flags}]

The script aligns script words to timed words (tolerant to punctuation, case,
numbers and small ASR differences), finds each beat's time span, then cuts each
beat into shots at sentence ends, clause ends and long pauses so that every
shot stays inside the length rules of the chosen mode.

Usage
  python3 shots_from_words.py --script script/script.md --words voice/words.json \
      --out storyboard/shots.json --mode explainer --style-skill kurzgesagt-style
"""
import argparse
import json
import re
import sys
from difflib import SequenceMatcher

FOCUS = {"explainer": 5.0, "short": 2.0, "documentary": 5.0}  # max seconds without a focus change

MODES = {
    # min, target, max shot length in seconds
    "explainer": (2.0, 4.0, 6.0),
    "short": (0.8, 1.8, 3.0),
    "documentary": (2.5, 5.0, 8.0),
}

BEAT_RE = re.compile(r"\[(B\d{2,3})\]")


NUMS = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11",
        "twelve": "12", "twenty": "20", "hundred": "100", "thousand": "1000"}


def norm(tok):
    tok = tok.lower().replace("’", "'")
    tok = re.sub(r"[^a-z0-9']+", "", tok)
    tok = tok.strip("'")
    return NUMS.get(tok, tok)


def parse_script(path):
    text = open(path, encoding="utf-8").read()
    # drop markdown headings and HTML comments
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    text = "\n".join(lines)
    parts = BEAT_RE.split(text)
    beats = []
    for i in range(1, len(parts), 2):
        bid, body = parts[i], parts[i + 1]
        # "[B01] Hook" heading style: a short title on the id line, narration on the next lines
        first, _, rest = body.partition("\n")
        if rest.strip() and len(first.split()) <= 6 and not re.search(r"[.!?]", first):
            body = rest
        body = re.sub(r"\[[^\]]*\]", " ", body)  # remove audio tags like [whispers]
        body = " ".join(body.split())
        if not body:
            continue
        toks = []
        for raw in body.split(" "):
            n = norm(raw)
            if n:
                toks.append({"raw": raw, "n": n,
                             "sent_end": bool(re.search(r"[.!?]['\")]*$", raw)),
                             "clause_end": bool(re.search(r"[,;:—-]['\")]*$", raw))})
        beats.append({"id": bid, "text": body, "toks": toks})
    if not beats:
        sys.exit("error: no [Bxx] beat ids found in script")
    return beats


def load_words(path):
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("words", [])
    out = []
    for w in data:
        n = norm(str(w.get("w", w.get("word", ""))))
        if n:
            out.append({"n": n, "s": float(w["s"] if "s" in w else w["start"]),
                        "e": float(w["e"] if "e" in w else w["end"])})
    if not out:
        sys.exit("error: words.json has no words")
    return out


def similar(a, b):
    if a == b:
        return True
    if len(a) > 3 and len(b) > 3 and SequenceMatcher(None, a, b).ratio() >= 0.75:
        return True
    return False


def align(beats, words, lookahead=6):
    """Greedy monotonic alignment. Sets tok['s'], tok['e'] when matched."""
    j = 0
    for b in beats:
        for t in b["toks"]:
            found = None
            for k in range(j, min(j + lookahead, len(words))):
                if similar(t["n"], words[k]["n"]):
                    found = k
                    break
            if found is not None:
                t["s"], t["e"] = words[found]["s"], words[found]["e"]
                j = found + 1
    # interpolate unmatched tokens from neighbours
    flat = [t for b in beats for t in b["toks"]]
    matched = sum(1 for t in flat if "s" in t)
    for i, t in enumerate(flat):
        if "s" in t:
            continue
        prev = next((flat[p] for p in range(i - 1, -1, -1) if "s" in flat[p]), None)
        nxt = next((flat[p] for p in range(i + 1, len(flat)) if "s" in flat[p]), None)
        if prev and nxt:
            t["s"] = t["e"] = (prev["e"] + nxt["s"]) / 2
        elif prev:
            t["s"] = t["e"] = prev["e"]
        elif nxt:
            t["s"] = t["e"] = nxt["s"]
        else:
            t["s"] = t["e"] = 0.0
        t["guessed"] = True
    return matched / max(1, len(flat))


def cut_points(toks, mode, pause_gap=0.35):
    """Split one beat into shots with dynamic programming.

    Cost = boundary weakness (cutting mid-clause is expensive) + length penalty
    (outside min/max is expensive, distance from target is cheap). Shot length
    includes the pause after its last word, because the picture holds until the
    next shot starts.
    """
    mn, tgt, mx = MODES[mode]
    n = len(toks)

    def weakness(i):  # cost of cutting after token i (i < n-1)
        gap = toks[i + 1]["s"] - toks[i]["e"]
        if toks[i]["sent_end"]:
            w = 0.0
        elif toks[i]["clause_end"]:
            w = 1.5
        else:
            w = 6.0
        if gap >= pause_gap:
            w -= 1.0
        return max(0.0, w)

    def seg_len(i, j):
        nxt = toks[j + 1]["s"] if j + 1 < n else toks[j]["e"] + 0.45
        return nxt - toks[i]["s"]

    def seg_cost(i, j):
        d = seg_len(i, j)
        c = 0.4 * abs(d - tgt)
        if d < mn:
            c += 4 + 8 * (mn - d)
        if d > mx:
            c += 4 + 8 * (d - mx)
        return c

    INF = float("inf")
    best = [INF] * (n + 1)
    back = [0] * (n + 1)
    best[0] = 0.0
    for j in range(1, n + 1):
        for i in range(j):
            c = best[i] + seg_cost(i, j - 1) + (weakness(j - 1) if j < n else 0.0)
            if c < best[j]:
                best[j], back[j] = c, i
    ranges, j = [], n
    while j > 0:
        i = back[j]
        ranges.append((i, j - 1))
        j = i
    return ranges[::-1]


def build(beats, mode, style_skill, lead_in=0.0):
    mn, tgt, mx = MODES[mode]
    shots = []
    for b in beats:
        for i0, i1 in cut_points(b["toks"], mode):
            seg = b["toks"][i0:i1 + 1]
            vo = " ".join(t["raw"] for t in seg)
            flags = []
            if any(t.get("guessed") for t in seg):
                flags.append("timing-guessed")
            shots.append({"beat": b["id"], "start": seg[0]["s"], "end": seg[-1]["e"],
                          "vo": vo, "flags": flags})
    # close gaps: each shot runs until the next shot starts (cuts land on word onsets)
    shots.sort(key=lambda s: s["start"])
    if shots:
        shots[0]["start"] = max(0.0, shots[0]["start"] - lead_in)
    for a, b in zip(shots, shots[1:]):
        a["end"] = b["start"]
    if shots:
        shots[-1]["end"] = shots[-1]["end"] + 0.6  # tail hold after last word
    out = []
    for n, s in enumerate(shots, 1):
        dur = s["end"] - s["start"]
        if dur > mx + 0.01:
            s["flags"].append(f"too-long>{mx}s: split visually or add a second shot")
        if dur < mn - 0.01:
            s["flags"].append(f"short<{mn}s: merge or make it a deliberate punch")
        if FOCUS[mode] < dur <= mx + 0.01:
            s["flags"].append(f"needs-inner-build: {dur:.1f}s shot, change focus or framing by {FOCUS[mode]:.1f}s")
        out.append({
            "id": f"S{n:03d}",
            "beat": s["beat"],
            "act": None,
            "start": round(s["start"], 3),
            "end": round(s["end"], 3),
            "visual": "TODO: The viewer sees [object] do [action] in [place], revealing [idea]. Build + hold 0.8-1.2s",
            "camera": "TODO: shot size + move + motivation",
            "text_on_screen": "",
            "sfx": [],
            "style_skill": style_skill,
            "vo": s["vo"],
            "flags": s["flags"],
        })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--script", required=True, help="script.md with [Bxx] beat ids")
    ap.add_argument("--words", required=True, help="words.json word timings")
    ap.add_argument("--out", required=True, help="output shots.json")
    ap.add_argument("--mode", choices=sorted(MODES), default="explainer",
                    help="shot length rules: explainer 2-6 s, short 0.8-3 s, documentary 2.5-8 s")
    ap.add_argument("--style-skill", default="", help="style skill name written into every shot")
    ap.add_argument("--lead-in", type=float, default=0.0, help="seconds of picture before the first word")
    a = ap.parse_args()

    beats = parse_script(a.script)
    words = load_words(a.words)
    ratio = align(beats, words)
    shots = build(beats, a.mode, a.style_skill, a.lead_in)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(shots, f, indent=2, ensure_ascii=False)

    mn, tgt, mx = MODES[a.mode]
    print(f"aligned {ratio*100:.0f}% of script words; {len(beats)} beats -> {len(shots)} shots "
          f"(mode {a.mode}: {mn}-{mx} s)")
    for s in shots:
        d = s["end"] - s["start"]
        fl = ("  ! " + "; ".join(s["flags"])) if s["flags"] else ""
        print(f"{s['id']} {s['beat']} {s['start']:7.2f}-{s['end']:7.2f} ({d:4.1f}s) {s['vo'][:60]}{fl}")
    if ratio < 0.85:
        print("warning: under 85% of words aligned; check that script.md matches the recorded take",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
