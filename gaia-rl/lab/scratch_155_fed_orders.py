"""One game, from the record: the federation plans with a fixed order (federation-plan-X: mine first, federation-plan-X-upfirst: upgrade first) -
in how many decisions they were generated (menu_pool), kept in the menu front, compared, selected, and both orders of one plan together.
  scratch_155_fed_orders.py <game dir>"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

count, by_round = Counter(), Counter()
for line in gzip.open(Path(sys.argv[1])/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    compared = row.get('compared') or []
    if row['round'] < 1 or not compared:
        continue
    count['decisions with a comparison'] += 1
    stages = {'generated': row.get('menu_pool') or [], 'menu front': row.get('menu') or [], 'compared': [c['goal'] for c in compared],
              'selected': [g for g in (c['goal'] for c in compared) if str(row.get('selected')).endswith(str(g))]}
    for stage, names in stages.items():
        plans = {str(n) for n in names if str(n).startswith('federation-plan-')}
        up = {n for n in plans if n.endswith('-upfirst')}
        both = {n for n in up if n[:-len('-upfirst')] in plans}
        count[stage+': any'] += bool(plans)
        count[stage+': upgrade first'] += bool(up)
        count[stage+': both orders of one plan'] += bool(both)
        if stage in ('generated', 'compared') and plans:
            by_round[stage, row['round']] += 1
for k, v in count.items():
    print(k, v)
print(sorted(by_round.items()))
