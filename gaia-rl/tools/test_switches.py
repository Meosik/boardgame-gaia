"""Switch table (E606): teacher_current with switches equals the old long-named factories; unknown switches stop the start."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
OLD = ('guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_'
       'fedprog2_fedfirst_fedtokens_fedup2_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths_fednext_passalt_'
       'tsonward_labtwo_tsspare_pilab_fedpower_fedqueue_roundqueue_bigfirst_order_idlecredit_keeptoken_nevlastracks_qicore')
SNIPPET = '''
import json, sys
sys.path[:0] = [{python!r}, {source!r}, {tools!r}]
import teacher_patches as tp
factory, kwargs = sys.argv[1], json.loads(sys.argv[2])
getattr(tp, factory)(1, bgg_openings=True, shared_factions=True, **kwargs)
import four_factions.preparation as p
wrapped = sorted(n for n in dir(p) if callable(getattr(p, n)) and hasattr(getattr(p, n), '__wrapped__'))
print(json.dumps({{'guide': {{k: repr(v) for k, v in tp._guide.items()}}, 'wrapped': wrapped}}))
'''


def state(factory, **kwargs):
    code = SNIPPET.format(python=str(ROOT/'python'), source=str(ROOT/'baseline-teacher-20260917'), tools=str(TOOLS))
    env = dict(os.environ, GAIA_ENGINE_FIXES_2='1')
    done = subprocess.run([sys.executable, '-c', code, factory, json.dumps(kwargs)], capture_output=True, text=True, env=env,
                          cwd=ROOT, timeout=300)
    if done.returncode:
        raise AssertionError(done.stderr[-2000:])
    return json.loads(done.stdout.strip().splitlines()[-1])


class SwitchTest(unittest.TestCase):
    def test_base_equals_qicore(self):
        self.assertEqual(state('teacher_current'), state(OLD))

    def test_switches_equal_old_factories(self):
        self.assertEqual(state('teacher_current', switches=['pi_now']), state(OLD+'_pinow'))
        self.assertEqual(state('teacher_current', switches=['pi_now', 'fill_short']), state(OLD+'_pinow_fillshort'))
        self.assertEqual(state('teacher_current', switches=['fed_queue_wide']), state(OLD+'_fedwide'))

    def test_switch_changes_only_its_flag(self):
        base, on = state('teacher_current')['guide'], state('teacher_current', switches=['fill_short'])['guide']
        self.assertEqual({k for k in on if on[k] != base.get(k)}, {'fill_short'})

    def test_unknown_switch(self):
        sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
        import teacher_patches as tp
        with self.assertRaises(ValueError):
            tp.teacher_current(1, switches=['no_such_switch'])

    def test_root_hits_only(self):
        sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
        import teacher_patches as tp
        tp.SWITCH_HITS.clear()
        tp.switch_hit('fill_short', {'steps': 40})
        tp.switch_hit('pi_now', {'steps': 41})
        tp.switch_hit('fill_short', {'steps': 40})
        self.assertEqual(tp.root_switch_hits({'steps': 40}), ['fill_short'])
        tp.SWITCH_HITS.clear()

    def test_specs_load(self):
        for name in ('teacher-current-cap60-p2.json', 'teacher-current-pinow-fillshort-cap60-p2.json'):
            spec = json.loads((TOOLS/name).read_text())
            self.assertEqual(spec['factory'], 'teacher_patches:teacher_current')
            sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(TOOLS)]
            import teacher_patches as tp
            self.assertTrue(set(spec['kwargs']['switches']) <= set(tp.SWITCHES))


if __name__ == '__main__':
    unittest.main()
