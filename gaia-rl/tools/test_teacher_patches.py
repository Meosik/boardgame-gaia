"""symmetric_pass: exact against native passes, and only unpassed action-phase states change."""
import copy
import json
import os
import time
import unittest
from unittest import mock

import fast_teacher
fast_teacher.install()
import budget_teacher
from gaia_rl import Environment
import teacher_patches as tp
from current_actions.conservation import BLOCKED, PREFIX

SEED = 'geo-quartet-24'   # Taklons, Geodens, Xenos, Terrans


def play(rounds=2):
    """Yield (env, snapshot) for every decision of an easy-level game up to `rounds`."""
    from four_factions.timed import TimedPreparationTeacher
    budget_teacher.install(0)
    budget_teacher.set_horizon(2)
    env = Environment(SEED, 2000)
    teacher = TimedPreparationTeacher(SEED, bgg_openings=True, shared_factions=True)
    teacher.bind(env)
    snapshot = json.loads(env.snapshot_json())
    while not env.is_terminal() and snapshot['state']['round'] <= rounds:
        yield env, snapshot
        decision_id, index = teacher.choose(snapshot)
        before = snapshot
        env.step(decision_id, index)
        snapshot = json.loads(env.snapshot_json())
        teacher.observe(before, index, snapshot)


class SymmetricPassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.states = [(None, s) for _, s in play()]

    def test_booster_pass_vp_matches_native_passes(self):
        checked = 0
        for _, snapshot in self.states:
            player = snapshot['state']['players'][snapshot['player']]
            if player['advanced_tech_tiles']:
                continue
            for index, candidate in enumerate(snapshot['candidates']):
                if candidate.get('action', {}).get('type') == 'Pass':
                    env = Environment.from_state_json(json.dumps(snapshot['state']), 2000)
                    fresh = json.loads(env.snapshot_json())
                    self.assertEqual(fresh['candidates'], snapshot['candidates'])
                    env.step(fresh['decision_id'], index)
                    after = json.loads(env.snapshot_json())
                    gained = after['state']['players'][snapshot['player']]['vp']-player['vp']
                    self.assertEqual(tp.booster_pass_vp(snapshot['state'], player), gained)
                    checked += 1
                    break
        self.assertGreater(checked, 4)

    def test_only_unpassed_action_phase_states_gain_the_pass_terms(self):
        from faction_teachers.profiles import profiles
        changed = unchanged = 0
        for _, snapshot in self.states:
            state = snapshot['state']
            for actor, player in enumerate(state['players']):
                home = profiles()[player['faction']].home
                delta = (tp.symmetric_potential(state, actor, home=home)
                         - tp._original(state, actor, home=home))
                if state['round'] >= 1 and not player['passed'] and tp._action_phase(state):
                    expected = tp.booster_pass_vp(state, player)+max(
                        (tp.booster_income_value(b) for b in state['boosters']), default=0)
                    self.assertAlmostEqual(delta, expected)
                    changed += 1
                else:
                    self.assertEqual(delta, 0)
                    unchanged += 1
        self.assertGreater(changed, 0)
        self.assertGreater(unchanged, 0)

    def test_charge_phase_keeps_the_pass_terms_while_a_charge_is_pending(self):
        from faction_teachers.profiles import profiles
        pending = [s['state'] for _, s in self.states
                   if isinstance(s['state']['phase'], dict) and 'ChargePowerPending' in s['state']['phase']]
        self.assertGreater(len(pending), 0)
        self.assertFalse(tp._guide['charge_phase'])
        checked = 0
        for state in pending:
            self.assertFalse(tp._action_phase(state))
            for actor, player in enumerate(state['players']):
                home = profiles()[player['faction']].home
                base = tp._original(state, actor, home=home)
                self.assertEqual(tp.symmetric_potential(state, actor, home=home)-base, 0)
                with mock.patch.dict(tp._guide, {'charge_phase': True}):
                    self.assertTrue(tp._action_phase(state))
                    delta = tp.symmetric_potential(state, actor, home=home)-base
                if state['round'] >= 1 and not player['passed']:
                    expected = tp.booster_pass_vp(state, player)+max(
                        (tp.booster_income_value(b) for b in state['boosters']), default=0)
                    self.assertAlmostEqual(delta, expected)
                    checked += 1
                else:
                    self.assertEqual(delta, 0)
        self.assertGreater(checked, 0)

    def test_factory_rebinds_every_user_of_potential(self):
        teacher = tp.symmetric_pass(SEED, bgg_openings=True, shared_factions=True)
        import four_factions.preparation as preparation
        import four_factions.teacher as native
        import four_factions.quick as quick
        for module in (preparation, native, quick):
            self.assertIs(module.potential, tp.symmetric_potential)
        self.assertTrue(hasattr(teacher, 'choose'))


if __name__ == '__main__':
    unittest.main()


class GeodensGuideTests(unittest.TestCase):
    def test_geodens_proposals_put_cheap_new_types_first_and_leave_others_alone(self):
        from faction_teachers.paths import goals as tree_goals
        checked = 0
        for _, snapshot in play(rounds=3):
            state = snapshot['state']
            player = state['players'][snapshot['player']]
            if 'ActionPhase' not in state['phase']:
                continue
            original = tree_goals(snapshot)
            ordered = tp.geodens_goals(snapshot, original)
            if player['faction'] != 'Geodens':
                self.assertIs(ordered, original)
                continue
            self.assertTrue(set(original) <= set(ordered))
            costs = [tp._colony_cost(state, player, tp._target_coord(g)) for g in ordered if tp._target_coord(g)]
            self.assertEqual(costs, sorted(costs))
            checked += 1
        self.assertGreater(checked, 0)

    def test_colony_cost_lost_fleet_planet_steps(self):
        # Lost Fleet: ProtoPlanet fixed 3 steps, Asteroid gaiaformer (0); ring planets use the faction value.
        from unittest import mock
        import economy.teacher as economy
        import four_factions.value as value
        state = {'board': {'hexes': {'h': {'planet': {'planet_type': 'Terra'}}}}, 'players': []}
        def cost(faction, kind, **extra):
            state['board']['hexes']['h']['planet']['planet_type'] = kind
            player = {'faction': faction, 'structures': [{'hex': 's'}], 'resources': {'qic': 0}, **extra}
            with mock.patch.object(economy, 'path_distance', lambda *a: 0), \
                    mock.patch.object(value, 'navigation', lambda p: 1):
                return tp._colony_cost(state, player, 'h')
        self.assertEqual(cost('Darkanians', 'Terra'), (False, 1))
        self.assertEqual(cost('SpaceGiants', 'Terra'), (False, 2))
        self.assertEqual(cost('Moweyds', 'Terra', expensive_terraforming_planet_types=['Terra']), (False, 3))
        self.assertEqual(cost('Moweyds', 'Terra', expensive_terraforming_planet_types=['Swamp']), (False, 1))
        for faction in ('Darkanians', 'Xenos'):
            self.assertEqual(cost(faction, 'Asteroid', gaiaformers_total=1), (False, 0), faction)
            self.assertEqual(cost(faction, 'Asteroid'), (False, 3), faction)   # no free gaiaformer
            self.assertEqual(cost(faction, 'ProtoPlanet'), (False, 3), faction)

    def test_only_geodens_rollouts_use_the_second_income_boundary(self):
        import four_factions.preparation as preparation
        states = {s['state']['players'][s['player']]['faction']: s for _, s in play(rounds=1)}
        budget_teacher.set_horizon(1)
        tp.install_geodens_guide()
        seen = {}
        configured = preparation.reached_horizon

        def fake(env, snapshot, *args, **kwargs):
            seen[snapshot['state']['players'][snapshot['player']]['faction']] = preparation.reached_horizon
            return {}
        preparation.rollout.__wrapped__, original = fake, preparation.rollout.__wrapped__
        try:
            for faction, snapshot in states.items():
                preparation.rollout(None, snapshot)
        finally:
            preparation.rollout.__wrapped__ = original
        self.assertIs(seen['Geodens'], configured.__wrapped__)
        self.assertIs(seen['Taklons'], configured)
        self.assertIs(preparation.reached_horizon, configured)


class OpeningBudgetTests(unittest.TestCase):
    """opening_budget keeps the ore and credits the round-1 target's upgrades still cost (B14 §4,
    IR01: academy first, the mine last and only with 1 ore 1 credit to spare)."""
    def setUp(self):
        self.saved = dict(tp._guide)
        self.addCleanup(lambda: tp._guide.update(self.saved))

    def test_budget_pays_counts_extra_qic(self):
        # lab 223 pair-006 BalTaks: ore 4, qic 1, one spare gaiaformer, owed 6 ore 6 credits
        held = {'ore': 4, 'credits': 7, 'qic': 1, 'power': {'bowl3': 0}}
        self.assertFalse(tp._budget_pays(held, 6, 6))
        self.assertTrue(tp._budget_pays(held, 6, 6, extra_qic=1))

    def test_gaiaformer_qic_only_for_baltaks(self):
        from bgg_openings.fixed import _gaiaformer_qic
        player = {'faction': 'BalTaks', 'gaiaformers_total': 1, 'gaiaformers_deployed': 0,
                  'gaiaformers_in_gaia_area': 0, 'resources': {'spent_gaia_formers': 0}}
        self.assertEqual(_gaiaformer_qic(player), 1)
        self.assertEqual(_gaiaformer_qic({**player, 'faction': 'Geodens'}), 0)

    def test_chain_costs_count_only_the_upgrades_still_owed(self):
        from bgg_openings.catalog import parse_buildings as b
        self.assertEqual(tp.chain_costs(b('2M'), b('1AC+2M'), 'Geodens'), (11, 17))
        self.assertEqual(tp.chain_costs(b('2M'), b('1AC+2M'), 'Geodens', ts_credits=3), (11, 14))
        self.assertEqual(tp.chain_costs(b('1TS+2M'), b('1AC+2M'), 'Geodens'), (9, 11))
        self.assertEqual(tp.chain_costs(b('1RL+2M'), b('1AC+2M'), 'Geodens'), (6, 6))
        self.assertEqual(tp.chain_costs(b('1AC+2M'), b('1AC+2M'), 'Geodens'), (0, 0))
        self.assertEqual(tp.chain_costs(b('3M'), b('1RL+5M'), 'Xenos'), (5, 11))   # mines deferred
        self.assertEqual(tp.chain_costs(b('2M'), b('1PI+1TS+2M'), 'Geodens'), (8, 18))
        self.assertIsNone(tp.chain_costs(b('1PI+2M'), b('1AC+2M'), 'Terrans'))

    @staticmethod
    def snapshot(ore, credits, structures, candidates, qic=0, bowl3=0):
        player = {'faction': 'Geodens', 'resources': {'ore': ore, 'credits': credits, 'knowledge': 3,
                                                       'qic': qic, 'power': {'bowl3': bowl3}},
                  'structures': structures}
        return {'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player],
                          'board': {'hexes': {}}},
                'player': 0, 'decision_id': 'd', 'candidates': [{'action': a} for a in candidates]}

    class Env:
        """fork(decision, i) returns the i-th prepared snapshot."""
        def __init__(self, after):
            self.after = after

        def fork(self, decision_id, index):
            text = json.dumps(self.after[index])
            return type('Fork', (), {'snapshot_json': staticmethod(lambda: text)})()

    def test_moves_that_break_the_budget_are_blocked_chain_upgrades_and_free_moves_are_not(self):
        from bgg_openings.catalog import parse_buildings
        from current_actions.conservation import blocked
        lab = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'ResearchLab', 'hex': '1,0'}]
        academy = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': {'Academy': 'Science'}, 'hex': '1,0'}]
        three = lab+[{'kind': 'Mine', 'hex': '2,0'}]
        before = self.snapshot(6, 15, lab, [
            {'type': 'Build', 'coord': '2,0'},
            {'type': 'Upgrade', 'coord': '1,0', 'to': {'Academy': 'Science'}},
            {'type': 'ResearchAdvance', 'track': 'Science'},
            {'type': 'PowerAction', 'id': 6, 'coord': '2,0'},
            {'type': 'FreeAction', 'kind': 'QicToOre', 'count': 1},
            {'type': 'Upgrade', 'coord': '0,0', 'to': 'TradingStation'},
            {'type': 'Pass', 'booster_id': 1}])
        after = [self.snapshot(5, 13, three, []),                      # the mine: 5 < 6 owed
                 self.snapshot(0, 9, academy, []),                      # the academy itself
                 self.snapshot(6, 15, lab, []),                         # research: nothing spent
                 self.snapshot(4, 15, three, []),                       # terraform + mine
                 self.snapshot(7, 15, lab, []),                         # funding
                 self.snapshot(4, 9, [{'kind': 'TradingStation', 'hex': '0,0'}, lab[1]], []),
                 self.snapshot(6, 15, lab, [])]
        scores = [(10.0, 'mine'), (9.0, 'academy'), (8.0, 'research'), (7.0, 'power'),
                  (6.0, 'qic'), (5.0, 'second ts'), (1.0, 'pass')]
        target = parse_buildings('1AC+2M')
        masked = tp.opening_budget_scores(self.Env(after), before, scores, target, float('inf'))
        self.assertEqual([blocked(s) for s in masked], [True, False, False, True, False, True, False])
        self.assertIn('6 ore 6 credits', masked[0][1])
        # With ore to spare the mine stays: 8 - 1 = 7 >= 6.
        roomy = self.snapshot(8, 15, lab, [{'type': 'Build', 'coord': '2,0'}])
        masked = tp.opening_budget_scores(self.Env([self.snapshot(7, 13, three, [])]), roomy,
                                          scores[:1], target, float('inf'))
        self.assertFalse(blocked(masked[0]))
        # A QIC (1 → 1 ore) and bowl-III power (3 → 1 ore, 1 → 1 credit) count as payment: after
        # the mine 5 ore + 1 QIC pays the academy (066 p003 paid it with QIC→ore)...
        funded = self.snapshot(6, 15, lab, [{'type': 'Build', 'coord': '2,0'},
                                            {'type': 'PowerAction', 'id': 2, 'coord': '2,0'}], qic=1)
        after = [self.snapshot(5, 13, three, [], qic=1), self.snapshot(5, 13, three, [], qic=0)]
        masked = tp.opening_budget_scores(self.Env(after), funded, scores[:2], target, float('inf'))
        self.assertEqual([blocked(s) for s in masked], [False, True])   # ...spending the QIC does not
        powered = self.snapshot(6, 15, lab, [{'type': 'Build', 'coord': '2,0'}], bowl3=3)
        masked = tp.opening_budget_scores(self.Env([self.snapshot(5, 13, three, [], bowl3=3)]),
                                          powered, scores[:1], target, float('inf'))
        self.assertFalse(blocked(masked[0]))
        # Credits: 7 owed 6 after a 6-credit TS... power left after the ore gap pays credits too.
        tight = self.snapshot(6, 9, lab, [{'type': 'Build', 'coord': '2,0'}], bowl3=3)
        masked = tp.opening_budget_scores(self.Env([self.snapshot(5, 7, three, [], bowl3=3)]),
                                          tight, scores[:1], target, float('inf'))
        self.assertFalse(blocked(masked[0]))          # 5 ore + 3 power → 6 ore, 7 credits >= 6
        tight['candidates'].append({'action': {'type': 'Pass', 'booster_id': 1}})   # keeps one open
        masked = tp.opening_budget_scores(self.Env([self.snapshot(5, 5, three, [], bowl3=3)]),
                                          tight, [scores[0], scores[-1]], target, float('inf'))
        self.assertTrue(blocked(masked[0]))           # power used for ore, 5 credits < 6
        self.assertFalse(blocked(masked[1]))
        # Target reached, or not round 1: untouched.
        done = self.snapshot(0, 9, academy, [{'type': 'Build', 'coord': '2,0'}])
        one = scores[:1]
        self.assertIs(tp.opening_budget_scores(self.Env([]), done, one, target, float('inf')), one)
        before['state']['round'] = 2
        self.assertIs(tp.opening_budget_scores(self.Env(after), before, scores, target, float('inf')),
                      scores)

    def test_the_first_chain_step_mine_to_trading_station_is_never_budgeted(self):
        # 067/068 p001: Geodens 9 ore, 1 QIC, no bowl-III power, target 1AC+2M. After the 2-ore TS
        # the lab and academy still owe 9 ore 11 credits, more than 7 ore + 1 QIC — but the TS is
        # the chain's own first step, so it must stay open; only the new mine is budgeted.
        from bgg_openings.catalog import parse_buildings
        from current_actions.conservation import blocked
        mines = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'Mine', 'hex': '1,0'}]
        ts = [{'kind': 'TradingStation', 'hex': '0,0'}, mines[1]]
        before = self.snapshot(9, 15, mines, [
            {'type': 'Upgrade', 'coord': '0,0', 'to': 'TradingStation'},
            {'type': 'Build', 'coord': '2,0'}], qic=1)
        after = [self.snapshot(7, 9, ts, [], qic=1),
                 self.snapshot(8, 13, mines+[{'kind': 'Mine', 'hex': '2,0'}], [], qic=1)]
        masked = tp.opening_budget_scores(self.Env(after), before, [(10.0, 'ts'), (9.0, 'mine')],
                                          parse_buildings('1AC+2M'), float('inf'))
        self.assertEqual([blocked(s) for s in masked], [False, True])
        self.assertIn('11 ore', masked[1][1])

    def test_budget_guard_blocks_nothing_while_the_chain_cannot_be_paid(self):
        # 068 p001 Taklons: 7 ore, 1 QIC, no bowl-III power against TS 2 + RL 3 + AC 6 = 11 ore.
        from bgg_openings.catalog import parse_buildings
        from current_actions.conservation import blocked
        mines = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'Mine', 'hex': '1,0'}]
        before = self.snapshot(7, 15, mines, [{'type': 'Build', 'coord': '2,0'},
                                              {'type': 'Pass', 'booster_id': 1}], qic=1)
        after = [self.snapshot(6, 13, mines+[{'kind': 'Mine', 'hex': '2,0'}], [], qic=1)]
        scores = [(9.0, 'mine'), (1.0, 'pass')]
        target = parse_buildings('1AC+2M')
        masked = tp.opening_budget_scores(self.Env(after), before, scores, target, float('inf'))
        self.assertTrue(blocked(masked[0]))                       # without the guard: reserved anyway
        tp._guide['budget_guard'] = True
        self.assertIs(tp.opening_budget_scores(self.Env(after), before, scores, target, float('inf')), scores)
        # 7 ore + 1 QIC + 9 power/3 = 11 ore and 20 credits >= 17 pay the chain: the mine is budgeted again.
        payable = self.snapshot(7, 20, mines, [{'type': 'Build', 'coord': '2,0'},
                                               {'type': 'Pass', 'booster_id': 1}], qic=1, bowl3=9)
        masked = tp.opening_budget_scores(self.Env([self.snapshot(6, 18, mines+[{'kind': 'Mine', 'hex': '2,0'}], [], qic=1, bowl3=9)]),
                                          payable, scores, target, float('inf'))
        self.assertTrue(blocked(masked[0]))

    def test_budget_never_closes_every_open_move(self):
        # lab 224 BalTaks: after a burn only PowerAction 7 was open (the rest blocked by fixed.py:247)
        # and the budget blocked it too -> "No eligible continuation". The scores stay as given.
        from bgg_openings.catalog import parse_buildings
        from current_actions.conservation import blocked
        mines = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'Mine', 'hex': '1,0'}]
        before = self.snapshot(7, 15, mines, [{'type': 'Build', 'coord': '2,0'},
                                              {'type': 'Pass', 'booster_id': 1}], qic=1)
        after = [self.snapshot(6, 13, mines+[{'kind': 'Mine', 'hex': '2,0'}], [], qic=1)]
        scores = [(9.0, 'mine'), (BLOCKED, PREFIX+'burn spends only')]
        target = parse_buildings('1AC+2M')
        masked = tp.opening_budget_scores(self.Env(after), before, scores, target, float('inf'))
        self.assertIs(masked, scores)
        self.assertFalse(blocked(masked[0]))

    def test_opening_release_hands_round_one_back_once_the_upgrades_are_built(self):
        import bgg_openings.planning as planning
        from bgg_openings.catalog import parse_buildings
        saved = planning.select_action
        self.addCleanup(setattr, planning, 'select_action', saved)
        planning.select_action = lambda env, snapshot, scores, target, policies, deadline: 0
        tp.install_opening_release()
        academy = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': {'Academy': 'Science'}, 'hex': '1,0'}]
        lab = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'ResearchLab', 'hex': '1,0'}]
        candidates = [{'type': 'Build', 'coord': '2,0'}, {'type': 'ExploreSpaceship', 'ship': 'Eclipse'}]
        scores = [(15.9, 'mine'), (17.1, 'ship')]
        target = parse_buildings('1AC+2M')
        done = self.snapshot(3, 9, academy, candidates)
        self.assertEqual(planning.select_action(None, done, scores, target, None, float('inf')), 1)
        owing = self.snapshot(6, 15, lab, candidates)
        self.assertEqual(planning.select_action(None, owing, scores, target, None, float('inf')), 0)

    def test_tile_track_reads_the_chosen_track_or_the_slot(self):
        state = {'round': 1, 'phase': {'ActionPhase': {}},
                 'research_board': {'tech_tile_slots': [9, 7, 8, 6, 4, 2, 3, 10, 5]},
                 'players': [{'faction': 'Geodens', 'tech_tiles': []}]}
        self.assertEqual(tp._tile_track(state, {'kind': 'Standard', 'tile': 4, 'advance_track': None}), 'Economy')
        self.assertEqual(tp._tile_track(state, {'kind': 'Standard', 'tile': 2, 'advance_track': None}), 'Science')
        self.assertIsNone(tp._tile_track(state, {'kind': 'Standard', 'tile': 10, 'advance_track': None}))
        self.assertEqual(tp._tile_track(state, {'kind': 'Standard', 'tile': 10, 'advance_track': 'Economy'}), 'Economy')

    def test_opt_in_factories_set_only_their_flags(self):
        # Built in subprocesses: a factory rebinds module-level functions for the whole process, which
        # would leak into the tests that run after this one. The flags are the opt-in parts that stay
        # after the 2026-10-19 pruning (stack-parts.md B); the base factory sets none of them.
        import os
        import subprocess
        import sys
        env = {**os.environ, 'PYTHONPATH': os.pathsep.join(sys.path)}
        flags = "tp._guide['former_use'], tp._guide['opening_budget'], tp._guide['budget_guard'], " \
                "tp._guide['opening_release'], tp._guide['academy_economy'], tp._guide['research_when_land'], " \
                "tp._guide['track_income']"
        expected = {'guide_r1_charge3_lf_more_vm_lf_ts_ships': ['False']*6 + ['False', 'False'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_former': ['True'] + ['False']*5 + ['False', 'False'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_budget': ['False', 'True'] + ['False']*4 + ['False', 'False'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_land': ['False']*5 + ['True', 'False', 'False'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_income': ['False']*6 + ['sweet', 'False'],
                    # byfaction: the wrappers are installed, the module flags stay off, the table decides.
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction': ['False']*6 + ['False', 'True'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide': ['False']*6 + ['False', 'True'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_fed': ['False']*6 + ['False', 'False'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_tokens': ['False']*6 + ['False', 'False'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_shipmine': ['False']*6 + ['False', 'False'],
                    'guide_r1_charge3_lf_more_vm_lf_ts_ships_endgame': ['False']*6 + ['False', 'False']}
        flags += ", tp._guide['byfaction']"
        for factory, want in expected.items():
            code = f"import teacher_patches as tp\ntp.{factory}({SEED!r})\nprint({flags})"
            out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, check=True,
                                 env=env).stdout
            self.assertEqual(out.split(), want, factory)

    def test_menu1_all_factory_turns_on_every_faction_part(self):
        # Subprocess like the test above: the factory rebinds module-level functions for the whole process.
        import os
        import subprocess
        import sys
        env = {**os.environ, 'PYTHONPATH': os.pathsep.join(sys.path)}
        code = ("import teacher_patches as tp\n"
                "tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all('geo-quartet-1050620', "
                "bgg_openings=True, shared_factions=True)\n"
                "print(tp._guide['plan_menu'], tp._guide['menu_first'], tp._guide['resolved_parts'], "
                "tp._guide['weak_factions'], 'opening_res' in tp._faction_parts('Taklons'), "
                "'opening_only' in tp._faction_parts('HadschHallas'))\n"
                "import four_factions.preparation as p\n"
                "outer = p.Policies.rank\n"
                "print(tp.fed_remember_scores in [c.cell_contents for c in outer.__closure__] "
                "and outer._gaia_asteroid_hold and outer._dead_tile and outer._rebellion_ts)")
        out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, check=True,
                             env=env).stdout
        # The last word: the federation / token comparisons read the final ranking (outermost recorder, debate 1/1),
        # and gaia_asteroid_hold is installed inside it.
        self.assertEqual(out.split(), ['True', '1', 'True', 'True', 'True', 'True', 'True'])

    def test_faction_parts_come_from_the_tables(self):
        # Base stack: only the faction parts of BASE_FACTION_PARTS; a faction not in the table has none.
        self.assertEqual(tp._faction_parts('Xenos'), set())
        self.assertEqual(tp._faction_parts('HadschHallas'), set())
        self.assertEqual(tp._faction_parts('Geodens'), {'geodens_guide', 'geodens_two_incomes', 'geodens_r1_research'})
        self.assertEqual(tp._faction_parts('Terrans'), {'terrans_gaia_late', 'track_income'})   # E18
        self.assertEqual(tp._faction_parts('Taklons'), {'brainstone_ships', 'taklons_pi_token'})
        self.assertTrue(tp._early_terrans_gaia({'round': 2, 'players': [{'faction': 'Terrans'}]}, 0))
        self.assertFalse(tp._early_terrans_gaia({'round': 2, 'players': [{'faction': 'Xenos'}]}, 0))
        # ships_byfaction adds the measured candidates and nothing for the others.
        tp._guide['byfaction'] = True                      # restored by setUp's cleanup
        self.assertEqual(tp._faction_parts('Terrans'), {'terrans_gaia_late', 'track_income'})
        self.assertEqual(tp._faction_parts('Geodens') - tp.BASE_FACTION_PARTS['Geodens'], {'former_use'})
        self.assertEqual(tp._faction_parts('Taklons') - tp.BASE_FACTION_PARTS['Taklons'],
                         {'opening_budget', 'budget_guard', 'opening_release'})
        self.assertEqual(tp._faction_parts('Xenos'), set())
        self.assertFalse(tp._part({'faction': 'Taklons'}, 'track_income'))
        for faction in ('Gleens', 'Ambas', 'Itars', 'Nevlas', 'Firaks', 'BalTaks', 'Ivits', 'Bescods', 'Lantids', 'HadschHallas'):
            self.assertEqual(tp._faction_parts(faction), {'track_set'}, faction)
        self.assertNotIn('track_set', tp._faction_parts('Terrans'))

    def test_mj01_corrects_the_track_tables_only_when_on(self):
        levels = {t: 0 for t in tp.TRACK_KEYS.values()}
        firaks, terrans = {'faction': 'Firaks', 'research_tracks': levels}, {'faction': 'Terrans', 'research_tracks': levels}
        self.assertEqual(tp._track_steps_table(firaks), tp.TRACK_STEPS['Firaks'])
        self.assertEqual(tp._faction_tracks(terrans), tp.FACTION_TRACKS['Terrans'])
        self.assertNotIn('economy', tp._track_caps(terrans))
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        self.assertEqual(tp._track_steps_table(firaks)[0], (1, 'economy', 2))   # MJ01-21
        self.assertEqual(tp._track_caps(firaks)['economy'], 2)                  # MJ01-10, every faction
        self.assertEqual(tp._track_caps(firaks)['navigation'], 2)               # TRACK_CAPS kept
        self.assertEqual(tp._track_caps(terrans, table=False), {'economy': 2, 'gaia': 1})
        self.assertNotIn('gaia', tp._faction_tracks(terrans))                    # MJ01-23 replaces T2
        state = {'round': 1, 'players': [dict(terrans, research_tracks=dict(levels, gaia=1))]}
        self.assertNotIn('gaia', [t for t, _ in tp._plan_tracks(state, 0)])

    def test_track_set_orders_research_onto_the_faction_tracks_unless_a_rule_chose(self):
        tp._guide['byfaction'] = True                      # restored by setUp's cleanup
        player = {'faction': 'Gleens', 'research_tracks': {t: 0 for t in tp.TRACK_KEYS.values()}}
        snapshot = {'player': 0, 'state': {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player]},
                    'candidates': [{'action': {'type': 'ResearchAdvance', 'track': 'Economy'}},
                                   {'action': {'type': 'ResearchAdvance', 'track': 'Navigation'}},
                                   {'action': {'type': 'Build', 'coord': '0,0'}}]}
        lifted = tp.track_set_scores(None, snapshot, [(5.0, 'a'), (3.0, 'b'), (9.0, 'c')])
        self.assertEqual([s[0] for s in lifted], [3.0, 5.0, 9.0])          # Gleens: Navigation over Economy, the mine untouched
        self.assertIn('track_set', lifted[1][1])
        lifted = tp.track_set_scores(None, snapshot, [(5.0, 'a; research when: Economy now'), (3.0, 'b'), (9.0, 'c')])
        self.assertEqual([s[0] for s in lifted], [5.0, 3.0, 9.0])          # a situational rule chose: untouched
        snapshot['state']['round'] = 6
        scores = [(5.0, 'a'), (3.0, 'b'), (9.0, 'c')]
        self.assertIs(tp.track_set_scores(None, snapshot, scores), scores)   # round 6 is free
        snapshot['state']['round'] = 2
        player['faction'] = 'Xenos'
        self.assertIs(tp.track_set_scores(None, snapshot, scores), scores)   # not a track_set faction
        tp._guide['byfaction'] = False
        player['faction'] = 'Gleens'
        self.assertIs(tp.track_set_scores(None, snapshot, scores), scores)   # base stack: off

    def test_faction_guide_parts_are_on_only_with_the_guide_flag(self):
        tp._guide['byfaction'] = True                      # restored by setUp's cleanup
        self.assertEqual(tp._faction_parts('BalTaks'), {'track_set'})
        self.assertEqual(tp._faction_parts('Moweyds'), set())
        tp._guide['faction_guide'] = True
        self.assertEqual(tp._faction_parts('BalTaks'), {'track_set', 'track_steps', 'track_caps', 'building_limits',
                                                        'opening_only', 'fixed_academy', 'opening_budget', 'budget_guard',
                                                        'opening_release', 'tile_prefs'})
        self.assertEqual(tp._faction_parts('Moweyds'), {'track_set'})
        self.assertEqual(tp._faction_parts('Darkanians'), {'track_set', 'track_steps'})
        self.assertEqual(tp._faction_parts('Xenos'), {'niche_tracks'})
        self.assertEqual(tp._faction_parts('Terrans'), {'terrans_gaia_late', 'track_income'})
        for faction in tp.GUIDE_FACTION_PARTS:
            self.assertIn(faction, tp.FACTION_TRACKS, faction)
            for _, track, _ in tp.TRACK_STEPS.get(faction, ()):
                self.assertIn(track, tp.TRACK_NAMES)
        for faction, caps in tp.TRACK_CAPS.items():
            self.assertTrue(set(caps) <= set(tp.TRACK_NAMES), faction)

    def test_opening_only_cuts_the_baltaks_catalog_to_the_academy_openings(self):
        import bgg_openings.catalog as catalog
        import bgg_openings.planning as planning
        saved = catalog.load_catalog, planning.load_catalog
        self.addCleanup(lambda: (setattr(catalog, 'load_catalog', saved[0]),
                                 setattr(planning, 'load_catalog', saved[1])))
        tp.install_opening_only()
        full = saved[0]()
        self.assertEqual(catalog.load_catalog()['BalTaks'], full['BalTaks'])      # part off: unchanged
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        rows = catalog.load_catalog()
        self.assertEqual([r.label for r in rows['BalTaks']], ['1AC+1M', '1AC+2M'])
        self.assertEqual(rows['Taklons'], full['Taklons'])
        self.assertIs(planning.load_catalog, catalog.load_catalog)
        self.assertEqual(rows['HadschHallas'], full['HadschHallas'])               # weak_factions off
        tp._guide['weak_factions'] = True
        rows = catalog.load_catalog()
        for faction in tp.WEAK_FACTION_PARTS:
            self.assertEqual({r.label for r in rows[faction]}, set(tp.OPENING_ONLY[faction]), faction)
        self.assertFalse(any('PI' in r.label for r in rows['HadschHallas']))
        self.assertFalse(any(r.label.startswith('1RL') and 'TS' not in r.label for r in rows['Itars']))
        self.assertEqual(rows['Ambas'], full['Ambas'])                             # source_parts off
        tp._guide.update(weak_factions=False, source_parts=True)
        rows = catalog.load_catalog()
        for faction, labels in tp.OPENING_ONLY.items():
            if faction in tp.SOURCE_FACTION_PARTS and 'opening_only' in tp.SOURCE_FACTION_PARTS[faction]:
                self.assertEqual({r.label for r in rows[faction]}, set(labels), faction)   # every label in the table
        self.assertEqual(rows['HadschHallas'], full['HadschHallas'])

    def test_track_steps_src_replaces_the_guide_order(self):
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        player = {'faction': 'Nevlas', 'research_tracks': {'economy': 1, 'science': 1}}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'Science'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(9.0, 'eco'), (4.0, 'sci')]
        self.assertIs(tp.track_steps_scores(None, snapshot, scores), scores)        # Nevlas has no track_steps
        tp._guide['source_parts'] = True
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [4.0, 9.0])
        player['research_tracks']['science'] = 3
        self.assertIs(tp.track_steps_scores(None, snapshot, scores), scores)        # Science 3 reached
        player.update(faction='Lantids', research_tracks={'economy': 1, 'navigation': 1})
        actions[1] = {'type': 'ResearchAdvance', 'track': 'Navigation'}
        scores = [(4.0, 'eco'), (9.0, 'nav')]
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [9.0, 4.0])   # Economy 2 first
        tp._guide['source_parts'] = False
        self.assertEqual(tp.track_steps_scores(None, snapshot, scores), scores)     # guide order: Navigation 2
        tp._guide['source_tracks'] = True                                            # E59 (ㄱ): the track order alone
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [9.0, 4.0])
        for faction in tp.SOURCE_FACTION_PARTS:
            self.assertEqual(tp._faction_parts(faction) & (tp.SOURCE_FACTION_PARTS[faction] - tp.SOURCE_TRACK_PARTS),
                             set(), faction)                                         # no opening_only, no building_due
        self.assertIn('track_steps_src', tp._faction_parts('Ivits'))
        self.assertNotIn('opening_only', tp._faction_parts('Ambas'))
        tp._guide['source_tracks'] = False

    def test_resolved_parts_order_openings_and_pick_science_by_condition(self):
        tp._guide.update(byfaction=True, faction_guide=True, source_parts=True)   # restored by setUp's cleanup
        self.assertNotIn('opening_res', tp._faction_parts('Terrans'))
        player = {'faction': 'Terrans', 'booster': None, 'structures': [{'kind': 'Mine', 'hex': '0,0'}],
                  'research_tracks': {'economy': 1, 'science': 1}}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player], 'board': {'spaceship_tiles': {}},
                 'round_tiles': [{'condition': 'BuildMine'}]*6,
                 'research_board': {'advanced_tech_tiles': [None]*6}}
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        self.assertEqual(tp.guide_opening_labels('Terrans', snapshot), tp.UIQOO_OPENINGS['Terrans'])   # flag off
        tp._guide['resolved_parts'] = True
        self.assertEqual(tp.guide_opening_labels('Terrans', snapshot)[0], '1PI+2M')
        self.assertEqual(tp.guide_opening_labels('Terrans', snapshot)[-1], '1AC+1M')
        self.assertEqual(tp.guide_opening_labels('Taklons', snapshot)[0], '1AC+2M')
        self.assertEqual(tp.guide_opening_labels('Terrans'), tp.UIQOO_OPENINGS['Terrans'])   # no snapshot: guide
        # Darkanians: no terraforming at hand -> academy first; the booster or TF Mars in reach -> institute first.
        player['faction'] = 'Darkanians'
        self.assertEqual(tp.darkanian_terraforming(snapshot), 0)
        self.assertEqual(tp.guide_opening_labels('Darkanians', snapshot)[0], '1AC+1M')
        player['booster'] = tp.TERRAFORM_BOOSTER
        self.assertEqual(tp.guide_opening_labels('Darkanians', snapshot)[0], '1PI+1TS+2M')
        player['booster'] = None
        state['board']['spaceship_tiles'] = {'TFMars': '5,0'}
        self.assertEqual(tp.darkanian_terraforming(snapshot), 0)                                  # 5 away
        state['board']['spaceship_tiles'] = {'TFMars': '2,0'}
        self.assertEqual(tp.darkanian_terraforming(snapshot), 1)
        # science_when: Economy 2 by default, Science when round 5 or 6 scores research steps.
        player['faction'] = 'Ivits'
        actions = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'Science'}]
        snapshot['candidates'] = [{'action': a} for a in actions]
        scores = [(4.0, 'eco'), (9.0, 'sci')]
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [9.0, 4.0])   # Economy 2 first
        state['round_tiles'] = [{'condition': 'BuildMine'}]*5 + [{'condition': 'ResearchAdvance'}]
        self.assertEqual(tp.track_steps_scores(None, snapshot, scores), scores)                       # Science first
        # An S/A Advanced tile above Science (LF2-11), or S/A tiles on half the tracks.
        state['round_tiles'] = [{'condition': 'BuildMine'}]*6
        state['research_board']['advanced_tech_tiles'] = [15, 16, 19, 3, 4, 8]       # research step 2 above Science
        self.assertTrue(tp.science_first(state, player))
        state['research_board']['advanced_tech_tiles'] = [15, 16, 19, 3, 4, 21]      # 3 ore: B tier, one S/A on board
        self.assertFalse(tp.science_first(state, player))
        state['research_board']['advanced_tech_tiles'] = [11, 7, 19, 3, 4, 21]       # three S/A tiles
        self.assertTrue(tp.science_first(state, player))
        # Round-1 tech federation (LF token 12 on a ship in reach): Terrans PI+TS first, Xenos the institute.
        player.update(faction='Xenos')
        state['spaceship_boards'] = [{'id': 'Rebellion', 'federation_token': 12}]
        state['board']['spaceship_tiles'] = {'Rebellion': '6,0'}
        self.assertFalse(tp.tech_federation_reachable(snapshot))
        self.assertEqual(tp.guide_opening_labels('Xenos', snapshot)[0], '1RL+5M')
        state['board']['spaceship_tiles'] = {'Rebellion': '1,1'}
        self.assertTrue(tp.tech_federation_reachable(snapshot))
        self.assertEqual(tp.guide_opening_labels('Xenos', snapshot)[0], '1PI+1TS+1M')
        player['faction'] = 'Terrans'
        self.assertEqual(tp.guide_opening_labels('Terrans', snapshot)[0], '1PI+1TS+2M')
        state['spaceship_boards'] = [{'id': 'Rebellion', 'federation_token': 9}]
        self.assertEqual(tp.guide_opening_labels('Terrans', snapshot)[0], '1PI+2M')
        # Itars: the first track follows the opening (institute -> Gaia 1, academy -> Economy 2).
        player.update(faction='Itars', research_tracks={'economy': 1, 'gaia': 0},
                      structures=[{'kind': {'Academy': 'Science'}, 'hex': '0,0'}])
        actions = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'GaiaProject'}]
        snapshot['candidates'] = [{'action': a} for a in actions]
        scores = [(4.0, 'eco'), (9.0, 'gaia')]
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [9.0, 4.0])
        player['structures'] = [{'kind': 'PlanetaryInstitute', 'hex': '0,0'}]
        self.assertEqual(tp.track_steps_scores(None, snapshot, scores), scores)
        self.assertIn('building_due', tp._faction_parts('Bescods'))
        self.assertEqual(tp.BUILDING_DUE['Bescods'], ('PlanetaryInstitute', 3))

    def test_building_due_puts_the_institute_first_among_big_buildings(self):
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        player = {'faction': 'Firaks', 'research_tracks': {}, 'structures': [{'kind': 'ResearchLab', 'hex': '0,0'}]}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'Upgrade', 'coord': '1,0', 'to': 'ResearchLab'},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'PlanetaryInstitute'},
                   {'type': 'Build', 'coord': '2,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(8.0, 'rl'), (5.0, 'pi'), (9.0, 'mine')]
        self.assertIs(tp.building_due_scores(None, snapshot, scores), scores)       # part off
        tp._guide['source_parts'] = True
        self.assertEqual([s[0] for s in tp.building_due_scores(None, snapshot, scores)], [5.0, 8.0, 9.0])
        state['round'] = 1
        self.assertIs(tp.building_due_scores(None, snapshot, scores), scores)       # before the due round
        state['round'] = 2
        player['structures'].append({'kind': 'PlanetaryInstitute', 'hex': '3,0'})
        self.assertIs(tp.building_due_scores(None, snapshot, scores), scores)       # already built
        player.update(faction='Itars', structures=[])
        self.assertIs(tp.building_due_scores(None, snapshot, scores), scores)       # Itars due round 3
        state['round'] = 3
        self.assertEqual([s[0] for s in tp.building_due_scores(None, snapshot, scores)], [5.0, 8.0, 9.0])

    def test_weak_faction_parts_are_on_only_with_their_flag(self):
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        self.assertNotIn('opening_only', tp._faction_parts('HadschHallas'))
        self.assertNotIn('building_limits', tp._faction_parts('HadschHallas'))
        tp._guide['weak_factions'] = True
        self.assertTrue({'opening_only', 'building_limits'} <= tp._faction_parts('HadschHallas'))
        self.assertIn('opening_only', tp._faction_parts('Itars'))
        self.assertIn('opening_only', tp._faction_parts('Firaks'))
        self.assertNotIn('opening_only', tp._faction_parts('Terrans'))

    def test_resolved_parts_qic_academy_and_rebellion_institute_exception(self):
        from current_actions.conservation import BLOCKED
        import bgg_openings.fixed as fixed
        saved_targets, saved_kind = dict(fixed.TARGETS), fixed.target_kind
        self.addCleanup(lambda: (fixed.TARGETS.clear(), fixed.TARGETS.update(saved_targets)))
        self.addCleanup(setattr, fixed, 'target_kind', saved_kind)
        tp._guide.update(byfaction=True, faction_guide=True, source_parts=True)   # restored by setUp's cleanup
        tp.install_fixed_academy()
        self.assertEqual(tp.academy_target('BalTaks'), 'Science')
        self.assertEqual(fixed.target_kind('BalTaks'), {'Academy': 'Science'})
        tp._guide['resolved_parts'] = True
        self.assertEqual(tp.academy_target('BalTaks'), 'Qic')
        self.assertEqual(fixed.target_kind('BalTaks'), {'Academy': 'Qic'})
        self.assertEqual(fixed.target_kind('Xenos'), {'Academy': 'Science'})
        self.assertEqual(fixed.target_kind('Terrans'), 'PlanetaryInstitute')
        # HadschHallas: no institute in rounds 1-2 unless the Rebellion is ours to reach and no rival (explored,
        # 3 QIC) can press its 3-QIC action now.
        player = {'faction': 'HadschHallas', 'research_tracks': {}, 'structures': [{'kind': 'Mine', 'hex': '0,0'}],
                  'explored_ships': [], 'resources': {'qic': 1}}
        rival = {'faction': 'Terrans', 'structures': [{'kind': 'Mine', 'hex': '8,0'}], 'explored_ships': [],
                 'resources': {'qic': 3}}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player, rival],
                 'board': {'spaceship_tiles': {}}}
        actions = [{'type': 'Upgrade', 'coord': '0,0', 'to': {'Academy': 'Science'}},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'PlanetaryInstitute'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(4.0, 'ac'), (9.0, 'pi')]
        self.assertFalse(tp.rebellion_reachable(snapshot))
        self.assertEqual([s[0] for s in tp.building_limits_scores(None, snapshot, scores)], [4.0, BLOCKED])
        state['board']['spaceship_tiles'] = {'Rebellion': '2,0'}
        self.assertTrue(tp.rebellion_reachable(snapshot))                           # rival not explored
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)   # exception: institute allowed
        rival['explored_ships'] = [tp.REBELLION]                                    # explored and 3 QIC: a rival
        self.assertFalse(tp.rebellion_reachable(snapshot))
        rival['resources']['qic'] = 2                                               # explored but short of QIC
        self.assertTrue(tp.rebellion_reachable(snapshot))
        state['board']['spaceship_tiles'] = {'Rebellion': '6,0'}                   # out of range, not explored
        self.assertFalse(tp.rebellion_reachable(snapshot))
        player['explored_ships'] = [tp.REBELLION]                                   # already on the ship
        self.assertTrue(tp.rebellion_reachable(snapshot))
        player['explored_ships'] = []
        tp._guide['resolved_parts'] = False
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)   # no building_limits without a flag

    def test_hadsch_hallas_first_token_is_six_credits_and_the_replay_is_compared_first(self):
        tp._guide.update(byfaction=True, faction_guide=True, source_parts=True, resolved_parts=True)   # setUp restores
        player = {'faction': 'HadschHallas', 'structures': [{'kind': 'Mine', 'hex': '0,0'}],
                  'federation_tokens': [], 'gray_federation_tokens': []}
        state = {'round': 3, 'phase': {'ActionPhase': {}}, 'players': [player]}
        fed = {'type': 'FormFederation', 'hexes': ['0,0', '1,0'], 'satellite_hexes': []}
        actions = [{**fed, 'token': {'source': 'Supply', 'kind': 1}},
                   {**fed, 'token': {'source': 'Supply', 'kind': 5}},
                   {**fed, 'hexes': ['0,0', '2,0'], 'token': {'source': 'Supply', 'kind': 1}},
                   {'type': 'Build', 'coord': '3,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(9.0, 'vp12'), (6.0, 'credits6'), (8.0, 'other hexes'), (7.0, 'mine')]
        lifted = tp.fed_token_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [6.0, 9.0, 8.0, 7.0])              # same hexes: the 6-credit token
        self.assertIn('fed_token_credits', lifted[1][1])
        player['federation_tokens'] = [5]
        self.assertIs(tp.fed_token_scores(None, snapshot, scores), scores)          # first federation only
        player['federation_tokens'] = []
        tp._guide['resolved_parts'] = False
        self.assertIs(tp.fed_token_scores(None, snapshot, scores), scores)          # part off
        tp._guide['resolved_parts'] = True
        # replay_first: the institute built, a legal replay in the remembered ranking -> compared first.
        actions = [{'type': 'TwilightReplayFederationToken', 'token_kind': 5}, {'type': 'Build', 'coord': '3,0'}]
        snapshot['candidates'] = [{'action': a} for a in actions]
        scores = [(2.0, 'replay'), (9.0, 'mine')]
        tp.fed_remember_scores(None, snapshot, scores)
        self.assertIsNone(tp.replay_first_goal(snapshot))                           # no institute yet
        player['structures'].append({'kind': 'PlanetaryInstitute', 'hex': '1,0'})
        goal = tp.replay_first_goal(snapshot)
        self.assertEqual((goal.family, goal.first), ('root', 0))
        player['faction'] = 'Terrans'
        self.assertIsNone(tp.replay_first_goal(snapshot))                           # HadschHallas only

    def test_itars_academy_kind_and_hadsch_hallas_track_by_neighbour(self):
        from current_actions.conservation import BLOCKED
        tp._guide.update(byfaction=True, faction_guide=True, source_parts=True, resolved_parts=True)   # setUp restores
        player = {'faction': 'Itars', 'research_tracks': {}, 'structures': [{'kind': 'TradingStation', 'hex': '0,0'}]}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'Upgrade', 'coord': '0,0', 'to': {'Academy': 'Qic'}},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': {'Academy': 'Science'}},
                   {'type': 'Build', 'coord': '2,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(9.0, 'qic ac'), (5.0, 'science ac'), (7.0, 'mine')]
        lifted = tp.academy_kind_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [BLOCKED, 5.0, 7.0])               # the QIC academy is out
        self.assertIn('academy_kind', lifted[0][1])
        scores = [(5.0, 'qic ac'), (9.0, 'science ac'), (7.0, 'mine')]
        self.assertEqual([s[0] for s in tp.academy_kind_scores(None, snapshot, scores)],
                         [BLOCKED, 9.0, 7.0])                                        # out even when not the best
        player['faction'] = 'BalTaks'
        scores = [(9.0, 'qic ac'), (5.0, 'science ac'), (7.0, 'mine')]
        self.assertIs(tp.academy_kind_scores(None, snapshot, scores), scores)       # no such rule for BalTaks
        # HadschHallas rounds 1-2: Navigation 2 with a rival within two hexes, Economy 2 otherwise.
        player.update(faction='HadschHallas', research_tracks={'economy': 0, 'navigation': 0},
                      structures=[{'kind': 'Mine', 'hex': '0,0'}])
        rival = {'faction': 'Terrans', 'structures': [{'kind': 'Mine', 'hex': '5,0'}]}
        state['players'].append(rival)
        actions = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'Navigation'}]
        snapshot['candidates'] = [{'action': a} for a in actions]
        scores = [(4.0, 'eco'), (9.0, 'nav')]
        self.assertFalse(tp.rival_adjacent(state, 0))
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [9.0, 4.0])   # Economy 2
        rival['structures'] = [{'kind': 'Mine', 'hex': '2,0'}]
        self.assertTrue(tp.rival_adjacent(state, 0))
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [4.0, 9.0])   # Navigation 2 already best
        scores = [(9.0, 'eco'), (4.0, 'nav')]
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [4.0, 9.0])   # Navigation 2
        state['round'] = 3
        self.assertEqual([s[0] for s in tp.track_steps_scores(None, snapshot, scores)], [9.0, 4.0])   # from round 3 the guide's Economy 2

    def test_fixed_academy_wraps_rank_for_the_faction_with_the_part_in_round_one(self):
        import bgg_openings.fixed as fixed
        import four_factions.preparation as p
        saved_rank, saved_targets = p.Policies.rank, dict(fixed.TARGETS)
        self.addCleanup(setattr, p.Policies, 'rank', saved_rank)
        self.addCleanup(lambda: (fixed.TARGETS.clear(), fixed.TARGETS.update(saved_targets)))
        for name in ('_cover', 'r1_reachable', 'target_kind'):
            self.addCleanup(setattr, fixed, name, getattr(fixed, name))
        calls = []
        p.Policies.rank = lambda self, env, snapshot: [(1.0, 'x')]
        with mock.patch.object(fixed, 'enforce', lambda env, snap, scores, memory: (calls.append(1) or [(2.0, 'y')], {})):
            tp.install_fixed_academy()
            self.assertEqual(fixed.TARGETS['BalTaks'], 'Science')
            self.assertEqual(fixed.target_kind('BalTaks'), {'Academy': 'Science'})
            policies = mock.Mock(memory={})
            snapshot = {'player': 0, 'state': {'round': 1, 'phase': {'ActionPhase': {}},
                                               'players': [{'faction': 'BalTaks', 'resources': {}}]},
                        'candidates': [{'action': {'type': 'Pass'}}]}
            self.assertEqual(p.Policies.rank(policies, None, snapshot), [(1.0, 'x')])   # part off
            tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
            self.assertEqual(p.Policies.rank(policies, None, snapshot), [(2.0, 'y')])
            snapshot['state']['round'] = 2
            self.assertEqual(p.Policies.rank(policies, None, snapshot), [(1.0, 'x')])   # round 1 only
            snapshot['state'].update(round=1, players=[{'faction': 'Taklons'}])
            self.assertEqual(p.Policies.rank(policies, None, snapshot), [(1.0, 'x')])   # no part
        self.assertEqual(len(calls), 1)

    def test_round_one_academy_route_takes_formers_not_knowledge(self):
        # E491, lab 155 row 32 on: the coach counted formers as ore but never let the conversion through.
        import bgg_openings.fixed as fixed
        import four_factions.preparation as p
        self.addCleanup(setattr, p.Policies, 'rank', p.Policies.rank)
        saved_targets = dict(fixed.TARGETS)
        self.addCleanup(lambda: (fixed.TARGETS.clear(), fixed.TARGETS.update(saved_targets)))
        for name in ('_cover', 'r1_reachable', 'target_kind'):
            self.addCleanup(setattr, fixed, name, getattr(fixed, name))
        tp.install_fixed_academy()
        tp._guide.update(byfaction=True, faction_guide=True)

        def snapshot(ore, credits, qic, knowledge=0, formers=2):
            player = {'faction': 'BalTaks', 'research_tracks': {'terraforming': 0, 'gaia': 3},
                      'structures': [{'kind': 'ResearchLab', 'hex': 'a'}, {'kind': 'Mine', 'hex': 'b'}],
                      'gaiaformers_total': formers, 'gaiaformers_deployed': 0, 'gaiaformers_in_gaia_area': 0,
                      'resources': {'ore': ore, 'credits': credits, 'knowledge': knowledge, 'qic': qic,
                                    'spent_gaia_formers': 0, 'power': {'bowl1': 2, 'bowl2': 0, 'bowl3': 0}}}
            return {'player': 0, 'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]},
                    'candidates': [{'action': {'type': 'Build', 'coord': 'c'}},
                                   {'action': {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1}}]}
        scores = [(9.0, 'mine'), (1.0, 'former')]
        self.assertEqual(tp.academy_former_index(snapshot(4, 6, 0), scores), 1)
        self.assertIsNone(tp.academy_former_index(snapshot(4, 6, 1), scores))       # the QIC in hand goes first
        self.assertIsNone(tp.academy_former_index(snapshot(6, 6, 0), scores))       # payable: build
        self.assertIsNone(tp.academy_former_index(snapshot(3, 6, 0), scores))       # 3 ore short, 2 formers: no route
        self.assertIsNone(tp.academy_former_index(snapshot(4, 5, 0, knowledge=4), scores))   # knowledge is not a credit
        chain = {'total': {'ore': 6, 'credits': 6}, 'lab': False}
        poor = snapshot(4, 5, 0, knowledge=4)['state']
        self.assertFalse(fixed.r1_reachable(poor, poor['players'][0], chain))       # nor over the banned Terraforming research

    def test_value_max_keeps_only_catalog_labels_as_the_saved_target(self):
        def run(faction, target):
            snapshot = {'player': 1, 'state': {'players': [{'faction': 'Xenos'}, {'faction': faction}]}}
            result = {'index': 0, 'selected': 'x', 'memory': {},
                      'plans': [{'complete': True, 'value': 5.0, 'first': 3, 'goal': f'BGG-R1-{target}',
                                 'family': 'bgg-opening', 'goal_spec': {'target': target}}]}
            tp._value_max(snapshot, result)
            self.assertEqual(result['index'], 3)
            return result['memory'].get('_bgg_targets', {})
        self.assertEqual(run('BalTaks', '1AC+1M'), {'1': '1AC+1M'})
        self.assertEqual(run('Moweyds', '1RL+4M'), {})      # Lost Fleet: no BGG table, nothing saved

    def test_fed_cluster_moves_the_mine_next_to_our_unfederated_buildings(self):
        player = {'faction': 'Terrans', 'research_tracks': {},
                  'structures': [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'Mine', 'hex': '5,5'}],
                  'federated_hexes': ['5,5']}
        empty = {'planet': None, 'structures': [], 'satellites': []}
        board = {'hexes': {f'{q},{r}': dict(empty) for q in range(-6, 8) for r in range(-6, 8)},
                 'spaceship_tiles': {}}
        snapshot = {'player': 0, 'state': {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player],
                                           'board': board},
                    'candidates': [{'action': {'type': 'Build', 'coord': '3,0'}},     # far
                                   {'action': {'type': 'Build', 'coord': '1,0'}},     # next to 0,0
                                   {'action': {'type': 'Build', 'coord': '5,6'}},     # next to a federated mine only
                                   {'action': {'type': 'Pass'}}]}
        scores = [(9.0, 'far'), (5.0, 'near'), (7.0, 'fed'), (8.0, 'pass')]
        self.assertIs(tp.fed_cluster_scores(None, snapshot, scores), scores)   # part off
        tp._guide['fed'] = True                                                 # restored by setUp's cleanup
        lifted = tp.fed_cluster_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [5.0, 9.0, 7.0, 8.0])
        self.assertIn('fed_cluster', lifted[1][1])
        snapshot['state']['round'] = 6
        self.assertIs(tp.fed_cluster_scores(None, snapshot, scores), scores)   # round 6 is free
        snapshot['state']['round'] = 2
        best_near = [(5.0, 'far'), (9.0, 'near'), (7.0, 'fed'), (8.0, 'pass')]
        self.assertIs(tp.fed_cluster_scores(None, snapshot, best_near), best_near)
        # No adjacent mine: distance 2 (one satellite) is the nearest and leads over distance 3.
        snapshot['candidates'][1] = {'action': {'type': 'Build', 'coord': '2,0'}}
        lifted = tp.fed_cluster_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [5.0, 9.0, 7.0, 8.0])
        # Distance 2 but the hex between (2,0 and 0,0 share only 1,0) is a planet: no satellite can
        # link it, not near.
        board['hexes']['1,0'] = {**empty, 'planet': {'planet_type': 'Terra', 'owner': None}}
        self.assertIs(tp.fed_cluster_scores(None, snapshot, scores), scores)
        board['hexes']['1,0'] = dict(empty)
        self.assertEqual([s[0] for s in tp.fed_cluster_scores(None, snapshot, scores)], [5.0, 9.0, 7.0, 8.0])
        # Nearest at distance 3 or more: nothing near, untouched.
        snapshot['candidates'][1] = {'action': {'type': 'Build', 'coord': '0,4'}}
        self.assertIs(tp.fed_cluster_scores(None, snapshot, scores), scores)
        # A mine next to a federation joins it, and a building next to a federation seeds none.
        snapshot['candidates'][1] = {'action': {'type': 'Build', 'coord': '5,4'}}      # next to federated 5,5
        self.assertIs(tp.fed_cluster_scores(None, snapshot, scores), scores)
        player['structures'].append({'kind': 'Mine', 'hex': '4,5'})                  # next to the federation
        snapshot['candidates'][1] = {'action': {'type': 'Build', 'coord': '3,5'}}      # next to 4,5 only
        self.assertIs(tp.fed_cluster_scores(None, snapshot, scores), scores)

    def test_fed_cluster_prefers_a_mine_that_bridges_two_groups(self):
        tp._guide['fed'] = True                                                 # restored by setUp's cleanup
        empty = {'planet': None, 'structures': [], 'satellites': []}
        board = {'hexes': {f'{q},{r}': dict(empty) for q in range(-6, 9) for r in range(-6, 9)},
                 'spaceship_tiles': {}}
        player = {'faction': 'Xenos', 'research_tracks': {}, 'federated_hexes': [],
                  'structures': [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'Mine', 'hex': '4,0'}]}
        state = {'round': 3, 'phase': {'ActionPhase': {}}, 'players': [player], 'board': board}
        # Linking 0,0 and 4,0 takes 3 satellites; a mine on 2,0 leaves 2 (one each side): -1.
        link = tp._link_costs(state, ['0,0', '4,0'], set())
        self.assertEqual((link('2,0'), link('1,0'), link('0,3')), (-1, -1, 2))
        snapshot = {'player': 0, 'state': state,
                    'candidates': [{'action': {'type': 'Build', 'coord': '0,3'}},
                                   {'action': {'type': 'Build', 'coord': '2,0'}},
                                   {'action': {'type': 'Build', 'coord': '1,0'}}]}
        lifted = tp.fed_cluster_scores(None, snapshot, [(9.0, 'far'), (6.0, 'bridge'), (5.0, 'next')])
        self.assertEqual([s[0] for s in lifted], [6.0, 9.0, 5.0])
        self.assertIn('satellites -1', lifted[1][1])

    def _fed_plan_fixture(self, structures, planets=(), federated=(), rnd=2):
        empty = {'planet': None, 'structures': [], 'satellites': []}
        hexes = {f'{q},{r}': dict(empty) for q in range(-6, 13) for r in range(-6, 13)}
        for coord in planets:
            hexes[coord] = {**empty, 'planet': {'planet_type': 'Terra', 'owner': None}}
        tracks = {k: 0 for k in ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')}
        player = {'faction': 'Terrans', 'research_tracks': tracks, 'tech_tiles': [], 'covered_tech_tiles': [],
                  'structures': [{'kind': k, 'hex': h} for k, h in structures],
                  'federated_hexes': list(federated)}
        state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [player],
                 'board': {'hexes': hexes, 'spaceship_tiles': {}}}
        return {'player': 0, 'state': state}

    def test_fed_plan_goals_use_only_gaia_home_and_one_step_planets(self):
        tp._guide['fed_plan'] = True                                        # restored by setUp's cleanup
        kinds = {'-1,0': 'Desert', '0,-1': 'Oxide', '3,0': 'Gaia', '2,1': 'Transdim', '-2,0': 'ProtoPlanet'}
        snapshot = self._fed_plan_fixture([('Mine', '0,0'), ('TradingStation', '1,0')], list(kinds))
        for coord, planet_type in kinds.items():
            snapshot['state']['board']['hexes'][coord]['planet']['planet_type'] = planet_type
        player = snapshot['state']['players'][0]
        player.update(faction='Lantids', gaiaformers_total=0, resources={'spent_gaia_formers': 0})   # no Gaia track, no former
        goals = tp.fed_plan_goals(snapshot)
        coords = {s.coord for g in goals for s in g.steps if s.family == 'colony'}
        self.assertEqual(coords, {'0,-1', '3,0'})

    def test_fed_plan_goals_count_transdim_and_asteroid_when_former_or_eclipse_is_planned(self):
        tp._guide['fed_plan'] = True                                        # restored by setUp's cleanup

        from four_factions.preparation import Goal

        def colonies(faction, formers=0, explored=(), fit='Rebellion', menu=(), knowledge=0, gaia=0):
            # power 4 (mine, station, mine): one usable planet + a +2 upgrade reaches 7, so a single colony is plannable
            snapshot = self._fed_plan_fixture([('Mine', '0,0'), ('TradingStation', '1,0'), ('Mine', '0,1')], ['2,1', '-1,0'])
            hexes = snapshot['state']['board']['hexes']
            hexes['2,1']['planet']['planet_type'] = 'Transdim'
            hexes['-1,0']['planet']['planet_type'] = 'Asteroid'
            snapshot['state']['players'][0].update(
                faction=faction, gaiaformers_total=formers, resources={'spent_gaia_formers': 0, 'knowledge': knowledge},
                explored_ships=list(explored))
            snapshot['state']['players'][0]['research_tracks']['gaia'] = gaia
            with mock.patch.object(tp, '_ship_fit', return_value=(fit, 0)):
                goals = tp.fed_plan_goals(snapshot, menu=menu)
            return {s.coord for g in goals for s in g.steps if s.family == 'colony'}

        gaia1 = Goal('GaiaProject-1', 'research', target='GaiaProject', level=1)
        plan1 = Goal('track-plan-GaiaProject-1', 'ordered', steps=(gaia1,))
        gaia2 = Goal('GaiaProject-2', 'research', target='GaiaProject', level=2)
        # (a) user 11-27: Transdim only with a former or a former planned this round (a Gaia-0 faction: Lantids)
        self.assertEqual(colonies('Lantids'), set())
        self.assertEqual(colonies('Lantids', menu=[plan1], knowledge=4), {'2,1'})   # plan to Gaia 1, payable now
        self.assertEqual(colonies('Lantids', menu=[gaia1], knowledge=4), {'2,1'})   # bare research goal counts too
        self.assertEqual(colonies('Lantids', menu=[plan1], knowledge=3), set())     # not payable this round
        self.assertEqual(colonies('Lantids', menu=[gaia2], knowledge=4), set())     # level 2 brings no former
        # Terrans start on Gaia 1 with one former (engine setup, rulebook): the former makes Transdim usable at once;
        # once it is spent, the next Gaia step (level 2) brings none, so a Gaia research plan does not count.
        self.assertEqual(colonies('Terrans', formers=1), {'2,1', '-1,0'})
        self.assertEqual(colonies('Terrans', menu=[gaia2], knowledge=4, gaia=1), set())
        self.assertEqual(colonies('Lantids', formers=1), {'2,1', '-1,0'})   # (b) a former left: both
        self.assertEqual(colonies('Lantids', explored=[3]), {'-1,0'})       # (c) Eclipse explored: asteroid only
        self.assertEqual(colonies('Lantids'), set())                        # (d) nothing planned
        self.assertEqual(colonies('Lantids', fit='Eclipse'), {'-1,0'})      # Eclipse fitted

    def _two_mine_plan(self):
        from four_factions.preparation import Goal
        snapshot = self._fed_plan_fixture([('Mine', '0,0')], ['2,0', '4,0'])     # Terra: the Terrans home, no terraform
        snapshot['state']['players'][0]['resources'] = {'qic': 0}
        steps = (Goal('colony@2,0', 'colony', '2,0'), Goal('colony@4,0', 'colony', '4,0'))
        return snapshot, Goal('federation-plan-mines', 'ordered', steps=steps)

    def test_plan_cost_measures_the_next_mine_from_the_planned_one(self):
        snapshot, plan = self._two_mine_plan()
        with mock.patch.object(tp, '_faction_parts', return_value=set()):
            cost = tp._plan_cost(snapshot, plan)
        # Navigation 1: 2,0 is 2 away (1 QIC); 4,0 is 4 from 0,0 (2 QIC) but 2 from the planned 2,0 (1 QIC).
        self.assertEqual(cost['qic'], 2)
        self.assertEqual(cost['ore'], 2 * tp.MINE_COST['ore'])

    def test_plan_affordable_drops_a_federation_plan_the_budget_cannot_pay(self):
        snapshot, plan = self._two_mine_plan()
        rich = {'ore': 9, 'credits': 20, 'qic': 9, 'knowledge': 9}
        with mock.patch.object(tp, '_faction_parts', return_value=set()):
            with mock.patch.object(tp, '_plan_budget', return_value={**rich, 'ore': 2 * tp.MINE_COST['ore'] - 1}):
                self.assertFalse(tp.plan_affordable(snapshot, plan))             # one ore short: not generated
            with mock.patch.object(tp, '_plan_budget', return_value=rich):
                self.assertTrue(tp.plan_affordable(snapshot, plan))

    def test_eclipse_colony_counts_the_eclipse_asteroid_mine_only_with_fed_plan(self):
        from four_factions import preparation
        from four_factions.preparation import Goal
        saved = preparation.predicate_for
        self.addCleanup(setattr, preparation, 'predicate_for', saved)
        tp.install_eclipse_colony()
        tp.install_eclipse_colony()                                         # wraps once
        self.assertIs(preparation.predicate_for.__wrapped__, saved)
        snapshot = self._fed_plan_fixture([('Mine', '0,0')], ['-1,0'])
        snapshot['state']['board']['hexes']['-1,0']['planet'].update(planet_type='Asteroid', is_gaia_formed=False)
        goal = Goal('colony@-1,0', 'colony', '-1,0')
        eclipse = {'type': 'EclipseAsteroidMine', 'coord': '-1,0'}
        tp._guide['fed_plan'] = False
        self.assertFalse(preparation.predicate_for(snapshot, goal)(eclipse))   # baseline matcher without the part
        tp._guide['fed_plan'] = True                                        # restored by setUp's cleanup
        self.assertTrue(preparation.predicate_for(snapshot, goal)(eclipse))
        self.assertTrue(preparation.predicate_for(snapshot, goal)({'type': 'Build', 'coord': '-1,0'}))
        self.assertFalse(preparation.predicate_for(snapshot, goal)({'type': 'EclipseAsteroidMine', 'coord': '3,0'}))

    def test_fed_plan_goals_plan_the_federation_from_adjacent_power_three(self):
        near = ['-1,0', '0,-1', '3,0', '2,1', '-2,0']      # distance 1, 1, 2, 2, 2 from the group
        far = '4,0'                                         # distance 3: never a step
        group = [('Mine', '0,0'), ('TradingStation', '1,0')]
        snapshot = self._fed_plan_fixture(group, near + [far])
        tp._guide['fed_plan'] = False                                       # other tests' factories may leave it on
        self.assertEqual(tp.fed_plan_goals(snapshot), [])                   # part off
        tp._guide['fed_plan'] = True                                        # restored by setUp's cleanup
        goals = tp.fed_plan_goals(snapshot)
        self.assertTrue(goals and goals[0].name.startswith('federation-plan-'))
        self.assertTrue(all(g.family == 'ordered' for g in goals))
        by = {g.name: g for g in goals}
        # Fewest upgrades first; the mines-only plan (2 + 4 = 6 buildings) is dropped by the 5-building cap (E773).
        self.assertEqual([g.name for g in goals],
                         ['federation-plan-up1', 'federation-plan-up1-upfirst',
                          'federation-plan-up2', 'federation-plan-up2-upfirst'])
        self.assertEqual(by['federation-plan-up1-upfirst'].steps[0].family, 'upgrade')
        self.assertNotIn(far, {s.coord for g in goals for s in g.steps})
        up1 = by['federation-plan-up1'].steps
        self.assertEqual([(s.coord, s.target) for s in up1 if s.family == 'upgrade'], [('1,0', 'PlanetaryInstitute')])
        self.assertEqual(sum(s.family == 'colony' for s in up1), 3)
        up2 = by['federation-plan-up2'].steps
        self.assertEqual(sum(s.family == 'colony' for s in up2), 2)
        # Only two usable planets for 4 missing power: the rest comes from upgrades (user 2026-11-27).
        few = self._fed_plan_fixture(group, ['-1,0', '0,-1'])
        goals = tp.fed_plan_goals(few)
        self.assertEqual([g.name for g in goals], ['federation-plan-up2', 'federation-plan-up2-upfirst'])
        self.assertEqual([(s.family, s.coord, s.target) for s in goals[0].steps],
                         [('colony', '-1,0', None), ('colony', '0,-1', None),
                          ('upgrade', '0,0', 'TradingStation'), ('upgrade', '1,0', 'PlanetaryInstitute')])
        # Power 2 is too little to plan, power 7 is a federation already.
        low = self._fed_plan_fixture([('TradingStation', '0,0')], near)
        self.assertEqual(tp.fed_plan_goals(low), [])
        full = self._fed_plan_fixture([('TradingStation', '0,0'), ('TradingStation', '1,0'), ('Mine', '0,1'),
                                       ('Mine', '1,1'), ('Mine', '-1,1')], near)   # 2+2+1+1+1
        self.assertEqual(tp.fed_plan_goals(full), [])
        snapshot['state']['round'] = 6
        self.assertEqual(tp.fed_plan_goals(snapshot), [])                   # round 6 is free

    def test_fed_plan_goals_fed_by_r3_starts_plans_at_power_three_with_group2(self):
        saved = {k: tp._guide.get(k) for k in ('fed_plan', 'fed_group2', 'fed_by_r3')}
        self.addCleanup(tp._guide.update, saved)
        tp._guide.update(fed_plan=True, fed_group2=True)
        snapshot = self._fed_plan_fixture([('Mine', '0,0'), ('TradingStation', '1,0')], ['-1,0', '0,-1', '-2,0', '2,1'])
        tp._guide['fed_by_r3'] = False
        self.assertEqual(tp.fed_plan_goals(snapshot), [])                   # group2 starts at power 4
        tp._guide['fed_by_r3'] = True
        self.assertTrue(tp.fed_plan_goals(snapshot))                        # power 3 plans before the first federation
        snapshot['state']['round'] = 4
        self.assertEqual(tp.fed_plan_goals(snapshot), [])                   # after round 3 the old start holds

    def test_fed_plan_goals_hold_two_power_buildings_to_two_and_offer_ts3_once(self):
        tp._guide['fed_plan'] = True
        two = self._fed_plan_fixture([('TradingStation', '0,0'), ('TradingStation', '1,0')],
                                     ['-1,0', '0,-1', '2,1', '3,0'])
        names = {g.name for g in tp.fed_plan_goals(two)}
        self.assertNotIn('federation-plan-station', names)                   # no mine to upgrade
        self.assertIn('federation-plan-mines', names)
        # TS + TS + mine, one free planet: the default plans cannot reach 7 (institute is already ours).
        group = [('TradingStation', '0,0'), ('TradingStation', '1,0'), ('Mine', '0,1'),
                 ('PlanetaryInstitute', '10,10')]
        snapshot = self._fed_plan_fixture(group, ['-1,0'], federated=['10,10'])
        goals = tp.fed_plan_goals(snapshot)
        self.assertEqual([g.name for g in goals], ['federation-plan-ts3'])
        self.assertEqual([(s.family, s.coord) for s in goals[0].steps], [('colony', '-1,0'), ('upgrade', '0,1')])
        # Three trading stations already inside our federations: the exception was used.
        used = group + [('TradingStation', '10,11'), ('TradingStation', '11,10'), ('TradingStation', '9,11')]
        snapshot = self._fed_plan_fixture(used, ['-1,0'], federated=['10,10', '10,11', '11,10', '9,11'])
        self.assertEqual(tp.fed_plan_goals(snapshot), [])
        # No planet at all: even ts3 cannot finish.
        snapshot = self._fed_plan_fixture(group, [], federated=['10,10'])
        self.assertEqual(tp.fed_plan_goals(snapshot), [])

    def test_federation_progress_counts_at_most_two_two_power_buildings_with_fed_plan(self):
        snapshot = self._fed_plan_fixture([('TradingStation', '0,0'), ('TradingStation', '1,0'),
                                           ('TradingStation', '2,0'), ('Mine', '0,1')])
        state = snapshot['state']
        player = state['players'][0]
        tp._guide['fed_plan'] = False
        off = tp.federation_progress(state, player)
        tp._guide['fed_plan'] = True
        on = tp.federation_progress(state, player)
        self.assertLess(on, off)                                            # 2+2+0+1 = 5 against 7

    def _fed_progress3(self, structures, weight=1.0, federated=(), **player):
        snapshot = self._fed_plan_fixture(structures, federated=federated)
        state = snapshot['state']
        state['players'][0].update(player)
        self.addCleanup(tp._guide.pop, 'fed_progress3', None)               # a new key: setUp's update would keep it
        tp._guide['fed_progress3'] = weight
        return tp.federation_progress(state, state['players'][0])

    def test_fed_progress3_counts_every_federation_to_come_not_only_the_largest_group(self):
        two = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('Mine', '2,0'),
               ('Academy', '8,8'), ('TradingStation', '9,8'), ('TradingStation', '10,8')]
        self.assertAlmostEqual(self._fed_progress3(two), 2*tp.FED_PROGRESS_CHARGES/1.5)           # 7 + 7 power, two tokens
        tp._guide['fed_progress3'] = False
        state = self._fed_plan_fixture(two)['state']
        self.assertAlmostEqual(tp.federation_progress(state, state['players'][0]), 18/1.5)   # old term: largest only

    def test_fed_progress3_caps_a_directly_adjacent_component_at_the_threshold(self):
        # Rulebook p.14: directly adjacent buildings cannot be split into two federations.
        cluster = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('Academy', '2,0'),
                   ('TradingStation', '3,0'), ('TradingStation', '4,0')]                # 13 power, one component
        self.assertAlmostEqual(self._fed_progress3(cluster), tp.FED_PROGRESS_CHARGES/1.5)
        # One hex apart (a satellite between) they are two components and may form two federations.
        split = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('Mine', '2,0'),
                 ('Academy', '4,0'), ('TradingStation', '5,0'), ('TradingStation', '6,0')]
        self.assertAlmostEqual(self._fed_progress3(split), 2*tp.FED_PROGRESS_CHARGES/1.5)

    def test_fed_progress3_power_four_tile_counts_every_big_building_until_covered(self):
        big = [('PlanetaryInstitute', '0,0'), ('Academy', '3,3'), ('Academy', '6,6')]   # three components of 3
        self.assertAlmostEqual(self._fed_progress3(big), tp.FED_PROGRESS_CHARGES*9/7/1.5)
        self.assertAlmostEqual(self._fed_progress3(big, tech_tiles=[6]), tp.FED_PROGRESS_CHARGES*12/7/1.5)   # +1 on all three
        self.assertAlmostEqual(self._fed_progress3(big, tech_tiles=[6], covered_tech_tiles=[6]), tp.FED_PROGRESS_CHARGES*9/7/1.5)

    def test_federation_progress_is_lost_after_the_last_action_of_round_six(self):
        # E849: federations can still form in round 6; progress left once the player passed is lost.
        structures = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0')]
        state = self._fed_plan_fixture(structures, rnd=6)['state']
        player = state['players'][0]
        player['passed'] = False
        self.assertGreater(tp.federation_progress(state, player), 0)
        player['passed'] = True
        self.assertEqual(tp.federation_progress(state, player), 0.0)
        player['passed'] = False
        state['phase'] = {'GameEnded': {'final_scores': [0, 0, 0, 0]}}
        self.assertEqual(tp.federation_progress(state, player), 0.0)
        state['phase'] = {'ActionPhase': {}}
        state['round'] = 5
        player['passed'] = True
        self.assertGreater(tp.federation_progress(state, player), 0)

    def test_lf_research_options_has_no_token_share_with_lf_tables(self):
        # E849: with lf_tables the flip is valued by green_tokens_value; the token share would count it twice.
        state = self._fed_plan_fixture([], rnd=2)['state']
        player = state['players'][0]
        player.update(tech_tiles=[3], federation_tokens=[1], resources={'knowledge': 0})
        state['research_board'] = {'advanced_tech_tiles': ['tile']*6}
        player['research_tracks']['terraforming'] = 4
        self.addCleanup(tp._guide.__setitem__, 'lf_tables', tp._guide.get('lf_tables'))
        with mock.patch.object(tp._value, 'production', return_value=[0]*7), \
                mock.patch.object(tp, 'lf_advanced_option', return_value=10.0):
            tp._guide['lf_tables'] = False
            self.assertGreater(tp.lf_research_options(state, player), 0)
            tp._guide['lf_tables'] = True
            self.assertEqual(tp.lf_research_options(state, player), 0.0)

    def test_fed_progress3_xenos_institute_threshold_is_six(self):
        six = [('PlanetaryInstitute', '0,0'), ('TradingStation', '1,0'), ('Mine', '2,0')]
        self.assertAlmostEqual(self._fed_progress3(six, faction='Xenos'), tp.FED_PROGRESS_PER_POWER*6/1.5)   # E847: 2 per power, also Xenos
        self.assertAlmostEqual(self._fed_progress3(six), tp.FED_PROGRESS_CHARGES*6/7/1.5)

    def test_fed_progress3_weight_keeps_forming_a_federation_neutral(self):
        seven = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('Mine', '2,0')]
        before = self._fed_progress3(seven, weight=2.0)
        self.assertAlmostEqual(before, 2*tp.FED_PROGRESS_CHARGES/1.5)
        after = self._fed_progress3(seven, weight=2.0, federated=['0,0', '1,0', '2,0'], federation_tokens=[3])
        self.assertAlmostEqual(before-after, tp.FED_PROGRESS_CHARGES/1.5)                        # exactly what the token pays (LF01 18)

    def test_fed_progress3_forming_above_the_threshold_from_separate_components_loses_the_power_above_the_threshold(self):
        # E848: 3 · 3 · 2 one hex apart, joined by satellites, counted 8; the 1 above the threshold is lost too.
        spread = [('PlanetaryInstitute', '0,0'), ('Academy', '2,0'), ('TradingStation', '4,0')]
        before = self._fed_progress3(spread, weight=2.0)
        self.assertAlmostEqual(before, tp.FED_PROGRESS_CHARGES*16/7/1.5)
        after = self._fed_progress3(spread, weight=2.0, federated=['0,0', '1,0', '2,0', '3,0', '4,0'],
                                    federation_tokens=[3])
        self.assertAlmostEqual(after, tp.FED_PROGRESS_CHARGES*7/7/1.5)                           # only the token's 7 remain
        self.assertAlmostEqual(before-after, tp.FED_PROGRESS_CHARGES*9/7/1.5)                    # token 7 + the lost 2 above the threshold

    def test_fed_progress3_formed_federation_gains_nothing_from_an_upgrade_inside_it(self):
        # E848: weight 1, a formed federation keeps no progress above the threshold.
        three = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('Mine', '2,0')]
        upgraded = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('TradingStation', '2,0')]
        kw = dict(weight=1.0, federated=['0,0', '1,0', '2,0'], federation_tokens=[3])
        self.assertAlmostEqual(self._fed_progress3(three, **kw), self._fed_progress3(upgraded, **kw))

    def test_fed_progress3_forming_a_directly_adjacent_eight_keeps_no_bonus(self):
        # Already counted 7 before forming, so nothing above the threshold is kept (debate 1/1).
        eight = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('TradingStation', '2,0')]
        before = self._fed_progress3(eight, weight=2.0)
        self.assertAlmostEqual(before, tp.FED_PROGRESS_CHARGES*14/7/1.5)
        after = self._fed_progress3(eight, weight=2.0, federated=['0,0', '1,0', '2,0'], federation_tokens=[3])
        self.assertAlmostEqual(before-after, tp.FED_PROGRESS_CHARGES/1.5)

    def test_fed_progress3_forming_the_last_federation_at_the_goal_cap_loses_only_the_token(self):
        old = [('PlanetaryInstitute', '10,10'), ('Academy', '11,10'), ('Mine', '12,10'),
               ('Academy', '-5,-5'), ('Mine', '-4,-5'), ('TradingStation', '-3,-5'), ('Mine', '-2,-5')]
        new = [('TradingStation', '0,0'), ('Mine', '1,0'), ('TradingStation', '3,0'), ('Mine', '4,0'),
               ('TradingStation', '6,0')]                                    # 3 · 3 · 2, remaining cap 7
        old_hexes = ['10,10', '11,10', '12,10', '-5,-5', '-4,-5', '-3,-5', '-2,-5']
        before = self._fed_progress3(old+new, weight=2.0, federated=old_hexes, federation_tokens=[3, 4])
        self.assertAlmostEqual(before, tp.FED_PROGRESS_CHARGES*28/7/1.5)
        after = self._fed_progress3(old+new, weight=2.0, federated=old_hexes+['0,0', '1,0', '2,0', '3,0',
                                    '4,0', '5,0', '6,0'], federation_tokens=[3, 4, 5])
        self.assertAlmostEqual(before-after, tp.FED_PROGRESS_CHARGES/1.5)

    def test_fed_progress3_an_old_federation_under_the_threshold_does_not_change_the_new_loss(self):
        # E848: the new 3 · 3 · 2 loses its power above the threshold as well; the old fed_plan 5 neither adds nor hides it.
        tp._guide['fed_plan'] = True                                        # restored by setUp's cleanup
        old = [('TradingStation', '10,10'), ('TradingStation', '11,10'), ('TradingStation', '12,10'),
               ('Mine', '12,11')]
        old_hexes = ['10,10', '11,10', '12,10', '12,11']
        spread = [('PlanetaryInstitute', '0,0'), ('Academy', '2,0'), ('TradingStation', '4,0')]
        before = self._fed_progress3(old+spread, weight=2.0, federated=old_hexes, federation_tokens=[3])
        self.assertAlmostEqual(before, tp.FED_PROGRESS_CHARGES*23/7/1.5)                        # open 8 + goal 7+8
        after = self._fed_progress3(old+spread, weight=2.0, federated=old_hexes+['0,0', '1,0', '2,0', '3,0', '4,0'],
                                    federation_tokens=[3, 4])
        self.assertAlmostEqual(before-after, tp.FED_PROGRESS_CHARGES*9/7/1.5)                   # token 7 + the lost 2

    def test_fed_progress3_stops_counting_after_the_goal(self):
        done = dict(weight=2.0, federated=['0,0'], federation_tokens=[3, 4, 5])
        base = self._fed_progress3([('PlanetaryInstitute', '0,0')], **done)
        more = self._fed_progress3([('PlanetaryInstitute', '0,0'), ('Mine', '5,5')], **done)
        self.assertAlmostEqual(base, more)
        # Terraforming level 5 gives a token without forming: it does not count as a federation.
        tracks = {k: 0 for k in ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')}
        tracks['terraforming'] = 5
        self.assertLess(self._fed_progress3([('PlanetaryInstitute', '0,0')], research_tracks=tracks, **done),
                        self._fed_progress3([('PlanetaryInstitute', '0,0'), ('Mine', '5,5')],
                                            research_tracks=tracks, **done))

    def test_endgame_prices_value_the_round_six_stock_at_the_final_scoring_rates(self):
        import copy
        import guide_value as gv
        from faction_teachers.profiles import profiles
        snapshot = next(s for _, s in play(rounds=1) if s['state']['round'] == 1)
        state = copy.deepcopy(snapshot['state'])
        state['round'] = 6                                             # horizon 0: the last round
        player = state['players'][0]
        player['resources'].update(ore=4, credits=5, knowledge=3, qic=9)
        player['resources']['power'].update(bowl3=2, brainstone=None)
        player['research_tracks'].update(economy=3, ai=5)
        home = profiles()[player['faction']].home
        before = tp.guide_potential(state, 0, home=home)
        # House rule 2026-12-19: QIC and Area III power count too: (4+5+3+9+2)/3, levels 3 + 3,4,5.
        self.assertAlmostEqual(tp.endgame_stock_vp(player), 23/3 + 4*(1+3))
        player['resources']['power']['brainstone'] = 'Area3'
        self.assertAlmostEqual(tp.endgame_stock_vp(player), 26/3 + 4*(1+3))
        player['resources']['power']['brainstone'] = None
        tp._guide['endgame_prices'] = True                             # restored by setUp
        after = tp.guide_potential(state, 0, home=home)
        guide = gv.research_value(state, player) + gv.materials(state, player['resources']) + gv.power_value(state, player)
        self.assertAlmostEqual(before - after, guide - (23/3 + 16))
        self.assertGreater(before - after, 30)                         # 9 QIC alone were 42 VP
        # Earlier rounds keep the guide prices.
        state['round'] = 5
        tp._guide['endgame_prices'] = False
        before = tp.guide_potential(state, 0, home=home)
        tp._guide['endgame_prices'] = True
        self.assertEqual(tp.guide_potential(state, 0, home=home), before)

    def test_ship_adjacent_mine_leads_the_entry_that_pays_range_qic(self):
        empty = {'planet': None, 'structures': [], 'satellites': []}
        board = {'hexes': {f'{q},{r}': dict(empty) for q in range(-6, 9) for r in range(-6, 9)},
                 'spaceship_tiles': {'Twilight': '4,0'}}
        board['hexes']['0,0'] = {**empty, 'structures': [{'kind': 'Mine', 'owner': 0}]}
        desert = {'planet_type': 'Desert', 'owner': None, 'is_gaia_formed': False}          # Xenos home
        board['hexes']['3,0'] = {**empty, 'planet': dict(desert)}                            # next to the ship
        board['hexes']['3,1'] = {**empty, 'planet': {**desert, 'planet_type': 'Terra'}}      # 2 steps from Desert
        board['hexes']['4,-1'] = {**empty, 'planet': {**desert, 'planet_type': 'Gaia'}}      # 1 QIC to colonize
        player = {'player_id': 0, 'faction': 'Xenos', 'research_tracks': {'navigation': 0}, 'tech_tiles': [],
                  'covered_tech_tiles': [], 'structures': [{'kind': 'Mine', 'hex': '0,0'}]}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player], 'board': board}
        snapshot = {'player': 0, 'state': state,
                    'candidates': [{'action': {'type': 'ExploreSpaceship', 'ship': 'Twilight'}},   # 2 QIC
                                   {'action': {'type': 'Build', 'coord': '3,0'}},                 # 1 QIC, home
                                   {'action': {'type': 'Build', 'coord': '3,1'}},                 # 2 steps
                                   {'action': {'type': 'Build', 'coord': '4,-1'}},                # Gaia
                                   {'action': {'type': 'Pass'}}]}
        scores = [(9.0, 'ship'), (5.0, 'home'), (7.0, 'terra'), (8.0, 'gaia'), (2.0, 'pass')]
        self.assertIs(tp.ship_adjacent_mine_scores(None, snapshot, scores), scores)   # part off
        tp._guide['ship_adjacent_mine'] = True                                          # restored by setUp
        lifted = tp.ship_adjacent_mine_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [5.0, 9.0, 7.0, 8.0, 2.0])
        self.assertIn('ship_adjacent_mine', lifted[1][1])
        # The mine already leads: untouched.
        leads = [(4.0, 'ship'), (5.0, 'home'), (7.0, 'terra'), (8.0, 'gaia'), (2.0, 'pass')]
        self.assertIs(tp.ship_adjacent_mine_scores(None, snapshot, leads), leads)
        # The entry pays no QIC (ship next to our mine): nothing to save.
        board['spaceship_tiles']['Twilight'] = '1,0'
        self.assertIs(tp.ship_adjacent_mine_scores(None, snapshot, scores), scores)
        # Only the one-step ring planet next to the ship counts; it must not cost more QIC than the entry
        # (ship at distance 5: 2 QIC; the planet beyond it at distance 6: 3 QIC).
        board['spaceship_tiles']['Twilight'] = '5,0'
        snapshot['candidates'][1] = {'action': {'type': 'Build', 'coord': '6,0'}}
        board['hexes']['6,0'] = {**empty, 'planet': dict(desert)}
        self.assertIs(tp.ship_adjacent_mine_scores(None, snapshot, scores), scores)
        snapshot['candidates'][1] = {'action': {'type': 'Build', 'coord': '4,0'}}           # distance 4: 2 QIC
        board['hexes']['4,0'] = {**empty, 'planet': dict(desert)}
        self.assertEqual([s[0] for s in tp.ship_adjacent_mine_scores(None, snapshot, scores)],
                         [5.0, 9.0, 7.0, 8.0, 2.0])
        self.assertEqual(tp._ring_steps('Desert', desert), 0)
        self.assertEqual(tp._ring_steps('Desert', {'planet_type': 'Swamp'}), 1)
        self.assertIsNone(tp._ring_steps('Desert', {'planet_type': 'Gaia'}))

    def _race_state(self, me, rival, rival_green=True):
        levels = lambda sci: {'terraforming': 0, 'navigation': 0, 'ai': 0, 'gaia': 0, 'economy': 0, 'science': sci}
        rich = {'ore': 6, 'credits': 6, 'knowledge': 4, 'qic': 0}
        return {'round': 5, 'phase': {'ActionPhase': {}},
                'players': [{'faction': 'Xenos', 'research_tracks': levels(me), 'federation_tokens': [4],
                             'resources': dict(rich), 'structures': [{'kind': 'TradingStation', 'hex': '0,0'}]},
                            {'faction': 'Terrans', 'research_tracks': levels(rival),
                             'federation_tokens': [3] if rival_green else [], 'resources': dict(rich),
                             'structures': [{'kind': 'ResearchLab', 'hex': '5,5'}]}]}

    def test_race_reads_level_five_and_rival_tokens(self):
        self.assertEqual(tp._race(self._race_state(4, 4), 0, 'Science'), 'contested')
        self.assertEqual(tp._race(self._race_state(3, 4), 0, 'Science'), 'lost')
        self.assertEqual(tp._race(self._race_state(4, 5), 0, 'Science'), 'lost')
        self.assertIsNone(tp._race(self._race_state(4, 4, rival_green=False), 0, 'Science'))
        self.assertIsNone(tp._race(self._race_state(4, 2), 0, 'Science'))
        # A rival that cannot pay soon is no threat (user: count the rival's resources).
        poor = self._race_state(0, 0)
        poor['players'][0]['research_tracks']['economy'] = 3
        poor['players'][1]['research_tracks']['economy'] = 4                     # Economy race, rival Science 0
        poor['players'][1]['resources'].update(knowledge=0, ore=0, credits=0)
        self.assertIsNone(tp._race(poor, 0, 'Economy'))                         # 0 knowledge, no Science income
        self.assertIsNone(tp._race(poor, 0, 'Economy', 'advanced'))             # no upgrade it can pay
        poor['players'][1]['research_tracks']['science'] = 2
        poor['players'][1]['resources']['knowledge'] = 2
        self.assertEqual(tp._race(poor, 0, 'Economy'), 'lost')                  # 2 now + 2 next income
        self.assertEqual(tp._race(self._race_state(3, 4), 0, 'Science', 'advanced'), 'lost')
        # Advanced tiles come by other ways too: Twilight's free lab, the Itars' Gaia phase, Space Giants' institute.
        rival = poor['players'][1]
        rival['structures'] = [{'kind': 'TradingStation', 'hex': '5,5'}]
        rival['explored_ships'] = [0]
        rival['resources']['ore'] = 2
        self.assertTrue(tp._rival_ready(rival, 'advanced'))                    # Twilight lab
        rival['explored_ships'] = []
        self.assertFalse(tp._rival_ready(rival, 'advanced'))
        rival.update(faction='Itars', structures=[{'kind': 'PlanetaryInstitute', 'hex': '5,5'}])
        rival['resources']['power'] = {'gaia_forming': 4}
        self.assertTrue(tp._rival_ready(rival, 'advanced'))
        rival.update(faction='SpaceGiants', pi_ability_used=False)
        rival['resources']['power'] = {}
        self.assertTrue(tp._rival_ready(rival, 'advanced'))
        rival['pi_ability_used'] = True
        self.assertFalse(tp._rival_ready(rival, 'advanced'))

    def test_track_race_leads_the_contested_level_five_and_advanced_tile(self):
        state = self._race_state(4, 4)
        actions = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'Science'},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Standard', 'tile': 3, 'advance_track': None}},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Advanced', 'track': 'Science', 'covered_tile': 3,
                                         'advance_track': None}}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(6.0, 'eco'), (2.0, 'sci5'), (9.0, 'std'), (4.0, 'adv')]
        self.assertIs(tp.track_race_scores(None, snapshot, scores), scores)    # part off
        tp._guide['tokens'] = True                                              # restored by setUp's cleanup
        lifted = tp.track_race_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [2.0, 6.0, 4.0, 9.0])
        state['players'][1]['federation_tokens'] = []                           # rival cannot flip: no race
        self.assertEqual([s[0] for s in tp.track_race_scores(None, snapshot, scores)], [6.0, 2.0, 9.0, 4.0])
        # Science 5 replaces the level-4 income (9 knowledge once vs 4 a round): from round 4 only.
        state['players'][1]['federation_tokens'] = [3]
        state['round'] = 3
        self.assertEqual([s[0] for s in tp.track_race_scores(None, snapshot, scores)], [6.0, 2.0, 4.0, 9.0])
        self.assertTrue(tp._level5_pays({'round': 4}, 'Science'))
        self.assertFalse(tp._level5_pays({'round': 4}, 'Economy'))              # Economy from round 5
        self.assertTrue(tp._level5_pays({'round': 5}, 'Economy'))
        self.assertTrue(tp._level5_pays({'round': 2}, 'Terraforming'))

    def test_token_goals_compare_a_flip_and_drop_lost_races(self):
        from four_factions.preparation import Goal
        import four_factions.preparation as p
        saved = p.goals_for
        self.addCleanup(setattr, p, 'goals_for', saved)
        lost5 = Goal('Science-5', 'research', target='Science', level=5)
        keep5 = Goal('Economy-5', 'research', target='Economy', level=5)
        lost_adv = Goal('advanced-9', 'advanced', target='Science', tile=9)
        p.goals_for = lambda snapshot, **kwargs: [lost5, keep5, lost_adv]
        tp.install_token_goals()
        state = self._race_state(3, 4)                    # Science lost: rival at 4 with a token, we are at 3
        state['players'][0]['research_tracks']['economy'] = 4
        snapshot = {'player': 0, 'state': state,
                    'candidates': [{'action': {'type': 'Pass'}},
                                   {'action': {'type': 'ResearchAdvance', 'track': 'Economy'}}]}
        tp.fed_remember_scores(None, snapshot, [(0.0, 'pass'), (-3.0, 'eco5')])
        self.assertEqual(p.goals_for(snapshot), [lost5, keep5, lost_adv])     # parts off
        tp._guide['tokens'] = True                                              # restored by setUp's cleanup
        goals = p.goals_for(snapshot)
        self.assertEqual((goals[0].name, goals[0].first), ('flip-1', 1))       # Economy 4 -> 5 flips the token
        self.assertEqual(goals[1:], [keep5])

    def test_tile_prefs_follow_the_guide_tiles(self):
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        player = {'faction': 'HadschHallas', 'research_tracks': {}}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player]}
        up = lambda tile, track=None: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                                       'tech_tile_choice': {'kind': 'Standard', 'tile': tile, 'advance_track': track}}
        snapshot = {'player': 0, 'state': state,
                    'candidates': [{'action': up(3)}, {'action': up(2)}, {'action': up(5)}, {'action': {'type': 'Pass'}}]}
        scores = [(9.0, 't3'), (4.0, 't2'), (6.0, 't5'), (1.0, 'pass')]
        lifted = tp.tile_prefs_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [4.0, 9.0, 6.0, 1.0])          # prefers 2 over the 4-credit tile 3
        player['faction'] = 'Ambas'                                             # avoids 2 only
        scores = [(4.0, 't3'), (9.0, 't2'), (6.0, 't5'), (1.0, 'pass')]
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [4.0, 6.0, 9.0, 1.0])
        player['faction'] = 'Geodens'                                           # 10 early, 9 from round 4
        snapshot['candidates'][1] = {'action': up(9)}
        snapshot['candidates'][2] = {'action': up(10)}
        scores = [(9.0, 't3'), (4.0, 't9'), (6.0, 't10'), (1.0, 'pass')]
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [6.0, 4.0, 9.0, 1.0])
        state['round'] = 4
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [4.0, 9.0, 6.0, 1.0])
        player['faction'] = 'Terrans'                                           # no table entry: untouched
        self.assertIs(tp.tile_prefs_scores(None, snapshot, scores), scores)
        # Scope (091): Itars' list is for the institute's Gaia-phase tile only — lab tiles stay the search's.
        player['faction'] = 'Itars'
        snapshot['candidates'] = [{'action': up(5)}, {'action': up(6)}, {'action': {'type': 'Pass'}}]
        scores = [(9.0, 't5'), (4.0, 't6'), (1.0, 'pass')]
        self.assertIs(tp.tile_prefs_scores(None, snapshot, scores), scores)
        # The real engine shape: ItarsGaiaTechChoice in a GaiaDecisionPending phase (other candidate: FinishGaiaDecision).
        action_phase = state['phase']
        state['phase'] = {'GaiaDecisionPending': {'queue': [{'player': 0, 'kind': 'ItarsTechTile',
                                                              'remaining_power': 4}], 'round': 1}}
        ability = lambda tile, track=None: {'type': 'ItarsGaiaTechChoice',
                                            'choice': {'kind': 'Standard', 'tile': tile, 'advance_track': track,
                                                       'bonus_build_coord': None}}
        advanced = {'type': 'ItarsGaiaTechChoice',
                    'choice': {'kind': 'Advanced', 'track': 'Science', 'covered_tile': 3, 'advance_track': None,
                               'bonus_build_coord': None}}
        snapshot['candidates'] = [{'action': ability(5)}, {'action': ability(6, 'Science')}, {'action': ability(6)},
                                  {'action': {'type': 'FinishGaiaDecision'}}, {'action': advanced}]
        scores = [(9.0, 't5'), (4.0, 't6sci'), (6.0, 't6'), (1.0, 'finish'), (3.0, 'adv')]
        # tile 6 leads through its best-scored variant (6.0 -> 9.0); finish and the Advanced choice keep their scores
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [6.0, 4.0, 9.0, 1.0, 3.0])
        player['faction'] = 'Bescods'                                           # not an ability faction: untouched
        self.assertIs(tp.tile_prefs_scores(None, snapshot, scores), scores)
        player['faction'] = 'HadschHallas'
        self.assertIs(tp.tile_prefs_scores(None, snapshot, scores), scores)
        state['phase'] = action_phase
        # Bescods' big-building tile comes with the institute or academy, not the first lab.
        scores = [(9.0, 't5'), (4.0, 't6'), (1.0, 'pass')]
        player['faction'] = 'Bescods'
        snapshot['candidates'] = [{'action': up(2)}, {'action': up(6)}, {'action': {'type': 'Pass'}}]
        self.assertIs(tp.tile_prefs_scores(None, snapshot, scores), scores)
        big = lambda tile: {**up(tile), 'to': {'Academy': 'Science'}}
        snapshot['candidates'] = [{'action': big(2)}, {'action': big(6)}, {'action': {'type': 'Pass'}}]
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [4.0, 9.0, 1.0])

    def test_all_factory_artifact_needs_four_tokens_left_and_moweyds_institute_needs_tech_federation(self):
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        player = {'faction': 'Xenos', 'resources': {'power': {'bowl1': 2, 'bowl2': 4, 'bowl3': 3}}}
        snapshot = {'player': 0, 'state': {'phase': {'ActionPhase': {}}, 'players': [player]},
                    'candidates': [{'action': {'type': 'ExamineArtifact', 'artifact': 3}}, {'action': {'type': 'Pass'}}]}
        scores = [(9.0, 'art'), (2.0, 'pass')]
        self.assertEqual([s[0] for s in tp.artifact_tokens_scores(None, snapshot, scores)], [2.0, 9.0])  # 9-6 = 3 left
        player['resources']['power']['bowl1'] = 3                                                       # 4 left
        self.assertIs(tp.artifact_tokens_scores(None, snapshot, scores), scores)
        player['faction'] = 'Itars'
        self.assertEqual([s[0] for s in tp.artifact_tokens_scores(None, snapshot, scores)], [2.0, 9.0])
        self.assertIn('opening_res', tp._faction_parts('Moweyds'))
        self.assertEqual(tp.TECH_FEDERATION_OPENINGS['Moweyds'][0], '1PI+1TS')
        self.assertEqual(tp.LOST_FLEET_OPENINGS['Moweyds'][0], '1RL+4M')

    def test_all_factory_b19_nevlas_tile_and_taklons_power_order(self):
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        self.assertIn('tile_prefs', tp._faction_parts('Nevlas'))
        player = {'faction': 'Nevlas', 'research_tracks': {}}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player],
                 'research_board': {'tech_tile_slots': [6, 5, 8, 10, 9, 3, 4, 7, 2]}}            # 10 under Gaia
        up = lambda tile: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                           'tech_tile_choice': {'kind': 'Standard', 'tile': tile, 'advance_track': None}}
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': up(10)}, {'action': up(3)}]}
        scores = [(9.0, 't10'), (4.0, 't3')]
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [4.0, 9.0])  # B19-S60
        player['faction'] = 'Taklons'
        power = lambda pid, **k: {'action': {'type': 'PowerAction', 'id': pid, **k}}
        snapshot = {'player': 0, 'state': state, 'candidates': [power(5), power(6, coord='2,0'), {'action': {'type': 'Pass'}}]}
        scores = [(9.0, 'k2'), (6.0, 'tf1'), (1.0, 'pass')]
        self.assertEqual([s[0] for s in tp.power_prefs_scores(None, snapshot, scores)], [6.0, 9.0, 1.0])  # 1 TF first
        scores = [(1.0, 'k2'), (6.0, 'tf1'), (9.0, 'pass')]
        self.assertIs(tp.power_prefs_scores(None, snapshot, scores), scores)                              # not a power move

    @staticmethod
    def far_start_snapshot(boosters=(), transdim=0):
        cell = lambda planet=None, owner=None, structures=(): {
            'planet': {'planet_type': planet, 'owner': None} if planet else None, 'structures': list(structures)}
        hexes = {'0,0': cell('Volcanic'), '1,0': cell('Desert'), '3,0': cell('Terra', structures=[{'owner': 1}]),
                 '4,0': cell('Volcanic'), '0,1': cell('Transdim' if transdim >= 1 else None),
                 '-1,0': cell('Transdim' if transdim >= 2 else None)}
        me = {'player_id': 0, 'faction': 'Geodens', 'structures': [{'hex': '-9,0'}], 'tech_tiles': [], 'covered_tech_tiles': [],
              'research_tracks': {'navigation': 0}}
        other = {'player_id': 1, 'faction': 'Terrans', 'structures': [{}]*9}
        state = {'round': 0, 'phase': {'Setup': {}}, 'players': [me, other], 'boosters': list(boosters),
                 'board': {'hexes': hexes}}
        place = lambda coord: {'action': {'type': 'PlaceStartingStructure', 'coord': coord}}
        return {'state': state, 'player': 0, 'candidates': [place('0,0'), place('4,0')]}

    def test_far_start_blocked_unless_cheap_mine_next_to_opponent_or_instant_gaia(self):
        from current_actions.conservation import blocked
        snapshot = self.far_start_snapshot()
        scores = [(5.0, 'far'), (4.0, 'near')]
        self.assertTrue(blocked(tp.guide_r1_scores(snapshot, scores)[0]))     # gate off: unchanged
        tp._guide['mj01'] = True                                             # restored by setUp's cleanup
        # 1,0 is Desert, one step from Geodens' Volcanic, in reach 1 of the start and 2 hexes from the opponent at 3,0.
        self.assertEqual(tp.guide_r1_scores(snapshot, scores), scores)
        snapshot['state']['board']['hexes']['1,0']['planet']['planet_type'] = 'Ice'   # three steps: not cheap
        self.assertTrue(blocked(tp.guide_r1_scores(snapshot, scores)[0]))
        instant = self.far_start_snapshot(boosters=(5, 8), transdim=2)
        instant['state']['board']['hexes']['1,0']['planet']['planet_type'] = 'Ice'
        self.assertEqual(tp.guide_r1_scores(instant, scores), scores)         # booster 5, two Transdim, no easy site
        instant['state']['board']['hexes']['-1,0']['planet'] = None           # one Transdim only
        self.assertTrue(blocked(tp.guide_r1_scores(instant, scores)[0]))
        instant['state']['board']['hexes']['-1,0']['planet'] = {'planet_type': 'Transdim', 'owner': None}
        instant['state']['boosters'] = [8]
        self.assertTrue(blocked(tp.guide_r1_scores(instant, scores)[0]))      # booster 5 not in the supply

    def test_all_factory_far_start_allowed_when_more_cheap_planets_within_base_reach_than_near_start(self):
        from current_actions.conservation import blocked
        snapshot = self.far_start_snapshot()
        hexes = snapshot['state']['board']['hexes']
        hexes['1,0']['planet']['planet_type'] = 'Ice'                       # no cheap-mine exception for the far start
        planet = lambda kind: {'planet': {'planet_type': kind, 'owner': None}, 'structures': []}
        hexes['5,0'] = planet('Desert')                                     # near start 4,0: room 1
        for coord in ('0,-1', '-1,1', '0,2'):
            hexes[coord] = planet('Volcanic')                               # far start 0,0: 2 within reach 1, 0,2 is 2 away
        scores = [(5.0, 'far'), (4.0, 'near')]
        self.assertTrue(blocked(tp.guide_r1_scores(snapshot, scores)[0]))   # gate off: as before
        tp._guide['mj01'] = True
        self.assertEqual(tp.expansion_room(snapshot['state'], 0, '0,0'), 2)
        self.assertEqual(tp.expansion_room(snapshot['state'], 0, '4,0'), 1)
        self.assertEqual(tp.guide_r1_scores(snapshot, scores), scores)
        hexes['-1,1']['planet']['planet_type'] = 'Gaia'                     # not counted: room 1 == near room 1
        self.assertEqual(tp.expansion_room(snapshot['state'], 0, '0,0'), 1)
        self.assertTrue(blocked(tp.guide_r1_scores(snapshot, scores)[0]))
        hexes['-1,1']['planet']['planet_type'] = 'Transdim'                 # not counted either
        self.assertTrue(blocked(tp.guide_r1_scores(snapshot, scores)[0]))
        hexes['-1,1']['planet']['planet_type'] = 'Ice'                      # not cheap
        self.assertTrue(blocked(tp.guide_r1_scores(snapshot, scores)[0]))

    def test_all_factory_expansion_room_counts_one_qic_landing_and_its_follow_ups(self):
        tp._guide['mj01'] = True
        snapshot = self.far_start_snapshot()
        state, hexes = snapshot['state'], snapshot['state']['board']['hexes']
        hexes['1,0']['planet']['planet_type'] = 'Ice'
        planet = lambda kind: {'planet': {'planet_type': kind, 'owner': None}, 'structures': []}
        hexes['0,2'], hexes['0,-2'] = planet('Volcanic'), planet('Volcanic')    # base 1, 2 away: one QIC lands on either
        self.assertEqual(tp.expansion_room(state, 0, '0,0'), 0)                 # no QIC: out of reach
        state['players'][0]['resources'] = {'qic': 1}
        self.assertEqual(tp.expansion_room(state, 0, '0,0'), 1)                 # two separate far planets: one landing, not two
        hexes['0,3'] = planet('Volcanic')                                       # next to 0,2: landing there, one follow-up
        self.assertEqual(tp.expansion_room(state, 0, '0,0'), 2)
        hexes['0,4'] = planet('Ice')                                            # not cheap: not a follow-up
        self.assertEqual(tp.expansion_room(state, 0, '0,0'), 2)
        hexes['0,5'] = planet('Volcanic')                                       # 3 from 0,2: not within base of the landing
        self.assertEqual(tp.expansion_room(state, 0, '0,0'), 2)
        state['players'][0]['resources'] = {'qic': 0}
        self.assertEqual(tp.expansion_room(state, 0, '0,0'), 0)

    def test_all_factory_expansion_room_ambas_base_reach_is_navigation_2(self):
        from faction_teachers.profiles import profiles
        tp._guide['mj01'] = True
        snapshot = self.far_start_snapshot()
        state, hexes = snapshot['state'], snapshot['state']['board']['hexes']
        state['players'][0]['faction'] = 'Ambas'
        home = profiles()['Ambas'].home
        hexes['4,0']['planet']['planet_type'] = 'Transdim'
        hexes['1,0']['planet']['planet_type'] = home
        hexes['0,2'] = {'planet': {'planet_type': home, 'owner': None}, 'structures': []}
        self.assertEqual(tp._base_reach(state['players'][0]), 2)
        self.assertEqual(tp.expansion_room(state, 0, '0,0'), 2)                 # 0,2 is 2 away: inside the base reach
        state['players'][0]['faction'] = 'Geodens'
        self.assertEqual(tp._base_reach(state['players'][0]), 1)                # others keep their current reach

    @staticmethod
    def ambas_nav2_snapshot(faction='Ambas', navigation=1, rnd=1):
        player = {'faction': faction, 'structures': [], 'research_tracks': {'navigation': navigation}}
        state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'players': [player]}
        research = lambda track: {'action': {'type': 'ResearchAdvance', 'track': track}}
        return {'player': 0, 'state': state,
                'candidates': [research('Science'), research('Navigation'), {'action': {'type': 'Pass'}}]}

    def test_all_factory_ambas_navigation_2_leads_research_in_the_rl4m_and_ts6m_plans_only(self):
        from bgg_openings.catalog import parse_buildings
        scores = [(9.0, 'science'), (5.0, 'nav'), (1.0, 'pass')]
        plan = parse_buildings('1RL+4M')
        snapshot = self.ambas_nav2_snapshot()
        self.assertIs(tp.ambas_nav2_scores(snapshot, scores, plan), scores)         # gate off
        tp._guide['mj01'] = True
        self.assertEqual([s[0] for s in tp.ambas_nav2_scores(snapshot, scores, plan)], [5.0, 9.0, 1.0])
        self.assertEqual([s[0] for s in tp.ambas_nav2_scores(snapshot, scores, parse_buildings('1TS+6M'))], [5.0, 9.0, 1.0])
        self.assertIs(tp.ambas_nav2_scores(snapshot, scores, parse_buildings('1AC+2M')), scores)     # academy route
        self.assertIs(tp.ambas_nav2_scores(snapshot, scores, parse_buildings('1RL+1TS+2M')), scores)
        self.assertIs(tp.ambas_nav2_scores(self.ambas_nav2_snapshot(navigation=2), scores, plan), scores)
        self.assertIs(tp.ambas_nav2_scores(self.ambas_nav2_snapshot(rnd=2), scores, plan), scores)
        self.assertIs(tp.ambas_nav2_scores(self.ambas_nav2_snapshot(faction='Gleens'), scores, plan), scores)

    def test_all_factory_booster5_worth_income_only_unless_faction_rides_gaia_track(self):
        import guide_value as gv
        state = {'round': 0}
        player = {'faction': 'Ambas', 'research_tracks': {'gaia': 0}}
        full = gv.booster_value(state, 5)
        self.assertEqual(tp._booster_value(state, player, 5), full)          # gate off
        tp._guide['mj01'] = True
        self.assertNotIn('gaia', tp._faction_tracks(player))
        income = gv.to_vp(dict(state, round=1), tp.BOOSTER5_INCOME_ONLY)
        self.assertEqual(tp._booster_value(state, player, 5), income)
        self.assertLess(income, full)
        self.assertEqual(tp._booster_value(state, player, 8), gv.booster_value(state, 8))
        player['research_tracks']['gaia'] = 1
        self.assertEqual(tp._booster_value(state, player, 5), full)
        self.assertIn('gaia', tp._faction_tracks({'faction': 'SpaceGiants'}))
        self.assertEqual(tp._booster_value(state, {'faction': 'SpaceGiants', 'research_tracks': {'gaia': 0}}, 5), full)

    def test_all_factory_instant_gaia_spot_needs_two_transdim_and_at_most_one_easy_site(self):
        tp._guide['mj01'] = True
        snapshot = self.far_start_snapshot(boosters=(5,), transdim=2)         # 1,0 Desert: one easy site
        state, hexes = snapshot['state'], snapshot['state']['board']['hexes']
        self.assertTrue(tp.instant_gaia_spot(state, 0, ['0,0']))
        hexes['0,-1'] = {'planet': {'planet_type': 'Ice', 'owner': None}, 'structures': []}    # three steps: not cheap
        self.assertTrue(tp.instant_gaia_spot(state, 0, ['0,0']))
        hexes['0,-1']['planet']['planet_type'] = 'Desert'                      # second easy site
        self.assertFalse(tp.instant_gaia_spot(state, 0, ['0,0']))
        self.assertFalse(tp.instant_gaia_spot(state, 0, ['4,0']))              # measured from another spot: no Transdim in reach
        hexes['0,-1']['planet'] = None
        hexes['-1,0']['planet'] = None
        self.assertFalse(tp.instant_gaia_spot(state, 0, ['0,0']))              # one Transdim

    def test_all_factory_booster5_first_and_booster9_second_with_two_transdim_and_little_expansion(self):
        snapshot = self.far_start_snapshot(boosters=(5, 8, 9), transdim=2)
        snapshot['state']['board']['hexes']['1,0']['planet']['planet_type'] = 'Ice'
        snapshot['state']['players'][0]['structures'] = [{'hex': '0,0', 'owner': 0}]
        snapshot['candidates'] = [{'action': {'type': 'SelectStartingBooster', 'booster_id': b}} for b in (8, 9, 5)]
        scores = [(9.0, 'b8'), (6.0, 'b9'), (4.0, 'b5')]
        self.assertIs(tp.start_booster5_scores(None, snapshot, scores), scores)   # gate off
        tp._guide['mj01'] = True
        self.assertEqual([s[0] for s in tp.start_booster5_scores(None, snapshot, scores)], [4.0, 6.0, 9.0])
        snapshot['candidates'] = [{'action': {'type': 'SelectStartingBooster', 'booster_id': b}} for b in (9, 8, 5)]
        scores = [(9.0, 'b9'), (6.0, 'b8'), (4.0, 'b5')]
        self.assertEqual([s[0] for s in tp.start_booster5_scores(None, snapshot, scores)], [6.0, 4.0, 9.0])
        snapshot['candidates'] = [{'action': {'type': 'SelectStartingBooster', 'booster_id': b}} for b in (8, 5)]
        scores = [(9.0, 'b8'), (4.0, 'b5')]
        self.assertEqual([s[0] for s in tp.start_booster5_scores(None, snapshot, scores)], [4.0, 9.0])   # no booster 9
        hexes = snapshot['state']['board']['hexes']
        hexes['-1,0']['planet'] = None
        self.assertIs(tp.start_booster5_scores(None, snapshot, scores), scores)   # one Transdim: unchanged
        hexes['-1,0']['planet'] = {'planet_type': 'Transdim', 'owner': None}
        hexes['1,0']['planet']['planet_type'] = 'Desert'
        hexes['0,-1'] = {'planet': {'planet_type': 'Desert', 'owner': None}, 'structures': []}
        self.assertIs(tp.start_booster5_scores(None, snapshot, scores), scores)   # two easy sites: unchanged

    def test_all_factory_bescods_lab_openings_and_no_round1_academy(self):
        self.assertNotIn('opening_res', tp._faction_parts('Bescods'))
        self.assertNotIn('building_limits', tp._faction_parts('Bescods'))
        tp._guide['mj01'] = True
        self.assertIn('building_limits', tp._faction_parts('Bescods'))
        self.assertEqual(tp.guide_opening_labels('Bescods', {})[:2], ('1RL+1TS+2M', '1RL+2M'))
        self.assertNotIn('1AC+2M', tp.guide_opening_labels('Bescods', {}))
        player = {'faction': 'Bescods'}
        up = lambda to: {'type': 'Upgrade', 'coord': '0,0', 'to': to}
        snapshot = {'player': 0, 'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]},
                    'candidates': [{'action': up({'Academy': 'Science'})}, {'action': up('ResearchLab')}]}
        scores = [(9.0, 'ac'), (4.0, 'rl')]
        from current_actions.conservation import BLOCKED
        self.assertEqual([s[0] for s in tp.building_limits_scores(None, snapshot, scores)], [BLOCKED, 4.0])
        snapshot['state']['round'] = 2
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)

    def test_all_factory_knowledge_to_credit_blocked_when_better_options_exist(self):
        from current_actions.conservation import blocked
        free = lambda kind, count=2: {'action': {'type': 'FreeAction', 'kind': kind, 'count': count}}
        player = {'faction': 'Geodens'}
        state = {'round': 5, 'phase': {'ActionPhase': {}}, 'players': [player]}
        snapshot = {'player': 0, 'state': state, 'candidates': [free('KnowledgeToCredit'), {'action': {'type': 'Pass'}}]}
        scores = [(5.0, 'k2c'), (1.0, 'pass')]
        tp._guide['mj01'] = True
        banned = tp.knowledge_to_credit_scores(None, snapshot, scores)                   # before round 6: never (E491)
        self.assertEqual([blocked(s) for s in banned], [True, False])
        state['round'] = 6
        self.assertEqual(tp.knowledge_to_credit_scores(None, snapshot, scores), scores)   # nothing better open
        snapshot['candidates'].append({'action': {'type': 'ResearchAdvance', 'track': 'Economy'}})
        self.assertTrue(blocked(tp.knowledge_to_credit_scores(None, snapshot, scores + [(2.0, 'r')])[0]))
        snapshot['candidates'][2] = free('PowerToCredit', 1)
        self.assertFalse(blocked(tp.knowledge_to_credit_scores(None, snapshot, scores + [(2.0, 'p')])[0]))  # count differs
        snapshot['candidates'][2] = free('OreToCredit', 2)
        self.assertTrue(blocked(tp.knowledge_to_credit_scores(None, snapshot, scores + [(2.0, 'o')])[0]))
        tp._guide['mj01'] = False                                                       # gate off: unchanged
        self.assertFalse(blocked(tp.knowledge_to_credit_scores(None, snapshot, scores + [(2.0, 'o')])[0]))

    def test_all_factory_sh11_gaia_vp_tile_not_first_and_gaia1_for_asteroid(self):
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        player = {'faction': 'Gleens', 'research_tracks': {'navigation': 1}, 'tech_tiles': [], 'covered_tech_tiles': []}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player]}
        up = lambda tile: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                           'tech_tile_choice': {'kind': 'Standard', 'tile': tile, 'advance_track': None}}
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': up(8)}, {'action': up(2)}]}
        scores = [(9.0, 't8'), (4.0, 't2')]
        self.assertEqual([s[0] for s in tp.range_tile_scores(None, snapshot, scores)], [4.0, 9.0])
        player['tech_tiles'] = [5]                                              # not the first tile any more
        self.assertIs(tp.range_tile_scores(None, snapshot, scores), scores)
        # Round 3, first tile, 12 = 9, 8 = 8, 2 = 4: both avoidances hold, tile 2 leads (debate 1/1).
        player['tech_tiles'], state['round'] = [], 3
        snapshot['candidates'] = [{'action': up(12)}, {'action': up(8)}, {'action': up(2)}]
        scores = [(9.0, 't12'), (8.0, 't8'), (4.0, 't2')]
        self.assertEqual([s[0] for s in tp.range_tile_scores(None, snapshot, scores)], [4.0, 8.0, 9.0])
        state['round'] = 2
        xenos = {'faction': 'Taklons', 'research_tracks': {t: 0 for t in tp.TRACK_KEYS.values()}}
        self.assertEqual(tp._track_caps(xenos, table=False)['gaia'], 1)        # Gaia only for the former
        giants = {'faction': 'SpaceGiants', 'research_tracks': {t: 0 for t in tp.TRACK_KEYS.values()}}
        self.assertNotIn('gaia', tp._track_caps(giants, table=False))          # Gaia forming is their track (MJ01-13)
        original = tp._reach_targets
        try:
            tp._reach_targets = lambda state, player, types: [('3,3', {'planet_type': 'Asteroid'}, 0, 0)]
            lone = dict(xenos, structures=[{'kind': 'Mine', 'hex': '0,0'}], gaiaformers_total=0)
            self.assertTrue(tp._asteroid_gaia({'players': [lone]}, lone))
            self.assertFalse(tp._asteroid_gaia({'players': [lone]}, dict(lone, gaiaformers_total=1)))
            # No Asteroid in reach now, but booster 5 forms a reachable Transdim planet with an Asteroid next to it (user).
            tp._reach_targets = lambda state, player, types: (
                [('2,0', {'planet_type': 'Transdim'}, 0, 0)] if types == ('Transdim',) else [])
            import economy.teacher as et
            distance = et.path_distance
            et.path_distance = lambda state, starts, coord: 3          # Transdim → Asteroid 3 hexes
            board = {'hexes': {'4,0': {'planet': {'planet_type': 'Asteroid', 'owner': None}, 'structures': []}}}
            later = dict(lone, booster=5, research_tracks=dict(lone['research_tracks'], navigation=1),
                         tech_tiles=[], covered_tech_tiles=[], resources={'qic': 1})
            try:
                self.assertTrue(tp._asteroid_gaia({'players': [later], 'board': board}, later))   # range 1 + 1 QIC
                self.assertFalse(tp._asteroid_gaia({'players': [later], 'board': board}, dict(later, resources={'qic': 0})))
                self.assertFalse(tp._asteroid_gaia({'players': [later], 'board': board}, dict(later, booster=1)))
            finally:
                et.path_distance = distance
        finally:
            tp._reach_targets = original

    def test_all_factory_plan_cost_sums_the_upgrade_chain_and_counts_power_conversions(self):
        from four_factions.preparation import Goal
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        player = {'faction': 'Xenos', 'player_id': 0, 'research_tracks': {}, 'structures': [{'kind': 'Mine', 'hex': '0,0'}],
                  'resources': {'ore': 0, 'credits': 0, 'knowledge': 0, 'qic': 0,
                                'power': {'bowl1': 0, 'bowl2': 0, 'bowl3': 0}}}
        state = {'board': {'hexes': {'0,0': {'structures': []}}}, 'players': [player]}
        snapshot = {'player': 0, 'state': state}
        cost, after = tp._upgrade_chain_cost(snapshot, player, Goal('PI@0,0', 'upgrade', '0,0', 'PlanetaryInstitute'))
        self.assertEqual(cost, {'ore': 6, 'credits': 12})                       # TS 2+6 (no neighbour) + PI 4+6
        self.assertEqual(after['structures'][0]['kind'], 'PlanetaryInstitute')
        # Firaks lab → downgrade → lab from a trading station: both labs paid (debate 1/1).
        firaks = dict(player, faction='Firaks', structures=[{'kind': 'TradingStation', 'hex': '0,0'}])
        state['players'] = [firaks]
        lab = Goal('ResearchLab@0,0', 'upgrade', '0,0', 'ResearchLab')
        cycle = Goal('Firaks-lab-downgrade-rebuild@0,0', 'ordered',
                     steps=(lab, Goal('FiraksDowngradeResearchLab@0,0', 'faction-action', '0,0', 'FiraksDowngradeResearchLab'), lab))
        self.assertEqual(tp._plan_cost(snapshot, cycle), {'ore': 6, 'credits': 10})
        state['players'] = [player]
        originals = tp._menu_multi_step, tp._plan_cost, tp._plan_budget
        try:
            tp._menu_multi_step = lambda snapshot, goal: True
            tp._plan_cost = lambda snapshot, goal: {'knowledge': 4}
            tp._plan_budget = lambda state, player: {'knowledge': 2}
            nevlas = dict(player, faction='Nevlas', resources=dict(player['resources'], power={'bowl1': 0, 'bowl2': 0, 'bowl3': 2}))
            state['players'] = [nevlas]
            self.assertTrue(tp.plan_affordable(snapshot, None))                    # 2 short, 2 tokens to the Gaia area
            nevlas['faction'] = 'Xenos'
            self.assertFalse(tp.plan_affordable(snapshot, None))                   # 8 power needed, 2 held
            # Nevlas institute: 1 ore short = 3 power = 2 tokens at 2 power each (debate 1/1).
            tp._plan_cost = lambda snapshot, goal: {'ore': 1}
            tp._plan_budget = lambda state, player: {'ore': 0}
            nevlas.update(faction='Nevlas', structures=[{'kind': 'PlanetaryInstitute', 'hex': '0,0'}])
            self.assertTrue(tp.plan_affordable(snapshot, None))
            nevlas['structures'] = [{'kind': 'Mine', 'hex': '0,0'}]
            self.assertFalse(tp.plan_affordable(snapshot, None))                   # no institute: 3 tokens needed
            # Mixed shortfall with the institute: ore 2 tokens + credit 1 token = 3 > 2 (odd remainders lost).
            tp._plan_cost = lambda snapshot, goal: {'ore': 1, 'credits': 1}
            tp._plan_budget = lambda state, player: {}
            nevlas['structures'] = [{'kind': 'PlanetaryInstitute', 'hex': '0,0'}]
            self.assertFalse(tp.plan_affordable(snapshot, None))
        finally:
            tp._menu_multi_step, tp._plan_cost, tp._plan_budget = originals
        # Public check (debate 1/1): Firaks with the lab standing, 'downgrade → lab' is two pending steps and the
        # rebuild (3 ore, 5 credits) is checked against the budget.
        firaks = dict(player, faction='Firaks', structures=[{'kind': 'ResearchLab', 'hex': '0,0'}],
                      resources=dict(player['resources'], ore=1, credits=1))
        state['players'] = [firaks]
        rebuild = Goal('Firaks-lab-downgrade-rebuild@0,0', 'ordered', steps=(
            Goal('FiraksDowngradeResearchLab@0,0', 'faction-action', '0,0', 'FiraksDowngradeResearchLab'), lab))
        family, budget = tp._menu_family, tp._plan_budget
        try:
            tp._menu_family = lambda snapshot, goal: 'ability'
            tp._plan_budget = lambda state, player: {'ore': 1, 'credits': 1}
            self.assertEqual(tp._pending_steps(snapshot, rebuild), 2)
            self.assertFalse(tp.plan_affordable(snapshot, rebuild))
            tp._plan_budget = lambda state, player: {'ore': 3, 'credits': 5}
            self.assertTrue(tp.plan_affordable(snapshot, rebuild))
        finally:
            tp._menu_family, tp._plan_budget = family, budget

    def test_all_factory_range_tile_early_only_and_stops_navigation(self):
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        player = {'faction': 'Gleens', 'research_tracks': {'navigation': 1}, 'tech_tiles': [], 'covered_tech_tiles': []}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        up = lambda tile: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                           'tech_tile_choice': {'kind': 'Standard', 'tile': tile, 'advance_track': None}}
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': up(5)}, {'action': up(12)}]}
        scores = [(9.0, 't5'), (4.0, 't12')]
        self.assertEqual([s[0] for s in tp.range_tile_scores(None, snapshot, scores)], [4.0, 9.0])
        state['round'] = 3
        scores = [(4.0, 't5'), (9.0, 't12')]
        self.assertEqual([s[0] for s in tp.range_tile_scores(None, snapshot, scores)], [9.0, 4.0])
        self.assertNotIn('navigation', tp._track_caps(player, table=False))
        player['tech_tiles'] = [12]
        self.assertEqual(tp._track_caps(player, table=False)['navigation'], 1)

    def test_all_factory_tfmars_instant_gaia_needs_entry_free_action_power_and_former(self):
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        levels = {t: 0 for t in tp.TRACK_KEYS.values()}
        player = {'faction': 'Taklons', 'research_tracks': levels, 'explored_ships': [2],
                  'gaiaformers_total': 1, 'gaiaformers_deployed': 0, 'gaiaformers_in_gaia_area': 0,
                  'resources': {'power': {'bowl1': 2, 'bowl2': 2, 'bowl3': 2}, 'spent_gaia_formers': 0}}
        state = {'round': 2, 'used_spaceship_actions': [], 'players': [player]}
        self.assertTrue(tp._tfmars_gaia_ready(state, player))
        self.assertIn(('gaia', 1), tp._plan_tracks(state, 0))                  # Taklons Gaia 1 once on T F Mars
        state['used_spaceship_actions'] = [6]
        self.assertFalse(tp._tfmars_gaia_ready(state, player))
        state['used_spaceship_actions'] = []
        player['gaiaformers_total'] = 0
        self.assertFalse(tp._tfmars_gaia_ready(state, player))
        player['explored_ships'] = []
        self.assertNotIn('gaia', [t for t, _ in tp._plan_tracks(state, 0)])
        # Payable as the engine counts it (debate 1/1): a Brainstone in area III, Nevlas' institute half cost.
        player.update(explored_ships=[2], gaiaformers_total=1)
        player['resources']['power'] = {'bowl1': 3, 'bowl2': 2, 'bowl3': 0, 'brainstone': 'Area3'}
        self.assertTrue(tp._tfmars_gaia_ready(state, player))
        player['resources']['power'] = {'bowl1': 3, 'bowl2': 2, 'bowl3': 1}
        self.assertFalse(tp._tfmars_gaia_ready(state, player))
        player.update(faction='Nevlas', structures=[{'kind': 'PlanetaryInstitute', 'hex': '0,0'}])
        self.assertTrue(tp._tfmars_gaia_ready(state, player))
        self.assertEqual(tp._tfmars_tokens(player), 1)

    def _asteroid_hold(self, faction, rnd=1, mj01=True, transdim=True, gaia=1, tokens=6, ships=(), red=(4.0, 'red'), asteroid=5.0):
        from current_actions.conservation import blocked
        tp._guide['mj01'] = mj01                           # restored by setUp's cleanup
        hexes = {'0,0': {'planet': {'planet_type': 'Asteroid', 'is_gaia_formed': False}},
                 '1,0': {'planet': {'planet_type': 'Red', 'is_gaia_formed': False}}}
        player = {'faction': faction, 'research_tracks': {'gaia': gaia}, 'explored_ships': list(ships),
                  'resources': {'power': {'bowl1': tokens, 'bowl2': 0, 'bowl3': 0}}}
        state = {'round': rnd, 'phase': {'ActionPhase': {}}, 'board': {'hexes': hexes}, 'players': [player]}
        snapshot = {'player': 0, 'state': state, 'candidates': [
            {'action': {'type': 'Build', 'coord': '0,0'}}, {'action': {'type': 'Build', 'coord': '1,0'}}]}
        scores = [(asteroid, 'asteroid'), red]
        with mock.patch.object(tp, '_reach_targets', return_value=[('2,0', {}, 0, 0)] if transdim else []):
            out = tp.gaia_asteroid_hold_scores(None, snapshot, scores)
        return scores, out, blocked

    def test_gaia_asteroid_hold_blocks_the_asteroid_build_while_a_transdim_planet_is_in_reach(self):
        scores, out, blocked = self._asteroid_hold('Itars')
        self.assertTrue(blocked(out[0]))
        self.assertEqual(out[1], scores[1])
        self.assertEqual(scores[0], (5.0, 'asteroid'))     # input untouched

    def test_gaia_asteroid_hold_blocks_range_builds_on_an_asteroid_but_not_on_other_planets_or_eclipse_mine(self):
        from current_actions.conservation import blocked
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        hexes = {'0,0': {'planet': {'planet_type': 'Asteroid', 'is_gaia_formed': False}},
                 '1,0': {'planet': {'planet_type': 'Red', 'is_gaia_formed': False}}}
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 1}, 'explored_ships': [],
                  'resources': {'power': {'bowl1': 6, 'bowl2': 0, 'bowl3': 0}}}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'board': {'hexes': hexes}, 'players': [player]}

        def run(kind, coord):
            snapshot = {'player': 0, 'state': state, 'candidates': [
                {'action': {'type': kind, 'coord': coord}}, {'action': {'type': 'Build', 'coord': '1,0'}}]}
            scores = [(5.0, 'candidate'), (4.0, 'other')]
            with mock.patch.object(tp, '_reach_targets', return_value=[('2,0', {}, 0, 0)]):
                return scores, tp.gaia_asteroid_hold_scores(None, snapshot, scores)

        for kind in ('TwilightRangeBuild', 'RoundBoosterRangeBuild'):
            scores, out = run(kind, '0,0')
            self.assertTrue(blocked(out[0]), kind)
            self.assertEqual(out[1], scores[1], kind)
        scores, out = run('TwilightRangeBuild', '1,0')     # a non-Asteroid planet
        self.assertEqual(out, scores)
        scores, out = run('EclipseAsteroidMine', '0,0')    # spends no former
        self.assertEqual(out, scores)

    def test_gaia_asteroid_hold_few_tokens_or_late_round_is_a_penalty_not_a_block(self):
        for kwargs in ({'tokens': 3}, {'rnd': 3}):
            scores, out, blocked = self._asteroid_hold('Itars', **kwargs)
            self.assertFalse(blocked(out[0]), kwargs)
            self.assertLess(out[0][0], out[1][0], kwargs)
            self.assertEqual(out[1], scores[1])

    def test_gaia_asteroid_hold_penalty_ranks_below_the_lowest_other_candidate_even_for_a_high_score(self):
        _, out, blocked = self._asteroid_hold('Itars', tokens=3, asteroid=2000.0)
        self.assertFalse(blocked(out[0]))
        self.assertLess(out[0][0], out[1][0])

    def test_gaia_asteroid_hold_tfmars_explored_is_usable_without_tokens(self):
        _, out, blocked = self._asteroid_hold('Itars', tokens=0, ships=[2])
        self.assertTrue(blocked(out[0]))

    def test_gaia_asteroid_hold_respects_the_fixed_opening(self):
        scores, out, _ = self._asteroid_hold(
            'BalTaks', red=(-1e12, 'conservation blocked: fixed opening takes priority'))
        self.assertEqual(out, scores)

    def test_gaia_asteroid_hold_never_blocks_every_candidate(self):
        scores, out, blocked = self._asteroid_hold('BalTaks', red=(-1e12, 'conservation blocked: other'))
        self.assertFalse(blocked(out[0]))
        self.assertTrue(blocked(out[1]))

    def test_gaia_asteroid_hold_leaves_scores_without_transdim_late_rounds_other_factions_and_no_mj01(self):
        for kwargs in ({'faction': 'Itars', 'transdim': False}, {'faction': 'Itars', 'rnd': 4},
                       {'faction': 'Geodens'}, {'faction': 'Itars', 'mj01': False}):
            scores, out, _ = self._asteroid_hold(**kwargs)
            self.assertEqual(out, scores, kwargs)

    def test_gaia_riders_are_the_factions_with_a_gaia_guide_track(self):
        self.assertEqual(tp.GAIA_RIDERS, {'Xenos', 'Terrans', 'Gleens', 'Itars', 'Firaks', 'BalTaks'})

    def _dead_tile(self, faction, structures=(), tracks=None, mj01=True):
        tp._guide['mj01'] = mj01                           # restored by setUp's cleanup
        player = {'faction': faction, 'structures': list(structures), 'research_tracks': tracks or {}}
        state = {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player],
                 'research_board': {'tech_tile_slots': [10, 3, 6, 5, 2, 7, 9, 8, 4]}}
        up = lambda tile: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                           'tech_tile_choice': {'kind': 'Standard', 'tile': tile, 'advance_track': None}}
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': up(3)}, {'action': up(5)}]}
        scores = [(9.0, 'tile3'), (4.0, 'tile5')]
        return scores, tp.dead_tile_scores(None, snapshot, scores)

    def test_dead_tile_baltaks_navigation_tile_yields_before_the_institute(self):
        from current_actions.conservation import blocked
        scores, out = self._dead_tile('BalTaks')
        self.assertTrue(blocked(out[0]))
        self.assertIn('dead_tile', out[0][1])
        self.assertEqual(out[1], scores[1])

    def test_dead_tile_a_maxed_column_is_not_dead(self):
        scores, out = self._dead_tile('Geodens', tracks={'navigation': 5})
        self.assertEqual(out, scores)

    def test_dead_tile_without_a_live_variant_changes_nothing(self):
        scores, out = self._dead_tile('Geodens', tracks={'navigation': 5, 'gaia': 5})
        self.assertEqual(out, scores)

    def test_dead_tile_leaves_live_columns_institute_and_no_mj01_alone(self):
        for kwargs in ({'faction': 'BalTaks', 'structures': [{'kind': 'PlanetaryInstitute', 'hex': '0,0'}]},
                       {'faction': 'Geodens', 'tracks': {'navigation': 4}}, {'faction': 'BalTaks', 'mj01': False}):
            scores, out = self._dead_tile(**kwargs)
            self.assertEqual(out, scores, kwargs)

    def _rebellion(self, forked, direct=False, paid=True, mj01=True):
        import json
        tp._guide['mj01'] = mj01
        state = {'phase': {'ActionPhase': {}}, 'players': [{'faction': 'Ivits'}]}
        cands = [{'action': {'type': 'Upgrade', 'coord': '1,1', 'to': 'TradingStation' if paid else 'Academy'}},
                 {'action': {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}},
                 {'action': {'type': 'Pass'}}]
        if direct:
            cands.append({'action': {'type': 'RebellionFreeTradingStation', 'coord': '1,1'}})
        snapshot = {'player': 0, 'decision_id': 7, 'state': state, 'candidates': cands}
        scores = [(6.32, 'paid'), (-0.25, 'burn'), (-5.0, 'pass')] + ([(-4.3, 'free')] if direct else [])
        after = {'player': 0, 'candidates': [{'action': {'type': 'RebellionFreeTradingStation', 'coord': c}}
                                             for c in forked]}

        class Fork:
            def snapshot_json(self):
                return json.dumps(after)

        class Env:
            def fork(self, decision_id, i):
                assert (decision_id, i) == (7, 1)
                return Fork()
        return scores, tp.rebellion_ts_scores(Env(), snapshot, scores)

    def test_rebellion_ts_direct_free_trading_station_goes_above_the_paid_one(self):
        scores, out = self._rebellion([], direct=True)
        self.assertAlmostEqual(out[3][0], 6.321)
        self.assertIn('rebellion_ts', out[3][1])
        self.assertEqual(out[:3], scores[:3])

    def test_rebellion_ts_burn_that_opens_it_goes_above_the_paid_trading_station(self):
        scores, out = self._rebellion(['1,1'])
        self.assertAlmostEqual(out[1][0], 6.321)
        self.assertIn('burn 1 then Rebellion free trading station at 1,1', out[1][1])
        self.assertEqual((out[0], out[2]), (scores[0], scores[2]))

    def test_rebellion_ts_leaves_other_coords_no_mj01_and_no_paid_trading_station_alone(self):
        for kwargs in ({'forked': ['2,2']}, {'forked': ['1,1'], 'mj01': False}, {'forked': ['1,1'], 'paid': False}):
            scores, out = self._rebellion(**kwargs)
            self.assertEqual(out, scores, kwargs)

    def _burn(self, after_cands, mj01=True, same_player=True, last=None):
        tp._guide['mj01'] = mj01
        state = {'phase': {'ActionPhase': {}}, 'players': [{'faction': 'Ivits'}]}
        free = lambda kind, count: {'action': {'type': 'FreeAction', 'kind': kind, 'count': count}}
        cands = [free('BurnPower', 1), free('PowerToCredit', 1), {'action': {'type': 'Pass'}}]
        snapshot = {'player': 0, 'decision_id': 7, 'state': state, 'candidates': cands}
        scores = [(1.0, 'burn'), (0.5, 'credit'), (-1.0, 'pass')]
        after = {'player': 0 if same_player else 1, 'decision_id': 8, 'candidates': after_cands}
        last = {'player': 0, 'candidates': []} if last is None else last

        class Last:
            def snapshot_json(self):
                return json.dumps(last)

        class Branch:
            def snapshot_json(self):
                return json.dumps(after)

            def fork(self, decision_id, j):
                assert decision_id == after.get('decision_id', 8)
                return Last()

        class Env:
            def fork(self, decision_id, i):
                assert (decision_id, i) == (7, 0)
                return Branch()
        return cands, scores, tp.burn_follow_up_scores(Env(), snapshot, scores)

    def test_burn_follow_up_keeps_a_burn_whose_credit_then_opens_a_build(self):
        from current_actions.conservation import blocked
        base = self._burn([])[0]
        extra = {'action': {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 2}}
        last = {'player': 0, 'candidates': [{'action': {'type': 'Build', 'coord': '2,2'}},
                                            {'action': {'type': 'Pass'}}]}
        _, scores, out = self._burn(base + [extra], last=last)
        self.assertEqual(out, scores)
        last = {'player': 0, 'candidates': [{'action': {'type': 'Pass'}},
                                            {'action': {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 1}}]}
        _, scores, out = self._burn(base + [extra], last=last)
        self.assertTrue(blocked(out[0]))

    def test_burn_follow_up_blocks_a_burn_that_unlocks_nothing(self):
        from current_actions.conservation import blocked
        base = self._burn([])[0]
        extra = {'action': {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': 2}}
        _, scores, out = self._burn(base + [extra])
        self.assertTrue(blocked(out[0]))
        self.assertIn('burn_follow_up', out[0][1])
        self.assertEqual(out[1:], scores[1:])

    def test_burn_follow_up_keeps_a_burn_that_unlocks_something_and_other_cases(self):
        base = self._burn([])[0]
        for kwargs in ({'after_cands': base + [{'action': {'type': 'PowerAction', 'kind': 'Gain2Ore'}}]},
                       {'after_cands': base + [{'action': {'type': 'FreeAction', 'kind': 'PowerToQic', 'count': 1}}]},
                       {'after_cands': base, 'mj01': False}, {'after_cands': base, 'same_player': False}):
            _, scores, out = self._burn(**kwargs)
            self.assertEqual(out, scores, kwargs)

    def test_booster_gaia_tile_leads_while_booster5_held_with_gaia_zero(self):
        tp._guide['mj01'] = True
        up = lambda tile: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                           'tech_tile_choice': {'kind': 'Standard', 'tile': tile, 'advance_track': None}}
        scores = [(5.0, 'a'), (3.0, 'b'), (-1.0, 'p')]

        def run(booster, gaia):
            player = {'faction': 'Lantids', 'research_tracks': {'gaia': gaia}, 'booster': booster}
            slots = [6, 10, 8, 2, 9, 3, 4, 7, 5]
            slots[tp.GAIA_SLOT] = 3
            state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player],
                     'research_board': {'tech_tile_slots': slots}}
            snapshot = {'player': 0, 'state': state,
                        'candidates': [{'action': up(5)}, {'action': up(3)}, {'action': {'type': 'Pass'}}]}
            return tp.booster_gaia_tile_scores(None, snapshot, scores)
        self.assertIn(3, tp._good_gaia_tiles(tp.TILE_PREFS['Lantids']))
        out = run(tp.INSTANT_GAIA_BOOSTER, 0)
        self.assertEqual(out[1][0], 5.0)
        self.assertIn('booster_gaia_tile', out[1][1])
        self.assertEqual(out[0][0], 3.0)
        self.assertEqual(run(9, 0), scores)
        self.assertEqual(run(tp.INSTANT_GAIA_BOOSTER, 1), scores)

    def test_institute_first_masks_new_mines_while_lantids_owe_the_institute(self):
        from bgg_openings.catalog import parse_buildings
        from bgg_openings.inventory import building_counts
        from current_actions.conservation import blocked
        from research_plans.teacher import best_index
        target = parse_buildings('1PI+3M')
        scores = [(9.0, 'mine'), (7.0, 'pi'), (-1.0, 'pass')]
        received = []

        def original(env, snapshot, sc, tgt, policies, deadline):
            received.append(list(sc))
            return best_index(sc, range(len(sc)))

        def run(faction):
            player = {'faction': faction, 'structures': [{'kind': 'Mine', 'hex': '0,0'}]}
            snapshot = {'player': 0, 'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]},
                        'candidates': [{'action': {'type': 'Build', 'coord': '1,1'}},
                                       {'action': {'type': 'Upgrade', 'coord': '0,0', 'to': 'PlanetaryInstitute'}},
                                       {'action': {'type': 'Pass'}}]}
            return tp.institute_first_select(original, None, snapshot, scores, target, None, None)
        building_counts({'faction': 'Lantids', 'structures': [{'kind': 'Mine', 'hex': '0,0'}]})
        self.assertEqual(run('Lantids'), 1)
        self.assertTrue(blocked(received[0][0]))
        received.clear()
        self.assertEqual(run('Terrans'), 0)
        self.assertEqual(received, [scores])

    def test_all_factory_taklons_charge4_tile_unless_under_gaia_and_xenos_ai_late(self):
        tp._guide['mj01'] = True                           # restored by setUp's cleanup (ALL_FACTION_PARTS on)
        player = {'faction': 'Taklons', 'research_tracks': {}}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player],
                 'research_board': {'tech_tile_slots': [6, 10, 8, 2, 9, 3, 4, 7, 5]}}
        up = lambda tile: {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                           'tech_tile_choice': {'kind': 'Standard', 'tile': tile, 'advance_track': None}}
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': up(3)}, {'action': up(10)}, {'action': up(5)}]}
        scores = [(9.0, 't3'), (4.0, 't10'), (6.0, 't5')]
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [4.0, 9.0, 6.0])  # charge-4 leads
        state['research_board']['tech_tile_slots'] = [6, 5, 8, 10, 9, 3, 4, 7, 2]                       # 10 under Gaia
        scores = [(9.0, 't3'), (8.0, 't10'), (6.0, 't5')]
        self.assertEqual([s[0] for s in tp.tile_prefs_scores(None, snapshot, scores)], [6.0, 8.0, 9.0])  # K2: tile 5
        xenos = {'faction': 'Xenos', 'research_tracks': {t: 0 for t in tp.TRACK_KEYS.values()}}
        research = lambda track: {'action': {'type': 'ResearchAdvance', 'track': track}}
        snap = {'player': 0, 'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [xenos],
                                       'research_board': {'advanced_tech_tiles': [1, 2, 3, 5, 6, 9]}},
                'candidates': [research('ArtificialIntelligence'), research('Navigation')]}
        lifted = tp.track_set_scores(None, snap, [(9.0, 'ai'), (5.0, 'nav')])
        self.assertEqual([s[0] for s in lifted], [5.0, 9.0])                  # AI late
        snap['state']['research_board']['advanced_tech_tiles'][2] = 11          # X4: a good tile on AI
        self.assertEqual([s[0] for s in tp.track_set_scores(None, snap, [(9.0, 'ai'), (5.0, 'nav')])], [9.0, 5.0])

    def test_niche_tracks_for_hadsch_hallas_and_xenos(self):
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        lv = lambda **k: {**{t: 0 for t in tp.TRACK_KEYS.values()}, **k}
        me = {'faction': 'HadschHallas', 'research_tracks': lv(economy=2)}
        rival = {'faction': 'Geodens', 'research_tracks': lv(terraforming=3, gaia=0, ai=1)}
        state = {'round': 3, 'phase': {'ActionPhase': {}}, 'players': [me, rival]}
        research = lambda t: {'action': {'type': 'ResearchAdvance', 'track': t}}
        snapshot = {'player': 0, 'state': state,
                    'candidates': [research('Economy'), research('Terraforming'), research('GaiaProject')]}
        scores = [(9.0, 'eco'), (6.0, 'tf'), (2.0, 'gaia')]
        self.assertEqual([s[0] for s in tp.niche_tracks_scores(None, snapshot, scores)], [2.0, 6.0, 9.0])
        me['research_tracks'] = lv(economy=1)                                  # before Economy 2 / Navigation 2
        self.assertIs(tp.niche_tracks_scores(None, snapshot, scores), scores)
        me.update(faction='Xenos', research_tracks=lv())                        # no Gaia faction: Gaia leads
        self.assertEqual([s[0] for s in tp.niche_tracks_scores(None, snapshot, scores)], [2.0, 6.0, 9.0])
        rival['faction'] = 'Terrans'                                            # a Gaia faction plays: untouched
        self.assertIs(tp.niche_tracks_scores(None, snapshot, scores), scores)

    def test_fed_compare_puts_the_best_federation_first_in_goals(self):
        import four_factions.preparation as p
        saved = p.goals_for
        self.addCleanup(setattr, p, 'goals_for', saved)
        p.goals_for = lambda snapshot, **kwargs: ['other-goal']
        tp.install_fed_compare()
        sats = lambda n: [f'{i},9' for i in range(n)]
        snapshot = {'player': 0, 'state': {'round': 6, 'phase': {'ActionPhase': {}}, 'players': [{'faction': 'Xenos'}]},
                    'candidates': [{'action': {'type': 'Pass'}},
                                   {'action': {'type': 'FormFederation', 'satellite_hexes': sats(6)}},
                                   {'action': {'type': 'FormFederation', 'satellite_hexes': sats(3)}},
                                   {'action': {'type': 'FormFederation', 'satellite_hexes': sats(1)}}]}
        scores = [(0.0, 'pass'), (-16.0, 'f6'), (-16.0, 'f3'), (-20.0, 'f1')]
        tp.fed_remember_scores(None, snapshot, scores)
        self.assertEqual(p.goals_for(snapshot), ['other-goal'])                # part off
        tp._guide['fed'] = True                                                 # restored by setUp's cleanup
        goals = p.goals_for(snapshot)
        self.assertEqual((goals[0].family, goals[0].first), ('root', 2))       # best score, fewer satellites on a tie
        self.assertEqual(goals[1:], ['other-goal'])
        other = dict(snapshot)                                                  # another snapshot: no ranking kept
        self.assertEqual(p.goals_for(other), ['other-goal'])

    def test_track_caps_close_a_guide_track_at_its_level(self):
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        levels = {t: 0 for t in tp.TRACK_KEYS.values()}
        levels['navigation'] = 4
        player = {'faction': 'Gleens', 'research_tracks': levels}
        snapshot = {'player': 0, 'state': {'round': 3, 'phase': {'ActionPhase': {}}, 'players': [player]},
                    'candidates': [{'action': {'type': 'ResearchAdvance', 'track': 'Navigation'}},
                                   {'action': {'type': 'ResearchAdvance', 'track': 'GaiaProject'}}]}
        lifted = tp.track_set_scores(None, snapshot, [(5.0, 'nav'), (3.0, 'gaia')])
        self.assertEqual([s[0] for s in lifted], [3.0, 5.0])     # Navigation 4 is the end: Gaia leads
        levels['navigation'] = 3
        scores = [(5.0, 'nav'), (3.0, 'gaia')]
        self.assertEqual(tp.track_set_scores(None, snapshot, scores), scores)
        tp._guide['faction_guide'] = False
        levels['navigation'] = 4
        self.assertEqual(tp.track_set_scores(None, snapshot, scores), scores)   # caps off: both on-guide

    def test_track_steps_lead_research_until_the_guide_level(self):
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        levels = {t: 0 for t in tp.TRACK_KEYS.values()}
        levels['gaia'] = 1
        player = {'faction': 'BalTaks', 'research_tracks': levels}
        state = {'round': 1, 'phase': {'ActionPhase': {}},
                 'research_board': {'tech_tile_slots': [9, 7, 8, 6, 4, 2, 3, 10, 5]}, 'players': [player]}
        actions = [{'type': 'ResearchAdvance', 'track': 'Economy'}, {'type': 'ResearchAdvance', 'track': 'GaiaProject'},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Standard', 'tile': 10, 'advance_track': 'Economy'}},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Standard', 'tile': 10, 'advance_track': 'GaiaProject'}},
                   {'type': 'Build', 'coord': '2,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(6.0, 'eco'), (2.0, 'gaia'), (20.0, 'tile-eco'), (19.0, 'tile-gaia'), (30.0, 'mine')]
        lifted = tp.track_steps_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [2.0, 6.0, 19.0, 20.0, 30.0])   # swaps only, the mine untouched
        self.assertIn('track_steps', lifted[1][1])
        levels['gaia'] = 4
        self.assertIs(tp.track_steps_scores(None, snapshot, scores), scores)    # level reached
        levels['gaia'] = 1
        state['round'] = 6
        self.assertIs(tp.track_steps_scores(None, snapshot, scores), scores)    # round 6 is free
        # Bescods: the round-2 entry waits for round 2; Science 2 leads in round 1.
        state['round'] = 1
        player['faction'] = 'Bescods'
        snapshot['candidates'] = [{'action': {'type': 'ResearchAdvance', 'track': t}}
                                  for t in ('Economy', 'Science', 'Navigation')]
        lifted = tp.track_steps_scores(None, snapshot, [(6.0, 'eco'), (2.0, 'sci'), (1.0, 'nav')])
        self.assertEqual([s[0] for s in lifted], [2.0, 6.0, 1.0])
        levels['science'] = 2
        scores = [(6.0, 'eco'), (2.0, 'sci'), (1.0, 'nav')]
        self.assertIs(tp.track_steps_scores(None, snapshot, scores), scores)    # Economy waits for round 2
        tp._guide['faction_guide'] = False
        levels['science'] = 0
        self.assertIs(tp.track_steps_scores(None, snapshot, scores), scores)    # byfaction alone: off

    def test_gaia4_first_blocks_terraforming_and_off_gaia_tiles(self):
        from current_actions.conservation import blocked
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2},
                  'structures': [{'kind': 'TradingStation', 'hex': '0,0'}, {'kind': 'Mine', 'hex': '1,0'}],
                  'resources': {'ore': 5}}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        tile = lambda track: {'kind': 'Standard', 'tile': 7, 'advance_track': track, 'bonus_build_coord': None}
        actions = [{'type': 'ResearchAdvance', 'track': 'Terraforming'},
                   {'type': 'ResearchAdvance', 'track': 'GaiaProject'},
                   {'type': 'ResearchAdvance', 'track': 'Science'},
                   {'type': 'PowerAction', 'id': 5, 'coord': None},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab', 'tech_tile_choice': tile('Science')},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab', 'tech_tile_choice': tile('GaiaProject')},
                   {'type': 'Build', 'coord': '2,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(float(9-i), str(i)) for i in range(len(actions))]
        lifted = tp.gaia4_first_scores(None, snapshot, scores)
        self.assertEqual([blocked(s) for s in lifted], [True, False, True, False, True, False, False])   # knowledge power action stays
        self.assertIn('gaia4_first', lifted[0][1])
        player['research_tracks']['gaia'] = 4
        self.assertIs(tp.gaia4_first_scores(None, snapshot, scores), scores)      # Gaia 4 reached
        player['research_tracks']['gaia'] = 2
        state['round'] = 3
        self.assertIs(tp.gaia4_first_scores(None, snapshot, scores), scores)      # rounds 1-2 only
        state['round'] = 1
        player['faction'] = 'Firaks'
        self.assertIs(tp.gaia4_first_scores(None, snapshot, scores), scores)      # BalTaks only

    def test_gaia4_first_ore_power_action_leads_and_conversion_is_out(self):
        from current_actions.conservation import blocked
        tp._guide.update(byfaction=True, faction_guide=True)
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2},
                  'structures': [{'kind': 'ResearchLab', 'hex': '0,0'}], 'resources': {'ore': 3, 'credits': 6}}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'Build', 'coord': '2,0'},
                   {'type': 'FreeAction', 'kind': 'PowerToOre', 'count': 1},
                   {'type': 'PowerAction', 'id': 3, 'coord': None}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        lifted = tp.gaia4_first_scores(None, snapshot, [(9.0, 'm'), (8.0, 'c'), (1.0, 'pa')])
        self.assertTrue(blocked(lifted[1]))                                        # 3 power for 1 ore is out
        self.assertGreater(lifted[2][0], lifted[0][0])                             # the ore power action leads
        player['resources']['ore'] = 5                                             # one ore missing: conversion enough
        lifted = tp.gaia4_first_scores(None, snapshot, [(9.0, 'm'), (8.0, 'c'), (1.0, 'pa')])
        self.assertFalse(blocked(lifted[1]))
        self.assertGreater(lifted[2][0], lifted[0][0])                             # the ore power action still leads
        player['resources']['ore'] = 6
        scores = [(9.0, 'm'), (8.0, 'c'), (1.0, 'pa')]
        self.assertIs(tp.gaia4_first_scores(None, snapshot, scores), scores)      # academy ore held: no lead

    def test_gaia4_first_ore_does_not_lead_without_credits(self):
        from current_actions.conservation import blocked
        tp._guide.update(byfaction=True, faction_guide=True)
        res = {'ore': 3, 'credits': 5, 'power': {'bowl3': 4}}
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2},
                  'structures': [{'kind': 'ResearchLab', 'hex': '0,0'}], 'resources': res}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'Build', 'coord': '2,0'},
                   {'type': 'FreeAction', 'kind': 'PowerToOre', 'count': 1},
                   {'type': 'PowerAction', 'id': 3, 'coord': None}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(9.0, 'm'), (8.0, 'c'), (1.0, 'pa')]
        self.assertIs(tp.gaia4_first_scores(None, snapshot, scores), scores)      # 5 credits < 6: nothing leads
        res['power']['bowl3'] = 5                                                  # 5 + 1 left over = 6
        lifted = tp.gaia4_first_scores(None, snapshot, scores)
        self.assertTrue(blocked(lifted[1]))                                        # 3 ore short: conversion is out
        self.assertGreater(lifted[2][0], lifted[0][0])
        res.update(ore=1, power={'bowl3': 4})
        player['structures'] = [{'kind': 'ResearchLab', 'hex': '0,0'}, {'kind': 'TradingStation', 'hex': '1,0'}]
        self.assertEqual(tp._gaia4_ore_short(player), 2)                           # falls through to the lab upgrade
        res['credits'] = 4
        self.assertEqual(tp._gaia4_ore_short(player), 0)

    def test_gaia4_first_plan_cost_counts_the_tiles(self):
        from four_factions.preparation import Goal
        tp._guide.update(byfaction=True, faction_guide=True)
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2},
                  'structures': [{'kind': 'ResearchLab', 'hex': '0,0'}], 'resources': {}}
        snapshot = {'player': 0, 'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}}
        goal = Goal('research-gaia-4', 'research', target='GaiaProject', level=4)
        # direct research first, then the academy tile with its upgrade paid (Codex debate 1/1, 2/2)
        self.assertEqual(tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 8}),
                         [{'knowledge': 8}, {'knowledge': 4, 'ore': 6, 'credits': 6}])
        player['structures'] = [{'kind': 'TradingStation', 'hex': '0,0'}]
        self.assertEqual(tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 8}),
                         [{'knowledge': 8}, {'knowledge': 4, 'ore': 3, 'credits': 5},
                          {'knowledge': 0, 'ore': 9, 'credits': 11}])
        player['research_tracks']['gaia'] = 3                                       # one tile enough: the lab only
        self.assertEqual(tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 4}),
                         [{'knowledge': 4}, {'knowledge': 0, 'ore': 3, 'credits': 5}])
        player['research_tracks']['gaia'] = 2
        player['structures'] = [{'kind': 'Academy', 'hex': '0,0'}]
        self.assertEqual(tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 8}), [{'knowledge': 8}])

    def test_gaia4_first_eclipse_boost_bans_and_leads_on_gaia(self):
        from current_actions.conservation import blocked
        tp._guide.update(byfaction=True, faction_guide=True)
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2}, 'structures': [], 'resources': {}}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'Build', 'coord': '2,0'},
                   {'type': 'EclipseResearchBoost', 'track': 'Terraforming'},
                   {'type': 'EclipseResearchBoost', 'track': 'Science'},
                   {'type': 'EclipseResearchBoost', 'track': 'GaiaProject'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(9.0, 'm'), (8.0, 't'), (7.0, 's'), (1.0, 'g')]
        lifted = tp.gaia4_first_scores(None, snapshot, scores)
        self.assertEqual([blocked(s) for s in lifted], [False, True, True, False])
        self.assertGreater(lifted[3][0], lifted[0][0])
        self.assertIn('Eclipse research action', lifted[3][1])
        only = {**snapshot, 'candidates': snapshot['candidates'][:3]}               # no Gaia boost: only Terraforming out
        lifted = tp.gaia4_first_scores(None, only, scores[:3])
        self.assertEqual([blocked(s) for s in lifted], [False, True, False])

    def test_gaia4_first_eclipse_boost_and_ore_lead(self):
        tp._guide.update(byfaction=True, faction_guide=True)
        res = {'ore': 3, 'credits': 6, 'power': {'bowl3': 4}}
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2},
                  'structures': [{'kind': 'ResearchLab', 'hex': '0,0'}], 'resources': res}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'Build', 'coord': '2,0'},
                   {'type': 'PowerAction', 'id': 3, 'coord': None},
                   {'type': 'EclipseResearchBoost', 'track': 'GaiaProject'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(9.0, 'm'), (1.0, 'pa'), (0.5, 'eb')]
        lifted = tp.gaia4_first_scores(None, snapshot, scores)
        self.assertGreater(lifted[2][0], lifted[1][0])                             # no ordinary Gaia research: boost leads
        self.assertGreater(lifted[2][0], lifted[0][0])
        actions.append({'type': 'ResearchAdvance', 'track': 'GaiaProject'})
        snapshot['candidates'] = [{'action': a} for a in actions]
        scores = scores + [(0.2, 'r')]
        lifted = tp.gaia4_first_scores(None, snapshot, scores)
        self.assertGreater(lifted[1][0], lifted[0][0])                             # bowl III 4: ore power action leads
        self.assertLess(lifted[2][0], lifted[1][0])
        res['power']['bowl3'] = 7
        lifted = tp.gaia4_first_scores(None, snapshot, scores)
        self.assertGreater(lifted[2][0], lifted[1][0])                             # 7 power: the boost leads
        self.assertGreater(lifted[2][0], lifted[0][0])

    def test_gaia4_first_plan_cost_has_the_eclipse_variant(self):
        from four_factions.preparation import Goal
        tp._guide.update(byfaction=True, faction_guide=True)
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2}, 'structures': [], 'resources': {},
                  'explored_ships': [tp.ECLIPSE_SHIP]}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player], 'used_spaceship_actions': {}}
        snapshot = {'player': 0, 'state': state}
        goal = Goal('research-gaia-4', 'research', target='GaiaProject', level=4)
        self.assertIn({'knowledge': 6, 'power': 3}, tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 8}))
        state['used_spaceship_actions'] = {tp.ECLIPSE_RESEARCH_ACTION: 1}
        self.assertFalse(any('power' in c for c in tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 8})))
        state['used_spaceship_actions'] = {}
        player['explored_ships'] = []
        self.assertFalse(any('power' in c for c in tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 8})))

    def test_cost_affordable_reserves_the_power_of_the_eclipse_action(self):
        tp._guide['mj01'] = True                           # restored by setUp's cleanup
        player = {'faction': 'BalTaks', 'resources': {'power': {'bowl1': 0, 'bowl2': 0, 'bowl3': 3}}}
        cost = {'knowledge': 2, 'power': 3}
        budget = {'knowledge': 2, 'ore': 0, 'credits': 0, 'qic': 0}
        self.assertTrue(tp._cost_affordable(player, budget, cost))
        player['resources']['power']['bowl3'] = 2
        self.assertFalse(tp._cost_affordable(player, budget, cost))
        player['resources']['power']['bowl3'] = 3
        self.assertFalse(tp._cost_affordable(player, {**budget, 'knowledge': 1}, cost))   # the power is reserved

    def test_track_first_blocks_off_target_research_and_tiles(self):
        from current_actions.conservation import blocked
        tp._guide.update(byfaction=True, faction_guide=True)
        player = {'faction': 'Gleens', 'research_tracks': {'navigation': 1}, 'structures': []}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        tile = lambda track: {'kind': 'Standard', 'tile': 7, 'advance_track': track, 'bonus_build_coord': None}
        actions = [{'type': 'ResearchAdvance', 'track': 'Navigation'},
                   {'type': 'ResearchAdvance', 'track': 'Economy'},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab', 'tech_tile_choice': tile('Economy')},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab', 'tech_tile_choice': tile('Navigation')},
                   {'type': 'Build', 'coord': '2,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(1.0, 'n'), (9.0, 'e'), (8.0, 'te'), (2.0, 'tn'), (5.0, 'm')]
        lifted = tp.track_first_scores(None, snapshot, scores)
        self.assertEqual([blocked(s) for s in lifted], [False, True, True, False, False])
        self.assertIn('track_first', lifted[1][1])
        only = {**snapshot, 'candidates': snapshot['candidates'][1:]}                # target research not offered
        self.assertEqual([blocked(s) for s in tp.track_first_scores(None, only, scores[1:])],
                         [False, True, False, False])
        state['round'] = 3
        self.assertIs(tp.track_first_scores(None, snapshot, scores), scores)       # rounds 1-2 only
        state['round'] = 1
        player['research_tracks']['navigation'] = 2
        self.assertIs(tp.track_first_scores(None, snapshot, scores), scores)       # target met
        player['research_tracks']['navigation'] = 1
        player['faction'] = 'Terrans'
        self.assertIs(tp.track_first_scores(None, snapshot, scores), scores)       # no round target

    def test_block_out_releases_knowledge_spend_pass(self):
        from current_actions.conservation import BLOCKED, PREFIX, blocked
        scores = [(2.0, 'research'), (BLOCKED, PREFIX+'knowledge spend: research before passing'),
                  (BLOCKED, PREFIX+'prune: x')]
        res = tp._block_out(scores, {0}, 'ban')
        self.assertTrue(blocked(res[0]))
        self.assertFalse(blocked(res[1]))
        self.assertLess(res[1][0], 2.0)
        self.assertTrue(blocked(res[2]))
        plain = [(2.0, 'r'), (BLOCKED, PREFIX+'prune: x')]
        self.assertEqual(tp._block_out(plain, {0}, 'ban'), plain)

    def test_track_first_first_open_does_not_count_pruned_or_blocked_tiles(self):
        from current_actions.conservation import BLOCKED, PREFIX, blocked
        tp._guide.update(byfaction=True, faction_guide=True)
        player = {'faction': 'Gleens', 'research_tracks': {'navigation': 1}, 'structures': []}
        state = {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}
        tile = lambda track: {'kind': 'Standard', 'tile': 7, 'advance_track': track, 'bonus_build_coord': None}
        actions = [{'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab', 'tech_tile_choice': tile('Economy')},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab', 'tech_tile_choice': tile('Navigation')},
                   {'type': 'Build', 'coord': '2,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(8.0, 'te'), (2.0, 'tn'), (5.0, 'm')]

        def run(flag, pruned, scores=scores):
            with mock.patch.dict(tp._guide, {'first_open': flag}), \
                    mock.patch.object(tp, 'prune_indices', return_value=pruned) as prune:
                lifted = tp.track_first_scores(None, snapshot, scores)
            return [blocked(s) for s in lifted], prune
        self.assertEqual(run(True, {1})[0], [False, False, False])                  # the wanted tile is pruned: group open
        self.assertEqual(run(True, set())[0], [True, False, False])                 # open: ban as before
        shut = [(8.0, 'te'), (BLOCKED, PREFIX+'x'), (5.0, 'm')]
        self.assertEqual(run(True, set(), shut)[0], [False, True, False])           # already blocked in scores: open
        flags, prune = run(False, {1})
        self.assertEqual(flags, [True, False, False])                               # flag off: as before
        prune.assert_not_called()

    def test_gaia4_first_direct_research_stays_when_building_is_short(self):
        # Codex debate 2/2: lab held, Gaia 2, 8 knowledge, no ore or credits — research to 4 directly is affordable
        # even though the academy-tile route is not.
        from four_factions.preparation import Goal
        tp._guide.update(byfaction=True, faction_guide=True)
        player = {'faction': 'BalTaks', 'research_tracks': {'gaia': 2},
                  'structures': [{'kind': 'ResearchLab', 'hex': '0,0'}],
                  'resources': {'power': {'bowl1': 0, 'bowl2': 0, 'bowl3': 0}}}
        snapshot = {'player': 0, 'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [player]}}
        goal = Goal('research-gaia-4', 'research', target='GaiaProject', level=4)
        budget = {'knowledge': 8, 'ore': 0, 'credits': 0, 'qic': 0}
        costs = tp._gaia4_plan_costs(snapshot, goal, {'knowledge': 8})
        self.assertTrue(tp._cost_affordable(player, budget, costs[0]))
        self.assertFalse(tp._cost_affordable(player, budget, costs[1]))
        self.assertTrue(any(tp._cost_affordable(player, budget, c) for c in costs))

    def test_building_limits_block_every_limited_upgrade(self):
        from current_actions.conservation import BLOCKED, blocked
        tp._guide.update(byfaction=True, faction_guide=True)   # restored by setUp's cleanup
        player = {'faction': 'Firaks', 'research_tracks': {}}
        state = {'round': 3, 'phase': {'ActionPhase': {}}, 'players': [player]}
        actions = [{'type': 'Upgrade', 'coord': '0,0', 'to': {'Academy': 'Science'}},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'PlanetaryInstitute'},
                   {'type': 'Build', 'coord': '2,0'}]
        snapshot = {'player': 0, 'state': state, 'candidates': [{'action': a} for a in actions]}
        scores = [(4.0, 'ac'), (9.0, 'pi'), (7.0, 'mine')]
        lifted = tp.building_limits_scores(None, snapshot, scores)
        # Not the top move, still blocked: the search cannot compare it (152 R3 root-74, E431).
        self.assertEqual([s[0] for s in lifted], [BLOCKED, 9.0, 7.0])
        self.assertTrue(blocked(lifted[0]) and 'building_limits' in lifted[0][1])
        state['round'] = 4
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)   # Firaks academy from round 4
        state['round'] = 3
        only = {**snapshot, 'candidates': snapshot['candidates'][:1]}
        alone = scores[:1]
        self.assertIs(tp.building_limits_scores(None, only, alone), alone)         # never empties the menu
        player['faction'] = 'Ambas'
        state['round'] = 2
        self.assertEqual([s[0] for s in tp.building_limits_scores(None, snapshot, scores)], [4.0, BLOCKED, 7.0])
        state['round'] = 3
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)   # Ambas institute from round 3
        player['faction'] = 'BalTaks'
        state['round'] = 6
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)   # BalTaks round 6 tier
        player['faction'] = 'HadschHallas'
        state['round'] = 2
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)   # weak_factions off
        tp._guide['weak_factions'] = True
        self.assertEqual([s[0] for s in tp.building_limits_scores(None, snapshot, scores)], [4.0, BLOCKED, 7.0])
        state['round'] = 3
        self.assertIs(tp.building_limits_scores(None, snapshot, scores), scores)   # institute from round 3

    def test_academy_economy_leads_research_and_the_tile_track_until_economy_two(self):
        state = {'round': 2, 'phase': {'ActionPhase': {}},
                 'research_board': {'tech_tile_slots': [9, 7, 8, 6, 4, 2, 3, 10, 5]},
                 'players': [{'faction': 'Taklons', 'research_tracks': {'economy': 0, 'science': 1},
                              'structures': [{'kind': 'Mine', 'hex': '0,0'}, {'kind': {'Academy': 'Science'}, 'hex': '1,0'}]}]}
        actions = [{'type': 'ResearchAdvance', 'track': 'Science'}, {'type': 'ResearchAdvance', 'track': 'Economy'},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Standard', 'tile': 10, 'advance_track': 'Science'}},
                   {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab',
                    'tech_tile_choice': {'kind': 'Standard', 'tile': 10, 'advance_track': 'Economy'}},
                   {'type': 'Build', 'coord': '2,0'}]
        scores = [(6.7, 'sci'), (0.0, 'eco'), (20.0, 'tile-sci'), (19.0, 'tile-eco'), (30.0, 'mine')]
        snapshot = {'state': state, 'player': 0, 'candidates': [{'action': a} for a in actions]}
        lifted = tp.academy_economy_scores(None, snapshot, scores)
        self.assertEqual([s[0] for s in lifted], [0.0, 6.7, 19.0, 20.0, 30.0])   # swaps only, the mine untouched
        self.assertIn('research when', lifted[1][1])
        state['players'][0]['research_tracks']['economy'] = 2
        self.assertIs(tp.academy_economy_scores(None, snapshot, scores), scores)
        state['players'][0]['research_tracks']['economy'] = 0
        state['players'][0]['faction'] = 'BalTaks'
        self.assertIs(tp.academy_economy_scores(None, snapshot, scores), scores)
        # No academy yet: only the tile of the upgrade that builds one is steered.
        state['players'][0]['faction'] = 'Geodens'
        state['players'][0]['structures'] = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'ResearchLab', 'hex': '1,0'}]
        building = [{'type': 'Upgrade', 'coord': '1,0', 'to': {'Academy': 'Science'},
                     'tech_tile_choice': {'kind': 'Standard', 'tile': 2, 'advance_track': None}},
                    {'type': 'Upgrade', 'coord': '1,0', 'to': {'Academy': 'Science'},
                     'tech_tile_choice': {'kind': 'Standard', 'tile': 4, 'advance_track': None}}]
        snapshot['candidates'] = [{'action': a} for a in actions[:2]+building]
        building.append({'type': 'Upgrade', 'coord': '1,0', 'to': {'Academy': 'Science'},
                         'tech_tile_choice': {'kind': 'Standard', 'tile': 10, 'advance_track': 'Economy'}})
        building.append({'type': 'Upgrade', 'coord': '1,0', 'to': {'Academy': 'Science'},
                         'tech_tile_choice': {'kind': 'Standard', 'tile': 10, 'advance_track': 'Science'}})
        snapshot['candidates'] = [{'action': a} for a in actions[:2]+building]
        lifted = tp.academy_economy_scores(None, snapshot, [(6.7, 'sci'), (0.0, 'eco'), (31.2, 'tile-2'),
                                                           (30.5, 'tile-4'), (29.0, 'tile-10-eco'), (30.0, 'tile-10-sci')])
        # Research is not steered before the academy exists; which tile is taken is not steered either
        # (tile 2 vs tile 4 stay); among one tile's track variants Economy leads (tile 10: 30.0 <-> 29.0).
        self.assertEqual([s[0] for s in lifted], [6.7, 0.0, 31.2, 30.5, 30.0, 29.0])

    def test_income_next_counts_only_next_round_income_times_factor(self):
        import guide_value as gv
        income = [0, 3, 1, 4, 0, 0, 0]
        old_guide = {k: tp._guide[k] for k in ('income_next', 'track_income')}
        old_value = tp._value
        class FakeValue:
            @staticmethod
            def production(state, player, include_booster=False):
                return list(income)
        tp._value = FakeValue
        try:
            tp._guide['track_income'] = True
            tp._guide['income_next'] = 0.7
            round2 = {'round': 2}
            self.assertAlmostEqual(tp.income_term(round2, {'faction': 'Xenos'}), 0.7 * gv.income_value(round2, income))
            self.assertEqual(tp.income_term({'round': 6}, {'faction': 'Xenos'}), 0.0)
            tp._guide['income_next'] = None
            self.assertAlmostEqual(tp.income_term(round2, {'faction': 'Xenos'}), gv.incomes_value(round2, income))
        finally:
            tp._value = old_value
            tp._guide.update(old_guide)

    def test_income_all_counts_every_round_income_times_factor(self):
        import guide_value as gv
        income = [0, 3, 1, 4, 0, 0, 0]
        old_guide = {k: tp._guide[k] for k in ('income_all', 'income_next', 'track_income')}
        old_value = tp._value
        class FakeValue:
            @staticmethod
            def production(state, player, include_booster=False):
                return list(income)
        tp._value = FakeValue
        try:
            tp._guide['track_income'] = True
            tp._guide['income_next'] = 0.7
            tp._guide['income_all'] = 0.5
            for rnd in (2, 6):
                state = {'round': rnd}
                self.assertAlmostEqual(tp.income_term(state, {'faction': 'Xenos'}), 0.5 * gv.incomes_value(state, income))
        finally:
            tp._value = old_value
            tp._guide.update(old_guide)

    def test_fed_progress_fixed_skips_fed_next(self):
        cluster = [('PlanetaryInstitute', '0,0'), ('Academy', '1,0'), ('Mine', '2,0'),
                   ('Academy', '8,8'), ('TradingStation', '9,8'), ('TradingStation', '10,8')]
        old = {k: tp._guide.get(k) for k in ('fed_next', 'fed_progress_fixed')}
        self.addCleanup(tp._guide.update, old)
        tp._guide['fed_next'] = True
        tp._guide['fed_progress_fixed'] = True
        with mock.patch.object(tp, '_fed_next', side_effect=AssertionError('fed_next must be skipped')):
            self.assertAlmostEqual(self._fed_progress3(cluster), 2*tp.FED_PROGRESS_CHARGES/1.5)

    def test_track_income_sweet_counts_economy_to_two_and_science_on_guide_tracks(self):
        from four_factions.value import INCOME
        state = {'research_board': {'economy_research_tile_side': 'Power'}}
        economy = INCOME['economy']['Power']
        player = {'faction': 'Xenos', 'research_tracks': {'economy': 3, 'science': 2}}
        excess = tp._track_income_excess(state, player)
        expected = [a-b+c for a, b, c in zip(economy[3], economy[2], INCOME['science'][2])]
        self.assertEqual(excess, expected)                        # Economy above 2 and all Science uncounted
        player['research_tracks']['economy'] = 2
        self.assertEqual(tp._track_income_excess(state, player), INCOME['science'][2])
        player['faction'] = 'Taklons'                             # Science is a Taklons guide track
        self.assertEqual(tp._track_income_excess(state, player), [0]*7)
        player['faction'] = 'Terrans'                             # Terrans: Economy counted to 4 (PG18-T20)
        player['research_tracks']['economy'] = 4
        self.assertEqual(tp._track_income_excess(state, player), INCOME['science'][2])
        player['faction'] = 'Geodens'                             # Geodens: to 3 (B14-03)
        self.assertEqual(tp._track_income_excess(state, player),
                         [a-b+c for a, b, c in zip(economy[4], economy[3], INCOME['science'][2])])
        player['faction'] = 'HadschHallas'                        # Economy first: counted at every level
        player['research_tracks']['economy'] = 4
        self.assertEqual(tp._track_income_excess(state, player), [0]*7)
        self.assertTrue(any(INCOME['science'][2]))                # the table rows used above are not empty
        self.assertTrue(any(a != b for a, b in zip(economy[3], economy[2])))

    def test_economy_cap_by_lost_fleet_economy_tile_side(self):
        power = {'research_board': {'economy_research_tile_side': 'Power'}}
        vp = {'research_board': {'economy_research_tile_side': 'VictoryPoints'}}
        self.assertEqual(tp._economy_cap(power), 2)
        self.assertEqual(tp._economy_cap(vp), 4)
        self.assertEqual(tp._economy_cap({}), 2)
        self.assertEqual(tp._economy_cap(None), 2)
        player = {'faction': 'Taklons', 'research_tracks': {}}
        with mock.patch.object(tp, '_part', lambda p, name: name == 'mj01'):
            self.assertEqual(tp._track_caps(player, state=power)['economy'], 2)
            self.assertEqual(tp._track_caps(player, state=vp)['economy'], 4)

    def test_research_when_land_leads_range_without_land_and_economy_when_safe(self):
        state = {'round': 2, 'phase': {'ActionPhase': {}},
                 'players': [{'faction': 'Terrans', 'research_tracks': {'economy': 0}}]}
        actions = [{'type': 'ResearchAdvance', 'track': 'ArtificialIntelligence'},
                   {'type': 'ResearchAdvance', 'track': 'Navigation'},
                   {'type': 'ResearchAdvance', 'track': 'Economy'},
                   {'type': 'ResearchAdvance', 'track': 'Terraforming'},
                   {'type': 'Build', 'coord': '2,0'}]
        scores = [(4.7, 'ai'), (3.7, 'nav'), (0.0, 'eco'), (5.3, 'tf'), (30.0, 'mine')]
        snapshot = {'state': state, 'player': 0, 'candidates': [{'action': a} for a in actions]}
        with mock.patch.object(tp, '_land_counts', return_value=(0, 0)):
            lifted = tp.research_when_land_scores(None, snapshot, scores)
            self.assertEqual([s[0] for s in lifted], [4.7, 5.3, 0.0, 3.7, 30.0])   # Navigation takes the best research score
            self.assertIn('no land', lifted[1][1])
            snapshot['candidates'] = [{'action': a} for a in actions if a.get('track') != 'Navigation']
            lifted = tp.research_when_land_scores(None, snapshot, scores[:1]+scores[2:])
            self.assertEqual([s[0] for s in lifted], [4.7, 0.0, 5.3, 30.0])        # no Navigation offered: Terraforming already best
        snapshot['candidates'] = [{'action': a} for a in actions]
        with mock.patch.object(tp, '_land_counts', return_value=(5, 0)):
            lifted = tp.research_when_land_scores(None, snapshot, scores)
            self.assertEqual([s[0] for s in lifted], [4.7, 3.7, 5.3, 0.0, 30.0])   # safe land: Economy leads
            self.assertIn('land safe', lifted[2][1])
            state['players'][0]['research_tracks']['economy'] = 2
            self.assertIs(tp.research_when_land_scores(None, snapshot, scores), scores)
            state['players'][0]['research_tracks']['economy'] = 0
        with mock.patch.object(tp, '_land_counts', return_value=(5, 2)):
            self.assertIs(tp.research_when_land_scores(None, snapshot, scores), scores)   # contested: untouched
        state['round'] = 4
        with mock.patch.object(tp, '_land_counts', return_value=(0, 0)):
            self.assertIs(tp.research_when_land_scores(None, snapshot, scores), scores)   # rounds 1-3 only

    def test_ship_entries_and_ship_upgrades_are_not_budgeted(self):
        # User (2026-10-17): a ship entered with range QIC can make the chain cheaper — Twilight's
        # lab for 3 power + 2 ore instead of 3 ore 5 credits. The entry is never blocked and the
        # ship's upgrade counts as a chain step like any Upgrade; the owed sum is recomputed after it.
        from bgg_openings.catalog import parse_buildings
        from current_actions.conservation import blocked
        ts = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'TradingStation', 'hex': '1,0'}]
        lab = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'ResearchLab', 'hex': '1,0'}]
        before = self.snapshot(8, 13, ts, [
            {'type': 'ExploreSpaceship', 'ship': 'Rebellion'},
            {'type': 'TwilightFreeResearchLab', 'coord': '1,0'},
            {'type': 'Build', 'coord': '2,0'}], qic=1, bowl3=3)
        after = [self.snapshot(8, 13, ts, [], qic=0, bowl3=3),           # entry: the range QIC
                 self.snapshot(6, 13, lab, [], qic=1, bowl3=0),          # 2 ore + 3 power, lab reached
                 self.snapshot(7, 11, ts+[{'kind': 'Mine', 'hex': '2,0'}], [], qic=1, bowl3=3)]
        scores = [(9.0, 'rebellion'), (8.0, 'twilight lab'), (7.0, 'mine')]
        masked = tp.opening_budget_scores(self.Env(after), before, scores, parse_buildings('1AC+2M'),
                                          float('inf'))
        # The mine: 7 ore + 1 QIC + 1 (3 power) = 9 ore, 11 credits against RL 3/5 + AC 6/6: it pays.
        self.assertEqual([blocked(s) for s in masked], [False, False, False])
        after[2] = self.snapshot(6, 11, ts+[{'kind': 'Mine', 'hex': '2,0'}], [], qic=1, bowl3=3)
        masked = tp.opening_budget_scores(self.Env(after), before, scores, parse_buildings('1AC+2M'),
                                          float('inf'))
        self.assertEqual([blocked(s) for s in masked], [False, False, True])
        self.assertIn('9 ore 11 credits', masked[2][1])

    def test_install_wraps_select_action_once(self):
        import bgg_openings.planning as planning
        original = planning.select_action
        self.addCleanup(setattr, planning, 'select_action', original)
        tp.install_opening_budget()
        tp.install_opening_budget()
        self.assertTrue(planning.select_action._opening_budget)
        self.assertIs(planning.select_action.__wrapped__, getattr(original, '__wrapped__', original))
        self.assertTrue(tp._guide['opening_budget'])

    @staticmethod
    def track_plan_state(rival='Taklons'):
        empty = {'planet': None, 'structures': [], 'satellites': []}
        hexes = {f'{q},{r}': dict(empty) for q in range(-4, 5) for r in range(-4, 5)}
        hexes['0,0'] = {**empty, 'planet': {'planet_type': 'Terra', 'owner': 0, 'is_gaia_formed': False},
                        'structures': [{'kind': 'Mine', 'owner': 0}]}
        hexes['2,0'] = {**empty, 'planet': {'planet_type': 'Desert', 'owner': None, 'is_gaia_formed': False}}
        hexes['0,1'] = {**empty, 'planet': {'planet_type': 'Transdim', 'owner': None, 'is_gaia_formed': False}}
        terrans = {'faction': 'Terrans', 'player_id': 0, 'passed': False,
                   'research_tracks': {'terraforming': 0, 'navigation': 0, 'ai': 0, 'gaia': 1, 'economy': 0, 'science': 0},
                   'resources': {'ore': 4, 'credits': 10, 'knowledge': 4, 'qic': 0, 'spent_gaia_formers': 0,
                                 'power': {'bowl1': 4, 'bowl2': 4, 'bowl3': 0, 'gaia_forming': 0}},
                   'structures': [{'kind': 'Mine', 'hex': '0,0'}], 'tech_tiles': [], 'covered_tech_tiles': [],
                   'booster': None, 'artifacts': [],
                   'gaiaformers_total': 1, 'gaiaformers_deployed': 0, 'gaiaformers_in_gaia_area': 0}
        other = {'faction': rival, 'player_id': 1, 'structures': [], 'research_tracks': {'navigation': 0},
                 'tech_tiles': [], 'covered_tech_tiles': [], 'resources': {'qic': 0}}
        return {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [terrans, other], 'board': {'hexes': hexes},
                'research_board': {'economy_research_tile_side': 'Power', 'advanced_tech_tiles': [0]*6}}

    def test_track_plans_follow_the_faction_tracks_and_open_colonies(self):
        state = self.track_plan_state()
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        self.assertEqual(tp.track_plan_goals(snapshot), [])                           # part off
        tp._guide['track_plans'] = True                                               # restored by setUp's cleanup
        # Terrans without a Gaia rival (T2): Navigation 2 → Science 4 → Economy; Navigation 2 reaches 2,0.
        self.assertEqual(tp._plan_tracks(state, 0), [('navigation', 2), ('science', 2), ('economy', 2)])
        plans = tp.track_plan_goals(snapshot)
        names = [p.name for p in plans]
        self.assertEqual(names[:3], ['track-plan-Navigation-2>colony@2,0', 'track-plan-Science-2', 'track-plan-Economy-2'])
        self.assertEqual([s.family for s in plans[0].steps], ['research', 'colony'])
        self.assertEqual((plans[0].steps[0].target, plans[0].steps[0].level, plans[0].steps[1].coord), ('Navigation', 2, '2,0'))
        # Off the guide list only with a colony: AI 1's QIC reaches 2,0, the free former takes the transdim 0,1;
        # Terraforming 1 opens nothing (same ore per step) and gets no plan.
        self.assertIn('track-plan-ArtificialIntelligence-1>colony@2,0', names)
        self.assertIn('track-plan-GaiaProject-2>colony@0,1', names)
        self.assertFalse(any('Terraforming' in n for n in names))
        self.assertTrue(all(p.family == 'ordered' and 'track_plans' in p.sources for p in plans))
        # With a Gaia rival the Gaia plan follows Navigation (T2); a cap closes a track (BalTaks AI 4).
        rival = self.track_plan_state(rival='BalTaks')
        self.assertEqual(tp._plan_tracks(rival, 0)[1], ('gaia', 2))
        self.assertEqual(tp.track_plan_goals({'player': 0, 'state': rival, 'candidates': []})[1].name,
                         'track-plan-GaiaProject-2>colony@0,1')
        state['players'][0]['faction'] = 'BalTaks'
        state['players'][0]['research_tracks']['ai'] = 4
        self.assertNotIn('ai', [t for t, _ in tp._plan_tracks(state, 0)])
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('gaia', 4))                  # TRACK_STEPS round target leads
        state['round'] = 6
        self.assertEqual(tp.track_plan_goals(snapshot), [])                           # round 6 is free

    def test_round_tile_lead_moves_the_goals_the_tile_scores_to_the_front(self):
        from four_factions.preparation import Goal
        state = self.track_plan_state()
        player = state['players'][0]
        player['structures'] = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'TradingStation', 'hex': '1,0'}]
        state['board']['hexes']['1,0'] = {**state['board']['hexes']['1,0'],
                                          'planet': {'planet_type': 'Terra', 'owner': 0, 'is_gaia_formed': False}}
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        goals = [Goal('Economy-2', 'research', target='Economy', level=2),
                 Goal('Science@0,0', 'upgrade', '0,0', 'Science'), Goal('Science@1,0', 'upgrade', '1,0', 'Science'),
                 Goal('PlanetaryInstitute@1,0', 'upgrade', '1,0', 'PlanetaryInstitute'),
                 Goal('colony@2,0', 'colony', '2,0'), Goal('colony@3,0', 'colony', '3,0'),
                 Goal('three-federations-separate-cores', 'federations')]
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        tile = lambda condition: [{'condition': condition, 'vp_per_unit': 2}]*6
        state['round_tiles'] = tile('UpgradeTradingStation')
        self.assertIs(tp.round_tile_lead_goals(snapshot, goals), goals)             # part off
        tp._guide['round_tile_lead'] = True                                          # restored by setUp's cleanup
        first = lambda: [g.name for g in tp.round_tile_lead_goals(snapshot, goals)[:2]]
        self.assertEqual(first(), ['Science@0,0', 'Economy-2'])                      # the mine's upgrade leads
        state['round_tiles'] = tile('UpgradeResearchLab')
        self.assertEqual(first(), ['Science@1,0', 'Economy-2'])
        state['round_tiles'] = tile('UpgradeLargeBuilding')
        self.assertEqual(first(), ['PlanetaryInstitute@1,0', 'Economy-2'])
        state['round_tiles'] = tile('ResearchAdvance')
        self.assertEqual(first(), ['Economy-2', 'Science@0,0'])
        state['round_tiles'] = tile('BuildMineOnGaia')
        self.assertEqual(first(), ['colony@3,0', 'Economy-2'])
        state['round_tiles'] = tile('BuildMineOnNewPlanetType')
        self.assertEqual(first(), ['colony@2,0', 'colony@3,0'])                      # Desert and Gaia are new, Terra is not
        state['round_tiles'] = tile('TerraformingStep')
        self.assertEqual(first(), ['colony@2,0', 'Economy-2'])                       # Terra → Desert takes steps, Gaia none
        state['round_tiles'] = tile('FormFederation')
        self.assertEqual(first(), ['three-federations-separate-cores', 'Economy-2'])
        state['round_tiles'] = tile('BuildMine')
        self.assertEqual(first(), ['colony@2,0', 'colony@3,0'])
        state['round'] = 7                                                           # no tile: untouched
        self.assertIs(tp.round_tile_lead_goals(snapshot, goals), goals)

    def test_task_dedup_drops_a_regenerated_remembered_plan_without_the_menu(self):
        """E90, A arm: goals_for proposes the remembered plan again; search inserts it at goals[0] too. The wrapped
        scoring_pairs (called right after) drops the later copy from search's own list; a same-name plan with other
        steps stays; the roots list drops what goals / pairs hold; other interleave calls pass through."""
        import four_factions.preparation as p
        from four_factions.preparation import Goal
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        step_a, step_b = Goal('colony@2,0', 'colony', '2,0'), Goal('colony@3,0', 'colony', '3,0')
        remembered = Goal('track-plan-Economy-2', 'ordered', steps=(Goal('Economy-2', 'research'), step_a))
        other = Goal('track-plan-Economy-2', 'ordered', steps=(Goal('Economy-2', 'research'), step_b))
        again = Goal('track-plan-Economy-2', 'ordered', steps=(Goal('Economy-2', 'research'), step_a))
        root1 = Goal('root-1', 'root', first=1)
        p.goals_for = lambda snapshot, **kwargs: [again, other]
        p.interleave_families = lambda items, family: list(items)
        p.scoring_pairs = lambda snapshot, scores, goals: [root1, remembered]
        tp.install_task_dedup()
        tp.install_task_dedup()                                                      # installs once
        self.assertTrue(p.scoring_pairs._task_dedup_outer)
        goals = p.interleave_families(p.goals_for({}), lambda g: g.family)
        goals.insert(0, remembered)                                                  # as search does
        paired = p.scoring_pairs({}, [], goals)
        self.assertEqual(goals, [remembered, other])                                 # in place
        self.assertEqual(paired, [root1])
        roots = [root1, Goal('root-2', 'root', first=2)]
        self.assertEqual([g.name for g in p.interleave_families(roots, None)], ['root-2'])
        self.assertEqual(p.interleave_families(roots, None), roots)                  # consumed: next call untouched
        self.assertEqual(p.interleave_families([3, 1], None), [3, 1])

    def _kind_search(self, on, phase='ActionPhase', openings=None):
        """[bgg goals ->] goals_for -> scoring_pairs -> roots interleave as search calls them, kind_slots on or off;
        (goals, paired, roots)."""
        import four_factions.preparation as p
        import bgg_openings.planning as planning
        from four_factions.preparation import Goal
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(setattr, planning, 'goals', planning.goals)
        self.addCleanup(tp._kind_openings.clear)
        self.addCleanup(tp._guide.pop, 'kind_slots', None)
        tp._guide['kind_slots'] = on
        actions = [{'type': 'Build', 'coord': '0,0'}, {'type': 'Build', 'coord': '1,0'},
                   {'type': 'Upgrade', 'coord': '2,0', 'to': 'TradingStation'}, {'type': 'ResearchAdvance', 'track': 'Economy'},
                   {'type': 'Pass'}, {'type': 'PowerAction', 'id': 1, 'coord': '3,0'}]
        snapshot = {'state': {'phase': {phase: {}}, 'players': {0: {'faction': 'Terrans'}}}, 'player': 0, 'steps': 7,
                    'decision_id': 'd7', 'candidates': [{'action': a} for a in actions]}
        if openings is not None:
            planning.goals = lambda snapshot, remembered=None: list(openings)
            tp.install_kind_slots()
            self.opening_list = planning.goals(snapshot)        # the object search keeps as opening_goals
        scores = [(10, ''), (9, ''), (8, ''), (7, ''), (1, ''), (6, '')]
        research = Goal('Economy-2', 'research', target='Economy', level=2)
        seed = Goal('fed-seed@1,0', 'root', first=1)
        p.goals_for = lambda snapshot, **kwargs: [research]
        p.interleave_families = lambda items, family: list(items)
        p.scoring_pairs = lambda snapshot, scores, goals: [seed]
        tp.install_task_dedup()
        goals = p.interleave_families(p.goals_for(snapshot), None)
        paired = p.scoring_pairs(snapshot, scores, goals)
        roots = [Goal(f'root-{i}', 'root', first=i) for i in (1, 2, 3, 5, 4)]
        return goals, paired, p.interleave_families(roots, None)

    def test_kind_slots_reorders_search_lists_by_kind(self):
        """E617–E619: control (mine, 10) first; then the federation seed (mine + federation), the upgrade, the research
        plan (no first move: the best research root's 7, ahead of root-3 by order), the power-action mine (costly), pass;
        then the kinds in turn: mine's root-1, research's root-3. Pairs and roots end empty: search's merge = that order."""
        goals, paired, roots = self._kind_search(True)
        self.assertEqual([g.name for g in goals],
                         ['fed-seed@1,0', 'root-2', 'Economy-2', 'root-5', 'root-4', 'root-1', 'root-3'])
        self.assertEqual((paired, roots), ([], []))

    def test_kind_slots_round1_openings_join_the_kind_order(self):
        """Debate 1/1 (E620): search puts BGG openings first and between the others; with kind_slots their list is emptied
        in place and they take kind 'opening' at the best root's score — one right after the control, the other in turn."""
        from four_factions.preparation import Goal
        openings = [Goal('BGG-R1-a', 'bgg-opening', target='a'), Goal('BGG-R1-b', 'bgg-opening', target='b')]
        goals, paired, roots = self._kind_search(True, openings=openings)
        self.assertEqual([g.name for g in goals], ['BGG-R1-a', 'fed-seed@1,0', 'root-2', 'Economy-2', 'root-5', 'root-4',
                                                   'root-1', 'BGG-R1-b', 'root-3'])
        self.assertEqual((paired, roots, self.opening_list), ([], [], []))

    def test_kind_slots_off_or_outside_action_phase_unchanged(self):
        for on, phase in ((False, 'ActionPhase'), (True, 'Setup')):
            goals, paired, roots = self._kind_search(on, phase)
            self.assertEqual([g.name for g in goals], ['Economy-2'])
            self.assertEqual([g.name for g in paired], ['fed-seed@1,0'])
            self.assertEqual([g.name for g in roots], ['root-1', 'root-2', 'root-3', 'root-5', 'root-4'])

    def test_kind_slots_goal_kinds(self):
        from four_factions.preparation import Goal
        snapshot = {'state': {'players': {0: {'faction': 'Terrans'}}}, 'player': 0,
                    'candidates': [{'action': {'type': 'PowerAction', 'id': 1, 'coord': '3,0'}}]}
        kinds = lambda goal: set(tp._goal_kinds(snapshot, goal))
        self.assertEqual(kinds(Goal('root-0', 'root', first=0)), {'costly', 'mine'})
        self.assertEqual(kinds(Goal('fed-refill', 'root', first=0)), {'costly', 'mine', 'federation'})
        self.assertEqual(kinds(Goal('colony@2,0', 'colony', '2,0')), {'mine'})
        self.assertEqual(kinds(Goal('x', 'faction-action', target='GaiaFormation')), {'gaia'})
        self.assertEqual(kinds(Goal('x', 'ship', target='Rebellion', payoff='RebellionGainTechTile')), {'costly', 'research'})
        self.assertEqual(kinds(Goal('x', 'ship', target='Rebellion')), {'explore'})
        self.assertEqual(kinds(Goal('x', 'weird')), {'other:weird'})

    def _exec_dedup(self, mj01, goals_in, pairs_out=()):
        """goals_for -> insert nothing -> scoring_pairs, with the mj01 gate on or off; returns (goals, paired)."""
        import four_factions.preparation as p
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(tp._guide.__setitem__, 'mj01', tp._guide['mj01'])
        tp._guide['mj01'] = mj01
        snapshot = {'state': {'players': {0: {'faction': 'Terrans'}}}, 'player': 0}
        p.goals_for = lambda snapshot, **kwargs: list(goals_in)
        p.interleave_families = lambda items, family: list(items)
        p.scoring_pairs = lambda snapshot, scores, goals: list(pairs_out)
        tp.install_task_dedup()
        goals = p.goals_for(snapshot)
        paired = p.scoring_pairs(snapshot, [], goals)
        return goals, paired

    def test_task_dedup_execution_key_with_the_gate_on(self):
        """ships_menu1_all: plans that differ only by name / sources are one comparison (the first stays); a different
        steps / first / family keeps both; the B19 source flag steers viable(), so it stays in the key."""
        from four_factions.preparation import Goal
        step = Goal('colony@2,0', 'colony', '2,0')
        a = Goal('BGG-R1-1RL+2M', 'sequence', steps=(step,), sources=('x',))
        b = Goal('BalTaks-former-QIC-then-expand', 'sequence', steps=(Goal('other-name', 'colony', '2,0'),), sources=('y',))
        goals, _ = self._exec_dedup(True, [a, b])
        self.assertEqual(goals, [a])
        c = Goal('c', 'sequence', steps=(Goal('colony@3,0', 'colony', '3,0'),))
        d = Goal('d', 'sequence', steps=(step,), first=4)
        goals, _ = self._exec_dedup(True, [a, c, d])
        self.assertEqual(goals, [a, c, d])
        goals, _ = self._exec_dedup(True, [a, Goal('e', 'sequence', steps=(step,), sources=('B19',))])
        self.assertEqual(len(goals), 2)
        goals, paired = self._exec_dedup(True, [a], pairs_out=[b, d])           # the pairs drop what goals hold
        self.assertEqual(paired, [d])

    def test_task_dedup_name_only_difference_stays_with_the_gate_off(self):
        from four_factions.preparation import Goal
        step = Goal('colony@2,0', 'colony', '2,0')
        a = Goal('one', 'sequence', steps=(step,), sources=('x',))
        b = Goal('two', 'sequence', steps=(step,), sources=('y',))
        goals, paired = self._exec_dedup(False, [a, b], pairs_out=[Goal('three', 'sequence', steps=(step,))])
        self.assertEqual(goals, [a, b])
        self.assertEqual(len(paired), 1)

    def _setup_tasks(self, mj01, kind='PlaceStartingStructure', places=5, plans=3):
        """The comparison set search builds for a decision with `places` candidates, wrapped as in the all factory."""
        import four_factions.preparation as p
        from four_factions.preparation import Goal
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(tp._guide.__setitem__, 'mj01', tp._guide['mj01'])
        self.addCleanup(lambda saved=list(budget_teacher.budget_hooks): budget_teacher.budget_hooks.__setitem__(slice(None), saved))
        tp._guide['mj01'] = mj01
        tp.install_setup_places()
        tp.install_setup_places()                                                    # once
        self.assertEqual(budget_teacher.budget_hooks.count(tp.setup_places_budget), 1)
        snapshot = {'state': {'players': {0: {'faction': 'Terrans'}}}, 'player': 0,
                    'candidates': [{'action': {'type': kind, 'coord': f'{i},0'}} for i in range(places)]}
        scores = [(10.0-i, f's{i}') for i in range(places)]
        plan_goals = [Goal(f'plan-{n}', 'sequence', steps=(Goal(f'colony@{n},0', 'colony', f'{n},0'),)) for n in range(plans)]
        p.goals_for = lambda snapshot, **kwargs: list(plan_goals)
        p.interleave_families = lambda items, family: list(items)
        p.scoring_pairs = lambda snapshot, scores, goals: []
        tp.install_task_dedup()
        goals = p.interleave_families(p.goals_for(snapshot), lambda g: g.family)
        paired = p.scoring_pairs(snapshot, scores, goals)
        roots = [Goal(f'root-{i}', 'root', first=i) for i in range(1, places)]
        tasks = [Goal('current-choice', first=0), *goals, *p.interleave_families(roots, lambda g: g.family), *paired]
        return snapshot, scores, tasks

    def test_setup_places_every_open_place_is_one_comparison_with_the_gate_on(self):
        snapshot, scores, tasks = self._setup_tasks(True)
        budget = budget_teacher.budget_for(snapshot, scores, 4)
        self.assertEqual(budget, 5)                                                  # max(spec 4, 5 places)
        self.assertEqual(budget_teacher.budget_for(snapshot, scores, 8), 8)
        self.assertEqual(len(tasks), 5)
        self.assertEqual([t.first for t in tasks], [0, 1, 2, 3, 4])                  # control + root-1..4, no repeated place
        from current_actions.conservation import BLOCKED, PREFIX
        scores[3] = (BLOCKED, PREFIX+'blocked')
        self.assertEqual(budget_teacher.budget_for(snapshot, scores, 2), 4)          # blocked places are not counted

    def test_setup_places_other_decisions_and_gate_off_are_unchanged(self):
        snapshot, scores, tasks = self._setup_tasks(True, kind='Upgrade')
        self.assertEqual(budget_teacher.budget_for(snapshot, scores, 4), 4)
        self.assertEqual([t.name for t in tasks][:4], ['current-choice', 'plan-0', 'plan-1', 'plan-2'])
        snapshot, scores, tasks = self._setup_tasks(False)
        self.assertEqual(budget_teacher.budget_for(snapshot, scores, 4), 4)
        self.assertEqual(len(tasks), 1+3+4)                                          # the plans stay with the gate off

    def test_setup_places_keeps_ordered_plans_whose_first_move_is_not_predictable(self):
        import four_factions.preparation as p
        from four_factions.preparation import Goal
        snapshot, scores, tasks = self._setup_tasks(True, plans=0)
        ordered = Goal('track-plan', 'ordered', steps=(Goal('Economy-2', 'research'),))
        p.goals_for = lambda snapshot, **kwargs: [ordered, Goal('x', 'sequence', steps=(Goal('c', 'colony', '1,0'),))]
        goals = p.goals_for(snapshot)
        p.scoring_pairs(snapshot, scores, goals)
        self.assertEqual(goals, [ordered])

    def test_setup_booster_every_open_booster_is_one_comparison_plus_one_slot(self):
        snapshot, scores, tasks = self._setup_tasks(True, kind='SelectStartingBooster', places=7)
        self.assertEqual(budget_teacher.budget_for(snapshot, scores, 4), 8)          # 7 boosters + 1 slot
        self.assertEqual([t.first for t in tasks], list(range(7)))                   # control + root-1..6, plans dropped
        snapshot, scores, tasks = self._setup_tasks(False, kind='SelectStartingBooster', places=7)
        self.assertEqual(budget_teacher.budget_for(snapshot, scores, 4), 4)          # gate off: unchanged

    def test_setup_no_converge_false_at_a_setup_choice_and_delegates_elsewhere(self):
        """lab 108c: the adaptive early stop never ends a setup choice; other decisions get the inner result."""
        import faction_teachers.clock as clock
        self.addCleanup(setattr, clock, 'converged', clock.converged)
        self.addCleanup(tp._guide.__setitem__, 'mj01', tp._guide['mj01'])
        clock.converged = lambda snapshot, result, history: True
        tp._guide['mj01'] = True
        tp.install_setup_no_converge()
        tp.install_setup_no_converge()                                               # once
        self.assertFalse(hasattr(clock.converged.__wrapped__, '_setup_no_converge'))
        booster = {'state': {'players': {0: {'faction': 'Terrans'}}}, 'player': 0,
                   'candidates': [{'action': {'type': 'SelectStartingBooster', 'booster_id': b}} for b in (1, 2)]}
        other = {**booster, 'candidates': [{'action': {'type': 'Upgrade'}}]}
        self.assertFalse(clock.converged(booster, {}, []))
        self.assertTrue(clock.converged(other, {}, []))
        tp._guide['mj01'] = False
        self.assertTrue(clock.converged(booster, {}, []))                            # gate off: inner

    def test_setup_booster_pick_keeps_no_plans_but_a_start_place_keeps_faction_action(self):
        import four_factions.preparation as p
        from four_factions.preparation import Goal
        action = Goal('Geodens-PI@1,0', 'faction-action', '1,0')
        snapshot, scores, _ = self._setup_tasks(True, kind='SelectStartingBooster', places=7, plans=0)
        goals = [action]
        p.scoring_pairs(snapshot, scores, goals)
        self.assertEqual(goals, [])
        snapshot, scores, _ = self._setup_tasks(True, plans=0)
        goals = [action]
        p.scoring_pairs(snapshot, scores, goals)
        self.assertEqual(goals, [action])

    def test_setup_booster_seconds_doubles_the_cap_only_at_the_booster_pick(self):
        self.addCleanup(lambda saved=list(budget_teacher.max_seconds_hooks): budget_teacher.max_seconds_hooks.__setitem__(slice(None), saved))
        self.addCleanup(tp._guide.__setitem__, 'mj01', tp._guide['mj01'])
        tp._guide['mj01'] = True
        tp.install_setup_places()
        tp.install_setup_places()
        self.assertEqual(budget_teacher.max_seconds_hooks.count(tp.setup_booster_seconds), 1)
        player = {0: {'faction': 'Terrans'}}
        booster = {'state': {'players': player}, 'player': 0,
                   'candidates': [{'action': {'type': 'SelectStartingBooster', 'booster_id': b}} for b in (1, 2)]}
        place = {**booster, 'candidates': [{'action': {'type': 'PlaceStartingStructure', 'coord': '0,0'}}]}
        self.assertEqual(tp.setup_booster_seconds(booster, 60), 60*tp.SETUP_BOOSTER_CAP_FACTOR)
        self.assertEqual(tp.setup_booster_seconds(place, 60), 60)
        self.assertIsNone(tp.setup_booster_seconds(booster, None))

    def test_setup_booster_real_planned_tasks_have_no_bgg_goal_and_compare_every_booster(self):
        import budget_teacher
        import four_factions.preparation as p
        import parallel_search
        from four_factions.preparation import Policies, PolicyCache
        from current_actions.conservation import blocked
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(lambda saved=list(budget_teacher.budget_hooks): budget_teacher.budget_hooks.__setitem__(slice(None), saved))
        tp._guide['mj01'] = True
        self.addCleanup(tp._guide.__setitem__, 'mj01', False)
        import bgg_openings.planning as planning
        self.addCleanup(setattr, planning, 'goals', planning.goals)
        self.addCleanup(setattr, planning, 'select_forecast', planning.select_forecast)
        tp.install_setup_places()
        tp.install_setup_no_bgg()
        tp.install_task_dedup()
        env = Environment(SEED, 2000)
        snapshot = json.loads(env.snapshot_json())
        while not any(c['action']['type'] == 'SelectStartingBooster' for c in snapshot['candidates']):
            env.step(snapshot['decision_id'], 0)
            snapshot = json.loads(env.snapshot_json())
        policies = Policies({}, cache=PolicyCache(), shared_factions=True)
        scores = policies.rank(env, snapshot)
        tasks, _ = parallel_search._planned_tasks(env, snapshot, {}, scores, policies,
                                                  {'bgg_openings': True, 'shared_factions': True})
        budget = budget_teacher.budget_for(snapshot, scores, 4)
        self.assertFalse([t for t in tasks if t.family == 'bgg-opening'])
        firsts = {t.first for t in tasks[:budget] if t.first is not None}
        open_boosters = {i for i, c in enumerate(snapshot['candidates'])
                         if c['action']['type'] == 'SelectStartingBooster' and not blocked(scores[i])}
        self.assertGreater(len(open_boosters), 4)
        self.assertLessEqual(open_boosters, firsts)

    def _bgg_wrapped(self, mj01):
        import bgg_openings.planning as planning
        self.addCleanup(setattr, planning, 'goals', planning.goals)
        self.addCleanup(setattr, planning, 'select_forecast', planning.select_forecast)
        self.addCleanup(tp._guide.__setitem__, 'mj01', tp._guide['mj01'])
        self.addCleanup(tp._bgg_setup.__setitem__, 0, tp._bgg_setup[0])
        tp._guide['mj01'] = mj01
        sentinel = ['original-goals']
        planning.goals = lambda snapshot, remembered=None: sentinel
        planning.select_forecast = lambda rows, remembered, comparisons: 'original-forecast'
        tp.install_setup_no_bgg()
        tp.install_setup_no_bgg()                                                    # wraps once
        self.assertFalse(hasattr(planning.goals.__wrapped__, '_setup_no_bgg'))
        return planning, sentinel

    def test_setup_no_bgg_blocks_goals_and_forecast_only_at_a_setup_placement(self):
        planning, sentinel = self._bgg_wrapped(True)
        setup = {'state': {'players': {0: {'faction': 'Terrans'}}}, 'player': 0,
                 'candidates': [{'action': {'type': 'PlaceStartingStructure'}}]}
        other = {**setup, 'candidates': [{'action': {'type': 'Upgrade'}}]}
        self.assertEqual(planning.goals(setup, None), [])
        self.assertIsNone(planning.select_forecast((), None, []))
        self.assertIs(planning.goals(other, None), sentinel)                          # the flag is reset by every goals call
        self.assertEqual(planning.select_forecast((), None, []), 'original-forecast')
        planning.goals(setup)
        planning.goals(other)
        self.assertEqual(planning.select_forecast((), None, []), 'original-forecast')
        planning, sentinel = self._bgg_wrapped(False)                                 # gate off: always the original
        self.assertIs(planning.goals(setup, None), sentinel)
        self.assertEqual(planning.select_forecast((), None, []), 'original-forecast')

    def test_setup_placement_real_planned_tasks_have_no_bgg_goal_and_compare_every_place(self):
        import budget_teacher
        import four_factions.preparation as p
        import parallel_search
        from four_factions.preparation import Policies, PolicyCache
        from current_actions.conservation import blocked
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(lambda saved=list(budget_teacher.budget_hooks): budget_teacher.budget_hooks.__setitem__(slice(None), saved))
        tp._guide['mj01'] = True
        self.addCleanup(tp._guide.__setitem__, 'mj01', False)
        import bgg_openings.planning as planning
        self.addCleanup(setattr, planning, 'goals', planning.goals)
        self.addCleanup(setattr, planning, 'select_forecast', planning.select_forecast)
        tp.install_setup_places()
        tp.install_setup_no_bgg()
        tp.install_task_dedup()
        env = Environment(SEED, 2000)
        snapshot = json.loads(env.snapshot_json())
        self.assertTrue(any(c['action']['type'] == 'PlaceStartingStructure' for c in snapshot['candidates']))
        policies = Policies({}, cache=PolicyCache(), shared_factions=True)
        scores = policies.rank(env, snapshot)
        tasks, _ = parallel_search._planned_tasks(env, snapshot, {}, scores, policies,
                                                  {'bgg_openings': True, 'shared_factions': True})
        self.assertFalse([t for t in tasks if t.family == 'bgg-opening'])
        firsts = {t.first for t in tasks if t.first is not None}
        open_places = {i for i, c in enumerate(snapshot['candidates'])
                       if c['action']['type'] == 'PlaceStartingStructure' and not blocked(scores[i])}
        self.assertGreater(len(open_places), 1)
        self.assertLessEqual(open_places, firsts)

    def start_snapshot_two_placed(self, mine):
        """far_start_snapshot where the actor already placed the structures at `mine`."""
        snapshot = self.far_start_snapshot()
        snapshot['state']['players'][0]['structures'] = [{'hex': c} for c in mine]
        return snapshot

    def test_all_factory_first_start_is_never_blocked_for_being_far(self):
        from current_actions.conservation import blocked
        scores = [(5.0, 'far'), (4.0, 'near')]
        snapshot = self.start_snapshot_two_placed([])
        snapshot['state']['board']['hexes']['1,0']['planet']['planet_type'] = 'Ice'      # no far-start exception
        self.assertTrue(blocked(tp.guide_r1_scores(snapshot, scores)[0]))                # gate off: blocked as before
        tp._guide['mj01'] = True
        self.assertEqual(tp.guide_r1_scores(snapshot, scores), scores)                   # nothing placed yet: free

    def test_all_factory_second_start_is_free_once_the_first_is_near_and_blocked_while_it_is_far(self):
        from current_actions.conservation import blocked
        scores = [(5.0, 'far'), (4.0, 'near')]
        tp._guide['mj01'] = True
        far_first = self.start_snapshot_two_placed(['-9,0'])
        far_first['state']['board']['hexes']['1,0']['planet']['planet_type'] = 'Ice'
        self.assertTrue(blocked(tp.guide_r1_scores(far_first, scores)[0]))               # first start far: second must be near
        near_first = self.start_snapshot_two_placed(['4,0'])                              # 4,0 is 1 from the opponent at 3,0
        near_first['state']['board']['hexes']['1,0']['planet']['planet_type'] = 'Ice'
        self.assertEqual(tp.guide_r1_scores(near_first, scores), scores)                 # one near start is enough
        tp._guide['mj01'] = False
        self.assertTrue(blocked(tp.guide_r1_scores(near_first, scores)[0]))              # gate off: unchanged

    def test_plan_menu_orders_the_front_by_the_faction_row(self):
        from four_factions.preparation import Goal
        for faction, row in tp.FACTION_MENU.items():
            self.assertEqual(sorted(row), sorted(tp.MENU_DEFAULT), faction)        # every row names each family once
        state = self.track_plan_state()
        state['round_tiles'] = [{'condition': 'BuildMineOnGaia', 'vp_per_unit': 3}]*6
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        state['players'][0]['resources'].update(ore=12, qic=1, knowledge=8)         # the Desert plan is affordable (E86 ㄱ; Navigation 0→2 = 8 knowledge)
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        bare = Goal('Navigation-2', 'research', target='Navigation', level=2)
        plan = Goal('track-plan-Navigation-2>colony@2,0', 'ordered', steps=(bare, Goal('colony@2,0', 'colony', '2,0')))
        ability = Goal('Terrans-x', 'ordered', steps=(Goal('a', 'faction-action', target='X'),))
        goals = [bare, Goal('Science@0,0', 'upgrade', '0,0', 'Science'), Goal('colony@3,0', 'colony', '3,0'), ability]
        fed = Goal('federation-7', 'root', first=7)
        self.assertIs(tp.plan_menu_goals(snapshot, goals), goals)                   # part off
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        with mock.patch.object(tp, 'track_plan_goals', return_value=[plan]), \
                mock.patch.object(tp, 'fed_compare_goal', return_value=fed), \
                mock.patch.object(tp, 'token_compare_goal', return_value=None):
            menu = tp.plan_menu_goals(snapshot, goals)
            # Default row: tile (the Gaia colony) → federation → (no token) → track; the bare Navigation-2 dropped.
            self.assertEqual([g.name for g in menu[:3]], ['colony@3,0', 'federation-7', plan.name])
            self.assertEqual({g.name for g in menu[3:]}, {'Science@0,0', 'Terrans-x'})
            self.assertEqual({id(g) for g in menu[:3]}, tp._menu_front)
            state['players'][0]['faction'] = 'Itars'
            ability2 = Goal('Itars-PI@0,0-Gaia-tech@0,1', 'ordered', steps=(Goal('a', 'faction-action', target='X'),))
            goals[3] = ability2
            menu = tp.plan_menu_goals(snapshot, goals)                              # Itars row: tile → ability → federation
            self.assertEqual([g.name for g in menu[:3]], ['colony@3,0', ability2.name, 'federation-7'])
            state['round'] = 6
            del state['round_tiles']
            menu = tp.plan_menu_goals(snapshot, goals)                              # no tile: ability → federation → track
            self.assertEqual([g.name for g in menu[:3]], [ability2.name, 'federation-7', plan.name])

    def test_plan_menu_first_slots_follow_guide_menu_first(self):
        """E89 (ㄷ) B': _guide['menu_first'] = 1 puts one goal in front; the default 3 is unchanged."""
        from four_factions.preparation import Goal
        state = self.track_plan_state()
        state['round_tiles'] = [{'condition': 'BuildMineOnGaia', 'vp_per_unit': 3}]*6
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        goals = [Goal('colony@3,0', 'colony', '3,0'), Goal('Science@0,0', 'upgrade', '0,0', 'Science')]
        fed = Goal('federation-7', 'root', first=7)
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        with mock.patch.object(tp, 'track_plan_goals', return_value=[]), \
                mock.patch.object(tp, 'fed_compare_goal', return_value=fed), \
                mock.patch.object(tp, 'token_compare_goal', return_value=None):
            for first, expected in ((3, 2), (1, 1)):
                tp._guide['menu_first'] = first
                menu = tp.plan_menu_goals(snapshot, goals)
                self.assertEqual(len(tp._menu_slots), expected, first)
                self.assertEqual(len(tp._menu_front), expected, first)
                self.assertEqual(menu[0].name, 'colony@3,0')

    def test_plan_menu_fed_first_slot_puts_the_legal_first_federation_in_front(self):
        """fed_first_slot: before our first federation the legal one takes slot 1; order only."""
        from four_factions.preparation import Goal
        state = self.track_plan_state()
        state['round_tiles'] = [{'condition': 'BuildMineOnGaia', 'vp_per_unit': 3}]*6
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        goals = [Goal('colony@3,0', 'colony', '3,0'), Goal('Science@0,0', 'upgrade', '0,0', 'Science')]
        fed = Goal('federation-7', 'root', first=7)
        tp._guide['plan_menu'] = True
        self.addCleanup(tp._guide.pop, 'fed_first_slot', None)
        self.addCleanup(tp._guide.pop, 'menu_first', None)
        with mock.patch.object(tp, 'track_plan_goals', return_value=[]), \
                mock.patch.object(tp, 'fed_compare_goal', return_value=fed) as fed_mock, \
                mock.patch.object(tp, 'token_compare_goal', return_value=None):
            menu = tp.plan_menu_goals(snapshot, goals)                                   # a) part off
            self.assertEqual(menu[0].name, 'colony@3,0')
            slots_off = len(tp._menu_slots)
            tp._guide['fed_first_slot'] = True
            menu = tp.plan_menu_goals(snapshot, goals)                                   # b) on, no federation yet
            self.assertEqual(menu[0].name, 'federation-7')
            self.assertEqual(len(tp._menu_slots), slots_off)
            self.assertIn('colony@3,0', [g.name for g in menu])
            tp._guide['menu_first'] = 1                                                  # c) one slot
            menu = tp.plan_menu_goals(snapshot, goals)
            self.assertEqual(menu[0].name, 'federation-7')
            self.assertEqual(len(tp._menu_slots), 1)
            del tp._guide['menu_first']
            state['players'][0]['federated_hexes'] = ['0,0']                             # d) already federated
            menu = tp.plan_menu_goals(snapshot, goals)
            self.assertEqual(menu[0].name, 'colony@3,0')
            del state['players'][0]['federated_hexes']
            fed_mock.return_value = None                                                 # e) no legal federation
            menu = tp.plan_menu_goals(snapshot, goals)
            self.assertEqual(menu[0].name, 'colony@3,0')

    def test_install_plan_menu_spreads_the_front_over_the_three_task_lists(self):
        """E82 (ㄱ): search compares control, goals[0], roots[0], paired[0], goals[1], ... — in 102 the menu's second
        slot entered at position 3 (federation ×2–23 per faction) and the third never (four comparisons). The front
        now opens the goals, roots and scoring-pair lists, so its three slots are compared at positions 1, 2, 3."""
        import four_factions.preparation as p
        from four_factions.preparation import Goal
        for name in ('goals_for', 'interleave_families', 'scoring_pairs', 'search'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(setattr, p.Policies, 'rank', p.Policies.rank)
        state = self.track_plan_state()
        state['round_tiles'] = [{'condition': 'BuildMineOnGaia', 'vp_per_unit': 3}]*6
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        state['players'][0]['resources'].update(ore=12, qic=1, knowledge=8)         # the Desert plan is affordable (E86 ㄱ; Navigation 0→2 = 8 knowledge)
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        tile, other = Goal('colony@3,0', 'colony', '3,0'), Goal('Science@0,0', 'upgrade', '0,0', 'Science')
        fed = Goal('federation-7', 'root', first=7)
        plan = Goal('track-plan-Navigation-2>colony@2,0', 'ordered',
                    steps=(Goal('Navigation-2', 'research', target='Navigation', level=2), Goal('colony@2,0', 'colony', '2,0')))
        roots = [Goal('root-2', 'root', first=2), Goal('root-5', 'root', first=5)]
        p.goals_for = lambda snapshot, **kwargs: [tile, other]
        p.scoring_pairs = lambda snapshot, scores, goals: [Goal(f'tile-action-1-then-{g.name}', g.family, first=1)
                                                           for g in goals if g.family == 'colony']
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        tp.install_plan_menu()
        tp.install_plan_menu()                                                       # installs once
        with mock.patch.object(tp, 'track_plan_goals', return_value=[plan]), \
                mock.patch.object(tp, 'fed_compare_goal', return_value=fed), \
                mock.patch.object(tp, 'token_compare_goal', return_value=None):
            proposals = p.goals_for(snapshot)
        self.assertEqual([g.name for g in proposals], ['colony@3,0', 'federation-7', plan.name, 'Science@0,0'])
        goals = p.interleave_families(proposals, lambda g: g.family)
        self.assertEqual([g.name for g in goals], ['colony@3,0', 'Science@0,0'])  # slot 1 leads; slots 2–3 wait
        self.assertEqual([g.name for g in p.interleave_families(roots, lambda g: g.first)],
                         ['federation-7', 'root-2', 'root-5'])                       # slot 2 opens the roots
        # quick.py (candidate indices) and source_paths.py (cores) call the same name: untouched, as is an empty list.
        self.assertEqual(p.interleave_families([3, 1, 2], lambda i: i % 2), [3, 2, 1])   # the plain round-robin
        self.assertEqual(p.interleave_families([other], lambda g: g.family), [other])
        self.assertEqual(p.interleave_families([], lambda g: g.first), [])
        paired = p.scoring_pairs(snapshot, [], goals)
        self.assertEqual([g.name for g in paired], [plan.name, 'tile-action-1-then-colony@3,0'])  # slot 3 opens the pairs
        # Part off: nothing is inserted anywhere.
        tp._guide['plan_menu'] = False
        self.assertEqual(p.goals_for(snapshot), [tile, other])
        self.assertEqual(p.interleave_families(roots, lambda g: g.first), roots)
        self.assertEqual([g.name for g in p.scoring_pairs(snapshot, [], [tile])], ['tile-action-1-then-colony@3,0'])

    def _menu_task_fixture(self, with_fed):
        """plan_menu installed over fake proposals; returns (snapshot, scores, memory, goals) where `plan` is the track
        plan (menu slot 3 with a federation goal, slot 2 without one) and the memory remembers it (lab 103, E90)."""
        import four_factions.preparation as p
        from dataclasses import asdict
        from four_factions.preparation import Goal
        for name in ('goals_for', 'interleave_families', 'scoring_pairs', 'search'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(setattr, p.Policies, 'rank', p.Policies.rank)
        state = self.track_plan_state()
        state['round_tiles'] = [{'condition': 'BuildMineOnGaia', 'vp_per_unit': 3}]*6
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        state['players'][0]['resources'].update(ore=12, qic=1, knowledge=8)
        state['phase'] = {'ActionPhase': {}}
        snapshot = {'player': 0, 'state': state, 'decision_id': 'd', 'steps': 0,
                    'candidates': [{'action': {'type': t}} for t in ('Pass', 'Build', 'Research', 'Power')]}
        scores = [(4.0, ''), (3.0, ''), (2.0, ''), (1.0, '')]
        tile, other = Goal('colony@3,0', 'colony', '3,0'), Goal('Science@0,0', 'upgrade', '0,0', 'Science')
        fed = Goal('federation-7', 'root', first=3) if with_fed else None
        plan = Goal('track-plan-Navigation-2>colony@2,0', 'ordered',
                    steps=(Goal('Navigation-2', 'research', target='Navigation', level=2), Goal('colony@2,0', 'colony', '2,0')))
        p.goals_for = lambda snapshot, **kwargs: [tile, other]
        p.scoring_pairs = lambda snapshot, scores, goals: [Goal(f'tile-action-1-then-{g.name}', g.family, first=1)
                                                           for g in goals if g.family == 'colony']
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        tp.install_task_dedup()  # as the ships factory does before plan_menu (two dedup layers, lab 104a)
        tp.install_plan_menu()
        memory = {'_plans': {'0': asdict(plan)}}
        return snapshot, scores, memory, (tile, other, fed, plan)

    def _assert_plan_once_and_next_candidate_kept(self, with_fed):
        import four_factions.preparation as p
        import parallel_search
        snapshot, scores, memory, (tile, other, fed, plan) = self._menu_task_fixture(with_fed)
        policies = mock.Mock(memory=memory, delta_factions=())
        with mock.patch.object(tp, 'track_plan_goals', return_value=[plan]), \
                mock.patch.object(tp, 'fed_compare_goal', return_value=fed), \
                mock.patch.object(tp, 'token_compare_goal', return_value=None), \
                mock.patch.object(p, 'viable', return_value=True), mock.patch.object(p, 'achieved', return_value=False):
            tasks, _ = parallel_search._planned_tasks(None, snapshot, memory, scores, policies, {})
            names = [g.name for g in tasks]
            self.assertEqual(names.count(plan.name), 1)
            self.assertEqual(len(names), len(set(names)))
            # cap60 compares four distinct plans: control, the remembered plan, and the next roots / pairs entries in
            # place of the dropped copy (the copy is removed from its own list, so that list's next entry moves up).
            self.assertEqual(names[0], 'current-choice')
            self.assertEqual(names[1], plan.name)
            self.assertIn('federation-7' if with_fed else 'root-1', names[:4])
            self.assertIn('tile-action-1-then-colony@3,0', names[:4])
            self.assertIn('colony@3,0', names)
            # The sequential search rolls out the same list in the same order.
            rolled = []
            def rollout(env, snap, first, goal, *args, **kwargs):
                rolled.append(goal.name)
                return {'complete': True, 'value': 1.0, 'actions': [], 'decisions': 1}
            with mock.patch.object(p, 'rollout', rollout), mock.patch.object(p, 'select_goal', lambda *a, **k: 1), \
                    mock.patch.object(p.Policies, 'rank', lambda self, env, snap: scores):
                result = p.search(None, snapshot, json.loads(json.dumps(memory)), lambda r: None,
                                  soft_deadline=time.monotonic()+1e6, hard_deadline=time.monotonic()+1e6)
            self.assertEqual(rolled, names)
            self.assertEqual(result['planned_comparisons'], len(names))
            self.assertEqual(len({json.dumps(r['goal_spec'], sort_keys=True) for r in result['plans']}), len(names))

    def test_a_remembered_plan_that_is_menu_slot_3_is_compared_once_and_pushes_nothing_out(self):
        self._assert_plan_once_and_next_candidate_kept(with_fed=True)

    def test_a_remembered_plan_that_is_menu_slot_2_is_compared_once_and_pushes_nothing_out(self):
        self._assert_plan_once_and_next_candidate_kept(with_fed=False)

    def test_plan_menu_drops_a_multi_step_plan_the_next_income_cannot_pay(self):
        """E86 (ㄱ): a track / ability plan whose pending steps cost more than held + next income is not generated;
        one the next income pays stays (known-bad 8: the institute plan is not forced into the same round)."""
        from four_factions.preparation import Goal
        state = self.track_plan_state()
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        state['players'][0]['resources']['knowledge'] = 8
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        research = Goal('Navigation-2', 'research', target='Navigation', level=2)
        plan = Goal('track-plan-Navigation-2>colony@3,0', 'ordered', steps=(research, Goal('colony@3,0', 'colony', '3,0')))
        # 8 knowledge (0→2) + a Gaia mine three hexes away at range 2: 1 ore, 2 credits, 1 range QIC + 1 Gaia QIC.
        self.assertEqual(tp._plan_cost(snapshot, plan), {'knowledge': 8, 'ore': 1, 'credits': 2, 'qic': 2})
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        with mock.patch.object(tp._value, 'production', return_value=[0]*7):        # held only: 0 QIC
            self.assertFalse(tp.plan_affordable(snapshot, plan))
            self.assertTrue(tp.plan_affordable(snapshot, research))                 # a single step is never dropped
            self.assertTrue(tp.plan_affordable(snapshot, Goal('federation-7', 'root', first=7)))
            ability = Goal('Terrans-PI@0,0-x', 'ordered', steps=(Goal('TradingStation@0,0', 'upgrade', '0,0', 'TradingStation'),
                                                                 Goal('Build@3,0', 'faction-action', '3,0', 'Build')))
            self.assertEqual(tp._plan_cost(snapshot, ability), {'ore': 3, 'credits': 8, 'qic': 2})
            self.assertFalse(tp.plan_affordable(snapshot, ability))
            with mock.patch.object(tp, 'track_plan_goals', return_value=[plan]), \
                    mock.patch.object(tp, 'fed_compare_goal', return_value=None), \
                    mock.patch.object(tp, 'token_compare_goal', return_value=None):
                self.assertNotIn(plan.name, [g.name for g in tp.plan_menu_goals(snapshot, [ability])])
                self.assertNotIn(ability.name, [g.name for g in tp.plan_menu_goals(snapshot, [ability])])
        with mock.patch.object(tp._value, 'production', return_value=[0, 0, 0, 2, 0, 0, 0]):   # next income: 2 QIC
            self.assertTrue(tp.plan_affordable(snapshot, plan))
            self.assertTrue(tp.plan_affordable(snapshot, ability))
            with mock.patch.object(tp, 'track_plan_goals', return_value=[plan]), \
                    mock.patch.object(tp, 'fed_compare_goal', return_value=None), \
                    mock.patch.object(tp, 'token_compare_goal', return_value=None):
                self.assertEqual([g.name for g in tp.plan_menu_goals(snapshot, [ability])], [plan.name, ability.name])
        # An achieved first step costs nothing more: the remaining colony alone, paid by the QIC held.
        state['players'][0]['research_tracks']['navigation'] = 2
        state['players'][0]['resources']['qic'] = 2
        with mock.patch.object(tp._value, 'production', return_value=[0]*7):
            self.assertEqual(tp._plan_cost(snapshot, plan), {'ore': 1, 'credits': 2, 'qic': 2})   # range 2: 1 + Gaia 1
            self.assertTrue(tp.plan_affordable(snapshot, plan))                     # one pending step: not covered

    def test_plan_cost_counts_steps_in_order(self):
        """Debate on E88: research effects reach the later mines, research costs 4 knowledge per level, AI grants QIC."""
        from four_factions.preparation import Goal
        state = self.track_plan_state()
        state['players'][0]['resources'].update(ore=12, credits=10, knowledge=8, qic=0)
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        nav = Goal('Navigation-2', 'research', target='Navigation', level=2)
        mine = Goal('colony@2,0', 'colony', '2,0')
        plan = Goal('track-plan-Navigation-2>colony@2,0', 'ordered', steps=(nav, mine))
        # (a) The Desert hex is two away: range 1 needs 1 QIC, range 2 (after Navigation 2) none.
        self.assertEqual(tp._mine_cost(state, state['players'][0], '2,0')['qic'], 1)
        cost = tp._plan_cost(snapshot, plan)
        self.assertEqual((cost['knowledge'], cost['qic']), (8, 0))
        with mock.patch.object(tp._value, 'production', return_value=[0]*7):
            self.assertTrue(tp.plan_affordable(snapshot, plan))                     # held 0 QIC suffices only in order
        # (b) 0→2 on one step is 8 knowledge; two steps on one track are not counted twice.
        self.assertEqual(tp._plan_cost(snapshot, nav), {'knowledge': 8})
        two = Goal('two', 'ordered', steps=(Goal('Navigation-1', 'research', target='Navigation', level=1), nav))
        self.assertEqual(tp._plan_cost(snapshot, two), {'knowledge': 8})
        state['players'][0]['research_tracks']['navigation'] = 1
        self.assertEqual(tp._plan_cost(snapshot, nav), {'knowledge': 4})
        state['players'][0]['research_tracks']['navigation'] = 0
        # The AI track's QIC (1 + 1 for levels 1–2) is credited against the later QIC costs.
        ai = Goal('ArtificialIntelligence-2', 'research', target='ArtificialIntelligence', level=2)
        self.assertEqual(tp._plan_cost(snapshot, Goal('ai', 'ordered', steps=(ai, mine))),
                         {'knowledge': 8, 'qic': 1-2, 'ore': cost['ore'], 'credits': cost['credits']})

    def test_plan_menu_keeps_the_research_of_a_dropped_plan(self):
        """Debate on E88: the bare research goal returns to the pool when its only covering plan is unaffordable."""
        from four_factions.preparation import Goal
        state = self.track_plan_state()
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        state['players'][0]['resources']['knowledge'] = 8
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        research = Goal('Navigation-2', 'research', target='Navigation', level=2)
        plan = Goal('track-plan-Navigation-2>colony@3,0', 'ordered', steps=(research, Goal('colony@3,0', 'colony', '3,0')))
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        with mock.patch.object(tp._value, 'production', return_value=[0]*7), \
                mock.patch.object(tp, 'track_plan_goals', return_value=[plan]), \
                mock.patch.object(tp, 'fed_compare_goal', return_value=None), \
                mock.patch.object(tp, 'token_compare_goal', return_value=None):
            self.assertFalse(tp.plan_affordable(snapshot, plan))
            names = [g.name for g in tp.plan_menu_goals(snapshot, [])]               # the wrapper already removed it
            self.assertEqual(names, ['Navigation-2'])
            self.assertEqual([g.name for g in tp.plan_menu_goals(snapshot, [research])], ['Navigation-2'])   # no duplicate

    def test_plan_menu_forgets_a_remembered_plan_the_budget_cannot_pay(self):
        """E86 (ㄱ): the remembered plan is dropped from the memory search gets when its steps are unaffordable."""
        import four_factions.preparation as p
        from dataclasses import asdict
        from four_factions.preparation import Goal
        for name in ('goals_for', 'interleave_families', 'scoring_pairs', 'search'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        self.addCleanup(setattr, p.Policies, 'rank', p.Policies.rank)
        state = self.track_plan_state()
        state['board']['hexes']['3,0'] = {**state['board']['hexes']['3,0'],
                                          'planet': {'planet_type': 'Gaia', 'owner': None, 'is_gaia_formed': False}}
        state['players'][0]['resources']['knowledge'] = 8
        snapshot = {'player': 0, 'state': state, 'candidates': []}
        plan = Goal('track-plan-Navigation-2>colony@3,0', 'ordered', steps=(
            Goal('Navigation-2', 'research', target='Navigation', level=2), Goal('colony@3,0', 'colony', '3,0')))
        memory = {'_plans': {'0': asdict(plan), '1': {'name': 'other'}}, 'x': 1}
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        with mock.patch.object(tp._value, 'production', return_value=[0]*7):
            kept, forgot = tp.forget_unaffordable_plan(snapshot, memory)
            self.assertEqual((kept['_plans'], kept['x'], forgot), ({'1': {'name': 'other'}}, 1, plan.name))
            self.assertIn('0', memory['_plans'])                                     # the caller's memory is untouched
            self.assertEqual(tp.forget_unaffordable_plan(snapshot, {}), ({}, None))
            seen = []
            p.search = lambda env, snapshot, memory, publish, **kw: seen.append(memory) or {'plans': [], 'index': 0}
            tp.install_plan_menu()
            result = p.search(None, snapshot, memory, lambda r: None)
            self.assertEqual((result['menu_forgot'], list(seen[0]['_plans'])), (plan.name, ['1']))
        with mock.patch.object(tp._value, 'production', return_value=[0, 0, 0, 2, 0, 0, 0]):
            self.assertEqual(tp.forget_unaffordable_plan(snapshot, memory), (memory, None))
            result = p.search(None, snapshot, memory, lambda r: None)
            self.assertNotIn('menu_forgot', result)
            self.assertIs(seen[1], memory)

    def test_menu_track_steps_absorb_science_when_and_research_when_land(self):
        """E86 (ㄴ): under plan_menu the track plans' first entry follows science_when (Nevlas, Ivits) and, with no
        faction round target pending, research_when_land (no land in reach → Navigation; safe land → Economy)."""
        state = self.track_plan_state()
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('navigation', 2))         # part off: the guide order (T2)
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        self.assertEqual(tp._land_counts(state, state['players'][0]), (1, 0))      # the transdim 0,1 in reach, safe
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('economy', 2))             # safe land: Economy to the sweet spot
        state['players'][0]['research_tracks']['economy'] = 2
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('navigation', 2))         # at the sweet spot: guide order
        state['players'][0]['research_tracks']['economy'] = 0
        state['board']['hexes']['0,1']['planet'] = None
        self.assertEqual(tp._land_counts(state, state['players'][0]), (0, 0))
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('navigation', 2))         # no land: range first
        state['players'][0]['research_tracks']['navigation'] = 5
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('terraforming', 1))       # Navigation full: Terraforming
        state['round'] = 4                                                           # LAND_ROUNDS are 1-3
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('science', 2))
        state['round'] = 2
        state['players'][0]['faction'] = 'Nevlas'
        state['players'][0]['research_tracks']['navigation'] = 0
        tp._guide['resolved_parts'] = True                                           # science_when is a resolved part
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('economy', 2))             # no reason for Science: Economy 2
        state['round_tiles'] = [{'condition': 'BuildMine'}]*4 + [{'condition': 'ResearchAdvance'}]*2
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('science', 3))             # round 5 tile pays research: Science 3

    def test_menu_track_steps_put_geodens_terraforming_and_navigation_first_from_round_2(self):
        """E97: under plan_menu Geodens' track plans lead with Terraforming 3, then Navigation 2, from round 2."""
        state = self.track_plan_state()
        state['players'][0]['faction'] = 'Geodens'
        state['round'] = 2
        tp._guide['plan_menu'] = True                                                # restored by setUp's cleanup
        self.assertEqual(tp._plan_tracks(state, 0)[:2], [('terraforming', 3), ('navigation', 2)])
        state['players'][0]['research_tracks']['terraforming'] = 3
        self.assertEqual(tp._plan_tracks(state, 0)[0], ('navigation', 2))
        state['round'] = 1
        state['players'][0]['research_tracks']['terraforming'] = 0
        self.assertNotEqual(tp._plan_tracks(state, 0)[0], ('terraforming', 3))   # round 1: Economy/Science start

    def test_menu_tie_goes_to_the_proposed_plan_and_remembers_it(self):
        """E74: 101 pair-002 step 114 — Geodens-new-type tied current-choice at 265.89 and lost the tie."""
        spec = {'name': 'Geodens-new-type@-3,-1', 'family': 'ordered', 'first': 3, 'steps': ()}
        plans = [{'goal': 'current-choice', 'family': 'current', 'first': 3, 'complete': True, 'value': 265.89},
                 {'goal': 'root-7', 'family': 'root', 'first': 7, 'complete': True, 'value': 265.89},
                 {'goal': 'federation-2', 'family': 'root', 'first': 2, 'complete': True, 'value': 230.42},
                 {'goal': 'Geodens-new-type@-3,-1', 'family': 'ordered', 'first': 3, 'complete': True,
                  'value': 265.89, 'goal_spec': spec}]
        memory = {}
        result = {'index': 3, 'selected': 'current-choice', 'plans': plans, 'memory': memory}
        tp.menu_tie_break({'player': 2}, result)
        self.assertEqual((result['index'], result['selected']), (3, 'menu-tie Geodens-new-type@-3,-1'))
        self.assertEqual(result['menu_tie'], {'replaced': 'current-choice', 'replaced_index': 3})
        self.assertEqual(memory['_plans']['2'], {**spec, 'first': None})
        tp.menu_tie_break({'player': 2}, result)                                     # idempotent
        self.assertEqual(result['selected'], 'menu-tie Geodens-new-type@-3,-1')
        # A plan that wins outright (value_max already played it) or loses is left alone.
        for value, selected in ((270.0, 'value-max Geodens-new-type@-3,-1'), (260.0, 'current-choice')):
            plans[3]['value'] = value
            result = {'index': 3, 'selected': selected, 'plans': plans, 'memory': {}}
            tp.menu_tie_break({'player': 2}, result)
            self.assertEqual(result['selected'], selected)
            self.assertNotIn('menu_tie', result)

    def test_menu_tie_goes_to_a_federation_or_flip_proposal_without_remembering_it(self):
        """review-code-d60b9b0: federation-N / flip-N share family 'root' with the ranking's root-N moves but are
        menu proposals; a tie with current-choice goes to them, and a root-N tie never counts as a proposal."""
        for name in ('federation-2', 'flip-2'):
            plans = [{'goal': 'current-choice', 'family': 'current', 'first': 3, 'complete': True, 'value': 265.89},
                     {'goal': name, 'family': 'root', 'first': 2, 'complete': True, 'value': 265.89,
                      'goal_spec': {'name': name, 'family': 'root', 'first': 2, 'steps': ()}}]
            memory = {}
            result = {'index': 3, 'selected': 'current-choice', 'plans': plans, 'memory': memory}
            tp.menu_tie_break({'player': 2}, result)
            self.assertEqual((result['index'], result['selected']), (2, f'menu-tie {name}'))
            self.assertEqual(result['menu_tie'], {'replaced': 'current-choice', 'replaced_index': 3})
            self.assertEqual(memory, {})                                                  # single move, not remembered
        plans = [{'goal': 'current-choice', 'family': 'current', 'first': 3, 'complete': True, 'value': 265.89},
                 {'goal': 'root-7', 'family': 'root', 'first': 7, 'complete': True, 'value': 265.89}]
        result = {'index': 3, 'selected': 'current-choice', 'plans': plans, 'memory': {}}
        tp.menu_tie_break({'player': 2}, result)
        self.assertEqual((result['index'], result['selected']), (3, 'current-choice'))
        self.assertNotIn('menu_tie', result)

    def test_menu_tie_record_follows_the_final_selection(self):
        """A stale record is dropped when the current selection is not a tie; a later replacement overwrites."""
        plain = [{'goal': 'current-choice', 'family': 'current', 'first': 3, 'complete': True, 'value': 10.0}]
        result = {'index': 3, 'selected': 'local-baseline', 'plans': plain, 'memory': {},
                  'menu_tie': {'replaced': 'current-choice', 'replaced_index': 3}}
        tp.menu_tie_break({'player': 2}, result)
        self.assertNotIn('menu_tie', result)
        spec = {'name': 'Geodens-new-type@-3,-1', 'family': 'ordered', 'first': 9, 'steps': ()}
        result = {'memory': {}}
        for normal in (3, 5):                                                          # publish_current() reset
            plans = [{'goal': 'current-choice', 'family': 'current', 'first': normal, 'complete': True, 'value': 10.0},
                     {'goal': 'Geodens-new-type@-3,-1', 'family': 'ordered', 'first': 9, 'complete': True,
                      'value': 10.0, 'goal_spec': spec}]
            result.update(index=normal, selected='current-choice', plans=plans)
            tp.menu_tie_break({'player': 2}, result)
            self.assertEqual(result['selected'], 'menu-tie Geodens-new-type@-3,-1')
        self.assertEqual(result['menu_tie'], {'replaced': 'current-choice', 'replaced_index': 5})
        tp.menu_tie_break({'player': 2}, result)                                       # final call keeps it
        self.assertEqual(result['menu_tie']['replaced_index'], 5)

    def test_mine_cost_lost_fleet_terraforming_steps(self):
        # Lost Fleet p.7: Darkanians 1, SpaceGiants 2, Tinkeroids/Moweyds 3 on expensive colours else 1 (108 crash: x not in tuple).
        from economy.teacher import RING, ORE_PER_STEP
        ore = ORE_PER_STEP[0]
        def player(faction, **extra):
            return {'faction': faction, 'player_id': 0, 'research_tracks': {'terraforming': 0}, 'structures': [], **extra}
        def steps(state, p, kind):
            state['board']['hexes']['1,1']['planet']['planet_type'] = kind
            with mock.patch('economy.teacher.path_distance', return_value=0), mock.patch('four_factions.value.navigation', return_value=1):
                return (tp._mine_cost(state, p, '1,1')['ore'] - tp.MINE_COST['ore']) // ore
        state = {'board': {'hexes': {'1,1': {'planet': {'planet_type': RING[0]}}}}, 'players': []}
        expensive = RING[2]
        moweyds = player('Moweyds', expensive_terraforming_planet_types=[expensive])
        state['players'] = [moweyds]
        self.assertEqual(steps(state, moweyds, expensive), 3)
        self.assertEqual(steps(state, moweyds, RING[4]), 1)
        tinkeroids = player('Tinkeroids', expensive_terraforming_planet_types=[expensive])
        self.assertEqual((steps(state, tinkeroids, expensive), steps(state, tinkeroids, RING[4])), (3, 1))
        self.assertEqual(steps(state, player('SpaceGiants'), RING[3]), 2)
        self.assertEqual(steps(state, player('Darkanians'), RING[3]), 1)
        # No engine field: the colours another seat calls home are the expensive ones.
        bare = player('Moweyds')
        state['players'] = [bare, player('Xenos')]
        xenos_home = tp._home_type(state['players'][1])
        self.assertEqual(steps(state, bare, xenos_home), 3)
        self.assertEqual(steps(state, bare, next(k for k in RING if k != xenos_home)), 1)
        # A base faction keeps the ring distance.
        xenos = state['players'][1]
        self.assertEqual(steps(state, xenos, xenos_home), 0)
        far = RING[(RING.index(xenos_home)+4) % 7]
        self.assertEqual(steps(state, xenos, far), 3)
        # ProtoPlanet is always 3 steps of ore; an Asteroid costs no ore.
        for p in (xenos, moweyds, player('Darkanians')):
            self.assertEqual(steps(state, p, 'ProtoPlanet'), 3, p['faction'])
            state['board']['hexes']['1,1']['planet']['planet_type'] = 'Asteroid'
            with mock.patch('economy.teacher.path_distance', return_value=0), mock.patch('four_factions.value.navigation', return_value=1):
                self.assertEqual(tp._mine_cost(state, p, '1,1'), {'qic': 0})

    def test_install_track_plans_puts_plans_first_and_drops_the_bare_research_goal(self):
        import four_factions.preparation as p
        from four_factions.preparation import Goal
        for name in ('goals_for', 'interleave_families'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        bare = Goal('Navigation-2', 'research', target='Navigation', level=2)
        p.goals_for = lambda snapshot, **kwargs: [bare, 'other-goal']
        plan = Goal('track-plan-Navigation-2>colony@2,0', 'ordered', steps=(bare, Goal('colony@2,0', 'colony', '2,0')))
        plans = [plan, Goal('track-plan-Science-2', 'ordered', steps=(Goal('Science-2', 'research', target='Science', level=2),)),
                 Goal('track-plan-Economy-2', 'ordered', steps=(Goal('Economy-2', 'research', target='Economy', level=2),))]
        with mock.patch.object(tp, 'track_plan_goals', return_value=[]):
            tp.install_track_plans()
            tp.install_track_plans()                                                  # installs once
            self.assertEqual(p.goals_for({}), [bare, 'other-goal'])                   # no plans: unchanged
        with mock.patch.object(tp, 'track_plan_goals', return_value=plans):
            self.assertEqual(p.goals_for({}), [*plans, 'other-goal'])                 # the covered bare goal dropped
        second = Goal('track-plan-Navigation-2>colony@3,0', 'ordered', steps=(bare, Goal('colony@3,0', 'colony', '3,0')))
        order = p.interleave_families([Goal('a', 'colony'), plans[0], second, *plans[1:], Goal('b', 'colony')],
                                      lambda g: g.family)
        # TRACK_PLANS_FIRST ahead, one plan per track: the second Navigation colony waits with the rest.
        self.assertEqual([g.name for g in order[:2]], [plans[0].name, plans[1].name])
        self.assertEqual({g.name for g in order[2:]}, {'a', 'b', second.name, plans[2].name})
        self.assertFalse(getattr(p.rollout, '_track_plans', False))                  # the horizon is untouched


class ColonyOptionsStepTests(unittest.TestCase):
    def test_each_extra_mine_is_priced_with_its_own_income_step(self):
        """E117 codex check 1: with mj01 the k-th mine taken by colony_options gets the income step from k-1 extra mines."""
        import guide_value as gv
        env = Environment(SEED, 2000)
        snapshot = json.loads(env.snapshot_json())
        while snapshot['state']['round'] < 1 or 'ActionPhase' not in str(snapshot['state']['phase']):
            env.step(snapshot['decision_id'], 0)
            snapshot = json.loads(env.snapshot_json())
        state = snapshot['state']
        player = dict(state['players'][snapshot['player']])
        player['resources'] = {**player['resources'], 'ore': 20, 'credits': 20, 'qic': 5, 'knowledge': 10}
        options = [({'ore': 1}, 0, 0)]*3
        v = tp._value
        def step(k):
            mines = [*player['structures'], *[{'kind': 'Mine', 'hex': None}]*k]
            a = v.production(state, {**player, 'structures': mines}, include_booster=False)
            b = v.production(state, {**player, 'structures': [*mines, {'kind': 'Mine', 'hex': None}]}, include_booster=False)
            return gv.planet_value(state) + gv.incomes_value(dict(state, round=state['round']+1), [y-x for x, y in zip(a, b)])
        charge = gv.to_vp(state, -gv.CHARGE['ore'])
        with mock.patch.object(tp, '_colony_costs', return_value=options):
            with mock.patch.object(tp, '_part', return_value=False):
                uniform = tp.colony_options(state, player)
            with mock.patch.object(tp, '_part', return_value=True):
                stepwise = tp.colony_options(state, player)
        self.assertAlmostEqual(uniform, 3*(step(0)+charge))
        running = [sum(step(j)+charge for j in range(k+1)) for k in range(3)]
        self.assertAlmostEqual(stepwise, max(0, *running))
        self.assertNotEqual([round(step(k), 6) for k in range(3)], [round(step(0), 6)]*3)   # the steps really differ

    def test_a_mine_losing_alone_still_counts_when_the_next_step_pays(self):
        """Codex debate 1/1: the first extra mine adds nothing, the second adds 3 ore — together they pay."""
        import guide_value as gv
        base = 2
        player = {'faction': 'Terrans', 'passed': False, 'structures': [{'kind': 'Mine', 'hex': 'x'}]*base,
                  'resources': {'ore': 9, 'credits': 9, 'qic': 0, 'knowledge': 0}}
        ore = {0: 0, 1: 0, 2: 3}
        def production(state, p, include_booster=False):
            return [ore.get(len(p['structures'])-base, 3), 0, 0, 0, 0, 0, 0]
        state = {'round': 1}
        with mock.patch.object(tp._value, 'production', side_effect=production), \
                mock.patch.object(tp._value, 'HOME', {'Terrans': 'Terra'}), \
                mock.patch.object(gv, 'planet_value', return_value=0.0), \
                mock.patch.object(tp, '_colony_costs', return_value=[({'ore': 1}, 0, 0)]*2), \
                mock.patch.object(tp, '_part', return_value=True):
            charge = gv.to_vp(state, -gv.CHARGE['ore'])
            three = gv.incomes_value(dict(state, round=2), [3, 0, 0, 0, 0, 0, 0])
            self.assertLess(charge, 0)
            self.assertGreater(three + 2*charge, 0)
            self.assertAlmostEqual(tp.colony_options(state, player), three + 2*charge)


class PlaceRulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = Environment('quartet-a-77579', 2000)
        cls.snapshots = []
        snapshot = json.loads(env.snapshot_json())
        while any(c['action']['type'] == 'PlaceStartingStructure' for c in snapshot['candidates']):
            cls.snapshots.append(snapshot)
            env.step(snapshot['decision_id'], 0)
            snapshot = json.loads(env.snapshot_json())

    def test_pick_is_the_largest_key_and_off_gives_none(self):
        self.assertGreaterEqual(len(self.snapshots), 4)
        for snapshot in self.snapshots:
            places = {i: c['action']['coord'] for i, c in enumerate(snapshot['candidates'])
                      if c['action']['type'] == 'PlaceStartingStructure'}
            with mock.patch.dict(tp._guide, {'mj01': True, 'place_rules': True}):
                pick = tp.place_rules_pick(snapshot)
                keys = {i: tp.place_rules_key(snapshot['state'], snapshot['player'], c) for i, c in places.items()}
            self.assertIn(pick, places)
            self.assertEqual(keys[pick], max(keys.values()))
            self.assertEqual(len(keys[pick]), 7)
            with mock.patch.dict(tp._guide, {'place_rules': False}):
                self.assertIsNone(tp.place_rules_pick(snapshot))

    def test_itars_council_transdim_is_yes_no(self):
        state = {'players': [{'faction': 'Itars'}]}
        for within_two, bonus in ((1, 0), (2, 1), (3, 1)):
            def fake(_state, _coord, kinds, reach, n=within_two):
                if kinds == {'Transdim'} and reach == 2:
                    return n
                return 0
            with mock.patch.object(tp, '_planets_near', side_effect=fake):
                self.assertEqual(tp.place_pref(state, 0, (0, 0), 'White'), bonus)

    def test_switch_is_registered(self):
        self.assertIn('place_rules', tp.SWITCHES)

    @staticmethod
    def room_state(faction, kinds):
        planet = lambda kind: {'planet': {'planet_type': kind, 'owner': None}, 'structures': []}
        hexes = {'0,0': {'planet': None, 'structures': []}}
        for i, kind in enumerate(kinds):
            hexes[f'{i+1},0'] = planet(kind)
        return {'board': {'hexes': hexes}, 'players': [{'faction': faction, 'structures': [], 'resources': {}}]}

    def test_expansion_room_counts_lost_fleet_cheap_planets_by_terraform_steps(self):
        from economy.teacher import RING
        kinds = [*RING, 'Gaia', 'Transdim']
        for faction in ('Darkanians', 'SpaceGiants'):
            state = self.room_state(faction, kinds)
            with mock.patch.object(tp, '_reach', return_value=9):
                self.assertEqual(tp.expansion_room(state, 0, '0,0'), 7, faction)    # Gaia and Transdim are off the ring

    def test_expansion_room_base_faction_matches_cheap_planet_count(self):
        from faction_teachers.profiles import profiles
        from economy.teacher import RING
        state = self.room_state('Geodens', list(RING))
        home = profiles()['Geodens'].home
        expected = sum(1 for kind in RING if tp._cheap_planet(home, kind))
        with mock.patch.object(tp, '_reach', return_value=9):
            self.assertEqual(tp.expansion_room(state, 0, '0,0'), expected)

    @staticmethod
    def chain_state(coords, faction='Darkanians'):
        planet = {'planet': {'planet_type': 'Ice', 'owner': None}, 'structures': []}
        hexes = {'0,0': {'planet': None, 'structures': []}}
        for c in coords:
            hexes[c] = copy.deepcopy(planet)
        return {'board': {'hexes': hexes}, 'players': [{'faction': faction, 'structures': [], 'resources': {}}]}

    def test_fed_room_chain_with_two_hex_hops_passes_distance_three(self):
        state = self.chain_state(['0,2', '0,4', '0,6'])
        with mock.patch.object(tp, '_reach', return_value=2):
            self.assertEqual(tp.fed_room(state, 0, '0,0'), 3)       # 0,4 and 0,6 are beyond 3 of the start
            self.assertEqual(tp.expansion_room(state, 0, '0,0'), 1)  # only 0,2 is in reach of the start

    def test_fed_room_stops_at_four_satellites(self):
        state = self.chain_state(['0,2', '0,4', '0,6', '0,8', '0,10'])
        with mock.patch.object(tp, '_reach', return_value=2):
            self.assertEqual(tp.fed_room(state, 0, '0,0'), 4)       # the fifth hop would be the fifth satellite

    def test_fed_room_qic_and_booster_jump_once(self):
        state = self.chain_state(['0,4'])
        with mock.patch.object(tp, '_reach', return_value=1):
            self.assertEqual(tp.fed_room(state, 0, '0,0'), 0)       # distance 4 > 1 + 2, no booster
            state['boosters'] = [tp.RANGE_BOOSTER]
            self.assertEqual(tp.fed_room(state, 0, '0,0'), 1)       # booster reach 1 + 3
            state['boosters'] = []
            state['players'][0]['resources'] = {'qic': 1}
            self.assertEqual(tp.fed_room(state, 0, '0,0'), 0)       # QIC reach 1 + 2 < 4
            state = self.chain_state(['0,3', '0,6'])
            state['players'][0]['resources'] = {'qic': 1}
            self.assertEqual(tp.fed_room(state, 0, '0,0'), 1)       # a second QIC jump 0,3 -> 0,6 is not allowed
            state['boosters'] = [tp.RANGE_BOOSTER]
            self.assertEqual(tp.fed_room(state, 0, '0,0'), 2)       # QIC then booster

    def test_fed_room_no_profile_is_zero(self):
        state = self.chain_state(['0,1'], faction='Nobody')
        self.assertEqual(tp.fed_room(state, 0, '0,0'), 0)

    def test_fed_room_step_zero_once_one_is_near_and_booster_never_lowers(self):
        snapshot = self.snapshots[0]
        state, actor = copy.deepcopy(snapshot['state']), snapshot['player']
        coord = next(c['action']['coord'] for c in snapshot['candidates'] if c['action']['type'] == 'PlaceStartingStructure')
        before = tp.fed_room(state, actor, coord)
        state['boosters'] = [*(state.get('boosters') or []), tp.RANGE_BOOSTER]
        self.assertGreaterEqual(tp.fed_room(state, actor, coord), before)
        with mock.patch.object(tp, 'fed_room', return_value=tp.FED_ROOM_MIN):
            key = tp.place_rules_key(state, actor, coord)
            self.assertEqual(len(key), 7)
            self.assertIn(key[1], (0, 1))
            with mock.patch.object(tp, 'fed_room', return_value=tp.FED_ROOM_MIN - 1):
                self.assertEqual(tp.place_rules_key(state, actor, coord)[1], 0)

    def test_required_is_one_per_faction_table(self):
        snapshot = self.snapshots[0]
        actor = snapshot['player']
        coord = next(c['action']['coord'] for c in snapshot['candidates'] if c['action']['type'] == 'PlaceStartingStructure')
        self.assertEqual(tp.PLACE_REQUIRED, frozenset({'Firaks', 'Bescods', 'HadschHallas', 'Itars'}))
        for faction, home in (('Lantids', 'Blue'), ('Ambas', 'Brown'), ('Gleens', 'Yellow')):
            state = copy.deepcopy(snapshot['state'])
            state['players'][actor]['faction'] = faction
            self.assertEqual(tp.place_required(state, actor, coord, home), 1)
        for faction, home in (('HadschHallas', 'Red'), ('Itars', 'White'), ('Firaks', 'Gray')):
            state = copy.deepcopy(snapshot['state'])
            state['players'][actor]['faction'] = faction
            self.assertIn(tp.place_required(state, actor, coord, home), (0, 1))

    def test_room_ok_needs_one_reachable_planet(self):
        from unittest import mock
        snapshot = self.snapshots[0]
        state, actor = copy.deepcopy(snapshot['state']), snapshot['player']
        places = [c['action']['coord'] for c in snapshot['candidates'] if c['action']['type'] == 'PlaceStartingStructure']
        coord = places[0]
        with mock.patch.object(tp, 'expansion_room', return_value=1):
            self.assertEqual(tp.place_rules_key(state, actor, coord)[2], 1)
        with mock.patch.object(tp, 'expansion_room', return_value=0):
            self.assertEqual(tp.place_rules_key(state, actor, coord)[2], 0)

    def test_ship_score_adds_to_expansion_room(self):
        from strategy_teacher import distance
        snapshot = self.snapshots[0]
        state, actor = copy.deepcopy(snapshot['state']), snapshot['player']
        places = [c['action']['coord'] for c in snapshot['candidates'] if c['action']['type'] == 'PlaceStartingStructure']
        coord = places[0]
        state['board']['spaceship_tiles'] = {}
        key = tp.place_rules_key(state, actor, coord)
        self.assertEqual(key[6], (0, 0, 0))
        self.assertEqual(key[5], tp.expansion_room(state, actor, coord))
        self.assertIn(key[0], (0, 1))
        self.assertEqual(key[2], int(tp.expansion_room(state, actor, coord) >= tp.PLACE_ROOM_MIN))
        order = tp._ship_fit(state, state['players'][actor])
        self.assertTrue(order)
        base = tp._base_reach(state['players'][actor])
        at = next(c for c in state['board']['hexes'] if distance(coord, c) <= base)
        state['board']['spaceship_tiles'] = {order[0]: at}
        score = tp.place_ship_score(state, actor, coord)
        self.assertEqual(score[0], 2)
        self.assertEqual(tp.place_rules_key(state, actor, coord)[5], tp.expansion_room(state, actor, coord) + 2)

    def test_place_rules_split_names_the_deciding_step(self):
        self.assertEqual(tp.place_rules_split({0: (1, 1, 1, 1, 2, 3, (0, 0, 0)), 1: (1, 1, 1, 1, 1, 9, (0, 0, 0))}, 0), 'pref')
        k = (1, 1, 1, 1, 1, 3, (0, 0, 0))
        self.assertEqual(tp.place_rules_split({0: k, 1: k}, 0), 'index')
        self.assertIsNone(tp.place_rules_split({0: k}, 0))
        self.assertEqual(tp.place_rules_split({0: (0, 1, 1, 1, 1, 3, (0, 0, 0)), 1: (1, 0, 0, 0, 0, 0, (0, 0, 0))}, 1), 'near')
        self.assertEqual(tp.place_rules_split({0: (1, 1, 1, 1, 1, 3, (0, 0, 0)), 1: (1, 0, 1, 1, 1, 9, (0, 0, 0))}, 0), 'fed_room')


class BoosterTierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = Environment('quartet-e-113676', 2000)
        snapshot = json.loads(env.snapshot_json())
        while not any(c['action']['type'] == 'SelectStartingBooster' for c in snapshot['candidates']):
            env.step(snapshot['decision_id'], 0)
            snapshot = json.loads(env.snapshot_json())
        cls.snapshot = snapshot

    def flags(self):
        return mock.patch.dict(tp._guide, {'mj01': True, 'booster_tier': True})

    def test_the_top_open_booster_by_tier_goes_first_and_the_budget_is_one(self):
        snapshot = self.snapshot
        picks = {i: c['action']['booster_id'] for i, c in enumerate(snapshot['candidates'])
                 if c['action']['type'] == 'SelectStartingBooster'}
        scores = [(float(i), 'x') for i in range(len(snapshot['candidates']))]
        with self.flags():
            ranked = tp.booster_tier_scores(None, snapshot, scores)
            key = {i: tp.booster_tier_key(snapshot, b) for i, b in picks.items()}
            pick = tp.booster_tier_pick(snapshot)
        top = max(picks, key=lambda i: ranked[i][0])
        self.assertEqual(key[top], max(key.values()))
        self.assertEqual(pick, top)
        self.assertEqual(sorted(s[0] for s in ranked), sorted(s[0] for s in scores))   # a permutation
        self.assertIsNone(tp.booster_tier_pick(snapshot))                                # part off: no pick
        self.assertIs(tp.booster_tier_scores(None, snapshot, scores), scores)

    def test_big_building_booster_tops_with_the_round_one_big_building_tile(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        snapshot['state']['round_tiles'][0] = {'id': 6, 'condition': 'UpgradeLargeBuilding', 'vp_per_unit': 5}
        with self.flags(), mock.patch.dict(tp.FACTION_BOOSTER_PREFS, {
                snapshot['state']['players'][snapshot['player']]['faction']: {tp.CREDIT_QIC_BOOSTER: 1.5}}):
            # debate 1/1: a faction bonus on the QIC booster (Xenos 10 + 1.5) does not pass the required order
            self.assertGreater(tp.booster_tier_key(snapshot, tp.BIG_BUILDING_BOOSTER),
                               tp.booster_tier_key(snapshot, tp.CREDIT_QIC_BOOSTER))

    def test_bigbooster_value_switch(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        big = tp.BIG_BUILDING_BOOSTER
        ac = {'AC': 1, 'M': 2, 'big': 1}
        pi = {'PI': 1, 'M': 2, 'big': 1}
        none = {'M': 4, 'big': 0}
        def cand(booster):
            return {'action': {'type': 'SelectStartingBooster', 'booster_id': booster}}
        # (1) planned big building: full pass points per big building, same as the switch off
        with self.flags(), mock.patch.object(tp, '_opening_counts', return_value=ac):
            off = tp.booster_tier_value(snapshot, big)
            with mock.patch.dict(tp._guide, {'bigbooster_value': True}):
                on = tp.booster_tier_value(snapshot, big)
        self.assertAlmostEqual(off, on)
        self.assertAlmostEqual(on, tp.BOOSTER_CHARGES[4] + tp.VP_CHARGES * 4)
        two = {'PI': 1, 'AC': 1, 'M': 2, 'big': 2}
        with self.flags(), mock.patch.object(tp, '_opening_counts', return_value=two), \
                mock.patch.dict(tp._guide, {'bigbooster_value': True}):
            self.assertAlmostEqual(tp.booster_tier_value(snapshot, big), tp.BOOSTER_CHARGES[4] + tp.VP_CHARGES * 8)
        # (2) no plan, mine booster open: below the mine booster
        mine_open = dict(snapshot, candidates=[cand(big), cand(3)])
        with self.flags(), mock.patch.object(tp, '_opening_counts', return_value=none), \
                mock.patch.dict(tp._guide, {'bigbooster_value': True}):
            self.assertLess(tp.booster_tier_value(mine_open, big), tp.booster_tier_value(mine_open, 3))
            # (3) no plan, mine booster not open: plain charges + the tie-break, above a 4.0 booster without bonus
            mine_shut = dict(snapshot, candidates=[cand(big), cand(7)])
            self.assertAlmostEqual(tp.booster_tier_value(mine_shut, big), tp.BOOSTER_CHARGES[4] + tp.BIG_POWER_DENIAL)
            self.assertGreater(tp.booster_tier_value(mine_shut, big), 4.0)
        snapshot['state']['round_tiles'][0] = {'id': 6, 'condition': 'UpgradeLargeBuilding', 'vp_per_unit': 5}
        for counts, off_req, on_req in ((none, 1, 0), (pi, 1, 1), (ac, 1, 1)):
            with self.flags(), mock.patch.object(tp, '_opening_counts', return_value=counts):
                self.assertEqual(tp.booster_tier_key(snapshot, big)[0], off_req)
                with mock.patch.dict(tp._guide, {'bigbooster_value': True}):
                    self.assertEqual(tp.booster_tier_key(snapshot, big)[0], on_req)

    def test_needs_per_booster_switch(self):
        """Codex 12-14 (E710): the booster needs are read per candidate booster - an opening that needs an ore booster is
        not the plan behind the big-building booster; the switch passes the booster through, off keeps the old reading."""
        snapshot = json.loads(json.dumps(self.snapshot))
        player = snapshot['state']['players'][snapshot['player']]
        needs = {player['faction']: {'1RL+5M': {'boosters': frozenset({7})}}}
        with mock.patch.dict(tp._guide, {'opening_needs': True}), mock.patch.dict(tp.OPENING_NEEDS, needs), \
                mock.patch.object(tp, 'OPENING_NEEDS_KEEP_ORDER', frozenset()), \
                mock.patch.object(tp, '_guide_opening_labels', return_value=('1RL+5M', '1AC+2M')):
            self.assertEqual(tp.opening_need_missing(snapshot, '1RL+5M', 7), [])
            self.assertEqual(tp.opening_need_missing(snapshot, '1RL+5M', 4), ['boosters'])
            self.assertEqual(tp._opening_counts(snapshot, player, 4).get('AC'), 1)
            self.assertEqual(tp._opening_counts(snapshot, player, 7).get('AC', 0), 0)
        with self.flags():
            self.assertIsNone(tp._needs_booster(4))
            with mock.patch.dict(tp._guide, {'needs_per_booster': True}):
                self.assertEqual(tp._needs_booster(4), 4)

    def test_situations_raise_the_qic_and_power_token_boosters(self):
        """User second pass: Rebellion in reach lifts 2 credits + QIC, the Twilight ship lifts 2 power tokens + ore."""
        with self.flags(), mock.patch.object(tp, '_ship_in_reach', return_value=False):
            qic, tokens = (tp.booster_tier_value(self.snapshot, b) for b in (tp.CREDIT_QIC_BOOSTER, tp.POWER_TOKEN_BOOSTER))
        with self.flags(), mock.patch.object(tp, '_ship_in_reach', return_value=True):
            self.assertAlmostEqual(tp.booster_tier_value(self.snapshot, tp.CREDIT_QIC_BOOSTER), qic + tp.QIC_REBELLION)
            self.assertAlmostEqual(tp.booster_tier_value(self.snapshot, tp.POWER_TOKEN_BOOSTER),
                                   tokens + tp.TOKENS_TWILIGHT)
        self.assertEqual(tp._opening_counts({'state': {}}, {'faction': 'SpaceGiants'}),
                         {'PI': 1, 'TS': 1, 'M': 2, 'big': 1})
        # debate 1/1: Moweyds follow the teacher's own opening choice (the tech-federation branch puts 1PI+1TS first)
        with mock.patch.object(tp, '_part', return_value=True), \
                mock.patch.object(tp, 'tech_federation_reachable', return_value=True):
            self.assertEqual(tp._opening_counts({'state': {}}, {'faction': 'Moweyds'}), {'PI': 1, 'TS': 1, 'big': 1})
        with mock.patch.object(tp, '_part', return_value=True), \
                mock.patch.object(tp, 'tech_federation_reachable', return_value=False):
            self.assertEqual(tp._opening_counts({'state': {}}, {'faction': 'Moweyds'}), {'RL': 1, 'M': 4, 'big': 0})

    def test_geodens_opening_the_institute_take_the_step_booster_first(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        player = snapshot['state']['players'][snapshot['player']]
        player['faction'] = 'Geodens'
        with self.flags(), mock.patch.object(tp, 'guide_opening_labels', return_value=('1PI+1TS+2M',)):
            self.assertGreater(tp.booster_tier_key(snapshot, tp.TERRAFORM_BOOSTER),
                               tp.booster_tier_key(snapshot, tp.CREDIT_QIC_BOOSTER))
        with self.flags(), mock.patch.object(tp, 'guide_opening_labels', return_value=('1AC+2M',)):
            self.assertLess(tp.booster_tier_key(snapshot, tp.TERRAFORM_BOOSTER),
                            tp.booster_tier_key(snapshot, tp.CREDIT_QIC_BOOSTER))

    def test_instant_gaia_needs_gaia_one_in_round_one_and_a_transdim_planet(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        player = snapshot['state']['players'][snapshot['player']]
        with self.flags(), mock.patch.object(tp, '_faction_tracks', return_value=()):
            player['research_tracks'] = {**(player.get('research_tracks') or {}), 'gaia': 0}
            player['resources'] = {**player['resources'], 'knowledge': 0}
            snapshot['state']['research_board']['tech_tile_slots'][tp.GAIA_SLOT] = 2
            with mock.patch.object(tp, 'TILE_PREFS', {}):
                self.assertFalse(tp._gaia_one_in_round_one(snapshot['state'], player))
                snapshot['state']['research_board']['tech_tile_slots'][tp.GAIA_SLOT] = 10
                self.assertTrue(tp._gaia_one_in_round_one(snapshot['state'], player))
                with mock.patch.object(tp, '_in_reach', return_value=[]):
                    low = tp.booster_tier_value(snapshot, tp.INSTANT_GAIA_BOOSTER)
                with mock.patch.object(tp, '_in_reach', return_value=['0,0']):
                    high = tp.booster_tier_value(snapshot, tp.INSTANT_GAIA_BOOSTER)
        self.assertLess(low, high)

    def test_gaia_premise_skips_a_tile_the_faction_avoids(self):
        snapshot = json.loads(json.dumps(self.snapshot))
        state = snapshot['state']
        player = state['players'][snapshot['player']]
        with self.flags(), mock.patch.object(tp, '_faction_tracks', return_value=()):
            player['research_tracks'] = {**(player.get('research_tracks') or {}), 'gaia': 0}
            player['gaiaformers_total'] = 0
            player['resources'] = {**player['resources'], 'knowledge': 0, 'spent_gaia_formers': 0}
            state['research_board']['tech_tile_slots'][tp.GAIA_SLOT] = 10
            with mock.patch.object(tp, 'TILE_PREFS', {player['faction']: {'prefer': (), 'avoid': (10,)}}):
                self.assertFalse(tp._gaia_one_in_round_one(state, player))
                self.assertEqual(tp._formers_at_pass(state, player), 0)
            with mock.patch.object(tp, 'TILE_PREFS', {player['faction']: {'prefer': (10,), 'avoid': ()}}):
                self.assertTrue(tp._gaia_one_in_round_one(state, player))


class PassLastTests(unittest.TestCase):
    SPEC = 'teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-passlast-cap60-p2.json'
    BASE_SPEC = 'teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-cap60-p2.json'
    FACTORY = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_passlast'

    def make(self, phase='ActionPhase', unpassed=None):
        players = [{'passed': n != 0} for n in range(4)]
        if unpassed is not None:
            players[unpassed]['passed'] = False
        snapshot = {'player': 0, 'state': {'round': 5, 'phase': phase, 'players': players},
                    'candidates': [{'action': {'type': 'Pass', 'booster_id': 1}},
                                   {'action': {'type': 'Pass', 'booster_id': 2}},
                                   {'action': {'type': 'FormFederation'}},
                                   {'action': {'type': 'Build'}},
                                   {'action': {'type': 'PowerAction'}},
                                   {'action': {'type': 'Upgrade'}}]}
        scores = [(47.5, 'x'), (40.0, 'x'), (7.28, 'x'), (3.67, 'x'), (-1.0, 'x'), (BLOCKED, PREFIX + 'y')]
        return snapshot, scores

    def run_on(self, snapshot, scores, flag=True):
        if not flag:
            return tp.pass_last_scores(None, snapshot, scores)
        with mock.patch.dict(tp._guide, {'pass_last': True}):
            return tp.pass_last_scores(None, snapshot, scores)

    def test_fires_when_every_other_seat_has_passed(self):
        snapshot, scores = self.make()
        result = self.run_on(snapshot, scores)
        self.assertEqual(max(range(len(result)), key=lambda i: result[i][0]), 2)
        for i in (0, 1):
            self.assertLess(result[i][0], 3.67)
            self.assertGreater(result[i][0], 0)
            self.assertIn('pass_last', result[i][1])
            self.assertFalse(result[i][1].startswith(PREFIX))
        self.assertGreater(result[0][0], result[1][0])
        for i in range(2, 6):
            self.assertEqual(result[i], scores[i])

    def test_lifted_reason_carries_the_pre_flag_score(self):
        snapshot, scores = self.make()
        result = self.run_on(snapshot, scores)
        for i in (0, 1):
            self.assertTrue(result[i][1].endswith(f'(from {scores[i][0]!r})'))
            self.assertIn('; pass_last: 2 positive first (from ', result[i][1])
        self.assertEqual((result[0][0], result[1][0]), (3.67/2, 3.67/3))

    def test_unchanged_while_another_seat_has_not_passed(self):
        snapshot, scores = self.make(unpassed=2)
        self.assertIs(self.run_on(snapshot, scores), scores)

    def test_unchanged_with_the_flag_off(self):
        snapshot, scores = self.make()
        self.assertIs(self.run_on(snapshot, scores, flag=False), scores)

    def test_unchanged_without_a_positive_non_pass_candidate(self):
        snapshot, scores = self.make()
        scores[2], scores[3] = (0.0, 'x'), (-2.0, 'x')
        self.assertIs(self.run_on(snapshot, scores), scores)
        snapshot, scores = self.make()
        scores[2], scores[3] = (BLOCKED, PREFIX + 'y'), (-2.0, 'x')
        self.assertIs(self.run_on(snapshot, scores), scores)

    def test_unchanged_when_a_non_pass_candidate_is_already_on_top(self):
        snapshot, scores = self.make()
        scores[2] = (50.0, 'x')
        self.assertIs(self.run_on(snapshot, scores), scores)

    def test_unchanged_outside_the_action_phase(self):
        snapshot, scores = self.make(phase='IncomeOrderPending')
        self.assertIs(self.run_on(snapshot, scores), scores)

    def test_spec_file_names_the_factory_and_matches_the_base_spec(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, self.SPEC), encoding='utf-8') as f:
            spec = json.load(f)
        with open(os.path.join(here, self.BASE_SPEC), encoding='utf-8') as f:
            base = json.load(f)
        self.assertEqual(spec['factory'], 'teacher_patches:' + self.FACTORY)
        self.assertTrue(callable(getattr(tp, self.FACTORY)))
        for key in ('description', 'factory'):
            spec.pop(key)
            base.pop(key)
        self.assertEqual(spec, base)


class _ShipBranch:
    def __init__(self, after):
        self.after = after

    def snapshot_json(self):
        return json.dumps(self.after)


class _ShipEnv:
    def __init__(self, afters):
        self.afters, self.forked = afters, []

    def fork(self, decision_id, index):
        self.forked.append(index)
        return _ShipBranch(self.afters[index])


class _BurnSnapEnv:
    """fork(decision_id, index) -> a branch holding the snapshot after that candidate; afters maps (decision_id, index)
    -> snapshot. Each env/branch only accepts forks at its own decision id (the root its own, a branch the id of the
    snapshot it holds), so forking a deeper snapshot from the root raises like the real engine."""
    def __init__(self, afters, own_id=1):
        self.afters, self.own_id = afters, own_id

    def fork(self, decision_id, index):
        if decision_id != self.own_id:
            raise ValueError('decision %r is not this env (%r)' % (decision_id, self.own_id))
        after = self.afters[(decision_id, index)]
        return _BurnBranch(after, self.afters)


class _BurnBranch(_BurnSnapEnv):
    def __init__(self, after, afters):
        super().__init__(afters, own_id=after['decision_id'])
        self.after = after

    def snapshot_json(self):
        return json.dumps(self.after)


def _burn_snap(decision_id, actions, structures=(), round_=1, player=0):
    me = {'faction': 'Ambas', 'structures': [{'kind': k, 'hex': '0,0'} for k in structures]}
    return {'decision_id': decision_id, 'player': player, 'steps': decision_id,
            'state': {'round': round_, 'phase': 'ActionPhase', 'players': [me]},
            'candidates': [{'action': a} for a in actions]}


class BurnNeedlessTests(unittest.TestCase):
    """E919: no burn while the opening core is payable without it."""
    BURN = {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}
    FORMER = {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1}
    Q2O = {'type': 'FreeAction', 'kind': 'QicToOre', 'count': 1}
    UP = {'type': 'Upgrade', 'coord': '0,0', 'to': 'Academy'}
    PASS = {'type': 'Pass'}

    def run_(self, root_actions, afters, round_=1, scores=None, switch=True):
        import bgg_openings.fixed as fixed
        snap = _burn_snap(1, root_actions, round_=round_)
        scores = scores or [(1.0, 'a')] * len(root_actions)
        saved = dict(tp._guide)
        tp._guide['burn_route_r1'] = switch
        try:
            with mock.patch.object(fixed, 'target_kind', return_value='Academy'):
                return tp.burn_needless_scores(_BurnSnapEnv(afters), snap, scores), scores
        finally:
            tp._guide.clear()
            tp._guide.update(saved)

    def live(self, scores):
        from current_actions.conservation import blocked
        return [not blocked(s) for s in scores]

    def test_blocks_burn_when_two_step_path_reaches_upgrade(self):
        root = [self.BURN, self.FORMER, self.PASS]
        mid = _burn_snap(2, [self.Q2O, self.PASS])
        end = _burn_snap(3, [self.UP, self.PASS])
        out, _ = self.run_(root, {(1, 1): mid, (2, 0): end})
        self.assertEqual(self.live(out), [False, True, True])

    def test_keeps_burn_without_path(self):
        root = [self.BURN, self.FORMER, self.PASS]
        mid = _burn_snap(2, [self.PASS])
        out, scores = self.run_(root, {(1, 1): mid})
        self.assertIs(out, scores)

    def test_keeps_burn_when_blocking_would_empty_menu(self):
        root = [self.BURN, self.UP]
        scores = [(1.0, 'a'), (BLOCKED, PREFIX + 'x')]
        out, _ = self.run_(root, {}, scores=scores)
        self.assertIs(out, scores)

    def test_switch_off_leaves_scores_even_with_a_path(self):
        root = [self.BURN, self.FORMER, self.PASS]
        mid = _burn_snap(2, [self.Q2O, self.PASS])
        end = _burn_snap(3, [self.UP, self.PASS])
        out, scores = self.run_(root, {(1, 1): mid, (2, 0): end}, switch=False)
        self.assertIs(out, scores)

    def test_blocked_root_first_step_keeps_burn(self):
        root = [self.BURN, self.FORMER, self.PASS]
        mid = _burn_snap(2, [self.Q2O, self.PASS])
        end = _burn_snap(3, [self.UP, self.PASS])
        scores = [(1.0, 'a'), (BLOCKED, PREFIX + 'x'), (1.0, 'a')]
        out, _ = self.run_(root, {(1, 1): mid, (2, 0): end}, scores=scores)
        self.assertIs(out, scores)

    def test_blocked_root_upgrade_keeps_burn(self):
        root = [self.BURN, self.UP, self.PASS]
        scores = [(1.0, 'a'), (BLOCKED, PREFIX + 'x'), (1.0, 'a')]
        out, _ = self.run_(root, {}, scores=scores)
        self.assertIs(out, scores)

    def test_round_2_unchanged(self):
        root = [self.BURN, self.UP, self.PASS]
        out, scores = self.run_(root, {}, round_=2)
        self.assertIs(out, scores)


class ShipNowTests(unittest.TestCase):
    SPEC = 'teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-passlast-shipnow-cap60-p2.json'
    BASE_SPEC = 'teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-passlast-cap60-p2.json'
    FACTORY = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_passlast_shipnow'
    SHARE = 5.2/1.5
    ENTRY = 2*5.2/1.5 - 5

    def root(self, phase='ActionPhase', entry=None):
        snapshot = {'player': 0, 'decision_id': 7,
                    'state': {'round': 5, 'phase': phase, 'players': [{'explored_ships': []}, {}, {}, {}]},
                    'candidates': [{'action': {'type': 'Pass', 'booster_id': 1}},
                                   {'action': {'type': 'ExploreSpaceship', 'ship': 'Rebellion'}},
                                   {'action': {'type': 'Build', 'coord': '1,1'}}]}
        scores = [(39.0, 'x'), (self.ENTRY if entry is None else entry, 'x'), (0.5, 'x')]
        return snapshot, scores

    def after(self, player=0, rnd=5, phase='ActionPhase'):
        players = [{'explored_ships': [1]}, {}, {}, {}]
        return {'player': player, 'decision_id': 8, 'state': {'round': rnd, 'phase': phase, 'players': players},
                'candidates': [{'action': {'type': 'Pass', 'booster_id': 1}},
                               {'action': {'type': 'Build', 'coord': '1,1'}},
                               {'action': {'type': 'RebellionCreditsAndQic'}},
                               {'action': {'type': 'RebellionGainTechTile', 'tile': 11}}]}

    def run_on(self, snapshot, scores, after_scores=None, flags=None, before_scores=None, **after_kwargs):
        env = _ShipEnv({1: self.after(**after_kwargs)})
        calls = []
        before_calls = self.before_calls = []

        def rank_before():
            before_calls.append(1)
            return before_scores

        def rank_after(branch, after):
            calls.append(after)
            return after_scores

        patch = {'ship_now': True, 'lf_tables': True}
        patch.update(flags or {})
        with mock.patch.dict(tp._guide, patch):
            if before_scores is None:
                result = tp.ship_now_scores(env, snapshot, scores, rank_after)
            else:
                result = tp.ship_now_scores(env, snapshot, scores, rank_after, rank_before)
        return result, env, calls

    def test_raised_candidate_above_the_share_leaves_the_score(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (12.46, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertIs(result, scores)

    def test_high_before_and_after_is_not_counted(self):
        snapshot, scores = self.root()
        scores[2] = (9.0, 'x')
        after = [(39.0, 'p'), (9.0, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertAlmostEqual(result[1][0], self.ENTRY - self.SHARE + 0.93)
        self.assertIn('1 opened, 0 raised', result[1][1])

    def test_partial_rise_counts(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (2.5, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertAlmostEqual(result[1][0], self.ENTRY - self.SHARE + 2.0)
        self.assertIn('1 opened, 1 raised', result[1][1])

    def test_rise_bigger_than_the_after_score_counts_the_after_score(self):
        snapshot, scores = self.root()
        scores[2] = (-3.0, 'x')
        after = [(39.0, 'p'), (2.0, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertAlmostEqual(result[1][0], self.ENTRY - self.SHARE + 2.0)

    def test_negative_raise_stays_negative(self):
        snapshot, scores = self.root()
        scores[2] = (-10.0, 'x')
        after = [(39.0, 'p'), (-5.0, 'b'), (-1.0, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertAlmostEqual(result[1][0], self.ENTRY - self.SHARE)

    def test_blocked_before_and_open_after_counts_like_a_new_one(self):
        snapshot, scores = self.root()
        scores[2] = (BLOCKED, PREFIX + 'y')
        after = [(39.0, 'p'), (7.78, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertIs(result, scores)

    def test_rank_before_is_used_and_asked_once(self):
        snapshot, scores = self.root()
        before = [(39.0, 'p'), (1.9, 'e'), (9.0, 'b')]
        after = [(39.0, 'p'), (9.0, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after, before_scores=before)
        self.assertAlmostEqual(result[1][0], self.ENTRY - self.SHARE + 0.93)
        self.assertEqual(len(self.before_calls), 1)

    def test_rank_before_not_asked_when_another_seat_moves_next(self):
        snapshot, scores = self.root()
        before = [(39.0, 'p'), (1.9, 'e'), (9.0, 'b')]
        after = [(39.0, 'p'), (9.0, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after, before_scores=before, player=1)
        self.assertIs(result, scores)
        self.assertEqual(len(self.before_calls), 0)

    def test_lowered_to_the_best_opened_action(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (0.5, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertAlmostEqual(result[1][0], self.ENTRY - self.SHARE + 0.93)
        self.assertAlmostEqual(result[1][0], -0.6033, places=3)
        self.assertIn('ship_now', result[1][1])
        self.assertTrue(result[1][1].startswith('x'))
        self.assertIs(result[0], scores[0])
        self.assertIs(result[2], scores[2])
        self.assertEqual(env.forked, [1])
        self.assertEqual(len(calls), 1)

    def test_unchanged_when_an_opened_action_scores_the_share(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (0.5, 'b'), (0.93, 'c'), (7.78, 't')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertIs(result, scores)

    def test_nothing_opened_above_zero(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (0.5, 'b'), (-1.0, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after)
        self.assertAlmostEqual(result[1][0], self.ENTRY - self.SHARE)
        self.assertAlmostEqual(result[1][0], -1.5333, places=3)

    def test_unchanged_when_another_seat_moves_next(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (0.5, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after, player=1)
        self.assertIs(result, scores)
        self.assertEqual(calls, [])

    def test_unchanged_when_the_round_changes(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (0.5, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after, rnd=6)
        self.assertIs(result, scores)
        self.assertEqual(calls, [])

    def test_unchanged_when_the_next_phase_is_not_the_action_phase(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (0.5, 'b'), (0.93, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after, phase='IncomeOrderPending')
        self.assertIs(result, scores)
        self.assertEqual(calls, [])

    def test_unchanged_with_the_flag_off(self):
        snapshot, scores = self.root()
        env = _ShipEnv({1: self.after()})
        self.assertFalse(tp._guide['ship_now'])
        with mock.patch.dict(tp._guide, {'lf_tables': True}):
            result = tp.ship_now_scores(env, snapshot, scores, lambda branch, after: self.fail('ranked'))
        self.assertIs(result, scores)
        self.assertEqual(env.forked, [])

    def test_unchanged_when_the_entry_scores_nothing_or_is_blocked(self):
        for entry in (0.0, -1.0, (BLOCKED, PREFIX + 'y')):
            snapshot, scores = self.root()
            scores[1] = entry if isinstance(entry, tuple) else (entry, 'x')
            result, env, calls = self.run_on(snapshot, scores, None)
            self.assertIs(result, scores)
            self.assertEqual(env.forked, [])

    def test_unchanged_outside_the_action_phase(self):
        snapshot, scores = self.root(phase='IncomeOrderPending')
        result, env, calls = self.run_on(snapshot, scores, None)
        self.assertIs(result, scores)
        self.assertEqual(env.forked, [])

    def test_share_without_lf_tables(self):
        snapshot, scores = self.root()
        after = [(39.0, 'p'), (0.5, 'b'), (0.5, 'c'), (BLOCKED, PREFIX + 'y')]
        result, env, calls = self.run_on(snapshot, scores, after, flags={'lf_tables': False})
        self.assertAlmostEqual(result[1][0], self.ENTRY - 2.0/1.5 + 0.5)

    def test_spec_file_names_the_factory_and_matches_the_base_spec(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, self.SPEC), encoding='utf-8') as f:
            spec = json.load(f)
        with open(os.path.join(here, self.BASE_SPEC), encoding='utf-8') as f:
            base = json.load(f)
        self.assertEqual(spec['factory'], 'teacher_patches:' + self.FACTORY)
        self.assertTrue(callable(getattr(tp, self.FACTORY)))
        for key in ('description', 'factory'):
            spec.pop(key)
            base.pop(key)
        self.assertEqual(spec, base)

    def test_install_wraps_once(self):
        import four_factions.preparation as p
        expected = [(1.0, 'a')]

        def stub(self, env, snapshot):
            return expected
        with mock.patch.object(p.Policies, 'rank', stub):
            tp.install_ship_now()
            self.assertIs(p.Policies.rank._ship_now, True)
            first = p.Policies.rank
            tp.install_ship_now()
            self.assertIs(p.Policies.rank, first)
            self.assertFalse(tp._guide['ship_now'])
            self.assertIs(p.Policies.rank(object(), None, {'state': {'phase': 'ActionPhase'}, 'player': 0,
                                                           'candidates': []}), expected)


class ChargePhaseTests(unittest.TestCase):
    SPEC = ('teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-passlast-shipnow-'
            'chargephase-cap60-p2.json')
    BASE_SPEC = 'teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-passlast-shipnow-cap60-p2.json'
    BASE_FACTORY = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_passlast_shipnow'
    FACTORY = BASE_FACTORY + '_chargephase'
    PENDING = {'ChargePowerPending': {'queue': [{'player': 3, 'hex': '-2,4', 'max_power': 2}]}}

    def test_off_by_default_only_the_action_phase_counts(self):
        self.assertFalse(tp._guide['charge_phase'])
        self.assertTrue(tp._action_phase({'phase': 'ActionPhase'}))
        self.assertTrue(tp._action_phase({'phase': {'ActionPhase': {'active_player': 2}}}))
        self.assertFalse(tp._action_phase({'phase': self.PENDING}))

    def test_on_a_pending_charge_counts_and_other_phases_do_not(self):
        with mock.patch.dict(tp._guide, {'charge_phase': True}):
            self.assertIs(tp._action_phase({'phase': self.PENDING}), True)
            self.assertTrue(tp._action_phase({'phase': 'ActionPhase'}))
            self.assertTrue(tp._action_phase({'phase': {'ActionPhase': {'active_player': 2}}}))
            for phase in ('IncomeOrderPending', 'ChargePowerPending', {'Ended': {'final_scores': []}},
                          {'GaiaPhase': {}}):
                self.assertIs(tp._action_phase({'phase': phase}), False)

    def test_factory_sets_only_its_flag_on_the_base_factory(self):
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, self.BASE_FACTORY, return_value=sentinel) as base:
            before = dict(tp._guide)
            self.assertIs(getattr(tp, self.FACTORY)('seed', bgg_openings=True), sentinel)
            base.assert_called_once_with('seed', bgg_openings=True)
            changed = {key for key in tp._guide if tp._guide[key] != before[key]}
            self.assertEqual(changed, {'charge_phase'})
            self.assertIs(tp._guide['charge_phase'], True)
        self.assertFalse(tp._guide['charge_phase'])

    def test_spec_file_names_the_factory_and_matches_the_base_spec(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, self.SPEC), encoding='utf-8') as f:
            spec = json.load(f)
        with open(os.path.join(here, self.BASE_SPEC), encoding='utf-8') as f:
            base = json.load(f)
        self.assertEqual(spec['factory'], 'teacher_patches:' + self.FACTORY)
        self.assertTrue(callable(getattr(tp, self.FACTORY)))
        for key in ('description', 'factory'):
            spec.pop(key)
            base.pop(key)
        self.assertEqual(spec, base)


class CutBadTests(unittest.TestCase):
    """cut_bad (user 2026-11-30): bad advanced tiles and the unlimited-range mine federation token."""
    BOARD = [1, 14, 2, 3, 4, 8]    # Terraforming..Science columns: 1 bad, 14 bad without Eclipse

    def setUp(self):
        self.saved = dict(tp._guide)
        self.addCleanup(lambda: (tp._guide.clear(), tp._guide.update(self.saved)))
        tp._guide.pop('cut_bad', None)

    def snap(self, actions, explored=()):
        player = {'faction': 'Taklons', 'explored_ships': list(explored), 'structures': [],
                  'research_tracks': {}, 'resources': {'power': {}}}
        state = {'phase': {'ActionPhase': {}}, 'round': 3, 'players': [player], 'board': {'hexes': {}},
                 'research_board': {'advanced_tech_tiles': list(self.BOARD), 'tech_tile_slots': [2, 3, 4, 10, 6, 7, 5, 8, 9]}}
        return {'state': state, 'player': 0, 'candidates': [{'action': a} for a in actions]}

    def run_indices(self, snap, feds=frozenset()):
        with mock.patch.object(tp, '_prune_mine', lambda *a: None), \
                mock.patch.object(tp, '_prune_power_tf', lambda *a: None), \
                mock.patch.object(tp, '_prune_feds', lambda *a: set(feds)), \
                mock.patch.object(tp, '_prune_convs', lambda *a: set()), \
                mock.patch.object(tp, '_prune_tile', lambda *a: None):
            return tp.prune_indices(snap)

    @staticmethod
    def adv(track, coord='x'):
        return {'type': 'Upgrade', 'coord': coord, 'to': 'ResearchLab',
                'tech_tile_choice': {'kind': 'Advanced', 'track': track, 'covered_tile': 2}}

    @staticmethod
    def std(coord='x'):
        return {'type': 'Upgrade', 'coord': coord, 'to': 'ResearchLab',
                'tech_tile_choice': {'kind': 'Standard', 'tile': 5, 'advance_track': 'Economy'}}

    @staticmethod
    def fed(kind, source='Supply', hexes=('a', 'b')):
        return {'type': 'FormFederation', 'hexes': list(hexes), 'satellite_hexes': [],
                'token': {'source': source, 'kind': kind}}

    def test_bad_advanced_blocked_when_standard_exists(self):
        tp._guide['cut_bad'] = True
        snap = self.snap([self.adv('Terraforming'), self.adv('Navigation'), self.adv('ArtificialIntelligence'),
                          self.std()])
        self.assertEqual(self.run_indices(snap), {0, 1})    # tiles 1 and 14 bad, tile 2 fine

    def test_bad_advanced_kept_when_only_bad_choices(self):
        tp._guide['cut_bad'] = True
        self.assertEqual(self.run_indices(self.snap([self.adv('Terraforming'), self.adv('Navigation')])), set())
        snap = self.snap([self.adv('Terraforming', 'x'), self.adv('Terraforming', 'y'), self.std('y')])
        self.assertEqual(self.run_indices(snap), {1})    # per base action: x has only the bad one, y has a standard

    def lf(self, tile):
        action = {'type': 'Upgrade', 'coord': 'x', 'to': 'ResearchLab',
                  'tech_tile_choice': {'kind': 'LostFleetAdvanced', 'covered_tile': 2}}
        snap = self.snap([action, self.std()])
        snap['state']['research_board']['lost_fleet_advanced_tech_tile'] = tile
        return snap

    def test_lost_fleet_bad_advanced_blocked(self):
        tp._guide['cut_bad'] = True
        self.assertEqual(self.run_indices(self.lf(5)), {0})

    def test_lost_fleet_good_advanced_kept(self):
        tp._guide['cut_bad'] = True
        self.assertEqual(self.run_indices(self.lf(7)), set())

    def test_tile14_depends_on_eclipse(self):
        tp._guide['cut_bad'] = True
        actions = [self.adv('Navigation'), self.std()]
        self.assertEqual(self.run_indices(self.snap(actions)), {0})
        self.assertEqual(self.run_indices(self.snap(actions, explored=[3])), set())
        self.assertEqual(self.run_indices(self.snap(actions, explored=[0, 1])), {0})

    def test_unlimited_range_fed_token(self):
        tp._guide['cut_bad'] = True
        self.assertEqual(self.run_indices(self.snap([self.fed(15), self.fed(3, hexes=('a', 'c'))])), {0})
        self.assertEqual(self.run_indices(self.snap([self.fed(15), self.fed(15, hexes=('a', 'c'))])), set())
        self.assertEqual(self.run_indices(self.snap([self.fed(15)])), set())
        self.assertEqual(self.run_indices(self.snap([self.fed(15, source='Spaceship'), self.fed(3)])), set())

    def test_token_kept_when_other_feds_are_blocked_by_fed_rules(self):
        tp._guide['cut_bad'] = True
        snap = self.snap([self.fed(15), self.fed(3, hexes=('a', 'c'))])
        self.assertEqual(self.run_indices(snap, feds={1}), {1})

    def test_nothing_changes_without_cut_bad(self):
        snap = self.snap([self.adv('Terraforming'), self.std(), self.fed(15), self.fed(3, hexes=('a', 'c'))])
        self.assertEqual(self.run_indices(snap), set())

    def test_factory_sets_flag(self):
        name = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav'
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base:
            self.assertIs(getattr(tp, name + '_cutbad')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['cut_bad'], True)


class FedSpreadTests(unittest.TestCase):
    """fed_spread (user 2026-11-30): no mine next to our federation, no upgrade of a federated building."""

    def setUp(self):
        self.saved = dict(tp._guide)
        self.addCleanup(lambda: (tp._guide.clear(), tp._guide.update(self.saved)))
        tp._guide['fed_spread'] = True

    def snap(self, actions, federated=('0,0',), final_tiles=()):
        player = {'faction': 'Taklons', 'explored_ships': [], 'structures': [], 'federated_hexes': list(federated),
                  'research_tracks': {}, 'resources': {'power': {}}}
        state = {'phase': {'ActionPhase': {}}, 'round': 3, 'players': [player], 'board': {'hexes': {}},
                 'final_scoring_tiles': list(final_tiles)}
        return {'state': state, 'player': 0, 'candidates': [{'action': a} for a in actions]}

    def run_indices(self, snap):
        with mock.patch.object(tp, '_prune_mine', lambda *a: None), \
                mock.patch.object(tp, '_prune_power_tf', lambda *a: None), \
                mock.patch.object(tp, '_prune_feds', lambda *a: set()), \
                mock.patch.object(tp, '_prune_convs', lambda *a: set()), \
                mock.patch.object(tp, '_prune_tile', lambda *a: None):
            return tp.prune_indices(snap)

    @staticmethod
    def build(coord):
        return {'type': 'Build', 'coord': coord}

    @staticmethod
    def up(coord, to):
        return {'type': 'Upgrade', 'coord': coord, 'to': to}

    def test_mine_next_to_federation_blocked_when_other_mine_exists(self):
        snap = self.snap([self.build('1,0'), self.build('5,5')])
        self.assertEqual(self.run_indices(snap), {0})

    def test_mine_next_to_federation_kept_when_only_choice(self):
        self.assertEqual(self.run_indices(self.snap([self.build('1,0'), self.build('-1,0')])), set())
        self.assertEqual(self.run_indices(self.snap([self.build('1,0')])), set())

    def test_mines_kept_when_final_tile_scores_federation_structures(self):
        snap = self.snap([self.build('1,0'), self.build('5,5')], final_tiles=[{'condition': 'StructuresInFederation'}])
        self.assertEqual(self.run_indices(snap), set())

    @staticmethod
    def with_structures(snap, **by_hex):
        snap['state']['players'][0]['structures'] = [{'hex': h, 'kind': k} for h, k in by_hex.items()]
        return snap

    def test_federated_upgrade_not_blocked_by_fed_spread_alone(self):
        # E613: the upgrade half of fed_spread was removed; fedup2's _fed_up_out blocks federated upgrades.
        snap = self.with_structures(self.snap([self.up('0,0', 'PlanetaryInstitute'), self.up('5,5', 'PlanetaryInstitute')]),
                                    **{'0,0': 'TradingStation', '5,5': 'TradingStation'})
        self.assertEqual(self.run_indices(snap), set())
        snap = self.with_structures(self.snap([self.up('0,0', {'TradingStation': {}}), self.up('5,5', 'TradingStation')]),
                                    **{'0,0': 'Mine', '5,5': 'Mine'})
        self.assertEqual(self.run_indices(snap), set())

    def test_non_power_adding_upgrade_not_blocked(self):
        snap = self.with_structures(self.snap([self.up('0,0', 'ResearchLab'), self.up('5,5', 'ResearchLab')]),
                                    **{'0,0': 'TradingStation', '5,5': 'TradingStation'})
        self.assertEqual(self.run_indices(snap), set())
        snap = self.with_structures(self.snap([{'type': 'TwilightFreeResearchLab', 'coord': '0,0'},
                                               {'type': 'TwilightFreeResearchLab', 'coord': '5,5'}]),
                                    **{'0,0': 'TradingStation', '5,5': 'TradingStation'})
        self.assertEqual(self.run_indices(snap), set())

    def test_free_upgrades_not_blocked_by_fed_spread_alone(self):
        snap = self.with_structures(self.snap([{'type': 'RebellionFreeTradingStation', 'coord': '0,0'},
                                               {'type': 'RebellionFreeTradingStation', 'coord': '5,5'}]),
                                    **{'0,0': 'Mine', '5,5': 'Mine'})
        self.assertEqual(self.run_indices(snap), set())

    def test_adjacent_mine_kept_when_other_filters_block_the_alternative(self):
        snap = self.snap([self.build('1,0'), self.build('9,9'), self.up('5,5', 'ResearchLab')])
        prune_mine = lambda state, player, action: (action['coord'] == '9,9') if action['type'] == 'Build' else None
        with mock.patch.object(tp, '_prune_mine', prune_mine), \
                mock.patch.object(tp, '_prune_power_tf', lambda *a: None), \
                mock.patch.object(tp, '_prune_feds', lambda *a: set()), \
                mock.patch.object(tp, '_prune_convs', lambda *a: set()), \
                mock.patch.object(tp, '_prune_tile', lambda *a: None):
            self.assertEqual(tp.prune_indices(snap), {1})

    def test_nothing_blocked_when_flag_off_or_no_federation(self):
        actions = [self.build('1,0'), self.build('5,5'), self.up('0,0', 'TradingStation'), self.up('5,5', 'TradingStation')]
        tp._guide.pop('fed_spread')
        self.assertEqual(self.run_indices(self.snap(actions)), set())
        tp._guide['fed_spread'] = True
        self.assertEqual(self.run_indices(self.snap(actions, federated=())), set())

    def test_factory_sets_flag(self):
        name = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad'
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base:
            tp._guide.pop('fed_spread', None)
            self.assertIs(getattr(tp, name + '_fedspread')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['fed_spread'], True)


class FedUpCapTests(unittest.TestCase):
    """fed_up_cap (user 2026-12-01, E419): federated upgrades only TradingStation→ResearchLab, at most 2 per game."""

    def setUp(self):
        self.saved = dict(tp._guide)
        self.addCleanup(lambda: (tp._guide.clear(), tp._guide.update(self.saved)))
        self.addCleanup(tp._fed_up_used.clear)
        tp._guide['fed_up_cap'] = 2
        tp._fed_up_used.clear()

    @staticmethod
    def snap(actions, federated=('0,0', '1,0', '2,0'), **kinds):
        kinds = kinds or {'0,0': 'TradingStation', '1,0': 'Mine', '2,0': 'TradingStation', '5,5': 'TradingStation'}
        player = {'faction': 'Taklons', 'federated_hexes': list(federated),
                  'structures': [{'hex': h, 'kind': k} for h, k in kinds.items()]}
        return {'state': {'phase': {'ActionPhase': {}}, 'players': [player]}, 'player': 0,
                'candidates': [{'action': a} for a in actions]}

    @staticmethod
    def up(coord, to):
        return {'type': 'Upgrade', 'coord': coord, 'to': to}

    def out(self, snap):
        return tp._fed_up_out(snap['state'], 0, snap['candidates'])

    def test_only_trading_station_to_lab_inside(self):
        acts = [self.up('0,0', 'ResearchLab'), self.up('0,0', 'PlanetaryInstitute'), self.up('1,0', {'TradingStation': {}}),
                {'type': 'RebellionFreeTradingStation', 'coord': '1,0'}, {'type': 'TwilightFreeResearchLab', 'coord': '2,0'},
                {'type': 'Build', 'coord': '9,9'}]
        self.assertEqual(self.out(self.snap(acts)), {1, 2, 3})

    def test_outside_upgrade_present_blocks_every_federated_upgrade(self):
        # E728 (owner 2026-12-14): a non-federated upgrade candidate exists -> the TS→RL exception is gone
        acts = [self.up('0,0', 'ResearchLab'), self.up('0,0', 'PlanetaryInstitute'), self.up('5,5', 'PlanetaryInstitute'),
                {'type': 'TwilightFreeResearchLab', 'coord': '2,0'}]
        self.assertEqual(self.out(self.snap(acts)), {0, 1, 3})

    def test_no_outside_upgrade_keeps_cap_room_lab(self):
        acts = [self.up('0,0', 'ResearchLab'), self.up('0,0', 'PlanetaryInstitute'), {'type': 'Build', 'coord': '9,9'}]
        self.assertEqual(self.out(self.snap(acts)), {1})

    def test_cap_reached_blocks_inside_labs(self):
        acts = [self.up('0,0', 'ResearchLab'), {'type': 'Build', 'coord': '5,5'}]
        tp._fed_up_used['0'] = 1
        self.assertEqual(self.out(self.snap(acts)), set())
        tp._fed_up_used['0'] = 2
        self.assertEqual(self.out(self.snap(acts)), {0})
        tp._fed_up_used['1'] = 0     # another seat's count does not open ours
        self.assertEqual(self.out(self.snap(acts)), {0})

    def test_off_or_no_federation(self):
        acts = [self.up('0,0', 'PlanetaryInstitute')]
        self.assertEqual(self.out(self.snap(acts, federated=())), set())
        tp._guide.pop('fed_up_cap')
        self.assertEqual(self.out(self.snap(acts)), set())

    def _install_follow_up(self, paths=None, route=None):
        """Install E925's wrappers over stub inner functions; restore the originals afterwards."""
        from current_actions import conservation
        from action_purpose import teacher as purpose
        import resource_plans.funding as funding
        import four_factions.teacher as native
        for holder, name in ((conservation, 'critical_paths'), (funding, 'critical_paths'), (native, 'critical_proofs'),
                             (purpose.PurposeTeacher, 'route_value')):
            self.addCleanup(setattr, holder, name, getattr(holder, name))
        conservation.critical_paths = lambda env, snap, i: paths
        native.critical_proofs = lambda env, snap, i, branch, after: paths
        purpose.PurposeTeacher.route_value = route or (lambda *a: (-12.0, None))
        tp.install_fed_up_follow_up()
        return conservation, purpose

    def test_e925_qic_proof_drops_federated_academy(self):
        # lab 208 HadschHallas step 93: QicToOre promised a federated Academy; only an outside target may stay
        from current_actions.conservation import identity
        aca_in = self.up('0,0', {'Academy': 'Science'})
        pi_out = self.up('5,5', 'PlanetaryInstitute')
        snap = self.snap([{'type': 'FreeAction', 'kind': 'QicToOre', 'count': 1}])
        conservation, _ = self._install_follow_up(paths={'after': {identity(aca_in), identity(pi_out)}})
        self.assertEqual(conservation.critical_paths(None, snap, 0), {'after': {identity(pi_out)}})
        conservation, _ = self._install_follow_up(paths={'after': {identity(aca_in)}})
        self.assertEqual(conservation.critical_paths(None, snap, 0), {})      # no purpose left -> QicToOre blocked
        import resource_plans.funding as funding
        import four_factions.teacher as native
        self.assertIs(funding.critical_paths, conservation.critical_paths)
        self.assertEqual(native.critical_proofs(None, snap, 0, None, None), {})
        # over free_conversions (a wrapper with __wrapped__): emptied -> "allowed, no follow-up", not blocked
        stub = lambda env, s, i: {'after': {identity(aca_in)}, tp._NOT_BLOCKED: set()}
        stub.__wrapped__ = stub
        self.assertEqual(tp._fed_up_capped(stub)(None, snap, 0), {tp._NOT_BLOCKED: set()})
        only = lambda env, s, i: {'after': {identity(aca_in)}}
        only.__wrapped__ = only
        self.assertEqual(tp._fed_up_capped(only)(None, snap, 0), {tp._NOT_BLOCKED: set()})
        tp._guide.pop('fed_up_cap')
        self.assertEqual(conservation.critical_paths(None, snap, 0), {'after': {identity(aca_in)}})   # off: unchanged

    def test_e925_purpose_score_skips_banned_follow_up(self):
        from action_purpose import teacher as purpose
        aca_in = self.up('0,0', {'Academy': 'Science'})
        mine = {'type': 'Build', 'coord': '9,9'}
        after = self.snap([aca_in, mine])
        after['state']['round'] = 2
        before = self.snap([])
        before['state']['round'] = 2
        calls = []
        _, purpose = self._install_follow_up(route=lambda *a: calls.append(a) or (1.0, 'inner'))
        teacher = mock.Mock(base_rank=lambda snap: [(80.0, 'aca'), (30.0, 'mine')])
        with mock.patch.object(purpose, 'conversion_loss', lambda *a: 0.0):
            score, action = purpose.PurposeTeacher.route_value(teacher, before, after, set(), [])
        self.assertEqual(action, mine)
        self.assertAlmostEqual(score, 27.0)
        self.assertEqual(calls, [])
        only = self.snap([aca_in])
        only['state']['round'] = 2
        with mock.patch.object(purpose, 'conversion_loss', lambda *a: 0.0):
            self.assertEqual(purpose.PurposeTeacher.route_value(teacher, before, only, set(), []), (-12.0, None))
        tp._guide.pop('fed_up_cap')
        self.assertEqual(purpose.PurposeTeacher.route_value(teacher, before, after, set(), []), (1.0, 'inner'))

    def test_prune_indices_never_empties_menu(self):
        snap = self.snap([self.up('0,0', 'PlanetaryInstitute')])
        with mock.patch.object(tp, '_prune_mine', lambda *a: None), \
                mock.patch.object(tp, '_prune_power_tf', lambda *a: None), \
                mock.patch.object(tp, '_prune_feds', lambda *a: set()), \
                mock.patch.object(tp, '_prune_convs', lambda *a: set()), \
                mock.patch.object(tp, '_prune_tile', lambda *a: None), \
                mock.patch.object(tp, '_fed_tokens_out', lambda *a: (set(), set())):
            self.assertEqual(tp.prune_indices(snap), set())
            snap['candidates'].append({'action': {'type': 'Pass'}})
            self.assertEqual(tp.prune_indices(snap), {0})

    def test_observe_counts_played_inside_labs_and_choose_loads_them(self):
        # Loaded at choose, before parallel_search's _prefetch ranks the root (debate 1/1; real parallel=2 path checked
        # by lab/scratch_fedup_parallel_check.py).
        from four_factions.timed import TimedPreparationTeacher
        seen = []
        with mock.patch.object(TimedPreparationTeacher, 'observe', lambda self, b, i, a: None), \
                mock.patch.object(TimedPreparationTeacher, 'choose', lambda self, s: seen.append(dict(tp._fed_up_used))), \
                mock.patch.object(tp, 'install_fed_up_follow_up') as follow_up:
            tp.install_fed_up_cap()
            follow_up.assert_called_once_with()
            teacher = TimedPreparationTeacher.__new__(TimedPreparationTeacher)
            teacher.memory = {}
            snap = self.snap([self.up('0,0', 'ResearchLab'), self.up('5,5', 'ResearchLab'), self.up('2,0', 'Academy')])
            for index in (0, 1, 2, 0):
                teacher.observe(snap, index, snap)
            self.assertEqual(teacher.memory['_fed_up'], {'0': 2})
            tp._fed_up_used['3'] = 9      # a stale count from an earlier decision is replaced
            teacher.choose(snap)
            self.assertEqual(seen, [{'0': 2}])
            self.assertTrue(TimedPreparationTeacher.choose._fed_up)

    def test_prune_scores_also_prunes_the_remembered_root_ranking(self):
        # flip-N / federation-N goals read _fed_scores; the prune wrapper sits outside fed_remember (debate 1/1).
        snap = self.snap([self.up('0,0', 'PlanetaryInstitute'), {'type': 'Pass'}])
        scores = [(9.0, 'pi'), (1.0, 'pass')]
        tp._fed_scores.clear()
        self.addCleanup(tp._fed_scores.clear)
        tp._fed_scores[id(snap)] = scores
        with mock.patch.object(tp, 'prune_indices', lambda s: {0}):
            lifted = tp.prune_scores(None, snap, scores)
        from current_actions.conservation import blocked
        self.assertTrue(blocked(lifted[0]))
        self.assertTrue(blocked(tp._fed_scores[id(snap)][0]))
        self.assertEqual(tp._fed_scores[id(snap)][1], (1.0, 'pass'))

    def test_factory_sets_cap(self):
        name = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_'
                'fedspread_gather3_fedprog2_fedfirst_fedtokens')
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base, \
                mock.patch.object(tp, 'install_fed_up_cap') as install:
            tp._guide.pop('fed_up_cap', None)
            self.assertIs(getattr(tp, name + '_fedup2')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            install.assert_called_once_with()
            self.assertEqual(tp._guide['fed_up_cap'], 2)


class TargetMineTests(unittest.TestCase):
    """target_mine (user 2026-12-02, E453): BalTaks compares the mine the sources would build now in the remembered plan's place."""

    @staticmethod
    def snapshot(actions, planets, *, gaia=4, terraforming=0, round_=3, mines=('0,0', '0,1'), tiles=(), federated=(),
                 faction='BalTaks'):
        hexes = {f'{q},{r}': {'planet': None, 'structures': []} for q in range(-2, 8) for r in range(-2, 8)}
        for coord, kind in planets.items():
            hexes[coord] = {'planet': {'planet_type': kind, 'owner': None, 'is_gaia_formed': False}, 'structures': []}
        player = {'player_id': 0, 'faction': faction, 'structures': [{'hex': h, 'kind': 'Mine'} for h in mines],
                  'federated_hexes': list(federated), 'tech_tiles': list(tiles), 'covered_tech_tiles': [],
                  'resources': {'ore': 5, 'credits': 9, 'qic': 2, 'knowledge': 0},
                  'research_tracks': {'gaia': gaia, 'terraforming': terraforming, 'navigation': 0}}
        return {'player': 0, 'decision_id': 1, 'candidates': [{'action': a} for a in actions],
                'state': {'round': round_, 'phase': {'ActionPhase': {}}, 'players': [player], 'board': {'hexes': hexes}}}

    @staticmethod
    def scores(n):
        return [(float(10-i), 'x') for i in range(n)]

    def pick(self, actions, planets, scores=None, **kw):
        snap = self.snapshot(actions, planets, **kw)
        return tp.target_mine_index(snap, scores or self.scores(len(actions)))

    PASS = {'type': 'Pass'}

    def build(self, coord, kind='Build', **kw):
        return {'type': kind, 'coord': coord, **kw}

    def test_time(self):
        def when(**kw):
            snap = self.snapshot([], {}, **kw)
            return tp.target_mine_time(snap['state'], snap['state']['players'][0])
        self.assertFalse(when(round_=1, gaia=3, mines=('0,0',)))            # Gaia 4 first, even below two mines
        self.assertTrue(when(round_=1, gaia=4))
        self.assertFalse(when(round_=2, gaia=3))                            # two mines kept, expansion closed
        self.assertTrue(when(round_=2, gaia=3, mines=('0,0',)))
        self.assertTrue(when(round_=2, gaia=3, tiles=(12,)))                # range +1 tile opens it

    def test_other_faction_or_phase_has_no_target(self):
        acts, planets = [self.PASS, self.build('1,0')], {'1,0': 'Volcanic'}
        self.assertIsNone(self.pick(acts, planets, faction='Terrans'))
        snap = self.snapshot(acts, planets)
        snap['state']['phase'] = {'Setup': {}}
        self.assertIsNone(tp.target_mine_index(snap, self.scores(2)))

    def test_paid_three_ore_step_is_left_and_the_free_step_taken(self):
        home = tp_home('BalTaks')
        near = ring_step(home, 1)
        acts = [self.PASS, self.build('1,0'), self.build('1,0', 'PowerAction', id=6)]
        self.assertEqual(self.pick(acts, {'1,0': near}), 2)
        self.assertIsNone(self.pick(acts[:2], {'1,0': near}))
        self.assertEqual(self.pick(acts[:2], {'1,0': near}, terraforming=2), 1)      # 2 ore a step is allowed

    def test_less_qic_first_and_far_mines_left(self):
        home = tp_home('BalTaks')
        acts = [self.PASS, self.build('3,0'), self.build('1,0'), self.build('6,0')]
        planets = {'3,0': home, '1,0': home, '6,0': home}
        self.assertEqual(self.pick(acts, planets), 2)
        self.assertEqual(self.pick(acts[:2], planets), 1)                            # one range QIC
        self.assertIsNone(self.pick([self.PASS, acts[3]], planets))                  # two or more range QIC

    def test_next_to_outside_building_beats_next_to_federated_one(self):
        home = tp_home('BalTaks')
        acts = [self.PASS, self.build('1,0'), self.build('5,0')]
        planets = {'1,0': home, '5,0': home}
        self.assertEqual(self.pick(acts, planets, mines=('0,0', '4,0'), federated=('0,0',)), 2)

    def test_more_easy_planets_around_wins_a_tie(self):
        home = tp_home('BalTaks')
        acts = [self.PASS, self.build('1,0'), self.build('5,0')]
        planets = {'1,0': home, '5,0': home, '6,0': 'Transdim'}
        self.assertEqual(self.pick(acts, planets, mines=('0,0', '4,0')), 2)

    def test_asteroid_with_a_former_waits_for_a_transdim_planet_in_rounds_1_to_3(self):
        acts = [self.PASS, self.build('1,0')]
        planets = {'1,0': 'Asteroid', '1,1': 'Transdim'}
        self.assertIsNone(self.pick(acts, planets))
        self.assertEqual(self.pick(acts, planets, round_=4), 1)
        self.assertEqual(self.pick(acts, {'1,0': 'Asteroid'}), 1)
        self.assertEqual(self.pick([self.PASS, self.build('1,0', 'EclipseAsteroidMine')], planets), 1)

    def test_blocked_mine_is_not_a_target(self):
        from current_actions.conservation import BLOCKED, PREFIX
        home = tp_home('BalTaks')
        acts = [self.PASS, self.build('1,0')]
        self.assertIsNone(self.pick(acts, {'1,0': home}, scores=[(1.0, 'x'), (BLOCKED, PREFIX+'x')]))

    def test_slot_goes_before_the_remembered_plan_and_keeps_it(self):
        from four_factions.preparation import Goal
        home = tp_home('BalTaks')
        snap = self.snapshot([self.PASS, self.build('1,0'), {'type': 'FormFederation'}], {'1,0': home})
        plan = Goal('colony@9,9', 'colony', '9,9')
        goals = [plan]
        tp.target_mine_slot(snap, self.scores(3), goals)
        self.assertEqual(goals, [Goal('target-mine@1,0', 'root', first=1), plan])
        same = [plan]                                                                # the current choice already is the mine
        tp.target_mine_slot(snap, [(1.0, 'x'), (9.0, 'x'), (0.0, 'x')], same)
        self.assertEqual(same, [plan])
        fed = [Goal('federation-2', 'root', first=2), plan]                          # a legal federation keeps its place
        tp.target_mine_slot(snap, self.scores(3), fed)
        self.assertEqual(len(fed), 2)

    def test_comparison_order_has_the_mine_second_and_only_once(self):
        import four_factions.preparation as p
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        home = tp_home('BalTaks')
        snap = self.snapshot([self.PASS, self.build('1,0')], {'1,0': home})
        p.goals_for = lambda snapshot, **kw: []
        p.scoring_pairs = lambda snapshot, scores, goals: []
        tp.install_task_dedup()
        plan = p.Goal('colony@9,9', 'colony', '9,9')
        with mock.patch.dict(tp._guide, {'target_mine': True}), mock.patch.object(tp, 'setup_places', return_value=0), \
                mock.patch.object(tp, '_part', return_value=True):
            p.goals_for(snap)
            goals = [plan]
            p.scoring_pairs(snap, self.scores(2), goals)
            roots = p.interleave_families([p.Goal('root-1', 'root', first=1)], lambda g: 'Build')
            self.assertEqual(([g.name for g in goals], roots), (['target-mine@1,0', 'colony@9,9'], []))
        with mock.patch.dict(tp._guide), mock.patch.object(tp, 'setup_places', return_value=0):
            tp._guide.pop('target_mine', None)
            p.goals_for(snap)
            goals = [plan]
            p.scoring_pairs(snap, self.scores(2), goals)
            self.assertEqual(goals, [plan])                                          # off by default

    def test_factory_sets_target_mine(self):
        name = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_'
                'fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2')
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base:
            tp._guide.pop('target_mine', None)
            self.assertIs(getattr(tp, name + '_targetmine')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['target_mine'], True)


class FormerQicTests(unittest.TestCase):
    """former_qic (user 2026-12-02, E462): a BalTaks Gaiaformer not spent on an asteroid counts 1 QIC per later round, an unused one 1 QIC now."""
    QIC = 7/1.5

    @staticmethod
    def state(round_=1, *, total=1, deployed=0, in_area=0, spent=0, passed=False, faction='BalTaks'):
        player = {'faction': faction, 'gaiaformers_total': total, 'gaiaformers_deployed': deployed,
                  'gaiaformers_in_gaia_area': in_area, 'passed': passed, 'resources': {'spent_gaia_formers': spent, 'qic': 0}}
        return {'round': round_, 'players': [player]}

    def value(self, state):
        return tp.former_qic_value(state, state['players'][0])

    def test_other_factions_get_nothing(self):
        self.assertEqual(self.value(self.state(faction='Terrans', total=3)), 0.0)

    def test_unused_former_is_five_later_rounds_and_one_now(self):
        self.assertAlmostEqual(self.value(self.state(1)), 6*self.QIC)

    def test_round_zero_counts_exactly_six_rounds(self):
        self.assertAlmostEqual(self.value(self.state(0)), 6*self.QIC)

    def test_converting_changes_nothing(self):
        import guide_value as gv
        before = self.state(2)
        after = self.state(2, in_area=1)
        after['players'][0]['resources']['qic'] = 1
        total = lambda s: self.value(s) + gv.materials(s, {'qic': s['players'][0]['resources']['qic']})
        self.assertAlmostEqual(total(before), total(after))

    def test_deployed_former_loses_only_the_current_round(self):
        self.assertAlmostEqual(self.value(self.state(1, deployed=1)), 5*self.QIC)

    def test_spent_former_loses_every_round(self):
        self.assertEqual(self.value(self.state(1, total=1, spent=1)), 0.0)
        self.assertAlmostEqual(self.value(self.state(1, total=3, spent=1)), 2*6*self.QIC)

    def test_passed_player_gets_no_current_round_qic(self):
        self.assertAlmostEqual(self.value(self.state(1, passed=True)), 5*self.QIC)

    def test_guide_potential_adds_it_before_the_last_round_only(self):
        import copy
        from faction_teachers.profiles import profiles
        snapshot = next(s for _, s in play(rounds=1) if s['state']['round'] == 1)
        state = copy.deepcopy(snapshot['state'])
        player = state['players'][0]
        player['faction'] = 'BalTaks'
        player['gaiaformers_total'] = max(1, player['gaiaformers_total'])
        home = profiles()[snapshot['state']['players'][0]['faction']].home
        with mock.patch.dict(tp._guide):
            tp._guide['former_qic'] = False
            off = tp.guide_potential(state, 0, home=home)
            tp._guide['former_qic'] = True
            on = tp.guide_potential(state, 0, home=home)
            self.assertAlmostEqual(on - off, tp.former_qic_value(state, player))
            self.assertGreater(on - off, 0)
            state['round'] = 6
            tp._guide['endgame_prices'] = True
            tp._guide['former_qic'] = False
            off = tp.guide_potential(state, 0, home=home)
            tp._guide['former_qic'] = True
            self.assertEqual(tp.guide_potential(state, 0, home=home), off)

    def test_station_gain_counts_station_level_buildings(self):
        import copy
        import guide_value as gv
        from faction_teachers.profiles import profiles
        snapshot = next(s for _, s in play(rounds=1) if s['state']['round'] == 1)
        state = copy.deepcopy(snapshot['state'])
        state['players'][0]['structures'] = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'TradingStation', 'hex': '1,0'}]
        mines = copy.deepcopy(state)
        mines['players'][0]['structures'] = [{'kind': 'Mine', 'hex': '0,0'}, {'kind': 'Mine', 'hex': '1,0'}]
        home = profiles()[state['players'][0]['faction']].home
        with mock.patch.dict(tp._guide):
            for rnd, r6 in ((1, None), (6, None), (6, 11.0)):
                state['round'] = mines['round'] = rnd
                tp._guide['station_gain'] = None
                tp._guide['station_gain_r6'] = None
                off, off_mines = tp.guide_potential(state, 0, home=home), tp.guide_potential(mines, 0, home=home)
                tp._guide['station_gain'] = 1.9
                tp._guide['station_gain_r6'] = r6
                on, on_mines = tp.guide_potential(state, 0, home=home), tp.guide_potential(mines, 0, home=home)
                self.assertAlmostEqual(on - off, gv.to_vp(state, 13.5))
                self.assertAlmostEqual(on_mines, off_mines)

    def test_station_gain_dict_per_round(self):
        import guide_value as gv
        with mock.patch.dict(tp._guide):
            tp._guide['station_gain'] = {2: -6.4, 3: -3.7}
            tp._guide['station_gain_r6'] = None
            self.assertEqual(tp.station_value({'round': 1}), 0.0)
            self.assertEqual(tp.station_value({'round': 6}), 0.0)
            self.assertAlmostEqual(tp.station_value({'round': 3}), -3.7 + 3*gv.CHARGE['credits'] + 2*gv.CHARGE['ore'])
            tp._guide['station_gain_r6'] = 1.5
            self.assertAlmostEqual(tp.station_value({'round': 6}), 1.5 + (3+2)/3*gv.CHARGES_PER_VP[6])
            self.assertAlmostEqual(tp.station_value({'round': 2}), -6.4 + 3*gv.CHARGE['credits'] + 2*gv.CHARGE['ore'])

    def test_factory_sets_former_qic(self):
        name = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_'
                'fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine')
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base:
            tp._guide.pop('former_qic', None)
            self.assertIs(getattr(tp, name + '_formerqic')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['former_qic'], True)


class FedTsFirstTests(unittest.TestCase):
    """fed_ts_first (E468, federation-mix-design.md rule A): a trading station before the declaration when it ties up
    fewer buildings and mines without more satellites. Shapes are those of lab 154 BalTaks round 4."""
    HEXES = ('0,0', '1,0', '3,0', '5,0')

    def setUp(self):
        guide = mock.patch.dict(tp._guide, {'fed_ts_first': True})
        guide.start()
        self.addCleanup(guide.stop)
        prune = mock.patch.object(tp, '_menu_fed_out', return_value=set())
        self.prune = prune.start()
        self.addCleanup(prune.stop)
        for store in (tp._fed_ts_memo, tp._fed_scores):
            store.clear()
            self.addCleanup(store.clear)

    @staticmethod
    def fed(hexes, satellites):
        return {'action': {'type': 'FormFederation', 'hexes': list(hexes), 'satellite_hexes': ['s']*satellites}}

    def snapshot(self, *, federated=(), faction='BalTaks', upgrade=True):
        kinds = ({'Academy': 'Qic'}, 'Mine', 'Mine', 'Mine')
        player = {'faction': faction, 'structures': [{'hex': h, 'kind': k} for h, k in zip(self.HEXES, kinds)],
                  'federated_hexes': list(federated), 'resources': {'ore': 3, 'credits': 10}}
        cands = [self.fed(self.HEXES, 4), {'action': {'type': 'Pass'}}, {'action': {'type': 'ResearchAdvance'}}]
        if upgrade:
            cands.append({'action': {'type': 'Upgrade', 'coord': '1,0', 'to': 'TradingStation'}})
        return {'player': 0, 'decision_id': 1, 'candidates': cands,
                'state': {'round': 4, 'phase': {'ActionPhase': {}}, 'players': [player]}}

    def run_rule(self, snap, after, scores=None):
        sub = {'player': 0, 'candidates': after, 'state': {'players': [{
            **snap['state']['players'][0], 'resources': {'ore': 1, 'credits': 7}}]}}
        scores = scores or [(9.0, 'fed'), (1.0, 'pass'), (5.0, 'research'), (2.0, 'up')][:len(snap['candidates'])]
        with mock.patch.object(tp, '_after_upgrade', return_value=sub) as fork:
            return scores, tp.fed_ts_first_scores(object(), snap, scores), fork

    def test_upgrade_leads_and_federation_and_pass_are_blocked(self):
        from current_actions.conservation import blocked
        snap = self.snapshot()
        tp._fed_scores[id(snap)] = [(9.0, 'fed'), (1.0, 'pass'), (5.0, 'research'), (2.0, 'up')]
        scores, out, _ = self.run_rule(snap, [self.fed(self.HEXES[:3], 2)])
        self.assertTrue(blocked(out[0]) and blocked(out[1]))
        self.assertEqual(out[2], scores[2])
        self.assertGreater(out[3][0], out[2][0])
        self.assertTrue(blocked(tp._fed_scores[id(snap)][0]))          # federation-N goals see the block
        self.assertEqual(scores[0], (9.0, 'fed'))                      # input untouched

    def test_no_gain_changes_nothing(self):
        for after in ([self.fed(self.HEXES, 2)],                       # as many buildings
                      [self.fed(self.HEXES[:3], 5)],                   # more satellites
                      []):
            tp._fed_ts_memo.clear()
            scores, out, _ = self.run_rule(self.snapshot(), after)
            self.assertIs(out, scores)

    def two(self, after, ore=4, rnd=4, on=True, second_fed=False):
        """(index picked, upgrades the engine was asked for) when one trading station frees nothing and the second gives `after`."""
        snap = self.snapshot()
        snap['state']['round'] = rnd
        snap['candidates'].append({'action': {'type': 'Upgrade', 'coord': '3,0', 'to': 'TradingStation'}})
        player = {**snap['state']['players'][0], 'resources': {'ore': ore-2, 'credits': 7}}
        mid = {'player': 0, 'decision_id': 2, 'candidates': snap['candidates'], 'state': {'round': rnd, 'players': [player]}}
        asked = []

        def after_upgrade(env, s, index, satellites):
            asked.append(s['decision_id'])
            return {**mid, 'candidates': after if s['decision_id'] == 2 else []}
        env = mock.Mock(snapshot_json=lambda: json.dumps(mid))
        tp._fed_ts_memo.clear()
        with mock.patch.dict(tp._guide, {'fed_ts_two': on}), mock.patch.object(tp, '_after_upgrade', side_effect=after_upgrade), \
                mock.patch('gaia_rl.Environment.from_state_json', return_value=env), \
                mock.patch.object(tp, '_two_federations', return_value=second_fed):
            return tp.fed_ts_first_index(object(), snap, [(9.0, 'fed'), (1.0, 'pass'), (5.0, 'r'), (2.0, 'up'), (2.0, 'up')]), asked.count(2)

    def test_two_trading_stations(self):
        small, one_less = [self.fed(self.HEXES[:2], 2)], [self.fed(self.HEXES[:3], 2)]
        self.assertIn(self.two(small)[0], (3, 4))                      # two buildings freed
        self.assertIsNone(self.two(one_less)[0])                       # one building for two upgrades
        self.assertIn(self.two(one_less, second_fed=True)[0], (3, 4))  # the rest makes a second federation
        self.assertEqual(self.two(small, ore=3), (None, 0))            # the second is not payable
        self.assertEqual(self.two(small, rnd=6), (None, 0))
        self.assertEqual(self.two(small, on=False), (None, 0))

    def spare(self, after, held, rnd=4, on=True, tokens=()):
        """Index picked when the upgrade gives `after`; held = {satellites: power the next federation holds outside}."""
        snap = self.snapshot()
        snap['state']['round'] = rnd
        snap['state']['players'][0]['federation_tokens'] = list(tokens)
        sub = {'player': 0, 'candidates': after, 'state': {'players': [{**snap['state']['players'][0], 'resources': {'ore': 1, 'credits': 7}}]}}
        tp._fed_ts_memo.clear()
        with mock.patch.dict(tp._guide, {'fed_ts_spare': on, 'fed_ts_two': False}), mock.patch.object(tp, '_after_upgrade', return_value=sub), \
                mock.patch.object(tp, '_fed_spare_power', side_effect=lambda state, player, hexes, satellites: held[len(satellites)]):
            return tp.fed_ts_first_index(object(), snap, [(9.0, 'fed'), (1.0, 'pass'), (5.0, 'r'), (2.0, 'up')])

    def test_fewer_satellites_and_more_left_outside(self):
        same = [self.fed(self.HEXES, 2)]                               # as many buildings, 2 satellites instead of 4 (157 Firaks)
        self.assertEqual(self.spare(same, {4: 1, 2: 3}), 3)
        self.assertIsNone(self.spare(same, {4: 3, 2: 3}))              # nothing more left for the next one
        self.assertIsNone(self.spare([self.fed(self.HEXES, 4)], {4: 1}))
        self.assertIsNone(self.spare([self.fed((*self.HEXES, '7,0'), 2)], {4: 1, 2: 3}))    # one building more
        self.assertIsNone(self.spare(same, {4: 1, 2: 3}, rnd=6))
        self.assertIsNone(self.spare(same, {4: 1, 2: 3}, on=False))
        self.assertIsNone(self.spare(same, {4: 1, 2: 3}, tokens=(1, 2)))                    # this is the third
        self.prune.return_value = {0}
        self.assertIsNone(self.spare(same, {4: 1, 2: 3}))

    def test_spare_power_leaves_out_what_touches_the_federation(self):
        board = {'hexes': {f'{q},0': {} for q in range(9)}}
        player = {'faction': 'Firaks', 'structures': [{'hex': h, 'kind': 'TradingStation'} for h in ('0,0', '1,0', '3,0', '5,0')]}
        seen = []
        with mock.patch.object(tp, '_fed_next', side_effect=lambda *a: seen.append(a) or (4, 1, 5)):
            self.assertEqual(tp._fed_spare_power({'board': board}, player, ['0,0'], []), 4)
            self.assertEqual(tp._fed_spare_power({'board': board}, player, ['0,0', '3,0'], ['4,0']), 0)
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0][2:], ({'3,0': 2, '5,0': 2}, tp.FED_SITE_SATELLITES, 1))
        self.assertEqual(seen[0][1]['federated_hexes'], ['0,0'])

    def test_factory_sets_fed_ts_spare(self):
        name = next(n for n in dir(tp) if n.endswith('_tsonward_labtwo'))
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value='teacher') as base:
            tp._guide.pop('fed_ts_spare', None)
            self.assertEqual(getattr(tp, name+'_tsspare')(5, x=1), 'teacher')
            base.assert_called_once_with(5, x=1)
            self.assertIs(tp._guide['fed_ts_spare'], True)

    def test_a_federation_the_pruning_drops_does_not_count(self):
        self.prune.return_value = {0}
        scores, out, _ = self.run_rule(self.snapshot(), [self.fed(self.HEXES[:3], 2)])
        self.assertIs(out, scores)

    def test_off_ivits_no_upgrade_or_blocked_federation(self):
        from current_actions.conservation import BLOCKED, PREFIX
        better = [self.fed(self.HEXES[:3], 2)]
        for snap in (self.snapshot(faction='Ivits'), self.snapshot(upgrade=False)):
            scores, out, fork = self.run_rule(snap, better)
            self.assertIs(out, scores)
            fork.assert_not_called()
        blocked_fed = [(BLOCKED, PREFIX+'fed'),(1.0, 'pass'), (5.0, 'research'), (2.0, 'up')]
        self.assertIs(self.run_rule(self.snapshot(), better, blocked_fed)[1], blocked_fed)
        tp._guide['fed_ts_first'] = False
        scores, out, _ = self.run_rule(self.snapshot(), better)
        self.assertIs(out, scores)

    def test_same_position_is_remembered(self):
        better = [self.fed(self.HEXES[:3], 2)]
        _, first, _ = self.run_rule(self.snapshot(), better)
        _, second, fork = self.run_rule(self.snapshot(), better)
        fork.assert_not_called()
        self.assertEqual(first, second)

    def test_another_opponent_position_is_checked_again(self):
        def with_opponent(coord):
            snap = self.snapshot()
            snap['state']['board'] = {'hexes': {coord: {'structures': [{'owner': 1, 'kind': 'Mine'}]}}}
            snap['state']['players'].append({'faction': 'Xenos', 'structures': [{'hex': coord, 'kind': 'Mine'}]})
            return snap
        scores, out, _ = self.run_rule(with_opponent('9,9'), [self.fed(self.HEXES[:3], 2)])
        self.assertIsNot(out, scores)
        scores, out, fork = self.run_rule(with_opponent('2,0'), [])      # the link is taken: no better federation
        fork.assert_called()
        self.assertIs(out, scores)

    def test_factory_sets_the_switch(self):
        name = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_'
                'fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic')
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel), \
                mock.patch.object(tp, '_wrap_rank') as wrap:
            tp._guide.pop('fed_ts_first', None)
            self.assertIs(getattr(tp, name + '_tsfirst')('seed'), sentinel)
            self.assertIs(tp._guide['fed_ts_first'], True)
            wrap.assert_called_once_with('_fed_ts_first', tp.fed_ts_first_scores)


class FedSeedTests(unittest.TestCase):
    """fed_seed (E470, E475, federation-mix-design.md): before the first federation the move that brings it nearest is compared."""
    BASE = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_'
            'fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst')
    PASS = {'type': 'Pass'}

    def setUp(self):        # the amounts below are written for 2 tokens left; 3 while more federations come: FormTokensTests
        patch = mock.patch.object(tp, 'FED_TOKENS_LEFT_MORE', 2)
        patch.start()
        self.addCleanup(patch.stop)

    def snap(self, actions, mines=('0,0', '0,1', '6,0'), kinds=None, tokens=2, **kw):
        snap = TargetMineTests.snapshot(actions, {}, mines=mines, faction='Firaks', **kw)
        player = snap['state']['players'][0]
        player['resources']['power'] = {'bowl1': tokens, 'bowl2': 0, 'bowl3': 0, 'gaia_bowl': 0, 'gaia_forming': 0}
        snap['state']['research_board'] = {'federation_tokens': [3]}      # reward +2 tokens: the limit is every token held
        for s in player['structures']:
            s['kind'] = (kinds or {}).get(s['hex'], 'Mine')
        return snap

    @staticmethod
    def build(coord, kind='Build'):
        return {'type': kind, 'coord': coord}

    @staticmethod
    def scores(n):
        return [(float(10-i), 'x') for i in range(n)]

    def pick(self, actions, scores=None, **kw):
        return tp.fed_seed_index(self.snap(actions, **kw), scores or self.scores(len(actions)))

    def test_mine_that_joins_the_stronger_group_beats_a_higher_ranked_one_near_the_weaker(self):
        acts = [self.PASS, self.build('5,0'), self.build('2,0')]       # 0,0 + 0,1 hold 2 power; 6,0 is 5 satellites away
        self.assertEqual(self.pick(acts), 2)

    def test_the_satellites_of_the_whole_federation_count_not_the_gap(self):
        far = [self.PASS, self.build('4,0')]                           # 3 satellites in one gap
        self.assertEqual(self.pick(far, mines=('0,0', '0,1'), tokens=3), 1)
        self.assertIsNone(self.pick(far, mines=('0,0', '0,1'), tokens=2))
        chain = ('0,0', '2,0', '4,0')                                  # every gap 1, the fourth mine needs a third satellite
        self.assertIsNone(self.pick([self.PASS, self.build('6,0')], mines=chain, tokens=2))

    def test_equal_power_takes_fewer_satellites_then_the_rank(self):
        acts = [self.PASS, self.build('0,3'), self.build('1,0'), self.build('0,2')]
        self.assertEqual(self.pick(acts, mines=('0,0', '0,1')), 2)                   # touching: no satellite
        same = [self.PASS, self.build('1,0'), self.build('0,2')]
        self.assertEqual(self.pick(same, mines=('0,0', '0,1')), 1)
        self.assertEqual(self.pick(same, [(9.0, 'x'), (1.0, 'x'), (2.0, 'x')], mines=('0,0', '0,1')), 2)

    def test_trading_station_upgrade(self):
        up = {'type': 'Upgrade', 'coord': '0,0', 'to': 'TradingStation'}
        self.assertEqual(self.pick([self.PASS, self.build('2,0'), up]), 2)           # +1 power without a satellite
        full = dict(mines=('0,0', '0,1', '0,2'), kinds={'0,0': 'TradingStation', '0,1': 'TradingStation'})
        third = {'type': 'Upgrade', 'coord': '0,2', 'to': 'TradingStation'}
        with mock.patch.object(tp, '_part', side_effect=lambda player, name: name == 'fed_plan'):
            self.assertIsNone(self.pick([self.PASS, third], **full))                 # two two-power buildings already
        lab = {'type': 'Upgrade', 'coord': '0,0', 'to': 'ResearchLab'}
        self.assertIsNone(self.pick([self.PASS, lab]))
        outside = {'type': 'Upgrade', 'coord': '6,0', 'to': 'TradingStation'}        # 2 power alone, as 0,0 + 0,1 hold now
        self.assertIsNone(self.pick([self.PASS, outside]))

    def test_satellite_limit(self):
        def limit(round_=3, supply=(3,), **power):
            state = {'round': round_, 'research_board': {'federation_tokens': list(supply)}}
            return tp._fed_token_limit(state, {'resources': {'power': power}})
        capped = tp._fed_satellite_limit({'round': 3, 'research_board': {'federation_tokens': [3]}},
                                         {'resources': {'power': {'bowl1': 4, 'bowl2': 1, 'bowl3': 1}}})
        self.assertEqual(capped, 4)                                                  # owner cap, first federation (E733)
        self.assertEqual(limit(bowl1=4, bowl2=1, bowl3=1), 6)                        # 2 left from the reward
        self.assertEqual(limit(bowl1=4, bowl2=1, bowl3=1, supply=(1, 2)), 4)         # no token reward in the supply
        self.assertEqual(limit(bowl1=1, gaia_forming=5), 6)                          # back from the Gaia area
        self.assertEqual(limit(round_=6, bowl1=1, gaia_forming=5, supply=()), 1)     # round 6: what is there, nothing left
        self.assertEqual(limit(bowl1=1, supply=()), 0)

    def test_blocked_candidate_is_skipped(self):
        from current_actions.conservation import BLOCKED, PREFIX
        acts = [self.PASS, self.build('2,0'), self.build('1,2')]
        self.assertEqual(self.pick(acts, [(1.0, 'x'), (BLOCKED, PREFIX+'x'), (0.5, 'x')]), 2)

    def test_none_for_ivits_federated_other_phase_and_a_group_of_seven(self):
        acts = [self.PASS, self.build('2,0')]
        snap = self.snap(acts)
        snap['state']['players'][0]['faction'] = 'Ivits'
        self.assertIsNone(tp.fed_seed_index(snap, self.scores(2)))
        snap = self.snap(acts)
        snap['state']['players'][0]['federated_hexes'] = ['0,0']
        self.assertIsNone(tp.fed_seed_index(snap, self.scores(2)))
        snap = self.snap(acts)
        snap['state']['phase'] = {'Setup': {}}
        self.assertIsNone(tp.fed_seed_index(snap, self.scores(2)))
        seven = tuple(f'0,{r}' for r in range(7))
        self.assertIsNone(self.pick([self.PASS, self.build('2,0')], mines=seven))

    def test_slot_goes_before_the_plan_and_not_when_current_or_a_federation_leads(self):
        from four_factions.preparation import Goal
        snap = self.snap([self.PASS, self.build('2,0'), {'type': 'FormFederation'}])
        plan = Goal('colony@9,9', 'colony', '9,9')
        goals = [plan]
        tp.fed_seed_slot(snap, self.scores(3), goals)
        self.assertEqual(goals, [Goal('fed-seed@2,0', 'root', first=1), plan])
        same = [plan]                                                                 # already the current choice
        tp.fed_seed_slot(snap, [(1.0, 'x'), (9.0, 'x'), (0.0, 'x')], same)
        self.assertEqual(same, [plan])
        fed = [Goal('federation-2', 'root', first=2), plan]
        tp.fed_seed_slot(snap, self.scores(3), fed)
        self.assertEqual(len(fed), 2)
        mine = Goal('target-mine@9,9', 'root', first=0)
        behind = [mine, plan]
        tp.fed_seed_slot(snap, self.scores(3), behind)
        self.assertEqual([g.name for g in behind], ['target-mine@9,9', 'fed-seed@2,0', 'colony@9,9'])

    def test_firaks_twilight_slot_goes_first_and_only_under_its_conditions(self):
        from current_actions.conservation import BLOCKED, PREFIX
        from four_factions.preparation import Goal
        twilight = {'type': 'ExploreSpaceship', 'ship': 'Twilight'}
        actions = [self.PASS, self.build('2,0'), twilight]
        plan = Goal('colony@9,9', 'colony', '9,9')

        def snap(faction='Firaks', round_=1, kinds=('TradingStation',), acts=actions):
            return {'player': 0, 'candidates': [{'action': a} for a in acts],
                    'state': {'round': round_, 'phase': {'ActionPhase': {}},
                              'players': [{'faction': faction,
                                           'structures': [{'hex': f'{n},0', 'kind': k} for n, k in enumerate(kinds)]}]}}

        def run(snapshot, scores=None, flag=True):
            goals = [plan]
            with mock.patch.dict(tp._guide, {'firaks_twilight': flag}):
                tp.firaks_twilight_slot(snapshot, scores or self.scores(len(snapshot['candidates'])), goals)
            return goals
        self.assertEqual(run(snap()), [Goal('firaks-twilight', 'root', first=2), plan])
        self.assertEqual(run(snap(), flag=False), [plan])
        self.assertEqual(run(snap(round_=2)), [plan])
        self.assertEqual(run(snap(faction='Gleens')), [plan])
        self.assertEqual(run(snap(kinds=('TradingStation', 'ResearchLab'))), [plan])
        self.assertEqual(run(snap(kinds=('Academy', 'TradingStation'))), [plan])
        self.assertEqual(run(snap(kinds=('Mine',))), [plan])
        self.assertEqual(run(snap(), [(3.0, 'x'), (2.0, 'x'), (BLOCKED, PREFIX+'x')]), [plan])     # blocked
        self.assertEqual(run(snap(acts=actions[:2])), [plan])                                       # absent
        self.assertEqual(run(snap(), [(1.0, 'x'), (2.0, 'x'), (9.0, 'x')]), [plan])                # the current choice

    def test_factory_sets_first_open_and_firaks_twilight(self):
        name = next(n for n in dir(tp) if n.endswith('_tsspare_pilab'))
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value='teacher') as base:
            tp._guide.pop('first_open', None)
            tp._guide.pop('firaks_twilight', None)
            self.assertEqual(getattr(tp, name+'_firstopen_twilight')(5, x=1), 'teacher')
            base.assert_called_once_with(5, x=1)
            self.assertIs(tp._guide['first_open'], True)
            self.assertIs(tp._guide['firaks_twilight'], True)

    def test_comparison_order_on_and_off(self):
        import four_factions.preparation as p
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        snap = self.snap([self.PASS, self.build('2,0')])
        p.goals_for = lambda snapshot, **kw: []
        p.scoring_pairs = lambda snapshot, scores, goals: []
        tp.install_task_dedup()
        plan = p.Goal('colony@9,9', 'colony', '9,9')
        with mock.patch.dict(tp._guide, {'fed_seed': True}), mock.patch.object(tp, 'setup_places', return_value=0), \
                mock.patch.object(tp, '_part', return_value=True):
            p.goals_for(snap)
            goals = [plan]
            p.scoring_pairs(snap, self.scores(2), goals)
            self.assertEqual([g.name for g in goals], ['fed-seed@2,0', 'colony@9,9'])
        with mock.patch.dict(tp._guide), mock.patch.object(tp, 'setup_places', return_value=0):
            tp._guide.pop('fed_seed', None)
            p.goals_for(snap)
            goals = [plan]
            p.scoring_pairs(snap, self.scores(2), goals)
            self.assertEqual(goals, [plan])                                           # off by default

    def test_factory_sets_fed_seed(self):
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, self.BASE, return_value=sentinel) as base:
            tp._guide.pop('fed_seed', None)
            self.assertIs(getattr(tp, self.BASE + '_fedseed')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['fed_seed'], True)

    def test_factories_set_form_tokens_and_fedreach_is_pass_through(self):
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, self.BASE + '_fedseed', return_value=sentinel):
            tp._guide.pop('fed_reach', None)
            self.assertIs(getattr(tp, self.BASE + '_fedseed_fedreach')('seed'), sentinel)     # E613: fedreach removed
            self.assertNotIn('fed_reach', tp._guide)
        with mock.patch.dict(tp._guide), mock.patch.object(tp, self.BASE + '_fedseed_fedreach', return_value=sentinel), \
                mock.patch.object(tp, '_wrap_rank') as wrap:
            tp._guide.pop('form_tokens', None)
            self.assertIs(getattr(tp, self.BASE + '_fedseed_fedreach_formtokens')('seed'), sentinel)
            self.assertIs(tp._guide['form_tokens'], True)
            self.assertEqual(wrap.call_count, 1)

    def progress(self, mines, tokens, **kw):
        state = self.snap([], mines=mines, tokens=tokens, **kw)['state']
        with mock.patch.dict(tp._guide, {'fed_progress3': 1.0, 'fed_absorb': False}), \
                mock.patch.object(tp, '_part', return_value=False):
            return tp.federation_progress(state, state['players'][0])

    def test_progress_ignores_fed_reach_flag(self):
        # E613: the fed_reach branch of federation_progress was removed (fed_next replaces it).
        one = tp.FED_PROGRESS_CHARGES/7/1.5                                                              # one power toward the token, in VP
        touching, apart = ('0,0', '0,1', '0,2'), ('0,0', '0,1', '7,0')
        self.assertAlmostEqual(self.progress(touching, 2), 3*one)
        self.assertAlmostEqual(self.progress(apart, 2), 3*one)                       # the distance does not count

    def test_fed_next_plans_every_federation_still_to_form(self):
        # E492 (user 2026-12-03 「둘째 세째 연방 계획도 다 맞춰」).
        import fed_reach
        row = [f'{q},0' for q in range(12)]
        power = {'0,0': 3, '2,0': 4, '4,0': 3, '6,0': 4, '9,0': 1}
        space = [h for h in row if h not in power]
        feds = fed_reach.plan(space, power, 9, 7, 3)
        self.assertEqual([f[:2] for f in feds], [(7, 1), (7, 1), (1, 0)])
        self.assertEqual(len(fed_reach.plan(space, power, 9, 7, 2)), 2)               # no more than still to form
        self.assertEqual([f[0] for f in fed_reach.plan(space, power, 1, 7, 3)], [7, 4])      # satellites are shared
        self.assertEqual(fed_reach.plan(space, {}, 9, 7, 3), [])

    def test_plan_caps_each_federation(self):
        # E691 (owner 2026-12-13): the first federation at most 3 satellites, later 5; `limit` stays the total.
        import fed_reach
        power = {'0,0': 3, '4,0': 4}
        space = [f'{q},0' for q in range(1, 4)]
        self.assertEqual([f[:2] for f in fed_reach.plan(space, power, 9, 7, 1, caps=(3, 5))], [(7, 3)])
        self.assertEqual([f[:2] for f in fed_reach.plan(space, power, 9, 7, 1, caps=(2, 5))], [(4, 0)])

    def test_plan_takes_the_buildings_its_satellites_touch(self):
        # Codex debate 1/1 (E492): the satellites 1,0 and 3,0 join the mine between them too.
        import fed_reach
        power = {'0,0': 3, '2,0': 1, '4,0': 4}
        feds = fed_reach.plan(['1,0', '3,0'], power, 9, 7, 3)
        self.assertEqual([(p, s, sorted(h), u) for p, s, h, u in feds], [(7, 2, sorted(power), ('1,0', '3,0'))])

    def test_planned_federations_do_not_touch(self):
        # Codex debate 1/1 (E492): the second federation's only way runs next to / over the first one's.
        import fed_reach
        power = {'0,0': 4, '3,0': 3, '0,2': 4, '2,2': 3}
        space = ['1,0', '2,0', '1,1', '2,1']             # the second pair alone needs 1,1 and 2,1, beside the first pair
        feds = fed_reach.plan(space, power, 9, 7, 3)
        self.assertEqual([f[0] >= 7 for f in feds], [True, False])     # two satellites each, but never both
        import random
        rng = random.Random(1)
        for _ in range(60):
            hexes = [f'{q},{r}' for q in range(7) for r in range(7)]
            own = {h: rng.choice((1, 2, 3, 4)) for h in rng.sample(hexes, 7)}
            space = [h for h in hexes if h not in own and rng.random() < .8]
            feds = fed_reach.plan(space, own, 6, 7, 3)
            self.assertLessEqual(sum(f[1] for f in feds), 6)
            parts = [set(f[2]) | set(f[3]) for f in feds]
            for k, (held, satellites, members, used) in enumerate(feds):
                self.assertEqual((held, satellites), (min(7, sum(own[h] for h in members)), len(used)))
                self.assertLessEqual(set(used), set(space))
                seen, todo = {members[0]}, [members[0]]                 # connected
                while todo:
                    new = [n for n in fed_reach.neighbors(todo.pop()) if n in parts[k] and n not in seen]
                    seen.update(new)
                    todo += new
                self.assertEqual(seen, parts[k])
                around = {n for h in parts[k] for n in fed_reach.neighbors(h)}
                self.assertFalse(around & (set(own) - set(members)))    # no own building beside it left out
                self.assertFalse(any(around & other for j, other in enumerate(parts) if j != k))

    def test_fed_site_blocks_places_no_second_federation_comes_from(self):
        # E494, lab 155 Itars row 130: formed 16 satellites away with a place 1 satellite away on offer.
        from current_actions.conservation import blocked
        form = lambda c: {'type': 'GaiaFormation', 'coord': c}
        acts = [self.PASS, self.build('5,0'), form('-6,0'), form('0,1'), form('2,3')]

        def run(acts, on=True, rnd=3, mines=('0,0', '3,0'), tokens=(1,), own=None):
            snap = self.snap(acts, mines=mines, tokens=3)
            snap['state']['round'] = rnd
            player = snap['state']['players'][0]
            player['federated_hexes'], player['federation_tokens'] = ['0,0'], list(tokens)
            hexes = snap['state']['board']['hexes']
            for a in acts:
                if a.get('coord'):
                    hexes[a['coord']] = {**hexes.get(a['coord'], {}), 'planet': {'planet_type': 'Transdim', 'owner': own}}
            with mock.patch.dict(tp._guide, {'fed_next': on}):
                return [i for i, s in enumerate(tp.fed_site_scores(None, snap, self.scores(len(acts)))) if blocked(s)]
        self.assertEqual(run(acts), [2, 3])                     # out of reach behind the old federation; beside it
        self.assertEqual(run(acts, on=False), [])
        self.assertEqual(run(acts, rnd=6), [])                  # round 6 is free
        self.assertEqual(run(acts, tokens=(1, 1, 1)), [])       # three formed
        self.assertEqual(run([self.PASS, form('-6,0')]), [])    # no place that can be joined: nothing is blocked
        self.assertEqual(run(acts, own=0), [])                  # our own formed planets
        self.assertEqual(run(acts, mines=('0,0',)), [3])        # nothing outside yet: only what the old one absorbs

    def test_fed_next_seed_after_the_first_federation(self):
        acts = [self.PASS, self.build('1,0'), self.build('6,1'), self.build('0,3')]
        snap = self.snap(acts, mines=('0,0', '6,0'), tokens=3)
        player = snap['state']['players'][0]
        player['federated_hexes'], player['federation_tokens'] = ['0,0'], [1]
        self.assertIsNone(tp.fed_seed_index(snap, self.scores(4)))                    # off: only the first federation
        with mock.patch.dict(tp._guide, {'fed_next': True}):
            self.assertEqual(tp.fed_seed_index(snap, self.scores(4)), 2)              # 1,0 would join the old federation
            player['federation_tokens'] = [1, 1, 1]
            self.assertIsNone(tp.fed_seed_index(snap, self.scores(4)))                # three formed

    # fed_refill (E498). Supply [3] = the 2-token reward is there; setUp: 2 tokens left after a federation.
    SEVEN = {'type': 'PowerAction', 'id': 7, 'coord': None}

    def refill(self, actions, bowls=(0, 0, 3), supply=(1,), rnd=3, credits=20, ore=0, formed=1, mines=('0,0', '3,0', '6,0')):
        snap = self.snap(actions, mines=mines)
        snap['state']['round'] = rnd
        snap['state']['research_board']['federation_tokens'] = list(supply)
        player = snap['state']['players'][0]
        player['federated_hexes'], player['federation_tokens'] = ['0,0'], [1]*formed
        player['resources'].update(power=dict(zip(('bowl1', 'bowl2', 'bowl3'), bowls)), credits=credits, ore=ore, knowledge=0, qic=0)
        return snap

    def test_fed_refill_counts_satellites_and_the_reward(self):
        # strong: 7 power outside with 2 satellites, 2 tokens to be left; 3,0 and 6,0 alone make no federation: 5 satellites
        strong = ('0,0',) + tuple(f'3,{r}' for r in range(4)) + tuple(f'6,{r}' for r in range(3))
        def short(on=True, **kw):
            snap = self.refill([self.PASS], **kw)
            with mock.patch.dict(tp._guide, {'fed_next': on}):
                return tp._fed_refill_short(snap['state'], snap['state']['players'][0])
        self.assertTrue(short(mines=strong))                        # 2 + 2 > 3
        self.assertFalse(short(mines=strong, bowls=(1, 0, 3)))
        self.assertTrue(short(bowls=(3, 0, 3)))                     # 5 + 2 > 6
        self.assertFalse(short(bowls=(4, 0, 3)))
        self.assertTrue(short(supply=(3,)))                         # the 2-token reward is not counted on
        self.assertFalse(short(on=False))
        self.assertFalse(short(formed=3))
        self.assertTrue(short(mines=('0,0',)))                      # nothing outside yet: 5 satellites too
        self.assertFalse(short(mines=('0,0',), rnd=6))
        self.assertFalse(short(rnd=6, bowls=(1, 0, 0)))             # round 6: these two make no federation
        self.assertTrue(short(rnd=6, bowls=(1, 0, 0), mines=strong))
        self.assertFalse(short(rnd=6, bowls=(2, 0, 0), mines=strong))

    def test_fed_refill_keeps_the_three_power(self):
        from current_actions.conservation import blocked
        free = lambda n: {'type': 'FreeAction', 'kind': 'PowerToCredit', 'count': n}

        def run(acts=(self.PASS, free(1), free(2)), on=True, **kw):
            snap = self.refill(list(acts), **kw)
            with mock.patch.dict(tp._guide, {'fed_next': on}):
                return [i for i, s in enumerate(tp.fed_refill_scores(None, snap, self.scores(len(acts)))) if blocked(s)]
        self.assertEqual(run(), [1, 2])
        self.assertEqual(run(on=False), [])
        self.assertEqual(run(formed=3), [])                         # not short
        self.assertEqual(run(bowls=(0, 0, 2)), [])                  # 2 tokens never make 3 power
        self.assertEqual(run(bowls=(0, 2, 1)), [1, 2])              # still gathering
        self.assertEqual(run(credits=1, ore=1), [2])                # one credit short of a mine
        self.assertEqual(run(credits=1, ore=0), [1, 2])             # no ore for it either
        with mock.patch.object(tp, '_fed_refill_short', return_value=True):
            self.assertEqual(run(bowls=(0, 0, 4)), [2])             # the fourth is spare
            self.assertEqual(run(rnd=6), [])                        # round 6, action taken
            self.assertEqual(run((self.PASS, free(1), self.SEVEN), rnd=6), [1])

    def test_fed_refill_slot(self):
        from four_factions.preparation import Goal
        from current_actions.conservation import BLOCKED, PREFIX
        plan = Goal('colony@9,9', 'colony', '9,9')

        def run(goals, scores=None, root=None, **kw):
            snap, goals = self.refill([self.PASS, self.SEVEN, {'type': 'FormFederation'}], **kw), list(goals)
            with mock.patch.dict(tp._guide, {'fed_next': True}), mock.patch.object(tp, '_credit_root', [root]):
                tp.fed_refill_slot(snap, scores or self.scores(3), goals)
                return [g.name for g in goals], tp._credit_root[0]
        self.assertEqual(run([plan]), (['fed-refill', 'colony@9,9'], None))
        self.assertEqual(run([]), (['fed-refill'], None))
        self.assertEqual(run([plan], bowls=(4, 0, 3)), (['colony@9,9'], None))                        # not short
        self.assertEqual(run([plan], [(1.0, 'x'), (9.0, 'x'), (0.0, 'x')]), (['colony@9,9'], None))   # the current choice
        self.assertEqual(run([plan], [(1.0, 'x'), (BLOCKED, PREFIX+'x'), (0.0, 'x')]), (['colony@9,9'], None))
        seed = Goal('fed-seed@1,1', 'root', first=0)
        self.assertEqual(run([seed]), (['fed-seed@1,1'], 1))
        self.assertEqual(run([seed], root=5), (['fed-seed@1,1'], 5))
        self.assertEqual(run([Goal('federation-2', 'root', first=2)]), (['federation-2'], 1))

    # pass_alt (E501): candidates 0 · 1 = passes, 2 = conversion, 3 = mine 2,0, 4 = mine 3,3
    def pass_alt(self, values=(0.0, -1.0, -2.0, -9.0, -7.0), goals=(), paired=(), shut=(), on=True, rnd=3):
        import four_factions.preparation as p
        from current_actions.conservation import BLOCKED, PREFIX
        for name in ('goals_for', 'interleave_families', 'scoring_pairs'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        acts = [{'type': 'Pass', 'booster_id': 1}, {'type': 'Pass', 'booster_id': 2},
                {'type': 'FreeAction', 'kind': 'OreToCredit', 'count': 1}, self.build('2,0'), self.build('3,3')]
        snap = self.snap(acts)
        snap['state']['round'] = rnd
        scores = [(BLOCKED, PREFIX+'x') if i in shut else (v, 'x') for i, v in enumerate(values)]
        p.goals_for = lambda snapshot, **kw: []
        p.scoring_pairs = lambda snapshot, scores, goals: list(paired)
        tp.install_task_dedup()
        with mock.patch.dict(tp._guide, {'pass_alt': on, 'fed_seed': False, 'fed_next': False, 'target_mine': False,
                                         'credit_paths': False}), mock.patch.object(tp, 'setup_places', return_value=0):
            p.goals_for(snap)
            plans = list(goals)+[p.Goal(f'plan@{c}', 'colony', c, first=0) for c in ('8,8', '9,9')]     # plans that start with the pass
            p.scoring_pairs(snap, scores, plans)
            top = p.best_index(scores, range(len(scores)))
            roots = [p.Goal(f'root-{i}', 'root', first=i) for i in sorted(range(len(scores)), key=lambda i: -scores[i][0])
                     if i not in shut and i != top]
            result = [g.first for g in p.interleave_families(roots, lambda g: acts[g.first]['type'])]
            self.assertIsNone(tp._pass_alt[0])
            return result

    def test_pass_alt_gives_the_best_other_move_a_place(self):
        from four_factions.preparation import Goal
        self.assertEqual(self.pass_alt(), [4, 1, 2, 3])
        self.assertEqual(self.pass_alt(on=False), [1, 2, 4, 3])                                 # off by default
        self.assertEqual(self.pass_alt(shut=(4,)), [3, 1, 2])
        self.assertEqual(self.pass_alt(shut=(3, 4)), [1, 2])                                    # passes and conversions only
        self.assertEqual(self.pass_alt((0.0, -1.0, -2.0, -9.0, -1003.0)), [3, 1, 2, 4])         # held move stays away
        self.assertEqual(self.pass_alt((0.0, -5.0, -2.0, -9.0, -7.0)), [2, 1, 4, 3])            # a conversion is compared
        self.assertEqual(self.pass_alt((0.0, -1.0, -2.0, -9.0, 7.0))[0], 0)                     # the current choice is a mine
        self.assertEqual(self.pass_alt(goals=[Goal('fed-seed@2,0', 'root', first=3)]), [1, 2, 4, 3])  # a mine is compared
        self.assertEqual(self.pass_alt(paired=[Goal('pair', 'root', first=3)]), [1, 2, 4, 3])

    def test_pass_alt_reads_the_first_move_of_a_plan(self):
        import four_factions.preparation as p
        plan = p.Goal('colony@2,0', 'colony', '2,0')
        with mock.patch.object(p, 'achieved', return_value=False), mock.patch.object(p, 'viable', return_value=True):
            with mock.patch.object(p, 'predicate_for', return_value=lambda a: a.get('coord') == '2,0'):
                self.assertEqual(self.pass_alt(goals=[plan])[0], 1)                             # the plan builds it now
                self.assertEqual(self.pass_alt(goals=[plan], shut=(2, 3))[0], 4)                # blocked: the plan starts with the pass
            with mock.patch.object(p, 'predicate_for', return_value=lambda a: False):
                self.assertEqual(self.pass_alt(goals=[plan], shut=(2,))[0], 4)
                self.assertEqual(self.pass_alt(goals=[plan])[0], 1)                             # may start with the conversion: not known
        with mock.patch.object(p, 'viable', return_value=False):
            self.assertEqual(self.pass_alt(goals=[plan])[0], 4)                                 # given up: the pass, conversion or not
        self.assertEqual(self.pass_alt(rnd=1)[0], 1)                                            # opening plans choose their own first move

    def test_factory_sets_pass_alt(self):
        name = next(n for n in dir(tp) if n.endswith('_creditpaths_fednext'))
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value='teacher') as base:
            tp._guide.pop('pass_alt', None)
            self.assertEqual(getattr(tp, name+'_passalt')(5, x=1), 'teacher')
            base.assert_called_once_with(5, x=1)
            self.assertTrue(tp._guide['pass_alt'])

    def test_fed_seed_cheap_prefers_a_mine_without_terraforming_ore(self):
        from economy.teacher import RING
        home = tp_home('Firaks')
        acts = [self.PASS, self.build('1,0', 'RoundBoosterTerraformBuild'), self.build('2,0', 'RoundBoosterTerraformBuild')]
        snap = self.snap(acts, mines=('0,0', '0,1'))
        planets = snap['state']['board']['hexes']
        planets['1,0']['planet'] = {'planet_type': ring_step(home, 2)}                  # touching, but one step more than the booster gives
        planets['2,0']['planet'] = {'planet_type': ring_step(home, 1)}
        player = snap['state']['players'][0]
        self.assertEqual([tp._terraform_ore(snap['state'], player, a) for a in acts[1:]], [3, 0])
        self.assertEqual(tp._terraform_ore(snap['state'], player, {'type': 'PowerAction', 'id': 2, 'coord': '1,0'}), 0)      # two steps
        self.assertEqual(tp._terraform_ore(snap['state'], player, {'type': 'PowerAction', 'id': 6, 'coord': '1,0'}), 3)      # one
        with mock.patch.dict(tp._guide, {'fed_seed_cheap': False}):
            self.assertEqual(tp.fed_seed_index(snap, self.scores(3)), 1)
        with mock.patch.dict(tp._guide, {'fed_seed_cheap': True}):
            self.assertEqual(tp.fed_seed_index(snap, self.scores(3)), 2)
            planets['2,0']['planet'] = {'planet_type': ring_step(home, 2)}              # none without ore: as before
            self.assertEqual(tp.fed_seed_index(snap, self.scores(3)), 1)
            planets['2,0']['planet'] = {'planet_type': home}                            # the booster's step would be wasted there
            self.assertEqual(tp.fed_seed_index(snap, self.scores(3)), 1)
            snap['candidates'].append({'action': self.build('2,0')})                    # the plain mine is fine
            self.assertEqual(tp.fed_seed_index(snap, self.scores(4)), 3)

    def ts_onward(self, ore, income=1, rnd=2, on=True, faction='Itars', acts=None, scores=None, completes=False, **kw):
        """Blocked candidates: [pass, 0,0 -> trading station, lab on 0,1, Rebellion trading station on 6,0]."""
        from current_actions.conservation import blocked
        acts = acts or [self.PASS, {'type': 'Upgrade', 'coord': '0,0', 'to': 'TradingStation'},
                        {'type': 'Upgrade', 'coord': '0,1', 'to': 'ResearchLab'}, {'type': 'RebellionFreeTradingStation', 'coord': '6,0'}]
        snap = self.snap(acts, round_=rnd, **kw)
        snap['state']['players'][0].update(faction=faction)
        snap['state']['players'][0]['resources']['ore'] = ore
        with mock.patch.dict(tp._guide, {'ts_onward': on}), mock.patch('four_factions.value.production', return_value=[income]+[0]*6), \
                mock.patch.object(tp, '_ts_completes_federation', return_value=completes):
            out = tp.ts_onward_scores(None, snap, scores or self.scores(len(acts)))
        return [i for i, s in enumerate(out) if blocked(s)]

    def test_ts_onward_needs_the_ore_of_the_lab_next_round(self):
        self.assertEqual(self.ts_onward(2), [1, 3])                                     # 156 Itars row75: 2 - 2 + 1 = 1
        self.assertEqual(self.ts_onward(3), [1])                                        # the Rebellion one costs 1 ore
        self.assertEqual(self.ts_onward(4), [])
        self.assertEqual(self.ts_onward(2, income=3), [])
        three = {'0,1': 'ResearchLab', '1,1': 'ResearchLab', '2,2': 'ResearchLab'}
        self.assertEqual(self.ts_onward(4, mines=('0,0', '6,0', *three), kinds=three), [1])     # three labs: the institute's 4 ore

    def test_ts_onward_at_most_two_stations(self):
        two = {'1,1': 'TradingStation', '2,2': 'TradingStation'}
        self.assertEqual(self.ts_onward(9, mines=('0,0', '6,0', *two), kinds=two), [1, 3])
        self.assertEqual(self.ts_onward(9, mines=('0,0', '6,0', '1,1'), kinds={'1,1': 'TradingStation'}), [])

    def test_ts_onward_exceptions(self):
        self.assertEqual(self.ts_onward(2, rnd=4), [])
        self.assertEqual(self.ts_onward(2, on=False), [])
        self.assertEqual(self.ts_onward(2, faction='Bescods'), [])
        self.assertEqual(self.ts_onward(2, completes=True), [])
        first = [(1.0, 'x'), (9.0, 'fed_ts_first: trading station before the federation'), (1.0, 'x'), (1.0, 'x')]
        self.assertEqual(self.ts_onward(2, scores=first), [3])
        self.assertEqual(self.ts_onward(2, acts=[{'type': 'Upgrade', 'coord': '0,0', 'to': 'TradingStation'}]), [])     # never the whole menu

    def test_ts_completes_federation(self):
        def completes(mines, tokens, coord='0,0', federated=()):
            state = self.snap([self.PASS], mines=mines, tokens=tokens)['state']
            state['players'][0]['federated_hexes'] = list(federated)
            return tp._ts_completes_federation(state, state['players'][0], coord)
        six = tuple(f'0,{r}' for r in range(6))
        self.assertTrue(completes(six, 2))                                              # 5 mines + trading station = 7
        self.assertFalse(completes(six[:5], 2))
        self.assertFalse(completes(six, 2, federated=('0,0',)))
        self.assertFalse(completes(six[:5]+('0,7',), 1))                                # two satellites, one token

    def test_factory_sets_ts_onward(self):
        name = next(n for n in dir(tp) if n.endswith('_fednext_passalt'))
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value='teacher') as base, \
                mock.patch.object(tp, '_wrap_rank') as wrap:
            self.assertEqual(getattr(tp, name+'_tsonward')(5, x=1), 'teacher')
            base.assert_called_once_with(5, x=1)
            self.assertEqual([c.args for c in wrap.call_args_list], [
                ('_start_spread', tp.start_spread_scores), ('_ts_onward', tp.ts_onward_scores), ('_burn_short', tp.burn_short_scores),
                ('_charge_tie', tp.charge_tie_scores)])
            self.assertTrue(all(tp._guide[k] for k in ('ts_onward', 'fed_seed_cheap', 'burn_short', 'charge_tie', 'keep_two',
                                                       'start_spread', 'fed_ts_two')))

    def pi_after_lab(self, rnd=1, on=True, faction='Firaks', kinds=None, **kw):
        """Blocked candidates: [pass, 0,0 -> institute, 0,1 -> trading station, 6,0 -> institute as a dict]."""
        from current_actions.conservation import blocked
        acts = [self.PASS, {'type': 'Upgrade', 'coord': '0,0', 'to': 'PlanetaryInstitute'},
                {'type': 'Upgrade', 'coord': '0,1', 'to': 'TradingStation'}, {'type': 'Upgrade', 'coord': '6,0', 'to': {'PlanetaryInstitute': None}}]
        snap = self.snap(acts, round_=rnd, kinds=kinds, **kw)
        snap['state']['players'][0].update(faction=faction)
        with mock.patch.dict(tp._guide, {'pi_after_lab': on}):
            out = tp.pi_after_lab_scores(None, snap, self.scores(len(acts)))
        return [i for i, s in enumerate(out) if blocked(s)], out

    def test_pi_after_lab_blocks_the_round_1_institute_without_a_lab(self):
        blocked, out = self.pi_after_lab()
        self.assertEqual(blocked, [1, 3])
        self.assertEqual([out[0], out[2]], [(10.0, 'x'), (8.0, 'x')])

    def test_pi_after_lab_open_with_a_lab_or_an_academy(self):
        self.assertEqual(self.pi_after_lab(kinds={'0,1': 'ResearchLab'})[0], [])
        self.assertEqual(self.pi_after_lab(kinds={'0,1': 'Academy'})[0], [])
        self.assertEqual(self.pi_after_lab(kinds={'0,1': {'Academy': None}})[0], [])

    def test_pi_after_lab_exceptions(self):
        self.assertEqual(self.pi_after_lab(rnd=2)[0], [])
        self.assertEqual(self.pi_after_lab(faction='Itars')[0], [])
        blocked, out = self.pi_after_lab(on=False)
        self.assertEqual(blocked, [])
        self.assertEqual(out, self.scores(4))

    def test_factory_sets_pi_after_lab(self):
        name = next(n for n in dir(tp) if n.endswith('_tsonward_labtwo_tsspare'))
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value='teacher') as base, \
                mock.patch.object(tp, '_wrap_rank') as wrap:
            tp._guide.pop('pi_after_lab', None)
            self.assertEqual(getattr(tp, name+'_pilab')(5, x=1), 'teacher')
            base.assert_called_once_with(5, x=1)
            wrap.assert_called_once_with('_pi_after_lab', tp.pi_after_lab_scores)
            self.assertIs(tp._guide['pi_after_lab'], True)

    def test_lab_two(self):
        import strategy_teacher as st
        def player(pid, kinds):
            return {'player_id': pid, 'structures': [{'kind': k} for k in kinds]}
        def snap(kinds):
            return {'player': 0, 'state': {'players': [player(0, kinds), player(1, ['ResearchLab'])]}}
        lab = {'type': 'Upgrade', 'to': 'ResearchLab'}
        twilight = {'type': 'TwilightFreeResearchLab'}
        station = {'type': 'Upgrade', 'to': 'TradingStation'}
        with mock.patch.object(st.StrategyTeacher, 'score', lambda self, snapshot, action: (40.0, 'why')):
            tp.install_lab_two()
            tp.install_lab_two()
            score = st.StrategyTeacher.score
            has_lab = snap(['Mine', 'ResearchLab'])
            self.assertEqual(score(None, has_lab, lab), (65.0, 'why'))
            self.assertEqual(score(None, has_lab, twilight), (65.0, 'why'))
            self.assertEqual(score(None, has_lab, station), (40.0, 'why'))
            self.assertEqual(score(None, has_lab, {'type': 'Pass'}), (40.0, 'why'))
            for kinds in (['Mine', 'TradingStation'], ['ResearchLab', 'ResearchLab']):      # the first lab and the third stay as they were
                for action in (lab, twilight, station, {'type': 'Pass'}):
                    self.assertEqual(score(None, snap(kinds), action), (40.0, 'why'))

    def test_lab_two_bases_are_those_of_the_old_score(self):
        import inspect
        import strategy_teacher as st
        source = inspect.getsource(inspect.unwrap(st.StrategyTeacher.score))
        self.assertIn(f"base = {tp.LAB_FIRST_BASE} if buildings['ResearchLab'] == 0 else {tp.LAB_LATER_BASE}", source)

    def test_factory_sets_lab_two(self):
        name = next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward'))
        with mock.patch.object(tp, name, return_value='teacher') as base, mock.patch.object(tp, 'install_lab_two') as install:
            self.assertEqual(getattr(tp, name+'_labtwo')(5, x=1), 'teacher')
            base.assert_called_once_with(5, x=1)
            install.assert_called_once_with()

    def test_start_spread(self):
        from current_actions.conservation import blocked

        def out(scores, near, own=('9,9',), faction='Itars', on=True):
            coords = ('a', 'b', 'c')
            snap = {'player': 0, 'state': {'players': [{'faction': faction, 'structures': [{'hex': h} for h in own]}]},
                    'candidates': [{'action': {'type': 'PlaceStartingStructure', 'coord': c}} for c in coords]}
            with mock.patch.dict(tp._guide, {'start_spread': on}), mock.patch.object(tp, '_future_opponent_sites', return_value=[]), \
                    mock.patch.object(tp, '_near_sites', side_effect=lambda s, a, c, sites: c == 'c' and c in near), \
                    mock.patch.object(tp, '_next_to_opponent', side_effect=lambda s, a, c: c != 'c' and c in near):
                return [i for i, s in enumerate(tp.start_spread_scores(None, snap, [(v, 'x') for v in scores])) if blocked(s)]
        near = {'9,9', 'a', 'c'}                                                        # ours, two places; b is away from everybody
        self.assertEqual(out((26.328886, 26.328671, 13.9), near), [0, 2])               # 146 Itars: a tie but for rounding
        self.assertEqual(out((26.53, 26.33, 13.9), near), [2])
        self.assertEqual(out((30.0, 26.33, 13.9), near), [2])                           # the better ranked place near one stays
        self.assertEqual(out((26.33, 26.33, 13.9), near-{'9,9'}), [])                   # ours is not near anybody yet
        self.assertEqual(out((26.33, 26.33, 13.9), near, own=()), [])                   # the first mine
        self.assertEqual(out((26.33, 26.33, 13.9), near | {'b'}), [])                   # no place away
        self.assertEqual(out((26.33, 26.33, 13.9), near, faction='Lantids'), [])
        self.assertEqual(out((26.33, 26.33, 13.9), near, on=False), [])

    def test_keep_two_compares_a_mine_for_every_faction_below_two(self):
        home = tp_home('Itars')

        def pick(rnd=3, mines=('0,0',), on=True):
            snap = TargetMineTests.snapshot([self.PASS, self.build('1,0')], {'1,0': home}, faction='Itars', gaia=0, round_=rnd, mines=mines)
            with mock.patch.dict(tp._guide, {'keep_two': on}):
                return tp.target_mine_index(snap, self.scores(2))
        self.assertEqual([pick(rnd=r) for r in (1, 2, 5, 6)], [None, 1, 1, None])
        self.assertEqual(pick(mines=('0,0', '0,1')), 1)                                 # E752: the mine count no longer limits it
        self.assertIsNone(pick(on=False))

    def test_every_faction_compares_a_mine_in_rounds_two_to_five(self):
        home = tp_home('Terrans')

        def pick(rnd):
            snap = TargetMineTests.snapshot([self.PASS, self.build('1,0')], {'1,0': home}, faction='Terrans', gaia=0,
                                            round_=rnd, mines=('0,0', '0,1', '0,2'))
            with mock.patch.dict(tp._guide, {'keep_two': True}):
                return tp.target_mine_index(snap, self.scores(2))
        self.assertEqual([pick(r) for r in (1, 3, 6)], [None, 1, None])

    class Forks:
        """fork(decision, i) returns the i-th prepared snapshot."""
        def __init__(self, after):
            self.after = after

        def fork(self, decision_id, index):
            return mock.Mock(snapshot_json=lambda: json.dumps(self.after[index]))

    def burn_short(self, tokens, need, faction='Firaks', rnd=3, on=True, opens=False):
        """Blocked candidates of [pass, burn 1, burn 2] when the next federation needs `need` tokens."""
        from current_actions.conservation import blocked
        acts = [self.PASS] + [{'type': 'FreeAction', 'kind': 'BurnPower', 'count': n} for n in (1, 2)]
        snap = self.snap(acts, round_=rnd)
        player = snap['state']['players'][0]
        player['faction'] = faction
        player['resources']['power'].update(bowl1=0, bowl2=tokens)
        seven = {'candidates': [{'action': {'type': 'PowerAction', 'id': 7}}] if opens else []}
        with mock.patch.dict(tp._guide, {'burn_short': on}), \
                mock.patch.object(tp, '_fed_refill_short', side_effect=lambda state, p: tp._power_tokens(p) < need):
            out = tp.burn_short_scores(self.Forks([None, seven, seven]), snap, self.scores(3))
        self.assertEqual(player['resources']['power']['bowl2'], tokens)                 # the snapshot is not touched
        return [i for i, s in enumerate(out) if blocked(s)]

    def test_burn_short(self):
        self.assertEqual(self.burn_short(5, 8), [1, 2])                                 # short already
        self.assertEqual(self.burn_short(9, 8), [2])                                    # only the burn that makes it short
        self.assertEqual(self.burn_short(10, 8), [])
        self.assertEqual(self.burn_short(5, 8, opens=True), [2])                        # burn 1, then 3 power -> 2 tokens
        self.assertEqual(self.burn_short(5, 8, on=False), [])
        self.assertEqual(self.burn_short(5, 8, faction='Itars'), [])                    # the burned tokens come back next round
        self.assertEqual(self.burn_short(5, 8, faction='Itars', rnd=6), [1, 2])

    def test_charge_tie(self):
        def first(yes, no=0.0, rnd=4, on=True, moves=True):
            snap = self.snap([{'type': 'ChargePower', 'accept': False}, {'type': 'ChargePower', 'accept': True}], round_=rnd)
            after = json.loads(json.dumps(snap))
            if moves:
                after['state']['players'][0]['resources']['power']['bowl2'] += 1
            scores = [(no, 'n'), (yes, 'y')]
            with mock.patch.dict(tp._guide, {'charge_tie': on}):
                out = tp.charge_tie_scores(self.Forks([None, after]), snap, scores)
            return max(range(2), key=lambda i: (out[i][0], -i))
        self.assertEqual(first(0.0), 1)
        self.assertEqual(first(-0.5), 0)                                                # costs more than it is worth
        self.assertEqual(first(0.0, rnd=6), 0)
        self.assertEqual(first(0.0, moves=False), 0)
        self.assertEqual(first(0.0, on=False), 0)

    def test_fed_only_orders_formed_then_held_then_the_old_value(self):
        # E504: ends = what each rollout reaches, the old value (30, 20, ...) only breaks ties
        import four_factions.preparation as p
        for name in ('rollout', 'leaf_value'):
            self.addCleanup(setattr, p, name, getattr(p, name))
        ends = {}

        def inner(env, snapshot, first, *args, **kwargs):
            state, old = ends[first]
            if state is None:
                return {'complete': False, 'value': None}
            return {'complete': True, 'value': p.leaf_value({'state': state}, 0, None)+old}
        inner._charge_r3 = True
        p.rollout, p.leaf_value = inner, lambda snapshot, actor, root_player: 0.0
        tp.install_fed_only()
        wrapped = p.rollout
        tp.install_fed_only()
        self.assertIs(p.rollout, wrapped)                           # once
        self.assertTrue(wrapped._charge_r3)                         # the marks of the wrappers below stay readable

        def end(tokens=(), mines=('0,0',), federated=()):
            state = self.snap([self.PASS], mines=mines, tokens=3)['state']
            state['players'][0].update(federation_tokens=list(tokens), federated_hexes=list(federated))
            return state
        ends.update({0: (end(), 300.0), 1: (end(mines=('0,0', '0,1')), 20.0), 2: (end((1,), federated=('0,0',)), -50.0),
                     3: (end(), 310.0), 4: (None, 0)})

        def run(rnd=3):
            return [p.rollout(None, {'state': {'round': rnd}}, i) for i in range(5)]
        rows = run()
        self.assertEqual([r['fed_only']['formed'] for r in rows[:4]], [0, 0, 1, 0])
        self.assertEqual([r['fed_only']['held'] for r in rows[:4]], [1, 2, 0, 1])
        self.assertEqual([r['fed_only']['old'] for r in rows[:4]], [300.0, 20.0, -50.0, 310.0])
        self.assertEqual(sorted(range(4), key=lambda i: -rows[i]['value']), [2, 1, 3, 0])
        self.assertEqual(rows[4], {'complete': False, 'value': None})
        last = run(6)                                               # the game ends: power held for later is worth nothing
        self.assertEqual([r['fed_only']['held'] for r in last[:4]], [0, 0, 0, 0])
        self.assertEqual(sorted(range(4), key=lambda i: -last[i]['value']), [2, 3, 0, 1])

    def test_factory_installs_fed_only(self):
        name = next(n for n in dir(tp) if n.endswith('_creditpaths_fednext'))
        with mock.patch.object(tp, name, return_value='teacher') as base, mock.patch.object(tp, 'install_fed_only') as install:
            self.assertEqual(getattr(tp, name+'_fedonly')(5, x=1), 'teacher')
            base.assert_called_once_with(5, x=1)
            install.assert_called_once_with()


class FormTokensTests(unittest.TestCase):
    """form_tokens (user 2026-12-03, E474): a Gaia formation leaves at least 2 power tokens in the bowls; instant ones are free."""
    ACTS = [{'type': 'GaiaFormation', 'coord': '1,0'}, {'type': 'RoundBoosterImmediateGaiaFormation', 'coord': '1,0'},
            {'type': 'TFMarsGaiaFormation', 'coord': '1,0'}, {'type': 'GleensGaiaFormation', 'coord': '1,0'}, {'type': 'Pass'}]

    def blocked(self, tokens, gaia, acts=None, on=True, brainstone=None, rnd=3):
        from current_actions.conservation import blocked
        acts = acts or self.ACTS
        player = {'research_tracks': {'gaia': gaia},
                  'resources': {'power': {'bowl1': 0, 'bowl2': tokens, 'bowl3': 0, 'gaia_forming': 9, 'brainstone': brainstone}}}
        snap = {'player': 0, 'state': {'players': [player], 'round': rnd},
                'candidates': [{'action': a} for a in acts]}
        with mock.patch.dict(tp._guide, {'form_tokens': on}):
            out = tp.form_tokens_scores(None, snap, [(1.0, 'x')]*len(acts))
        return [i for i, s in enumerate(out) if blocked(s)]

    def test_blocks_by_track_level_and_tokens_in_the_bowls(self):
        self.assertEqual(self.blocked(6, 1), [0, 3])        # 6 -> 0 (154 Firaks round 2)
        self.assertEqual(self.blocked(7, 2), [0, 3])
        self.assertEqual(self.blocked(8, 2), [])            # 8 -> 2
        self.assertEqual(self.blocked(5, 3), [0, 3])        # 5 -> 1
        self.assertEqual(self.blocked(5, 4), [])            # 5 -> 2
        self.assertEqual(self.blocked(4, 5), [0, 3])
        self.assertEqual(self.blocked(7, 1, brainstone='Area2'), [])
        self.assertEqual(self.blocked(7, 1, brainstone='Gaia'), [0, 3])

    def test_three_tokens_stay_while_more_federations_come(self):
        player = lambda n: {'faction': 'Terrans', 'structures': [], 'research_tracks': {'terraforming': 0},
                            'federation_tokens': [1]*n}
        self.assertEqual([tp._fed_tokens_left(player(n)) for n in range(4)], [3, 3, 2, 2])

    def test_round_6_blocks_every_token_formation(self):
        self.assertEqual(self.blocked(9, 4, rnd=6), [0, 3])     # enough tokens, but it never completes
        self.assertEqual(self.blocked(9, 4, rnd=5), [])
        self.assertEqual(self.blocked(9, 4, rnd=6, on=False), [])

    def test_off_and_never_the_whole_menu(self):
        self.assertEqual(self.blocked(6, 1, on=False), [])
        self.assertEqual(self.blocked(6, 1, acts=self.ACTS[:1]), [])

    def test_byfaction_guide_sets_form_tokens(self):
        sentinel = object()
        with mock.patch.dict(tp._guide), \
                mock.patch.object(tp, 'guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction', return_value=sentinel), \
                mock.patch.object(tp, '_wrap_rank') as wrap, mock.patch.object(tp, 'install_opening_only'), \
                mock.patch.object(tp, 'install_fixed_academy'):
            tp._guide.pop('form_tokens', None)
            self.assertIs(tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide('seed'), sentinel)
            self.assertIs(tp._guide['form_tokens'], True)
            wrap.assert_any_call('_form_tokens', tp.form_tokens_scores)


def tp_home(faction):
    """The ring planet with no terraforming step for `faction`."""
    from economy.teacher import RING
    return next(k for k in RING if tp._terraform_steps({}, {'faction': faction}, k) == 0)


def ring_step(home, n):
    from economy.teacher import RING
    return RING[(RING.index(home)+n) % 7]


class FedGatherTests(unittest.TestCase):
    """fed_gather (user 2026-11-30, N=3): a mine far from our buildings outside federations is dropped when a near one remains."""

    def test_gather3_factory_is_pass_through(self):
        name = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread'
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base:
            tp._guide.pop('fed_gather', None)
            self.assertIs(getattr(tp, name + '_gather3')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertNotIn('fed_gather', tp._guide)

    def test_factory_sets_fed_first_slot(self):
        name = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2'
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base:
            tp._guide.pop('fed_first_slot', None)
            self.assertIs(getattr(tp, name + '_fedfirst')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['fed_first_slot'], True)


class FedPlanUsableFormersTests(unittest.TestCase):
    """Owner 2026-12-16 (E749): a former sitting on a planet is not free for the federation plan."""

    @staticmethod
    def usable(deployed):
        player = {'faction': 'Terrans', 'gaiaformers_total': 1, 'gaiaformers_deployed': deployed,
                  'gaiaformers_in_gaia_area': 0, 'explored_ships': [], 'resources': {'spent_gaia_formers': 0}}
        return tp._fed_plan_usable({}, player, {'planet_type': 'Transdim'}, gaia_planned=False)

    def test_deployed_former_is_not_free(self):
        self.assertFalse(self.usable(1))

    def test_free_former_is_usable(self):
        self.assertTrue(self.usable(0))


class PruneMineGaiaTests(unittest.TestCase):
    """P4 drops a mine on a natural Gaia planet without a QIC; a planet we formed pays no QIC (rulebook p.11)."""

    @staticmethod
    def check(owner, faction='Ambas'):
        state = {'board': {'hexes': {'3,3': {'planet': {'planet_type': 'Gaia', 'owner': owner}}}}}
        player = {'player_id': 0, 'faction': faction, 'structures': [], 'resources': {'qic': 0}}
        return tp._prune_mine(state, player, {'type': 'Build', 'coord': '3,3'})

    def test_own_formed_gaia_planet_kept_without_qic(self):
        self.assertIs(self.check(0), False)

    def test_natural_gaia_planet_dropped_without_qic(self):
        self.assertIs(self.check(None), True)

    def test_opponent_owned_or_gleens_natural_unchanged(self):
        self.assertIs(self.check(1), True)
        self.assertIs(self.check(None, 'Gleens'), False)


class FedTokensTests(unittest.TestCase):
    """fed_tokens (user 2026-12-01, cycle 151d): the engine is a fake — FormFederation is legal from `legal_at`
    tokens and places `sats` satellites, `reward` tokens come back with the federation token."""

    def setUp(self):        # the amounts below are written for 2 tokens left; 3 while more federations come: FormTokensTests
        patch = mock.patch.object(tp, 'FED_TOKENS_LEFT_MORE', 2)
        patch.start()
        self.addCleanup(patch.stop)

    class FakeEnv:
        def __init__(self, tokens, ore, legal_at, sats, reward=0, fed_sats=0, plain=False):
            self.plain = plain
            self.tokens, self.ore, self.legal_at, self.sats, self.reward = tokens, ore, legal_at, sats, reward
            self.fed_sats = fed_sats

        def actions(self):
            out = [{'type': 'Pass', 'booster_id': 1}, {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 1}]
            out += [{'type': 'FreeAction', 'kind': 'OreToPower', 'count': n} for n in range(1, self.ore+1)]
            if self.tokens >= self.legal_at:
                fed = {'type': 'FormFederation', 'token': {'source': 'Supply', 'kind': 3 if self.reward else 2}}
                if self.fed_sats:
                    if self.plain:    # an unpruned federation with `sats` satellites besides the pruned one
                        out.append(dict(fed))
                    fed.update({'hexes': ['0,0', '1,0'], 'satellite_hexes': [f'{k},5' for k in range(self.fed_sats)]})
                out.append(fed)
            return out

        def snapshot_json(self):
            return json.dumps({'decision_id': 1, 'candidates': [{'action': a} for a in self.actions()]})

        def preview_state_json(self, decision_id, index):
            a = self.actions()[index]
            assert a['type'] == 'FormFederation'
            left = self.tokens - len(a.get('satellite_hexes', [None]*self.sats)) + self.reward
            return json.dumps({'players': [{'resources': {'power': {'bowl1': left, 'bowl2': 0, 'bowl3': 0}}}]})

        def fork(self, decision_id, index):
            a = self.actions()[index]
            assert a['type'] == 'FreeAction' and a['count'] == 1
            more = 1 if a['kind'] == 'OreToPower' else -1
            return type(self)(self.tokens+more, self.ore-max(0, more), self.legal_at, self.sats, self.reward, self.fed_sats,
                              self.plain)

    def check(self, tokens, ore, legal_at, sats, reward=0, rnd=3, flag=True, fed_sats=0, state_patch=None,
              plain=False):
        env = self.FakeEnv(tokens, ore, legal_at, sats, reward, fed_sats, plain)
        state = {'round': rnd, 'players': [{
            'faction': 'Firaks', 'structures': [{'kind': 'Mine', 'hex': f'{i},0'} for i in range(7)],
            'resources': {'ore': ore, 'power': {'bowl1': tokens, 'bowl2': 0, 'bowl3': 0}}}]}
        if state_patch:
            state['players'][0].update(state_patch)
        candidates = json.loads(env.snapshot_json())['candidates']
        fake = mock.Mock()
        fake.Environment.from_state_json = lambda *_: env
        tp._fed_tokens_cache.clear()
        with mock.patch.dict(tp._guide, {'fed_tokens': flag}), mock.patch.dict('sys.modules', {'gaia_rl': fake}):
            block, keep = tp._fed_tokens_out(state, 0, candidates)
        names = [f"{a['action'].get('kind', a['action']['type'])}{a['action'].get('count', '')}" for a in candidates]
        return {names[i] for i in block}, {names[i] for i in keep}

    def test_flag_off_changes_nothing(self):
        self.assertEqual(self.check(4, 2, 5, 3, flag=False), (set(), set()))

    def test_ore_kept_when_two_conversions_reach_a_federation_leaving_two(self):
        self.assertEqual(self.check(4, 2, 5, 4),({'BurnPower1'}, {'OreToPower1'}))    # 6 tokens - 4 sats = 2

    def test_ore_blocked_when_more_than_two_conversions_are_needed(self):
        self.assertEqual(self.check(4, 6, 7, 5), ({'BurnPower1'}, set()))              # 3 ore needed

    def test_ore_blocked_when_the_player_lacks_the_ore(self):
        self.assertEqual(self.check(4, 1, 5, 4), ({'BurnPower1'}, set()))

    def test_stops_once_a_federation_leaves_two(self):
        self.assertEqual(self.check(6, 2, 5, 4), ({'BurnPower1'}, set()))                  # a burn would leave 1

    def test_federation_leaving_fewer_than_two_is_blocked_reward_counts(self):
        self.assertEqual(self.check(5, 0, 5, 4), ({'BurnPower1', 'FormFederation'}, set()))
        self.assertEqual(self.check(5, 0, 5, 4, reward=2), ({'BurnPower1'}, set()))         # 5 - 4 + 2 = 3; not legal after a burn

    def test_burn_that_ends_the_federation_possible_now_is_blocked(self):
        # E500, 155 Xenos row 207
        self.assertEqual(self.check(8, 0, 7, 5), (set(), set()))                    # 7 - 5 = 2 still passes
        self.assertEqual(self.check(7, 0, 7, 5), ({'BurnPower1'}, set()))           # no longer legal at 6
        self.assertEqual(self.check(7, 0, 5, 5), ({'BurnPower1'}, set()))           # legal at 6, but leaves 1
        self.assertEqual(self.check(7, 0, 7, 5, rnd=6), ({'BurnPower1'}, set()))
        self.assertEqual(self.check(7, 0, 5, 5, rnd=6), (set(), set()))             # round 6: nothing has to be left

    def test_ore_opens_another_reward_when_only_the_token_reward_passes(self):
        # E499 (user 2026-12-03 「토큰 순서 2 3 1이 낫지 않나?」)
        class Both(self.FakeEnv):       # every federation with the 2-token reward (reward=2) and with another one
            def actions(self):
                out = super().actions()
                return out + [{**a, 'token': {'source': 'Supply', 'kind': 2}} for a in out if a['type'] == 'FormFederation']

            def preview_state_json(self, decision_id, index):
                left = self.tokens - self.sats + self.reward*(self.actions()[index]['token']['kind'] == 3)
                return json.dumps({'players': [{'resources': {'power': {'bowl1': left, 'bowl2': 0, 'bowl3': 0}}}]})
        with mock.patch.object(self, 'FakeEnv', Both):
            self.assertEqual(self.check(5, 1, 5, 4, reward=2), ({'BurnPower1', 'FormFederation'}, {'OreToPower1'}))  # 5 - 4 = 1, one ore more
            self.assertEqual(self.check(5, 0, 5, 4, reward=2), ({'BurnPower1', 'FormFederation'}, set()))            # no ore: the reward alone
            self.assertEqual(self.check(5, 3, 5, 6, reward=3), ({'BurnPower1', 'FormFederation'}, set()))            # three ore needed
            self.assertEqual(self.check(6, 2, 5, 4, reward=2), (set(), set()))                         # both pass: no ore

    def test_federation_cut_by_prune_does_not_count(self):
        # F5 (4+ satellites before round 6) drops the 4-satellite federation (6-4=2 left) while a 5-satellite one
        # (6-5=1 left) stays on the menu, so nothing passes; one ore makes the 5-satellite one leave 2
        self.assertEqual(self.check(6, 0, 5, 5, fed_sats=4, plain=True), ({'BurnPower1', 'FormFederation'}, set()))
        self.assertEqual(self.check(6, 1, 5, 5, fed_sats=4, plain=True),
                         ({'BurnPower1', 'FormFederation'}, {'OreToPower1'}))

    def test_federation_pruned_alone_is_restored_and_counts(self):
        # the menu restores a family it would empty (prune_indices), so a lone F5 federation stays and passes
        self.assertEqual(self.check(6, 2, 5, 4, fed_sats=4), ({'BurnPower1'}, set()))    # a burn would leave 1

    def test_power_tile_counts_toward_threshold(self):
        # 3 mines + institute = 3 + 3 = 6 < 7; the power-4 tile makes the institute 4, so 7 and the rule engages
        structures = [{'kind': 'Mine', 'hex': f'{i},0'} for i in range(3)] + [{'kind': 'PlanetaryInstitute', 'hex': '9,0'}]
        self.assertEqual(self.check(5, 0, 5, 4, state_patch={'structures': structures}), (set(), set()))
        self.assertEqual(self.check(5, 0, 5, 4, state_patch={'structures': structures, 'tech_tiles': [tp.BIG_POWER_TILE]}),
                         ({'BurnPower1', 'FormFederation'}, set()))

    def test_last_round_has_no_floor(self):
        self.assertEqual(self.check(5, 0, 5, 5, rnd=6), ({'BurnPower1'}, set()))           # the federation stays

    def test_factory_sets_fed_tokens(self):
        name = 'guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst'
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, name, return_value=sentinel) as base:
            tp._guide.pop('fed_tokens', None)
            self.assertIs(getattr(tp, name + '_fedtokens')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['fed_tokens'], True)


class NevlasPiKnowledgeTest(unittest.TestCase):
    def test_nevlas_pi_knowledge_ok(self):
        import owner_bans
        ok = owner_bans.nevlas_pi_knowledge_ok
        self.assertTrue(ok('Nevlas', False, 2, 2))
        self.assertFalse(ok('Nevlas', False, 2, 3))
        self.assertFalse(ok('Nevlas', False, 1, 2))
        self.assertTrue(ok('Nevlas', True, 3, 1))
        self.assertFalse(ok('Nevlas', True, 2, 2))
        self.assertFalse(ok('Nevlas', True, 4, 1))
        self.assertTrue(ok('Ambas', True, 0, 4))
        self.assertTrue(ok('Ambas', False, 0, 4))


class ShipQicTest(unittest.TestCase):
    def test_ship_qic_ok(self):
        import owner_bans
        self.assertFalse(owner_bans.ship_qic_ok(3, 0))
        self.assertTrue(owner_bans.ship_qic_ok(3, 2))
        self.assertTrue(owner_bans.ship_qic_ok(1, 1))
        self.assertIn('ExploreSpaceship', tp.SHIP_ENTRIES)


class ResourceBalanceTest(unittest.TestCase):
    """B1-1: credits count only up to 1.8 x (ore + next ore income)."""

    def test_balanced_materials(self):
        import guide_value as gv
        state = {'round': 2}
        self.assertAlmostEqual(gv.balanced_materials(state, {'credits': 15}, 1),
                               gv.materials(state, {'credits': 1.8}))
        self.assertAlmostEqual(gv.balanced_materials(state, {'ore': 5, 'credits': 6}, 0),
                               gv.materials(state, {'ore': 5, 'credits': 6}))
        self.assertAlmostEqual(gv.balanced_materials(state, {'credits': 15}, -3), 0)
        self.assertAlmostEqual(gv.balanced_materials(state, {'credits': 15}, 1, 3.0),
                               gv.materials(state, {'credits': 3.0}))

    def test_credit_ratio_by_stage(self):
        import guide_value as gv
        mine = {'kind': 'Mine'}
        self.assertAlmostEqual(gv.credit_ratio({'structures': [mine]}), 6.5/3)
        self.assertAlmostEqual(gv.credit_ratio({'structures': [mine, {'kind': 'TradingStation'}]}), 17.5/10)
        self.assertAlmostEqual(gv.credit_ratio({'structures': [mine, {'kind': 'TradingStation'},
                                                                {'kind': 'ResearchLab'}]}), 23.5/16)
        self.assertAlmostEqual(gv.credit_ratio({'structures': [{'kind': 'Mine'}]*8 + [{'kind': {'Academy': 'Science'}}]*2
                                                + [{'kind': 'TradingStation'}]*4 + [{'kind': 'ResearchLab'}]*3
                                                + [{'kind': 'PlanetaryInstitute'}]}), gv.ORE_CREDIT_RATIO)

    def test_flag_default_off(self):
        self.assertIn('resource_balance', tp._guide)
        if os.environ.get('GAIA_RESOURCE_BALANCE') != '1':
            self.assertFalse(tp._guide['resource_balance'])


class LeechAFlatTests(unittest.TestCase):
    """E866: leech_a replaces leech_value/lf_leech_value with a flat per-building count."""
    def state(self):
        mine = {'faction': 'Xenos', 'structures': [{'hex': '0,0', 'kind': 'TradingStation'}, {'hex': '1,0', 'kind': 'Mine'}, {'hex': '9,9', 'kind': 'Mine'}], 'resources': {'power': {'bowl1': 1, 'bowl2': 1, 'bowl3': 1}}}
        other = {'faction': 'Geodens', 'structures': [{'hex': '2,0', 'kind': 'Mine'}], 'resources': {'power': {'bowl1': 1, 'bowl2': 1, 'bowl3': 1}}}
        return {'round': 3, 'players': [mine, other]}

    def test_leech_a_flat_count(self):
        import guide_value as gv
        state = self.state()
        player = state['players'][0]
        saved = tp._guide.get('leech_a')
        self.addCleanup(tp._guide.__setitem__, 'leech_a', saved)
        tp._guide['leech_a'] = 0.0
        self.assertEqual(tp.leech_value(state, player), 0.0)
        self.assertEqual(tp.lf_leech_value(state, player), 0.0)
        tp._guide['leech_a'] = 1.0
        for fn in (tp.leech_value, tp.lf_leech_value):
            self.assertAlmostEqual(fn(state, player), gv.to_vp(state, 2.0))
