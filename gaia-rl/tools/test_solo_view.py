"""solo_view (E689): the faction rules tables and advanced_lead read no other seat; each predicate gives its no-opponent answer."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import advanced_lead
import baltaks_rules
import bescods_rules
import gleens_rules
import hadschhallas_rules
import itars_rules
import ivits_rules
import lantids_rules
import teacher_patches
import terrans_rules
import xenos_rules


def player(faction, gaia=0, hexes=(), passed=False):
    return {'faction': faction, 'research_tracks': {'gaia': gaia, 'navigation': 1}, 'passed': passed,
            'tech_tiles': [], 'covered_tech_tiles': [],
            'structures': [{'hex': h, 'owner': 0} for h in hexes]}


def state(*players, rnd=1, hexes=None):
    return {'players': list(players), 'round': rnd, 'board': {'hexes': hexes or {}}}


def transdim_cells(n):
    return {f'{q},0': {'planet': {'planet_type': 'Transdim', 'owner': None}, 'structures': []} for q in range(1, n + 1)}


class SoloBase(unittest.TestCase):
    def setUp(self):
        teacher_patches._guide.pop('solo_view', None)

    def tearDown(self):
        teacher_patches._guide.pop('solo_view', None)

    def solo(self, on=True):
        teacher_patches._guide['solo_view'] = on


class GaiaRivals(SoloBase):
    def check(self, fn, st, actor_arg, rival_answer, solo_answer=False):
        self.assertEqual(bool(fn(st, actor_arg)), rival_answer)
        self.solo()
        self.assertEqual(bool(fn(st, actor_arg)), solo_answer)

    def test_terrans(self):
        st = state(player('Terrans'), player('BalTaks'))
        self.check(terrans_rules.gaia_rival, st, st['players'][0], True)

    def test_terrans_tracks_follow(self):
        st = state(player('Terrans'), player('BalTaks'))
        self.assertEqual(terrans_rules.guide_tracks(st, st['players'][0]), terrans_rules.TRACKS_RIVAL)
        self.solo()
        self.assertNotEqual(terrans_rules.guide_tracks(st, st['players'][0]), terrans_rules.TRACKS_RIVAL)

    def test_xenos(self):
        st = state(player('Xenos'), player('Terrans'))
        self.check(xenos_rules.gaia_rival, st, 0, True)

    def test_itars(self):
        st = state(player('Itars'), player('BalTaks'))
        self.check(itars_rules.gaia_rival, st, st['players'][0], True)

    def test_gleens(self):
        st = state(player('Gleens'), player('Ivits'))
        self.check(gleens_rules.gaia_rival, st, 0, True)

    def test_baltaks(self):
        st = state(player('BalTaks'), player('Terrans'))
        self.check(baltaks_rules.gaia_rival, st, st['players'][0], True)

    def test_bescods(self):
        st = state(player('Bescods'), player('Gleens'))
        with mock.patch.object(teacher_patches, '_home_type', lambda p: 'Ice'):
            self.check(bescods_rules.grey_rival, st, 0, True)


class Leads(SoloBase):
    def test_xenos_gaia_lead_opponent_at_gaia(self):
        cells = transdim_cells(1)
        st = state(player('Xenos', hexes=('0,0',)), player('Gleens', gaia=1), hexes=cells)
        self.assertFalse(xenos_rules.gaia_lead(st, 0))
        self.solo()
        self.assertTrue(xenos_rules.gaia_lead(st, 0))

    def test_xenos_gaia_lead_keeps_transdim_check(self):
        st = state(player('Xenos', hexes=('0,0',)), player('Gleens', gaia=1), hexes={})
        self.solo()
        self.assertFalse(xenos_rules.gaia_lead(st, 0))

    def test_xenos_third_mine_pref(self):
        mine = player('Xenos', hexes=('0,0', '1,0'))
        rival = player('Terrans', hexes=('3,0',))
        st = state(mine, rival)
        with mock.patch.object(teacher_patches, '_home_type', lambda p: 'Swamp'):
            self.assertGreater(xenos_rules.third_mine_pref(st, 0, '2,0', 1.0), 1.0)
            self.solo()
            self.assertEqual(xenos_rules.third_mine_pref(st, 0, '2,0', 1.0), 1.0)

    def test_lantids_neighbour(self):
        cells = {'0,0': {'planet': None, 'structures': []}}
        st = state(player('Lantids', hexes=('0,0',)), player('Terrans', hexes=('1,0',)), hexes=cells)
        self.assertTrue(lantids_rules.neighbour(st, 0))
        self.solo()
        self.assertFalse(lantids_rules.neighbour(st, 0))

    def test_hadschhallas_gaia_ok(self):
        cells = transdim_cells(1)
        st = state(player('HadschHallas', hexes=('0,0',)), player('Terrans'), hexes=cells)
        self.assertFalse(hadschhallas_rules.gaia_ok(st, 0))
        self.solo()
        self.assertTrue(hadschhallas_rules.gaia_ok(st, 0))
        st_far = state(player('HadschHallas', hexes=('0,0',)), player('Terrans'), hexes={})
        self.assertFalse(hadschhallas_rules.gaia_ok(st_far, 0))

    def test_ivits_gaia_open(self):
        cells = transdim_cells(3)
        me = player('Ivits', hexes=('0,0',))
        me['research_tracks'] = {'navigation': 2}
        st = state(me, player('Terrans'), hexes=cells)
        with mock.patch.object(teacher_patches, '_reach', lambda p: 2):
            self.assertFalse(ivits_rules.gaia_open(st, me))
            self.solo()
            self.assertTrue(ivits_rules.gaia_open(st, me))
            st_few = state(me, player('Terrans'), hexes=transdim_cells(2))
            self.assertFalse(ivits_rules.gaia_open(st_few, me))

    def test_ivits_fed_turn_round_two_waits(self):
        st = state(player('Ivits'), player('Terrans', passed=True), rnd=2)
        self.assertTrue(ivits_rules._fed_turn(st))
        self.solo()
        self.assertFalse(ivits_rules._fed_turn(st))
        st3 = state(player('Ivits'), player('Terrans'), rnd=3)
        self.assertTrue(ivits_rules._fed_turn(st3))


class Terrans(SoloBase):
    def test_council_start_ok(self):
        st = state(player('Terrans', hexes=('0,0', '5,0')), player('Gleens'))
        with mock.patch.object(terrans_rules, '_planets_in_reach', lambda *a, **k: ['1,0', '2,0']), \
                mock.patch.object(teacher_patches, '_start_sites', lambda p: ['0,0', '5,0']), \
                mock.patch.object(teacher_patches, '_rival_near', lambda *a: True), \
                mock.patch.object(teacher_patches, '_bowl_tokens', lambda p: 20):
            self.assertTrue(terrans_rules.council_start_ok(st, 0))
            self.solo()
            self.assertFalse(terrans_rules.council_start_ok(st, 0))


class AdvancedLead(SoloBase):
    def test_opponents_empty(self):
        st = state(player('Xenos'), player('Ivits'))
        self.assertEqual(advanced_lead._opponents(st, 0), {'Ivits'})
        self.solo()
        self.assertEqual(advanced_lead._opponents(st, 0), set())

    def test_table_xenos_ivits_and_geodens_taklons(self):
        st = state(player('Xenos'), player('Ivits'))
        lead, _ = advanced_lead.table(st, 0, st['players'][0])
        self.assertNotIn(11, lead)
        self.solo()
        lead, _ = advanced_lead.table(st, 0, st['players'][0])
        self.assertIn(11, lead)
        st = state(player('Geodens'), player('Taklons'))
        self.solo()
        lead, avoid = advanced_lead.table(st, 0, st['players'][0])
        self.assertIn(19, lead)


class SwitchRow(unittest.TestCase):
    def test_row(self):
        row = teacher_patches.SWITCHES['solo_view']
        self.assertEqual((row['flag'], row['entry'], row['hits']), ('solo_view', 'E689', False))


if __name__ == '__main__':
    unittest.main()
