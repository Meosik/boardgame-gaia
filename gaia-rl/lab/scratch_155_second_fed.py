"""155: after the first federation, every own action decision from round 3: buildings outside federations, their power, tokens, the action
played, and the federation with fewest satellites that is legal now / would be legal with 20 tokens in bowl I (state edited, one step).
At each pass also the legal builds and upgrades by type.  Engine states only, read only.
  scratch_155_second_fed.py <game dir> [first round]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def feds(snap):
    n = [len(c['action']['satellite_hexes']) for c in snap['candidates'] if c['action'].get('type') == 'FormFederation']
    return min(n) if n else None


def main():
    game = Path(sys.argv[1])
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    facs, env = result['factions'], Environment(result['seed'], 2000)
    lines = {f: [] for f in facs}
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        a = snap['candidates'][row['index']]['action']
        if seat is not None and 'ActionPhase' in str(st['phase']) and st['round'] >= first and a.get('type') not in ('ChargePower', 'FreeAction'):
            p = st['players'][seat]
            if p['federated_hexes']:
                inside = set(p['federated_hexes'])
                out = [s for s in p['structures'] if s['hex'] not in inside]
                r, w = p['resources'], p['resources']['power']
                rich = json.loads(json.dumps(st))
                rich['players'][seat]['resources']['power']['bowl1'] += 20
                sub = json.loads(Environment.from_state_json(json.dumps(rich), 2000).snapshot_json())
                extra = ''
                if a.get('type') == 'Pass':
                    kinds = Counter(c['action']['type'] + (' ' + str(c['action'].get('to')) if c['action'].get('to') else '') for c in snap['candidates'])
                    extra = ' LEGAL ' + str({k: v for k, v in kinds.items() if 'Build' in k or 'Mine' in k or 'Upgrade' in k}) + f" why {row.get('blocked_reasons')}"
                what = ' '.join(str(a[k]) for k in ('type', 'coord', 'to', 'track', 'id', 'ship') if a.get(k) not in (None, ''))
                lines[facs[seat]].append(
                    f"row{i} R{st['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} tok {w['bowl1']+w['bowl2']+w['bowl3']} "
                    f"| out {[SHORT[kind(s)]+'@'+s['hex'] for s in out]} power {sum(tp._fed_power(p, s) for s in out)}/{tp._fed_threshold(p)} "
                    f"| sats now {feds(snap)} with 20 more tokens {feds(sub)} | {what} | {row['selected']}{extra}")
        env.step(row['decision_id'], row['index'])
    for f in facs:
        print('##', f)
        print('\n'.join(lines[f]))
    st = json.loads(env.snapshot_json())['state']
    print('scoring tiles', st.get('round_tiles'), 'final', st.get('final_scoring_tiles'))


main()
