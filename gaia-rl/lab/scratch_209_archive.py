"""Move HANDOFF table row 196 and 5a E877 · E878 verbatim to the archive (section 7 size rule, 209 review)."""
from pathlib import Path

h = Path("gaia-rl/lab/HANDOFF.md")
a = Path("gaia-rl/lab/HANDOFF-archive.md")
lines = h.read_text().split("\n")
row = [l for l in lines if l.startswith("| 196 |")]
e877 = [l for l in lines if l.startswith("- E877(")]
e878 = [l for l in lines if l.startswith("- E878(")]
assert len(row) == 1 and len(e877) == 1 and len(e878) == 1
keep = [l for l in lines if l not in (row[0], e877[0], e878[0])]
text = "\n".join(keep)
old = "지금 목록은 E877부터; E868–E872는 2026-12-30 206 정리 때, E873은 E888 때, E874는 E889 때, E875는 E890 때, E876은 E891 때 이동."
assert old in text
text = text.replace(old, "지금 목록은 E879부터; E868–E872는 2026-12-30 206 정리 때, E873은 E888 때, E874는 E889 때, E875는 E890 때, E876은 E891 때, E877 · E878은 E893 때 이동.")
old2 = "195는 2026-12-30 208 정리 때)"
assert old2 in text
text = text.replace(old2, "195는 2026-12-30 208 정리 때, 196은 2026-12-30 209 정리 때)")
h.write_text(text)

arch = a.read_text().rstrip("\n")
arch += (
    "\n\n## 2장 결과표 196 (2026-12-30 HANDOFF 2장에서 그대로 이동, 209 정리 때)\n\n"
    "| 사이클 | 내용 | 결과 | 상태 |\n|---|---|---:|---|\n" + row[0] + "\n"
    "\n## 5a E877–E878 (2026-12-30 HANDOFF 5a에서 그대로 이동, E893 커밋 때)\n\n"
    + e878[0] + "\n" + e877[0] + "\n"
)
a.write_text(arch)
print("moved", len(row) + len(e877) + len(e878))
