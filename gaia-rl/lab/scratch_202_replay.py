"""202: replay the game. (1) every research step: track levels before, guide tracks, legal guide-track research
candidates at that decision (leak vs exception). (2) resources at each pass and at game end. (3) economy tile side.
Args: run name."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
os.environ['GAIA_RESOURCE_BALANCE'] = '1'
sys.path.insert(0, 'gaia-rl')
from importlib import import_module
from gaia_rl import Environment
from tools.teacher_ab import resolve_teacher

SPEC = resolve_teacher('gaia-rl/tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json')
os.environ.update(SPEC['env'])
sys.path.insert(0, SPEC['source'])
_m, _, _a = SPEC['factory'].partition(':')
_teacher = getattr(import_module(_m), _a)('gimt-quartet-729', target_seconds=1, maximum_seconds=1, **SPEC['kwargs'])
import teacher_patches as tp
from research_plans.teacher import research_track

name = sys.argv[1] if len(sys.argv) > 1 else 'lab-202-gimt-sourcetracks-one-game'
g = sorted((Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs') / name).glob('pair-*/game-*'))[0]
res = json.loads((g / 'result.json').read_text())
fac = res['factions']
env = Environment(res['seed'], 2000)
rows = [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
KEY = {'Terraforming': 'terraforming', 'Navigation': 'navigation', 'ArtificialIntelligence': 'ai',
       'GaiaProject': 'gaia', 'Economy': 'economy', 'Science': 'science'}


def kinds(p):
    st = p['structures'].values() if isinstance(p['structures'], dict) else p['structures']
    return dict(collections.Counter(str(s.get('kind') or s.get('structure') or s)[:12] if isinstance(s, dict) else str(s) for s in st))


def res_s(p):
    r = p['resources']
    pw = r['power']
    return f"c{r['credits']} o{r['ore']} k{r['knowledge']} q{r['qic']} pw{pw['bowl1']}/{pw['bowl2']}/{pw['bowl3']}"


first = True
for r in rows:
    snap = json.loads(env.snapshot_json())
    s = snap['state']
    if first:
        rb = s.get('research_board') or {}
        print('economy side', {k: v for k, v in rb.items() if 'side' in k} if isinstance(rb, dict) else rb)
        first = False
    a = (r.get('chosen') or {}).get('action') or {}
    p = s['players'][r['seat']]
    tr = a.get('track')
    if tr and r['round'] >= 1:
        lv = p['research_tracks']
        caps = tp._track_caps(p, state=s)
        if fac[r['seat']] == 'Moweyds':
            import moweyds_rules
            print('      MW', moweyds_rules.guide_tracks(p), tp._faction_tracks(p), caps,
                  [x.get('kind') for x in p['structures']])
        guide = tuple(t for t in dict.fromkeys(tuple(tp._faction_tracks(p)) + tuple(tp.prune_tracks(p, s, r['seat'])))
                      if p['research_tracks'].get(t, 0) < caps.get(t, 5))
        cands = [c['action'] for c in snap.get('candidates', [])]
        same = [c for c in cands if c.get('type') == a.get('type')]
        gt = sorted({KEY.get(c.get('track'), c.get('track')) for c in same if KEY.get(c.get('track')) in guide})
        mark = 'ok' if KEY.get(tr) in guide else ('EXC' if not gt else 'LEAK')
        if mark == 'LEAK':
            br = {k[:40]: v for k, v in (r.get('blocked_reasons') or {}).items()}
            print('      blocked', br, 'hits', r.get('switch_hits'))
        lvs = ' '.join(f"{k[:3]}{v}" for k, v in lv.items())
        print(f"R{r['round']} s{r['step']:>3} {fac[r['seat']][:8]:8} {a.get('type')[:16]:16} {tr[:8]:8} {mark:4} "
              f"lv[{lvs}] guide{tuple(x[:3] for x in guide)} guide-cands{gt} st{kinds(p)}")
    env.step(r['decision_id'], r['index'])
    if a.get('type') == 'Pass':
        q = json.loads(env.snapshot_json())['state']['players'][r['seat']]
        print(f"   R{r['round']} pass {fac[r['seat']][:8]:8} {res_s(q)}")
end = json.loads(env.snapshot_json())['state']
for i, q in enumerate(end['players']):
    print('END', fac[i], res_s(q), 'tracks', q['research_tracks'], 'buildings', len(q['structures']), kinds(q))
