"""Rounds in which Itars built the academy / institute, in every lab game on the fixed map e362-20388 (decision logs only)."""
import glob
import gzip
import json
from pathlib import Path

for path in sorted(glob.glob(str(Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-1[4-5]*/**/decisions.jsonl.gz'), recursive=True)):
    result = Path(path).with_name('result.json')
    if not result.exists():
        continue
    r = json.loads(result.read_text())
    if 'e362-20388' not in str(r.get('seed')) or 'Itars' not in (r.get('factions') or []):
        continue
    seat, big, power = r['factions'].index('Itars'), [], 0
    for line in gzip.open(path, 'rt'):
        d = json.loads(line)
        a = (d.get('chosen') or {}).get('action') or {}
        if d['seat'] == seat and a.get('type') == 'Upgrade' and (a['to'] == 'PlanetaryInstitute' or isinstance(a['to'], dict)):
            big.append((d['round'], 'institute' if a['to'] == 'PlanetaryInstitute' else a['to']['Academy']+' academy'))
    print(Path(path).relative_to(Path.home()/'projects/gaia-lab/gaia-rl/runs').parts[0], big)
