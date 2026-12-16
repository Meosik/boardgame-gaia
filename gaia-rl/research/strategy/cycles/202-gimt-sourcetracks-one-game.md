# Cycle 202 — 200 spec + source_tracks + economy cap by LF tile side — one observation game, 6R

Spec = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json` on all four seats (same as 200), plus
owner_bans 18 `source_tracks` (a research step only on the faction's guide tracks, exception when the action has no
guide-track candidate; same-tile choice only, E809 · E812, b617ffc · 93cc2d3 · 605eb3a) and the mj01 Economy cap by
the LF economy tile side (front 2 · back 4, E811, 8b65592). Queued 12-16 by the user's 「진행해」 (E809 · E811).
Pre-registered: observation only, no verdict — ① health ② research tracks per faction/round, off-guide steps 0
(200: Taklons R3–R4 AI 4, Itars R4–R6 AI 3) ③ tile choice ④ R1–4 new buildings, first federation round
⑤ final VP for reference (200: Geodens 115 · Itars 102 · Moweyds 100 · Taklons 84).
Moweyds · Itars · Geodens · Taklons, seed gimt-quartet-729 × 1 game, comparisons 4, cap 15 s, 6R, agentmaco,
commit e1cbffe3 (+605eb3a per E812), 19:12 → 19:14 (2.6 min). Result: lab/results/202-gimt-sourcetracks-one-game.md.

**Health: clean.** 1/1 complete, errors · timeouts · fallback 0, 317 decisions (200: 280), max decision 4.8 s.

## Charges in rounds 1–3 (the verdict)

Not an A/B (one game, `--single`) — no charge verdict. Final VP (reference only): Geodens 137 · Moweyds 103 ·
Taklons 88 · Itars 86 (200: 115 · 100 · 84 · 102). **The game splits from 200 at R1 step 39** (Moweyds: 200 research
Navigation → 202 Gaia formation 2,2), so per-faction VP and building differences are not attributable to one change.

## Activation

Tool: `lab/scratch_202_game.py` (decision log; research steps = ResearchAdvance · EclipseResearch · RebellionGainTech
with a track) and the job's `research_counts.py --rounds 1-6`.

| Seat | source_tracks blocks | Research steps by round | Guide tracks (`_faction_tracks`) |
|---|---:|---|---|
| Moweyds | 19 | R1 AI · R2 AI AI · R3 AI AI Sci Sci · R4 Gaia TF Gaia · R5 Eco Gaia · R6 Nav Nav | science · AI (+ moweyds_rules by opening) |
| Itars | 1 | R1 TF · R2 Eco · R3 Gaia · R4 Gaia · R5 Nav(Eclipse) Gaia | itars_rules by plan |
| Geodens | 46 | R1 Gaia · R2 Nav · R3 AI AI AI(Rebellion tile) · R4 Eco(Rebellion tile) Nav TF · R5 TF TF · R6 TF Eco | mj01: TF · Nav · Eco · AI · Gaia |
| Taklons | 21 | R1 Eco TF(Eclipse) · R2 Nav(Eclipse) · R3 Sci Eco(Eclipse) Eco · R4 Nav Sci(Eclipse) TF TF · R5 TF · R6 Nav(Eclipse) | taklons_rules: Eco · Sci · TF (+ Nav < 2) |

- **The 200 off-guide steps are gone**: Taklons AI 4 → 0, Itars AI 3 → 0. Geodens AI 3 in R3 is on its mj01 guide
  list (`teacher_patches.py:3438`).
- **Moweyds R4–R6: 7 steps off science · AI** (Gaia 3 · TF 1 · Eco 1 · Nav 2) after AI 5 and Science +2 by R3.
  Consistent with the E809 exception (no guide-track candidate left once AI/Science hit their caps), **not checked**
  per decision. Taklons Nav R6 (Eclipse) also past Nav 2 — same question.
- Economy tile side of this game and the top Economy level per seat: **not measured** (side not in result.json;
  needs a replay).

New buildings per round R1–R6 (same tool): Moweyds 0 3 0 2 2 2 · Itars 1 1 2 1 2 1 · Geodens 1 1 1 4 4 2 ·
Taklons 1 0 1 2 4 1 — **Taklons R3–R4 1 · 2** (200: 0 · 0). Federations: first at R3 for Moweyds · Itars · Geodens,
R4 Taklons (same as 200); totals 1 · 2 · 3 · 1 (200: 2 · 2 · 1 · 1). Tile choice (③): not checked beyond the job's
federation-token list; no tile-vs-tile check this turn.

## Reading (HANDOFF 1 order)

- Taklons · Itars tracks: ② activation confirmed — the ban fired (21 · 1 blocks) and the AI steps from 200 vanished.
- Moweyds late off-guide steps: ③ scope — the "no guide candidate" exception opens every track once the guide tracks
  are capped; whether that is the exception or a leak is open (one count, bot turn).
- VP and buildings: ① one game, split at R1 step 39 → not readable as an effect. Taklons R3–R4 buildings 0 → 3 is the
  direction asked for, not attributable.
- Health and timing clean (max 4.8 s).
- Second-model review: the result page has no 검수 section.

No code or deployment change. Lab queue empty.

## Addendum E814 (user 「ㄱ 대로 해」, bot turn) — off-guide steps, Moweyds tracks, buildings, resources

Tool: `lab/scratch_202_replay.py` (replays the game with the 202 spec installed; per research step: the allowed set
as `source_tracks` computes it — guide ∪ prune_tracks below caps — and whether a candidate of the same action type
was on it). Economy tile side of this game: **VictoryPoints (back) → Economy cap 4**.

- **Leaks 0.** Every off-guide step had no allowed candidate (E809 exception): Moweyds R4–R6 7 steps (allowed set
  only Science until Science 4, then empty), Taklons R6 Eclipse Navigation (allowed set empty: Science 5, Economy 4,
  Navigation capped).
- **Why Moweyds ran AI first**: opening TS → lab → knowledge academy in R1 (lab start, no institute). moweyds_rules
  gives (navigation, science, ai), but Navigation is capped at 0 by the mj01 range-tile rule (MJ01-08: with the +1
  range tile Navigation stops; `teacher_patches.py:3563`). Left: Science · AI → AI 5 by R3.
  Source SH-MW (`conflicts/general-and-lf.md:119`): lab start = Navigation 2 → Gaia 3-VP tile → Gaia/AI, institute
  R3–R4; council start = knowledge · AI. Two code gaps: the lab-start set has Science where the source has Gaia
  (code-plan R6-1 bot reading), and the range-tile cap overrides the source's Navigation 2. Moweyds never built the
  institute (end: 7 mines, 2 labs, 1 academy).
- **Buildings**: no rule limit per round; end totals Geodens 15 · Taklons 12 · Itars 11 · Moweyds 10 (new per round
  mostly 0–2, Geodens 4 · 4 in R4–R5). B20-04 (14 buildings → 3 federations, 15 → 4) — only Geodens reaches it.
- **Idle resources at pass** (mid-game, carried over, not lost): Taklons R1 c10 o8, R4 c7 o7 k5; Geodens R5 c14 o9 k5;
  Moweyds R2 k6; QIC 3 at R3 pass for Moweyds and Geodens. End stock small (≤ c8). Free actions over the game:
  power burned Itars 10 (6×1, 2×2), Taklons 5, Moweyds 3, Geodens 1; QIC → ore Moweyds 3, Taklons 2, Geodens 1;
  ore → credits Taklons 6 (E814 said 8 — corrected E815), Moweyds 3, Geodens 3, Itars 2 (decision log count).
- E815 (user 「광석 돈으로 바꾸는거 아직도 안막았어? 파워는 의회 능력때문에 10개 태운거지?」): ore → credits is already
  payment-only (E368, `teacher_patches.py:8283` CONV_PAY); all 7 conversions are followed by a paid action of the same
  seat (lab, TS ×2, PI, mine, Moweyds ship credit-terraform) except Itars R5 2 ore → next action a federation (no
  credit cost) — open. Moweyds R4 3 ore → credits → ship credit-terraform: ore turned into terraforming money, a way
  around ore_terraform (E788) — open. Itars burns: engine puts each burned token in the Gaia area
  (`gaia-engine/src/rules/engine.rs:7828`, faction ability, no token lost); 4 there at the Gaia phase → tech tile
  with the institute (built R3). Burns R1 1 · R2 1 (before the institute) · R3 2 · R5 6 → one tile (R5 step 258,
  standard 6); R3's 2 gave no tile.

## Proposal (user decision, nothing queued)

- (ㄱ) Moweyds R4–R6 · Taklons R6 off-guide steps: per decision, was a guide-track candidate in the same action group
  (leak) or none (exception)? Bot turn, decision log only.
- (ㄴ) Record the economy tile side in result.json (Sonnet, small) so ② can be read without replay.
- (ㄷ) Same spec on other seeds (≈3 min/game; seed count by the user).
Bot recommendation: (ㄱ) + (ㄴ).
