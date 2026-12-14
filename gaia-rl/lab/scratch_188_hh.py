"""E723 (ㄱ): replay one 187/188 game in its lab engine copy; HadschHallas (seat 1) per round: VP at round start,
VP gained by action type, buildings, federations, legal FormFederation chances while holding 2.
  python lab/scratch_188_hh.py <run name> [seat] [--keys]"""
import gzip, json, os, sys
from collections import Counter, defaultdict
from pathlib import Path
RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
name = sys.argv[1]
SEAT = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1
sys.path[:0] = [str(RUNS / (name + '-engine')), str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
g = RUNS / name / 'pair-000/game-0-A02'
res = json.loads((g/'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
def me():
    return json.loads(env.snapshot_json())['state']['players'][SEAT]
if '--keys' in sys.argv:
    p = me(); print(sorted(p.keys())); print({k: str(v)[:100] for k, v in p.items()}); sys.exit()
vp_by = defaultdict(Counter)       # round -> type -> vp (my own actions; others' turns go to '(other)')
fed_chances = Counter(); fed_played = Counter()
rstart = {}
for row in rows:
    snap = json.loads(env.snapshot_json())
    st = snap['state']; rnd = st['round']; seat = snap.get('player')
    act = snap['candidates'][row['index']]['action']
    if json.dumps(act, sort_keys=True) != json.dumps(row['chosen'].get('action'), sort_keys=True):
        print('MISMATCH step', row['step']); break
    p = st['players'][SEAT]
    if rnd not in rstart:
        rstart[rnd] = (p.get('vp', p.get('score')), json.dumps(p.get('buildings', ''))[:0], dict(p['resources']) if isinstance(p['resources'], dict) else p['resources'])
        res_ = p['resources']
        print(f"R{rnd} start vp {p.get('vp', p.get('score'))} ore {res_.get('ore')} cr {res_.get('credits')} kn {res_.get('knowledge')} qic {res_.get('qic')} pw {[res_['power'].get(k) for k in ('bowl1','bowl2','bowl3')]} bld {dict(Counter(str(s.get('kind', s.get('type', s)) if isinstance(s, dict) else s)[:20] for s in p['structures']))} tracks {p['research_tracks']}")
    before = p.get('vp', p.get('score'))
    if seat == SEAT and 'ActionPhase' in str(st['phase']):
        nfed = sum(1 for c in snap['candidates'] if c['action'].get('type') == 'FormFederation')
        if nfed:
            fed_chances[rnd] += 1
            if act.get('type') == 'FormFederation':
                fed_played[rnd] += 1
    env.step(row['decision_id'], row['index'])
    after = me().get('vp', me().get('score'))
    if after != before:
        vp_by[rnd][act.get('type') if seat == SEAT else '(other:' + str(act.get('type')) + ')'] += after - before
p = me()
print('end vp', p.get('vp', p.get('score')), 'res', {k: v for k, v in p['resources'].items() if k != 'power'}, [p['resources']['power'].get(k) for k in ('bowl1','bowl2','bowl3')], 'bld', dict(Counter(str(s.get('kind', s.get('type', s)) if isinstance(s, dict) else s)[:20] for s in p['structures'])), 'tracks', p['research_tracks'], 'feds', len(p['federation_tokens']))
for r in sorted(vp_by):
    print(f"R{r} vp", dict(vp_by[r]), 'fed menus', fed_chances[r], 'formed', fed_played[r])
