"""E919: on the reconstructed pre-burn state of a dump, what does the frozen coach's burn proof promise
(fixed._burn_uses + fixed._burn_funding_routes), and which of the promised moves does pa_first block after the burn?

  usage: scratch_226_burnroute.py DUMP.json.gz RUN_DIR ARM
"""
import copy
import gzip
import json
import os
import sys
from importlib import import_module
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools')]
dump_path, run_dir, arm = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
dump = json.load(gzip.open(dump_path))
manifest = json.loads((run_dir/'manifest.json').read_text())
spec = manifest['teachers'][arm]
sys.path.insert(0, spec['source'])
clock_spec = dict(manifest['clock'])
if clock_spec.pop('fast_copy', False):
    import fast_teacher
    fast_teacher.install()
from gaia_rl import Environment  # noqa: E402
from faction_teachers.clock import AdaptiveClock  # noqa: E402
comparisons = clock_spec.pop('comparisons', None)
clock_spec.pop('preset', None)
if spec.get('comparisons') is not None:
    comparisons = spec['comparisons']
import budget_teacher  # noqa: E402
budget_teacher.install(comparisons, max_seconds=spec.get('max_seconds'))
clock = AdaptiveClock(**clock_spec)
module, _, attribute = spec['factory'].partition(':')
teacher = getattr(import_module(module), attribute)(
    'x', target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds, adaptive_clock=clock, **spec['kwargs'])
import bgg_openings.fixed as fixed  # noqa: E402
import teacher_patches as tp  # noqa: E402
import owner_bans as ob  # noqa: E402
from current_actions.conservation import identity  # noqa: E402

post = dump['current']['state']
seat = int(dump['player'])
fixed.TARGETS['BalTaks'] = tp.academy_target('BalTaks')
print('target', fixed.TARGETS['BalTaks'], fixed.target_kind('BalTaks'))
res = post['players'][seat]['resources']
snap_post = json.loads(Environment.from_state_json(json.dumps(post), 2000).snapshot_json())
for k in (1, 2):
    pre = copy.deepcopy(post)
    pw = pre['players'][seat]['resources']['power']
    if pw['bowl3'] < k:
        continue
    pw['bowl2'] += 2*k
    pw['bowl3'] -= k
    env = Environment.from_state_json(json.dumps(pre), 2000)
    snap = json.loads(env.snapshot_json())
    burns = [i for i, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'BurnPower' and c['action'].get('count', 1) == k]
    if not burns:
        continue
    again = json.loads(env.fork(snap['decision_id'], burns[0]).snapshot_json())
    if again['state']['players'][seat]['resources'] != res or \
            [c['action'] for c in again['candidates']] != [c['action'] for c in snap_post['candidates']]:
        print('burn', k, 'reconstruction mismatch'); continue
    print('pre-burn burn', k, 'bowls', pw)
    i = burns[0]
    uses = fixed._burn_uses(env, snap, i)
    routes = fixed._burn_funding_routes(env, snap, i)
    print(' _burn_uses (new main power spends):', sorted(uses))
    print(' funding routes:', {('POST' if key == identity(again) else key[:12]): sorted(v) for key, v in routes.items()})
    promised = uses | routes.get(identity(again), set())
    live_pa = any(c['action'].get('type') == 'PowerAction' for c in again['candidates'])
    for c in again['candidates']:
        if identity(c['action']) in promised:
            print('  promised', c['action'], '| pa_first ok:', ob.pa_first_ok(again['state'], seat, c['action'], live_pa))
    # E919 check (4ff2f76): (3) burn_needless on the pre-burn menu, (1) pa_first with the coach's restriction
    from current_actions.conservation import blocked
    open_pre = [(0.0, 'x')]*len(snap['candidates'])
    for on in (False, True):
        tp._guide['burn_route_r1'] = on
        out = tp.burn_needless_scores(env, snap, open_pre)
        print(' switch', on, '| burn_needless blocks burn', k, ':', blocked(out[i]))
        env_post = Environment.from_state_json(json.dumps(post), 2000)
        sp = json.loads(env_post.snapshot_json())
        coach = [(0.0, 'x') if identity(c['action']) in promised else (-1e12, 'conservation blocked: complete verified power spend')
                 for c in sp['candidates']]
        after_pa = ob.pa_first_scores(env_post, sp, coach)
        print('  pa_first open after coach restriction:', [sp['candidates'][j]['action'] for j in range(len(coach)) if not blocked(after_pa[j])])
    tp._guide['burn_route_r1'] = False
    core = fixed.target_kind('BalTaks')
    print(' core', core, 'structures', [s['kind'] for s in snap['state']['players'][seat]['structures']])
    for g, c in enumerate(snap['candidates']):
        if c['action'].get('kind') == 'GaiaformerToQic':
            b = env.fork(snap['decision_id'], g)
            s2 = json.loads(b.snapshot_json())
            print('  after G->Q player', s2['player'], 'free', sorted({(x['action'].get('kind'), x['action'].get('count')) for x in s2['candidates'] if x['action']['type'] == 'FreeAction'}))
            for q, c2 in enumerate(s2['candidates']):
                if c2['action'].get('kind') == 'QicToOre':
                    s3 = json.loads(b.fork(s2['decision_id'], q).snapshot_json())
                    print('   after', c2['action'], 'ore', s3['state']['players'][seat]['resources']['ore'], 'upgrades', [x['action'].get('to') for x in s3['candidates'] if x['action']['type'] == 'Upgrade'][:3])
    break
