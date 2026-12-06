"""E603: 163 Baltaks (E575 next step) - could the moves before its first federation (R2) be changed so that -4,0 is a trading station at the declaration?
Replays 163 to the seat's first move of the round, then plays a plan for that seat; opponents play their recorded moves in order (a charge offer that no longer
comes is dropped, a new one is declined). At the end lists the federations the engine offers, with the pieces of the line they leave (as scratch_line_end.py).
A calculation on the record, no teacher.   scratch_163_run.py scratch_pre_fed.py <run dir> <plan name>"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import fed_plan  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

WHO, START = 'BalTaks', 67     # decision 67 = Baltaks' first move of round 2 (scratch_pre_fed_probe.py)
TS = lambda h: {'type': 'Upgrade', 'coord': h, 'to': 'TradingStation', 'tech_tile_choice': None}
PA5, GF, AI = {'type': 'PowerAction', 'id': 5, 'coord': None}, {'type': 'GaiaFormation', 'coord': '-8,1'}, {'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'}
BOOST = {'type': 'RoundBoosterTerraformBuild', 'coord': '-4,0'}
PLANS = {
    'played': [TS('-6,1'), PA5, GF, AI, BOOST],
    'swap': [PA5, GF, AI, BOOST, TS('-4,0')],                 # the station on -4,0 instead of -6,1, after the mine
    'swap2': [GF, PA5, AI, BOOST, TS('-4,0')],               # the same, the Gaia formation first (power action 5 needs the charges that come later)
    'both':[TS('-6,1'), PA5, GF, AI, BOOST, TS('-4,0')],     # both stations (E575)
}
run = Path(sys.argv[1])
file = next(iter(sorted(run.glob('**/result.json'))))
result = json.loads(file.read_text())
seat = result['factions'].index(WHO)
env = Environment(result['seed'], 2000)
snap = json.loads(env.snapshot_json())
queue = {}
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if i < START:
        env.step(row['decision_id'], row['index'])
        snap = json.loads(env.snapshot_json())
        continue
    if i == START:
        board0 = snap['state']['board']['hexes']
        player0 = snap['state']['players'][seat]
        kinds = {str(s['hex']): fed_plan.kind_name(s['kind']) for s in player0['structures']}
        free = {h for h, c in board0.items() if c.get('planet') and c['planet'].get('owner') is None and not c['structures'] and tp._fed_plan_usable(snap['state'], player0, c['planet'])}
    break
replay = Environment(result['seed'], 2000)
s2 = json.loads(replay.snapshot_json())
for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if i >= START:
        queue.setdefault(s2['player'], []).append(s2['candidates'][row['index']]['action'])
    if i > START + 300:
        break
    replay.step(row['decision_id'], row['index'])
    s2 = json.loads(replay.snapshot_json())
if sys.argv[2] == 'played' and len(sys.argv) > 3:      # print the seat's recorded moves from START on
    for a in queue[seat]:
        print(json.dumps(a)[:150])
    sys.exit()
rec = [a for a in queue.pop(seat) if a['type'] != 'ChargePower']
# rec: 0 TS -6,1 | 1 PA5 | 2 GF | 3 AI | 4 BOOST -4,0 | 5 FED | 6 Eclipse | 7 academy QIC | 8 pass (end R2) | 9 PA7 | 10 Rebellion | 11 mine -8,1 |
#      12 former->QIC | 13 QIC->ore | 14 -6,1 lab + advanced tile | 15 academy QIC | 16 former->QIC | 17 Rebellion tile | 18 AI | 19 asteroid | 20 pass (end R3)
PLANS['played3'] = rec[:21]
PLANS['wait'] = rec[:5]+rec[6:11]+[TS('-4,0'), 'FED']+rec[11:21]          # no federation in R2; R3 station -4,0 and the federation early
PLANS['wait_late'] = rec[:5]+rec[6:14]+[TS('-4,0'), 'FED']+rec[14:21]     # the same, just before the lab with the advanced tile
PLANS['wait2'] = rec[:5]+rec[7:11]+[TS('-4,0'), 'FED', rec[6]]+rec[11:21]   # Eclipse needs the federation reward: explored in R3 after it
PLANS['played_pre_lab'] = rec[:14]     # as played, up to the R3 lab with the advanced tile (for comparison with wait2)
PLANS['wait2_fed'] = rec[:5]+rec[7:11]+[TS('-4,0'), 'FED']      # wait2 up to its federation (state dumped for scratch_second_fed.py)
PLANS['played_fed'] = rec[:6]                                       # as played, up to the R2 federation
plan = list(PLANS[sys.argv[2]])
notes = []


def pieces(hexes):
    left, out = set(hexes), []
    while left:
        todo, part = [left.pop()], []
        while todo:
            h = todo.pop()
            part.append(h)
            near = {x for x in left if tp._hex_distance(h, x) <= 2}
            left -= near
            todo += near
        out.append(sorted(part))
    return sorted(out, key=lambda x: (-len(x), x))


the_line = next(x for x in pieces({h for h in {*kinds, *free} if board0[h].get('planet')}) if '-4,0' in x)


def rest(a):
    fed = {str(h) for h in (*a['hexes'], *a['satellite_hexes'])}
    gone = fed | {str(n) for h in fed for n in tp._hex_neighbors(h)}
    return [len(x) for x in pieces([h for h in the_line if h not in gone])]


def pick(cands, want):
    if want == 'FED':    # the largest piece left, then fewest satellites, then the recorded token
        feds = [(k, c['action']) for k, c in enumerate(cands) if c['action']['type'] == 'FormFederation']
        if not feds:
            return None
        k, a = min(feds, key=lambda x: (-max(rest(x[1]) or [0]), len(x[1]['satellite_hexes']), x[1]['token'] != rec[5]['token']))
        shapes = {(tuple(sorted(b['hexes'])), tuple(sorted(b['satellite_hexes']))): rest(b) for _, b in feds}
        print(f"  federation offered in {len(shapes)} shapes, left pieces: {sorted({tuple(v) for v in shapes.values()}, reverse=True)[:4]}")
        print(f"  chosen: buildings {sorted(a['hexes'])} satellites {len(a['satellite_hexes'])} token {a['token']} -> left {rest(a)}")
        return k
    return next((k for k, c in enumerate(cands) if c['action'] == want), None)


def show(tag):
    st = snap['state']
    p = st['players'][seat]
    r, w = p['resources'], p['resources']['power']
    kinds = sorted((str(s['hex']), fed_plan.kind_name(s['kind'])) for s in p['structures'])
    print(f"{tag}: round {st['round']} vp {p.get('vp', p.get('victory_points'))} ore {r['ore']} credits {r['credits']} qic {r['qic']} knowledge {r['knowledge']} bowls {w['bowl1']} {w['bowl2']} {w['bowl3']} federations {len(p.get('federations', []))}")
    print(f"  buildings {kinds}")


print('line', the_line)
for step in range(2000):
    cands, who = snap['candidates'], snap['player']
    st = snap['state']
    if who == seat and not plan:
        break
    charge = all(c['action']['type'] == 'ChargePower' for c in cands)
    if who == seat:
        if charge:
            k = pick(cands, {'type': 'ChargePower', 'accept': True})
        else:
            want = plan.pop(0)
            k = pick(cands, want)
            if k is None and want != 'FED' and want['type'] == 'Pass' and len(sys.argv) > 3:    # the recorded booster is gone: the one given
                k = pick(cands, {'type': 'Pass', 'booster_id': int(sys.argv[3])})
                notes.append(f'passed with booster {sys.argv[3]} instead of {want["booster_id"]}')
            if k is None:
                show(f'plan {sys.argv[2]} STOPPED, move not legal: {json.dumps(want)[:120]}')
                print('  legal types:', sorted({json.dumps(c['action'])[:60] for c in cands if c['action']['type'] in ('Pass', want['type'] if isinstance(want, dict) else '')})[:8])
                sys.exit()
    else:
        q = queue.get(who, [])
        while q and q[0]['type'] == 'ChargePower' and not charge:
            notes.append(f'seat {who}: recorded charge offer no longer comes')
            q.pop(0)
        if charge and (not q or q[0]['type'] != 'ChargePower'):
            k = pick(cands, {'type': 'ChargePower', 'accept': False})
            notes.append(f'seat {who}: new charge offer, declined')
        else:
            want = q.pop(0)
            k = pick(cands, want)
            if k is None:
                show(f'plan {sys.argv[2]} STOPPED, recorded move of seat {who} not legal now: {json.dumps(want)[:120]}')
                sys.exit()
    env.step(snap['decision_id'], k)
    snap = json.loads(env.snapshot_json())
show(f'plan {sys.argv[2]} done')
if len(sys.argv) > 4:     # <booster> <dump path>: the state at the end, for scratch_second_fed.py
    Path(sys.argv[4]).write_text(json.dumps(snap['state']))
print('  notes:', sorted(set(notes)))

