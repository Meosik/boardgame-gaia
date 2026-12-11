import unittest

from faction_teachers.kind_slots import action_kinds, fill_slots

F = frozenset


class FillSlotsTests(unittest.TestCase):
    def test_top_first(self):
        items = [("a", F({"mine"}), 1.0), ("b", F({"research"}), 5.0)]
        self.assertEqual(fill_slots(items)[0], "b")

    def test_composite_does_not_waste_slot(self):
        items = [
            ("c100", F({"upgrade", "research"}), 100),
            ("c99", F({"upgrade", "research"}), 99),
            ("m50", F({"mine"}), 50),
        ]
        self.assertEqual(fill_slots(items, limit=2), ["c100", "m50"])

    def test_ten_kinds_with_composites_fit(self):
        kinds = [f"k{i}" for i in range(10)]
        items = [(f"x{i}", F({kinds[2 * i], kinds[2 * i + 1]}), 100 - i) for i in range(5)]
        out = fill_slots(items, limit=8)
        self.assertEqual(out, [f"x{i}" for i in range(5)])
        items += [(f"s{i}", F({kinds[i]}), 10 - i) for i in range(10)]
        out = fill_slots(items, limit=8)
        self.assertEqual(out[:5], [f"x{i}" for i in range(5)])
        self.assertEqual(len(out), 8)

    def test_lowest_best_kinds_dropped(self):
        items = [(f"k{i}", F({f"k{i}"}), 20 - i) for i in range(10)]
        self.assertEqual(fill_slots(items, limit=8), [f"k{i}" for i in range(8)])

    def test_fill_round_robin(self):
        items = [
            ("a1", F({"a"}), 10),
            ("a2", F({"a"}), 9),
            ("a3", F({"a"}), 8),
            ("b1", F({"b"}), 7),
            ("b2", F({"b"}), 6),
        ]
        self.assertEqual(fill_slots(items, limit=4), ["a1", "b1", "a2", "b2"])

    def test_empty_and_limit(self):
        self.assertEqual(fill_slots([]), [])
        with self.assertRaises(ValueError):
            fill_slots([("a", F({"x"}), 1)], limit=0)


class ActionKindsTests(unittest.TestCase):
    def test_power_action(self):
        self.assertEqual(action_kinds({"type": "PowerAction"}), F({"costly"}))
        self.assertEqual(action_kinds({"type": "PowerAction", "coord": None}), F({"costly"}))
        self.assertEqual(action_kinds({"type": "PowerAction", "coord": [1, 2]}), F({"costly", "mine"}))

    def test_upgrade(self):
        self.assertEqual(action_kinds({"type": "Upgrade"}), F({"upgrade"}))
        self.assertEqual(action_kinds({"type": "Upgrade", "tech_tile_choice": 3}), F({"upgrade", "research"}))

    def test_federation_and_misc(self):
        self.assertEqual(action_kinds({"type": "FormFederation", "bonus_build_coord": [0, 0]}), F({"federation", "mine"}))
        self.assertEqual(action_kinds({"type": "FormFederation"}), F({"federation"}))
        self.assertEqual(action_kinds({"type": "ExamineArtifact"}), F({"artifact"}))
        self.assertEqual(action_kinds({"type": "ExploreSpaceship"}), F({"explore"}))
        self.assertEqual(action_kinds({"type": "TwilightRangeExploreSpaceship"}), F({"costly", "explore"}))
        self.assertEqual(action_kinds({"type": "GleensExploreSpaceship"}), F({"special", "explore"}))
        self.assertEqual(action_kinds({"type": "TwilightFreeResearchLab", "tech_tile_choice": 1}), F({"costly", "upgrade", "research"}))
        self.assertEqual(action_kinds({"type": "TwilightFreeResearchLab"}), F({"costly", "upgrade"}))
        self.assertEqual(
            action_kinds({"type": "TwilightReplayFederationToken", "bonus_build_coord": [0, 0], "bonus_tech_tile": 1}),
            F({"costly", "mine", "research"}),
        )

    def test_no_ship_kind(self):
        from faction_teachers import kind_slots

        types = set(kind_slots._SINGLE) | set(kind_slots._CONDITIONAL) | set(kind_slots._FED_TYPES)
        for t in types:
            self.assertNotIn("ship", kind_slots.action_kinds({"type": t}), t)
            full = {"type": t, "coord": [1, 1], "tech_tile_choice": 1, "bonus_build_coord": [1, 1], "bonus_tech_tile": 1}
            self.assertNotIn("ship", kind_slots.action_kinds(full), t)
        self.assertEqual(action_kinds({"type": "Zzz"}), F({"other:Zzz"}))


if __name__ == "__main__":
    unittest.main()
