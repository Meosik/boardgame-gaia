# Cycle 163 — 162's game again with keep_token, nevlas_tracks, qic_ore and the two repairs of E557, observation, 6R

A = B = `tools/teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward-labtwo-tsspare-pilab-fedpower-fedqueue-roundqueue-bigfirst-order-idlecredit-keeptoken-nevlastracks-qicore-cap60-p2.json`
(162's teacher + the two repairs of E557 + `keep_token` E558–E559 + `nevlas_tracks` E561 + `qic_ore` E563).
Queued 2026-12-05, user 「돌려봐」 (E564, one-game exception to the theory phase).
Pre-registered verdict: none (one game, four changes together; no difference is read as the effect of one rule). Read alongside: ①–⑦ of the queue note.
e362-20388 Bescods / Nevlas / BalTaks / Xenos, one game, comparisons 4, cap 60 s, agentmaco, commit 99363936,
2026-12-05 01:04 → 01:28 (24 min; 162 37 min). Result: lab/results/163-nevlas-qicore-one-game.md.

**Health: clean.** 1 of 1 games complete, 320 decisions, no error, timeout or fallback. Decision time mean 4.6 s, median 0.3 s, max 60.1 s,
3 over 60 s (162: 6.8, 0.2, 60.1, 16). The result page has no second-model review section.

All scripts were run through `lab/scratch_163_run.py` (engine copy of this game; 162 through `scratch_162_run.py`).

## Charges in rounds 1–3 (reference, no verdict)

Charges, federations, satellites `lab/scratch_faction_spread.py` (the corrected charge settings of E565 for both games, so the 162 column differs from
the document of cycle 162); final power `lab/scratch_power21.py` (engine's federation power; the spread script counts Bescods lower).

| Seat | Charges R1–3 163 / 162 | Federations 163 (round: satellites) | 162 | Final power (need) | Buildings end of R3 163 / 162 | Final VP 163 / 162 |
|---|---|---|---|---|---|---|
| Bescods | 205.0 / 224.3 | 2 (R2: 3, R5: 2) | 3 | 21 (21) | 8 / 9 | 91 / 117 |
| Nevlas | 141.3 / 152.6 | 2 (R2: 2, R6: 4) | 1 | 21 (21) | **4** / 6 | 109 / 74 |
| BalTaks | 169.2 / 149.6 | 2 (R2: 3, R6: 2) | 2 | 18 (21) | 6 / 8 | 100 / 97 |
| Xenos | 105.8 / 182.6 | 3 (R3: 5, R5: 6, R6: 8) | 3 | 23 (18) | 9 / 6 | 86 / 102 |

Federations 9 (162: 9), seats with three **1 of 4** (162: 2 of 4). The target, three for every seat, is not met.

## Activation

- **Institute, Nevlas (`big_first` + the repair)**: built in **R1** (row 44). 162: never.
- **nevlas_tracks** (`lab/scratch_162_tracks.py`, level at the start of the round): Economy 1 R2, 2 R3; Science 2 R3, 4 R4, 5 R5; Navigation 1 R3, 2 R4, 3 in R6;
  Gaia 0. Economy 2 in R2, Science 3 in R3, Navigation 2 in R3 after it; Navigation 1 was there before Science 3 (where from not traced). `knowledge-four`: 0 comparisons.
- **keep_token** (`lab/scratch_163_rules.py`): own moves in R1–5 that leave fewer than 2 tokens in the bowls: **0** in all four seats. Nevlas
  at the start of R2–R6: 6 · 4 · 5 · 6 · 7 tokens; 162 had 1 from R3 on. Offers with empty bowls: 1, Xenos in R6.
- **qic_ore**: the name `qic-ore` in 4 comparisons, `qic-kept` in 0.
  Won 2: Nevlas R5 row 244 (122.35 against 118.97 → mine −6,0) and row 248 (127.95 against 122.35 → mine −6,7 with the ship's terraforming). Each of the two mines spent one more QIC.
  Lost 2: Xenos R3 row 119 (254.20 against 254.26), Nevlas R4 row 186 (311.38 against 318.22).
  Both mines were built at once; Nevlas had no QIC left at the pass and started R6 with 0. No QIC action was on offer at either row (`lab/scratch_163_ore.py`).
  Decisions where the condition held and a comparison ran without it because the place was taken: 0. In 22 others there was no comparison at all
  (the move came from the round queue or the base order).
  The other six QIC → ore conversions, not from this comparison: BalTaks R1 (academy), R3 (lab), R6 (mine); Nevlas R2 (lab); Xenos R6 two (trading station).
- **PowerToOreAndCredit** (first game with an institute): on the engine's menu in 25 decisions, played **0** times. As written: the teacher keeps it only when ore
  **and** credits are short by an odd number (`teacher_patches.py` `_pay_kinds`); Nevlas held 5 or more credits in 18 of the 25.
- **round_queue** (`lab/scratch_161_queue.py`): of 240 own-turn moves 179 from the queue (75%), 55 after a comparison, 6 neither.

## Reading (HANDOFF 1 order)

No verdict; ① one game. What follows is what this game shows about Nevlas, the seat the changes were for.

**Nevlas is short of ore with credits to spare** (`lab/scratch_faction_ledger.py`). Ore income of R1–2: 5 (162: 9). New building places R1–R6: 1 · **0** · 1 · 2 · 3 · 1.
At the passes of R1–R4: ore 0 · 0 · 1 · 1, credits 13 · 7 · 10 · 10. This is the picture of Itars in E566.

**The 2-ore power action of R1 was lost by building the institute late.** The source's order is "institute as soon as the game starts, aim at the
2-ore power action" (B8-03 ①, B08 pp. 4, 7–10, base game). In the game:

1. The institute could be bought at rows 23, 30, 36 and 37; it was built at row 44. The seat played the booster mine, the entry to Rebellion,
   3 power → 3 knowledge and Economy first. `big_first` allows that: it bans only moves after which the institute cannot be paid any more.
2. BalTaks took the 2-ore action at row 31. At row 49 (4 power, 0 ore) it was gone; Nevlas took 7 credits and passed with 13.
3. **Check with the engine (`lab/scratch_163_pi_first.py 23`)**: institute at row 23, the others repeat their logged actions. At Nevlas' next own move it holds
   1 ore, 8 credits, power 0/2/4, and the 2-ore action **and** the booster mine are both legal. Institute at row 30: the action is gone, BalTaks takes it first.
   This is legality only. The value of the line and whether Nevlas then also gets a lab in R1 were not computed, and another seat might answer differently.

So ③, scope of `big_first`: right target, no word about when.

**Why three seats stop at two federations** (`lab/scratch_154_all_feds.py`, power outside the two federations at the end; 7 needed): Bescods 4, Nevlas 5, BalTaks 3.
Bescods and Nevlas have 21 in all, exactly the need, but more than 7 stands in a federation: mines and upgrades added to one that was already formed.
BalTaks has 18. In R4 it added no new place.

**Xenos** has three federations with 5, 6 and 8 satellites (19) and the lowest VP of the game. Its charges are 77 lower than in 162; not analysed here.

No code or deployment change in this cycle. Lab queue empty; the theory phase stays.

## Proposal (user decision, nothing queued)

- (ㄱ) Nevlas: the institute **at the first own move at which it can be paid** while the 2-ore action of R1 is still open (B8-03 ①), as a switch of `big_first`, off by default,
  with tests; then this game from row 23 to the end of R3 with and without it. Bot turn, no game. Decides: the R1 action taken, ore and new places in R1–R3, charges of R1–R3, federations.
- (ㄴ) `fill_short` (E567): one comparison for the way that fills what is short, with the burn it needs. Bot turn, no game. Serves Itars and the later rounds of Nevlas too.
- (ㄷ) Xenos' R1–R3 of 162 and 163 side by side (academy in R2 there, none here). Bot turn, replay only.

Bot recommendation (changed in the debate of E569): first the burn lines of E569 side by side, which set the condition of (ㄴ), then (ㄱ) → (ㄴ).
Done in E570: no gain from burning in 18 scenes (−13 charges, better in 5), so (ㄴ) only for an action that is already open. The next game waits for the user's 「돌려」.

## Added: the institute at the first move that can, `pi_now` (E571)

Off by default, no game. `tools/big_first.py` `institute_now`, factory `…_nevlastracks_qicore_pinow`. Round 1, Nevlas: when the institute can be built at this move and
the 2-ore power action is not used yet, only the institute stays open, and that action itself when it is legal already. Otherwise as before.
Source: B8-03 ① (base game). Tests `tools/test_pi_now.py` 5; `test_big_first`, `test_round_queue`, `test_factory_twice`, `test_qic_ore`, `test_fed_queue`,
`test_queue_order`, `test_teacher_patches` pass.

Scene from row 23 to the start of round 4 (`lab/scratch_163_pi_scene.py on|off`; Nevlas with 4 comparisons and 60 s, the others the first of the quick ranking,
no kept queue at the start, so "off" is not the game either). One scene, no verdict.

| | on | off |
|---|---|---|
| 2-ore action of R1 | Nevlas | BalTaks |
| institute in R1 | first own move | last move before the pass |
| first federation | R2, 3 satellites | R3, 2 satellites |
| buildings at the start of R4 | 5 (institute, academy, 3 mines) | 4 (institute, academy, 2 mines) |
| ore / credits / knowledge at the start of R4 | 6 / 7 / 6 | 5 / 8 / 7 |
| power tokens at the start of R4 | 5 | 3 |
| charges at the start of R4 | 427.0 | 393.2 |

+33.8 charges in this scene. New places in R1–R3 are still few: 1 · 1 · 0 with it, 1 · 0 · 1 without.

## Added: the power locked beyond the need, replaced move by move (E572)

`lab/scratch_locked_power.py`, replay of 161, 162, 163. All 26 declarations used exactly the need. In the 8 seats with fewer than three federations 12 later
moves added 14 power inside a federation. At 5 of them (5 power) a legal move would have added power outside instead. With those 5 moved outside, no seat of the 8
reaches the 7 it needs (6 · 2 · 6 | 5 · 6 | 5 · 5 · 4). So a ban at that decision alone would not give the third federation.

Whether the locked power is a cause stays open: the 5 are no upper bound. Only the other moves at the same decision were counted, not an earlier placement after which
the same power would have grown outside. With all 14 outside (arithmetic only, the tiles' share included) 5 of the 8 seats would reach 7. No line was played on.

## Added: the sites outside for the buildings that joined a federation (E573)

`lab/scratch_placement.py`, the five seats that had 7 power with all the locked power outside (161 Bescods; 162 Nevlas, BalTaks; 163 Bescods, Nevlas).
Seven new buildings joined a federation. At **one** of those decisions a site outside was legal (162 BalTaks, R6, 18 sites). At the other six there was none, and the
seat held 0 QIC at all six.

Corrected after the debate: the first count took the 8 cheapest sites and the first later turn only, and left the moved building on its old hex record, which counted its
power twice. Now every site at every later own turn counts, with the original building taken back and its cost refunded; the rest of the log is unchanged.

| Seat | Most outside power (7 needed) | One more federation |
|---|---:|---|
| 161 Bescods | 8 | legal in R6 for 9 pairs of sites, all with 6,-5; 7-9 satellites, at most 9 tokens held |
| 162 Nevlas | 6 | no |
| 162 BalTaks | 5 | no |
| 163 Bescods | 7 | no: of 18 choices 8 have no own turn left, 10 get none at any of their 16 turns |
| 163 Nevlas | 6 | no |

For 161 Bescods the two buildings were then paid together, at every turn and every cost of either. **One pair** (4,-4 at row 262, 6,-5 at row 263, two turns late in R5; 5 ore,
4 credits, 1 QIC) is affordable up to the federation in R6 (row 281) with the recorded moves kept. It takes 8 satellites and leaves 1 token, below the owner's 2. Keeping the whole
log is 1 QIC short. The other 8 pairs are 1-2 QIC short before the federation; the only one that leaves 2 tokens (1,-3 and 6,-5) is 2 QIC short. So the earlier sentence that
another or a later site is not enough is withdrawn: this seat could form a third federation, but not within the token rule. Not counted: sites in range only from the first moved
building, and another federation before the seat's last recorded one. The 0 QIC points to range, but neither QIC nor Navigation was changed, so that is
not shown. The composition of the first federation and everything before it were not looked at.
