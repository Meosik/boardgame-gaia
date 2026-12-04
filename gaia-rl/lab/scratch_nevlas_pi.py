"""E554: did the teacher's Nevlas build the institute?  Read from the logs' chosen moves (no replay): {run: round of the PI or None}, games that reached round 6."""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

total = Counter()
for file in sorted(Path(sys.argv[1]).glob('lab-*/**/result.json')):
    result = json.loads(file.read_text())
    if 'Nevlas' not in result.get('factions', []):
        continue
    seat, built, last, known = result['factions'].index('Nevlas'), None, 0, False
    try:
        for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
            row = json.loads(line)
            last = max(last, row.get('round') or 0)
            action = (row.get('chosen') or {}).get('action') or {}
            known |= bool(action)
            if row.get('seat') == seat and action.get('to') == 'PlanetaryInstitute' and built is None:
                built = row.get('round')        # old logs have no round; they never reach last == 6 and are left out
    except (OSError, EOFError) as error:
        print(file, error)
        continue
    if last == 6 and known:
        total[file.relative_to(sys.argv[1]).parts[0], built] += 1
for k, v in sorted(total.items(), key=str):
    print(*k, v)
