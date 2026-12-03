"""E486: the Itars institute tile order and opening_needs (uiqoo's required conditions per round-1 opening)."""
import unittest
from unittest import mock

import teacher_patches as tp

SLOTS = [2, 10, 6, 4, 9, 3, 8, 5, 7]          # terraforming, navigation, ai, gaia, economy, science, three free
FACTORY = next(n for n in dir(tp) if n.endswith('_formtokens_openingneeds'))


def planet(kind, owner=None):
    return {'planet': {'planet_type': kind, 'owner': owner}, 'structures': []}


def mine(coord):
    return {'kind': 'Mine', 'hex': coord}


def game(faction, hexes, mines=('0,0',), rivals=(), booster=None, actions=(), rival='Nevlas', **state):
    tracks = {t: 0 for t in ('terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science')}
    seat = lambda f, at: {'faction': f, 'research_tracks': dict(tracks), 'structures': [mine(c) for c in at], 'booster': None,
                          'tech_tiles': [], 'covered_tech_tiles': [],
                          'resources': {'ore': 4, 'credits': 15, 'knowledge': 3, 'qic': 1,
                                        'power': {'bowl1': 2, 'bowl2': 4, 'bowl3': 0}}}
    me = {**seat(faction, mines), 'booster': booster}
    return {'player': 0, 'candidates': [{'action': a} for a in actions or ({'type': 'Pass'},)],
            'state': {'round': 1, 'phase': {'ActionPhase': {}}, 'players': [me, seat(rival, rivals)],
                      'board': {'hexes': hexes}, 'research_board': {'tech_tile_slots': SLOTS}, **state}}


class ItarsAbility(unittest.TestCase):
    def order(self, round, short=False, rival='Nevlas', final=(), **tracks):
        s = game('Itars', {}, rival=rival, round=round, final_scoring_tiles=[{'condition': c} for c in final])
        player = s['state']['players'][0]
        player['research_tracks'].update(tracks)
        with mock.patch.object(tp, '_credits_short_next', return_value=short):
            return [set(g) for g in tp.itars_ability_order(s['state'], player)]

    def test_income_first_up_to_round_three(self):
        # state['round'] is the round that ended: 1 -> the tile of round 2, 2 -> round 3, 3 -> round 4
        self.assertEqual(self.order(1)[:2], [{2, 3}, {5}])
        self.assertEqual(self.order(2, short=True)[:3], [{3}, {2}, {5}])
        self.assertEqual(self.order(2, science=1)[:2], [{5}, {2, 3}])
        self.assertEqual(self.order(3), [{6}, {4}, {10}, {7}])

    def test_gaia_tile_by_mission_or_no_rival(self):
        late = [{6}, {8}, {4}, {10}, {7}]
        self.assertEqual(self.order(4, gaia=1), late)
        self.assertEqual(self.order(4, gaia=0), [{6}, {4}, {10}, {7}])
        self.assertEqual(self.order(4, gaia=3, rival='BalTaks'), [{6}, {4}, {10}, {7}])
        self.assertEqual(self.order(4, gaia=3, rival='BalTaks', final=['MostGaiaPlanets']), late)

    def test_free_mine_leads_only_on_a_new_two_step_type(self):
        from economy.teacher import RING
        home = tp._home_type({'faction': 'Itars'})
        at = RING.index(home)
        two, one = RING[(at+2) % 7], RING[(at+1) % 7]
        hexes = {'0,0': planet(home, 0), '1,0': planet(two), '2,0': planet(one), '3,0': planet(two, 0)}
        choice = lambda tile, coord=None: {'type': 'ItarsGaiaTechChoice', 'choice': {
            'kind': 'Standard', 'tile': tile, 'advance_track': None, 'bonus_build_coord': coord}}
        s = game('Itars', hexes, actions=(choice(6), choice(11, '1,0'), choice(11, '2,0')), round=3,
                 phase={'GaiaDecisionPending': {'queue': [], 'round': 3}})
        scores = [(5.0, 'a'), (3.0, 'b'), (9.0, 'c')]
        with mock.patch.object(tp, '_part', return_value=True):
            self.assertEqual([x[0] for x in tp.tile_prefs_scores(None, s, scores)], [5.0, 9.0, 3.0])
            s['state']['players'][0]['structures'].append(mine('3,0'))                  # the two-step type is held: tile 6
            self.assertEqual([x[0] for x in tp.tile_prefs_scores(None, s, scores)], [9.0, 3.0, 5.0])
            hexes['1,0'] = planet('ProtoPlanet')                                        # 3 steps, both free ones used
            self.assertEqual([x[0] for x in tp.tile_prefs_scores(None, s, scores)], [5.0, 9.0, 3.0])
            hexes['1,0'] = planet('Transdim')                                           # a formed planet uses none
            self.assertEqual([x[0] for x in tp.tile_prefs_scores(None, s, scores)], [9.0, 3.0, 5.0])


class Needs(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.dict(tp._guide, opening_needs=True)
        patch.start()
        self.addCleanup(patch.stop)

    def test_labels_and_boosters_exist(self):
        for faction, openings in tp.OPENING_NEEDS.items():
            known = {*tp.UIQOO_OPENINGS[faction], *tp.RESOLVED_OPENINGS.get(faction, ())}
            for label, needs in openings.items():
                self.assertIn(label, known | {'1RL+4M'}, faction)
                self.assertLessEqual(set(needs.get('boosters', ())), set(tp.BOOSTER_CHARGES))
                self.assertLessEqual(set(needs), {'boosters', 'cheap_ts', 'near_rival', 'near', 'tiles'})

    def test_booster_and_cheap_trading_stations(self):
        s = game('Firaks', {}, mines=('0,0', '5,0'), rivals=('0,2',), booster=8)
        self.assertEqual(tp.opening_need_missing(s, '1RL+1TS+2M'), ['cheap_ts'])
        s['state']['players'][1]['structures'].append(mine('5,2'))
        self.assertEqual(tp.opening_need_missing(s, '1RL+1TS+2M'), [])
        s['state']['players'][0]['booster'] = 11                       # 4 credits: none of the needed ones
        self.assertEqual(tp.opening_need_missing(s, '1RL+1TS+2M'), ['boosters'])
        self.assertEqual(tp.opening_need_missing(s, '1RL+2M'), [])     # no entry: nothing missing

    def test_near_planets_and_tile_tracks(self):
        s = game('Terrans', {'0,0': planet('Terra', 0), '2,0': planet('Transdim')})
        self.assertEqual(tp.opening_need_missing(s, '1PI+2M'), ['near'])            # within 1
        self.assertEqual(tp.opening_need_missing(s, '1RL+2M'), [])                  # within 2, charge-4 under navigation
        s['state']['research_board']['tech_tile_slots'] = [10, 2, 6, 4, 9, 3, 8, 5, 7]
        self.assertEqual(tp.opening_need_missing(s, '1RL+2M'), ['tiles'])
        s['state']['research_board']['tech_tile_slots'] = [8, 2, 6, 4, 9, 3, 10, 5, 7]
        self.assertEqual(tp.opening_need_missing(s, '1RL+2M'), [])                  # a free slot: any track

    def test_building_does_not_turn_a_need_unmet(self):
        home = tp._home_type({'faction': 'Gleens'})
        hexes = {'0,0': planet(home, 0), '9,0': planet(home, 0), '2,0': planet(home), '0,2': planet('Gaia'),
                 '-2,0': planet('Gaia'), '0,-2': planet('Gaia')}
        s = game('Gleens', hexes, mines=('0,0', '9,0'), booster=13)
        me = s['state']['players'][0]
        self.assertEqual(tp.opening_need_missing(s, '1TS+5M'), [])                  # exactly the four planets
        for coord in ('2,0', '0,2'):
            hexes[coord]['planet']['owner'] = 0
            hexes[coord]['structures'] = [{'owner': 0, 'kind': 'Mine'}]
            me['structures'].append(mine(coord))
            self.assertEqual(tp.opening_need_missing(s, '1TS+5M'), [])
            self.assertEqual(tp.guide_opening_labels('Gleens', s)[0], '1TS+5M')
        hexes['-2,0']['planet']['owner'] = 1                                        # a rival took one: really lost
        self.assertEqual(tp.opening_need_missing(s, '1TS+5M'), ['near'])

    def test_formation_and_spent_qic_keep_the_need(self):
        hexes = {'0,0': planet('Terra', 0), '5,0': planet('Terra', 0), '1,0': planet('Transdim'), '0,3': planet('Terra')}
        s = game('Terrans', hexes, mines=('0,0', '5,0'), rivals=('5,2', '0,5'), booster=8)
        self.assertEqual(tp.opening_need_missing(s, '1PI+1TS+2M'), [])              # cheap: 5,0 and 0,3 (3 away, one QIC)
        s['state']['players'][0]['resources']['qic'] = 0
        hexes['1,0']['planet']['owner'] = 0                                         # formed
        self.assertEqual(tp.opening_need_missing(s, '1PI+1TS+2M'), [])

    def test_unmet_openings_go_last_and_stay(self):
        s = game('Firaks', {}, mines=('0,0', '5,0'), booster=8)
        self.assertEqual(tp.guide_opening_labels('Firaks', s),
                         ('1RL+2M', '1RL+1TS+1M', '1RL+3M', '1PI+1TS', '1RL+1TS+2M'))
        with mock.patch.dict(tp._guide, opening_needs=False):
            self.assertEqual(tp.guide_opening_labels('Firaks', s), tp.UIQOO_OPENINGS['Firaks'])
        s['state']['players'][0]['booster'] = None                     # placements still open
        self.assertEqual(tp.guide_opening_labels('Firaks', s), tp.UIQOO_OPENINGS['Firaks'])

    def test_itars_order_stays_and_every_opening_feeds_the_booster(self):
        pick = tuple({'type': 'SelectStartingBooster', 'booster_id': b} for b in (11, 4))
        s = game('Itars', {}, actions=pick)
        self.assertEqual(tp.guide_opening_labels('Itars', s), tp.UIQOO_OPENINGS['Itars'])
        self.assertIn(4, tp.opening_needs_boosters(s))                 # the academy opening's charge-4 booster
        self.assertGreater(tp.booster_tier_key(s, 4), tp.booster_tier_key(s, 11))

    def test_booster_of_the_first_opening_that_can_be_made(self):
        pick = tuple({'type': 'SelectStartingBooster', 'booster_id': b} for b in (5, 13))
        s = game('HadschHallas', {}, actions=pick)                     # 1RL+4M needs 8, 9 or 12: none open
        self.assertEqual(tp.guide_opening_labels('HadschHallas', s)[0], '1AC+1M')
        self.assertEqual(tp.opening_needs_boosters(s), frozenset())

    def test_on_in_the_faction_guide_factory(self):
        self.assertTrue(callable(getattr(tp, FACTORY)))
        with mock.patch.dict(tp._guide, opening_needs=False), mock.patch.multiple(
                tp, guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction=mock.DEFAULT, _wrap_rank=mock.DEFAULT,
                install_opening_only=mock.DEFAULT, install_fixed_academy=mock.DEFAULT):
            self.assertFalse(tp._opening_needs_on(game('Firaks', {}, booster=8)))
            tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_byfaction_guide(1)
            self.assertTrue(tp._opening_needs_on(game('Firaks', {}, booster=8)))


if __name__ == '__main__':
    unittest.main()
