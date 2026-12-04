# Cycle 162 — one game with Nevlas (institute rule, "4 power → 1 ore + 1 credit", idle_credit), observation, 6R

A = B = `tools/teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward-labtwo-tsspare-pilab-fedpower-fedqueue-roundqueue-bigfirst-order-idlecredit-cap60-p2.json`
(161's teacher + `idle_credit` E551, `big_first` for Nevlas E555; own engine copy with `PowerToOreAndCredit` E555).
Queued 2026-12-04, user 「그렇게 해. 코드 작성할거 다 하고, 게임 돌려」 (E555, one-game exception to the theory phase).
Pre-registered verdict: none (one game, a faction and rules change together). Read alongside: the list ①–⑧ in the queue note.
e362-20388 Bescods / Nevlas / BalTaks / Xenos, one game, comparisons 4, cap 60 s, agentmaco, commit 65bbe455,
2026-12-04 21:57 → 22:33 (37 min with the build; 161 30 min). Result: lab/results/162-nevlas-institute-one-game.md.

**Health: clean.** 1 of 1 games complete, 321 decisions, no error, timeout or fallback. Decision time mean 6.8 s, median 0.2 s, max 60.1 s,
16 over 60 s (161: 5.7, 0.3, 60.5, 4). The result page has no second-model review section.

**The thing to be observed did not happen: Nevlas never built the institute**, so the new conversion was never on offer (0 uses).

## Charges in rounds 1–3 (reference, no verdict)

All scripts below were run through `lab/scratch_162_run.py`, which loads the engine copy of this game first.
Charges `lab/scratch_151d_charges.py`, federations `lab/scratch_154_all_feds.py`, final power `lab/scratch_power21.py`.

| Seat | Charges R1–3 162 / 161 | Federations (rounds) 162 / 161 | Final power (need) | Final VP 162 / 161 |
|---|---|---|---|---|
| Bescods | 208.6 / 189.6 | **3** (R2, R5, R6) / 2 | 23 (21) | 117 / 93 |
| Nevlas (161: Itars) | 129.8 / 146.3 | **1** (R2) / 2 | **14** (21) | 74 / 110 |
| BalTaks | 141.5 / 199.8 | 2 (R2, R5) / 1 | 22 (21) | 97 / 106 |
| Xenos | 171.3 / 102.9 | 3 (R3, R5, R6) / 3 | 25 (18) | 102 / 86 |

Federations 9 (161: 8), seats with three 2 of 4 (161: 1 of 4). An opponent changed, so no difference from 161 is read as the effect of a rule.

## Activation

- **big_first, Nevlas**: on from the first own move of R1, but the institute was not built in any round. Nevlas R1: 1 lab + 4 mines; academy in R3.
- **PowerToOreAndCredit**: 0 uses, no institute. Power actions of Nevlas: 0. Tokens for knowledge (the faction ability): R1 4, R2 2, R3 1, R4 1, R5 1
  (`lab/scratch_162_health.py`).
- **Power conversion candidates** (`lab/scratch_power_bundle.py`, Nevlas, 17 decisions, no institute): 1.5 on the menu of the engine, 0.2 that are
  exactly a shortfall. With an institute nothing was measured.
- **idle_credit**: power → credit in R1–5 three seats-and-rounds (Bescods R3, R4; BalTaks R5), each followed by a build or an upgrade the credits paid:
  0 idle ones (`lab/scratch_161_power_credit.py`).
- **round_queue** (`lab/scratch_161_queue.py`): of 239 own-turn moves 169 (71%) from the queue, 53 after a comparison, 17 neither.

## Reading (HANDOFF 1 order)

No verdict; ① one game. The missing institute is ② / ③, two faults in the code, not the source.

**Why Nevlas built no institute in R1** (`lab/scratch_162_nevlas.py`, `scratch_162_why_no_pi.py`, `scratch_162_ban49.py`, `scratch_162_queue_plan.py`)

**Point 1 is wrong as a cause (E557, see "Added" at the end): the 235.6 plan had no institute, the 224.1 plan that was kept had it.**

1. **The queue kept the wrong plan (row 15, the first move of R1).** Compared: opening plan "institute + lab + mine" **235.6**, current choice 224.1,
   both beginning with mine → trading station. `_value_max` changes nothing when the best plan has the same first move as the named one, so the name stayed
   "current choice", and `round_queue.chosen` takes the plan by that name. The queue then played the moves of the 224.1 plan.
   In this game 3 of 53 decisions with a kept plan are like this (rows 13, 15, 17: the first R1 move of Bescods, Nevlas, BalTaks), in 161 0 of 66.
   The log has no moves of the losing plans, so it is not shown that the 235.6 plan builds the institute in its rollout; it is its goal.
2. **The institute could be bought at once at rows 24, 31 and 35** (4–5 ore, 12–14 credits; 4 ore and 6 credits needed). `big_first` only forbids moves
   after which it cannot be paid any more, so the queue built a mine at row 35 (3 ore left, the fourth ore by 3 power).
3. **Row 43 took that power away.** 4 power became 4 knowledge. The rule let it through because its count (`fixed.r1_reachable`) includes
   "4 knowledge → Terraforming 0→1 → 2 ore". That research was banned at the same time by `track_first` (Nevlas: Economy first), so the way did not exist.
   Without it the institute was payable before row 43 and not after it.
4. At row 49 every move left would break the way, a ban never empties the menu (`_block_out`), so the rule was silent and the lab took the last ore.

At row 43 the comparison "institute first" had the value of the current choice (254.3, same first move) and the opening plan with the institute 209.8.
So the teacher's own estimate does not favour the institute there; the sources do (first opening institute + lab + mine, B8-03 (1); a token in bowl III
pays 2, B08-S04). The estimate ends one income later.

**Nevlas from R2 on: no power tokens.** 6 at the start, 1 from R3 to the end. Four satellites cost 4 and the federation token gave 2 (5 → 3); entering
TF Mars, Rebellion and Eclipse cost one each. All 6 power offers of R3–R5 were declined with three empty bowls. Three tokens stayed after the federation (E494), but the rule
does not count the two ship entries after it. Final power 14 of 21, so a third federation was out of reach by buildings as well.

**The other seats**: BalTaks stopped at two although its buildings have 22 power: the two federations lock 18 of it, 4 outside. Bescods and Xenos reached three.

No code or deployment change in this cycle. Lab queue empty; the theory phase stays.

## Proposal (user decision, nothing queued)

- (ㄱ) Repair both faults, with tests, then Nevlas' R1 of this game again from row 15. Bot turn, no game.
  `round_queue.chosen`: among the plans with the played first move the highest value, the name only for ties.
  `big_first`: the way over Terraforming 0→1 does not count while that research is banned by `track_first`.
- (ㄴ) Ship entries after the first federation and the token count (how many are left, which source says when an entry is worth a token). Bot turn, no game.

Bot recommendation: (ㄱ), then (ㄴ). Another game only after (ㄱ), on the user's 「돌려」.

## Added: both repairs, and the cause corrected (E557)

46eaa70e: `round_queue.chosen` keeps the best plan with the played first move (the name only for ties); `big_first.payable` does not count
Terraforming 0→1 while `track_first` bans it. Tests: `test_round_queue` 13, `test_big_first` 10, `test_queue_order` 15, `test_fed_queue` 7, `test_idle_credit` 13, all pass.

Scenes `lab/scratch_162_scene.py` (Nevlas think as in the game, the others play the quick ranking, so other charges than in the game; no verdict):

| From | Repairs | Institute in R1 | Start of R2 |
|---|---|---|---|
| row 43 | none | no: the five moves of the game again | lab + 4 mines, 5 ore, 12 credits |
| row 43 | both | **yes** (3 power → 1 ore, institute) | institute + 3 mines, 3 ore, 6 credits, no tile |
| row 15 | none | yes | institute + 3 mines, 3 ore, 10 credits |
| row 15 | both | yes, the same moves | the same |
| row 15 | only the queue repair | **no** | lab + station + 1 mine |

- **What happened in the game.** The plan kept at row 15 was: mine → station, booster mine, Economy, mine, TF Mars, burn 1, 3 power → 1 ore, **institute**.
  A charge more than expected came (bowls 0/2/4 at row 43), so the burn after TF Mars was no longer possible (0/1/4) and the queue broke, although
  the same moves without the burn still pay the institute (`lab/scratch_162_queue43.py`). The new comparison then took the knowledge move through
  the fault in `big_first` (points 3 and 4). **The cause is that fault, not the plan that was kept.**
- **The 235.6 plan** ("1PI+1RL+1M") builds no institute in its rollout: it went through the same fault. With the repair its value is 216.1 and it builds one.
- So the queue repair is right by its own rule (play the plan that won) but did not help here, and alone it loses the institute. Both are in together.
- **The teacher's estimate is against the institute**: at row 43 209.8 with it, 254.3 without it (one income later). The rule follows the sources, not the estimate.
  After the repair Nevlas has the institute but no lab and no technology tile in R1; the source's opening is institute + lab + mine (B8-03 (1)).
- Not changed: a queue that breaks only because more power came than expected is thought over again as a whole.

## Added: the bowls are never empty, `keep_token` (user 「그릇에 토큰이 아예 없으면 안되는데?」, E558)

**Count** (`lab/scratch_empty_bowls.py`, games 155, 156, 157, 159, 161, 162, rounds 1–5): own moves that left bowls 1–3 without a token: 5, all in 162, 0 in
the other five games. Nevlas 4 (power → knowledge 3, entering Eclipse 1), Bescods 1 (artifact, 6 → 0). After them 5 passes with empty bowls and 12 power
offers while the bowls were empty. The fed_tokens and form_tokens rules do not look at these moves; the artifact rule only swaps the top move, no ban.

**Rule, first version (replaced by floor 2, E559, next section)**: rounds 1–5, an own move after which bowls 1–3 hold no token (Brainstone counted, Gaia area not) is banned; also for a kept queue.
Round 6 is free. Factory `..._order_idlecredit_keeptoken`, off by default, `test_keep_token` 6 tests against the engine. Others: `test_teacher_patches` + `test_factory_twice` 320, `test_round_queue` 13 alone, pass.
Six test files in one process: first 62 of 64, because the switches (`_guide`) a factory turns on stayed on for the next test class. Each of the
six classes now puts them back (6ea4146, second model's finding): 64 of 64 in that order and in the reverse order.

**Scene** (`lab/scratch_162_keep.py`, Nevlas from row 70 to the start of R4, the others on the quick ranking, no verdict):

| | Bowls at the pass R2 | R3 | Start of R4 |
|---|---|---|---|
| off | 0/0/0 | 0/0/0, the offer after it declined | 2 tokens, 7 knowledge, 1 QIC |
| on | 1/0/0 | 1/0/0, the offer after it taken | 2 tokens, 7 knowledge, 0 QIC |

So the bowls are no longer empty, but Nevlas still has only 2 tokens in all.

**Sources on ship entries and tokens.** A source that says after which number of tokens a ship may be entered: none found. Near it: about 7–9 tokens for Nevlas
(N01), "about 5" in general (B2-01, base game), 4 or more left after an artifact (MJ01-09), Nevlas with 4 tokens freezes 2 and
keeps 2 for the Eclipse research action (PG24-S08). Ship entries in the six games, R1–5: 35 before the first federation, all with 5 or more tokens left;
20 after it, 11 of them with 3 or fewer left in all. A higher floor than 1 is a number for the user.

## Added: floor 2, filled up with ore (user 「2개. 광석을 쓰든 해서 무조건 채우거나. 아니면 애초에 연방을 싸게 짓거나.」, E559)

**Rule** (`keep_token`, rounds 1–5, still off by default):
- no own move that takes the bowls below 2 tokens (with 1 left, none that takes it);
- a ship entry or a federation that only this stops: ore → token (1 or 2) takes its place in the ranking, then the move is open. Not for power → knowledge;
- fewer than 2 in the bowls and any ore: that ore is kept for the filling and the pass waits for it, also when it is not enough for 2
  (no token and 1 ore: the ore becomes a token, then the pass is open; second model's finding).

Tests: `test_keep_token` 9; the six queue and token files together 67, `test_teacher_patches` + `test_factory_twice` 320, all pass.

**Scene** as above (Nevlas from R2 to the start of R4; teacher's own play, others on the quick ranking, no verdict):

| | Tokens in the bowls at the start of R4 | Buildings | Tiles | Ore, credits, knowledge |
|---|---|---|---|---|
| off | 2 | academy, lab, 4 mines | 3 | 5, 6, 7 |
| floor 1 | 2 | academy, lab, 4 mines | 3 | 5, 6, 7 |
| floor 2 | **3** | 2 labs, 6 mines | 2 | 8, 5, 6 |

With floor 2 Nevlas do not enter the Rebellion in R2 and research Navigation 2 instead; no academy by R4. No ore was turned into tokens in this scene.

**Cheap federations** (`lab/scratch_fed_cost.py`, games 155, 156, 157, 159, 161, 162): 43 federations, satellites of the first ones 1–2: 4, 3: 7, 4: 6, 5: 4, 6: 3.
In none of the 43 was a federation with fewer satellites on offer at that moment. The price is settled by where the buildings stand before the declaration,
so a ban at the declaration can only delay it. Which earlier mine or upgrade would have made the 13 first federations with 4 or more satellites cheaper was not computed.

## Added: the moves and tracks after that (user 「그 뒤에 문제 있는 수 없었나? 제대로 트랙 탔고?」, E560)

`lab/scratch_162_rest.py 43 6`: Nevlas from row 43 of 162 to the end with every rule up to E559, the others on the quick ranking (no verdict, VP not compared).

| After | Buildings | Economy | Science | Navigation | Gaia | Tiles |
|---|---|---:|---:|---:|---:|---:|
| R1 | institute, 3 mines | 1 | 1 | 0 | 0 | 0 |
| R2 | institute, station, 2 mines; federation, 4 satellites | 1 | 1 | 0 | 0 | 0 |
| R3 | institute, science academy, 2 mines | 2 | 1 | 2 | 0 | 2 |
| R4 | + 3 mines | 2 | 3 | 2 | 0 | 2 |
| R5 | + lab, + 1 mine | 3 | 5 | 3 | 1 | 3 |
| R6 | 2 academies, institute, 3 stations, 3 mines; second federation, 5 satellites | 4 | 5 | 4 | 1 | 4 |

(The game itself, `lab/scratch_162_tracks.py`: Economy 2 in R1, then Navigation 3 before Science 2; Science 4–5 only in R5–R6.)

**Tracks.** Economy first is right here by the condition the user gave on 2026-10-20 (N1): no research tile in R5–R6, the Advanced tile above Science is not a good one, two good ones on the
board. Against B8-02 and B08-S14 (Economy and Science first, Navigation after them and only to 2) and B08-S15 (no synergy with Gaia):
- Economy 2 only in R3, R2 without any research. Navigation 2 before Science 2–3. Navigation 3 and 4, Gaia 1: knowledge on tracks the sources leave out.
- In the code: `SCIENCE_WHEN` ends for Nevlas at Economy 2, nothing says Science next; the Navigation cap of 2 is an order, not a ban.

**Moves.**
- R2, the pass with 3 ore, 0 credits, **3 knowledge**, bowls 2/2/0: burn 1, the token for 1 knowledge, Economy 2 is playable in the engine and leaves 2 tokens
  (`lab/scratch_162_r2_burn.py`). B8-01 allows a burn there exactly for "4 knowledge → a step". Its value was not computed then;
  E561 below: by the teacher's estimate the pass was better, so this is no proven mistake.
- No new building site from R2 to the end of R3: 4 buildings, power 8 at the end of R3 (target 11). No lab and no tile before R3; B8-03 (1) has the lab in R1, R2 at the latest.
- R6: a QIC for 1 ore, for a trading station. **No fault (corrected 2026-12-04, E562):** that station made the 7 power of the second federation, the user says QIC → ore
  is common, and B01-S51 has every QIC left in R6 become ore.
- Two federations, the second only in R6. Tokens: never fewer than 2 in the bowls in rounds 1–5 after a move of its own.

**Another seat of the game** (corrected, second model): BalTaks' Navigation 0 is no fault. They cannot research it before the institute, and the user's condition for
expanding is Gaia 4 in R1, R2 at the latest, or the range +1 tile (E440, after E439). Gaia 4 was reached in R1 (row 52), so the condition was met. Tracks of Bescods and Xenos were not checked against the sources.

## Added: Nevlas' research order and the 4th knowledge, `nevlas_tracks` (E561)

`tools/nevlas_tracks.py`, factory `..._keeptoken_nevlastracks`, off by default, Nevlas only, rounds 1–5:
- Economy 2 → Science 3 → Navigation 2 (Science 3 first where the user's condition N1 holds); a step, or a tile's step, on another track is banned while the same
  move is open on the next one. With the order done Navigation and Gaia are banned while another track is open. Which tile is taken is left alone (first tile 4 charges, B08-S12).
- When the pass leads the ranking and tokens can make the 4th knowledge (fewest burns, 2 left in the bowls), that way up to the research step gets one comparison.
  Only this burn is an exception to `burn_short` (B8-01).

Tests: `test_nevlas_tracks` 8, with the queue and token files 76, `test_teacher_patches` + `test_factory_twice` 320, all pass.

**Scene** (`lab/scratch_162_rest.py 43 6 tracks`, as in E560, no verdict; before → now):

| After | Economy | Science | Navigation | Gaia | Buildings |
|---|---|---|---|---|---|
| R2 | 1 → 1 | 1 → 1 | 0 → 0 | 0 → 0 | 4 → 4 |
| R3 | 2 → 2 | 1 → **2** | 2 → **1** | 0 → 0 | 4 → 4 |
| R4 | 2 → 2 | 3 → 3 | 2 → 2 | 0 → 0 | 7 → 7 |
| R5 | 3 → 2 | 5 → **3** | 3 → **2** | 1 → **0** | 8 → **10** |
| R6 | 4 → 3 | 5 → **3** | 4 → **2** | 1 → **0** | 9 → **11** |

- The order is kept. The Navigation step in R3 comes with the 4-charge tile. In R5 the knowledge went to Terraforming 1 and Artificial Intelligence 1, not to Science 4
  (B8-02: Economy 4, Science 4, Navigation 2 before those two); the order ends at Navigation 2.
- **The pass of R2 stays** (`lab/scratch_162_r2_compare.py`): pass 233.9, burn 1 → 4th knowledge → Economy 2 214.9, one income ahead. Both ways stand at Economy 2 and Science 2
  at the start of R4. So the pass with 3 knowledge was no mistake by the teacher's estimate (corrects E560).
- Still open: Economy 2 only in R3, no new building site in R2 and R3 (4 buildings), two federations, the second in R6 (with 2 satellites instead of 5).

## Added: QIC → ore for a mine or a trading station, `qic_ore` (E562–E563)

`tools/qic_ore.py`, factory `..._nevlastracks_qicore`, off by default, every faction. Before, the pruning kept QIC → ore only toward a lab, institute or academy.
- It also stays when exactly 1 ore is missing, the rest is there and the conversion makes a mine or a station legal at once that the pruning leaves.
  Not while a legal power action gives the ore (user, 2026-11-26); only the last ore, so one QIC a building.
- It ranks behind every other move: the current choice and the other seats in the rollouts keep the QIC. "Convert and build at once" gets one comparison, in the first
  root's place, only when `credit_paths`, `big_first` and `queue_order` leave that place free. Where a big building already puts the conversion on top, the best move that keeps
  the QIC is compared instead.

Tests: `test_qic_ore` 9, on a changed position of this game. No scene of a real game computed yet, so nothing is known about how often it is compared or wins.
