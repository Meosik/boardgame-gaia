# Cycle 191 — prefilter replay of 190c Ambas step 207 — decision time with banned/pruned candidates dropped before ranking, one decision

Command, no A/B. Code = ec7f3fd (`tools/prefilter.py`, installed from `owner_bans.install`): banned, pruned and
dominated (same federation with more satellites) candidates are dropped before ranking, for every faction.
Queued 2026-12-15 by E738 (user 「그렇게 수정해. 모든 종족이 적용되게」), commit 7d149196.
Pre-registered: ① decision time (`time` real) far below the recorded 313 s (target ≤ 60 s) ② chosen move = Build 2,-2
(not a verdict; no plan memory in the replay) ③ number of root candidates blocked with a prefilter reason. Error or
'No eligible' = failure.
Seed quartet-c-75715, 190c pair-000/game-0-A02, step 207 (Ambas R5, 13,087 candidates), `explain_decision.py --top 8`,
190c engine copy reused, agentmaco, 21:16 → 21:23 (6 min 43 s). Result: lab/results/191-prefilter-s207-timing.md.

**Health: clean.** Exit 0, no error, no 'No eligible'. Four plans compared, all finished.

## Result (no charges — single-decision timing command)

| Item | 190c game record | 191 replay (prefilter) |
|---|---:|---:|
| Decision time | 313 s (root_rank 131.8 + plan search 181) | **403 s** (`time` real 6m43s, whole command incl. replay to step 207) |
| Chosen move | Build 2,-2 | Build 1,-6 (plan `fed-seed@1,-6` 76.65 > `current-choice` 68.87) |
| Root rank of 2,-2 | — | 1st, 2.45 |
| Root rank of 1,-6 | — | outside top 8, −9.01 |
| Prefilter-blocked count | — | **not printed** |

① **Not met**: 403 s > 313 s, target 60 s far away. ② differs — the plan search picked a federation-seed mine
(1,-6) that root ranking put at −9.01; expected without the game's plan memory, not a verdict. ③ **not measured**:
`explain_decision` prints only the top 8 and no reason counts; no FormFederation is in the top 8, which fits a block
but does not prove the prefilter fired.

## Activation

Not shown. What the code (`tools/prefilter.py`) says:
- `drops()` runs per rank call: `prune_indices` plus `fed_sat_ok` · `artifact_refill_ok` · `burn_floor_ok` per
  candidate (13,087 × 3 checks) plus a JSON-key grouping of every FormFederation. Its own cost is unmeasured.
- `_native_rank` (NativeFactionTeacher) narrows forks through `commitments`; `_block_rank` (CurrentActionTeacher,
  StateDeltaTeacher) calls the original `rank` **first** and blocks after — no time saved on those paths.
- Plan search rollouts call `rank` again at each node, so `drops()` repeats there.
- The game's 313 s came from the lab game process; the replay's 403 s also includes loading and replaying to step 207
  and the four plan searches in this process. The two numbers are not the same measurement.

## Reading (HANDOFF 1 order)

- ① noise: one decision, but a 90 s increase on a 60 s target is no near miss.
- ② activation: unknown — no switch_hits or blocked-reason count in the output. First thing to measure.
- ③ implementation: likely. `_block_rank` saves nothing by design, and `drops()` is O(candidates × checks) on every
  rank call including rollouts. Whether root_rank itself got faster cannot be read from a single `time` total.
- ④–⑦ not reached.
- No reviewer section on the result page.

No code or deployment change. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Timing breakdown command at the same step (lab, ≈10–15 min): replay to 207, then time separately: loading/replay,
  `drops()` alone (with counts per reason), `NativeFactionTeacher.rank` with the prefilter vs `rank.__wrapped__`
  without it, and the plan search; plus cProfile top 20 of the whole decision. Decides between "prefilter not firing",
  "drops() too slow", and "the time is in the plan search, not root ranking".
- (ㄴ) Fix from (ㄱ) (bot turn + Sonnet): cache `drops()` per snapshot identity, move `_block_rank` to filter before
  the original rank, cut federation candidates at generation if the cost is there.
- (ㄷ) The other seed game (≈75 min) only after the time is under the target.
Bot recommendation: (ㄱ) → (ㄴ).
