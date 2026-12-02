"""154: mines built per round and seat, power actions used in R1-2, BalTaks ore-action state in R1, BalTaks R3-6. Read only.

  scratch_154_after.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]
BUILDS = {'Build', 'RoundBoosterTerraformBuild', 'TwilightRangeBuild', 'EclipseAsteroidMine'}


def main():
    game = Path(sys.argv[1])
    from gaia_rl import Environment
    result = json.loads((game/'result.json').read_text())
    facs = result['factions']
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    builds, power, out = Counter(), [], []
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        state, seat = snap['state'], snap.get('player')
        a = snap['candidates'][row['index']]['action']
        if a != row['chosen']['action']:
            sys.exit(f'row {i}: replay differs')
        if seat is not None and isinstance(a, dict):
            fac, rnd, kind = facs[seat], state['round'], a.get('type')
            p = state['players'][seat]
            if kind in BUILDS:
                builds[fac, rnd] += 1
            if kind == 'PowerAction' and rnd <= 2:
                power.append((i, rnd, fac, a.get('id')))
            if fac == 'BalTaks' and rnd == 1 and kind != 'ChargePower':
                ore = [c['action'].get('id') for c in snap['candidates'] if c['action'].get('type') == 'PowerAction']
                print(f'row{i} used power actions {state["used_power_actions"]} legal {ore} reasons {row["blocked_reasons"]}')
            if fac == 'BalTaks' and rnd >= 3 and kind != 'ChargePower':
                r = p['resources']
                w = r['power']
                mines = sum(c['action'].get('type') in BUILDS for c in snap['candidates'])
                detail = a.get('coord') or a.get('track') or a.get('kind') or a.get('id') or a.get('ship') or ''
                out.append(f"row{i} R{rnd} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} "
                           f"p{w['bowl1']}/{w['bowl2']}/{w['bowl3']} vp{p['vp']} mine-cands {mines} | {kind} {detail} {a.get('to') or ''} | {row['selected']}")
        env.step(row['decision_id'], row['index'])
    print('mines built (faction, round):', {f: {r: builds[f, r] for r in range(1, 7)} for f in facs})
    print('power actions R1-2 (row, round, faction, id):', power)
    print('\n'.join(out))


if __name__ == '__main__':
    main()
