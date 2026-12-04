# Cycle 160 — one game with the queues, big_first and queue_order — FAILED in round 4 (bug in queue_order), 6R planned

A = B = `tools/teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward-labtwo-tsspare-pilab-fedpower-fedqueue-roundqueue-bigfirst-order-cap60-p2.json`
(159's teacher + `fed_queue` E535, `round_queue` E537–E538, `big_first` E541, `queue_order` E543). Queued 2026-12-04, user 「돌려」 (E544).
Pre-registered verdict: none (one game, four rules change together). Read alongside: the list ①–⑧ in the queue note.
e362-20388 Bescods / Itars / BalTaks / Xenos, one game, comparisons 4, cap 60 s, agentmaco, commit 9e943d9d,
2026-12-04 18:30 → 18:51 (21 min). Result: lab/results/160-queue-order-one-game.md.

**Health: failed.** 0 of 1 games complete: the worker stopped at step 192 (round 4, Itars to move) with
`RuntimeError: no legal decisions for player 3` from `queue_order.takeable` (`tools/queue_order.py:89`). The job's exit code is 0
although the game failed. Before the stop: 192 decisions, 46 with finished comparisons, 0 fallback timeouts; decision time mean 6.6 s,
median 0.26 s, max 60.1 s, 2 over 60 s. The result page has no second-model review section.

## Cause (`lab/scratch_160_crash.py <game dir>`, replay of the log)

`takeable` asks the engine what each opponent still in the round could do, and writes the opponent's **seat number** into
`ActionPhase.active_player`. The engine reads that field as a **position in `turn_order`** (`gaia-engine/src/rules/ai.rs:45`).
At the stop `turn_order` was [0, 1, 3, 2] and Bescods and Xenos had passed: the question about BalTaks (seat 2) went to position 2 = Xenos,
who had passed and has no move, so the engine raised the error. BalTaks itself had moves.

The same mistake gave wrong answers without an error from round 2 on. Over the action-phase decisions of the log, stop position included:

| Round | Decisions | With at least one wrong seat | With an error |
|---|---:|---:|---:|
| 1 | 45 | 0 | 0 |
| 2 | 29 | 28 | 3 |
| 3 | 38 | 31 | 4 |
| 4 (to the stop) | 28 | 26 | 1 |

Of 340 questions about an opponent, 204 reached the right seat, 80 another opponent, 48 the player to move itself, 8 gave the error.
With `turn_order.index(seat)` all 340 reach the right seat. These are the questions `takeable` would ask at every such position; the game
asks them only where a comparison is ordered, so the number of wrong answers actually used is smaller and was not logged.

## Until the stop (reference only)

- Charges in rounds 1–3 (`lab/scratch_151d_charges.py`): Bescods 207.8, Itars 171.6, BalTaks 202.7, Xenos 98.2
  (159: 230.3, 145.2, 200.5, 126.2). Not a verdict: one game, four rules, and `queue_order` was wrong from round 2.
- Federations formed (log): Bescods R2 and R4, Itars R2, Xenos R2, BalTaks R3. Final counts and building power are unknown.
- Itars built the Science academy in round 1 (step 50), which `big_first` is for; 159 built neither academy nor institute in round 1.
- Order (`lab/scratch_159_order.py`): power action possible first 11 times: played then 4, later 5, never 2 (159, whole game: 7, 2, 5 of 14).
  The script does not know urgent moves, so "later" is not always against the rule.
- ⑤, ⑦ and ⑧ of the queue note were not evaluated: the game is not complete.

## Reading (HANDOFF 1 order)

- ③ implementation: the bug is in `queue_order`, not in the idea or the source. Nothing can be read about the effect of the order rule.
- The tests missed it: the order tests replace `takeable`, and the one test that calls it checks only that something is found, not whose moves.
- E543's six scenes from 159 used the same function. Scenes in round 2 or later (Xenos R3 "urgent mine first", BalTaks R4
  "one power to credit first") may rest on wrong urgent moves; they have to be computed again. Round 1 scenes are not affected while the
  turn order equals the seat order.

No code or deployment change in this cycle. Lab queue empty; the theory phase stays.

## Proposal (user decision, nothing queued)

- (ㄱ) Fix `takeable` (position in `turn_order`), add tests with a turn order that differs from the seats and a passed opponent, then compute
  the stop position and E543's scenes again. Bot turn, no game.
- (ㄴ) The same game again after (ㄱ), about 1–1.5 lab hours, on the user's 「돌려」.

Bot recommendation: (ㄱ), then (ㄴ).

**(ㄱ) done (E546, commit 4286ccc)**: the stop position no longer raises an error, and E543's six scenes were computed again
(table in `research/strategy/round-plan-design.md`, last section). (ㄴ) waits for the user's 「돌려」.
