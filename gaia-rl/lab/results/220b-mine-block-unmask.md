# 220b-mine-block-unmask — 완료

사용자 1-1 「진행해」(220 토론 1/1 · 2/2 뒤 ⏩): 고친 lab/scratch_220_block_trace.py(e371849 — 좌표 → 사유 목록, round_queue로 막힌 결정은 큐를 지우고 다시 골라 가려진 사유를 꺼냄)로 220과 같은 8좌석 R1–R3 재생. 검증: 좌석마다 처음 세 줄이 220과 같음(agree = decisions, dec_all_blocked 합 92, dec_rq 합 53). 읽을 것: 좌석 마지막 줄 stale check(220의 'no mine live and no compared plan had a mine' 33결정을 new coords / same coords, ban lifted (open without queue) / same coords, still banned without queue로 나눔, 합 33), 상세 줄은 lab/scratch_220b_out/<run>-s<seat>.txt. 판정은 리뷰 턴에서: still banned가 다수면 막힘 원인은 큐가 아니라 금지(QIC 거리 · big_first 등), new coords · open이 다수면 낡은 큐 → round_queue 재계획 스위치 후보. 새 판 없음, 좌석당 1–3분(재선택 한 번 더), 예상 ≈15분, 제한 1시간.

종료 코드 0

```
  rq by making: {'no mine live and no compared plan had a mine': 2, 'a mine plan was compared and lost or tied': 1, 'mines live, no compared plan had a mine': 1}
  prune entries (mine x decision): {'P1 2+ steps, terraforming < 3': 11}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220b_out/lab-206-gate-quartet-a-one-game-s3.txt
  stale check (33 class): {'same coords, still banned without queue': 1, 'new coords': 1}
== lab-207-gate-quartet-b-one-game 2
207 s2 Itars {'agree': 23, 'decisions': 23, 'dec_all_blocked': 12, 'queues_made': 5, 'dec_rq': 5}
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 51, 'P1 2+ steps, terraforming < 3': 5}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220b_out/lab-207-gate-quartet-b-one-game-s2.txt
  stale check (33 class): {'same coords, still banned without queue': 4, 'new coords': 1}
== lab-208-gate-quartet-c-one-game 1
208 s1 Xenos {'agree': 32, 'decisions': 32, 'dec_all_blocked': 21, 'queues_made': 7, 'dec_rq': 13}
  rq by making: {'no mine live and no compared plan had a mine': 9, 'a mine plan was compared and lost or tied': 4}
  prune entries (mine x decision): {'P2 range 2+ QIC': 47, 'Xenos R8-4a': 10, 'P1 2+ steps, terraforming < 3': 4, 'P4 natural Gaia without QIC': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220b_out/lab-208-gate-quartet-c-one-game-s1.txt
  stale check (33 class): {'same coords, still banned without queue': 5, 'new coords': 4}
== lab-209-gate-quartet-d-one-game 0
209 s0 Tinkeroids {'agree': 18, 'decisions': 18, 'dec_all_blocked': 13, 'dec_rq': 7, 'queues_made': 5}
  rq by making: {'queue without a recorded making': 4, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 22, 'other (power_tf/tile/conv/family restore)': 5}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220b_out/lab-209-gate-quartet-d-one-game-s0.txt
  stale check (33 class): {'same coords, still banned without queue': 2, 'new coords': 1}
== lab-209-gate-quartet-d-one-game 3
209 s3 Taklons {'agree': 15, 'decisions': 15, 'dec_all_blocked': 9, 'queues_made': 4, 'dec_rq': 5}
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P1 2+ steps, terraforming < 3': 13}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220b_out/lab-209-gate-quartet-d-one-game-s3.txt
  stale check (33 class): {'same coords, still banned without queue': 5}
== lab-210-gate-quartet-e-one-game 0
210 s0 Terrans {'agree': 20, 'decisions': 20, 'dec_all_blocked': 18, 'queues_made': 6, 'dec_rq': 10}
  rq by making: {'no mine live and no compared plan had a mine': 5, 'a mine plan was compared and lost or tied': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 41, 'P1 2+ steps, terraforming < 3': 9, 'P4 natural Gaia without QIC': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220b_out/lab-210-gate-quartet-e-one-game-s0.txt
  stale check (33 class): {'new coords': 2, 'same coords, still banned without queue': 3}
== lab-210-gate-quartet-e-one-game 1
210 s1 Darkanians {'agree': 30, 'decisions': 30, 'queues_made': 7, 'dec_all_blocked': 12, 'dec_rq': 8}
  rq by making: {'a mine plan was compared and lost or tied': 5, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 45, 'other (power_tf/tile/conv/family restore)': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220b_out/lab-210-gate-quartet-e-one-game-s1.txt
  stale check (33 class): {'new coords': 3}
```

<sub>agentmaco · 커밋 c157a110 · 2027-01-01T14:25:47+09:00 → 2027-01-01T14:33:39+09:00</sub>
