# Cycle 148b — 147 game rerun with the E392 fixed opening — failed again in round 1, 6R planned

A = B = `…_formedmine_fednav` cap60-p2, 4 comparisons, all four seats the same teacher (147 stack: fed_absorb ·
fed_prep · nav_good · good_by_cost · fed_group2, E383–E387) + the E392 fixed opening (completion = academy only, one
extra mine only when payable without conversions, free choice when no direct/funded academy step). Queued 11-29 by
the user (「다시 시험 한번 해볼까?」, one-game exception of the theory phase) after 148 failed on the frozen-teacher
check (E395). Goal (E394): every seat ≥3 federations. Pre-registered verdict: none (observation).
e362-20388 Firaks/Itars/BalTaks/Xenos, 1 game (`--single`), 6R planned, agentmaco, commit 349d2a1,
23:37:31 → 23:44:27 (≈7 min). Result: lab/results/148b-fednav-academy-one-game.md.

**Health: failed (0/1 game, `failure: error`).** Same place as 147 and 147r: 26 decisions recorded (A 11 · B 15,
the A/B split is only the seat label of a single game), then BalTaks' turn — decision 26 of round 1 — crashes in a
comparison rollout with `No eligible continuation`. Before it: fallback timeouts 0, timeouts 0. Exit code 0 (the
runner records the failed game).

## Charges in rounds 1–3 (the verdict)

None — no game finished. Federation goal (E394): not measurable.

## Activation (dump, not a tool count)

One dump, this time in the game folder (E391 path fix works):
`pair-000/game-0-A02/no-continuation-1983774-1795963463632152539.json.gz` — rollout step 35, seat 2 BalTaks, round 1
action phase, structures research lab ×2 (-9,2 · 1,-2) + mine 2,-2, resources ore 1 · credits 4 · QIC 1 · power 3/0/0.
11 candidates, **all blocked**:
- 8 by 「fixed opening takes priority」 (`fixed.py:253`): 4 mine builds (-6,1 · -7,0 · 1,-3 · 2,1), gaiaformer→QIC,
  3 passes;
- 3 by 「prune: pruning tables (E362)」 (`teacher_patches.py:6366`): ore→credit, ore→power, QIC→ore.

So the fixed opening chose the `fund-opening` branch (`direct` empty, `funded` ⊆ the three conversions — which of them
is hidden because `prune_scores` overwrites the earlier reason), and the E362 conversion prune then blocked exactly
those. Academy from a lab costs 6 ore · 6 credits; BalTaks has 1 ore + 1 QIC = at most 2 ore this turn, so the academy
was unreachable and E392's intended "free choice" never happened.

## Reading (HANDOFF 1 order)

- ① noise: no — deterministic third reproduction (147, 147r, 148b), same decision.
- ② activation: the E392 change fired as written but does not cover this state. `fixed.py:216–222` counts a
  candidate as `funded` when it raises any missing resource at all (QIC→ore: ore 1→2), with no check that the academy
  becomes payable this turn. E392's "자금이 안 되면 자유 선택" therefore only triggers when no conversion moves any
  missing resource — almost never.
- ④ interaction: the cause named in E390/E391 stands — fixed opening keeps only partial-funding conversions, the
  E362 prune (`_prune_convs`, `teacher_patches.py:6352–6355`) blocks them; its guard `len(blocked | convs) <
  len(candidates)` counts indices, not candidates still live after earlier filters, so it can empty the menu.
- ③ scope: E391's alternative (ㄱ') was never implemented; E392 changed completion and the extra mine only.
- Health: no code reached round 2, so nothing about federations or the five fed parts.

No code or deployment change in this cycle. Queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) `fixed.py` funding test = reachability: a conversion/action counts as `funded` only when, after it, the academy
  (6 ore · 6 credits) is payable this turn using the resources and conversions still available; otherwise go to the
  free-choice path (E392 intent, memory "QIC→ore only for big buildings"). Unit test on this dump: candidates remain,
  mine builds/pass allowed, conversions not forced. Bot turn; `fixed.py` is in the frozen teacher → FROZEN.json
  re-record is a user command (E395 lesson: same commit).
- (ㄴ) safety in `prune_scores`: never block the last live (not-already-blocked) candidates — count live candidates,
  not indices. Bot turn, `tools/` only.
- (ㄷ) after (ㄱ)+(ㄴ): 148 game again (≈10 min–2 h, user confirmation, theory-phase exception).
Bot recommendation: (ㄱ)+(ㄴ) in one bot turn → user re-records FROZEN.json → (ㄷ).
