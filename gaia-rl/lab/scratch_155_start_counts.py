"""155: legal moves, blocked moves and compared first moves at the setup and at each seat's first round-1 turns (read only)."""
import gzip
import json

PATH = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-155-openingneeds-one-game/pair-000/game-0-A02/decisions.jsonl.gz'
rows = [json.loads(line) for line in gzip.open(PATH, 'rt')]
size = lambda v: v if isinstance(v, int) or v is None else len(v)
print('blocked_reasons sample', json.dumps(rows[20]['blocked_reasons'])[:500])
for i, r in enumerate(rows[:34]):
    reasons = r['blocked_reasons']
    blocked = sum(v if isinstance(v, int) else len(v) for v in reasons.values()) if isinstance(reasons, dict) else size(reasons)
    print(i, 'R', r['round'], 'seat', r['seat'], 'legal', size(r['candidates']), 'blocked', blocked, 'prune', size(r['prune_blocked']),
          'compared', len(r['compared'] or []), 'first', len({c['first'] for c in r['compared'] or []}),
          'left', r['unsearched_comparisons'], 's', r['seconds'], json.dumps(r['chosen'])[:90])
