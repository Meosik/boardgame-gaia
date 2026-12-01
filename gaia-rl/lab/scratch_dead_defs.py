"""Top-level names in tools/teacher_patches.py that no other line in gaia-rl (python, json, md) mentions. Read only.
  scratch_dead_defs.py
"""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT/'tools/teacher_patches.py').read_text()
tree = ast.parse(src)
names = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
from collections import Counter
words = Counter()
for sub in ('tools', 'python', 'lab', 'experiments', 'baseline-teacher-20260917'):
    for p in (ROOT/sub).rglob('*'):
        if p.suffix in ('.py', '.json') and p.is_file() and '.venv' not in p.parts and p.stat().st_size < 2_000_000:
            words.update(re.findall(r'\w+', p.read_text(errors='ignore')))
dead = [name for name in names if words[name] <= 1]   # only its own def
print(len(names), 'top-level defs;', len(dead), 'mentioned only at their def:')
for d in dead:
    print(' ', d)
