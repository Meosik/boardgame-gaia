import gzip, json, sys, glob, os, collections, statistics
run = sys.argv[1]
per_fac = collections.defaultdict(list)
first = collections.defaultdict(list)
secs = []
hits = collections.Counter()
total = 0
for g in sorted(glob.glob(os.path.join(run, "pair-*", "game-*"))):
    res = json.load(open(os.path.join(g, "result.json")))
    facs = res["factions"]
    cnt = collections.Counter(); fr = {}
    with gzip.open(os.path.join(g, "decisions.jsonl.gz"), "rt") as f:
        for line in f:
            d = json.loads(line)
            secs.append(d.get("seconds") or 0)
            for h in d.get("switch_hits") or []:
                hits[str(h)[:60]] += 1
            a = (d.get("chosen") or {}).get("action") or {}
            if a.get("type") == "FormFederation":
                s = d["seat"]; cnt[s] += 1; fr.setdefault(s, d["round"])
    for s, fac in enumerate(facs):
        per_fac[fac].append(cnt[s]); total += cnt[s]
        if s in fr: first[fac].append(fr[s])
    print(os.path.basename(os.path.dirname(g)), res["seed"], res.get("complete"), [f"{facs[s]}:{cnt[s]}" for s in range(4)], res["scores"])
print("total feds", total)
seats = [c for v in per_fac.values() for c in v]
print("seats", len(seats), ">=3:", sum(c >= 3 for c in seats), "dist", sorted(collections.Counter(seats).items()))
for fac, v in sorted(per_fac.items()):
    print(f"{fac:13s} {v} mean {statistics.mean(v):.1f} first {first[fac]}")
secs.sort(); n = len(secs)
print("decisions", n, "median", secs[n//2], "p90", secs[int(n*0.9)], "max", secs[-1])
print("switch hits", hits.most_common(40))
