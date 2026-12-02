"""154 replay with the real ranking of the ..._formerqic_tsfirst factory (Policies.rank): every decision where a federation
is open - does fed_ts_first fire, what leads, how long does the rule take. Rank only, no rollouts, read only.
  scratch_154_tsfirst_check.py <game dir>
"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    name = next(n for n in dir(tp) if n.endswith('_formerqic_tsfirst'))
    getattr(tp, name)(result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    facs = result['factions']
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        feds = [j for j, c in enumerate(snap['candidates']) if c['action'].get('type') == 'FormFederation']
        if feds and snap.get('player') is not None:
            # the ranking without the last wrapper is what the rule receives: prune + formed_mine on a flat ranking
            flat = [(0.0, 'flat')]*len(snap['candidates'])
            before = tp.formed_mine_scores(env, snap, tp.prune_scores(env, snap, flat))
            start = time.monotonic()
            after = tp.fed_ts_first_scores(env, snap, before)
            took = time.monotonic()-start
            if after is not before:
                lead = max((j for j in range(len(after)) if not blocked(after[j])), key=lambda j: after[j][0])
                t0 = time.monotonic()
                sub = tp._after_upgrade(env, snap, lead, min(v for j, v in tp._fed_shapes(snap).items() if not blocked(before[j]))[1])
                t1 = time.monotonic()
                out = tp.prune_indices(sub)
                t2 = time.monotonic()
                shapes = tp._fed_shapes(sub)
                print(f"   now {min(v for j, v in tp._fed_shapes(snap).items() if not blocked(before[j]))} -> after the upgrade "
                      f"{min(v for j, v in shapes.items() if j not in out)} (buildings, satellites, mines); "
                      f"fork+state {t1-t0:.2f}s prune {t2-t1:.2f}s feds {len(shapes)}")
                t3 = time.monotonic()
                tp.fed_ts_first_scores(env, snap, before)
                print(f"   second call {time.monotonic()-t3:.3f}s")
            live = [j for j in range(len(after)) if not blocked(after[j])]
            best = max(live, key=lambda j: after[j][0])
            print(f"row{i} {facs[snap['player']]} R{row['round']} feds {len(feds)} live before {sum(not blocked(before[j]) for j in feds)} "
                  f"after {sum(not blocked(after[j]) for j in feds)} | fired {after is not before} {took:.2f}s | "
                  f"{'lead ' + json.dumps(snap['candidates'][best]['action']) if after is not before else ''} | played {row['chosen']['action'].get('type')}")
        env.step(row['decision_id'], row['index'])


main()
