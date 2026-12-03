"""E524 on recorded games (ranking only, empty memory, read only): every decision with a federation open in rounds 1-5 - does fed_ts_spare put a
trading station before it, what was really played, and what stays outside (power the next federation can hold) both ways.
  scratch_157_ts_spare.py <game dir> [...]
"""
import gzip
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    s = ' '.join(str(a[k]) for k in ('type', 'kind', 'coord', 'to', 'track', 'id') if a.get(k) not in (None, ''))
    return s+(f" {len(a['hexes'])} buildings {len(a['satellite_hexes'])} satellites" if a['type'] == 'FormFederation' else '')


def main():
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from four_factions.preparation import Policies, PolicyCache
    factory, total = getattr(tp, next(n for n in dir(tp) if n.endswith('_labtwo_tsspare'))), Counter()
    inner = tp._fed_ts_spare
    note = {}

    def spare(snapshot, live, once, buildings, satellites):
        began = time.time()
        best = inner(snapshot, live, once, buildings, satellites)
        note['seconds'] = max(note.get('seconds', 0), time.time()-began)
        if best is not None:
            p = snapshot['state']['players'][snapshot['player']]
            a = min((snapshot['candidates'][i]['action'] for i, f in live.items() if f[0] == buildings), key=lambda a: len(a['satellite_hexes']))
            note['what'] = (f"now {buildings} buildings {satellites} satellites, next holds {tp._fed_spare_power(snapshot['state'], p, a['hexes'], a['satellite_hexes'])}"
                            f" -> station on {best[-1][0]}: {-0-best[1] if best[1] < 0 else best[1]} satellites, next holds {-best[0]}")
        return best
    tp._fed_ts_spare = spare
    for game in map(Path, sys.argv[1:]):
        result = json.loads((game/'result.json').read_text())
        factory(result['seed'], bgg_openings=True, shared_factions=True)
        facs, env, count, rows = result['factions'], Environment(result['seed'], 2000), Counter(), []
        rows = [json.loads(x) for x in gzip.open(game/'decisions.jsonl.gz', 'rt')]
        print('##', game.parts[-3])
        for i, row in enumerate(rows):
            s = json.loads(env.snapshot_json())
            st, seat, act = s['state'], s.get('player'), [c['action'] for c in s['candidates']]
            if seat is not None and 1 <= st['round'] <= 5 and any(a['type'] == 'FormFederation' for a in act):
                count['federation open'] += 1
                got = {}
                for on in (False, True):
                    tp._guide['fed_ts_spare'] = on
                    note.pop('what', None)
                    scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, s)
                    got[on] = next((j for j, x in enumerate(scores) if str(x[1]).startswith('fed_ts_first') and not blocked(x)), None)
                played = act[row['index']]
                count['old rule'] += got[False] is not None
                if got[True] is not None and got[False] is None:
                    count['new rule only'] += 1
                    count['new rule only, the federation was played'] += played['type'] == 'FormFederation'
                    r = st['players'][seat]['resources']
                    print(f"row{i} {facs[seat]} R{st['round']} formed {tp._federations_formed(st['players'][seat])} o{r['ore']} c{r['credits']} "
                          f"| {note.get('what')} | leads {short(act[got[True]])} | played {short(played)}")
            env.step(row['decision_id'], row['index'])
        print(dict(count))
        total += count
    print('all', dict(total), f"slowest {note.get('seconds', 0):.2f}s")


main()
