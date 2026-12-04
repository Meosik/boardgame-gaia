"""nevlas_tracks (E561) on two positions of the E560 scene (tools/fixtures/nevlas_tracks.json.gz): Nevlas before the passes of round 2
(ore 3, credits 0, knowledge 3, bowls 2/2/0, Economy 1, Science 1) and of round 3 (knowledge 0, bowls 0/3/1, Economy 2, Navigation 2)."""
import copy
import gzip
import json
import math
import os
import unittest
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import nevlas_tracks as nt
import teacher_patches as tp

SCENES = json.loads(gzip.decompress((Path(__file__).resolve().parent/'fixtures/nevlas_tracks.json.gz').read_bytes()))


class NevlasTracksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))     # the factory's switches end with this class
        cls.teacher = getattr(tp, next(n for n in dir(tp) if n.endswith('_keeptoken_nevlastracks')))('test', bgg_openings=True, shared_factions=True)

    def scene(self, row='R2', tracks=None, bowls=None, faction=None, round=None, **resources):
        from gaia_rl import Environment
        state = copy.deepcopy(SCENES[row])
        me = json.loads(Environment.from_state_json(json.dumps(state), 2000).snapshot_json())['player']
        player = state['players'][me]
        player['research_tracks'].update(tracks or {})
        player['resources'].update(resources)
        if bowls:
            player['resources']['power'].update(zip(('bowl1', 'bowl2', 'bowl3'), bowls))
        if round:
            state['round'] = round
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    @staticmethod
    def policies():
        from four_factions.preparation import Policies, PolicyCache
        return Policies({}, cache=PolicyCache(), shared_factions=True)

    def live(self, env, snap):
        from current_actions.conservation import blocked
        scores = self.policies().rank(env, snap)
        return scores, [c['action'] for c, s in zip(snap['candidates'], scores) if not blocked(s)]

    def steps(self, **scene):
        return {a['track'] for a in self.live(*self.scene(**scene))[1] if a['type'] == 'ResearchAdvance'}

    def test_one_track_at_a_time(self):
        for tracks, wanted in (({}, {'Economy'}), ({'economy': 2}, {'Science'}), ({'economy': 2, 'science': 2}, {'Science'}),
                               ({'economy': 2, 'science': 3}, {'Navigation'}), ({'economy': 2, 'science': 3, 'navigation': 1}, {'Navigation'})):
            with self.subTest(tracks=tracks):
                self.assertEqual(self.steps(tracks=tracks, knowledge=4), wanted)

    def test_after_the_order_navigation_and_gaia_wait(self):
        steps = self.steps(tracks={'economy': 2, 'science': 3, 'navigation': 2}, knowledge=4)
        self.assertTrue(steps)
        self.assertFalse(steps & set(nt.LATE))

    def test_round_6_and_the_science_first_board(self):
        env, snap = self.scene(knowledge=4, round=6)
        self.assertIs(tp.nevlas_track_scores(env, snap, scores := [(0.0, '')]*len(snap['candidates'])), scores)
        player = snap['state']['players'][snap['player']]
        self.assertEqual([nt.next_track(player, first) for first in (False, True)], ['economy', 'science'])

    def test_the_tile_is_free_its_track_is_not(self):
        tile = lambda n, track: {'action': {'type': 'Upgrade', 'coord': 'x', 'to': 'ResearchLab', 'tech_tile_choice': {'tile': n, 'advance_track': track}}}
        snap = {'candidates': [tile(10, None), tile(5, 'Economy'), tile(5, 'Navigation'), tile(8, 'Navigation')]}
        self.assertEqual(nt.off_order(snap, range(4), 'Economy'), {2})

    def test_the_fewest_burns_and_two_tokens_left(self):
        player = lambda k, *bowls: {'resources': {'knowledge': k, 'power': dict(zip(('bowl1', 'bowl2', 'bowl3'), bowls))}}
        for (k, *bowls), want in (((3, 2, 2, 0), (1, 1)), ((3, 1, 2, 0), None), ((2, 2, 0, 2), (0, 2)), ((2, 0, 4, 1), (1, 2)), ((2, 0, 1, 1), None),
                                  ((4, 2, 2, 2), None), ((0, 2, 0, 4), (0, 4)), ((0, 1, 0, 4), None)):
            with self.subTest(k=k, bowls=bowls):
                self.assertEqual(nt.last_knowledge(player(k, *bowls), 2), want)

    def test_the_burn_is_open_behind_the_pass_and_compared(self):
        env, snap = self.scene()
        scores, live = self.live(env, snap)
        burn = next(i for i, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'BurnPower' and c['action']['count'] == 1)
        self.assertIn(snap['candidates'][burn]['action'], live)
        self.assertEqual(min((s[0], i) for i, s in enumerate(scores) if snap['candidates'][i]['action'] in live)[1], burn)
        goals = []
        tp.knowledge_four_slot(snap, scores, goals)
        self.assertEqual([(g.name, g.first) for g in goals], [(nt.NAME, burn)])

    def test_its_rollout_goes_up_economy(self):
        import four_factions.preparation as p
        env, snap = self.scene()
        policies, goals = self.policies(), []
        tp.knowledge_four_slot(snap, policies.rank(env, snap), goals)
        plan = p.rollout(env, snap, goals[0].first, goals[0], policies, math.inf)
        mine = [e['action'] for e in plan['actions'] if e['round'] == 2 and 'Charge' not in e['action']['type']]
        self.assertEqual([a.get('kind') or a.get('track') for a in mine[:3]], ['BurnPower', 'PowerToGaiaKnowledge', 'Economy'])

    def test_no_way_no_slot(self):
        for scene in ({'bowls': (1, 2, 0)}, {'row': 'R3'}, {'round': 6}):
            with self.subTest(scene=scene):
                env, snap = self.scene(**scene)
                goals = []
                tp.knowledge_four_slot(snap, self.live(env, snap)[0], goals)
                self.assertEqual(goals, [])


if __name__ == '__main__':
    unittest.main()
