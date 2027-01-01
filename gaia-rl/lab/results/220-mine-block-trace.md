# 220-mine-block-trace — 완료

사용자 1-1 「해」(219 토론 1/1 · 2/2 뒤 ⏩): lab/scratch_220_block_trace.py로 적게 지은 8좌석(206 s2 네블라 · s3 란티다, 207 s2 아이타, 208 s1 제노스, 209 s0 팅커로이드 · s3 타클론, 210 s0 테란 · s1 다카니안) R1–R3의 광산 후보가 전부 막힌 결정(219에서 92)을 하나씩 추적. 읽을 것: 좌석마다 dec_all_blocked가 219와 같은지(검증) · agree/decisions, round_queue로 막힌 결정을 계획이 만들어진 결정의 상태로 나눈 수(큐 자체에 나중 광산 / 광산 든 계획이 비교돼 지거나 비김 / 광산 열림인데 광산 든 계획 비교 없음 / 광산 없고 광산 계획도 없음), 가지치기 표가 자른 광산의 항목(P1 2단계 이상 테라포밍 · 연구 3 미만, P2 QIC 2 이상 거리, P4 천연 가이아 QIC 부족, fed_spread · fed_tokens · fed_up · 기타), 결정마다 남은 계획 수 목록과 만든 단계. 판정은 리뷰 턴에서. 새 판 없음, 좌석당 0.5–2분, 예상 ≈10분, 제한 1시간.

종료 코드 0

```
== lab-206-gate-quartet-a-one-game 2
206 s2 Nevlas {'agree': 13, 'decisions': 13, 'dec_all_blocked': 2, 'queues_made': 3, 'dec_rq': 1}
  rq by making: {'no mine live and no compared plan had a mine': 1}
  prune entries (mine x decision): {'P1 2+ steps, terraforming < 3': 2}
== lab-206-gate-quartet-a-one-game 3
206 s3 Lantids {'agree': 11, 'decisions': 11, 'dec_all_blocked': 5, 'queues_made': 3, 'dec_rq': 4}
  rq by making: {'no mine live and no compared plan had a mine': 2, 'a mine plan was compared and lost or tied': 1, 'mines live, no compared plan had a mine': 1}
  prune entries (mine x decision): {'P1 2+ steps, terraforming < 3': 11}
== lab-207-gate-quartet-b-one-game 2
207 s2 Itars {'agree': 23, 'decisions': 23, 'dec_all_blocked': 12, 'queues_made': 5, 'dec_rq': 5}
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 51, 'P1 2+ steps, terraforming < 3': 5}
== lab-208-gate-quartet-c-one-game 1
208 s1 Xenos {'agree': 32, 'decisions': 32, 'dec_all_blocked': 21, 'queues_made': 7, 'dec_rq': 13}
  rq by making: {'no mine live and no compared plan had a mine': 9, 'a mine plan was compared and lost or tied': 4}
  prune entries (mine x decision): {'P2 range 2+ QIC': 47, 'Xenos R8-4a': 10, 'P1 2+ steps, terraforming < 3': 4, 'P4 natural Gaia without QIC': 2}
== lab-209-gate-quartet-d-one-game 0
209 s0 Tinkeroids {'agree': 18, 'decisions': 18, 'dec_all_blocked': 13, 'dec_rq': 7, 'queues_made': 5}
  rq by making: {'queue without a recorded making': 4, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 22, 'other (power_tf/tile/conv/family restore)': 5}
== lab-209-gate-quartet-d-one-game 3
209 s3 Taklons {'agree': 15, 'decisions': 15, 'dec_all_blocked': 9, 'queues_made': 4, 'dec_rq': 5}
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P1 2+ steps, terraforming < 3': 13}
== lab-210-gate-quartet-e-one-game 0
210 s0 Terrans {'agree': 20, 'decisions': 20, 'dec_all_blocked': 18, 'queues_made': 6, 'dec_rq': 10}
  rq by making: {'no mine live and no compared plan had a mine': 5, 'a mine plan was compared and lost or tied': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 41, 'P1 2+ steps, terraforming < 3': 9, 'P4 natural Gaia without QIC': 2}
== lab-210-gate-quartet-e-one-game 1
210 s1 Darkanians {'agree': 30, 'decisions': 30, 'queues_made': 7, 'dec_all_blocked': 12, 'dec_rq': 8}
  rq by making: {'a mine plan was compared and lost or tied': 5, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 45, 'other (power_tf/tile/conv/family restore)': 2}
```

<sub>agentmaco · 커밋 d2e3eebe · 2027-01-01T11:30:28+09:00 → 2027-01-01T11:35:11+09:00</sub>
