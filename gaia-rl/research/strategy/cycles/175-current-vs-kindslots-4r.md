# Cycle 175 — teacher_current vs + kind_slots — comparison order by action kind, 4R start stop

A = `tools/teacher-current-cmp8-cap60-p2.json` (teacher_current, no switch). B = `tools/teacher-current-kindslots-cmp8-cap60-p2.json`:
A + switch `kind_slots` (the whole comparison order re-laid as one slot per action kind, E617–E620, 5cb0812 · 61c20bb;
no source claim — user design). Queued 2026-12-11 by the user 「가. 12시드 2판 15 그대로 써봐. 연방 제대로 만드는지도 봐야해.」 (E620).
Pre-registered verdict: budget validity first (rounds 1–3 decisions; any arm (가) >2 error games, (다) completed
comparisons per decision differ >10 %, (라) >60 s decision share differs ≥1 %p, (마) >100 s decisions >0.5 % or any >300 s
→ "판정 보류(예산 무효)", 105 rule). If valid: all-seat 1–3R charges B−A 95 % CI — non-inferiority lower > −15 "해 없음",
direction lower > 0 "개선" / upper < 0 "손해" / else "방향 없음". Read alongside: federations per seat, first federation round,
bowl tokens after forming, federation tokens left, decision-time distribution, B switch_hits and slot kinds, compared duplicates 0.
Quartets a · b · c · d · e · geo, 2 seeds each = 12 seeds, seat-swapped pairs (24 games), comparisons 8, cap 60 s, 2 processes,
stop at the start of R4, agentmaco, commit 37a4bad7, 2026-12-11 23:56 → 12-12 03:30 (3 h 34 m). Result: lab/results/175-current-vs-kindslots-4r.md.

**Health: games clean, budget invalid by rule (라).** 24/24 complete, errors 0, timeouts 0, fallback-timeout decisions 0,
federation-candidate misses 0. Decision time A / B: mean 12.10 / 13.47 s, median 0.28 / 0.30, p90 60.04 / 60.04, max 63.9 / 61.8.
Rounds 1–3 only (`lab/scratch_175_review.py`, decision rows): decisions 1750 / 1755; completed comparisons per decision
1.30 / 1.36 (+4.6 %, (다) passes); **decisions over 60 s 10.97 % / 13.62 % — difference 2.65 %p ≥ 1 %p, (라) fails**;
over 100 s 0 / 0, over 300 s 0 / 0 ((마) passes). Unsearched-comparison decisions 474 / 498.

## Charges in rounds 1–3 (reference only — verdict held)

| Faction | B parts | A | B | B−A | 95% CI | Pairs | Per pair |
|---|---|---:|---:|---:|---|---:|---|
| Ivits | kind_slots | 133.3 | 153.9 | +20.7 | [−5.4, +46.7] | 2 | |
| Terrans | kind_slots | 155.5 | 163.2 | +7.6 | [−33.5, +48.8] | 6 | |
| Xenos | kind_slots | 171.7 | 165.8 | −5.9 | [−37.5, +25.7] | 6 | |
| Taklons | kind_slots | 184.7 | 186.1 | +1.4 | [−83.4, +86.2] | 4 | |
| Geodens | kind_slots | 135.2 | 133.1 | −2.0 | [−74.5, +70.4] | 4 | |
| others (2 pairs each) | kind_slots | | | −26.6 … +28.9 | all CIs span ±75 or wider | 2 | |
| **All (seat mean)** | | | | **+0.3** | **[−7.0, +7.6]** | **7/12 B > A** | −1.0, +11.2, −14.2, −9.8, +5.2, +10.5, −21.8, +3.5, +9.5, −9.2, +6.0, +14.0 |

Posted watch replay: `pair-002/game-0-A03` seat 2 — Itars B 76 charges (A 167).
VP at the start of round 4 (not the verdict): B−A −2.0 [−4.3, +0.4]; Geodens −10.2 [−15.5, −5.0] (4 pairs).

Had the budget been valid the reading would be "해 없음"(lower −7.0 > −15) and "방향 없음". Per the pre-registration it is
**판정 보류(예산 무효)**; the numbers above are reference only. No faction passes the 25-charge readability line with a CI
off zero; per-pair spread (−21.8 … +14.0) is inside the ±50 same-code drift (084/088).

## Activation (rounds 1–3, A → B)

`lab/scratch_175_review.py` (decision rows, no replay):
- B `switch_hits` = `kind_slots` in 445 of 1755 decisions (the rest have one candidate kind or are outside setup/action).
- Kinds among completed comparisons in B: ship 587 · root 449 · current 441 · sequence 177 · ordered 165 · bgg-opening 126 ·
  advanced 112 · colony 108 · **federations 83** · upgrade 82 · lost-fleet 36 · research 14 · federation-race 1.
- Cap-hit decisions (>60 s): A 192 (R1 119 · R2 48 · R3 25), B 239 (R1 126 · R2 75 · R3 38); both complete ≈3.8 of 8 slots.
  Completed families there: A root 257 · current 176 · bgg-opening 137 · ordered 88; **B current 233 · ship 196** · root 152 ·
  bgg-opening 106 · sequence 67. The extra cap hits are in R2–3 (+40); ship-kind comparisons finish often in them, but per-kind time and which comparison was cut are not recorded here — cause unconfirmed (debate 1/1).
- Federations (user's question): formed in R1–3 A 36 / 48 seats (0.75 per seat, R1 2 · R2 15 · R3 19), B 37 (0.77, R1 2 · R2 15 · R3 20);
  seats with none by the end of R3 A 12 · B 13; first federation round identical (R1 2 · R2 15 · R3 19/18).
- **Not measured**: bowl tokens right after forming and federation tokens left — the replay fails in the work-tree engine
  (`candidate index 7 is out of bounds`, also with `tools/federation_chances.py`; lab engine build a6999173 ≠ work tree).
- Compared exact duplicates: **1** (pre-registered 0) — not located yet.

## Reading (HANDOFF 1 order)

- ① noise: overall +0.3 [−7.0, +7.6], 7/12 — flat; no faction readable.
- ② activation: fired (445 decisions), but with cmp 8 at 60 s only ≈3.8 slots finish in hard decisions, so the kind order
  mostly swaps *which* 3–4 plans finish; the federation kind finished only 83 times in 1755 decisions.
- ③ scope: the federation stage is still the old layers grouped as one kind (E620) — the user's "연방 제대로" target is not
  built yet; federation counts are equal (0.75 vs 0.77), i.e. nearly the same under this 60 s budget (36 vs 37 formations, budget invalid) — no claim about kind_slots and federations beyond that.
- ④ interaction (hypothesis, unconfirmed): ship-kind plans take freed slots and may be slow → more cap hits in B. Needs per-kind rollout time and the cut comparison's kind (part of (ㄱ)).
- Health: clean games; budget asymmetry by rule (라) is the only failure.
- Second-model review: the result page has no `## 검수` section (neither a review nor `검수 실패`).

No code or deployment change. Lab queue empty.

## E622 follow-up (bot turn, decision rows, `lab/scratch_175_kindtime.py`)

- Duplicates corrected: **8** decisions compare the same plan twice (A 7 · B 1; the same `ordered` goal, e.g.
  `Ivits-station-then-extend-federation`, `federation-plan-mines`). The earlier "1" counted B only. Pre-existing in A's order.
- Mean gap between published completions (2 processes, rough) in cap-hit decisions, B: ship 11.0 s (196) · root 12.6 (153) ·
  bgg-opening 21.0 (105) · sequence 14.2; A: root 12.1 · current 22.7 · ordered 9.3. These are gaps between completion
  publications of parallel work, not per-comparison run times, and cut comparisons are missing → they neither confirm nor
  reject the ship hypothesis (debate 1/1). Start/end/cut times are not logged → **cap-hit cause unconfirmed**.
- Bowl tokens and federation tokens after forming: queued `176-fedbowls-replay-175` (lab-engine replay).

## Proposal (user decision, nothing queued)

- (ㄱ) Bot-turn / short command job: replay in the lab engine to read bowl tokens after forming and federation tokens left,
  locate the one duplicate, and check per-kind rollout time / the kind of the cut comparison in cap-hit decisions if the
  logs hold it (else "원인 미확인") (≈15 min lab, no games).
- (ㄴ) Re-run 175 so no arm hits the cap differently — the cap (e.g. 120 s) or a comparison-count-only budget is the user's number
  (≈ 2× lab hours at 120 s).
- (ㄷ) Leave kind_slots off by default; build the federation stage (E620 "아직") before another A/B — on its own design grounds (E614 design, E620 "아직"), not on this held result.
Bot recommendation: (ㄱ) now, then (ㄷ); (ㄴ) only if the user wants the kind_slots verdict itself.
