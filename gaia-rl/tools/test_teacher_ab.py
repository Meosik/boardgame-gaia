import json
from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import teacher_ab as ab


def game(a_seats, scores, factions=('Terrans', 'Xenos', 'Ivits', 'Firaks'), counters=None, **extra):
    return {'seed': 's', 'factions': list(factions), 'a_seats': list(a_seats), 'complete': True,
            'scores': {str(i): v for i, v in enumerate(scores)}, 'counters': counters or {}, **extra}


class ScheduleTests(unittest.TestCase):
    def test_every_pair_swaps_seats_so_each_teacher_plays_every_seat_once(self):
        for pair in ab.schedule(['x', 'y'], 12):
            first, second = pair['games']
            self.assertEqual(sorted(first['a_seats'] + second['a_seats']), [0, 1, 2, 3])
            self.assertEqual(first['a_seats'], second['b_seats'])
            self.assertEqual(len(first['a_seats']), 2)

    def test_repeated_seed_moves_to_a_different_seat_split(self):
        for seeds in (['x'], ['x', 'y'], ['x', 'y', 'z']):
            splits = {}
            for pair in ab.schedule(seeds, 2*3*len(seeds)):
                half = frozenset(min(pair['games'], key=lambda g: g['a_seats'])['a_seats'])
                half = half if 0 in half else frozenset(range(4)) - half
                splits.setdefault(pair['seed'], []).append(half)
            for seed, halves in splits.items():
                self.assertEqual(len(set(halves)), 3, (seeds, seed))

    def test_odd_or_empty_inputs_are_rejected(self):
        for seeds, games in ((['x'], 3), (['x'], 0), ([], 2), (['x', 'x'], 2)):
            with self.subTest(seeds=seeds, games=games), self.assertRaises(ValueError):
                ab.schedule(seeds, games)

    def test_single_schedule_has_one_game_per_seed(self):
        plan = ab.schedule(['x', 'y', 'z'], 3, single=True)
        self.assertEqual([p['seed'] for p in plan], ['x', 'y', 'z'])
        for pair in plan:
            self.assertEqual(len(pair['games']), 1)
            g = pair['games'][0]
            self.assertFalse(set(g['a_seats']) & set(g['b_seats']))
            self.assertEqual(sorted(g['a_seats'] + g['b_seats']), [0, 1, 2, 3])

    def test_single_schedule_rejects_bad_inputs(self):
        for seeds, games in ((['x', 'y'], 4), (['x', 'x'], 2)):
            with self.subTest(seeds=seeds, games=games), self.assertRaises(ValueError):
                ab.schedule(seeds, games, single=True)

    def test_empty_pairs_summary_and_report_do_not_raise(self):
        summary = ab.summarize([], [])
        self.assertEqual(summary['factions']['ALL']['pairs'], 0)
        self.assertIsInstance(ab.report_table(summary), str)


class StatisticsTests(unittest.TestCase):
    def test_pair_difference_uses_the_game_where_each_teacher_held_the_seat(self):
        rows = ab.pair_differences(game((0, 2), [100, 90, 80, 70]), game((1, 3), [110, 95, 60, 75]))
        self.assertEqual([r['B_minus_A'] for r in rows], [10, -5, -20, -5])
        with self.assertRaises(ValueError):
            ab.pair_differences(game((0, 2), [1, 1, 1, 1]), game((0, 1), [1, 1, 1, 1]))

    def test_confidence_interval_matches_t_distribution(self):
        low, high = ab.confidence_interval([1, 2, 3, 4, 5])
        self.assertAlmostEqual(low, 1.0367568385224393)
        self.assertAlmostEqual(high, 4.963243161477561)
        self.assertIsNone(ab.confidence_interval([3]))

    def test_summary_counts_failures_timeouts_and_limit_omissions_per_arm(self):
        counts = {'Terrans': {'A': Counter(decisions=10, federation_limit_hits=2, unsearched_comparisons=40,
                                           unsearched_decisions=4),
                              'B': Counter(decisions=9, fallback_timeouts=1)}}
        done = [game((0, 2), [100, 90, 80, 70], counters=counts), game((1, 3), [110, 95, 60, 75])]
        failed = [{'seed': 't', 'factions': ['Terrans', 'Nevlas', 'Itars', 'Gleens'], 'complete': False,
                   'failure_kind': 'timeout', 'counters': {}},
                  {'seed': 't', 'factions': ['Terrans', 'Nevlas', 'Itars', 'Gleens'], 'complete': False,
                   'failure_kind': 'error', 'counters': {}}]
        summary = ab.summarize([ab.pair_differences(*done)], done + failed)
        total = summary['factions']['ALL']
        self.assertEqual((total['pairs'], total['mean_B_minus_A']), (1, -5))
        self.assertEqual((total['error_games'], total['timeout_games']), (1, 1))
        self.assertEqual((total['A_federation_limit_hits'], total['A_unsearched_decisions'],
                          total['A_unsearched_comparisons'], total['B_fallback_timeouts']), (2, 4, 40, 1))
        self.assertEqual(summary['factions']['Nevlas']['pairs'], 0)
        self.assertEqual(summary['factions']['Nevlas']['timeout_games'], 1)
        table = ab.report_table(summary)
        self.assertEqual(table.count('\n|---'), 1)   # exactly one table
        self.assertIn('| Terrans | 1 | +10.0 | — | 1 | 1 | 0 / 1 | 2 / 0 | 4 / 0 |', table)
        self.assertNotIn('시드 반복', table)
        self.assertIn('시드 반복 3쌍', ab.report_table({**summary, 'seeds_repeated': 3}))  # review-000 finding 4


class TeacherSpecTests(unittest.TestCase):
    def test_frozen_teacher_detects_any_source_change(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)/'teacher'
            (source/'pkg').mkdir(parents=True)
            (source/'pkg/a.py').write_text('x = 1\n')
            record = {'files': {'pkg/a.py': ab.sha256(source/'pkg/a.py')}, 'external_data': {}}
            (source/'FROZEN.json').write_text(json.dumps(record))
            teacher = {'source': str(source), 'frozen': True}
            self.assertEqual(ab.frozen_problems(teacher), [])
            (source/'pkg/a.py').write_text('x = 2\n')
            (source/'pkg/b.py').write_text('')
            self.assertEqual(sorted(ab.frozen_problems(teacher)),
                             ['added: pkg/b.py', 'changed or missing: pkg/a.py'])
            self.assertEqual(ab.frozen_problems({**teacher, 'frozen': False}), [])

    def test_untracked_agent_runtime_state_is_not_teacher_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)/'teacher'
            (source/'pkg').mkdir(parents=True)
            (source/'pkg/a.py').write_text('x = 1\n')
            record = {'files': {'pkg/a.py': ab.sha256(source/'pkg/a.py'),
                                '.omc/state/log.json': 'recorded-but-never-committed'}}
            (source/'FROZEN.json').write_text(json.dumps(record))
            teacher = {'source': str(source), 'frozen': True}
            self.assertEqual(ab.frozen_problems(teacher), [])
            (source/'pkg/.omc').mkdir()
            (source/'pkg/.omc/new.json').write_text('{}')
            self.assertEqual(ab.frozen_problems(teacher), [])
            (source/'pkg/a.py').write_text('x = 2\n')
            self.assertEqual(ab.frozen_problems(teacher), ['changed or missing: pkg/a.py'])

    def test_spec_environment_must_be_string_pairs(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)/'teacher'
            source.mkdir()
            for env, ok in (({'GAIA_X': '1'}, True), ({'GAIA_X': 1}, False)):
                spec = Path(temporary)/'spec.json'
                spec.write_text(json.dumps({'source': str(source), 'factory': 'm:f', 'env': env}))
                with self.subTest(env=env):
                    if ok:
                        self.assertEqual(ab.resolve_teacher(str(spec))['env'], env)
                    else:
                        with self.assertRaises(ValueError):
                            ab.resolve_teacher(str(spec))

    def test_per_teacher_comparison_budget_is_validated(self):
        spec = ab.resolve_teacher(str(Path(ab.__file__).with_name('teacher-a-search2.json')))
        self.assertEqual(spec['comparisons'], 2)
        self.assertTrue(spec['frozen'])
        self.assertIsNone(ab.resolve_teacher('baseline')['comparisons'])

    def test_one_income_horizon_spec_is_validated(self):
        spec = ab.resolve_teacher(str(Path(ab.__file__).with_name('teacher-a-search2-h1.json')))
        self.assertEqual((spec['comparisons'], spec['horizon_incomes']), (2, 1))
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)/'teacher'
            source.mkdir()
            bad = Path(temporary)/'bad.json'
            bad.write_text(json.dumps({'source': str(source), 'factory': 'm:f', 'horizon_incomes': 3}))
            with self.assertRaises(ValueError):
                ab.resolve_teacher(str(bad))

    def test_safety_cap_spec_is_validated(self):
        spec = ab.resolve_teacher(str(Path(ab.__file__).with_name('teacher-a-search2-h1-cap5.json')))
        self.assertEqual(spec['max_seconds'], 5)
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)/'teacher'
            source.mkdir()
            for cap in (0, -1, True, '5'):
                bad = Path(temporary)/'bad.json'
                bad.write_text(json.dumps({'source': str(source), 'factory': 'm:f', 'max_seconds': cap}))
                with self.subTest(cap=cap), self.assertRaises(ValueError):
                    ab.resolve_teacher(str(bad))

    def test_parallel_comparison_processes_spec_is_validated(self):
        spec = ab.resolve_teacher(str(Path(ab.__file__).with_name(
            'teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-cap60-p2.json')))
        self.assertEqual((spec['parallel'], spec['max_seconds'], spec['comparisons']), (2, 60, 4))
        plain = ab.resolve_teacher(str(Path(ab.__file__).with_name('teacher-a-search2-h1-cap5.json')))
        self.assertEqual(plain['parallel'], 0)
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)/'teacher'
            source.mkdir()
            for parallel in (-1, True, '2', 1.5):
                bad = Path(temporary)/'bad.json'
                bad.write_text(json.dumps({'source': str(source), 'factory': 'm:f', 'parallel': parallel}))
                with self.subTest(parallel=parallel), self.assertRaises(ValueError):
                    ab.resolve_teacher(str(bad))

    def test_comparison_budget_clock_is_a_count_not_a_deadline(self):
        clock = ab.budget_clock(0)
        self.assertEqual(clock['comparisons'], 0)
        self.assertEqual(clock['uses'], 0)
        with self.assertRaises(ValueError):
            ab.budget_clock(-1)

    def test_registry_baseline_is_frozen_and_currently_intact(self):
        baseline = ab.resolve_teacher('baseline')
        self.assertTrue(baseline['frozen'])
        self.assertEqual(ab.frozen_problems(baseline), [])
        with self.assertRaises(ValueError):
            ab.resolve_teacher('no-such-teacher')


class ComparedPlansTests(unittest.TestCase):
    def test_rows_carry_a_short_content_key_of_the_goal_spec(self):
        spec = {'name': 'a', 'family': 'upgrade', 'steps': [], 'first': None}
        audit = {'plans': [
            {'goal': 'a', 'goal_spec': spec, 'family': 'upgrade', 'first': 1, 'complete': True, 'value': 1.234},
            {'goal': 'a', 'goal_spec': dict(spec), 'family': 'upgrade', 'first': 1, 'complete': True, 'value': 1.0},
            {'goal': 'a', 'goal_spec': {**spec, 'target': 'x'}, 'family': 'upgrade', 'first': 1, 'complete': True, 'value': 1.0},
            {'goal': 'root-1', 'family': 'root', 'first': 2, 'complete': False, 'value': None}]}
        rows = ab.compared_plans(audit)
        self.assertEqual(len(rows[0]['spec']), 10)
        self.assertEqual(rows[0]['spec'], rows[1]['spec'])           # the same plan twice
        self.assertNotEqual(rows[0]['spec'], rows[2]['spec'])        # same name, other content
        self.assertIsNone(rows[3]['spec'])
        self.assertEqual(rows[0]['value'], 1.23)


def _setup_snapshots():
    def snap(step, kinds, marker):
        return {'steps': step, 'decision_id': step, 'player': 0,
                'candidates': [{'action': {'type': k}} for k in kinds],
                'state': {'round': 0, 'marker': marker,
                          'players': [{'faction': 'Terrans', 'vp': 10}, {'faction': 'Xenos', 'vp': 10}]}}
    return [snap(0, ['PlaceStartingStructure'], 'first'), snap(1, ['PlaceStartingStructure'], 'last'),
            snap(2, ['PickBooster'], 'after-setup'), snap(3, ['PickBooster'], 'later')]


class StopAfterSetupTests(unittest.TestCase):
    def play(self, stop_after_setup):
        import sys
        snapshots, chosen = _setup_snapshots(), []

        class FakeEnvironment:
            def __init__(self, *args):
                self.at = 0
            def snapshot_json(self):
                return json.dumps(snapshots[self.at])
            def is_terminal(self):
                return self.at >= len(snapshots)-1
            def step(self, decision_id, index):
                self.at += 1
            def final_scores(self):
                return {0: 1, 1: 2}

        class FakeWorker:
            def __init__(self, *args):
                self.at = 0
            def request(self, command, timeout=None):
                if command is None:
                    return {'digest': ab.digest(snapshots[0])}
                if command['op'] == 'choose':
                    chosen.append(snapshots[self.at]['candidates'][0]['action']['type'])
                    return {'decision_id': self.at, 'index': 0, 'fallback_timeout': False,
                            'unsearched_comparisons': 0, 'completed_comparisons': 0, 'selected': 'x'}
                self.at += 1
                return {'digest': ab.digest(snapshots[self.at])}
            def close(self):
                pass

        clock = {'long_seconds': 1}
        with tempfile.TemporaryDirectory() as tmp, patch.object(ab, 'Worker', FakeWorker), \
                patch.dict(sys.modules, {'gaia_rl': type(sys)('gaia_rl')}):
            sys.modules['gaia_rl'].Environment = FakeEnvironment
            output = Path(tmp)/'game'
            result = ab.play(output, 'seed', {'A': {}, 'B': {}}, {0}, clock, stop_after_setup=stop_after_setup)
            written = output/'setup_state.json'
            state = json.loads(written.read_text()) if written.exists() else None
        return result, chosen, state

    def test_stops_before_the_booster_pick_and_writes_the_state(self):
        result, chosen, state = self.play(True)
        self.assertEqual(chosen, ['PlaceStartingStructure', 'PlaceStartingStructure'])
        self.assertEqual(state, _setup_snapshots()[2]['state'])
        self.assertTrue(result['complete'])
        self.assertEqual(result['steps'], 2)
        self.assertNotIn('failure_kind', result)

    def test_without_the_option_the_game_goes_on(self):
        result, chosen, state = self.play(False)
        self.assertEqual(chosen[2:], ['PickBooster'])
        self.assertIsNone(state)
        self.assertEqual(result['steps'], 3)


class BlockedReasonsTests(unittest.TestCase):
    def test_none(self):
        self.assertEqual(ab._blocked_reasons(None), {})

    def test_mixed(self):
        scores = [(1.0, 'ok'), (-1e12, 'conservation blocked: building_limits Firaks Academy'),
                  (-1e12, 'conservation blocked: building_limits Firaks Academy'),
                  (-1e12, 'conservation blocked: prune: x')]
        self.assertEqual(ab._blocked_reasons(scores), {'building_limits Firaks Academy': 2, 'prune: x': 1})

    def test_malformed(self):
        self.assertIsInstance(ab._blocked_reasons([None, 5]), dict)


if __name__ == '__main__':
    unittest.main()
