# Cycle 179 — teacher_current + own3, one game — decision time check, rounds 0–3

A = B = `tools/teacher-current-own3-cmp8-cap60-p2.json` (teacher_current + switch `own3`: a rounds 1–3 comparison
stops after the root seat's 3rd own turn and takes the charge leaf there; 8 comparisons, 60 s cap, 2 processes —
same budget as 175 arm A). All four seats the same teacher (`--single`). Queued 2026-12-12 by the user
(「1판, 내가 리플레이 볼래」, HANDOFF E629). Pre-registered: no verdict (user replay); time criterion set by the user:
decision time p90 in rounds 1–3 ≤ 20 s passes. Read alongside: health, `switch_hits` own3 count, seat charges (reference).
Quartet a (Firaks · Ivits · Lantids · Nevlas), seed quartet-a-77579 (used in 175), 1 game, stop at the start of round 4,
agentmaco, commit 674aacf5, 14:51 → 15:21 (30 min). Result: lab/results/179-own3-one-game.md.

**Health: clean.** 1/1 game complete, errors 0, timeouts 0, fallback-timeout decisions 0. Decisions 167
(setup 11, R1 44 · R2 56 · R3 56). Decisions with unsearched comparisons (cap hit) in R1–3: 33/156.

## Decision time (the pre-registered criterion) — `lab/scratch_179_times.py`

| | n | median | mean | p90 | max | ≥ 60 s | > 20 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| 179 R1–3 (own3) | 156 | 0.2 | 8.8 | **48.4** | 60.1 | 13 (8.3%) | 25 |
| 179 R1 / R2 / R3 | 44 / 56 / 56 | 0.2 / 0.2 / 0.2 | 16.1 / 7.9 / 3.9 | 60.1 / 38.8 / 9.2 | 60 | 10 / 2 / 1 | 12 / 10 / 3 |
| 175 arm A R1–3 (no own3, 24 games) | 1750 | 0.3 | 10.3 | 60.0 | 63.9 | 193 (11.0%) | 332 |
| 175 A R1 / R2 / R3 | 683 / 454 / 613 | 0.2 / 0.3 / 0.3 | 12.6 / 12.5 / 6.1 | 60.0 / 60.0 / 23.1 | | 119 / 48 / 26 | |

**Time criterion: fails** (p90 48.4 s > 20 s). One game against 24 — the R2/R3 drop is not readable as an effect.

## Charges in rounds 1–3 (reference only, no verdict)

Not counted: `charge_rounds.py` replay with the work-tree engine stops (`candidate index 172 is out of bounds`, engine
differs from the run's copy); the run's engine copy path was not allowed in this turn. VP at the start of round 4
(reference): seats 0–3 = 9 · 15 · 4 · 6. Replay posting is lab's job (no `watch_replay` line on the result page).

## Activation

- `switch_hits` own3 = **0 / 167 decisions** (decisions.jsonl). Expected 0 for comparisons inside the 2 worker processes
  (E629), but 14 R1 comparisons ran in the main process (status `sequential` 9, `sequential-expired` 5) and also show none.
- Comparison durations (`timing.comparisons`, ended − started): median R1 **16.6 s** (n 76) · R2 11.8 s · R3 3.2 s.
  Reference only: R3 comparisons also end at the round-4 start before 3 own turns (teacher_patches.py:2109) and per-ply
  cost by round is not controlled, so these durations neither show nor rule out the 3-turn stop (reviewer, debate 1/1).
- Not proven: 175 has no per-comparison timing (added f1c6db6 after it), and the hit is logged only when the rollout
  snapshot has the root decision's step count (`root_switch_hits`, teacher_patches.py:9969).

## Reading (HANDOFF 1 order)

- ① noise: one game; the time criterion is read per decision (156), and it fails by a wide margin (48 vs 20 s).
- ② activation — **applies first**: no hit anywhere, including 14 main-process comparisons (durations not evidence). Candidates to check: the
  `to_round4` horizon in `install_charge_r3` (teacher_patches.py:2108) not being the one the rollout calls (a wrapper
  holding its own `reached_horizon`, cf. the geodens_guide comment), the turn counter (`_own_limit_reached`, :2062,
  `current_player` / `_action_phase`), or the hit logged on a snapshot whose steps differ from the root.
- ③–⑦ not reached: own3 has not been measured yet; nothing is said about the source claim (user's "내 앞 3수").
- Health clean; 60 s cap still hit in 8.3% of R1–3 decisions (175 A 11.0%).
- Reviewer section: the result page has no `## 검수` section (command job).

No code or deployment change. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Bot-turn debug of own3 activation: replay one R1 decision of this game with own3 on, in the main process, and count
  per rollout the own-turn count, the end reason (round 4 / own3 / limit / deadline) and whether the stop check was called; fix and add a test that a real `teacher_current(switches=['own3'])`
  rollout stops at 3 own turns. Bot turn, no lab hours.
- (ㄴ) After the fix, re-run the same one game (≈30 min) to read the time criterion again; the A/B (seeds, charge
  non-inferiority) waits for the user's numbers (E629).
Bot recommendation: (ㄱ) then (ㄴ).

## Follow-up (E631, debug of (ㄱ))

Replay of decision 12 (R1, Lantids, recorded 60.1 s) in the main process (`lab/scratch_179_own3_debug.py`): the stop check ran
every step, but all 3 rollouts reached round 4 with the own-turn count at 2 (134 · 114 · 113 steps). Cause: engine states
keep `current_player` at 0; the seat to move is `phase.ActionPhase.active_player`, so other seats' turns were never seen
(the unit tests used fake states). Fix d0611de (`_turn_seat`, real-engine test; test_switches 16 · test_teacher_patches 316
pass). After the fix the same decision: all 3 rollouts stop in round 1 after 3 own turns (19 · 19 · 17 steps, own3 hit logged),
45.7 → 4.4 s for 3 comparisons. **179 was in effect a game without own3**; the time criterion is not measured yet.
