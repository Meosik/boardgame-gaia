# Cycle 221 — allrules cmp4 cap15 vs + rs_queue_free — activation and cost only, R1–R3

A = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json` (206–210 stack). B =
`tools/teacher-current-allrules-advlead-bigbooster-rsqueuefree-cmp4-cap15-p4.json`: A + switch `rs_queue_free` (3b3b706,
`teacher_patches._rs_queue_free`: rounds 1–3, the kept round_queue has no mine and every mine left after the inner bans is
range_site-banned (owner E858) → the queue is dropped and range_site steps aside on that decision). Proposed E909 (ㄱ) stage 1,
queued after debate 1/1 and a clean Codex round.
Pre-registered: **no charge verdict** (5 seeds, one game per faction = outside the 088 readability line 25, single pair ±90).
Read (가) activations per faction · round (B switch_hits), (나) move kind chosen on those decisions (mine / other), range QIC
of the mine, (다) B vs A R1–R3 mine builds and QIC spent, (라) health. Next-step rule: a faction with ≥2 activations in R1–R3
and ≥1 mine chosen becomes a stage-2 candidate (088-style 6 new seeds, seat-swapped, charge verdict); 0 activations = the
condition is narrower than the 220c population (②).
Seeds quartet-a-2470 · b-5187 · c-60 · d-2145 · e-2697 × seat swap = 10 games, stop at R4, comparisons 4, cap 15 s,
agentmaco, commit 54b9bbc0, 15:23 → 15:30 (7 min). Result: lab/results/221-rs-queue-free-activation-r3.md.

**Health: clean.** 10/10 games reached R4, exit 0, error · timeout games 0, fallback timeouts 0 both arms; max decision
seconds A 15.03 · B 15.03 (`lab/scratch_221_hits.py`).

## Charges in rounds 1–3 (reference only, not a verdict)

All (seat mean) B−A −0.6 [−10.5, +9.2], 5 pairs. Per faction one pair (Terrans · Xenos two), inside ±90 single-pair
drift: largest Tinkeroids +82.8 (5 activations, 0 mines), HadschHallas −37.1 (1 activation), Terrans +25.0 (2 pairs
[+6.3, +43.8], 9 activations, 0 mines). Unreadable by design.

## Activation (rounds 1–3, B arm; `lab/scratch_221_hits.py` over decisions.jsonl.gz)

**rs_queue_free fired 36 times in 10 factions (debate 1/1: first written 14)** (R1 29 · R2 5 · R3 2; by faction: Terrans 9 · Itars 5 · Tinkeroids 5 ·
Xenos 5 · BalTaks 4 · Firaks 2 · Nevlas 2 · SpaceGiants 2 · HadschHallas 1 · Ivits 1). No other switch moved beyond noise
(range_site 76 → 66, own3 16 → 25, ore_terraform 55 → 68, nav_first 0 → 6).

Move chosen on the 36 decisions: **mine 6** (Build: BalTaks R3, Firaks R1, Itars R1, Xenos R1; SpaceGiantsBuildMine R1 · R2),
plus 1 Rebellion tech tile with a bonus build (HadschHallas). **Other 29**: upgrades 9 (TS 3, RL 4, AC 1, PI 1),
ship exploration 5, power action 4, research 3, tech-tile action 2, free action GaiaformerToQic 3 (BalTaks R2),
Gaia formation 1, ship credit terraform 1, Rebellion tile 1 (Terrans).
"Unchanged" (chosen = the queue's `next_index`) cannot be told from the record: the queue's forced index is not logged
(`teacher_patches.py:10550–10556`), so E910 (ㄱ) needs a replay (Proposal (ㄱ)).
Range QIC of the 6 mines: not recorded in the decision line, not measured.

Mine builds R1–R3 (Build + SpaceGiantsBuildMine choices, all seats): A 37 → B 46 (+9; 6 of them on activation decisions).
QIC spent: not measured.

Stage-2 rule (≥2 activations and ≥1 mine): **BalTaks (4/1), Firaks (2/1), Itars (5/1), SpaceGiants (2/2), Xenos (5/1)**.
Fired but no mine: Terrans 9, Tinkeroids 5, Nevlas 2.

## Reading (HANDOFF 1 order)

- ② activation: the switch fires as written (36, the condition is not narrower than feared). But it frees a mine only in
  6/36 (17%; 220c clear 9/33 is a different population, reference only) and mostly changes to a non-mine move or possibly the queue's own move
  (not separable without replay). The switch acts more as "drop the queue" than "open the distant mine".
- ④ interaction: releasing the queue hands the decision to search, which then picks upgrades · ships · power actions; whether
  those are better is the stage-2 charge question, not readable here.
- ① charges: all −0.6 [−10.5, +9.2], no effect visible in the pool; single pairs are noise.
- Health and timing: clean, no extra decision time.
- No review section on the result page.

No code or deployment change. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) Replay the 36 activation decisions and compare the queue's `next_index` with the chosen move (changed / unchanged),
  plus the range QIC of the 6 mines and the QIC spent in R1–R3 by both arms, all seats (pre-registered (다), debate 1/1) — lab command, script change in `scratch_220_block_trace.py` style, ≈10 min.
- (ㄴ) Stage 2: charge A/B for the five candidates (BalTaks, Firaks, Itars, SpaceGiants, Xenos), 088 style, 6 new seeds per
  faction × seat swap = 12 games each, pooled runs R1–R3 (quartets shared where possible), ≈60 games ≈45 min lab +
  build. Verdict: per faction charges R1–R3 B−A with 95% CI, readable at ≥25, pair signs n/6.
- (ㄷ) If (ㄱ) shows most activations leave the move unchanged, stage 2 still measures the real effect; if most change to
  non-mine moves, narrow the switch to "release only when the search picks a mine" before stage 2.
Bot recommendation: (ㄱ) first (cheap, decides whether (ㄷ) narrowing is needed), then (ㄴ).
