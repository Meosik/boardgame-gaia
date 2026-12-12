"""178: "plan keep" of the teacher's BASE root ranking for pondering on one's own next move.

Replays the 24 games of lab run 175 in the lab engine (like scratch_176_fedbowls.py: every replayed step is checked
against the logged chosen.action, a game that diverges is excluded and recorded in errors). For each seat's main-turn
decision D_t (ActionPhase, round 1-3, not a FreeAction) and the same seat's next main-turn decision D_{t+1} in the same
round it compares

  S_after = the state right after D_t is applied (before the other seats move), with THIS seat made the actor, and
  S_next  = the actual state at D_{t+1},

by the teacher's base root ranking (no rollouts): the first result published by four_factions.preparation.search -- the
'scores' of the decision logs' root ranking (budget_teacher._root_result) -- ordered by (-score[0], index), blocked
candidates dropped (the order parallel_search._planned_tasks uses for its 'root-i' goals). The teacher is built per arm
from the run manifest (factory + kwargs), one teacher per arm and game, observing every step (plan memory).
Limits are written to the output (memory_note, after_kind counts); nothing is timed.

  {python} lab/scratch_178_plan_keep.py --jobs 4 --out runs/lab-178-plan-keep-175/metrics.json
"""
import argparse, copy, gzip, json, math, multiprocessing, os, sys, traceback
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KS = (1, 3, 5)
_W = {}      # per worker process: arm, manifest, root


def _paths(root):
    os.environ['GAIA_ENGINE_FIXES_2'] = '1'
    sys.path[:0] = [str(root/'python'), str(root/'baseline-teacher-20260917'), str(root/'tools')]


def _init(root, arm, run):
    root = Path(root)
    _paths(root)
    manifest = json.loads((Path(run)/'manifest.json').read_text())
    spec = manifest['teachers'][arm]
    source = Path(spec['source'])
    if not source.is_dir():
        source = root/source.name
    sys.path.insert(0, str(source))
    if manifest['clock'].get('fast_copy'):
        import fast_teacher
        fast_teacher.install()      # before any other teacher import, like teacher_ab.worker
    _W.update(arm=arm, spec=spec, clock=manifest['clock'], root=root)


def _build_teacher(seed):
    from importlib import import_module
    from faction_teachers.clock import AdaptiveClock
    spec = _W['spec']
    clock = AdaptiveClock(target_seconds=_W['clock']['target_seconds'], long_seconds=_W['clock']['long_seconds'],
                          uses=_W['clock']['uses'])
    module, _, attribute = spec['factory'].partition(':')
    return getattr(import_module(module), attribute)(seed, target_seconds=clock.target_seconds,
                                                     maximum_seconds=clock.long_seconds, adaptive_clock=clock,
                                                     **spec['kwargs'])


def root_scores(teacher, env, snapshot, memory):
    """The search's first published result = the complete root ranking, no comparison (budget_teacher._root_result)."""
    from four_factions.preparation import SearchExpired, search
    import inspect
    first = []

    def publish(result):
        first.append(json.loads(json.dumps(result, allow_nan=False)))
        raise SearchExpired('root ranking only')

    kwargs = dict(soft_deadline=math.inf, hard_deadline=math.inf, bgg_openings=teacher.bgg_openings,
                  shared_factions=teacher.shared_factions, adaptive=True, allocation=None,
                  delta_factions=teacher.delta_factions, fixed_openings=teacher.fixed_openings,
                  observed_factions=teacher.observed_factions)
    if 'faction_tech_plans' in inspect.signature(search).parameters:
        kwargs['faction_tech_plans'] = teacher.faction_tech_plans
    try:
        search(env, snapshot, memory, publish, **kwargs)
    except SearchExpired:
        pass
    if not first:
        raise RuntimeError('search published no root ranking')
    return first[0]


def ranking(teacher, env, snapshot, memory):
    """-> (ordered action keys of the non-blocked candidates, the published result)."""
    from four_factions.preparation import blocked
    result = root_scores(teacher, env, snapshot, memory)
    scores = [tuple(s) for s in result['scores']]
    order = sorted((i for i in range(len(scores)) if not blocked(scores[i])), key=lambda i: (-scores[i][0], i))
    return [key(snapshot['candidates'][i]['action']) for i in order], result


def key(action):
    return json.dumps(action, sort_keys=True)


def main_decision(snap, action):
    return (isinstance(snap['state']['phase'], dict) and 'ActionPhase' in snap['state']['phase']
            and action.get('type') != 'FreeAction' and 1 <= snap['state']['round'] <= 3)


def as_actor(snap, seat):
    """The decision `seat` would face in snap's state: ActionPhase with seat as the active player.
    -> (Environment, snapshot, after_kind) or (None, None, reason)."""
    from gaia_rl import Environment
    state = copy.deepcopy(snap['state'])
    phase = state['phase']
    if not isinstance(phase, dict) or len(phase) != 1:
        return None, None, f'phase_not_dict:{str(phase)[:30]}'
    name = next(iter(phase))
    if name == 'ActionPhase':
        kind = 'action_phase' if snap['player'] == seat else 'action_phase_other_actor'
    elif name == 'ChargePowerPending':
        kind = 'charge_pending_ignored'
    else:
        return None, None, f'pending:{name}'
    order = state['turn_order']
    if seat not in order:
        return None, None, 'seat_not_in_turn_order'
    state['phase'] = {'ActionPhase': {'active_player': order.index(seat)}}
    try:
        env = Environment.from_state_json(json.dumps(state), 2000)
        new = json.loads(env.snapshot_json())
    except Exception as e:
        return None, None, f'engine_refused:{repr(e)[:60]}'
    if new.get('player') != seat or not new.get('candidates'):
        return None, None, f'no_candidates_for_seat:player={new.get("player")}'
    return env, new, kind


def run_game(task):
    """One game, one arm: replay with checks, rank for this arm's seats. -> dict (never raises)."""
    gdir, arm, seats, limit = task
    out = {'game': gdir['name'], 'arm': arm, 'pairs': [], 'error': None, 'not_computable': Counter(),
           'unpaired': Counter(), 'main_decisions': 0, 'steps': 0, 'construct_check': Counter()}
    try:
        from gaia_rl import Environment
        g = Path(gdir['path'])
        res = json.loads((g/'result.json').read_text())
        env = Environment(res['seed'], 2000)
        rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
        teacher = _build_teacher(res['seed']).bind(env)
        pending = {}      # seat -> {'state_snap': snapshot after D_t, 'memory': copy, 'round', 'step'}
        computed = 0
        for row in rows:
            snap = json.loads(env.snapshot_json())
            seat = snap.get('player')
            act = snap['candidates'][row['index']]['action']
            logged = (row.get('chosen') or {}).get('action')
            if key(act) != key(logged):
                raise RuntimeError(f"step {row['step']}: replayed {key(act)[:80]} != logged {key(logged)[:80]}")
            main = seat in seats and main_decision(snap, act)
            rnd = snap['state']['round']
            # seats whose pending D_t has no D_{t+1} in the same round are dropped here
            for s in [s for s, p in pending.items() if p['round'] != rnd]:
                out['unpaired']['next_decision_in_other_round'] += 1
                del pending[s]
            if main and (limit is None or computed < limit):
                out['main_decisions'] += 1
                computed += 1
                actual_keys, result = None, None
                p = pending.pop(seat, None)
                # the ranking at the real decision D_t (also advances the plan memory like teacher.choose)
                actual_keys, result = ranking(teacher, env, snap, copy.deepcopy(teacher.memory))
                teacher.memory = result['memory']
                chk = result.get('index')
                out['construct_check']['root_top1_equals_published_index' if chk is not None and
                    key(snap['candidates'][chk]['action']) == (actual_keys[0] if actual_keys else None)
                    else 'root_top1_differs_from_published_index'] += 1
                if (row.get('selected') == 'local-baseline' and not row.get('compared')):
                    out['construct_check']['logged_local_baseline_chosen_equals_my_top1' if actual_keys and
                        key(act) == actual_keys[0] else 'logged_local_baseline_chosen_differs_from_my_top1'] += 1
                    if actual_keys and key(act) != actual_keys[0]:
                        r_ = actual_keys.index(key(act)) if key(act) in actual_keys else -1
                        out['construct_check'][f'  differing_case_logged_choice_rank_in_mine={min(r_, 5) if r_ >= 0 else "none"}'] += 1
                # validation of the as_actor construction on a real decision: same candidates?
                env2, snap2, kind2 = as_actor(snap, seat)
                if snap2 is None:
                    out['construct_check'][f'as_actor_on_real_failed:{kind2[:40]}'] += 1
                else:
                    same = [key(c['action']) for c in snap2['candidates']] == [key(c['action']) for c in snap['candidates']]
                    out['construct_check']['as_actor_on_real_same_candidates' if same else 'as_actor_on_real_differs'] += 1
                if p is not None:
                    pair = finish_pair(out, teacher, p, snap, act, row, actual_keys, arm, seat)
                    if pair:
                        out['pairs'].append(pair)
                chosen_main = act.get('type')
            else:
                chosen_main = None
            env.step(row['decision_id'], row['index'])
            after = json.loads(env.snapshot_json())
            out['steps'] += 1
            teacher.observe(snap, row['index'], after)
            if main and (limit is None or computed <= limit) and chosen_main is not None:
                if act.get('type') == 'Pass':
                    out['unpaired']['pass_has_no_next_in_round'] += 1
                else:
                    pending[seat] = {'after': after, 'memory': copy.deepcopy(teacher.memory), 'round': rnd,
                                     'step': row['step']}
        out['unpaired']['no_next_decision_game_ended_or_limit'] += len(pending)
    except Exception as e:
        out['error'] = f'{type(e).__name__}: {str(e)[:240]}'
        out['traceback'] = traceback.format_exc()[-600:]
        out['pairs'] = []
    out['not_computable'] = dict(out['not_computable'])
    out['unpaired'] = dict(out['unpaired'])
    out['construct_check'] = dict(out['construct_check'])
    return out


def finish_pair(out, teacher, p, snap_next, act_next, row, next_keys, arm, seat):
    env_a, snap_a, kind = as_actor(p['after'], seat)
    if snap_a is None:
        out['not_computable'][kind] += 1
        return None
    after_keys, _ = ranking(teacher, env_a, snap_a, copy.deepcopy(p['memory']))
    if not after_keys or not next_keys:
        out['not_computable']['empty_ranking'] += 1
        return None
    legal_next = {key(c['action']) for c in snap_next['candidates']}
    chosen = key(act_next)
    rec = {'game': out['game'], 'arm': arm, 'seat': seat, 'round': snap_next['state']['round'],
           'step_t': p['step'], 'step_next': row['step'], 'kind': act_next.get('type'), 'after_kind': kind,
           'n_after': len(after_keys), 'n_next': len(next_keys)}
    for k in KS:
        a, n = after_keys[:k], next_keys[:k]
        rec[f'overlap{k}'] = len(set(a) & set(n))
        rec[f'denom{k}'] = min(len(a), len(n))
        rec[f'chosen_in_after_top{k}'] = chosen in a
        rec[f'chosen_in_next_top{k}'] = chosen in n
    top5 = after_keys[:5]
    rec['after_top5_n'] = len(top5)
    rec['after_top5_impossible'] = sum(a not in legal_next for a in top5)
    rec['chosen_in_after_ranking'] = chosen in after_keys
    rec['chosen_in_next_ranking'] = chosen in next_keys
    return rec


def aggregate(pairs):
    n = len(pairs)
    if not n:
        return {'pairs': 0}
    d = {'pairs': n}
    for k in KS:
        den = sum(p[f'denom{k}'] for p in pairs)
        d[f'overlap_top{k}_fraction'] = round(sum(p[f'overlap{k}'] for p in pairs)/den, 4) if den else None
        d[f'chosen_in_after_top{k}'] = round(sum(p[f'chosen_in_after_top{k}'] for p in pairs)/n, 4)
        d[f'chosen_in_next_top{k}'] = round(sum(p[f'chosen_in_next_top{k}'] for p in pairs)/n, 4)
    d['top1_same'] = round(sum(p['overlap1'] for p in pairs)/n, 4)
    t5 = sum(p['after_top5_n'] for p in pairs)
    d['after_top5_became_impossible_fraction'] = round(sum(p['after_top5_impossible'] for p in pairs)/t5, 4) if t5 else None
    d['chosen_in_after_ranking'] = round(sum(p['chosen_in_after_ranking'] for p in pairs)/n, 4)
    d['chosen_in_next_ranking'] = round(sum(p['chosen_in_next_ranking'] for p in pairs)/n, 4)
    return d


def grouped(pairs, field):
    groups = defaultdict(list)
    for p in pairs:
        groups[str(p[field])].append(p)
    return {k: aggregate(v) for k, v in sorted(groups.items())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', default=None)
    ap.add_argument('--root', default=str(ROOT))      # gaia-rl directory holding python/, tools/, runs/
    ap.add_argument('--out', required=True)
    ap.add_argument('--jobs', default='1')
    ap.add_argument('--limit-games', type=int, default=None)
    ap.add_argument('--limit-decisions', type=int, default=None)      # main-turn decisions ranked per game (testing)
    args = ap.parse_args()
    root = Path(args.root)
    run = Path(args.run or root/'runs/lab-175-current-vs-kindslots-4r')
    jobs = max(1, int(args.jobs))
    games = []
    for g in sorted(run.glob('pair-*/game-*')):
        res = json.loads((g/'result.json').read_text())
        if not res.get('complete'):
            continue
        games.append({'name': str(g.relative_to(run)), 'path': str(g), 'a_seats': res['a_seats']})
    if args.limit_games:
        games = games[:args.limit_games]
    results = []
    ctx = multiprocessing.get_context('spawn')
    for arm in 'AB':
        tasks = [(gm, arm, set(gm['a_seats']) if arm == 'A' else set(range(4))-set(gm['a_seats']), args.limit_decisions)
                 for gm in games]
        with ctx.Pool(jobs, initializer=_init, initargs=(str(root), arm, str(run))) as pool:
            for r in pool.imap_unordered(run_game, tasks):
                print(r['game'], arm, 'pairs', len(r['pairs']), 'main', r['main_decisions'], 'error', r['error'], flush=True)
                results.append(r)
    bad = {r['game'] for r in results if r['error']}
    errors = [{'game': r['game'], 'arm': r['arm'], 'error': r['error']} for r in results if r['error']]
    passed = sorted({r['game'] for r in results} - bad)
    good = [r for r in results if r['game'] not in bad]
    pairs = [p for r in good for p in r['pairs']]
    nc, unpaired, check = Counter(), Counter(), Counter()
    for r in good:
        nc.update(r['not_computable']); unpaired.update(r['unpaired']); check.update(r['construct_check'])
    summary = {
        'games_replayed': len({r['game'] for r in results}), 'games_passed': len(passed), 'errors': errors,
        'main_decisions_ranked': sum(r['main_decisions'] for r in good),
        'pairs_computed': len(pairs), 'not_computable_by_reason': dict(nc), 'unpaired_by_reason': dict(unpaired),
        'validation_counts': dict(check),
        'memory_note': ('one teacher per arm and game observes every step; plan memory follows the actual moves but '
                        'the memory a ranking leaves behind comes from a root-only search (no comparisons), not the logged '
                        'search; S_after ranking uses the memory right after D_t and keeps nothing'),
        'after_kind_note': ('action_phase = the engine already offers this seat the move; action_phase_other_actor / '
                            'charge_pending_ignored = phase rewritten so this seat is the active player (pending charge '
                            'offers of that moment are skipped)'),
        'ranking': 'first published root ranking of four_factions.preparation.search; non-blocked candidates by (-score, index)',
    }
    metrics = {'all': aggregate(pairs),
               'by_arm': grouped(pairs, 'arm'), 'by_round': grouped(pairs, 'round'), 'by_kind': grouped(pairs, 'kind'),
               'by_after_kind': grouped(pairs, 'after_kind')}
    for arm in 'AB':
        ap_ = [p for p in pairs if p['arm'] == arm]
        metrics[f'arm_{arm}_by_round'] = grouped(ap_, 'round')
        metrics[f'arm_{arm}_by_kind'] = grouped(ap_, 'kind')
    o = Path(args.out); o.parent.mkdir(parents=True, exist_ok=True)
    o.write_text(json.dumps({'summary': summary, 'metrics': metrics, 'pairs': pairs}, ensure_ascii=False, indent=1, default=str))
    short = {k: v for k, v in summary.items() if k not in ('memory_note', 'after_kind_note', 'ranking')}
    print(json.dumps({**short, 'chosen_in_after_top3': metrics['all'].get('chosen_in_after_top3'),
                      'all': metrics['all']}, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()
