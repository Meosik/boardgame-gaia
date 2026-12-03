"""Replay a game with the real ranking of one teacher factory (no guide overrides) and check form_tokens (E477), read only:
  every ActionPhase decision whose candidates include a token formation is ranked once; each such candidate is checked
  against an independent form_tokens rule (round >= 6, or bowls 1-3 + brainstone in Area1-3 minus the Gaia cost < 2);
  forbidden but not blocked, allowed but blocked by form_tokens, and every played forbidden formation are printed.
  scratch_154_formtokens_default.py <game dir> <factory name suffix>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def forbidden(tp, st, seat):
    if (st.get('round') or 0) >= 6:
        return True
    player = st['players'][seat]
    power = player['resources']['power']
    tokens = sum(power.get(k) or 0 for k in ('bowl1', 'bowl2', 'bowl3'))
    tokens += power.get('brainstone') in ('Area1', 'Area2', 'Area3')
    return tokens-tp.FORM_TOKENS_COST[player['research_tracks']['gaia']] < 2


def main():
    game, suffix = Path(sys.argv[1]), sys.argv[2]
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    names = [n for n in dir(tp) if n.endswith(suffix)]
    assert len(names) == 1, names
    print('factory', names[0])
    getattr(tp, names[0])(result['seed'], bgg_openings=True, shared_factions=True)
    print('form_tokens flag', tp._guide.get('form_tokens'))
    from four_factions.preparation import Policies, PolicyCache
    env, facs, count = Environment(result['seed'], 2000), result['factions'], Counter()
    pol = Policies({}, cache=PolicyCache(), shared_factions=True)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if seat is not None and 'ActionPhase' in str(st['phase']):
            cands = snap['candidates']
            idx = [j for j, c in enumerate(cands) if isinstance(c['action'], dict) and c['action'].get('type') in tp.FORM_TOKENS_TYPES]
            if idx:
                scores = pol.rank(env, snap)
                who, bad = facs[seat], forbidden(tp, st, seat)
                count['decisions checked'] += 1
                for j in idx:
                    blk = blocked(scores[j])
                    why = str(scores[j][1]) if blk else ''
                    if bad:
                        count['forbidden candidates'] += 1
                        if not blk:
                            count['forbidden NOT blocked'] += 1
                            print(f"UNBLOCKED row{i} {who} R{st['round']} {cands[j]['action'].get('coord')}")
                    elif blk and 'form_tokens' in why:
                        count['allowed but blocked by form_tokens'] += 1
                        print(f"WRONGBLOCK row{i} {who} R{st['round']} {cands[j]['action'].get('coord')}")
                played = row['chosen']['action']
                if played.get('type') in tp.FORM_TOKENS_TYPES and bad:
                    count['played forbidden'] += 1
                    count['played forbidden, blocked'] += bool(blocked(scores[row['index']]))
                    print(f"PLAYED-FORBIDDEN row{i} {who} R{st['round']} blocked={bool(blocked(scores[row['index']]))}")
        env.step(row['decision_id'], row['index'])
    for key in sorted(count):
        print(key, count[key])


main()
