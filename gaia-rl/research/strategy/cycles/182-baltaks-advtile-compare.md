# Cycle 182 — teacher_current + place_rules · own3 · baltaks_rules, one game — do BalTaks advanced-tile decisions compare 2+ advanced tiles, 6R

A = B = `tools/teacher-current-baltaks-cmp4-cap60-p2.json` (teacher_current + place_rules · own3 · baltaks_rules, comparisons 4,
60 s cap, 2 processes) in all four seats; command job, no A/B. Part: diagnostic for the advanced-tile preference order
(LEAD_ADVANCED) left out of `baltaks_rules` (E666). Queued 2026-12-13 by E680 (user 「다른 종족 스위치 다 구현하고 시작햐」).
Pre-registered verdict: ① health — game completes, errors · timeouts 0 ② number of BalTaks advanced-tile decisions
③ per decision completed comparisons (4/4?) and how many distinct advanced tiles among them; denominator = decisions whose
legal candidates hold 2+ distinct advanced tiles (none → hold). Most with 2+ compared → hold LEAD_ADVANCED; most with ≤1 →
propose implementing it. Read alongside: `tools/advtile_compare.py` metrics.
Quartet b (Bescods · BalTaks · Itars · Gleens), seed quartet-b-5187 (reused — diagnostic, not a verdict seed), 1 game,
6 rounds, agentmaco, commit 986e6816, 2026-12-13 16:58 → 17:18 (20 min). Result: lab/results/182-baltaks-advtile-compare.md.

**Health: clean.** 1/1 complete, errors · timeouts · fallback decisions 0, scores 131 · 125 · 101 · 70 (seats 0–3).
BalTaks (seat 1): 94 decisions, completed comparisons 84, unsearched decisions 21 (`result.json` counters).

## Charges in rounds 1–3 (the verdict)

Not applicable: one game, both arms the same spec, verdict is the comparison count (③), not charges.

## Activation

`advtile_compare.py` (results .md, metrics): BalTaks advanced-tile decisions **1** — step 190, round 4, legal advanced tiles
3 kinds (10 · 17 · 8, 48 candidates), played tile 10 (AI track, covering standard 11, advancing Economy). Eligible 1.

**Measurement failed.** The re-analysis reported `comparisons_completed 0`, `explain_text ""`. Cause: the queue ran
`advtile_compare.py … --arm A`, but in this game `a_seats` = [0, 2] (Bescods, Itars) and BalTaks sits in seat 1 = arm B
(`pair-000/game-0-A02/result.json`). `explain_ab_decisions.py` only re-chooses and reports rows of the requested arm's seats
(line 66–74), so step 190 was never reported and the parser found no comparisons. The "not_compared" verdict is an artefact,
not a measurement.

## Reading (HANDOFF 1 order)

- ③ implementation: the arm was fixed in the queue command instead of taken from the BalTaks seat. Fix and re-run the
  analysis only (the game is saved; no new game needed).
- Scope: only 1 advanced-tile decision in a whole 6R game, so even a correct count is 1/1 — a ratio over one decision is weak;
  more games would be needed for "most decisions".
- Health and timing: clean, 20 min for the game.
- Second-model review: the result page has no `## 검수` section (none run for this command job).

No code or deployment change in this cycle. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) `advtile_compare.py` picks the arm from `result.json` (`a_seats` vs the BalTaks seat) instead of `--arm`, and exits as a measurement failure when any requested step has no `=== step` block in the explain
  output (today `summarize` treats a missing step as 0 comparisons → `not_compared`; debate 1/1), with a regression test
  for "step missing" vs "step reported with 0 comparisons"; then a
  lab command that re-analyses this saved game only (explain_ab_decisions replays B seats up to step 190, ≈10–20 min).
- (ㄴ) More advanced-tile decisions: extra BalTaks games on other quartet-b seeds (seed count is the user's).
Bot recommendation: (ㄱ) first; (ㄴ) only if the single decision is not clear.
