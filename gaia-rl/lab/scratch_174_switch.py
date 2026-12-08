import gzip, json, collections
R = "/home/sohegi/projects/gaia-lab/gaia-rl/runs/"
def load(p):
    return [json.loads(l) for l in gzip.open(p, "rt")]
a = load(R + "lab-174-switches-current-one-game/pair-000/game-0-A02/decisions.jsonl.gz")
b = load(R + "lab-172-fillshort-one-game/pair-000/game-0-A02/decisions.jsonl.gz")
print("n", len(a), len(b))
print("keys", sorted(a[0].keys()))
hits = collections.Counter()
for d in a:
    sh = d.get("switch_hits")
    if sh:
        for k, v in (sh.items() if isinstance(sh, dict) else [(str(x), 1) for x in sh]):
            hits[(d.get("faction"), d.get("round"), k)] += v if isinstance(v, int) else 1
print("hits", dict(hits))
def mv(d):
    return d.get("action") or d.get("chosen") or d.get("move")
first = None
for i, (x, y) in enumerate(zip(a, b)):
    if mv(x) != mv(y):
        first = i
        break
print("first_diff", first)
print("digest_diff", sum(x.get("digest") != y.get("digest") for x, y in zip(a, b)))
print("chosen_none", sum(x.get("chosen") is None for x in a))
print("raw", [(d["seat"], d["round"], d["step"], d["switch_hits"], str(d["chosen"])[:80]) for d in a if d.get("switch_hits")])
import statistics as st
sa = [d.get("seconds") or 0 for d in a]
sb = [d.get("seconds") or 0 for d in b]
print("sec174 max %.2f med %.2f | sec172 max %.2f med %.2f" % (max(sa), st.median(sa), max(sb), st.median(sb)))
print("pinow chosen", a[[i for i, d in enumerate(a) if d["switch_hits"]][0]]["chosen"])
print("sh_types", collections.Counter(type(d.get("switch_hits")).__name__ for d in a))
if first is not None:
    for d in (a[first], b[first]):
        print({k: d.get(k) for k in ("step", "round", "faction")}, str(mv(d))[:150])
