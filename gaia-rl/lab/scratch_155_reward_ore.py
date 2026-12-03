"""155, read only: the decisions where fed_tokens keeps ore -> token (E499), and whether only the 2-token reward passes then.  Ranking top
with ore -> token as E494 had it (closed while any federation passes) and now.
  scratch_155_reward_ore.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
from current_actions.conservation import blocked
from four_factions.preparation import Policies, PolicyCache, best_index


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'token') if a.get(k) not in (None, ''))


env, facs, other = Environment(result['seed'], 2000), result['factions'], tp._other_rewards
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st, seat = snap['state'], snap.get('player')
    if seat is not None and st['round'] >= 1 and row['chosen']['action'].get('type') != 'ChargePower':
        act = [c['action'] for c in snap['candidates']]
        block, keep = tp._fed_tokens_out(st, seat, snap['candidates'])
        feds = [j for j, a in enumerate(act) if a.get('type') == 'FormFederation']
        if keep or feds:
            ranks = []
            for old in (True, False):
                tp._fed_tokens_cache.clear()
                tp._other_rewards = (lambda s, f: f) if old else other
                ranks.append(Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap))
            tp._other_rewards = other
            live = [{j for j, a in enumerate(act) if tp._free_kind(a, 'OreToPower') and not blocked(r[j])} for r in ranks]
            rewards = sorted({json.dumps(act[j]['token']) for j in feds if not blocked(ranks[1][j])})
            tops = [short(act[best_index(r, range(len(r)))]) for r in ranks]
            print(f"row{i} {facs[seat]} R{st['round']} tokens {tp._power_tokens(st['players'][seat])} ore {st['players'][seat]['resources']['ore']} "
                  f"feds {len(feds)} blocked {len(block & set(feds))} live rewards {rewards} | ore->token live {len(live[0])} -> {len(live[1])} | "
                  f"played {short(row['chosen']['action'])[:60]} | top {tops[0][:90]}{' -> '+tops[1][:90] if tops[0] != tops[1] else ''}")
    env.step(row['decision_id'], row['index'])
