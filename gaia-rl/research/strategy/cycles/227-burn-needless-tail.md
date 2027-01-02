# Cycle 227 — burn_route_r1 off vs on — 223 seat, one more decision past the record end (--tail), R1

A = switches off. B = `burn_route_r1` on (E919 design, E920 switch 4ff2f76 · dd604e1 · 3d733db: `owner_bans.pa_first_scores`
R1 exception + `teacher_patches.burn_needless_scores` = forbid a power burn when an academy upgrade opens within 4
non-burn steps). Queued 2027-01-02 by E922 (ㄱ) ⏩ (Codex clean, debate 1/1), tool E923 (`lab/scratch_221_replay.py --tail`
+ burn_needless spy, 497c741: live burn candidates at the root before this rule, newly blocked, called).
Pre-registered verdict (queue note): both runs 0 exceptions · exit 0; on: called True · live_burns ≥1 · newly_blocked =
live_burns · chosen move not BurnPower → "the new rule blocks the burn at that decision"; on: called False · former True →
"gaiaformer rule returns first"; live_burns 0 → "no burn candidate at that decision"; off is reference. No effect verdict.
Seat: 223 run pair-006/game-1-A13 (quartet-b-71801) s3 BalTaks, arm A; the record ends at R1 step 40 where the original
game raised `No eligible continuation` (E914). Replay of 9 recorded decisions + 1 tail decision, lab host,
commit 0eb93122, 15:34:27 → 15:34:47 (20 s). Result: lab/results/227-burn-needless-tail.md.

**Health: clean.** Both runs exit 0, 0 exceptions; 9/9 recorded decisions agree in both; the tail decision (the one that
raised in the original game) now returns a move in both runs → the E914 (ㄱ) exception no longer reproduces at this seat
with the current code (08edbc0 gaiaformer→QIC budget, a37cda5 budget never empties the menu).

## Charges in rounds 1–3 (the verdict)

Not applicable — a one-seat replay, no charge verdict registered.

## Activation (scratch_221_replay.py --tail output)

| Decision | Chosen (both runs) | off: burn_needless | on: called · live_burns · newly_blocked |
|---|---|---|---|
| R1 step 17 | ResearchAdvance GaiaProject | not called | True · 1 · 0 |
| R1 step 23 | GaiaformerToQic | not called | True · 2 · 0 |
| R1 step 24 | ExploreSpaceship Eclipse | not called | True · 2 · 0 |
| R1 step 29 | Upgrade TS 5,-4 | not called | True · 2 · 0 |
| R1 step 34 | Upgrade RL 5,-4 (tile 4) | not called | True · 2 · 0 |
| **R1 tail (old step 40)** | **PowerToOre** | not called | **True · 3 · 0** |

Gaiaformer rule (`former`) False everywhere; root hits identical off/on (own3, prefilter at the tail). R1 burns recorded 0 ·
chosen 0 in both. Off/on choose the same move at every decision.

## Reading (HANDOFF 1 order)

- Pre-registered branches: none matches. The rule ran (called True) with 3 live burns at the tail and blocked none, yet
  the teacher did not burn (PowerToOre). This is a fourth outcome: "rule active, found no non-burn academy path, burn
  not chosen anyway".
- ② activation: the switch is wired (called only when on) but in both seats it has now changed 0 moves (226: 222 seat 0
  hits, correct — burn needed; 227: 223 seat 0 blocks). The E920 dump result "223 = burn forbidden (gaiaformer → QIC →
  ore 2 → academy)" came from a back-computed pre-burn state; at the real tail state the path was not found. The
  difference between the two states is **unchecked**: the gaiaformer → QIC at step 23 does not explain it by itself,
  because the 223 exception dump still holds 1 gaiaformer (Codex memo, E925). Not investigated further because the chosen
  move is not a burn either way.
- Closed (E925, after a clean Codex round): burn_route_r1 not adopted, code kept, switch off; E914 (ㄱ) resolved.
- ③ the failure that started this thread (E914 (ㄱ) BalTaks `No eligible continuation`) is gone at this seat with the
  switch off — so the fix was a37cda5/08edbc0, not burn_route_r1.
- Observed frequency of a burn the rule would block: 0 of 2 seats → no A/B can read it.

No code or deployment change. Switch stays off. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Close the burn_route_r1 thread: not adopted for BalTaks (0 effective blocks in 2 seats, the exception it was meant
  to address is fixed by a37cda5/08edbc0); keep the code, switch off. E914 (ㄱ) counts as resolved. Cost: none.
- (ㄴ) Optional: dump `burn_needless_scores`' path search at the real tail state to confirm the "former already spent"
  reading (bot turn). Low value since the switch is not adopted.
- (ㄷ) Back to the PPO gate line: E914 (ㄷ) = E913 (ㄱ) 208 Hadsch Halla in-federation upgrade explain (bot turn).
Bot recommendation: (ㄱ) → (ㄷ); skip (ㄴ).
