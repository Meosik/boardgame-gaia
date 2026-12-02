"""Claims that say how a federation is put together (building mix, satellites, mines in / out). Read only.

  scratch_fed_shape_claims.py <faction words regex or .>  [max chars per row]
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/strategy'
SHAPE = re.compile(r'위성|티어|파워 ?7|7파워|7 ?파워|2건물|3건물|큰 건물|건물 ?\d개|광산 ?\d|낭비|묶|붙여|떨어|연방 ?(밖|안)|남는 광산|구성|모양')


def main():
    who = re.compile(sys.argv[1])
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 420
    files = [ROOT/'gaia-strategy-claims.csv', *sorted((ROOT/'claims-new').glob('*.csv'))]
    seen, n = set(), 0
    for path in files:
        for row in csv.reader(path.open(encoding='utf-8-sig')):
            text = ' | '.join(x.strip() for x in row)
            if '연방' not in text or not SHAPE.search(text) or not who.search(text) or not row or row[0] in seen:
                continue
            seen.add(row[0])
            n += 1
            print(f'[{path.name}] {text[:width]}')
    print('rows', n)


main()
