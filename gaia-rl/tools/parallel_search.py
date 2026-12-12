"""Run a decision's comparisons in parallel processes without changing the decision.

The teacher's `four_factions.preparation.search` compares routes one after another: a route's
first move (`select_goal`) and its rollout to the horizon. Each comparison clones the search's
policies and never changes the parent's state, so the comparisons of one decision are
independent. Before the search starts, this predicts its task list (the same construction as
`search`), computes the first `budget` comparisons in worker processes, and lets the unchanged
sequential search take each finished result instead of recomputing it.

Correctness never depends on the prediction: a result is used only for the same position,
goal, first move and policy memory; anything else falls back to the ordinary sequential call.
`tools/test_parallel_search.py` checks that whole games make identical decisions with and
without it. Workers are forked after the teacher patches are installed, so they run the same
code; the configured horizon is passed with every task.

install(processes) once per process, after the teacher factory has run.
"""
import copy
import json
import math
import multiprocessing
import os
import time

_state = {'pool': None, 'processes': 0, 'prefetch': None, 'submitted': None, 'slots': None, 'started': None,
          'root': None, 'horizon': 1, 'dups': None, 'order': None}
# Timing only: a lock-free shared array (created before the pool forks, so every worker inherits it) where a worker
# writes its job's start time; terminating a worker mid-write cannot deadlock anything, unlike a queue.
SLOTS = 64


def _key(snapshot):
    return json.dumps([snapshot['decision_id'], snapshot['steps']])


def _memory_key(memory):
    return json.dumps({k: v for k, v in memory.items() if k != '_plans'}, sort_keys=True)


# ── worker side ───────────────────────────────────────────────────────────────────────

def _compute(job):
    """In a worker: rebuild the position, choose the route's first move, roll it out."""
    t0 = time.monotonic()    # CLOCK_MONOTONIC is system-wide on Linux: worker and parent times are comparable
    import budget_teacher
    budget_teacher.comparisons.clear()   # the worker's own rollout wrapper appends here; nobody reads it, keep it small
    from gaia_rl import Environment
    import four_factions.preparation as preparation
    from four_factions.preparation import Policies, PolicyCache, goal_from_dict
    state_json, memory, scores, goal_dict, settings, capture_r1, horizon, deadline = job[:8]
    slot = job[8] if len(job) > 8 else None
    if slot is not None and _state['started'] is not None:
        _state['started'][slot] = t0     # the parent reads it at search end: queued (0) vs running when aborted
    budget_teacher.set_horizon(horizon)
    env = Environment.from_state_json(state_json, 2000)
    snapshot = json.loads(env.snapshot_json())
    policies = Policies(memory, cache=PolicyCache(), **settings)
    goal = goal_from_dict(goal_dict)
    first = goal.first
    if first is None:
        select = getattr(preparation.select_goal, '__wrapped__', preparation.select_goal)
        first = select(env, snapshot, scores, goal, policies, deadline)
    try:
        if capture_r1:
            result = preparation.rollout(env, snapshot, first, goal, policies, deadline, capture_r1=True)
        else:
            result = preparation.rollout(env, snapshot, first, goal, policies, deadline)
    except ValueError as exc:
        directory = os.environ.get('GAIA_ROLLOUT_DUMP_DIR')
        if directory and 'No eligible continuation' in str(exc):
            import rollout_dump
            rollout_dump.dump_no_continuation(exc, directory)
        raise
    t1 = time.monotonic()
    return first, result, t0, t1


# ── parent side ───────────────────────────────────────────────────────────────────────

def _planned_tasks(env, snapshot, memory, scores, policies, kwargs):
    """`search`'s task list, rebuilt from the same tree functions (prediction only)."""
    from dataclasses import replace  # noqa: F401  (kept parallel to search's imports)
    import four_factions.preparation as p
    from four_factions.preparation import Goal, best_index, blocked, goal_from_dict
    control_first = best_index(scores, range(len(scores)))
    opening_goals = []
    actor_key = str(snapshot.get('player'))
    bgg = kwargs.get('bgg_openings', False)
    if kwargs.get('fixed_openings'):
        from bgg_openings.fixed import TARGETS
        if snapshot['state']['players'][snapshot['player']]['faction'] in TARGETS:
            bgg = False
    capture = False
    if bgg and snapshot['state']['round'] <= 1:
        from bgg_openings.catalog import load_catalog
        from bgg_openings.planning import goals as bgg_goals
        faction = snapshot['state']['players'][snapshot['player']]['faction']
        capture = bool(load_catalog().get(faction, ()))
        remembered = policies.memory.get('_bgg_targets', {}).get(actor_key)
        opening_goals = bgg_goals(snapshot, remembered)
    control = Goal('current-choice', first=control_first)
    faction = snapshot['state']['players'][snapshot['player']]['faction']
    delta = policies.delta_factions
    observed_factions = kwargs.get('observed_factions', ())
    proposals = p.goals_for(snapshot, shared_factions=kwargs.get('shared_factions', False),
                            guide_tracks=bool(delta) and faction in delta,
                            observed=bool(observed_factions) and faction in observed_factions)
    goals = p.interleave_families(proposals, lambda goal: goal.family)
    saved = policies.memory.get('_plans', {}).get(str(snapshot.get('player')))
    if saved:
        previous = goal_from_dict(saved)
        if p.viable(snapshot, snapshot['player'], previous) and not p.achieved(snapshot, snapshot['player'], previous):
            goals.insert(0, previous)
    paired = p.scoring_pairs(snapshot, scores, goals)
    roots = [Goal(f'root-{i}', 'root', first=i)
             for i in sorted(range(len(scores)), key=lambda i: (-scores[i][0], i))
             if not blocked(scores[i]) and i != control_first]
    interleaved = p.interleave_families(roots, lambda goal: snapshot['candidates'][goal.first]['action']['type'])
    tasks = [] if opening_goals else [control]
    for i in range(max(len(goals), len(interleaved), len(paired), len(opening_goals))):
        if i < len(opening_goals):
            tasks.append(opening_goals[i])
        if i == 0 and opening_goals:
            tasks.append(control)
        if i < len(goals):
            tasks.append(goals[i])
        if i < len(interleaved):
            tasks.append(interleaved[i])
        if i < len(paired):
            tasks.append(paired[i])
    return tasks, capture


def _prefetch(env, snapshot, memory, budget, kwargs):
    from dataclasses import asdict
    import budget_teacher
    import four_factions.preparation as p
    from four_factions.preparation import Policies, PolicyCache
    if _state.get('no_prefetch'):
        return          # budget_teacher._root_result: the cap already passed, only the root ranking is wanted
    phase = snapshot['state']['phase']
    phases = ('ActionPhase', 'Setup', 'TinkeroidsTileSelectionPending') if kwargs.get('shared_factions') else ('ActionPhase', 'Setup')
    if not isinstance(phase, dict) or not any(k in phase for k in phases):
        return
    if budget < 2 and not (budget_teacher.budget_hooks and 'Setup' in phase):
        return          # a budget hook may widen a setup decision (teacher_patches.setup_places_budget)
    settings = {'shared_factions': kwargs.get('shared_factions', False),
                'delta_factions': kwargs.get('delta_factions', ()),
                'fixed_openings': kwargs.get('fixed_openings', False)}
    policies = Policies(memory, cache=PolicyCache(), **settings)
    memory_before = _memory_key(policies.memory)
    mark = time.monotonic()
    scores = p.Policies.rank.__wrapped__(policies, env, snapshot)
    budget_teacher.add_stage('root_rank', time.monotonic()-mark)
    budget = budget_teacher.budget_for(snapshot, scores, budget)       # the same value search's publish reads
    if budget < 2:
        return
    _state['root'] = (_key(snapshot), memory_before, scores, copy.deepcopy(policies.memory))
    mark = time.monotonic()
    tasks, capture = _planned_tasks(env, snapshot, policies.memory, scores, policies, kwargs)
    budget_teacher.add_stage('planned_tasks', time.monotonic()-mark)
    state_json = json.dumps(snapshot['state'])
    memory_after = _memory_key(policies.memory)
    # A patch may compare one decision at another boundary (teacher_patches.decision_horizon).
    try:
        from teacher_patches import decision_horizon
        horizon = decision_horizon(snapshot) or _state['horizon']
    except ImportError:
        horizon = _state['horizon']
    deadline = kwargs.get('hard_deadline', math.inf)
    pending = {}
    submitted, slots = {}, {}
    started = _state['started']
    reuse = _reuse_dup_on()
    order, dups = [], []
    for n, goal in enumerate(tasks[:budget]):
        slot = n if started is not None and n < SLOTS else None
        if slot is not None:
            started[slot] = 0.0
        if reuse:
            order.append(goal)
            if goal in pending:     # reuse_dup: the same goal was submitted earlier in this order; it keeps its slot n
                dups.append(goal)   # and its place, but gets the earlier future (see _lookup) instead of a new job
                continue
        slots[goal] = slot
        job = (state_json, policies.memory, scores, asdict(goal), settings, capture, horizon, deadline, slot)
        submitted[goal] = time.monotonic()
        pending[goal] = _state['pool'].apply_async(_compute, (job,))
    _state['submitted'], _state['slots'] = submitted, slots
    _state['order'], _state['dups'] = (order, dups) if reuse else (None, None)
    _state['prefetch'] = (_key(snapshot), memory_after, pending)


def _reuse_dup_on():
    try:
        from teacher_patches import _guide
    except ImportError:
        return False
    return bool(_guide.get('reuse_dup'))


def _lookup(snapshot, goal, policies):
    prefetch = _state['prefetch']
    if prefetch is None or prefetch[0] != _key(snapshot) or goal not in prefetch[2]:
        return None
    if prefetch[1] != _memory_key(policies.memory):
        return None
    return prefetch[2][goal]


def _record_prefetch():
    """Timing only: append each prefetched comparison to budget_teacher.comparisons.

    status: done (started/ended = the worker's real times), error, aborted-running (a worker had started it,
    `started` = its start), aborted-queued (still waiting for a worker, started None). `ended` is only a real end
    time for done; `stopped` = when the search ended and the unfinished job was recorded."""
    try:
        import budget_teacher
        prefetch = _state['prefetch']
        if prefetch is None:
            return
        submitted = _state.get('submitted') or {}
        slots = _state.get('slots') or {}
        shared = _state.get('started')
        now = time.monotonic()
        order, seen = _state.get('order'), set()
        if order is None:
            rows = list(prefetch[2].items())
        else:       # reuse_dup: the plan order, a duplicate as its own 'reused' row (no started/ended)
            rows = [(goal, prefetch[2][goal], goal in seen or seen.add(goal)) for goal in order]
        for row in rows:
            goal, future = row[0], row[1]
            if len(row) > 2 and row[2]:
                budget_teacher.comparisons.append(
                    {'goal': getattr(goal, 'name', str(goal)), 'family': getattr(goal, 'family', None),
                     'submitted': None, 'started': None, 'ended': None, 'stopped': None, 'status': 'reused'})
                continue
            slot = slots.get(goal)
            began = shared[slot] if shared is not None and slot is not None and shared[slot] > 0 else None
            entry = {'goal': getattr(goal, 'name', str(goal)), 'family': getattr(goal, 'family', None),
                     'submitted': submitted.get(goal), 'started': began, 'ended': None, 'stopped': None}
            if future.ready():
                if future.successful():
                    entry['status'] = 'done'
                    entry['started'], entry['ended'] = future.get(0)[2:4]
                else:
                    entry['status'] = 'error'
            else:
                entry['status'] = 'aborted-running' if began is not None else 'aborted-queued'
                entry['stopped'] = now
            budget_teacher.comparisons.append(entry)
    except Exception:
        pass


def _drop_unfinished():
    """At search end: jobs still running would occupy the pool for the next decision, so replace it."""
    prefetch = _state['prefetch']
    if prefetch is None or all(f.ready() for f in prefetch[2].values()):
        return
    _state['pool'].terminate()
    _state['pool'].join()
    _state['pool'] = multiprocessing.get_context('fork').Pool(_state['processes'])


def install(processes):
    """Patch the tree in this process; `processes` < 2 disables (sequential search).

    Idempotent: a teacher factory may re-install its own wrappers later (one per AI room), so
    every call re-checks each hook and wraps only what is not wrapped yet.
    """
    import budget_teacher
    import four_factions.preparation as p
    _state['processes'] = processes
    if processes < 2:
        return
    if _state['pool'] is None:
        if _state['started'] is None:      # before the fork, so the workers share it
            _state['started'] = multiprocessing.get_context('fork').RawArray('d', SLOTS)
        _state['pool'] = multiprocessing.get_context('fork').Pool(processes)

    if not getattr(p.Policies.rank, '_parallel', False):
        original_rank = p.Policies.rank

        def rank(self, env, snapshot):
            root = _state['root']
            if root is not None and root[0] == _key(snapshot) and root[1] == _memory_key(self.memory):
                _state['root'] = None
                self.memory = copy.deepcopy(root[3])
                return root[2]
            return original_rank(self, env, snapshot)
        rank.__wrapped__ = original_rank
        rank._parallel = True
        p.Policies.rank = rank

    if not getattr(p.select_goal, '_parallel', False):
        original_select = p.select_goal

        def select_goal(env, snapshot, scores, goal, policies, deadline):
            future = _lookup(snapshot, goal, policies)
            if future is not None:
                wait = None if deadline == math.inf else max(0.0, deadline-time.monotonic())
                try:
                    return future.get(wait)[0]
                except multiprocessing.TimeoutError:
                    raise p.SearchExpired('parallel comparison passed the deadline')
            return original_select(env, snapshot, scores, goal, policies, deadline)
        select_goal.__wrapped__ = original_select
        select_goal._parallel = True
        p.select_goal = select_goal

    if not getattr(p.rollout, '_parallel', False):
        inner_rollout = p.rollout

        def rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs):
            future = _lookup(snapshot, goal, policies)
            if future is not None:
                wait = None if deadline == math.inf else max(0.0, deadline-time.monotonic())
                try:
                    cached_first, result = future.get(wait)[:2]
                except multiprocessing.TimeoutError:
                    raise p.SearchExpired('parallel comparison passed the deadline')
                if cached_first == first:
                    return result
            t0 = time.monotonic()
            status = 'sequential'
            try:
                return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
            except p.SearchExpired:
                status = 'sequential-expired'
                raise
            except Exception:
                status = 'sequential-error'
                raise
            finally:
                try:
                    budget_teacher.comparisons.append(
                        {'goal': getattr(goal, 'name', str(goal)), 'family': getattr(goal, 'family', None),
                         'submitted': None, 'started': t0, 'ended': time.monotonic(), 'status': status})
                except Exception:
                    pass
        # Other patches (e.g. the Geodens look-ahead) unwrap `__wrapped__` to find the tree's
        # rollout, so keep exposing it rather than the wrapper underneath.
        rollout.__wrapped__ = getattr(inner_rollout, '__wrapped__', inner_rollout)
        rollout._inner = inner_rollout
        rollout._parallel = True
        p.rollout = rollout

    if not getattr(p.search, '_parallel', False):
        original_search = p.search

        def search(env, snapshot, memory, publish, **kwargs):
            entered = time.monotonic()
            try:
                _prefetch(env, snapshot, memory, budget_teacher._installed or 0, kwargs)
                budget_teacher.add_stage('prefetch', time.monotonic()-entered)   # root_rank + planned_tasks + submit
                if time.monotonic() >= kwargs.get('hard_deadline', math.inf):
                    # 114 (pair-012 step 224): the root ranking in _prefetch used up the safety cap (69 s: each
                    # OreToPower fork enumerated 17,318 federations), and the frozen search's entry check then
                    # expired with nothing published — the worker died. The ranking is done and cached, so let
                    # the search publish it (its first result, before any comparison) and stop there.
                    def publish_root(result):
                        result['expired_before_search'] = True
                        publish(result)
                        raise p.SearchExpired('safety cap passed during the root ranking; no comparison')
                    return original_search(env, snapshot, memory, publish_root,
                                           **{**kwargs, 'hard_deadline': math.inf})
                return original_search(env, snapshot, memory, publish, **kwargs)
            finally:
                _record_prefetch()
                mark = time.monotonic()
                _drop_unfinished()
                budget_teacher.add_stage('drop_unfinished', time.monotonic()-mark)
                budget_teacher.add_stage('parallel_search', time.monotonic()-entered)   # the whole wrapper
                _state['prefetch'] = None
                _state['submitted'] = None
                _state['slots'] = None
                _state['order'] = _state['dups'] = None
                _state['root'] = None
        search._parallel = True
        p.search = search

    if not getattr(budget_teacher.set_horizon, '_parallel', False):
        original_set_horizon = budget_teacher.set_horizon

        def set_horizon(incomes):
            _state['horizon'] = incomes
            return original_set_horizon(incomes)
        set_horizon._parallel = True
        budget_teacher.set_horizon = set_horizon
