"""E720 check on the 186 replay: at each R1-R3 action decision of a seat without a federation, the federation plans,
and whether fed_by_r3 would have banned the move actually played (neutral scores)."""
import gzip, json
from gaia_rl import Environment
import teacher_patches as tp
import owner_bans
from current_actions.conservation import blocked
spec = json.load(open('gaia-rl/tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap60-p2.json'))
tp.teacher_current(1, target_seconds=1, maximum_seconds=1, **spec['kwargs'])
G = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-186-bigbooster-fed-one-game/pair-000/game-0-A02'
res = json.load(open(G + '/result.json'))
env = Environment(res['seed'], 2000)
for l in gzip.open(G + '/decisions.jsonl.gz', 'rt'):
    r = json.loads(l)
    s = json.loads(env.snapshot_json())
    if r['round'] > 3:
        break
    if r['round'] >= 1 and 'ActionPhase' in str(s['state']['phase']) and len(s['candidates']) > 1:
        p = s['state']['players'][s['player']]
        if tp._federations_formed(p) == 0:
            scores = [(0.0, 'x')] * len(s['candidates'])
            out = owner_bans.fed_by_r3_scores(env, s, scores)
            if out is not scores:
                plans = [g.name + ':' + ','.join(st.name for st in g.steps) for g in tp.fed_plan_goals(s)][:2]
                hit = blocked(out[r['index']])
                left = sum(not blocked(x) for x in out)
                print(r['step'], 'R%d' % r['round'], p['faction'], 'played', json.dumps(r['chosen']['action'])[:60],
                      'BANNED' if hit else 'ok', 'live', left, '/', len(out), plans)
    env.step(r['decision_id'], r['index'])
