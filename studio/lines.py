"""Trim the recorded clips and write `lines` in episode.json from episodes/<name>/lines.json, with every caption timed.

Usage: python studio/lines.py episodes/<name>
Put the untouched recordings in voice/raw/. The trimmed clips land in voice/ (long silences cut short, words untouched).
lines.json: [{"id", "clip", "who", "shot", "at", "say": [["*caption*", "chunk"], ["next group"]], ...}]. Each inner list is one stretch
of speech between real pauses. "pause" caps the silence between groups, in seconds (narrator 0.22, others 0.34).
Without a recording the length is estimated, so the pictures can be checked first.
"""
import json, re, sys
from pathlib import Path

import numpy as np, soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import SR, load, speech

INNER = 0.16  # silence allowed inside a group
ep = Path(sys.argv[1])
book = json.loads((ep / "episode.json").read_text(encoding="utf8"))
weight = lambda s: len(re.findall(r"[aeiou]+", s.lower())) + 1.3 * len(re.findall(r"\d", s)) + 0.5  # numbers are long when spoken


def trim(y, spans, groups, pause):
    """Cut long silences. Returns the new clip and the groups' new (start, end)."""
    pad, fade, out, t, new, prev = int(0.05 * SR), int(0.006 * SR), [], 0, [], None
    starts, ends = {a for a, _ in groups}, {b for _, b in groups}
    for a, b in spans:
        if prev is not None:
            gap = min(a - prev, pause if a in starts else INNER)
            hole = max(0, int(gap * SR) - 2 * pad)
            out.append(np.zeros(hole))
            t += hole
        i, j = max(0, int(a * SR) - pad), min(len(y), int(b * SR) + pad)
        if prev is not None:
            i = max(i, int(prev * SR) + min(pad, int((a - prev) * SR / 2)))
        s = y[i:j].copy()
        s[:fade] *= np.linspace(0, 1, fade)
        s[-fade:] *= np.linspace(1, 0, fade)
        if a in starts:
            new.append([(t + int(a * SR) - i) / SR, 0])
        if b in ends:
            new[-1][1] = (t + int(b * SR) - i) / SR
        out.append(s)
        t += len(s)
        prev = b
    return np.concatenate(out), [tuple(g) for g in new]


out = {}
for l in json.loads((ep / "lines.json").read_text(encoding="utf8")):
    say, clip = l.pop("say"), l.pop("clip")
    pause = l.pop("pause", 0.22 if l["who"] == "narr" else 0.34)
    raw = ep / f"voice/raw/{clip}.wav"
    l["file"] = f"voice/{clip}.wav"
    if raw.exists():
        y = load(raw)
        spans = speech(y)
        spans[0] = (max(spans[0][0], 0), spans[0][1])
        groups = list(spans)
        while len(groups) > len(say):  # join across the shortest gaps until there is one stretch per group
            i = min(range(len(groups) - 1), key=lambda i: groups[i + 1][0] - groups[i][1])
            groups[i : i + 2] = [(groups[i][0], groups[i + 1][1])]
        if len(groups) < len(say):
            print(f"  ! {clip}: {len(say)} groups in lines.json but {len(groups)} stretches of speech")
            say = [[c for g in say for c in g]]
            groups = [(groups[0][0], groups[-1][1])]
        y, groups = trim(y, spans, groups, pause)
        sf.write(ep / l["file"], y, SR)
    else:
        groups, t = [], 0.05
        for g in say:
            d = sum(weight(c) for c in g) / 5.6
            groups.append((t, t + d))
            t += d + 0.35
    caps, k = [], l.get("speed", 1)
    for g, (a, b) in zip(say, groups):
        total, t = sum(weight(c) for c in g), a
        for c in g:
            caps.append([round(t, 2), c])
            t += (b - a) * weight(c) / total
    end = groups[-1][1]
    l["text"] = " ".join(re.sub(r"[*+]", "", c) for g in say for c in g)
    print(f"  {l['shot']:5s}{clip} {'recorded' if raw.exists() else 'estimated'}  frames:", " ".join(f"{l['at'] + t / k * 30:.0f}={re.sub('[*+]', '', c).split()[0] if c.strip() else '-'}" for t, c in caps), f"end={l['at'] + end / k * 30:.0f}")
    caps.append([round(end + 0.12, 2), None])
    l["captions"] = [[at, None if w and w.startswith("-") else w] for at, w in caps]  # "-words" are spoken but not shown (already written on screen)
    out[l.pop("id")] = l
book["lines"] = out
(ep / "episode.json").write_text(json.dumps(book, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
