"""One game, from the record: how much search time went into decisions that ended in the plan this seat had already selected at its previous
compared decision (same goal name, not current-choice / root-N), and how many compared decisions a seat has per round.
A same name is not proof the same moves followed.   scratch_155_replan_time.py <game dir>"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

total, again, again_round, last, per = Counter(), Counter(), Counter(), {}, Counter()
for line in gzip.open(Path(sys.argv[1])/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    compared = row.get('compared') or []
    if row['round'] < 1 or not compared:
        continue
    selected = str(row.get('selected') or '').replace('value-max ', '').replace('menu-tie ', '').split(' via ')[-1]
    plan = next((c for c in compared if c['goal'] == selected), None)
    name = selected if plan and plan['family'] not in ('current', 'root') else None
    seat, seconds = row['seat'], row.get('seconds') or 0
    total['n'] += 1
    total['s'] += seconds
    per[seat, row['round']] += 1
    if name and last.get(seat, (None, None))[0] == name:
        again['n'] += 1
        again['s'] += seconds
        if last[seat][1] == row['round']:
            again_round['n'] += 1
            again_round['s'] += seconds
    last[seat] = (name, row['round'])
print('compared decisions', total['n'], 'seconds', round(total['s']))
print('same plan as the previous decision', again['n'], 'seconds', round(again['s']))
print('  of these in the same round', again_round['n'], 'seconds', round(again_round['s']))
print('compared decisions per seat and round: mean', round(total['n']/len(per), 1), 'min', min(per.values()), 'max', max(per.values()), 'seat-rounds', len(per))
