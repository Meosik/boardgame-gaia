"""pi_now (E571): Nevlas round 1 on saved positions of lab 163 (tools/fixtures/pi_now_163.json.gz): row 23 the institute can be paid and the
2-ore power action is open, row 36 the institute can be paid and BalTaks has taken the action."""
import gzip
import json
import os
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
import big_first
import teacher_patches as tp

STATES = Path(__file__).resolve().parent/'fixtures'/'pi_now_163.json.gz'


class PiNowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        saved = dict(tp._guide)
        cls.addClassCleanup(lambda: (tp._guide.clear(), tp._guide.update(saved)))
        name = next(n for n in dir(tp) if n.endswith('_qicore_pinow'))
        cls.teacher = getattr(tp, name)('test', bgg_openings=True, shared_factions=True)

    @staticmethod
    def scene(row, change=None):
        from gaia_rl import Environment
        state = json.loads(gzip.decompress(STATES.read_bytes()))[str(row)]
        if change:
            change(state)
        env = Environment.from_state_json(json.dumps(state), 2000)
        return env, json.loads(env.snapshot_json())

    @staticmethod
    def live(env, snap, memory=None):
        from current_actions.conservation import blocked
        from four_factions.preparation import Policies, PolicyCache
        scores = Policies(memory or {}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
        return [snap['candidates'][i]['action'] for i, s in enumerate(scores) if not blocked(s)]

    def test_the_factory_turns_it_on_and_is_off_without(self):
        self.assertTrue(tp._guide['pi_now'])
        env, snap = self.scene(23)
        self.assertEqual({(a['type'], a.get('to')) for a in self.live(env, snap)}, {('Upgrade', 'PlanetaryInstitute')})
        with mock.patch.dict(tp._guide, {'pi_now': False}):
            self.assertIn('RoundBoosterTerraformBuild', {a['type'] for a in self.live(env, snap)})     # the move of lab 163

    def test_not_when_the_action_is_gone(self):
        env, snap = self.scene(36)
        self.assertIn(big_first.TWO_ORE, snap['state']['used_power_actions'])
        kinds = {a['type'] for a in self.live(env, snap)}
        self.assertIn('Upgrade', kinds)
        self.assertGreater(len(kinds), 1)

    def test_the_action_itself_stays_open(self):
        def four(state):
            power = next(p for p in state['players'] if p['faction'] == 'Nevlas')['resources']['power']
            power.update(bowl1=0, bowl2=2, bowl3=4)
        env, snap = self.scene(23, four)
        self.assertEqual({(a['type'], a.get('to') or a.get('id')) for a in self.live(env, snap)},
                         {('Upgrade', 'PlanetaryInstitute'), ('PowerAction', big_first.TWO_ORE)})

    def test_a_kept_queue_does_not_get_around_it(self):
        import round_queue
        env, snap = self.scene(23)
        mine = next(c['action'] for c in snap['candidates'] if c['action']['type'] == 'RoundBoosterTerraformBuild')
        memory = {round_queue.KEY: {str(snap['player']): {'round': 1, 'todo': [mine], 'fed': True, 'seen': []}}}
        self.assertEqual({a.get('to') for a in self.live(env, snap, memory)}, {'PlanetaryInstitute'})

    def test_only_nevlas_and_only_when_it_can_be_built(self):
        _, snap = self.scene(23)
        every = range(len(snap['candidates']))
        self.assertTrue(big_first.institute_now(snap, every))
        self.assertFalse(big_first.institute_now(snap, [i for i in every if snap['candidates'][i]['action']['type'] != 'Upgrade']))
        players = list(snap['state']['players'])
        players[snap['player']] = {**players[snap['player']], 'faction': 'Itars'}
        self.assertFalse(big_first.institute_now({**snap, 'state': {**snap['state'], 'players': players}}, every))


if __name__ == '__main__':
    unittest.main()
