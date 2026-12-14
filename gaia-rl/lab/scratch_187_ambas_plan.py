"""187 E721 (ㄱ): Ambas R1-R3, per own action decision: buildings, groups (distance <= 2) with power, fed_plan_goals."""
import gzip, json, sys
sys.path.insert(0, '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-187-fedbyr3-one-game-engine')
from gaia_rl import Environment
import teacher_patches as tp
G = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-187-fedbyr3-one-game/pair-000/game-0-A02/'
res = json.load(open(G + 'result.json'))
rows = sorted((json.loads(l) for l in gzip.open(G + 'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
tp._guide['fed_group2'] = True
tp._guide['good_by_cost'] = True
env = Environment(res['seed'], 2000)
SEAT = 0
for row in rows:
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    seat = snap.get('player')
    if seat == SEAT and 'ActionPhase' in str(st['phase']) and 1 <= st['round'] <= 3:
        p = st['players'][SEAT]
        structs = [(str(s['hex']), tp.strategy_kind(s['kind']) if hasattr(tp, 'strategy_kind') else str(s['kind']), tp._structure_power(s)) for s in tp._fed_buildings(st, p)]
        groups = tp._fed_plan_groups(st, p, set())
        gp = [(sum(tp._structure_power(s) for s in g), [str(s['hex']) for s in g]) for g in groups]
        try:
            plans = [g.name for g in tp.fed_plan_goals(snap)]
        except Exception as e:
            plans = ['ERR ' + repr(e)[:80]]
        pw = p['resources']['power']
        r = p['resources']
        print(f"R{st['round']} step {row['step']} ore {r.get('ore')} cr {r.get('credits')} kn {r.get('knowledge')} qic {r.get('qic')} pw {pw}")
        print('  buildings', structs)
        print('  groups', gp, 'part fed_plan', tp._part(p, 'fed_plan'))
        print('  plans', plans[:4], 'chosen', json.dumps(row['chosen'].get('action'))[:90])
    env.step(row['decision_id'], row['index'])
    if st['round'] >= 4:
        break
