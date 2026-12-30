import json
from collections import Counter

def short(frame):
    name, loc = frame.rsplit(" (", 1)
    return f"{name} ({loc.rsplit(':', 1)[0]})"

def report(counts, path="profile.json"):
    self_hits, total_hits, samples = Counter(), Counter(), 0
    for (kind, name, state, stack), hits in counts.items():
        if not stack or "<frozen importlib" in stack[-1]:
            continue
        frames = [short(f) for f in stack
                  if "<frozen" not in f and "(profiler.py" not in f]
        if not frames:
            continue
        samples += hits
        top = frames[-1]
        if top.startswith("_poll "):
            top = "(idle: event loop waiting)"
        self_hits[top] += hits
        for f in set(frames):
            total_hits[f] += hits

    rows = [{"function": f, "self_percent": round(100 * h / samples, 1),
             "total_percent": round(100 * total_hits.get(f, h) / samples, 1)}
            for f, h in self_hits.most_common(10)]
    for r in rows:
        print(f"{r['self_percent']:5}% self {r['total_percent']:5}% total  {r['function']}")
    with open(path, "w") as out:
        json.dump(rows, out, indent=2)