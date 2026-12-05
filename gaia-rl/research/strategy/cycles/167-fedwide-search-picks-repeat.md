# Cycle 167 — 165 repeat (narrow vs wide, fed_round_keep off) — noise reference for 165/166, scenes to round 5

A = narrow (first-federation queue as before), B = wide (`fed_queue_wide`, E576–E579), both with `fed_round_keep` **off** —
the exact 165 setting run again (command job, not an A/B), so that 165 vs 167 measures same-setting noise (60 s budget,
parallel load) and 166 vs 167 measures `fed_round_keep` + noise. Queued 2026-12-05 by the user 「돌려」 (E585 debate 1/1,
Codex finding ② noise reference; HANDOFF E586).
Pre-registered reading (queue note): per arm and scene, first divergence (decision, round, before/after first federation);
because 165 ran without `seat_moves`, both comparisons are counted only on the records the three runs share
(`queue_turns`, `moves_of_the_round`, `first_federation`). If 166 vs 167 diverging scenes are **not clearly more** than
165 vs 167, the `fed_round_keep` effect is "not distinguishable from noise". One repeat = rough noise size; observation,
not an adoption verdict. Received resources are not evidence (E580 debate).
10 scenes (games 161–163, rounds 2–3; Bescods, BalTaks ×3, Xenos ×3, Nevlas ×3) → start of round 5, factory
`…_nevlastracks_qicore`, comparisons 4, cap 60 s, `--free`, one run per arm. agentmaco, commit c1461f3b,
17:05 → 18:03 (58 min). Result: lab/results/167-fedwide-search-picks-repeat.md.

**Health: clean.** 20/20 scene-arms, errors 0, exit 0; over 60 s = 3 (wide: 161/82, 162/70, 162/72), same count as 165 and
166. No second-model review section (command job).

## Counts (no charges verdict — command job, observation)

Summary lines of 167 are identical to 165: narrow turns 39 · compared 10 · won 2 · rescans 5; wide turns 49 · compared 16 ·
won 1 · differs 12 · won+differs 1 · rescans 2; narrow vs wide seat moves before the first federation differ in 6/10 scenes
(the same 6 as 165 and 166, same move lists).

Run-to-run comparison (`lab/scratch_167_compare.py`, same scene and arm; `first_federation` compared without its
`decision` field, which 165 did not record):

| Pair | Common records differ (of 20 scene-arms) | Seat moves differ (both recorded) | Scenes with moves changed before first federation |
|---|---:|---:|---:|
| 165 vs 167 (same setting = noise) | **0** | — (165 has none) | **0/10** |
| 166 vs 167 (fed_round_keep + noise) | 4 | 2 | **1/10** |
| 165 vs 166 (as in cycle 166) | 4 | — | 1/10 |

- 165 vs 167: every record equal on all 20 scene-arms, `charges_to_r4` equal on all 20.
- 166 vs 167, the 4 common-record differences: **161/90 BalTaks wide** — 167 forms at its 8th queue turn in round 3, 166
  first plays GaiaformerToQic + RebellionGainTechTile then forms (seat_moves first diverge at index 7, decision 126, round 3,
  before the first federation at 131); charges to R4 84.8 (167 = 165) vs 108.3 (166). The other 3 (161/97 wide, 162/70
  narrow, 163/66 narrow) differ only in the `rescan` field (166 `False`, 165/167 `None`) — a recording difference with the
  switch on, same moves, same compared/won.
- 166 vs 167 seat_moves also differ at **163/66 Nevlas wide**, index 17, decision 133 (round 3), after the first federation
  (111); charges to R4 93.9 (167 = 165) vs 96.0 (166).

## Activation

`fed_round_keep` was off in 165 and 167 and on in 166 (the only setting difference). Its footprint in 166 vs 167:
one scene where the move order before the declaration changed (161/90 BalTaks wide), one after the declaration
(163/66 Nevlas wide), `rescan` recorded as `False` instead of `None` on 3 more rows; narrow arm moves unchanged 10/10.

## Reading (HANDOFF 1 order)

- ① Noise: the repeat reproduced 165 exactly — 0/20 scene-arms differ on the shared records, charges equal everywhere, even
  with 3 decisions over 60 s. On these scenes the 60 s budget and parallel load did not change any move.
- Pre-registered test: 166 vs 167 = 1/10 scenes vs noise 0/10. By the pre-registered wording a one-scene difference is not
  "clearly more", so formally the `fed_round_keep` effect is **not distinguishable from noise** with one repeat. But the
  observed noise is zero, so the 161/90 divergence is not explained by repeat noise; the switch is the most likely cause.
  The direct test is already queued (169: 161/90 scene restored before the queue is saved, switch off/on, no clock).
- ② Activation: the switch acts on few decisions (1 scene before the declaration, 1 after) and not at all in the narrow
  arm — consistent with cycle 166.
- ③–⑦: not reached; this is an observation run.

No code or deployment change. Lab order after this: 168-fedwide-narrow-slot-decide → 169-fedroundkeep-toggle-baltaks
(both queued). `fed_round_keep` is default on since E590 (games use `…_qicore_fedround`).

## Proposal (user decision, nothing queued)

- (ㄱ) Wait for 168 and 169 (already queued, ~1.5 h together). 169 decides whether the 161/90 order change comes from
  `fed_round_keep` on the observe() path; if clean, one game with `…_qicore_fedround` (E590 (4)).
- (ㄴ) A second repeat of 165 is not needed: the noise reference came out zero.
Bot recommendation: (ㄱ).
