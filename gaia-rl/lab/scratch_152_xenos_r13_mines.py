"""152 Xenos R1-R3 mine decisions: for every mine candidate, the satellites the R3-end layout would need for a
7-power group if that candidate had been built instead of the chosen one (others kept as played). Read only.

Satellites: groups = adjacent own buildings; group-to-group cost = 0-1 BFS through empty space (own buildings 0);
best = min over group subsets with power >= 7 of the MST weight (an estimate, not the engine's minimum).

  scratch_152_xenos_r13_mines.py <game dir> [faction]
"""
import gzip
import itertools
import json
import os
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def best_sats(tp, state, own):
    """own: {hex: power}. Minimum estimated satellites for a group of power >= 7 (99 = none)."""
    hexes = state['board']['hexes']
    ships = {str(c) for c in (state['board'].get('spaceship_tiles') or {}).values()}
    seeds = set(own)

    def room(c):
        cell = hexes.get(c)
        return cell is not None and not cell.get('planet') and not cell.get('structures') and c not in ships
    groups = []
    for h in own:
        if any(h in g for g in groups):
            continue
        g, st = {h}, [h]
        while st:
            for n in tp._hex_neighbors(st.pop()):
                if n in seeds and n not in g:
                    g.add(n)
                    st.append(n)
        groups.append(g)

    def bfs(src):
        dist, q = {h: 0 for h in src}, deque(src)
        while q:
            h = q.popleft()
            for n in tp._hex_neighbors(h):
                step = 0 if n in seeds else 1 if room(n) else None
                if step is None or dist.get(n, 99) <= dist[h] + step:
                    continue
                dist[n] = dist[h] + step
                (q.appendleft if step == 0 else q.append)(n)
        return dist
    reach = [bfs(g) for g in groups]
    cost = {(a, b): min((reach[a].get(h, 99) for h in groups[b]), default=99)
            for a in range(len(groups)) for b in range(len(groups)) if a < b}
    power = [sum(own[h] for h in g) for g in groups]
    best = 99
    for k in range(1, len(groups) + 1):
        for sub in itertools.combinations(range(len(groups)), k):
            if sum(power[i] for i in sub) < 7:
                continue
            parent = {i: i for i in sub}

            def root(x):
                while parent[x] != x:
                    x = parent[x]
                return x
            total, joined = 0, 1
            for c, a, b in sorted((cost[(a, b)], a, b) for a, b in itertools.combinations(sub, 2)):
                if c >= 99 or root(a) == root(b):
                    continue
                parent[root(a)] = root(b)
                total += c
                joined += 1
            if joined == len(sub):
                best = min(best, total)
    return best


def main():
    game = Path(sys.argv[1])
    want = sys.argv[2] if len(sys.argv) > 2 else 'Xenos'
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    seat_of = facs.index(want)
    decisions = []    # (row, round, chosen coord, [(coord, pruned, score)])
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if st['round'] > 3:
            break
        cands = snap['candidates']
        if seat == seat_of and 'ActionPhase' in str(st['phase']):
            ch = cands[row['index']]['action']
            if ch.get('coord') and 'Upgrade' not in str(ch.get('type')):
                pruned = tp.prune_indices(snap)
                scores = row.get('scores')
                opts = []
                for j, c in enumerate(cands):
                    a = c['action']
                    if isinstance(a, dict) and a.get('coord') and 'Upgrade' not in str(a.get('type')) \
                            and any(w in str(a.get('type')) for w in ('Build', 'Mine')):
                        sc = scores[j] if isinstance(scores, list) and j < len(scores) else None
                        opts.append((str(a['coord']), j in pruned, sc, a.get('type')))
                decisions.append((i, st['round'], str(ch['coord']), ch.get('type'), opts))
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    p = st['players'][seat_of]
    own = {str(s['hex']): tp._structure_power(s) for s in p['structures']}
    print(want, 'R4 start power', sum(own.values()), 'buildings', len(own), 'best sats', best_sats(tp, st, own),
          '| row keys', sorted(rows[0].keys()))
    for i, rnd, chosen, kind, opts in decisions:
        base = dict(own)
        pw = base.pop(chosen, 1)
        res = []
        for c, pruned, sc, t in opts:
            if c in base:
                continue
            alt = dict(base)
            alt[c] = pw
            res.append((best_sats(tp, st, alt), c, pruned, t))
        res.sort()
        mine = next((r for r in res if r[1] == chosen), None)
        n_unpruned = sum(1 for r in res if not r[2])
        print(f'row{i} R{rnd} {kind} chosen {chosen} -> sats {mine[0] if mine else "?"} | cands {len(res)} '
              f'(unpruned {n_unpruned}) | best {res[:4]}')


main()
