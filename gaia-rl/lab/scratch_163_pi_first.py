"""163 R1: Nevlas builds the institute at an earlier own move (argument: row), the other seats repeat their logged actions as long as these are legal.
Prints Nevlas' stock and the power actions on offer at its next own move.  A legality check, no teacher, no value.
Run with scratch_163_run.py.   scratch_163_pi_first.py <game dir> <row> [...]"""
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
from gaia_rl import Environment  # noqa: E402

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
seat = result['factions'].index('Nevlas')


def stock(p):
    r, w = p['resources'], p['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


for at in map(int, sys.argv[2:]):
    env, snap = Environment(result['seed'], 2000), None
    for row in rows[:at]:
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    assert snap['player'] == seat
    pi = [i for i, c in enumerate(snap['candidates']) if c['action']['type'] == 'Upgrade' and c['action'].get('to') == 'PlanetaryInstitute']
    print(f"## row {at}: {stock(snap['state']['players'][seat])}, institute places {len(pi)}")
    env.step(snap['decision_id'], pi[0])
    logged = [(i, r['seat'], r['chosen']['action']) for i, r in enumerate(rows[at+1:], at+1)]
    for _ in range(30):
        snap = json.loads(env.snapshot_json())
        acts = [c['action'] for c in snap['candidates']]
        if snap['player'] == seat:
            if not any('Charge' in a['type'] for a in acts):
                break
            j = next(j for j, a in enumerate(acts) if 'Charge' in a['type'] and a.get('accept'))
            print('   Nevlas charges', acts[j])
        else:
            k = next((k for k, (_, s, _) in enumerate(logged) if s == snap['player']), None)
            i, _, a = logged.pop(k)
            if a not in acts:
                if any('Charge' in b['type'] for b in acts):     # an offer the log did not have: taken
                    logged.insert(k, (i, snap['player'], a))
                    j = next(j for j, b in enumerate(acts) if 'Charge' in b['type'] and b.get('accept'))
                    print('   new offer to', result['factions'][snap['player']])
                else:
                    print('   the log no longer fits:', i, result['factions'][snap['player']], a)
                    break
            else:
                j = acts.index(a)
                print('  ', i, result['factions'][snap['player']], a['type'], a.get('id') or a.get('to') or a.get('accept') or '')
        env.step(snap['decision_id'], j)
    snap = json.loads(env.snapshot_json())
    print('   next own move', result['factions'][snap['player']], stock(snap['state']['players'][seat]),
          'power actions', sorted({c['action']['id'] for c in snap['candidates'] if c['action']['type'] == 'PowerAction'}),
          'booster mines', sum(c['action']['type'] == 'RoundBoosterTerraformBuild' for c in snap['candidates']))
