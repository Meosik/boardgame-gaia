import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_env_run  # noqa: E402


class LabEnvRunTest(unittest.TestCase):
    def test_parse_env(self):
        s = ('set -e; export GAIA_ENGINE_FIXES_2=1 GAIA_RESOURCE_BALANCE=1 '
             'GAIA_FEDERATION_SATELLITE_CAP=4,5 GAIA_FEDERATION_ONE_ROUTE=1 '
             'GAIA_ENGINE_COPY="$PWD/runs/x-engine" PYTHONPATH="..."; "$0" tools/teacher_ab.py run')
        self.assertEqual(lab_env_run.parse_env(s), {
            'GAIA_ENGINE_FIXES_2': '1', 'GAIA_RESOURCE_BALANCE': '1',
            'GAIA_FEDERATION_SATELLITE_CAP': '4,5', 'GAIA_FEDERATION_ONE_ROUTE': '1'})

    def test_engine_copy(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            run = tmp / 'lab-x'
            run.mkdir()
            self.assertIsNone(lab_env_run.engine_copy(run))
            (tmp / 'lab-x-engine').mkdir()
            self.assertEqual(lab_env_run.engine_copy(str(run) + '/'),
                             (tmp / 'lab-x-engine').resolve())

    def test_main_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            queue = tmp / 'queue'
            queue.mkdir()
            (queue / 'foo.json').write_text(json.dumps(
                {'run': ['bash', '-c', 'export GAIA_TEST_FLAG=7; true', '{python}']}))
            run = tmp / 'lab-foo'
            run.mkdir()
            out = tmp / 'out.txt'
            tool = tmp / 'tool.py'
            tool.write_text(
                'import os, sys\n'
                f'open({str(out)!r}, "w").write(os.environ["GAIA_TEST_FLAG"] + "|" + " ".join(sys.argv[1:]))\n')
            with mock.patch.dict(os.environ, {}), \
                    mock.patch.object(sys, 'path', list(sys.path)), \
                    mock.patch.object(sys, 'argv', list(sys.argv)), \
                    mock.patch.object(lab_env_run, 'QUEUE_DIR', queue), \
                    mock.patch.object(lab_env_run, 'RESULTS_DIR', tmp / 'results'):
                os.environ.pop('GAIA_TEST_FLAG', None)
                os.environ.pop('GAIA_ENGINE_COPY', None)
                lab_env_run.main([str(run), str(tool), 'a', '--b'])
            self.assertEqual(out.read_text(), '7|a --b')

    def test_engine_copy_gaia_rl_wins_over_tool_sys_path(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            queue = tmp / 'queue'
            queue.mkdir()
            (queue / 'foo.json').write_text(json.dumps({'run': ['bash', '-c', 'true']}))
            run = tmp / 'lab-foo'
            run.mkdir()
            pkg = tmp / 'lab-foo-engine' / 'gaia_rl'
            pkg.mkdir(parents=True)
            (pkg / '__init__.py').write_text("ENGINE_BUILD_ID='fake'\n")
            other = tmp / 'other'
            (other / 'gaia_rl').mkdir(parents=True)
            (other / 'gaia_rl' / '__init__.py').write_text('ENGINE_BUILD_ID="other"\n')
            out = tmp / 'out.txt'
            tool = tmp / 'tool.py'
            tool.write_text(
                'import sys\n'
                f'sys.path.insert(0, {str(other)!r})\n'
                'import gaia_rl\n'
                f'open({str(out)!r}, "w").write(gaia_rl.ENGINE_BUILD_ID)\n')
            saved = sys.modules.pop('gaia_rl', None)
            try:
                with mock.patch.dict(os.environ, {}), \
                        mock.patch.object(sys, 'path', list(sys.path)), \
                        mock.patch.object(sys, 'argv', list(sys.argv)), \
                        mock.patch.object(lab_env_run, 'QUEUE_DIR', queue), \
                        mock.patch.object(lab_env_run, 'RESULTS_DIR', tmp / 'results'):
                    os.environ.pop('GAIA_ENGINE_COPY', None)
                    lab_env_run.main([str(run), str(tool)])
            finally:
                sys.modules.pop('gaia_rl', None)
                if saved is not None:
                    sys.modules['gaia_rl'] = saved
            self.assertEqual(out.read_text(), 'fake')


if __name__ == '__main__':
    unittest.main()
