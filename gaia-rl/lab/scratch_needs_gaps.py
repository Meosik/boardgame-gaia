"""Opening labels per faction (UIQOO, RESOLVED, Lost Fleet, tech-federation tables) that carry no OPENING_NEEDS entry."""
import teacher_patches as t
tables = (t.UIQOO_OPENINGS, t.RESOLVED_OPENINGS, t.LOST_FLEET_OPENINGS, t.TECH_FEDERATION_OPENINGS)
for f in sorted(set().union(*tables)):
    labels = dict.fromkeys(x for tab in tables for x in tab.get(f, ()))
    have = t.OPENING_NEEDS.get(f, {})
    print(f, 'with', [x for x in labels if x in have], 'without', [x for x in labels if x not in have])
