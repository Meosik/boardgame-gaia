# Cycle 176 — 175 replay — power-bowl tokens and federation tokens right after each federation, rounds 1–3

A = `teacher_current` (cycle 175 A arm). B = A + `kind_slots` (cycle 175 B arm, E617–E620). No new games: the 24 games
of 175-current-vs-kindslots-4r were replayed with the lab engine (`gaia-rl/python`; the work-tree engine fails with
`candidate index 7 is out of bounds` and mismatched 14/24 games in a test). Queued 2026-12-12 by E621 (ㄱ) after a clean
Codex round (E622). Source rule under watch: user rule "bowls never empty" (≥2 power tokens after forming, 2026-12-03/04).
Pre-registered: no verdict (observation). Read: games passing replay check first (every step's replayed action vs the
log's chosen.action; a mismatched game drops all its federations), formed count vs the 175 decision log, then the
share of federations leaving <2 bowl tokens, A vs B, and the federation-token count after forming.
Quartets a–e · geo, 12 seeds × seat swap = 24 games, 4R start stop (from 175). agentmaco, commit c2a968ae,
2026-12-12 03:40:35 → 03:40:41 (6 s). Tool `lab/scratch_176_fedbowls.py`. Result: lab/results/176-fedbowls-replay-175.md.

**Health: clean.** 24/24 games replayed, 0 replay mismatches (errors []), exit 0.

## Bowls and tokens after forming (observation, no verdict)

| Arm | Formed R1–3 (R1 · R2 · R3) | Bowl tokens after (bowl1+2+3) min · mean | <2 tokens | ≤3 tokens | Fed tokens held after |
|---|---|---|---:|---:|---|
| A | 36 (2 · 15 · 19) | 3 · 5.1 | **0/36** | 7/36 | 1 token ×36 |
| B | 37 (2 · 15 · 20) | 3 · 5.0 | **0/37** | 9/37 | 1 token ×36, 2 tokens ×1 |

Formed counts 36 · 37 equal the 175 decision-log figures (0.75 · 0.77 per seat × 48 seats), so the replay covers the
same federations. The one 2-token case: B Bescods (매드 안드로이드), pair-002/game-0-A03, R3, tokens 13 + 8, bowls 1/5/0.
Gaia-forming tokens are outside the count (one Nevlas case had 2 in forming); no Taklons brainstone (null throughout).

## Activation

Not a part test. The rule "≥2 tokens after forming" held in all 73 federations of both arms; the lowest was 3 tokens.

## Reading (HANDOFF 1 order)

- In these 24 games (175, budget invalid) no federation in rounds 1–3 left <2 bowl tokens in either arm (0/36 · 0/37);
  B's ≤3 count (9 vs 7) is too small to read (no CI). This is an observation under this condition only — it does not
  show that kind_slots has no effect on bowl safety (debate 1/1).
- Federation tokens: 71 of 73 are a seat's first federation, so "1 token held" there says nothing about spending.
  Only two seats formed twice in R1–3: pair-010/game-1-A23 seat 1 (R2 token 5 spent before the R3 forming → holds 1)
  and the B Bescods seat above (R2 token 13 still unspent at the R3 forming → holds 2). Too few second formings to
  read token use; the 11-30 gate (≥3 federations, all tokens but one used) is a 6R measure and is not tested here.
- What 175 left open stays open: the budget was invalid (60 s overruns A 11.0% · B 13.6%) and the cap-hit cause is
  unconfirmed (E622). This replay does not touch that.
- Second-model review: the result page has no `## 검수` section (no review ran on this command job).

No code or deployment change. Lab queue empty.

## Proposal (user decision, nothing queued)

- (ㄱ) E621 (ㄷ): keep kind_slots off by default, implement "federation step unification" (E620) first — bot turn, design
  from E614. No bowl violation was seen in 175 under kind_slots, and 175 shows no gain either.
- (ㄴ) E621 (ㄴ): re-run 175 with a cap or comparison-only budget so the run is valid — the cap number is the user's (≈7 h).
- (ㄷ) Log per-comparison start/end/abort times so the cap-hit cause can be read (Sonnet, small) before (ㄴ).
Bot recommendation: (ㄷ) → (ㄴ) once the user sets the cap; (ㄱ) in parallel.
