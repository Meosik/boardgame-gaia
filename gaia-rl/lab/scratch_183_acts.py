import gzip, json, sys, glob, os, collections
run = sys.argv[1]
types = collections.Counter(); free = collections.Counter(); byfac = collections.defaultdict(collections.Counter)
blocked = collections.Counter(); hits = collections.defaultdict(collections.Counter)
for g in sorted(glob.glob(os.path.join(run, "pair-*", "game-*"))):
    facs = json.load(open(os.path.join(g, "result.json")))["factions"]
    with gzip.open(os.path.join(g, "decisions.jsonl.gz"), "rt") as f:
        for line in f:
            d = json.loads(line)
            fac = facs[d["seat"]]
            a = (d.get("chosen") or {}).get("action") or {}
            t = a.get("type")
            types[t] += 1
            if t and ("Convert" in t or "Burn" in t or "Free" in t):
                k = t + ":" + json.dumps({k: v for k, v in a.items() if k != "type"}, sort_keys=True)[:60]
                free[(fac, d["round"], k)] += 1
            for r, n in (d.get("blocked_reasons") or {}).items():
                blocked[r[:70]] += n
            for h in d.get("switch_hits") or []:
                hits[h][fac] += 1
print("types", types.most_common(40))
print("free", sorted(free.items(), key=lambda x: (x[0][2], x[0][0], x[0][1])))
print("blocked", blocked.most_common(30))
print("hits by faction", {h: dict(c) for h, c in hits.items()})
