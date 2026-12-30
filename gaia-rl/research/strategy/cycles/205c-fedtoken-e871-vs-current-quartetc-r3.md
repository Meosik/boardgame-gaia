# Cycle 205c — current vs fed_token_e871 on quartet-c seeds — HadschHallas verdict, 3R

A = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json` (199 spec). B = `tools/teacher-current-allrules-advlead-bigbooster-fedtoken-cmp4-cap15-p4.json`:
A + switch `fed_token_e871` (owner_bans 25, R1–5: within the same federation route only the federation tile with the top E871 value; E871 · E873 · E879).
Queued 2026-12-30 by E881 (user 「계속 돌려」, Codex debate 1/1 · 2/2) because 205b changed one choice only (HadschHallas quartet-c-75715 R2).
Pre-registered verdict (queue note): (가) changed choice = B-arm FormFederation whose blocked_reasons hold `fed_token_e871 top <id>` equal to the formed
route's fed_family_key, counted by `lab/scratch_205b_act.py`; 0 → hold. (나) deciding faction = HadschHallas: if changed, R1–3 charges B ≥ A (seat mean)
and R1–3 federation count (federation_token_counts) not B < A → pass candidate; Xenos · Terrans · Ambas and the pooled number reference only;
readability line 25 / drift ±30. (다) pass = candidate only, adoption is the user's.
Xenos · Terrans · Ambas · HadschHallas, 24 new quartet-c seeds (94151–146575, not 75715 · 79300) × seat-swapped 2 games = 48 games, comparisons 4, cap 15 s,
4 processes, stop after R3, agentmaco, commit ebcd03b8, 14:54 → 15:31 (37 min). Result: lab/results/205c-fedtoken-e871-vs-current-quartetc-r3.md.

**Health: clean.** 48/48 games, 0 errors, 0 timeouts, 0 fallback timeouts, 0 federation-limit hits. Decisions A 3425 · B 3417
(HadschHallas 789 · 780), unsearched decisions 972 · 975.

## Charges in rounds 1–3 (the verdict)

`tools/charge_rounds.py` (charges.json, seat mean per pair; green federation token = 10 charges, E846).

| Faction | B parts | A | B | B−A | 95% CI | Pairs B > A / B < A / same | Activated pairs |
|---|---|---:|---:|---:|---|---:|---|
| HadschHallas (decides) | fed_token_e871 fired 7× | 114.7 | 113.5 | **−1.2** | [−4.7, +2.2] | 2 / 5 / 17 | 000 +8.0 · 001 −2.8 · 007 +15.6 · 008 −33.6 · 012 −5.8 · 017 −4.4 · 018 −7.0 (sum −30.0, mean −4.3; −30.0 / 24 = −1.25) |
| Ambas | not fired (cascade) | 128.3 | 126.1 | −2.3 | [−7.6, +3.0] | 3 / 2 / 19 | 008 −60.6 |
| Terrans | not fired (cascade) | 138.6 | 139.7 | +1.0 | [−0.0, +2.1] | 5 / 0 / 19 | |
| Xenos | not fired (cascade) | 155.6 | 155.7 | +0.1 | [−1.1, +1.3] | 4 / 1 / 19 | |
| **All (seat mean)** | | | | −0.6 | [−2.9, +1.7] | | 24 pairs |

Every non-zero difference sits in the 7 pairs where HadschHallas's choice changed (000 · 001 · 007 · 008 · 012 · 017 · 018); the other 17 pairs are
identical in both arms for all four factions. That shows no drift where decisions match, but it does not rule out natural variation inside the 7 changed
pairs (15 s cap timing after the first divergence); whether the first divergent decision is the token choice itself is checked in the pair-008 explain
(Codex debate 1/1). Per-pair values: B−A per pair from charges.json seats (corrected in debate 1/1 — first version halved them).
VP at the end of R3 (not the verdict): HadschHallas −0.9 [−2.0, +0.2], all −0.06.

HadschHallas: −1.2 charges, 2/5 pairs, all far inside the readability line 25 → **unreadable** in size. Federations R1–3 A 17 · B 16
(`federation_token_counts.py --by-arm`): pair-008 B formed only its R2 federation, A formed R2 + R3. By the letter of (나) both conditions fail
(charges B < A, federations B < A) → **not a pass candidate**.

## Activation (rounds 1–3, A → B)

`lab/scratch_205b_act.py` on the run dir:
- switch_hits = changed_choice_own_route = **7, all HadschHallas B** (205b: 1). Other factions 0.
- Tile changes, HadschHallas (tile kind: 2 = 8VP+1QIC, 3 = 8VP+2pw, 4 = 7VP+2ore, 5 = 7VP+6cr): A 5 ×9 · 3 ×3 · 4 ×1 → B 2 ×7 · 5 ×3 · 3 ×1 · 4 ×1.
  Seven pairs: 5 → 2 six times (000 · 001 · 007 · 012 · 017 R3, 008 R2), 3 → 2 once (018 R3). Only pair-008 is R2; 6/7 changes are in R3.
- Cascade: Ambas pair-007 R3 7VP+2ore → 8VP+1QIC (own unswitched choice) and pair-008 loses its R3 federation (A 18 · B 17). Terrans · Xenos tiles identical.
- Tile 1 (gray 12VP): 0 in both arms. Tile-number lists differ in 9 of 58 seat-games (7 HadschHallas, 2 Ambas).

## Reading (HANDOFF 1 order)

- ① noise: no drift in the 17 unchanged pairs, but variation inside the 7 changed pairs is not excluded; the effect is −4.3 charges per activation
  (one pair −33.6), inside the readability line.
- ② activation: fired as designed, 7 changes, all on the deciding faction, all to 8VP+1QIC (the E871 top value).
- ④ interaction: pair-008 is the one large loss — in A the 6 credits taken in R2 were followed by a second (R3) federation for HadschHallas, and Ambas
  also formed one more in R3; in B (QIC in R2) neither happened. Whether the credits paid for the R3 federation is not measured (n=1).
- ⑤ measurement window: 6/7 changes happen in R3. The same-round cascade is visible (the six R3 pairs range −7.0 to +15.6, sum +3.6; the R2
  pair-008 −33.6), but what the QIC or the 6 credits buy in R4 and later is not measured (Codex debate 2/2: limited to R4+).
- ⑦ source: not touched — the E871 value is not refuted by a 3R count of mostly-R3 choices.
- Health and timing clean, 37 min.

No code or deployment change. Switch stays off (default A). Lab queue empty.

Second-model review: the result page has no 검수 section.

## pair-008 explain (E883, owner 「계속해」)

`lab/scratch_205c_pair008.py <pair dir>` (decision logs of game-0-A03 and game-1-A12, compared move by move):
- The two games are identical for 92 decisions. **The first divergent decision is the token choice itself**: step 92, R2, HadschHallas (seat 3),
  same FormFederation hexes and satellite, token kind 5 (7VP+6cr, arm A) vs kind 2 (8VP+1QIC, arm B; `fed_token_e871 top 07f617ad`). So in this pair
  the difference is the switch, not timing noise before it (answers debate 1/1 finding 2 for pair-008; the other six pairs not checked).
- A (6 credits): step 95 `SpaceshipCreditTerraform -6,6` right away (R2), 97 explores Twilight, R3 106 `TwilightRangeBuild -6,2`, 111 academy -9,5,
  125 trading station -6,2, **133 second federation [-9,5 · -8,6 · -6,2 · -6,6]** — both new buildings of that federation come from the credit
  terraform and the Twilight build that followed.
- B (1 QIC): step 95 explores Rebellion, passes at 97 (R2 ends two moves earlier), R3 power action 7, `RebellionCreditsAndQic`, academy -9,5,
  `SpaceshipCreditTerraform -6,6` only at step 124, passes at 132 — no -6,2 build and no second federation by R3.
- Funds check (Codex debate 1/1, `lab/scratch_205c_pair008_state.py` via `tools/lab_env_run.py`, replay to steps 92 · 95 · 97): HadschHallas has
  credits 1 · ore 1 · QIC 0 at step 92 in both games. At step 95 A has **credits 7** and `SpaceshipCreditTerraform -6,6` is legal (taken; credits 7 → 2,
  ore 1 → 0); B has **credits 1 · QIC 1** and no credit terraform is legal (it explores Rebellion, 12 candidates). So the move was closed to B by
  money, not dropped by a plan change.
- Ambas (seat 2) diverges later as a cascade of the different board (game-1 builds -5,0 and federates at 126; game-0 builds 1,0 · 5,-5, no federation).
- Reading: here the 6 credits were spent at once on a credit terraform that became part of the next federation; the E871 value ranks QIC 15 over
  6 credits 14.2 without counting that immediate use (cash that unlocks an action this round). One pair — a lead, not a measured effect.

## Proposal (user decision, nothing queued)

- (ㄱ) Record fed_token_e871 as **not a pass candidate** (pre-registered (나) fails on both counts; size unreadable) and keep it off; move to the next
  E869–E876 value-table part as an owner_bans switch (bot turn: pick, code, test; A/B after Codex), choosing a part that fires in R1–R2.
- (ㄴ) 6R run on the 7 activated seeds × 2 = 14 games (≈45 min) to see QIC vs credits after R3 — reference only, since the verdict window is R1–3; needs
  the user to accept a 6R secondary for this part.
- (ㄷ) explain pair-008 R3 (why A's HadschHallas formed a second federation and B's did not; bot turn).
Bot recommendation: (ㄱ), with (ㄷ) folded into the same turn if cheap.
