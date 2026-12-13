"""183r (E683): replay the 183 games in the lab engine. Per seat: federations formed (R1-6) with bowls/tokens right after,
decisions while the seat holds exactly 2 federations (legal FormFederation count, cheapest, what was played), end tokens.
A game whose replay leaves the log keeps none of its records and goes to errors.

  {python} lab/scratch_183r_fed3.py --out /tmp/183r.json [--engine PATH]"""
import argparse, gzip, json, os, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def bowls_of(pw):
    # bowl1+bowl2+bowl3, plus the Taklons brainstone when it sits in a bowl (not in the gaia area)
    return pw['bowl1'] + pw['bowl2'] + pw['bowl3'] + (1 if pw.get('brainstone') not in (None, 'Gaia', 'gaia', 'GaiaArea') else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', default=str(ROOT/'runs/lab-183-allrules-fed3-observe'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--jobs', default='1')        # accepted for the lab template, unused (serial replay)
    ap.add_argument('--engine', default=None)
    args = ap.parse_args()
    if args.engine and Path(args.engine).exists():
        sys.path.insert(0, str(args.engine))
    from gaia_rl import Environment
    import gaia_rl
    print('engine', gaia_rl.__file__, flush=True)
    fed_events, at_two, end_state, errors, games = [], [], [], [], 0
    formed_dist = Counter()
    for g in sorted(Path(args.run).glob('pair-*/game-*')):
        res = json.loads((g/'result.json').read_text())
        if not res.get('complete'):
            continue
        gname = str(g.relative_to(args.run))
        env = Environment(res['seed'], 2000)
        rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
        marks = (len(fed_events), len(at_two), len(end_state))
        formed = defaultdict(int)
        try:
            for row in rows:
                snap = json.loads(env.snapshot_json())
                seat = snap.get('player')
                act = snap['candidates'][row['index']]['action']
                logged = (row.get('chosen') or {}).get('action')
                if json.dumps(act, sort_keys=True) != json.dumps(logged, sort_keys=True):
                    raise RuntimeError(f"step {row['step']}: replayed {json.dumps(act, sort_keys=True)[:80]} != logged {json.dumps(logged, sort_keys=True)[:80]}")
                state = snap['state']
                played = act.get('type')
                if seat is not None and 'ActionPhase' in str(state['phase']) and formed[seat] == 2:
                    feds = [c['action'] for c in snap['candidates'] if c['action'].get('type') == 'FormFederation']
                    at_two.append({'game': gname, 'step': row['step'], 'round': state['round'], 'seat': seat,
                                   'faction': state['players'][seat]['faction'], 'n_legal_fed': len(feds),
                                   'min_satellites': min((len(a.get('satellite_hexes', [])) for a in feds), default=None),
                                   'played': played, 'played_fed': played == 'FormFederation'})
                env.step(row['decision_id'], row['index'])
                if played == 'FormFederation' and seat is not None:
                    formed[seat] += 1
                    p = json.loads(env.snapshot_json())['state']['players'][seat]
                    pw = p['resources']['power']
                    fed_events.append({'game': gname, 'step': row['step'], 'round': state['round'], 'seat': seat,
                                       'faction': p['faction'], 'fed_index': formed[seat], 'bowls': bowls_of(pw),
                                       'power': pw, 'federation_tokens': p['federation_tokens'],
                                       'n_tokens': len(p['federation_tokens'])})
            last = json.loads(env.snapshot_json())['state']
            for seat in range(len(res['factions'])):
                p = last['players'][seat]
                pw = p['resources']['power']
                end_state.append({'game': gname, 'seat': seat, 'faction': p['faction'], 'federations': formed[seat],
                                  'federation_tokens': p['federation_tokens'], 'bowls': bowls_of(pw), 'power': pw})
                formed_dist[formed[seat]] += 1
            for r in at_two[marks[1]:]:
                r['final_feds'] = formed[r['seat']]
            games += 1
        except Exception as e:        # record and go on; a failed game is reported, not hidden
            del fed_events[marks[0]:], at_two[marks[1]:], end_state[marks[2]:]
            errors.append({'game': gname, 'error': repr(e)[:200]})
            print('error', g, e, flush=True)
    # summary
    def two_block(recs):
        legal = [r for r in recs if r['n_legal_fed'] > 0]
        return {'seats_ever_two': len({(r['game'], r['seat']) for r in recs}),
                'seats_with_legal_fed': len({(r['game'], r['seat']) for r in legal}),
                'decisions_with_legal_fed': len(legal), 'played_fed': sum(r['played_fed'] for r in legal),
                'played_instead': dict(Counter(r['played'] for r in legal if not r['played_fed'])),
                'legal_by_round': dict(sorted(Counter(r['round'] for r in legal).items()))}
    stayed = [r for r in at_two if r['final_feds'] == 2]
    reached3 = [r for r in at_two if r['final_feds'] >= 3]
    last_chance = {}
    for r in stayed:
        if r['n_legal_fed'] > 0:
            last_chance[(r['game'], r['seat'])] = r      # at_two is in step order, so the last one wins
    stayed_last_chance = [{k: r[k] for k in ('game', 'step', 'round', 'seat', 'faction', 'n_legal_fed', 'min_satellites', 'played')}
                          for r in last_chance.values()]
    by_idx = {}
    for i in sorted({e['fed_index'] for e in fed_events}):
        es = [e for e in fed_events if e['fed_index'] == i]
        by_idx[i] = {'formed': len(es), 'bowls_lt2': sum(e['bowls'] < 2 for e in es)}
    summary = {
        'games_replayed': games, 'errors': len(errors),
        'federations_formed_per_seat': dict(sorted(formed_dist.items())),
        'total_federations': sum(k*v for k, v in formed_dist.items()),
        'at_two_stayed': two_block(stayed), 'at_two_reached3': two_block(reached3),
        'stayed_last_chance': stayed_last_chance,
        'fed_events_bowls_lt2': sum(e['bowls'] < 2 for e in fed_events), 'fed_events_bowls_lt2_by_fed_index': by_idx,
        'end_n_tokens': dict(sorted(Counter(len(e['federation_tokens']) for e in end_state).items())),
    }
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({'summary': summary, 'errors': errors, 'fed_events': fed_events, 'at_two': at_two,
                               'end_state': end_state}, ensure_ascii=False, indent=1, default=str))
    print(json.dumps(summary, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()
