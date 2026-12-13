# Cycle 183 — all rules + advanced_lead, observe — do seats reach 3 federations?, 6R

A = B = `tools/teacher-current-allrules-advlead-cmp4-cap60-p2.json` (teacher_current + place_rules · own3 · all 18
faction rule switches · advanced_lead, E682: advanced tile preference from the faction tables, LF02 B grade and above,
immediate-VP tiles 2 · 10 · 13 from round 5). Observation, not A/B. Queued 2026-12-13 by the user
(「… 종족별 a/b 하지 말고 바로 … 3연방 만드는지부터 테스트해」, 「전에 했던 종족대로 12시드?」; E682, debate 1/1).
Pre-registered reading (no PPO-gate verdict): ① health ② federations per seat at the end of 6R, seats with ≥3 / 48,
per faction ③ token use, first federation round, bowls ≥2 after forming ④ switch_hits.
175's 12 seeds (quartets a · b · c · d · e · geo × 2, reused), 1 game each = 12 games, 48 seats, comparisons 4 · 60 s ·
2 processes, 6R, agentmaco, commit 79fa8922, 17:48 → 19:05 (1 h 17 min). Result: lab/results/183-allrules-fed3-observe.md.

**Health: clean.** 12/12 complete, errors 0, timeouts 0, fallback-timeout decisions 1 (Terrans). 3426 decisions,
seconds median 0.33 · p90 10.6 · max 79.5 (cap60 runs reach ~80 s). (`lab/scratch_183_keys.py` over decisions.jsonl.gz.)

## Federations per seat at the end of 6R (the main reading)

FormFederation chosen per seat in the decision logs (`lab/scratch_183_keys.py`); total 90 = the lab's
`federation_token_counts --list` total.

| Federations | Seats |
|---:|---:|
| 0 | 0 |
| 1 | 10 |
| 2 | 34 |
| 3 | **4** |

**Seats with ≥3: 4/48 (8%)** — HadschHallas 1/2, Xenos 3/6. Mean 1.88 per seat.

| Faction | Seats | Per seat | Mean | First federation round |
|---|---:|---|---:|---|
| Xenos | 6 | 2 3 3 2 2 3 | 2.5 | 3 4 2 3 2 3 |
| HadschHallas | 2 | 3 2 | 2.5 | 1 4 |
| BalTaks · Bescods · Darkanians · Gleens · Ivits · Moweyds · Tinkeroids | 2 each | 2 2 | 2.0 | Bescods 2 1, Ivits 1 1, others 2–5 |
| Taklons | 4 | 2 2 2 1 | 1.75 | 5 4 3 4 |
| Terrans | 6 | 1 2 2 2 2 2 | 1.83 | 3 4 2 5 3 5 |
| Geodens | 4 | 2 1 1 2 | 1.5 | 5 4 5 3 |
| Ambas · Firaks · Itars · Lantids · Nevlas · SpaceGiants | 2 each | one 1 + one 2 | 1.5 | 2–4 |

Every seat formed at least one federation; the second federation is the norm, the third is rare.
First federation is round 3 or later in 34/48 seats.

## Activation

- `switch_hits` over all decisions (counts the decisions where a switch changed the ranking): place_rules 92, own3 51,
  geodens 32, lantids 28, taklons 25, terrans 23, gleens 21, baltaks 21, itars 19, hadschhallas 14, xenos 14, nevlas 11,
  spacegiants 10, bescods 6, ambas 4, darkanians 3, ivits 1, moweyds 1, **advanced_lead 1**; firaks and tinkeroids 0.
- Advanced tiles actually taken: 14 in 48 seats (Upgrade/Twilight with kind `Advanced` 8, kind `LostFleetAdvanced` 6;
  `lab/scratch_183_adv.py`). advanced_lead's one hit (BalTaks R6) was on a decision where a Rebellion standard tile won.
- **advanced_lead looks only at `tech_tile_choice.kind == "Advanced"`** (`tools/advanced_lead.py:179`); the 6
  `LostFleetAdvanced` picks are outside its scope. On the 8 in scope it changed nothing (the teacher's top was already
  the lead tile, or only one tile was legal).
- ③ token use and bowls after forming: **not measured** — the work-tree engine replays 1 of 12 games
  ("skipped 11 games that no longer replay"), as in 175/176; needs a lab-engine replay.

## Reading (HANDOFF 1 order)

- 3 federations (target): 4/48. This is an observation without a baseline arm, so no "worse than" claim. Single-game
  references on the 163 lineup had ≥3 at 1/4–2/4 (163, 170–172); this run is lower but on other seeds and factions.
  ① noise: 48 seats, the 2-federation ceiling is the same across 18 factions, so not one bad seed. ② activation: the
  faction rules fire (most switches 10–90 hits); advanced_lead barely acts — and with ~2 federations each seat has
  ~1 spare green token for an advanced tile, so it had little to act on. ③ scope: advanced_lead skips LF advanced
  tiles (6/14 picks). ④/⑤: the cause of the 2-federation stall (supply of power tokens, satellite cost, late first
  federation — R3+ in 34/48) is not measured here; next cycle per HANDOFF 1 order.
- Health and timing clean; p90 10.6 s.
- Result page has no `## 검수` section (no reviewer finding to answer).

No code or deployment change. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Lab command, lab engine replay of these 12 games with a new script `lab/scratch_183r_fed3.py` (debate 1/1:
  `federation_chances.py:60–81` pools every chance regardless of how many the seat already formed, and
  `scratch_176_fedbowls.py:54–60` summarises R1–3 only and stores tokens only right after forming). Per seat: running
  federation count; at every action decision while the seat holds **exactly 2** federations — legal FormFederation
  candidates (count, cheapest satellites), the move played instead, round; bowls and federation tokens after every
  federation, R1–6; at game end the seat's federation tokens (flipped / unused) and bowls. ≈15 min. Decides whether
  the stall is "no chance" or "chance not taken".
- (ㄴ) advanced_lead scope: also order `LostFleetAdvanced` choices, if the LF02 grades cover those tiles (bot turn,
  Sonnet edit + test) — small, after (ㄱ).
- (ㄷ) A/B against teacher_current only after the cause is known (seeds and threshold are the user's).
Bot recommendation: (ㄱ) → (ㄴ).
