# Cycle 150a — unit tests for fed_gather (distance 3) — command, no games

No A/B. This job ran `gaia-rl/tools/test_teacher_patches.py` in the lab because bot turns cannot run python. Commit 680d317
added fed_gather: a mine more than 3 hexes from our buildings outside federations is dropped when a nearer mine
survives the other filters. It sits on top of fed_spread (2d41adb, 41e5b14) and the P4 formed-Gaia fix (70b7f14).
Queued 2026-11-30 together with 150b (user 「3으로 한번 해봐. 연방이 3개 만들어 지는지」).
Pre-registered health check (no verdict): exit code 0 and every test in test_teacher_patches passes, FedGatherTests
and FedSpreadTests included. If this fails, 150b is void.
Host agentmaco, commit 680d317, 2026-11-30 16:50:22 → 16:50:34 (12 s). Result: lab/results/150a-test-fedgather.md.

**Health: clean.** Exit code 0, `Ran 192 tests … OK`, 0 FAIL and 0 ERROR (count over the result .json).
The file defines 192 `def test_` methods (`grep -c`), so every test ran, including the
`FedSpreadTests` (line 3556) and `FedGatherTests` (line 3657) classes. The result page shows only the tail of the
log, so the fed_gather test names are not printed. They passed because the total is OK.

## Charges in rounds 1–3 (the verdict)

None. This is a test job.

## Activation

None. No games were played. Activation in a real game is checked with 150b (same seed and command as 149,
factory `…-fedspread-gather3-cap60-p2`).

## Reading (HANDOFF 1 order)

- The unit tests cover the code as written in 680d317. They do not show that fed_gather fires in a game or that
  seats reach 3 federations. That is what 150b observes.
- No code or deployment changes. Lab: 150b is next (≈2 h, limit 4 h).

## Proposal (user decision, nothing queued)

- (ㄱ) Wait for 150b. The review turn reads: game completes; federations per seat (E406 gate ≥3) and unused
  federation tokens; how many candidates fed_gather dropped; building clusters side by side with 149
  (`tools/fed_split.py`). Bot turn, no lab hours added.
Bot recommendation: (ㄱ).
