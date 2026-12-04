"""162: every own-turn move of one seat: stock, how it was chosen, what was compared (value), whether an institute upgrade was legal and why it was blocked.
Run with scratch_162_run.py (engine copy).   scratch_162_nevlas.py <game dir> <faction> <first round> <last round>"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

game, who, first, last = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
result = json.loads((game/'result.json').read_text())
seat = result['factions'].index(who)
env = Environment(result['seed'], 2000)
keys = False
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    st, acts = s['state'], [c['action'] for c in s['candidates']]
    if row['seat'] == seat and not keys:
        print(sorted(row))
        keys = True
    if row['seat'] == seat and first <= st['round'] <= last:
        p = st['players'][seat]
        r, w = p['resources'], p['resources']['power']
        pi = [j for j, a in enumerate(acts) if a['type'] == 'Upgrade' and a['to'] == 'PlanetaryInstitute']
        a = {k: v for k, v in acts[row['index']].items() if v is not None}
        print(f"\n{i} R{st['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} gaia {p.get('gaia_area_power', w.get('gaia'))} "
              f"| {row['selected']} | cmp {row['completed_comparisons']} | PI legal {len(pi)} | {json.dumps(a)[:170]}")
        for c in row.get('compared') or []:
            print('     ', json.dumps(c)[:260])
        for k, v in list((row.get('blocked_reasons') or {}).items())[:12]:
            print('      blocked', k, str(v)[:140])
    env.step(row['decision_id'], row['index'])
