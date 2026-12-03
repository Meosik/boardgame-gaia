"""155: ore -> token per seat and round: decisions where it was legal, where the 155 rules left it live (prune_indices without fed_next), where
the rules of now do (with fed_next), times played (Xenos has its own ore -> bowl III).  And the BalTaks stock in round 3.
  scratch_155_ore_tokens.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
    env, facs = Environment(result['seed'], 2000), result['factions']
    book, most = defaultdict(lambda: [0, 0, 0, 0]), defaultdict(int)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        act = [c['action'] for c in snap['candidates']]
        a = act[row['index']]
        ore = {j for j, x in enumerate(act) if tp._free_kind(x, 'OreToPower')}
        if seat is not None:
            e = book[facs[seat], st['round']]
            if ore:
                e[0] += 1
                most[facs[seat], st['round']] = max(most[facs[seat], st['round']], st['players'][seat]['resources']['ore'])
                for k, on, left in ((1, False, 2), (2, True, 3)):
                    tp._guide['fed_next'], tp.FED_TOKENS_LEFT_MORE = on, left
                    tp._fed_tokens_cache.clear()
                    e[k] += bool(ore - tp.prune_indices(snap))
            e[3] += str(a.get('kind', '')).startswith('OreToPower')
            if facs[seat] == 'BalTaks' and st['round'] == 3 and a.get('type') != 'ChargePower':
                r, w = st['players'][seat]['resources'], st['players'][seat]['resources']['power']
                print(f"row{i} BalTaks o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} tokens {w['bowl1']+w['bowl2']+w['bowl3']} | "
                      + ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to') if a.get(k)))
        env.step(row['decision_id'], row['index'])
    for f in facs:
        print(f, {r: f'legal {book[f, r][0]} open155 {book[f, r][1]} open now {book[f, r][2]} played {book[f, r][3]} most ore {most[f, r]}' for r in range(1, 7)})


main()
