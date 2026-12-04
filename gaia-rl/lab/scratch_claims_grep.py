"""Claim rows of the given ids in full, from the claims CSVs.   scratch_claims_grep.py <id> [...]"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/strategy'
seen = set()
for file in [ROOT/'gaia-strategy-claims.csv', *sorted((ROOT/'claims-new').glob('*.csv'))]:
    for row in csv.reader(file.open(encoding='utf-8-sig', errors='replace')):
        hit = next((c for c in row if c in sys.argv[1:]), None)
        if hit and hit not in seen:
            seen.add(hit)
            print(f'{hit} ({file.name}):', ' | '.join(c for c in row if c and c != hit)[:620], '\n')
print('not found', set(sys.argv[1:])-seen)
