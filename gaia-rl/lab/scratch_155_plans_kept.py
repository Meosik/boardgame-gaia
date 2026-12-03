"""Experiment 155 (its ONE game), from the record: which kind of comparison won each action-phase decision, and for how many of the same seat's
decisions in a row a multi-step plan (the same plan name) was the one selected.   scratch_155_plans_kept.py <game dir>
"""
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

game = Path(sys.argv[1])
won, last, runs, names = Counter(), {}, [], defaultdict(list)
for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    compared = row.get('compared') or []
    if row['round'] < 1 or not compared:
        continue
    selected = str(row.get('selected') or '').replace('value-max ', '').replace('menu-tie ', '').split(' via ')[-1]
    plan = next((c for c in compared if c['goal'] == selected), None)
    family = plan['family'] if plan else 'other'
    won[family] += 1
    names[row['seat']].append(selected if family not in ('current', 'root', 'other') else None)
for seat, seq in names.items():
    k = 0
    while k < len(seq):
        n = 1
        while k+n < len(seq) and seq[k+n] == seq[k]:
            n += 1
        if seq[k]:
            runs.append(n)
        k += n
print('won by', won.most_common(), 'decisions', sum(won.values()))
print('multi-step plan selected n decisions in a row:', sorted(Counter(runs).items()))
