"""155 (E490): starting mines and boosters, round-1 actions of every seat with the plan that won, opening needs at the booster pick
and the first action, credits / ore that came in between rounds, research steps on the Gaia track, credit-path tasks, Itars institute.
Engine replay only, read only.
  scratch_155_review.py <game dir> [needs]     (needs = also the opening needs, only for a game played with them)
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    to = a.get('to')
    tile = a.get('tech_tile_choice') or a.get('choice') or {}
    return ' '.join(str(x) for x in (a.get('type'), a.get('kind'), a.get('id'), a.get('track'), a.get('coord'), to, a.get('booster_id'),
                                     tile.get('tile') if isinstance(tile, dict) else None) if x not in (None, ''))


def main():
    game, needs = Path(sys.argv[1]), len(sys.argv) > 2
    result = json.loads((game/'result.json').read_text())
    from gaia_rl import Environment
    tp = None
    if needs:
        import teacher_patches as tp
        getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_creditpaths')))(result['seed'], bgg_openings=True, shared_factions=True)
    env, facs = Environment(result['seed'], 2000), result['factions']
    start, left, seen, credit, pi = {}, {}, set(), [], []
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        a = snap['candidates'][row['index']]['action']
        if 'ActionPhase' in str(st['phase']):
            for s, p in enumerate(st['players']):
                h = p['resources']['credits'], p['resources']['ore']
                start.setdefault((s, st['round']), h)
                left[s, st['round']] = h
        if any('credit-path' in str(c.get('goal')) for c in row.get('compared') or []):
            credit.append((i, facs[seat], row['selected']))
        if 'PlanetaryInstitute' in str(a.get('to')) or 'Ability' in str(a.get('type')) or 'Itars' in str(a.get('type')):
            pi.append((i, facs[seat], st['round'], short(a)))
        if seat is not None and st['round'] <= 1:
            p = st['players'][seat]
            r, w = p['resources'], p['resources']['power']
            print(f"row{i} {facs[seat]} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} | {short(a)} | {row['selected']}")
            stage = 'booster' if a.get('type') == 'SelectStartingBooster' else 'action' if 'ActionPhase' in str(st['phase']) else None
            if needs and stage and (seat, stage) not in seen:
                seen.add((seat, stage))
                labels = tp.guide_opening_labels(p['faction'], snap)
                print('    needs', {x: tp.opening_need_missing(snap, x) for x in labels}, 'order', labels)
        before = [p['research_tracks']['gaia'] for p in st['players']]
        env.step(row['decision_id'], row['index'])
        after = json.loads(env.snapshot_json())['state']
        for s, p in enumerate(after['players']):
            if p['research_tracks']['gaia'] != before[s]:
                print(f"    gaia track {facs[s]} R{st['round']} row{i} {before[s]} -> {p['research_tracks']['gaia']} by {short(a)}")
    for s, f in enumerate(facs):
        gain = [(start[s, r][0]-left[s, r-1][0], start[s, r][1]-left[s, r-1][1]) for r in range(2, 7)]
        print(f, 'between rounds R2-R6 credits', [g[0] for g in gain], sum(g[0] for g in gain), 'ore', [g[1] for g in gain], sum(g[1] for g in gain))
    print('credit-path compared', credit)
    print('institutes / abilities', pi)


main()
