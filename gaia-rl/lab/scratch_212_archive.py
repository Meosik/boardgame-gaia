"""E898: move HANDOFF 5a E883 verbatim to the archive (section 7 size rule, 16 entries)."""
from pathlib import Path

h = Path("gaia-rl/lab/HANDOFF.md")
a = Path("gaia-rl/lab/HANDOFF-archive.md")
lines = h.read_text().split("\n")
entry = [l for l in lines if l.startswith("- E883(")]
assert len(entry) == 1
text = "\n".join(l for l in lines if l != entry[0])
assert "E882는 E897 때 이동." in text and "지금 목록은 E883부터;" in text
text = text.replace("E882는 E897 때 이동.", "E882는 E897 때, E883은 E898 때 이동.", 1)
text = text.replace("지금 목록은 E883부터;", "지금 목록은 E884부터;", 1)
h.write_text(text)
a.write_text(a.read_text().rstrip("\n")
             + "\n\n## 5a E883 (2026-12-31 HANDOFF 5a에서 그대로 이동, E898 커밋 때)\n\n" + entry[0] + "\n")
print("moved E883")
