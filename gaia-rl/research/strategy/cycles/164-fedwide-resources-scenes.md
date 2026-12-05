# Cycle 164 — wide queue of the first federation vs the teacher's own choice — does it bring more resources?, 10 scenes to the start of round 5

teacher = `…_nevlastracks_qicore` cap60-p2, 4 comparisons, all seats, free choice (its search knows the narrow queue). moves · resources =
the same teacher, but the seat of the scene first plays the wide queue (`fed_queue_wide`, E578 / E579) with a move priced at 1000 or at 0;
one arm when both queues are the same. Queued 2026-12-05 by the user: 「수를 줄이는건 의미가 없지 않나? 자원을 더 받으면 모를까. lab에서
확인해」 (E579). Scenes: in recorded games 161–163 the first turn of a seat where the wide queue differs from the narrow one (9), plus the one
turn where the two prices differ (162 row 77). No strategy source claim is under test.
Pre-registered: observation, one run an arm, no adoption verdict. Read first: resources received by the seat from the scene to the start of
round 5, queue − teacher. Reading rule: when the received resources do not grow, fewer moves or buildings alone are not counted as a gain.
agentmaco, commit 94ef6f6e, 2026-12-05 04:49 → 05:46 (57 min). Result: lab/results/164-fedwide-resources-scenes.md.

**Health: clean.** 21 runs of 21, errors 0, all reached round 5; 1 of 2,294 decisions over 60 s (163 row 66, queue arm).

**Charges in rounds 1–3 (the verdict of A/B tests): not measured.** The run started with the script before b68a026c, so `charges_to_r4` and
`spent` are missing. `charges_gained` below runs to the start of round 5 and must not be read as the 1–3R value.

## Resources received, queue − teacher (in power: ore 3, credit 1, QIC 4, knowledge 4, charge 1)

"Received" = the sum of the net increases of each step, not gross income (a step that pays and receives cancels out).

| Scene | Queue | Received, teacher → queue | Difference | Charges to R5, difference | Buildings | First federation, teacher → queue (buildings / mines / satellites) |
|---|---|---|---:|---:|---:|---|
| 161 row 82 R2 Bescods | done | 161 → 156 | −5 | −25.9 | 0 | 4/4/3 → 5/3/5 (federations at R5: 2 → 1) |
| 161 row 90 R2 BalTaks | done | 205 → 186 | −19 | −29.7 | +1 | 4/2/3 → 4/2/3 |
| 161 row 97 R2 Xenos | done | 170 → 170 | 0 | 0.0 | 0 | 4/1/6 → 4/1/6 (same moves in that round) |
| 162 row 70 R2 Nevlas | done | 142 → 172 | **+30** | +42.5 | 0 | 5/3/4 → 4/1/3 |
| 162 row 72 R2 BalTaks | done | 175 → 157 | −18 | −16.5 | 0 | 4/2/6 → 3/0/6 |
| 162 row 77 R2 Nevlas, moves | done | 148 → 129 | −19 | −55.5 | −1 | 5/3/4 → 4/1/4 |
| 162 row 77 R2 Nevlas, resources | done | 148 → 139 | −9 | −15.8 | −1 | 5/3/4 → 4/1/3 |
| 162 row 116 R3 Xenos | done | 129 → 166 | **+37** | +60.0 | +3 | 3/0/4 → 3/0/3 |
| 163 row 66 R2 Nevlas | done | 213 → 197 | −16 | −27.4 | 0 | 3/0/2 → 3/0/2 |
| 163 row 67 R2 BalTaks | **broken** before the second trading station | 196 → 190 | −6 | −21.2 | −1 | R2 4/2/3 → R3 3/0/1 |
| 163 row 114 R3 Xenos | done | 90 → 102 | **+12** | +15.0 | +1 | 5/3/5 → 4/1/4 |

| Mean of 10 scenes | moves − teacher | resources − teacher |
|---|---:|---:|
| received (power) | **−0.4** (median −5.5, sd 20.5) | **+0.6** (median −5.5, sd 19.7) |
| scenes more / same / less | 3 / 1 / 6 | 3 / 1 / 6 |
| ore · credits · QIC · knowledge · charged | −0.6 · +6.2 · −0.6 · −0.7 · +0.4 | −0.4 · +5.8 · −0.6 · −0.6 · +0.8 |
| charges to R5 (not the verdict) | −5.9 | −1.9 |
| buildings · federations · VP at R5 | +0.3 · −0.1 · −2.2 | +0.3 · −0.1 · −2.7 |
| first federation: buildings · mines · satellites | −0.4 · −1.1 · −0.3 | −0.4 · −1.1 · −0.4 |

Without the scene where both arms played the same and the one where the queue broke (8 scenes): received +0.2 (moves) and +1.5 (resources),
3 more and 5 less in both. Numbers recounted from `metrics.rows` of the result file.

## Activation

The queue was played to the declaration in 10 of 11 queue runs. It did what it is built for: 1.1 fewer mines and 0.3–0.4 fewer satellites in
the first federation. 161 row 97 shows nothing (the teacher played the same line by itself). 161 row 82 is the case against it: mines 4 → 3,
but buildings 4 → 5 and satellites 3 → 5, and the second federation before round 5 is gone.

## Reading (HANDOFF 1 order)

- **No gain was found in this measure** (−0.4 / +0.6 on about 160, 3 scenes of 10). The measure is the sum of the net increases of each step:
  what a step pays and receives cancels out, so whether the gross income grew is not known. By the rule written before the run the fewer mines and
  satellites are not counted as a gain.
- ① Noise: one run an arm, scene differences from −19 to +37, so "the wide queue loses resources" is not shown either. The 10 scenes are 9 seats
  (162 Nevlas twice). Two of the three scenes with more are the round 3 scenes, both Xenos: too few for a rule by faction or round.
- ② Activation: fired (above). The result is not a queue that failed to run.
- ③ Scope: the queue is forced here; whether the teacher's search would pick it was not tested.
- ⑤ Window: the runs stop at the start of round 5. Mines left outside the first federation could pay as a later federation in rounds 5–6; this
  run cannot say so. At round 5 no seat had more federations with the queue, one had fewer.
- What the mean hides: credits +6 and ore −0.5, while ore is what the seats are short of (E566).

No code or deployment change. The lab queue is empty; the theory phase stays.

## Proposal (nothing queued)

- (ㄱ) Leave `fed_queue_wide` off (it is off by default; the code stays). No cost.
- (ㄴ) Run again with `--end 4` for the 1–3R charges and the spent resources: under 1 lab hour. Not recommended: the question was the received
  resources, and one run an arm would stay an observation.
- (ㄷ) Back to what brings resources directly: `fill_short` as narrowed in E570 — when ore or credits are short and the power action that pays
  them is already open, give it one comparison; not forced, no burning, no new threshold, off by default. One bot turn, no game.

Bot recommendation: (ㄱ) and (ㄷ). **정정(사용자 「넓은 큐를 왜 끄자고 하지? 판단할때 도움되라고 하는건데?」)**: 164는 넓은 큐를 **강제로** 두었고, 스위치를 켜면 큐는 비교 1개(`fed_queue_slot`, 좁은 큐 자리)를 받고 롤아웃이 고름 → 164로는 켤지 끌지 못 정함, (ㄱ) 「꺼 둠」 추천 철회. 켰을 때의 대가 = 좁은 큐 비교가 빠지고 계산이 한 번에 최대 5.6초(E578). 다음 후보: 같은 10장면을 「교사 + 좁은 큐」와 「교사 + 넓은 큐(켬)」로 5R까지 두고, 탐색이 넓은 큐를 고른 횟수를 셈(lab 약 1시간, 관찰; 토론 1/1 코덱스 지적 수용: 받은 자원은 지금 스크립트가 수마다 순증가만 세므로 이 실험의 판단 근거로 쓰지 않음, 실제 지급량을 따로 재려면 스크립트 수정이 먼저) — 사용자 답 대기.
