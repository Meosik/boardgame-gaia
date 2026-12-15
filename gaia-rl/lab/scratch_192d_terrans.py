"""192d Terrans (seat 1) R1-R4 decisions: chosen move, blocked reasons, switch hits."""
import gzip
import json

path = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192d-cap15-p4-seed2-one-game/pair-000/game-0-A02/decisions.jsonl.gz'
rows = [json.loads(line) for line in gzip.open(path)]


def short(a):
    a = (a or {}).get('action', a) if isinstance(a, dict) else a
    if not isinstance(a, dict):
        return str(a)[:60]
    t = a.get('type')
    rest = {k: v for k, v in a.items() if k != 'type'}
    return f"{t} {json.dumps(rest, ensure_ascii=False)[:70]}"


for r in rows:
    if r['seat'] != 1 or r['round'] > 4:
        continue
    br = r.get('blocked_reasons') or {}
    brs = {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in br.items()}
    print(r['round'], r['step'], short(r['chosen']), '| sel', str(r.get('selected'))[:40],
          '| cand', r.get('candidates'), 'prune', r.get('prune_blocked'), '| blocked', brs,
          '| hits', r.get('switch_hits'))
