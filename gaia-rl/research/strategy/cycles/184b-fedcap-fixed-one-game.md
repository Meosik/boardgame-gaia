# Cycle 184b — teacher_current + federation satellite cap (first 3 · later 5), leak fix 1cd8af0 — one observation game, 6R

A = B = `tools/teacher-current-allrules-advlead-cmp4-cap60-p2.json` (184's spec, fed_sat5 always on). Changed since
184: 1cd8af0 — fed_sat5 also rewrites the remembered ranking `_fed_scores` that federation-N goals read, and runs
inside `round_queue_hold` / `fed_queue_hold` before the queue leaves one move (E692). Queued 2026-12-13 by the user
(「ㄱ. 게임 다시 돌려」, E692).
Pre-registered reading (no verdict, observation): ① health ② cap violations 0 (first > 3, later > 5), per seat
federations · satellites · round next to 184 ③ fed_sat5 switch_hits, whether Ambas' and Xenos' first federations
came later or not at all. One game, no generalisation.
Ambas · HadschHallas · Xenos · Terrans, seed quartet-c-79300 (same as 184), single game, comparisons 4, cap 60 s,
6R, agentmaco, commit 11d5e4f2, 21:34 → 21:50 (16 min). Result: lab/results/184b-fedcap-fixed-one-game.md.

**Health: clean.** 1/1 complete, errors · timeouts · fallback-timeout decisions 0, decisions 341 (176 / 165 by arm
label, same teacher). Scores 92 · 90 · 111 · 109 (Ambas · HadschHallas · Xenos · Terrans, reference only).

## Charges in rounds 1–3 (the verdict)

Not applicable: one observation game, A = B, no pairs (pre-registered: no verdict).

## Activation — federations (`lab/scratch_184_feds.py`, replay of decisions.jsonl.gz; decision fields from the log)

| Seat | Federation | Round | Satellites | Cap | 184 (same seat) |
|---|---|---:|---:|---:|---|
| Ambas | 1st (Twilight token) | R4 | 3 | 3 | R3, **6** |
| Ambas | 2nd | R5 | 4 | 5 | — (184 had one) |
| HadschHallas | 1st | R3 | 3 | 3 | R3, 3 |
| HadschHallas | 2nd | R4 | 4 | 5 | R5, 2 |
| Xenos | 1st (Rebellion token) | R3 | **10** | 3 | R3, **10** |
| Xenos | 2nd | R5 | 5 | 5 | R5, 2 |
| Xenos | 3rd | R6 | 4 | 5 | R6, 5 |
| Terrans | 1st (Eclipse token) | R3 | 1 | 3 | R3, 1 |
| Terrans | 2nd | R5 | 0 | 5 | R5, 1 |

Federations 9 (184: 8) — Ambas 2 · HadschHallas 2 · Xenos 3 · Terrans 2; seats ≥ 3: 1/4 (Xenos). **Cap violations
1/9** (184: 2/8). fed_sat5 switch_hits 2 decisions (step 125 · 129, both Ambas R3).

- **Ambas fixed**: the R3 6-satellite federation was blocked twice (125, 129) and did not come back through the
  federation-N goal; first federation moved to R4 with 3 satellites, then a second in R5 (184: one federation only).
- **Xenos still leaks, different cause than 184 assumed** (`lab/scratch_184b_step136.py`, state at step 136): all
  64 legal FormFederation candidates have exactly **10 satellites** — no legal first federation within the cap
  existed. The 19 non-federation moves (pass 3, research 5, explore 2, free actions 8, Rebellion 1) were all blocked
  by `complete the verified QIC conversion follow-up` (conservation.py:90), 48 federations by keep_token, 15 by the
  round queue. So fed_sat5 saw only over-cap federations live and `_block_out` (3813, never empties the menu)
  returned the scores unchanged — no hit recorded. The commitment was made earlier: R3 plan `federation-plan-up1`
  (menu from step 130) played Eclipse asteroid mine (130) → QIC→ore ×2 (134) → ore→bowl 3 ×2 (135) → federation
  (136), all `local-baseline`; the conversions at 134–135 were "verified" by that 10-satellite federation, and their
  follow-up lock then left nothing else.

## Reading (HANDOFF 1 order)

- ③ implementation: the federation-N leak (Ambas) is closed in this game. The remaining leak is on the planning
  side: `federation-plan-up1` and the QIC-conversion follow-up verifier accept a federation over the cap as their
  target, so the conversions are spent for it and the follow-up lock removes every alternative before fed_sat5 runs.
  A ban at the last step cannot hold when the plan has already made it the only live move.
- ① noise: not a count question; deterministic path, same seed and same Xenos move as 184.
- Later federations all ≤ 5; HadschHallas and Terrans unchanged in size.
- Health and timing clean (16 min).
- Result page has no `## 검수` section (command job).

Code changed: none this turn (scratch script only). Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Planning-side fix (bot turn, judgement → myself, test by Sonnet): when fed_sat5 is on, a federation over the
  cap is not a valid target for `federation-plan-upN` plans nor for the QIC/ore conversion follow-up verification
  (no "verified" follow-up through it), so the conversions at 134–135 are not made and pass/research stay open;
  unit test on the 184b step-130 and step-135 states (Xenos must not commit to the 10-satellite federation).
- (ㄴ) Then re-run the same game (≈16 min lab) and read the same table: violations 0, Xenos first federation later
  or absent, and whether Xenos' 3 federations survive.
- Open question for the user: Xenos here had no legal first federation ≤ 3 satellites in R3 at all (minimum 10). With
  the cap the first federation must wait for more buildings; the cap stays as set unless the user changes it.
Bot recommendation: (ㄱ) → (ㄴ).
