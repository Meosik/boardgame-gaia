"""review_model_compare.py: same inputs through several models, old `## 검수` answer kept out of prompts."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402
import review_model_compare as rmc  # noqa: E402


class CompareTests(unittest.TestCase):
    def test_compare(self):
        tmp = Path(tempfile.mkdtemp())
        fake = tmp/'lab'
        (fake/'queue').mkdir(parents=True)
        (fake/'results').mkdir()
        (fake/'queue'/'x1.json').write_text(json.dumps({'kind': 'ab', 'note': 'q', 'design_review': 'accepted'}))
        (fake/'results'/'x1.md').write_text('# x1\n숫자 12\n\n## 검수 (old)\n\nOLDANSWER 비밀\n')
        prompts = []

        def fake_review(prompt, timeout):
            prompts.append(prompt)
            if lab.REVIEW_MODEL == 'm-ok':
                return '결론: 지적 2건\n...', ''
            return None, 'codex 종료 코드 1'

        saved = (lab.LAB, lab.codex_review, lab.REVIEW_MODEL)
        self.addCleanup(lambda: (setattr(lab, 'LAB', saved[0]), setattr(lab, 'codex_review', saved[1]),
                                 setattr(lab, 'REVIEW_MODEL', saved[2])))
        lab.LAB = fake
        lab.codex_review = fake_review
        out = tmp/'out'
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = rmc.main(['--models', 'm-ok,m-bad', '--items', 'result:x1,design:x1', '--output', str(out)])
        self.assertEqual(code, 0)
        data = json.loads((out/'results.json').read_text())
        self.assertEqual(data['models'], ['m-ok', 'm-bad'])
        self.assertEqual(set(data['items']), {'result:x1', 'design:x1'})
        ok, bad = data['items']['result:x1']['m-ok'], data['items']['result:x1']['m-bad']
        self.assertEqual(ok['findings'], 2)
        self.assertFalse(ok['failed'])
        self.assertTrue(bad['failed'])
        self.assertEqual(bad['note'], 'codex 종료 코드 1')
        self.assertEqual(set(ok), {'findings', 'seconds', 'chars', 'failed', 'note'})
        for name in ('result-x1--m-ok.md', 'result-x1--m-bad.md', 'design-x1--m-ok.md'):
            self.assertTrue((out/name).exists(), name)
        self.assertIn('숫자 12', prompts[0])
        self.assertFalse(any('OLDANSWER' in p for p in prompts))
        self.assertIn('m-ok', buf.getvalue())


if __name__ == '__main__':
    unittest.main()
