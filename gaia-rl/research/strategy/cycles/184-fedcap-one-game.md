# Cycle 184 — teacher_current + federation satellite cap (first 3 · later 5) — one observation game, 6R

A = B = `tools/teacher-current-allrules-advlead-cmp4-cap60-p2.json` (183's spec: teacher_current, all 18 faction
switches, advanced_lead; teacher_current now always carries `owner_bans.fed_sat5` = first federation at most 3
satellites, later at most 5, plus the same caps in the federation planning limit, 7dac33f · ad350b1). Queued
2026-12-13 by the user (「3개. 최대 연방 5개로 하자 일단」 → 「차라리 그게 나을지도」, E690 · E691).
Pre-registered reading (no verdict, observation): ① health ② per seat the federations, satellites and round
next to 183's same game, cap violations 0 (first > 3, later > 5) ③ fed_sat5 switch_hits, decisions that put off a
legal federation because all were over the cap, bowl tokens ≥ 2 after forming.
Ambas · HadschHallas · Xenos · Terrans, seed quartet-c-79300 (183 pair-005 game-0, Ambas R3 8-satellite game),
one game, 6R, comparisons 4, cap 60 s, 2 processes, agentmaco, commit 1ac8a5fe,
21:11 → 21:24 (13 min). Result: lab/results/184-fedcap-one-game.md.

**Health: clean.** 1/1 complete, errors 0, timeouts 0, fallback-timeout decisions 0; 312 decisions, unsearched
76 (40 / 36). Scores Ambas 82 · HadschHallas 70 · Xenos 123 · Terrans 120.

## Charges in rounds 1–3 (the verdict)

Not applicable: one observation game, A = B (no pairs). No verdict pre-registered.

## Activation — federations (scratch `lab/scratch_184_feds.py`, replay of decisions.jsonl.gz)

| Seat | Federation | Round | Satellites | Cap | Selected by | fed_sat5 in the decision |
|---|---|---:|---:|---:|---|---|
| Ambas | 1st (Rebellion token) | R3 | **6** | 3 | `federation-186` | switch_hit, 20 candidates blocked — still played |
| HadschHallas | 1st | R3 | 3 | 3 | — | — |
| HadschHallas | 2nd | R5 | 2 | 5 | — | — |
| Xenos | 1st | R3 | **10** | 3 | `local-baseline` (round_queue fixed, E537) | no hit, no blocked reason |
| Xenos | 2nd | R5 | 2 | 5 | — | — |
| Xenos | 3rd (TF Mars token) | R6 | 5 | 5 | `local-baseline` | — |
| Terrans | 1st (Eclipse token) | R3 | 1 | 3 | — | — |
| Terrans | 2nd | R5 | 1 | 5 | — | — |

Federations 8 (Ambas 1 · HadschHallas 2 · Xenos 3 · Terrans 2); seats ≥ 3: 1/4 (Xenos). **Cap violations 2/8**
(both first federations). fed_sat5 fired in 1 decision of 312 (`grep fed_sat` over the rows). Bowl tokens after
forming were not read (snapshot field names differ; left open).
183 same game (E690): Ambas R3 first federation 8 satellites (all 128 legal candidates 8–9).

## Reading (HANDOFF 1 order)

- ③ implementation, two leaks — the ban is not a hard ban in two paths:
  1. **Ambas step 125**: `owner_bans.install()` runs last in the factory (teacher_patches.py:10745), so the
     `_fed_sat5` rank wrapper sits *outside* `fed_remember_scores` (`_fed_remember_outer`, 7564). The root
     ranking that `fed_compare_goal` reads (`_fed_scores`, 4553) is the pre-ban one, so goal `federation-186`
     picked the blocked 6-satellite federation. Same leak as prune at 8457–8461 (fixed there by rewriting
     `_fed_scores`); fed_sat5 lacks that rewrite.
  2. **Xenos step 137**: the 10-satellite federation was the round queue's fixed move; round_queue had already
     blocked everything else, so `_block_out` (3813) left the scores unchanged ("never empties the menu") and
     wrote no reason. The planning-side cap (ad350b1) did not reach the round_queue/fed_queue choice that put
     this federation in the queue — still to locate.
- ① noise: not a count question; both are deterministic code paths.
- Later federations stayed ≤ 5 (Xenos R6 at 5), HadschHallas and Terrans small from the start.
- Health and timing clean (13 min).

Code changed: none this turn. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Fix both leaks (bot turn): fed_sat5 rewrites `_fed_scores` like prune (8459), and the round_queue /
  fed_queue planning drops federations over the cap before fixing the round (so the menu never reaches a lone
  over-cap move); unit test on the 184 step-125 and step-137 states.
- (ㄴ) Then re-run this same game (≈15 min lab) and read the same table: violations 0, and whether Ambas and
  Xenos form later or not at all.
Bot recommendation: (ㄱ) → (ㄴ).
