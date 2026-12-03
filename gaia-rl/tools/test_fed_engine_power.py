"""fed_engine_power (E531): the teacher's federation power against fed_plan.hex_power, which follows the engine."""
import unittest
from unittest import mock

import fast_teacher  # noqa: F401  (puts the teacher on the path)
import fed_plan
import fed_reach
import teacher_patches as tp

FACTORY = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_'
           'fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_'
           'tsonward_labtwo_tsspare_pilab')


def make(structures, planets=None, faction='Bescods', lost=None, federated=()):
    """planets: {hex: type or (type, is_gaia_formed)}"""
    empty = {'planet': None, 'structures': [], 'satellites': []}
    hexes = {f'{q},{r}': dict(empty) for q in range(-6, 13) for r in range(-6, 13)}
    for coord, kind in (planets or {}).items():
        kind, formed = kind if isinstance(kind, tuple) else (kind, False)
        hexes[coord] = {**empty, 'planet': {'planet_type': kind, 'owner': None, 'is_gaia_formed': formed}}
    for kind, coord in structures:
        hexes[coord] = {**hexes[coord], 'structures': [{'owner': 0, 'kind': kind}]}
    if lost:
        hexes[lost] = {**empty, 'planet': {'planet_type': 'LostPlanet', 'owner': 0, 'is_gaia_formed': False}, 'satellites': [0]}
    tracks = {k: 0 for k in ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')}
    player = {'player_id': 0, 'faction': faction, 'research_tracks': tracks, 'tech_tiles': [], 'covered_tech_tiles': [],
              'structures': [{'kind': k, 'hex': h} for k, h in structures], 'federated_hexes': list(federated),
              'federation_tokens': [], 'gray_federation_tokens': [], 'moweyds_power_ring_hexes': [],
              'resources': {'ore': 5, 'credits': 9, 'qic': 2, 'power': {'bowl1': 6, 'bowl2': 0, 'bowl3': 0}}}
    return {'player': 0, 'candidates': [],
            'state': {'round': 2, 'phase': {'ActionPhase': {}}, 'players': [player], 'final_scoring_tiles': [],
                      'research_board': {'federation_tokens': [3]},
                      'board': {'hexes': hexes, 'spaceship_tiles': {}, 'lost_planet': lost}}}


class FedEnginePowerTests(unittest.TestCase):
    GRAY = {'0,0': 'Titanium', '1,0': 'Titanium', '2,0': 'Terra', '3,0': ('Titanium', True)}
    GROUP = [('PlanetaryInstitute', '0,0'), ('Mine', '1,0'), ('TradingStation', '2,0'), ('Mine', '3,0')]

    def setUp(self):
        patch = mock.patch.dict(tp._guide, {'fed_engine_power': True, 'fed_plan': True, 'fed_group2': False, 'fed_absorb': True})
        patch.start()
        self.addCleanup(patch.stop)

    def powers(self, snap):
        state, player = snap['state'], snap['state']['players'][0]
        return {str(s['hex']): tp._fed_power(player, s, state) for s in tp._fed_buildings(state, player)}

    def test_equals_the_engine_formula(self):
        for faction in ('Bescods', 'Firaks'):
            for group in (self.GROUP, self.GROUP[1:]):      # with and without the institute
                for tiles in ([], [6]):
                    snap = make(group, self.GRAY, faction, lost='5,0')
                    state, player = snap['state'], snap['state']['players'][0]
                    player['tech_tiles'] = tiles
                    engine = {h: p for h in state['board']['hexes'] if (p := fed_plan.hex_power(state, player, h, False))}
                    self.assertEqual(self.powers(snap), engine)
        self.assertEqual(self.powers(make(self.GROUP, self.GRAY, lost='5,0')), {'0,0': 4, '1,0': 2, '2,0': 2, '3,0': 1, '5,0': 1})

    def test_off_by_default(self):
        tp._guide['fed_engine_power'] = False
        self.assertEqual(self.powers(make(self.GROUP, self.GRAY, lost='5,0')), {'0,0': 3, '1,0': 1, '2,0': 2, '3,0': 1})

    def test_lost_planet_of_another_player_does_not_count(self):
        snap = make(self.GROUP, self.GRAY, lost='5,0')
        snap['state']['board']['hexes']['5,0']['planet']['owner'] = 1
        self.assertNotIn('5,0', self.powers(snap))

    def test_lost_planet_mine_is_counted_once(self):
        snap = make([('Mine', '0,0')], lost='1,0')
        state, player = snap['state'], snap['state']['players'][0]
        self.assertEqual(tp._coming_mines(state, player, set()), [])            # it stands already
        self.assertEqual(tp.fed_only_leaf(state, player, False)['held'], 2)
        tp._guide['fed_engine_power'] = False
        self.assertEqual([m['hex'] for m in tp._coming_mines(state, player, set())], ['1,0'])       # as before

    def test_gray_mines_do_not_use_up_the_two_power_cap(self):
        hexes = ['0,0', '1,0', '2,0', '3,0']
        power = {'0,0': 2, '1,0': 2, '2,0': 2, '3,0': 1}
        self.assertEqual(fed_reach.front([], power, 2), ((0, 5),))
        self.assertEqual(fed_reach.front([], power, (2, frozenset({'1,0', '2,0'}))), ((0, 7),))
        # One gray mine and two trading stations elsewhere, beside a mine: 2 + 2 + 2 + 1.
        snap = make([('Mine', '0,0'), ('TradingStation', '1,0'), ('TradingStation', '2,0'), ('Mine', '3,0'),
                     ('PlanetaryInstitute', '10,10')], {'0,0': 'Titanium', **dict.fromkeys(hexes[1:], 'Terra')})
        state, player = snap['state'], snap['state']['players'][0]
        near = player['structures'][:4]
        self.assertEqual(tp._capped_components(state, player, near, True, 7), 7)
        self.assertEqual(tp._fed_next(state, player, {s['hex']: tp._fed_power(player, s, state) for s in near})[:2], (7, 0))

    def test_gray_trading_stations_and_labs_are_under_the_cap(self):
        # Codex debate 1/1 (E531): the cap is on the kind of building; a third one counts nothing, the strongest two do.
        for third in ('TradingStation', 'ResearchLab'):
            for types, held in ((('Titanium',)*3, 6), (('Terra', 'Titanium', 'Titanium'), 6), (('Titanium', 'Terra', 'Terra'), 5)):
                snap = make([('TradingStation', '0,0'), ('TradingStation', '1,0'), (third, '2,0'), ('PlanetaryInstitute', '10,10')],
                            dict(zip(('0,0', '1,0', '2,0'), types)))
                state, player = snap['state'], snap['state']['players'][0]
                near = player['structures'][:3]
                self.assertEqual(tp._capped_components(state, player, near, True, 7), held)
                power = {s['hex']: tp._fed_power(player, s, state) for s in near}
                self.assertEqual(tp._fed_next(state, player, power)[:2], (held, 0))

    def test_plan_does_not_make_a_third_trading_station_on_a_gray_planet(self):
        # 2 + 2 + gray mine 2 = 6: the gray mine as a third trading station is only the ts3 exception, a mine beside it is the plan.
        group = [('TradingStation', '0,0'), ('TradingStation', '1,0'), ('Mine', '2,0'), ('PlanetaryInstitute', '10,10')]
        planets = {'0,0': 'Terra', '1,0': 'Terra', '2,0': 'Titanium'}
        with mock.patch.object(tp, '_fed_plan_usable', return_value=True), mock.patch.object(tp, '_mine_cost', return_value={}):
            names = [g.name for g in tp.fed_plan_goals(make(group, planets, federated=['10,10']))]
            self.assertEqual(names, ['federation-plan-ts3'])
            names = [g.name for g in tp.fed_plan_goals(make(group, {**planets, '3,0': 'Terra'}, federated=['10,10']))]
            self.assertEqual(names, ['federation-plan-mines'])

    def test_plan_counts_a_gray_planet_as_two(self):
        # Institute 4 + mine 1 on our side: one gray mine is enough for 7, two other ones are needed.
        group = [('PlanetaryInstitute', '0,0'), ('Mine', '1,0')]
        with mock.patch.object(tp, '_fed_plan_usable', return_value=True), mock.patch.object(tp, '_mine_cost', return_value={}):
            for kind, steps in (('Titanium', 1), ('Terra', 2)):
                snap = make(group, {'0,0': 'Titanium', '1,0': 'Terra', '-1,0': kind, '0,-1': kind})
                plans = {g.name: g for g in tp.fed_plan_goals(snap)}
                self.assertEqual(len(plans['federation-plan-mines'].steps), steps)

    def test_plan_never_upgrades_the_lost_planet_mine(self):
        snap = make([('PlanetaryInstitute', '0,0'), ('TradingStation', '1,0')], {'2,0': 'Terra'}, 'Firaks', lost='0,1')
        with mock.patch.object(tp, '_fed_plan_usable', return_value=True), mock.patch.object(tp, '_mine_cost', return_value={}):
            goals = tp.fed_plan_goals(snap)
        self.assertEqual([[s.coord for s in g.steps] for g in goals], [['2,0']])        # 3 + 2 + 1, one mine missing

    def test_factory(self):
        sentinel = object()
        with mock.patch.dict(tp._guide), mock.patch.object(tp, FACTORY, return_value=sentinel) as base:
            tp._guide.pop('fed_engine_power', None)
            self.assertIs(getattr(tp, FACTORY+'_fedpower')('seed', x=1), sentinel)
            base.assert_called_once_with('seed', x=1)
            self.assertIs(tp._guide['fed_engine_power'], True)


if __name__ == '__main__':
    unittest.main()
