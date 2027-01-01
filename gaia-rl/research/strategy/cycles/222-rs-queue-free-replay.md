# Cycle 222 — replay of 221's B seats — rs_queue_free: queue's forced move vs choice, R1–R3

No A/B. Command: `lab/scratch_221_replay.py` (a9f7143) replays the 20 B-arm seats of 221 (seat teacher rebuilt from the
manifest, choose at every own decision, observe after every move, 211 engine build) and, when `rs_queue_free` acts on the root
decision, captures the index `round_queue.next_index` would have forced. Proposed E911 (ㄱ) after 221 debate 1/1
(Codex memo: include both-arm R1–R3 QIC spend). Pre-registered: no verdict; if "changed to non-mine" ≥ 18/36, narrow the switch
to "release only when the search picks a mine" before stage 2, else stage 2 (E911 (ㄴ)).
agentmaco, commit a9f7143. Result: lab/results/222-rs-queue-free-replay.md (**failed**, exit 1); full lines in gaia-lab
`lab/scratch_221_out.txt`.

**Health: 19/20 seats.** Every replayed seat agree = decisions (100%), hits = recorded hits. **pair-001/game-0-A23 s1 BalTaks
failed**: `ValueError: No eligible continuation` in a search rollout (`baseline-teacher-20260917/four_factions/preparation.py:555`),
reproduced in the bot turn; the recorded game did not fail, cause not examined (replay environment vs live run). Its 4
activations are missing (32/36 read).

## Activations (32/36, `lab/scratch_221_out.txt`)

| class | n | detail |
|---|---:|---|
| unchanged (chosen = queue's forced index) | 15 | research 2 · ship exploration 4 · power action 2 · upgrade 4 · tech-tile action 2 · Rebellion 1 |
| changed to mine | 5 | Firaks R1 · Itars R1 · Xenos R1 (quartet c, pair-002) · SpaceGiants R1 · R2; range QIC 1 each |
| changed to non-mine | 12 | upgrade 5 · power action 2 · research 1 · ship 1 · credit terraform 1 · Gaia formation 1 · Rebellion 1 (HadschHallas) |

Even if BalTaks' 4 were all non-mine: 16 < 18 → pre-registered branch = stage 2, no narrowing.
Xenos in quartet e (pair-004 s3): 1 activation, changed to non-mine (upgrade).

## QIC spent R1–R3 (net QIC drop on own moves, all seats, one line per game; `lab/scratch_222_qic.py`)

A 69 → B 77 over 10 games (20 seats each). One seat per arm for 16 factions: BalTaks 4 → 9, Tinkeroids 1 → 6,
SpaceGiants 2 → 4, Darkanians 5 → 2; two seats per arm for Terrans 12 → 9 and Xenos 10 → 12 (quartets c and e; debate 1/1,
first written as one seat each). Reference only.

## Reading

- ② activation: nearly half the activations (15/32) leave the move as the queue had it — the queue is dropped but the search
  agrees; the switch opens a mine in 5/32 (all 1 QIC) and changes to another move in 12/32.
- Pre-registered branch holds even in the worst case for the missing seat → stage 2.
- The BalTaks replay failure does not touch the 221 games (recorded, complete); not fixed.

No code or deployment change. Lab queue: 223 (stage 2).

## Proposal

- (ㄱ) Stage 2 queued (E912 ⏩): 223, BalTaks · Itars (b), Firaks (a), SpaceGiants · Xenos (e), 6 new seeds each × seat swap
  = 36 games R1–R3 ≈35 min; Xenos verdict limited to quartet e (Codex memo), record whether its mine change recurs.
- (ㄴ) BalTaks replay failure: explain only if a later replay needs that seat.
Bot recommendation: (ㄱ), already queued.
