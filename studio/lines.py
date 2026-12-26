"""Write `lines` in episode.json from episodes/<name>/lines.json, timing each caption to the recorded clip.

Usage: python studio/lines.py episodes/<name>
lines.json: [{"id", "clip", "who", "shot", "at", "say": [["*caption*", "chunk"], ["next group"]], ...}]. Each inner list is one stretch
of speech between pauses. Without a clip the length is estimated, so the pictures can be checked first.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import SR, load, speech

ep = Path(sys.argv[1])
book = json.loads((ep / "episode.json").read_text(encoding="utf8"))
weight = lambda s: len(re.findall(r"[aeiou]+", s.lower())) + 0.5
out = {}
for l in json.loads((ep / "lines.json").read_text(encoding="utf8")):
    say, wav = l.pop("say"), ep / f"voice/{l['clip']}.wav"
    l["file"] = f"voice/{l.pop('clip')}.wav"
    if wav.exists():
        y = load(wav)
        spans = speech(y)
        # join the shortest gaps until there is one stretch per group
        while len(spans) > len(say):
            i = min(range(len(spans) - 1), key=lambda i: spans[i + 1][0] - spans[i][1])
            spans[i : i + 2] = [(spans[i][0], spans[i + 1][1])]
        if len(spans) < len(say):
            say = [[c for g in say for c in g]]
            spans = [(spans[0][0], spans[-1][1])]
    else:
        spans, t = [], 0.05
        for g in say:
            d = sum(weight(c) for c in g) / 5.6
            spans.append((t, t + d))
            t += d + 0.35
    caps = []
    for g, (a, b) in zip(say, spans):
        total, t = sum(weight(c) for c in g), a
        for c in g:
            caps.append([round(t, 2), c])
            t += (b - a) * weight(c) / total
    caps.append([round(spans[-1][1] + 0.12, 2), None])
    l["text"] = " ".join(c.strip("*+") if c[0] in "*+" and c.count(c[0]) == 2 and c[-1] == c[0] else re.sub(r"[*+]", "", c) for g in say for c in g)
    l["captions"] = caps
    out[l.pop("id")] = l
    print(f"  {l['shot']:5s} {l['file'][6:8]} at {l['at']:4d}  ends about {l['at'] + spans[-1][1] / l.get('speed', 1) * 30:5.0f}  {'recorded' if wav.exists() else 'estimated'}")
book["lines"] = out
(ep / "episode.json").write_text(json.dumps(book, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
