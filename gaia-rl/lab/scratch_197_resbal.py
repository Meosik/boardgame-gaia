"""197 review: run scratch_196_resbal.load on 196 and 197."""
import runpy
import sys
from pathlib import Path

src = Path(__file__).with_name('scratch_196_resbal.py').read_text()
src = src.split("for name in (")[0]
ns = {}
exec(compile(src, 'scratch_196_resbal', 'exec'), ns)
for name in sys.argv[1:] or ('lab-196-resbalance-183seeds-r3', 'lab-197-planbalance-oreterra-183seeds-r3'):
    ns['load'](name)
