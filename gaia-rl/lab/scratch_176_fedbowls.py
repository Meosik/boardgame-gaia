"""176 (E621 (ㄱ)): replay the 175 games in the lab engine; at every FormFederation read the seat's power bowls
and federation tokens right after it. The work-tree engine could not replay them (candidate index out of bounds).

  {python} lab/scratch_176_fedbowls.py --out runs/lab-176-fedbowls-replay-175/metrics.json"""
import argparse, gzip, json, os, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', default=str(ROOT/'runs/lab-175-current-vs-kindslots-4r'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--jobs', default='1')        # accepted for the lab template, unused (serial replay)
    args = ap.parse_args()
    from gaia_rl import Environment
    import gaia_rl
    print('engine', gaia_rl.__file__, flush=True)
    feds, errors, games = [], [], 0
    for g in sorted(Path(args.run).glob('pair-*/game-*')):
        res = json.loads((g/'result.json').read_text())
        if not res.get('complete'):
            continue
        env = Environment(res['seed'], 2000)
        rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
        mark = len(feds)        # a game whose replay leaves the log keeps none of its federations
        try:
            for row in rows:
                snap = json.loads(env.snapshot_json())
                seat = snap.get('player')
                act = snap['candidates'][row['index']]['action']
                logged = (row.get('chosen') or {}).get('action')
                if json.dumps(act, sort_keys=True) != json.dumps(logged, sort_keys=True):
                    raise RuntimeError(f"step {row['step']}: replayed {json.dumps(act, sort_keys=True)[:80]} != logged {json.dumps(logged, sort_keys=True)[:80]}")
                env.step(row['decision_id'], row['index'])
                if act.get('type') != 'FormFederation' or seat is None:
                    continue
                p = json.loads(env.snapshot_json())['state']['players'][seat]
                pw = p['resources']['power']
                feds.append({'game': str(g.relative_to(args.run)), 'step': row['step'], 'round': snap['state']['round'],
                             'seat': seat, 'faction': p['faction'], 'arm': 'A' if seat in res['a_seats'] else 'B',
                             'power': pw, 'fed_tokens': p['federation_tokens'], 'n_tokens': len(p['federation_tokens'])})
            games += 1
        except Exception as e:        # record and go on; a failed game is reported, not hidden
            del feds[mark:]
            errors.append({'game': str(g.relative_to(args.run)), 'error': repr(e)[:200]})
            print('error', g, e, flush=True)
    summary = {}
    for arm in 'AB':
        fs = [f for f in feds if f['arm'] == arm and 1 <= f['round'] <= 3]
        # bowl1+bowl2+bowl3, plus the Taklons brainstone when it sits in a bowl (not in the gaia area)
        bowls = [f['power']['bowl1'] + f['power']['bowl2'] + f['power']['bowl3']
                 + (1 if f['power'].get('brainstone') not in (None, 'Gaia', 'gaia', 'GaiaArea') else 0) for f in fs]
        summary[arm] = {'formed_r1_3': len(fs), 'bowl_tokens_after': bowls,
                        'under2': sum(b is not None and b < 2 for b in bowls),
                        'n_tokens_after': Counter(f['n_tokens'] for f in fs)}
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'games_replayed': games, 'errors': errors, 'summary': summary, 'federations': feds},
                              ensure_ascii=False, indent=1, default=str))
    print(json.dumps({'games_replayed': games, 'errors': len(errors), 'summary': summary}, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()
