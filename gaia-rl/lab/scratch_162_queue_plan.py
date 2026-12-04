"""Which plan does the round queue keep?  round_queue.chosen takes the comparison named by `selected`; teacher_patches._value_max leaves that name alone
when the best comparison has the same first move.  Counted from the log: own decisions with a comparison where a completed plan with the played first
move has a higher value than the plan round_queue.chosen returns.  No engine, read only.
  scratch_162_queue_plan.py <game dir> [...]"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'tools')]
import round_queue  # noqa: E402

for game in map(Path, sys.argv[1:]):
    factions = json.loads((game/'result.json').read_text())['factions']
    total, lower = 0, []
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        if not row['round'] or not row.get('compared'):
            continue
        audit = {'decision_id': row['decision_id'], 'plans': row['compared'], 'selected': row['selected']}
        kept = round_queue.chosen(audit, {'decision_id': row['decision_id']}, row['index'])
        if kept is None:
            continue
        total += 1
        best = max((p for p in row['compared'] if p.get('complete') and p['first'] == row['index']), key=lambda p: p['value'])
        if best['value'] > kept['value']+1e-9:
            lower.append((i, factions[row['seat']], row['round'], kept['goal'], kept['value'], best['goal'], best['value']))
    print('##', game.parts[-3], 'decisions with a kept plan', total, '| a better plan with the same first move', len(lower))
    for x in lower:
        print('  ', x)
