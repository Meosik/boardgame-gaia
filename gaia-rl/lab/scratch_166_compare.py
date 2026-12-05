"""166 vs 165: same scene, same arm. 165 has no seat_moves, so compare the scene round's
moves (moves_of_the_round), the moves before the first federation (queue_turns) and the
first-federation decision; plus charges to R4, federations, over-60 s."""
import json

R = "/home/sohegi/projects/gaia-lab/gaia-rl/runs/"
a = json.load(open(R + "lab-165-fedwide-search-picks/metrics.json"))
b = json.load(open(R + "lab-166-fedroundkeep-search-picks/metrics.json"))


def key(r):
    return (r["game"], r["row"], r["arm"])


A = {key(r): r for r in a["rows"]}
cnt = {"narrow": [0, 0, 0], "wide": [0, 0, 0]}
d4 = {"narrow": [], "wide": []}
for r in b["rows"]:
    o = A[key(r)]
    ffn = r.get("first_federation") or {}
    ffo = o.get("first_federation") or {}
    qn = [t["move"] for t in r["queue_turns"]]
    qo = [t["move"] for t in o["queue_turns"]]
    i = next((j for j, (x, y) in enumerate(zip(qn, qo)) if x != y), None)
    if i is None and len(qn) != len(qo):
        i = min(len(qn), len(qo))
    rs = r["moves_of_the_round"] == o["moves_of_the_round"]
    same_ff = (ffn.get("decision"), ffn.get("round")) == (ffo.get("decision"), ffo.get("round"))
    c = cnt[r["arm"]]
    c[0] += i is not None
    c[1] += not rs
    c[2] += not same_ff
    d4[r["arm"]].append(r["charges_to_r4"] - o["charges_to_r4"])
    first = "same" if i is None else f"diff@turn{i + 1}: {qn[i:i + 2]} vs {qo[i:i + 2]}"
    print(r["game"], r["row"], r["arm"], r["faction"],
          f"ff R{ffo.get('round')}d{ffo.get('decision')}->R{ffn.get('round')}d{ffn.get('decision')}",
          f"ch4 {o['charges_to_r4']}->{r['charges_to_r4']}",
          f"fed {o['federations']}->{r['federations']}", f"o60 {o['over_60s']}->{r['over_60s']}",
          f"rescan166 {sum(1 for t in r['queue_turns'] if t['rescan'])}", first)
print("pre-fed differs / round differs / first-fed differs:", cnt)
for k, v in d4.items():
    print(k, "ch4 diff mean", round(sum(v) / len(v), 1), "pos", sum(x > 0 for x in v), "neg", sum(x < 0 for x in v))
