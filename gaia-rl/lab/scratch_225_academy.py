"""E917 follow-up: with and without the burn, can the dumped BalTaks seat reach the academy upgrade this turn (legal engine moves)?

Pre-burn state is reconstructed from the dump (bowl II +2k, bowl III -k for a burn of k) and checked: burning k again must give the
dump's resources and candidate list (codex memo). Then a depth-limited search over the seat's free actions (no teacher
restrictions, so nothing of the post-burn "verified spend" limit applies) looks for a legal Upgrade to the academy.

  usage: scratch_225_academy.py DUMP.json.gz [DUMP2 ...]
"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python')]
from gaia_rl import Environment  # noqa: E402


def is_academy(a):
    return a.get('type') == 'Upgrade' and any(w in str(a.get('to')) for w in ('Academy', 'Science', 'Qic'))


def load(state):
    env = Environment.from_state_json(json.dumps(state), 2000)
    return env, json.loads(env.snapshot_json())


def reach(env, snap, seat, depth, allow_burn, path=()):
    """Free-action sequences (<= depth) after which an academy upgrade is a legal candidate."""
    if snap['player'] != seat:
        return None
    for c in snap['candidates']:
        if is_academy(c['action']):
            return list(path) + [c['action']]
    if depth == 0:
        return None
    for i, c in enumerate(snap['candidates']):
        a = c['action']
        if a.get('type') != 'FreeAction' or (a.get('kind') == 'BurnPower' and not allow_burn):
            continue
        branch = env.fork(snap['decision_id'], i)
        found = reach(branch, json.loads(branch.snapshot_json()), seat, depth-1, allow_burn, path + (a,))
        if found:
            return found
    return None


for path in sys.argv[1:]:
    d = json.load(gzip.open(path))
    seat, post = int(d['player']), d['current']['state']
    res = post['players'][seat]['resources']
    print('==', Path(path).name, post['players'][seat]['faction'], 'post-burn', {k: res[k] for k in ('ore', 'credits', 'qic')}, res['power'])
    env_post, snap_post = load(post)
    pre_ok = None
    for k in (1, 2):
        pre = copy.deepcopy(post)
        pw = pre['players'][seat]['resources']['power']
        if pw['bowl3'] < k:
            continue
        pw['bowl2'] += 2*k
        pw['bowl3'] -= k
        try:
            env_pre, snap_pre = load(pre)
        except Exception as e:  # noqa: BLE001
            print(' burn', k, 'pre-state rejected', type(e).__name__)
            continue
        burns = [i for i, c in enumerate(snap_pre['candidates'])
                 if c['action'].get('kind') == 'BurnPower' and c['action'].get('count', 1) == k]
        if not burns:
            print(' burn', k, 'no BurnPower candidate'); continue
        b = env_pre.fork(snap_pre['decision_id'], burns[0])
        again = json.loads(b.snapshot_json())
        same_res = again['state']['players'][seat]['resources'] == res
        same_cands = [c['action'] for c in again['candidates']] == [c['action'] for c in snap_post['candidates']]
        print(' burn', k, 'reconstructed: re-burn resources match', same_res, '| candidates match', same_cands)
        if same_res and same_cands:
            pre_ok = (env_pre, snap_pre)
            break
    print(' post-burn (dump state), free actions depth 4:', reach(env_post, snap_post, seat, 4, True))
    if pre_ok:
        env_pre, snap_pre = pre_ok
        print(' pre-burn, no burn, depth 4:', reach(env_pre, snap_pre, seat, 4, False))
        print(' pre-burn, burn allowed, depth 5:', reach(env_pre, snap_pre, seat, 5, True))
