"""162: Nevlas in round 1: after each step of the game, can the institute still be paid by big_first's own count, and which power actions are open?
Also, at the own moves of rows 24, 31, 35 and 43, the institute bought by engine moves alone (opponents do not move).
Run with scratch_162_run.py (engine copy).   scratch_162_why_no_pi.py <game dir>"""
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
result = json.loads((game/'result.json').read_text())
seat = result['factions'].index('Nevlas')
env = Environment(result['seed'], 2000)


def stock(p):
    r, w = p['resources'], p['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


last = None
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    st = s['state']
    if st['round'] == 2:
        break
    a = {k: v for k, v in s['candidates'][row['index']]['action'].items() if v is not None}
    if st['round'] == 1:
        p = st['players'][seat]
        now = (big_first.payable(st, seat, 'PlanetaryInstitute'), stock(p), str(sorted(map(str, st.get('used_power_actions') or []))))
        if now != last:
            print(f'before {i}: institute payable {now[0]} | {now[1]} | used power actions {now[2]}')
        last = now
        if row['seat'] == seat or a['type'] in ('PowerAction',):
            print(f"   {i} {result['factions'][row['seat']]} {json.dumps(a)[:150]}")
        if row['seat'] == seat and i in (24, 31, 35):
            for j, c in enumerate(s['candidates']):
                b = c['action']
                if b['type'] == 'Upgrade' and b['to'] == 'PlanetaryInstitute':
                    q = json.loads(env.preview_state_json(s['decision_id'], j))['players'][seat]
                    print(f"      institute now at {b['coord']} -> {stock(q)}")
    env.step(row['decision_id'], row['index'])
