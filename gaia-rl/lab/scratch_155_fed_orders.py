"""One game, from the record: where the federation plans with a fixed order (federation-plan-X: mine first, federation-plan-X-upfirst: upgrade
first) are lost. `menu_pool` is recorded after plan_affordable (teacher_patches.plan_menu_goals), so generated = menu_pool + menu_dropped.
Per decision with a comparison, for all plans and for upgrade first alone: not generated / generated but all dropped by the budget check /
passed but not compared / compared; and the same by round. Compared without being generated this decision (remembered plan) is counted apart.
  scratch_155_fed_orders.py <game dir>"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path


def plans_of(names):
    return {str(n) for n in names or [] if str(n).startswith('federation-plan-')}


count, by_round = Counter(), Counter()
for line in gzip.open(Path(sys.argv[1])/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    if row['round'] < 1 or not row.get('compared'):
        continue
    count['decisions with a comparison'] += 1
    count['menu_dropped recorded'] += 'menu_dropped' in row
    count['a federation is legal now (federation-N in pool or dropped)'] += any(
        str(n).startswith('federation-') and not str(n).startswith('federation-plan-')
        for n in (row.get('menu_pool') or []) + (row.get('menu_dropped') or []))
    passed, dropped = plans_of(row.get('menu_pool')), plans_of(row.get('menu_dropped'))
    compared = plans_of(c['goal'] for c in row['compared'])
    count['selected'] += any(str(row.get('selected')).endswith(g) for g in compared)
    for label, keep in (('any order', lambda n: True), ('upgrade first', lambda n: n.endswith('-upfirst'))):
        p, d, c = ({n for n in s if keep(n)} for s in (passed, dropped, compared))
        stage = ('4 compared' if c & p else '3 passed, not compared' if p else '2 generated, all dropped by budget' if d else '1 not generated')
        count[label+': '+stage] += 1
        count[label+': some dropped, some passed'] += bool(p and d)
        count[label+': compared, not passed this decision'] += bool(c - p)
        by_round[label, stage, row['round']] += 1
for k, v in sorted(count.items()):
    print(k, v)
for k, v in sorted(by_round.items()):
    print(*k, v)
