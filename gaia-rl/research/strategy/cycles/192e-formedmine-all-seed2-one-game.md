# Cycle 192e — 192d spec, same seed — formed_mine all factions + fed_by_r3/prefilter fixes + proto_tf, 6R one game

Single game (command, observation, no verdict). Spec = 192d (`teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`,
engine flags satellite cap 4,5 + one route, 15 s cap, 4 processes). Changed: teacher code only — formed_mine for every
faction, fed_by_r3 · prefilter never block the formed-planet mine, fed_by_r3 does not block building when no plan move is
legal, federation plan formers exclude deployed ones (E749), owner_bans `proto_tf` incl. bonus free mines (E750 · E751).
**Not included: target_mine for all factions (9bd8286, E752) — pushed after the run commit.**
Queued 2026-12-16 by E749 · E750 (user 「그렇게 해」). Pre-registered reading (no verdict): ① health ② forming → mine delay,
first federation ≤ R3, federations per seat, ProtoPlanet mines at Terraforming 0 = 0 ③ 1–3R charges for reference, first
decision that differs from 192d. One game, no generalisation.
Xenos · Terrans · Ambas · HadschHallas, quartet-c-75715, 1 game, 6R, agentmaco, commit 16c8228d,
00:21:45 → 00:27:10 (5.5 min). Result: lab/results/192e-formedmine-all-seed2-one-game.md.

**Health: clean.** 1/1 complete, errors · timeouts · fallbacks 0. Decisions 339 (192d 323). Decision time sum 320 s
(192d 279), **max 15.1 s** (15.0), decisions > 10 s: 6 (3). (`lab/scratch_192e_compare.py`)

## Charges in rounds 1–3 (reference only — single game, no pair)

| Faction | 192d | 192e | Δ |
|---|---:|---:|---:|
| Xenos | 266 | 251 | −15 |
| Terrans | 94 | 85 | −9 |
| Ambas | 126 | 120 | −6 |
| HadschHallas | 127 | 125 | −2 |

All inside same-code drift ±30 (`lab/scratch_192e_charges.py` = `charge_rounds.py --games` with the two engine flags).
Final VP (reference): 132 · 87 · **26** · 72 (192d 123 · 67 · 53 · 72).

## Activation

- **First divergence from 192d: R1 step 64, Terrans** — 192d built a mine on 0,4 (Terra, not a ProtoPlanet), 192e passed.
  Terrans then formed Gaia in R1 and mined it in R2.
- **Forming → mine delay** (`lab/scratch_formed_delay.py`): Terrans 3 formations (R1 · R3 · R4), all mined the next round
  (delay 1 ×3). 192d: Terrans 1 formation R1 → mine R5 (delay 4), Xenos 1 (delay 1). Formed_mine works as written.
- **First federation ≤ R3: 4/4** (all R3; 192d 3/4, Terrans R4). Federations Xenos 3 (R3 · R5 · R6) · Terrans 2 (R3 · R6) ·
  Ambas 1 (R3) · HadschHallas 2 (R3 · R6) = 8 (192d 8: Xenos 3 · Terrans 1 · Ambas 2 · HadschHallas 2)
  (`federation_token_counts.py` in the result).
- **ProtoPlanet with Terraforming 0: 0.** Only ProtoPlanet use: Xenos -2,-1 mine R5 step 261 (Terraforming 3 at that point),
  then Rebellion free trading station and PI there (`lab/scratch_192e_proto.py` · `scratch_192e_proto_tf.py`).
- **New anomaly — Ambas 26 VP.** Builds R1 3 · R2 1 · R3 1 · R4–R5 0 · R6 1, upgrades R1 2 · R6 3, one federation (R3,
  Rebellion 4VP+4kn token, 0 credits at R3). R4–R5 Ambas takes only burn · Eclipse research · Rebellion actions and passes
  early (R4 step 175 with 32 candidates, blocked only by burn floor and pruning; R5 step 226 42 round_queue blocks)
  (`lab/scratch_192e_ambas.py`). 192d Ambas built in every round from R3, 53 VP.

## Reading (HANDOFF 1 order)

- Formed mine · first federation: ② activation confirmed — the E749 fixes do what the user asked (formed planet mined next
  round, 4/4 first federation by R3), proto_tf never broke. ① one game, so this is footprint, not effect size.
- Charges: ① all within drift, nothing to read.
- Ambas 26 VP: R4–R5 stall, cause not measured (resources or a rule blocking the mid game — ③/④ candidate). The game
  diverged at R1 step 64, so it is not attributable to one change.
- Health: clean, time slightly up with more decisions.
- No reviewer section on the result page.

No code or deploy change. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Ambas R4–R5 stall: resources and legal build menu at R4 step 175 · R5 steps 220–239 (replay, bot turn).
- (ㄴ) 192f — same spec · seed with 9bd8286 (target_mine all factions), one game 6R (≈6 min).
- (ㄷ) Other seeds, several games (≈6 min/game, seed count is the user's).
Bot recommendation: (ㄱ) and (ㄴ) together, (ㄷ) after.
