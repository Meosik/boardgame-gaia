# Cycle 192f — 192e spec, same seed — target_mine all factions + credit tile over track_first + pa_first, 6R

Single game (command, observation, no verdict). Spec = 192e (`teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`,
engine flags satellite cap 4,5 + one route, 15 s cap, 4 processes). Changed: code only — target_mine for all factions
R2–R5 (9bd8286, E752), Ambas · Lantids 4-credit tile at the first lab · academy not blocked by track_first (5bfa705, E754),
owner_bans 9 `pa_first` (no 3+ power free conversion while a legal power action is open, bfe46c1, E755).
Queued 2026-12-16 by E756 (user 「진행해」). Pre-registered reading (no verdict): ① health, max decision s (192e 15.1)
② Ambas first lab tile = 4-credit (3)?, R1 7-credit power action, round-start credits · ore, pa_first hits, main actions
left at pass ③ first federation ≤ R3 (192e 4/4), federations (8), forming → mine delay, R1–3 charges and final VP for
reference, first decision that differs from 192e ④ VP by source. One game, no generalisation.
Xenos · Terrans · Ambas · HadschHallas, quartet-c-75715, 1 game, 6R, agentmaco, commit 815d3baf,
01:17:23 → 01:23:39 (6.3 min). Result: lab/results/192f-creditfix-seed2-one-game.md.

**Health: clean.** 1/1 complete, errors · timeouts · fallbacks 0. Decisions 318 (192e 339), decision time sum 371 s
(320), **max 15.0 s** (15.1), decisions > 10 s: 9 (6). (`lab/scratch_192f_compare.py`)

## Charges in rounds 1–3 (reference only — single game, no pair)

| Faction | 192e | 192f | Δ |
|---|---:|---:|---:|
| Xenos | 251 | 189 | −62 |
| Terrans | 85 | 158 | +73 |
| Ambas | 120 | 116 | −4 |
| HadschHallas | 125 | 123 | −2 |

`lab/scratch_192e_charges.py --games <run>` (= `charge_rounds.py` with the engine flags). Xenos and Terrans move past the
±30 drift, but the game diverges at R1 step 18 (below), so neither is attributable to one change.
Final VP (reference): 103 · 136 · **75** · **44** (192e 132 · 87 · 26 · 72).

## Activation

- **First divergence from 192e: R1 step 18, Ambas** — 192e built a mine on 0,-4, 192f took the range booster ship
  exploration (Eclipse) first (`lab/scratch_192f_compare.py`).
- **Ambas first lab tile = 4-credit tile (3)**, R1 step 33 (`lab/scratch_192f_check.py`). Academy R3 took tile 4.
- **R1 power action**: Ambas took id 6 (1-terraform mine on -6,0), not the 7-credit action; Xenos took id 3 in R1.
- **Ambas credits at round start** R1–R6: 15 · 7 · 9 · 5 · 12 · 16 (192e 0–6), ore R5 11 (`lab/scratch_resource_balance.py`).
  Ambas mines at pass 4 → 5 → 6 → 8 → 8 → 8, trading stations R4 · R5 · R6, PI R6; 75 VP (federation +16, Eclipse +7,
  R4 −3 · R5 +12 · R6 +24; `lab/scratch_vp_by_source.py`). The 192e R4–R5 stall is gone.
- **pa_first fired**: Terrans R4 step 191 pass decision shows 2 candidates blocked by "owner 2026-12-16: a power action
  before a 3+ power …" (`lab/scratch_early_pass.py`). Footprint only, no total count (the blocked-reason scan in
  `scratch_192f_check.py` found 0 — the reason is recorded only on the pass decisions).
- **First federation ≤ R3: 1/4** (192e 4/4). HadschHallas R2; Terrans R4; Xenos R5; Ambas R5. Federations Xenos 3 (R5 · R5 ·
  R6) · Terrans 2 (R4 · R6) · Ambas 2 (R5 · R5) · HadschHallas 2 (R2 · R5) = 9 (192e 8) (`federation_token_counts.py` in
  the result).
- **Ambas passed in R4 (step 183) with 6 FormFederation candidates legal** and 2 upgrades, power 1/9/0, credits 5, ore 2
  (`lab/scratch_early_pass.py`); it formed in R5 step 208.
- **HadschHallas 44 VP**: credits 0 at the R2 · R3 · R4 · R6 pass, end goals + rest 0 (192e 16), end tracks 8 (12).
  Federations R2 · R5, PI R4.

## Reading (HANDOFF 1 order)

- Credit tile (E754): ② activation confirmed — Ambas took the 4-credit tile at the first lab, credits no longer sit at
  0–6, and the 192e R4–R5 Ambas stall is absent (26 → 75 VP). ① one game, diverged at R1 step 18: footprint, not effect.
- pa_first (E755): ② fires (Terrans R4), count not measured.
- target_mine (E752): not counted this turn.
- **New regression candidate — first federation ≤ R3 fell 4/4 → 1/4.** fed_by_r3 was 4/4 in 192e and 3/4 · 4/4 in 187 · 188.
  Cause not measured: whether the three seats had a legal federation in R1–R3 (no chance = plan side, ③/④ with
  target_mine pulling mines over upgrades) or had one and did not take it (ban/search side). Ambas passing R4 with 6
  legal federations points to ④.
- HadschHallas 44 VP: credits 0 at most passes, no end-goal points; ③/④ candidate, unmeasured.
- Health: clean, time up 16 % with fewer decisions (9 decisions > 10 s).
- No reviewer section on the result page.

No code or deploy change. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) First-federation drop: `federation_chances.py` on 192f (legal federation chances by seat · round R1–R3) and the
  blocked reasons at Ambas R4 step 183 (explain, bot turn, ≈10 min).
- (ㄴ) HadschHallas 44: credits flow R2–R4 and end-goal tiles (bot turn).
- (ㄷ) Other seeds, several games (≈6 min/game, seed count is the user's).
Bot recommendation: (ㄱ) first — federation ≤ R3 was the user's rule; (ㄴ) in the same turn; (ㄷ) after.
