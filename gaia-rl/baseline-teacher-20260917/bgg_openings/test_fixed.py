import copy
import json
from pathlib import Path
import unittest

from bgg_openings.fixed import TARGETS, MISSED_TARGET_COST, completed, boundary_loss, enforce
from current_actions.conservation import blocked
from four_factions.preparation import Policies
from research_plans.teacher import best_index

RECORDING_STALE = ('current engine cannot replay the recorded games (fixtures and four_factions.test_preparation PREFIX, seed quartet-pilot-20260913-27703): the second starting mine -8,4 is not a candidate; re-recording pending, onset and cause unconfirmed (2026-11-29)')

class FakeEnv:
    def __init__(self, snapshot, children=None):
        self.snapshot = snapshot
        self.children = children or {}

    def snapshot_json(self):
        return json.dumps(self.snapshot)

    def fork(self, decision, index):
        assert decision == self.snapshot['decision_id']
        return self.children[index]

    def preview_state_json(self, decision, index):
        return json.dumps(self.fork(decision, index).snapshot['state'])


def node(actions, *, faction='Xenos', rnd=2, power=0):
    player = {'faction': faction, 'structures': [], 'resources': {
        'ore': 2, 'credits': 2, 'knowledge': 0, 'qic': 0,
        'power': {'bowl1': 0, 'bowl2': 4, 'bowl3': power}}}
    return {'decision_id': 0, 'player': 0, 'state': {
        'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [player]},
        'candidates': [{'action': a} for a in actions]}


class FixedTests(unittest.TestCase):
    def test_exact_science_academy_alone_completes(self):
        for faction, target in TARGETS.items():
            core = {'Academy': target} if target == 'Science' else target
            p = {'faction': faction, 'structures': [{'kind': core}]}
            self.assertTrue(completed(p))
            p['structures'].append({'kind': 'Mine'})
            self.assertTrue(completed(p))
            if target == 'Science':
                p['structures'][0]['kind'] = {'Academy': 'Qic'}
                self.assertFalse(completed(p))

    def test_boundary_loss_zero_with_core_and_one_mine_only(self):
        s = node([], rnd=1)['state']
        s['players'][0]['structures'] = [{'kind': {'Academy': 'Science'}}]
        self.assertEqual(boundary_loss(s, {**s, 'round': 2}, 0), 0)
        s['players'][0]['structures'] = [{'kind': 'Mine'}]
        self.assertEqual(boundary_loss(s, {**s, 'round': 2}, 0), MISSED_TARGET_COST)

    def _after_core(self, faction, extra_mines):
        from bgg_openings.fixed import start_structures
        n = start_structures(faction)
        s = node([{'type': 'Build', 'coord': '1,0'}, {'type': 'ResearchAdvance', 'track': 'Navigation'},
                  {'type': 'Pass'}], faction=faction, rnd=1)
        p = s['state']['players'][0]
        p['structures'] = [{'kind': {'Academy': 'Science'}}] + [{'kind': 'Mine'} for _ in range(n-1+extra_mines)]
        built = copy.deepcopy(s)
        built['state']['players'][0]['structures'].append({'kind': 'Mine'})
        env = FakeEnv(s, {0: FakeEnv(built), 1: FakeEnv(s), 2: FakeEnv(s)})
        return env, s

    def test_after_core_payable_mine_restricts_to_mine(self):
        for faction in ('Taklons', 'Xenos'):
            env, s = self._after_core(faction, 0)
            result, audit = enforce(env, s, [(1, 'mine'), (9, 'research'), (0, 'pass')], {})
            self.assertEqual(audit['mode'], 'extra-mine')
            self.assertFalse(blocked(result[0]))
            self.assertTrue(blocked(result[1]) and blocked(result[2]))

    def test_after_core_without_payable_mine_is_ordinary_play(self):
        env, s = self._after_core('Taklons', 0)
        env.children[0] = FakeEnv(s)
        result, audit = enforce(env, s, [(1, 'x'), (9, 'research'), (0, 'pass')], {})
        self.assertFalse(any(blocked(r) for r in result))
        self.assertEqual(audit['mode'], 'ordinary-continuation')

    def test_extra_mine_already_built_is_not_forced_again(self):
        for faction in ('Taklons', 'Xenos'):
            env, s = self._after_core(faction, 1)
            result, audit = enforce(env, s, [(1, 'mine'), (9, 'research'), (0, 'pass')], {})
            self.assertFalse(any(blocked(r) for r in result))
            self.assertEqual(audit['mode'], 'ordinary-continuation')

    def test_xenos_start_count_includes_its_three_mines(self):
        from bgg_openings.fixed import start_structures, extra_mine_pending
        self.assertEqual(start_structures('Xenos'), 3)
        p = {'faction': 'Xenos', 'structures': [{'kind': 'Mine'}] * 3}
        self.assertTrue(extra_mine_pending(p))
        p['structures'].append({'kind': 'Mine'})
        self.assertFalse(extra_mine_pending(p))

    def test_miss_cost_is_once_at_round_boundary_not_native_vp(self):
        s = node([], rnd=1)['state']
        s['players'][0]['vp'] = 10
        before = copy.deepcopy(s)
        after = {**s, 'round': 2}
        self.assertEqual(boundary_loss(s, after, 0), MISSED_TARGET_COST)
        self.assertEqual(boundary_loss(s, s, 0), 0)
        self.assertEqual(boundary_loss(after, {**after, 'round': 3}, 0), 0)
        self.assertEqual(s, before)

    def test_idle_burn_blocked_even_if_delta_is_large_and_r6_unchanged(self):
        burn = {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}
        passing = {'type': 'Pass'}
        s = node([burn, passing])
        after = node([passing], power=1)
        env = FakeEnv(s, {0: FakeEnv(after)})
        result, _ = enforce(env, s, [(100, 'delta'), (0, 'pass')], {})
        self.assertTrue(blocked(result[0]))
        self.assertEqual(best_index(result, range(2)), 1)
        s['state']['round'] = 6
        result, _ = enforce(env, s, [(100, 'delta'), (0, 'pass')], {})
        self.assertFalse(blocked(result[0]))

    def test_minimum_burn_has_verified_spend_and_cannot_then_pass(self):
        burns = [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': n} for n in (1, 2)]
        passing = {'type': 'Pass'}
        spend = {'type': 'PowerAction', 'id': 3}
        s = node([*burns, passing], power=3)
        a = node([spend, passing], power=4)
        b = node([spend, passing], power=5)
        end = node([passing], power=0)
        ea, eb = FakeEnv(a, {0: FakeEnv(end)}), FakeEnv(b, {0: FakeEnv(end)})
        env = FakeEnv(s, {0: ea, 1: eb})
        memory = {}
        result, _ = enforce(env, s, [(5, ''), (10, ''), (0, '')], memory)
        self.assertFalse(blocked(result[0]))
        self.assertTrue(blocked(result[1]))
        result, audit = enforce(ea, a, [(-5, ''), (100, '')], memory)
        self.assertEqual(best_index(result, range(2)), 0)
        self.assertEqual(audit['mode'], 'verified-burn-spend')

    def test_completed_opening_keeps_further_profitable_actions(self):
        s = node([{'type': 'ResearchAdvance', 'track': 'Navigation'}, {'type': 'Pass'}], rnd=1)
        s['state']['players'][0]['structures'] = [
            {'kind': {'Academy': 'Science'}}] + [{'kind': 'Mine'}] * 4
        result, audit = enforce(FakeEnv(s), s, [(3, 'research'), (0, 'pass')], {})
        self.assertEqual(best_index(result, range(2)), 0)
        self.assertTrue(audit['completed'])

    def test_unfunded_core_leaves_mine_to_free_choice(self):
        s = node([{'type': 'Build', 'coord': '1,0'}, {'type': 'Pass'}], rnd=1)
        p = s['state']['players'][0]
        p['structures'] = [{'hex': '0,0', 'kind': 'ResearchLab'}]
        p['resources'].update(ore=1, credits=10)
        after = copy.deepcopy(s)
        after['state']['players'][0]['structures'].append({'hex': '1,0', 'kind': 'Mine'})
        after['state']['players'][0]['resources'].update(ore=0, credits=8)
        env = FakeEnv(s, {0: FakeEnv(after), 1: FakeEnv(s)})
        result, audit = enforce(env, s, [(999, 'mine'), (0, 'pass')], {})
        self.assertFalse(blocked(result[0]))
        self.assertEqual(audit['mode'], 'no-funded-progress-found')

    # E398: round-1 academy route over the whole chain.
    @staticmethod
    def _baltaks(structures, faction='BalTaks', **resources):
        p = {'faction': faction, 'structures': structures, 'research_tracks': {'terraforming': 0},
             'gaiaformers_total': 1, 'gaiaformers_deployed': 0, 'gaiaformers_in_gaia_area': 0,
             'resources': {'ore': 0, 'credits': 0, 'knowledge': 0, 'qic': 0, 'spent_gaia_formers': 0,
                           'power': {'bowl1': 0, 'bowl2': 0, 'bowl3': 0}}}
        power = resources.pop('power', {})
        p['resources'].update(resources)
        p['resources']['power'].update(power)
        return p

    def test_r1_route_unreachable_in_the_147r_and_148b_dumps(self):
        from bgg_openings.fixed import r1_reachable
        academy = {'next': {'ore': 6, 'credits': 6}, 'total': {'ore': 6, 'credits': 6}, 'lab': False}
        # 147r dump: lab + mine, ore 4 credits 9 QIC 1, bowl II 4, gaiaformer already used, TF 1.
        p = self._baltaks([{'hex': '-9,2', 'kind': 'ResearchLab'}], ore=4, credits=9, qic=1,
                          power={'bowl1': 2, 'bowl2': 4})
        p['research_tracks']['terraforming'] = 1
        p['gaiaformers_in_gaia_area'] = 1
        self.assertFalse(r1_reachable({'used_power_actions': [6, 2]}, p, academy))
        # 148b dump: two labs, ore 1 credits 4 QIC 1, a free gaiaformer, bowl I 3, TF 1.
        p = self._baltaks([{'hex': '-9,2', 'kind': 'ResearchLab'}], ore=1, credits=4, qic=1,
                          power={'bowl1': 3})
        p['research_tracks']['terraforming'] = 1
        self.assertFalse(r1_reachable({'used_power_actions': [6, 2, 3, 4]}, p, academy))
        # Same 147r stock with terraforming still at 0 and 4 knowledge: research 1 pays it.
        p = self._baltaks([{'hex': '-9,2', 'kind': 'ResearchLab'}], ore=4, credits=9, knowledge=4)
        p['gaiaformers_in_gaia_area'] = 1
        self.assertTrue(r1_reachable({'used_power_actions': [6, 2]}, p, academy))

    def test_r1_route_counts_the_whole_trading_station_lab_academy_chain(self):
        from bgg_openings.fixed import chain_need, r1_reachable
        s = node([], rnd=1)
        p = self._baltaks([{'hex': '0,0', 'kind': 'TradingStation'}], ore=5, credits=11, knowledge=4)
        p['gaiaformers_in_gaia_area'] = 1
        s['state']['players'] = [p]
        chain = chain_need(s, '0,0', 'Science')
        self.assertEqual(chain['total'], {'ore': 9, 'credits': 11})
        self.assertEqual(chain['next'], {'ore': 3, 'credits': 5})
        self.assertTrue(chain['lab'])
        # 5 ore + 2 (terraforming 1 by research or by the lab tile, only one of them) = 7 < 9.
        self.assertFalse(r1_reachable(s['state'], p, chain))
        p['resources']['qic'] = 2
        self.assertTrue(r1_reachable(s['state'], p, chain))
        p['resources'].update(qic=0, power={'bowl1': 0, 'bowl2': 0, 'bowl3': 4})
        self.assertTrue(r1_reachable(s['state'], p, chain))  # power action: 4 power -> 2 ore
        s['state']['used_power_actions'] = [3]
        self.assertFalse(r1_reachable(s['state'], p, chain))  # only 4 power -> 1 ore by conversion

    def test_r1_route_pushes_terraforming_research_and_blocks_second_lab_mine_pass(self):
        research = {'type': 'ResearchAdvance', 'track': 'Terraforming'}
        mine = {'type': 'Build', 'coord': '1,0'}
        lab = {'type': 'Upgrade', 'coord': '2,0', 'to': 'ResearchLab', 'tech_tile_choice': None}
        s = node([research, mine, lab, {'type': 'Pass'}], rnd=1)
        p = self._baltaks([{'hex': '0,0', 'kind': 'ResearchLab'}, {'hex': '2,0', 'kind': 'TradingStation'}],
                          faction='Xenos', ore=4, credits=9, knowledge=4)
        p['gaiaformers_in_gaia_area'] = 1
        s['state']['players'] = [p]
        def child(**changes):
            c = copy.deepcopy(s)
            q = c['state']['players'][0]
            for key, value in changes.items():
                if key in q['resources']:
                    q['resources'][key] = value
                else:
                    q[key] = value
            return FakeEnv(c)
        env = FakeEnv(s, {
            0: child(ore=6, knowledge=0, research_tracks={'terraforming': 1}),
            1: child(ore=3, credits=7, structures=p['structures']+[{'hex': '1,0', 'kind': 'Mine'}]),
            2: child(ore=1, credits=4, structures=[p['structures'][0], {'hex': '2,0', 'kind': 'ResearchLab'}]),
            3: FakeEnv(s)})
        result, audit = enforce(env, s, [(1, 'research'), (9, 'mine'), (9, 'lab'), (0, 'pass')], {})
        self.assertEqual(audit['mode'], 'fund-opening')
        self.assertEqual(audit['r1_route'], ['0,0'])
        self.assertFalse(blocked(result[0]))
        self.assertTrue(all(blocked(r) for r in result[1:]))
        # Without the knowledge the academy is out of reach this round: free choice (E392).
        p['resources']['knowledge'] = 0
        result, audit = enforce(env, s, [(1, 'research'), (9, 'mine'), (9, 'lab'), (0, 'pass')], {})
        self.assertEqual(audit['r1_route'], [])
        self.assertEqual(audit['mode'], 'no-funded-progress-found')
        self.assertFalse(any(blocked(r) for r in result))

    def _ts_case(self, actions, children, **resources):
        s = node(actions, rnd=1)
        p = self._baltaks([{'hex': '0,0', 'kind': 'TradingStation'}], faction='Xenos', **resources)
        p['gaiaformers_in_gaia_area'] = 1
        s['state']['players'] = [p]
        envs = {}
        for i, changes in enumerate(children):
            c = copy.deepcopy(s)
            q = c['state']['players'][0]
            for key, value in changes.items():
                (q['resources'] if key in q['resources'] else q)[key] = value
            envs[i] = FakeEnv(c)
        return FakeEnv(s, envs), s

    def test_conversion_that_breaks_the_route_is_blocked(self):
        # TS, 7 ore 4 credits, 4 power in bowl III, TF 0: the 7-credit power action + the lab's
        # terraforming tile reach lab+academy (9 ore 11 credits); power->credit would spend that power.
        convert = {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 1}
        action = {'type': 'PowerAction', 'id': 4}
        env, s = self._ts_case(
            [convert, action, {'type': 'Pass'}],
            [{'credits': 5, 'power': {'bowl1': 1, 'bowl2': 0, 'bowl3': 3}},
             {'credits': 11, 'power': {'bowl1': 4, 'bowl2': 0, 'bowl3': 0}}, {}],
            ore=7, credits=4, power={'bowl3': 4})
        result, audit = enforce(env, s, [(5, 'convert'), (1, 'action'), (0, 'pass')], {})
        self.assertEqual(audit['r1_route'], ['0,0'])
        self.assertTrue(blocked(result[0]))
        self.assertFalse(blocked(result[1]))
        self.assertTrue(blocked(result[2]))

    def test_lab_tech_choice_must_keep_the_route(self):
        # TS, 7 ore 11 credits, nothing else: only the lab with the terraforming tile (+2 ore)
        # leaves the academy payable this round.
        up = lambda track: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                            'tech_tile_choice': {'kind': 'Standard', 'track': track}}
        lab = [{'hex': '0,0', 'kind': 'ResearchLab'}]
        env, s = self._ts_case(
            [up('Terraforming'), up('Science'), {'type': 'Pass'}],
            [{'ore': 6, 'credits': 6, 'structures': lab, 'research_tracks': {'terraforming': 1}},
             {'ore': 4, 'credits': 6, 'structures': lab}, {}],
            ore=7, credits=11)
        result, audit = enforce(env, s, [(1, 'tf'), (9, 'science'), (0, 'pass')], {})
        self.assertEqual(audit['mode'], 'core-or-mine-progress')
        self.assertFalse(blocked(result[0]))
        self.assertTrue(blocked(result[1]) and blocked(result[2]))

    def test_factory_enables_only_explicit_new_config_not_old_sessions(self):
        from coaching.server import teacher_factory
        config = {'seed': 'test', 'delta_factions': []}
        self.assertFalse(teacher_factory(config)([], {}).fixed_openings)
        self.assertTrue(teacher_factory({**config, 'fixed_openings': True})([], {}).fixed_openings)


class NativeFixedTests(unittest.TestCase):
    @unittest.skip(RECORDING_STALE)
    def test_burn_conversion_qic_chain_completes_core_without_cash_detour(self):
        from gaia_rl import Environment
        data = json.loads((Path(__file__).parent/'fixtures/burn-core-funding.json').read_text())
        env = Environment(data['seed'], 2000)
        for action in data['actions']:
            s = json.loads(env.snapshot_json())
            env.step(s['decision_id'], next(i for i, c in enumerate(s['candidates']) if c == action))
        actor = json.loads(env.snapshot_json())['player']
        policy = Policies(fixed_openings=True, delta_factions=('HadschHallas', 'Taklons'))
        actions = []
        for _ in range(4):
            s = json.loads(env.snapshot_json())
            scores = policy.rank(env, s)
            i = best_index(scores, range(len(scores)))
            actions.append(s['candidates'][i]['action'])
            env.step(s['decision_id'], i)
        self.assertEqual([a.get('kind') for a in actions[:3]], ['BurnPower', 'PowerToOre', 'QicToOre'])
        self.assertEqual([a['count'] for a in actions[:3]], [1, 1, 1])
        self.assertEqual(actions[-1]['to'], {'Academy': 'Science'})
        for _ in range(64):
            s = json.loads(env.snapshot_json())
            if s['player'] == actor and 'ActionPhase' in s['state']['phase']:
                break
            i = next((i for i, c in enumerate(s['candidates']) if c['action']['type'] == 'Pass'), 0)
            env.step(s['decision_id'], i)
        end_player = s['state']['players'][actor]
        self.assertTrue(completed(end_player))

    @unittest.skip(RECORDING_STALE)
    def test_academy_choice_is_not_tied_to_the_extra_mine(self):
        from gaia_rl import Environment
        data = json.loads((Path(__file__).parent/'fixtures/last-mine-budget.json').read_text())
        env = Environment(data['seed'], 2000)
        seen = set()
        for n, action in enumerate(data['actions']):
            s = json.loads(env.snapshot_json())
            if n in (45, 49):
                policy = Policies(fixed_openings=True, delta_factions=('HadschHallas', 'Taklons'))
                scores = policy.rank(env, s)
                index = best_index(scores, range(len(scores)))
                self.assertNotIn('next_mine_funded', policy.fixed_audit)
                chosen = s['candidates'][index]['action']
                self.assertEqual(chosen['to'], {'Academy': 'Science'})
                self.assertEqual(json.loads(env.snapshot_json()), s)
                seen.add(n)
            env.step(s['decision_id'], next(i for i, c in enumerate(s['candidates']) if c == action))
        self.assertEqual(seen, {45, 49})

    @unittest.skip(RECORDING_STALE)
    def test_expired_reserve_still_prioritizes_a_real_core_upgrade(self):
        import time
        from four_factions.quick import fallback
        from four_factions.test_preparation import root
        env, s = root()
        result = fallback(env, s, {}, deadline=time.monotonic()-1, fixed_openings=True)
        self.assertEqual(s['candidates'][result['index']]['action']['type'], 'Upgrade')
        self.assertEqual(result['fixed_opening']['target'], 'PlanetaryInstitute')

    @unittest.skip(RECORDING_STALE)
    def test_recorded_preparation_instead_of_pass_and_minimum_qic(self):
        from gaia_rl import Environment
        data = json.loads((Path(__file__).parent/'fixtures/coached-r1.json').read_text())
        env = Environment(data['seed'], 2000)
        expected = {57: ('PowerAction', None), 65: ('ResearchAdvance', None),
                    69: ('FreeAction', 'QicToOre')}
        checked = set()
        for n, action in enumerate(data['actions']):
            s = json.loads(env.snapshot_json())
            if n in expected:
                original = env.snapshot_json()
                policy = Policies(fixed_openings=True, delta_factions=('HadschHallas', 'Taklons'))
                ranks = policy.rank(env, s)
                index = best_index(ranks, range(len(ranks)))
                chosen = s['candidates'][index]['action']
                self.assertEqual((chosen['type'], chosen.get('kind')), expected[n])
                if n == 69:
                    self.assertEqual(chosen['count'], 1)
                self.assertEqual(env.snapshot_json(), original)
                checked.add(n)
            index = next(i for i, c in enumerate(s['candidates']) if c == action)
            env.step(s['decision_id'], index)
        self.assertEqual(checked, set(expected))

    @unittest.skip(RECORDING_STALE)
    def test_native_fixed_core_is_prioritized_over_pass_without_changing_menu(self):
        from four_factions.test_preparation import root
        env, s = root()
        original = env.snapshot_json()
        policy = Policies(fixed_openings=True)
        scores = policy.rank(env, s)
        index = best_index(scores, range(len(scores)))
        self.assertEqual(s['candidates'][index]['action']['type'], 'Upgrade')
        self.assertEqual(policy.fixed_audit['target'], 'PlanetaryInstitute')
        self.assertEqual(env.snapshot_json(), original)
        self.assertTrue(policy.clone().fixed_openings)


if __name__ == '__main__':
    unittest.main()
