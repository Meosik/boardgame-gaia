"""155, the check fixed in round-plan-design.md 「다음 확인」 (E509 debate 1/1): one queue per direction against the line really played, both to the end
of the round, valued by the teacher's own leaf. Read only: no rollout search, no teacher change.

Fixed before any value was seen:
- opponents (and every charge of ours) follow the teacher's quick ranking, first place, in both lines; the recorded opponent moves are not used;
- every move of a queue must be unblocked by the teacher's ranking where it is played (today's factory of 155 + fed_next, empty memory);
- after the queue, and after the real moves without the final pass, our own seat goes on with the same first-place policy until the round ends.
  'real exact' (the recorded pass as well) is printed as a second number only;
- the engine pays income inside the last pass, so the value is taken at the first state of the next round, in both lines (not before income);
- a line with an impossible or blocked step is left out of the count. Queue order: shared slots first, or as found if that order breaks.

  scratch_155_queue_value.py [beam] [seconds of search per position] [only row]
"""
import gzip
import json
import os
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools'), str(ROOT/'lab')]
import scratch_155_queues as q  # noqa: E402


class Teacher:
    def __init__(self, seed):
        import teacher_patches as tp
        getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(seed, bgg_openings=True, shared_factions=True)
        import four_factions.preparation as p
        from current_actions.conservation import blocked
        self.tp, self.p, self.blocked, self.ranks, self.seconds = tp, p, blocked, 0, 0.0

    def policies(self):
        return self.p.Policies({}, cache=self.p.PolicyCache(), shared_factions=True)

    def rank(self, pol, env, s):
        began = time.time()
        scores = pol.rank(env, s)
        self.ranks += 1
        self.seconds += time.time()-began
        return scores

    def value(self, s, me, root):
        self.tp._charge['active'] = True
        try:
            return self.p.leaf_value(s, me, root)
        finally:
            self.tp._charge['active'] = False

    def allowed(self, env, actions):
        """The reason of the first blocked action of one step (conversions, main action), or None."""
        pol = self.policies()
        for a in actions:
            s = q.snap(env)
            i = find(s, a)
            if i is None:
                return 'impossible'
            score = self.rank(pol, env, s)[i]
            if self.blocked(score):
                return str(score[1]).replace('conservation blocked: ', '')[:70]
            env = env.fork(s['decision_id'], i)
        return None


def find(s, a):
    return next((i for i, c in enumerate(s['candidates']) if q.dump(c['action']) == q.dump(a)), None)


def search(t, env, me, rnd, beam, seconds, why):
    """As q.search, but a state enters the beam (and its set counts) only if the step to it is not blocked by the teacher."""
    began = time.time()
    e0, s0 = q.settle(env, me, rnd)
    base, fed0 = q.sites(s0['state']['players'][me]), q.feds(s0['state']['players'][me])
    found, seen, layer, cut = {}, {q.key(s0, me)}, [(e0, s0, [])], False
    for _ in range(9):
        groups = defaultdict(list)
        for env1, s, path in layer:
            if time.time()-began > seconds:
                cut = True
                break
            for conv, a, child in q.steps(env1, s):
                got = q.settle(child, me, rnd)
                if got is None:
                    continue
                e, u = got
                p, before = u['state']['players'][me], s['state']['players'][me]
                if a['type'] == 'ResearchAdvance' and a['track'] in ('Economy', 'Science', 'GaiaProject') \
                        and p['resources']['power'] == before['resources']['power']:
                    continue
                k = q.key(u, me)
                if k in seen:
                    continue
                r = p['resources']
                wealth = 3*r['ore']+r['credits']+3*r['qic']+2*r['knowledge']+2*r['power']['bowl3']+r['power']['bowl2']
                groups[q.dump(sorted(Counter(q.sites(p).values()).items())), q.feds(p)].append((-wealth, k, env1, e, u, path, conv+[a]))
        for g in groups.values():
            g.sort(key=lambda x: x[0])
        layer, depth = [], 0
        while len(layer) < beam and any(depth < len(g) for g in groups.values()):
            for g in groups.values():
                if depth >= len(g) or len(layer) >= beam:
                    continue
                _, k, env1, e, u, path, macro = g[depth]
                if k in seen:
                    continue
                if time.time()-began > seconds:
                    return found, base, True
                bad = t.allowed(env1, macro)
                if bad:
                    why[bad] += 1
                    continue
                seen.add(k)
                layer.append((e, u, path+[macro]))
                p = u['state']['players'][me]
                new = tuple(sorted((h, x) for h, x in q.sites(p).items() if base.get(h) != x))
                if new or q.feds(p) > fed0:
                    found.setdefault((new, q.feds(p)-fed0), path+[macro])
            depth += 1
        cut = cut or len(layer) >= beam
        if not layer:
            break
    return found, base, cut


def line(t, env, me, rnd, macros, root, exact):
    """Plays the steps, then the policy, to the first state of the next round. (value, end player, moves) or (None, reason, moves)."""
    macros, pols, moves = [list(m) for m in macros], t.policies(), []
    for _ in range(400):
        s = q.snap(env)
        if s['state']['round'] != rnd or not s['candidates']:
            return t.value(s, me, root), s['state']['players'][me], moves
        kinds = {c['action']['type'] for c in s['candidates']}
        if s['player'] == me and macros and not kinds & {'ChargePower', 'ChooseIncomeOrder'}:
            macro = macros.pop(0)
            if not exact:
                macro = fit(env, s, macro)
                if macro is None:
                    return None, 'impossible', moves
            for a in macro:
                s = q.snap(env)
                i = find(s, a)
                if i is None:
                    return None, 'impossible '+q.short(a), moves
                score = t.rank(pols, env, s)[i]
                if t.blocked(score):
                    return None, f'blocked {q.short(a)}: '+str(score[1]).replace('conservation blocked: ', '')[:70], moves
                moves.append(q.short(a))
                env = env.fork(s['decision_id'], i)
            continue
        scores = t.rank(pols, env, s)
        i = t.p.best_index(scores, range(len(scores)))
        if i is None:
            return None, 'no eligible move', moves
        if s['player'] == me and 'ChargePower' not in kinds:
            moves.append('~'+q.short(s['candidates'][i]['action']))
        env = env.fork(s['decision_id'], i)
    return None, 'too long', moves


def fit(env, s, macro):
    """The step with as few of its conversions as it takes, or with other conversions, like q.do, but as a list of actions."""
    conv, main = macro[:-1], macro[-1]
    for mask in sorted(range(2**len(conv)), key=lambda m: m.bit_count()):
        e, acts = env, [c for n, c in enumerate(conv) if mask >> n & 1]+[main]
        for a in acts:
            u = q.snap(e)
            i = find(u, a)
            if i is None:
                e = None
                break
            e = e.fork(u['decision_id'], i)
        if e is not None:
            return acts
    return next((c+[m] for c, m, _ in q.steps(env, s) if q.dump(m) == q.dump(main)), None)


def position(job):
    row, beam, seconds = job
    began = time.time()
    rows = [json.loads(x) for x in gzip.open(q.GAME/'decisions.jsonl.gz', 'rt')]
    seed = json.loads((q.GAME/'result.json').read_text())['seed']
    t = Teacher(seed)
    env = q.Environment(seed, 2000)
    for r in rows[:row]:
        env.step(r['decision_id'], r['index'])
    s = q.snap(env)
    me, rnd = rows[row]['seat'], s['state']['round']
    assert s['player'] == me
    root = s['state']['players'][me]
    real, run = [], []
    for r in rows[row:]:
        a = r['chosen']['action']
        if r['round'] != rnd:
            break
        if r['seat'] != me or a['type'] in ('ChargePower', 'ChooseIncomeOrder'):
            continue
        run.append(a)
        if a['type'] != 'FreeAction':
            real.append(run)
            run = []
    base = q.sites(root)

    def show(name, got):
        value, end, moves = got
        if value is None:
            return f'  [{name}] LEFT OUT: {end} after {moves}'
        new = (tuple(sorted((h, k) for h, k in q.sites(end).items() if base.get(h) != k)), q.feds(end)-q.feds(root))
        r = end['resources']
        return (f'  [{name}] value {value:.1f}  {q.label(new, base)}  left o{r["ore"]} c{r["credits"]} k{r["knowledge"]} q{r["qic"]} vp {end["vp"]-root["vp"]:+d}: '
                + ' | '.join(moves))

    out = [f'\n### row {row} R{rnd} seat {me} {root["faction"]}  value now {t.value(s, me, root):.1f}']
    ours = line(t, env, me, rnd, [m for m in real if m[-1]['type'] != 'Pass'], root, True)
    out.append(show('real', ours))
    out.append(show('real exact, second number', line(t, env, me, rnd, real, root, True)))
    out.append(show('policy only, for scale', line(t, env, me, rnd, [], root, True)))
    why = Counter()
    found, base, cut = search(t, env, me, rnd, beam, seconds, why)
    out.append(f'  search: sets {len(found)} cut {cut}, steps refused by the rules {sum(why.values())} {why.most_common(4)}')
    done = {}
    for name, x in q.directions(found, base).items():
        if x in done:
            out.append(f'  [{name}] same queue as {done[x]}')
            continue
        done[x] = name
        got = line(t, env, me, rnd, q.slots_first(env, me, rnd, found[x]), root, False)
        if got[0] is None:
            got = line(t, env, me, rnd, found[x], root, False)
        out.append(show(name, got))
        if got[0] is not None and ours[0] is not None:
            out.append(f'      COUNTED {name} minus real {got[0]-ours[0]:+.1f}')
    out.append(f'  ranks {t.ranks} in {t.seconds:.0f}s, position {time.time()-began:.0f}s')
    return '\n'.join(out)


def main():
    beam = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    at = [int(sys.argv[3])] if len(sys.argv) > 3 else [61, 63, 64, 65, 85, 87, 89, 90]
    with Pool(min(4, len(at), os.cpu_count() or 1)) as pool:
        for text in pool.imap(position, [(r, beam, seconds) for r in at], chunksize=1):
            print(text, flush=True)


if __name__ == '__main__':
    main()
