# Cycle 186 — 185b spec + E711–E715 (place room 1, expansion terraform, Itars pref, place audit, bigbooster_value + needs_per_booster) — one observation game, 6R

A = B = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap60-p2.json` (teacher_current + place_rules + own3 +
18 faction rule switches + advanced_lead + `bigbooster_value` (E715) + `needs_per_booster` (E710)), engine with
E711 (place step 2 room ≥1), E712 (expansion factions' terraform steps), E713 (Itars preference), E714 (place audit).
Queued 2026-12-14 by the user 「4 5는 그냥 한게임 돌려서 연방 되는지 확인」 (E715).
Pre-registered: observation, no verdict. Read ① health ② federations per seat and round (`federation_token_counts`),
3-fed seats vs 185b ③ start sites and `place_rules_split` vs 185b ④ start booster: big-building booster holder had a
planned big building? big buildings at the R1 pass ⑤ R1–3 charges vs 185b (reference). One game, no generalisation.
Ambas · HadschHallas · Xenos · Terrans (seats 0–3), quartet-c-79300 (= 185b), 1 game, 4 comparisons, cap 60 s, 6R,
agentmaco, commit a3495c1b, 12:26 → 12:41 (15 min). Result: lab/results/186-bigbooster-fed-one-game.md.

**Health: clean.** 1/1 complete, errors 0, timeouts 0, fallback-timeout decisions 0, decisions 371 (= 185b).
No review section on the result page (command job).

## Federations (the main read, no verdict)

| Seat | Faction | Federations | Rounds (`federation_token_counts`) |
|---|---|---:|---|
| 0 | Ambas | 2 | R4, R6 |
| 1 | HadschHallas | 2 | R3, R4 |
| 2 | Xenos | **3** | R4, R5, R6 |
| 3 | Terrans | 1 | R3 |

3-federation seats 1/4. Final 110 · 112 · 102 · 111. **All the same as 185b**: the decision sequence from the first
booster pick (decision 9) to the end is identical to 185b, 362/362 actions (`lab/scratch_186_compare.py`), so
federations, R1–3 charges (150 · 172 · 116 · 213) and scores are 185b's.

## Activation

- **Start sites**: same set as 185b for all four seats; only Xenos' first two mines swap order (-6,0 first now,
  -1,4 second — 185's order back). No building moved, so E711–E713 did not change a site on this map (Itars absent).
- **Start boosters** (`lab/scratch_186_booster.py`, engine replay of `booster_tier_value` at each pick, R1 pass
  big buildings): the switch fired as written, but every pick stayed the same as 185b.

| Seat (pick order) | First opening | Big-booster (4) value | Best other | Took | PI/AC at R1 pass |
|---|---|---:|---|---|---:|
| Terrans (1st) | 1RL+4M (no big) | 3.0 | 8 (range) 10.0 | 8 | 0 |
| Xenos (2nd) | 1RL+5M (no big) | 8.0 | 12 · 10.4 (key tier 1) | 12 | 0 |
| HadschHallas (3rd) | 1AC+1M | 9.0 | 13 · 9.0 (key tier 1) | 13 | 0 |
| Ambas (4th) | **1AC+1M** | **9.0** (full pass points) | 3 (mine 1 VP) 5.0 | **4** | **0** |

  Terrans' no-plan case shows the rule working (4 drops to 3.0, below booster 3's 8.0). Ambas had a planned academy
  (opening 1AC+1M), so 4 kept full pass points and beat booster 3 — but in R1 Ambas built a trading station and a
  research lab instead (`upgrade_counts.py --rounds 1-1`: Ambas TS 1 · RL 1 · PI 0 · AC 0), passed with 0 big
  buildings and took booster 11. HadschHallas also opened 1AC+1M and built 2 TS + 1 RL, no academy.
- **Place audit (E714)**: absent from the decision log. `install_place_rules_choose` writes `place_rules_key`,
  `place_rules_keys`, `place_rules_split` into `last_audit` (teacher_patches.py:7475–7479), but the row writer in
  `tools/teacher_ab.py` (around line 309–320) copies only named fields and none of these → item ③ unreadable.

## Reading (HANDOFF 1 order)

- Federations unchanged (2 · 2 · 3 · 1): ② the booster switch fired but changed no pick on this seed, and the
  placement changes moved no building → the game is 185b's. Not a negative result, nothing was tested.
- Ambas booster 4 with no academy in R1: ③/④ — the rule trusts the first opening label; the R1 search then played
  TS + RL. The value counts a big building the plan never reached. The gap is plan → execution, not the booster rule.
  Two seats out of two with a 1AC+1M plan built no academy in R1 here (one game).
- Place audit: ③ implementation gap — logged in the audit, dropped by `teacher_ab.py`.
- Health and timing clean.

No code or deployment change in this turn. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) `teacher_ab.py` row writer copies `place_rules_key` · `place_rules_keys` · `place_rules_split` (Sonnet small
  fix, bot turn, test + one setup-only check).
- (ㄴ) Why Ambas/HadschHallas skipped the planned R1 academy: explain the R1 upgrade decisions of this game (bot
  turn, `explain_decision`), before touching the booster rule.
- (ㄷ) Seeds where the booster rule changes a pick (setup-only scan over quartet c · d · e, minutes; seed count by
  the user), then one game on such a seed.
Bot recommendation: (ㄱ) → (ㄴ).

## Follow-up (E717, 2026-12-14, no game)

(ㄱ) done: dae2a7f — `teacher_ab.py` reply and decision row carry `place_rules_key` · `place_rules_keys` ·
`place_rules_split` (placement rows only; `test_state_teacher_ab` OK). Takes effect from the next lab run.

(ㄴ) Ambas R1 (decision log): TS (-5,-2) → RL (-5,-2) → 2-power action → Gaia research → Eclipse and Twilight ship
entries → mines -3,2 and 0,1 → pass. "1AC+1M" needs TS → RL → AC in one round; Ambas stopped after RL and spent the
rest on ships and mines; the academy came in R3. So the booster rule paid full points for an academy the R1 budget
did not finish. HadschHallas (also 1AC+1M) built 2 TS + 1 RL.

Owner question 「아직도 첫 연방을 R4에 짓는 이유, 3연방이면 자원 부족 아님」 (`federation_chances.py`,
`lab/scratch_186_fedlate.py` · `lab/scratch_186_fedstate.py`, engine replay):

- **Xenos** (3 feds, first R4): legal federations in R2 (3 decisions) and R3 (9), but the cheapest needed 6 (R2) and
  5 (R3) satellites — over the owner cap of 3 for the first federation, correctly blocked. The compact group
  -7,0 · -6,0 · -5,0 · -2,1 was 1 power short (RL 2 + M 1 + RL 2 + M 1 = 6 < 7). R3: ore 0 the whole round from
  decision 150, credits 0–2, so the TS upgrade of -2,1 was not affordable; R3 ore went to the RL at -7,0 (no federation
  power: TS → RL adds 0) and the asteroid mine 1,-3 off the group. R4 first move = -2,1 → TS, then the 3-satellite
  federation (decision 177). Buildings are spread (-1,4 · 1,-2 · -4,4 · 1,-3 off the group).
- **Ambas** (2 feds, first R4): R2 only a 7-satellite federation (cap blocks); R3 **no legal federation at all**.
  At decision 105 (R2) bowls 5/2/1 = 8 tokens; Ambas took an artifact (ExamineArtifact, Twilight) and passed with
  0/1/1 = 2 tokens — the artifact cost 6 tokens. R3 pass 1/1/0 = 2 tokens, not enough for satellites. R4 refilled
  (ore → power) and formed with 2 satellites after a TS upgrade.

Reading: not a whole-game resource shortage. R2–R3 lost to (1) layout — buildings not grouped, so the first
federation needs 5–6 satellites, and (2) R2–R3 spending that does not add federation power (RL upgrade, far mine,
artifact for 6 tokens). The round queue (E537) fixed R3 moves at the round start (59 · 95 · 20 candidates blocked as
"round_queue"), so a mid-round "upgrade -2,1 for the federation" could not come in.
