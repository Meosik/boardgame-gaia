# Cycle 161 — 160's game again with the seat fix (queues, big_first, queue_order), one game (observation), 6R

A = B = `tools/teacher-a-search4-h1-all-tier-openingneeds-creditpaths-fednext-passalt-tsonward-labtwo-tsspare-pilab-fedpower-fedqueue-roundqueue-bigfirst-order-cap60-p2.json`
(159's teacher + `fed_queue` E535, `round_queue` E537–E538, `big_first` E541, `queue_order` E543 with the fix 4286ccc, E546).
Queued 2026-12-04, user 「제노스 충전이 약한게 눈에 띄네. 일단 진행해」 (E547, one-game exception to the theory phase).
Pre-registered verdict: none (one game, four rules change together). Read alongside: the list ①–⑨ in the queue note.
e362-20388 Bescods / Itars / BalTaks / Xenos, one game, comparisons 4, cap 60 s, agentmaco, commit ad4bab92,
2026-12-04 19:06 → 19:36 (30 min; 159 65 min). Result: lab/results/161-queue-order-fixed-one-game.md.

**Health: clean.** 1 of 1 games complete, 313 decisions (159 295), no error, timeout or fallback; 160's crash did not come back.
Decision time mean 5.7 s, median 0.3 s, max 60.5 s, 4 over 60 s (159: 13.2, 6.3, 60.5, 9). The result page has no second-model review section.

## Charges in rounds 1–3 (reference, no verdict)

Charges `lab/scratch_151d_charges.py`, federations `lab/scratch_154_all_feds.py`, final power by the engine's rule `lab/scratch_power21.py`.

| Seat | Charges R1–3 161 / 159 | Federations (rounds) 161 / 159 | Final power 161 / 159 (need) | Final VP 161 / 159 |
|---|---|---|---|---|
| Bescods | 189.6 / 230.3 | 2 (R2, R4) / 2 | 21 / 21 (21) | 93 / 97 |
| Itars | 146.3 / 145.2 | **2** (R2, R5) / 1 | 16 / 11 (21) | 110 / 38 |
| BalTaks | 199.8 / 200.5 | **1** (R3) / 3 | **13** / 21 (21) | 106 / 160 |
| Xenos | 102.9 / 126.2 | 3 (R2, R5, R6) / 3 | 22 / 22 (18) | 86 / 104 |

Federations 8 (159: 9), seats with three 1 of 4 (159: 2 of 4). VP sum 395 (159: 399).

## Activation

- **round_queue** (`lab/scratch_161_queue.py`): of 238 own-turn moves 168 (71%) were played from the queue, 66 after a comparison, 4 neither.
  24 of the 66 are the first comparison of a seat's round; the other 42 came later in the round. The log does not say whether the queue broke,
  ran out or was replaced by a better federation queue.
- **big_first**: Itars built the Science academy in R1 (row 50; 159 built neither academy nor institute in R1).
- **First federation**: Itars R2 with 3 satellites (159: R3, 5); Bescods R2 with 4 mines (159: 5 mines + lab), 3 satellites.
- **Order** (`lab/scratch_159_order.py`): a power action could be played first 17 times: played then 9, later 6, never 2
  (159: 7, 2, 5 of 14). The script does not know urgent moves.
- **Bescods tracks**: ability in 6/6 rounds, first of the round's advances in 3, two or more levels in 5, two on the same track in 2 (159: 0).

## Reading (HANDOFF 1 order)

No verdict; ① one game, so no difference from 159 is read as the effect of a rule. The starting mines of Xenos and Bescods also differ from 159's.

**Xenos, why the charges are low (④; `lab/scratch_161_seat.py Xenos`)**

| | R1 | R2 | R3 | R1–3 | Power offers taken R1–3 | Buildings at the start of R2 | of R3 | of R4 |
|---|---:|---:|---:|---:|---:|---|---|---|
| 159 | 78.8 | 2.8 | 44.7 | 126.2 | 6 | lab + 4 mines, 2 tiles | lab + station + 4 mines | 2 labs + station + 6 mines |
| 160 | 48.0 | 4.0 | 46.2 | 98.2 | 3 | lab + station + 2 mines, 1 tile | lab + 2 stations + 2 mines | 2 labs + station + 5 mines |
| 161 | 48.0 | 4.0 | 50.9 | 102.9 | 4 (1 declined) | lab + station + 2 mines, 1 tile | lab + 2 stations + 2 mines | 2 labs + station + 5 mines |

- The gap to 159 is all in R1 (−30.8). 159 used the Rebellion ship for a second technology tile and built two mines; 160 and 161 (the same
  R1, move for move) entered TF Mars, terraformed one mine and turned it into a station, and got no tile from the ship.
- R2 is almost nothing in all three games. So a weak R2 is not new with the queues.
- Few neighbours: no power offer at all in R1 and R2 of 161, one opponent's building within 2 hexes at the start of R2 and two at the start of R3.
- Sources: "lab first" (B15-S13) was followed. The R2 federation was not what the source describes: it took **6 satellites**, the source speaks of
  0–2 for the first one (B15-S06). It also came without the institute, which the source wants before any declaration, else the goal is
  three federations (B15-S11); three is what Xenos reached. Many mines, 6–8 (B15-S14), came only from R4 on (2 mines at the start of R3).
  Whether another R1 or a later federation would have been better was not computed. A source for a number of charges in R1–3: none.

**BalTaks stopped at one federation (⑨)**

- Final power 13, outside the federation 6 of the 7 needed. It ended with 29 credits and 1 ore: ore was the shortage, not credits
  (credits at the start of R4, R5, R6: 12, 25, 30).
- **R4, rows 187–198: power spent on credits while the 2-ore power action was open.** Bowl III held 4 and the action "4 power → 2 ore" was on
  offer from row 187 to 194. Instead it turned a QIC into 1 ore (row 189), built a mine (row 190), and at 0 ore and 14 credits turned the
  4 power into 4 credits (rows 194–197) and passed. These moves came from the queue, apart from row 196 (corrected, E549). Two ore would have paid the ore
  of one mine → trading station. QIC → ore for a mine is also against the user's rule (only for a lab, academy or institute, or a mine on an
  instantly formed gaia planet).
- Bowl III was empty when the round was thought over (row 162), 2 at row 183 and 4 at row 187. The queue does not think again because power came in;
  whether that or the ranking inside the plan is the cause is open (ㄱ).
- `queue_order` cannot repair this: it orders the moves of a plan, and no power action was played from this plan.
- Whether the second federation would then have had room and tokens was not computed.

**The other two**: Bescods ended with 5 power outside (two federations lock 16 of 21) and 4 tokens; Itars with 2 outside and 2 tokens.
Places and satellites for a third federation were not computed.

No code or deployment change in this cycle. Lab queue empty; the theory phase stays.

## Proposal (user decision, nothing queued)

- (ㄱ) BalTaks R4: why the plan chosen at row 162 has no 2-ore power action, and what the round gives with it (engine and teacher on that position).
  If it is a ranking gap, a rule "no power → credit while a power action that gives the missing ore is open", off by default, with tests. Bot turn, no game.
- (ㄴ) Xenos: the R1 of 159 against the R1 of 161 from 161's start (second tile from the Rebellion ship), and R2 with a federation of fewer
  satellites or later. Bot turn, no game.

Bot recommendation: (ㄱ), then (ㄴ). Another game only after both, on the user's 「돌려」.

## Added: both scenes computed again ((ㄱ) and (ㄴ), E549)

`lab/scratch_161_what_if.py`: the teacher's own rollout value of other first moves, same memory, horizon (one income) and continuation.
Check against the log: BalTaks row 162 382.6 (382.64), row 194 381.9 (row 196: 381.91), Xenos row 80 262.0 (262.03).
These are the teacher's estimates, not results of games.

**BalTaks R4: the 2-ore power action was not banned, and by the teacher's estimate it was not better. No rule is made.**
- Why it was not played: the plan of row 162 expected 2 power in bowl III and turned it into 2 credits. The bowl held 4 from row 187 on; the queue
  went on with its moves. From row 187 on the ranking had the action first or second and did not ban it.
- Row 194 (0 ore, 14 credits, 4 power): pass at once or "4 power → 2 knowledge" 384.0; 4 power → 4 credits (played) 381.9;
  2 ore and one more mine 374.7. The move played is 2.1 under the best, the ore action 7.2 under the move played.
- Row 187 and 189: mine → trading station first 357.1 and 366.5, the lowest values there. At row 189 the ore action with a QIC → ore
  for an academy gives 376.6.
- Limit: the estimate ends one income later. It does not see that BalTaks ended one power short of a second federation outside the first.

**Xenos R1: 159's way was not better here; an earlier mine was, and was never compared.**
- Row 36: lab, then the second tile from the Rebellion ship 251.8; played (TF Mars) 265.6; **mine on -10,6 first, then the lab 274.5**
  (9 buildings at the end of the rollout against 7). That mine is 5th of 29 in the ranking. Row 28: mine on 0,5 269.2 (12th), played 265.6.
- Rows 28 and 36 were played from the queue of row 20, so nothing was compared there.

**Xenos R2: the 6-satellite federation was not a loss by this estimate.** At row 106 not declaring gives 242.5 against 266.0, and every federation
on offer needs 6 satellites. At row 80 a round without a federation (second lab first) gives 265.9 against 265.6, a tie.
None of the six first moves computed at row 80 leads to a federation with fewer satellites in R2; that is not a full search.

## Added: BalTaks R4, 4 power for 4 credits was a waste (user, E550)

`lab/scratch_161_power_credit.py`. The 4 credits bought nothing: 14 → 18 and a pass, and from then on never fewer than 21 credits at an own move, 29 at the end.
The bowls were 4/4/0 at the pass and 0/8/0 at its first move of R5 (4 charges: 2 of income, 2 from an opponent just before that move; corrected, E551).
Without the conversion the same 4 charges make 0/4/4 into **0/0/8**.
`burn_follow_up` bans a burn that opens nothing; nothing bans a power → credit conversion that opens nothing.

Rule (written in E551, below; off by default): in rounds 1–5 a power → credit conversion is banned unless
1. it opens a build, an upgrade or another action that was not there before (the conversions after it counted too), or
2. the charges of the coming income would overflow without it: after that income bowl III is not lower with the conversion than without it
   (second-model counterexample: 0/0/4 and 8 charges end at 0/0/4 both ways, so the 4 credits are free). Income = buildings, research, tiles
   and the booster the ranking would take at the pass; tokens that come in are counted. Charges from opponents are not counted.

Tests: 0/0/4 with 8 charges allowed; 0/4/4 with 4 charges (this scene) banned; a conversion that pays for a build allowed; round 6 untouched.

## Added: the rule `idle_credit` (E551)

`tools/idle_credit.py`, factory `..._bigfirst_order_idlecredit`, spec `...-bigfirst-order-idlecredit-cap60-p2.json`, off by default.
The two exceptions above, and a third that the user's order needs: with everything in bowl III **one** power may become a credit
(E505, "urgent: one power to a credit, then the urgent move"). The income is played in the engine with the booster ranked first at the pass.
A kept queue does not play a banned conversion either; it is thought over again.
What a conversion opens is asked in the engine too (second model: the first version left the Brainstone in bowl III while the engine spends it;
the second missed that Nevlas' institute pays 2 credits with one token only when they are taken at once).

Scenes computed again (`lab/scratch_161_what_if.py`, negative process count = with the rule; teacher's estimates, no game):
- **BalTaks R4**: the plan of row 162 now ends without the conversion, 383.7 (before 382.6). Row 194: conversions banned, pass 384.0 against 381.9 played.
- **Itars R1** (2/4/1, 1 credit, no ore; it burned 2 and took 3 credits): row 73, after the burn, pass 288.8 against 292.0 with the conversion,
  **3.2 lower with the rule**. Best at row 72 is to pass without the burn: 296.5. The quick ranking still puts the burn first there, because
  the burn opens power action 7 and `burn_follow_up` lets it through, also when that action is not played; burn and pass = 288.8.
  So for Itars the rule takes the credits away but leaves the idle burn. Not changed here.

## Added: no rule against the unused burn (E552)

The line above, "leaves the idle burn", called Itars' burn a waste. It is not (corrected).
- `lab/scratch_161_itars_burn.py`, engine: after row 72 the next round starts with 3/1/3 after the burn of 2 and 1/5/1 without it (boosters 6 and 9;
  booster 4: 2/0/5 and 0/3/4). Same number of tokens, more in bowl III: burned tokens come back over the Gaia area (rulebook p.21).
  B07-S02 says the same: without the Gaia track Itars may burn freely. The 288.8 against 296.5 is the estimate of two different later games.
- For other factions a burned token is lost. The first count (`lab/scratch_idle_burns.py`) only showed that power was spent later, not that the burn was
  needed (second model, accepted). `lab/scratch_needed_burns.py` plays the recorded moves of all seats again in the engine with the burn left out or smaller,
  games 155, 156, 157, 159, 160, 161 (33 burns; check: with the recorded burn all 33 reach the next round or the end with the same moves).
  Other factions, rounds 1-5: **17 of 17 needed in full**, a later move of the seat in that round fails without it; two of them paid
  credits for an asteroid mine, which fails without the burn and its credits. Round 6: 7, one (161 row 308, Bescods) for credits that bought nothing.
- Itars, rounds 1-5: 9 burns, 6 needed, 1 not needed (155 row 132: 5/1/1 with it, 4/3/0 without), 2 for credits that bought nothing
  (160 and 161 row 72). With the charges of the recorded game 161 the next round starts with 2/5/0 as played and **0/3/4** without burn and credits:
  the loss is the credits, which `idle_credit` bans.
So the rule would forbid something harmless for Itars and would have had nothing to forbid for the others in these games. It was not written.
Limit: "needed" means needed for the moves that were played, not that those moves were worth the token.
