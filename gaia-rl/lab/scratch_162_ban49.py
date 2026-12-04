"""162, Nevlas rows 43, 44 and 49: the research and power -> ore candidates with the ban the log gives each of them, the moves that are not banned, and what
of the institute count (big_first.payable) is left when Terraforming 0->1 (+2 ore) is not counted.
Run with scratch_162_run.py (engine copy).   scratch_162_ban49.py <game dir>"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import big_first  # noqa: E402
from gaia_rl import Environment  # noqa: E402

game = Path(sys.argv[1])
env = Environment(json.loads((game/'result.json').read_text())['seed'], 2000)
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    if i in (15, 24, 31, 35, 43, 44, 49):
        st, me = s['state'], row['seat']
        no_tf = copy.deepcopy(st)
        no_tf['players'][me]['research_tracks']['terraforming'] = 1
        print(f"\nrow {i}: institute payable {big_first.payable(st, me, 'PlanetaryInstitute')}, without Terraforming 0->1 {big_first.payable(no_tf, me, 'PlanetaryInstitute')} "
              f"| tracks {st['players'][me]['research_tracks']} | selected {row['selected']} menu_tie {row.get('menu_tie')}")
        reasons = row.get('blocked_reasons') or {}
        print('   reasons type', type(next(iter(reasons.values()), None)).__name__)
        for j, c in enumerate(s['candidates']):
            a = {k: v for k, v in c['action'].items() if v is not None}
            if a['type'] == 'ResearchAdvance' or a.get('kind') in ('PowerToOre', 'BurnPower') or (a['type'] == 'Upgrade' and a['to'] == 'PlanetaryInstitute') or a['type'] == 'PowerAction':
                print('  ', j, json.dumps(a)[:120])
    if i > 49:
        break
    env.step(row['decision_id'], row['index'])
