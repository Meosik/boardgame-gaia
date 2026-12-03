"""154 (E487): (1) opening_needs per seat at the starting-booster pick and the first round-1 action: needs missing per opening,
order off -> on, boosters off -> on; (2) the top candidates of the Itars institute tile choices.  Read only, no rollouts.
  scratch_154_opening_needs_check.py <game dir>
"""
import gzip
import json
import os
import sys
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
    getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_openingneeds')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env = Environment(result['seed'], 2000)
    seen, last = set(), {}
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, actor = snap['state'], snap.get('player')
        if i > 179:
            break
        if actor is not None and st['round'] <= 1:
            p = st['players'][actor]
            kinds = {c['action'].get('type') for c in snap['candidates']}
            stage = 'booster' if 'SelectStartingBooster' in kinds else 'action' if 'ActionPhase' in st['phase'] else None
            if stage and (actor, stage) not in seen:
                seen.add((actor, stage))
                faction = p['faction']
                tp._guide['opening_needs'] = False
                off = tp.guide_opening_labels(faction, snap)
                picks = [c['action']['booster_id'] for c in snap['candidates'] if c['action'].get('type') == 'SelectStartingBooster']
                top_off = sorted(picks, key=lambda b: tp.booster_tier_key(snap, b), reverse=True)
                tp._guide['opening_needs'] = True
                on = tp.guide_opening_labels(faction, snap)
                top_on = sorted(picks, key=lambda b: tp.booster_tier_key(snap, b), reverse=True)
                print(f"== row{i} {faction} {stage} booster {p.get('booster')} played {snap['candidates'][row['index']]['action'].get('booster_id', '')}")
                print('   missing', {label: tp.opening_need_missing(snap, label) for label in off})
                print('   order off', off, '\n   order on ', on)
                if picks:
                    print('   boosters off', top_off, 'on', top_on)
            if stage == 'action':       # does a need change during round 1?
                missing = {label: tp.opening_need_missing(snap, label) for label in tp.OPENING_NEEDS.get(p['faction'], {})}
                if last.setdefault(actor, missing) != missing:
                    print(f"!! row{i} {p['faction']} needs changed {last[actor]} -> {missing}")
                    last[actor] = missing
        if i in (71, 145, 179):
            p = st['players'][actor]
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            order = sorted(range(len(scores)), key=lambda j: (blocked(scores[j]), -scores[j][0], j))[:3]
            print(f"== row{i} tile of round {st['round']+1} short of credits {tp._credits_short_next(st, p)} order "
                  f"{[sorted(g) for g in tp.itars_ability_order(st, p)]}")
            coords = {c['action']['choice'].get('bonus_build_coord') for c in snap['candidates']
                      if isinstance(c['action'].get('choice'), dict)} - {None}
            for c in sorted(coords):
                kind = st['board']['hexes'][c]['planet']['planet_type']
                print('   free mine', c, kind, 'steps', tp._terraform_steps(st, p, kind))
            for j in order:
                c = snap['candidates'][j]['action'].get('choice') or {}
                print('  ', c.get('tile'), c.get('advance_track'), c.get('bonus_build_coord'), round(scores[j][0], 2))
        env.step(row['decision_id'], row['index'])


main()
