# 220c-mine-block-range-site-off — 완료

E908 (ㄱ), 220b 토론 1/1 뒤 코덱스 이상 없음 → 진행. 5b23647의 lab/scratch_220_block_trace.py로 220b와 같은 8좌석 R1–R3 재생. 220의 33결정(큐 만든 때 필터 통과 광산 0 · 비교 계획에도 없음)마다 range_site(사용자 12-21 E858)를 끄고 두 번 더 재선택: ⓐ keep = 큐 유지(완화 A/B와 같은 조건) ⓑ clear = 큐 지움. 읽을 것: 좌석 마지막 줄 'range_site off (33 class)' — keep/clear 각 decisions · open · chose mine · rs_left(반드시 0) · next <사유>(안 열린 결정의 다음 사유); 상세 줄 lab/scratch_220c_out/<run>-s<seat>.txt(열린 좌표별 필요 QIC, QIC 1개당 사거리 +2). 검증: 좌석마다 앞 네 줄이 220b와 같음(agree = decisions, stale check 같음). 사전 판정: range_site가 유일 기록 사유였던 29결정 기준, keep에서 15결정 이상 광산이 열리고 교사가 광산을 고르면 → range_site 완화 A/B 후보(스위치 「연방 계획 자리 광산이 하나도 안 열릴 때만 QIC 점프 허용」, R1–R3, 8좌석 시드). 15는 29의 절반: 절반 미만이면 완화가 바꾸는 결정이 적어 A/B로 읽기 어려움(읽기 선 25충전, 088). 미달은 완화 A/B 후보 탈락일 뿐 range_site가 원인이 아니라는 증거가 아님; clear에서 열리는데 keep에서 안 열리면 큐와 range_site가 함께 막는 것으로 읽음. 광석 비용은 ore_terraform 사유(next)로 드러남. 새 판 없음, 220b 8분 + 재선택 2회(33결정뿐) → 예상 ≈12분, 제한 1시간.

종료 코드 0

```
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 51, 'P1 2+ steps, terraforming < 3': 5}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-207-gate-quartet-b-one-game-s2.txt
  stale check (33 class): {'still banned without queue, same coords': 4, 'still banned without queue, new coords': 1}
  range_site off (33 class): {'keep decisions': 5, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next prune': 3, 'keep next round_queue': 5, 'clear decisions': 5, 'clear open': 5, 'clear chose mine': 2, 'clear rs_left': 0}
== lab-208-gate-quartet-c-one-game 1
208 s1 Xenos {'agree': 32, 'decisions': 32, 'dec_all_blocked': 21, 'queues_made': 7, 'dec_rq': 13}
  rq by making: {'no mine live and no compared plan had a mine': 9, 'a mine plan was compared and lost or tied': 4}
  prune entries (mine x decision): {'P2 range 2+ QIC': 47, 'Xenos R8-4a': 10, 'P1 2+ steps, terraforming < 3': 4, 'P4 natural Gaia without QIC': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-208-gate-quartet-c-one-game-s1.txt
  stale check (33 class): {'still banned without queue, same coords': 5, 'still banned without queue, new coords': 4}
  range_site off (33 class): {'keep decisions': 9, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 9, 'keep next prune': 3, 'clear decisions': 9, 'clear open': 6, 'clear chose mine': 2, 'clear rs_left': 0, 'clear next prune': 3, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 3}
== lab-209-gate-quartet-d-one-game 0
209 s0 Tinkeroids {'agree': 18, 'decisions': 18, 'dec_all_blocked': 13, 'dec_rq': 7, 'queues_made': 5}
  rq by making: {'queue without a recorded making': 4, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 22, 'other (power_tf/tile/conv/family restore)': 5}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-209-gate-quartet-d-one-game-s0.txt
  stale check (33 class): {'still banned without queue, same coords': 2, 'still banned without queue, new coords': 1}
  range_site off (33 class): {'keep decisions': 3, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 3, 'clear decisions': 3, 'clear open': 2, 'clear chose mine': 0, 'clear rs_left': 0, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 1, 'keep next prune': 2}
== lab-209-gate-quartet-d-one-game 3
209 s3 Taklons {'agree': 15, 'decisions': 15, 'dec_all_blocked': 9, 'queues_made': 4, 'dec_rq': 5}
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P1 2+ steps, terraforming < 3': 13}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-209-gate-quartet-d-one-game-s3.txt
  stale check (33 class): {'still banned without queue, same coords': 5}
  range_site off (33 class): {'keep decisions': 5, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 5, 'keep next prune': 3, 'clear decisions': 5, 'clear open': 3, 'clear chose mine': 3, 'clear rs_left': 0, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 2}
== lab-210-gate-quartet-e-one-game 0
210 s0 Terrans {'agree': 20, 'decisions': 20, 'dec_all_blocked': 18, 'queues_made': 6, 'dec_rq': 10}
  rq by making: {'no mine live and no compared plan had a mine': 5, 'a mine plan was compared and lost or tied': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 41, 'P1 2+ steps, terraforming < 3': 9, 'P4 natural Gaia without QIC': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-210-gate-quartet-e-one-game-s0.txt
  stale check (33 class): {'still banned without queue, new coords': 2, 'still banned without queue, same coords': 3}
  range_site off (33 class): {'keep decisions': 5, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 5, 'keep next gaia_asteroid_hold': 3, 'keep next prune': 3, 'clear decisions': 5, 'clear open': 4, 'clear chose mine': 1, 'clear rs_left': 0, 'clear next terrans_rules R9-5': 1, 'clear next prune': 1}
== lab-210-gate-quartet-e-one-game 1
210 s1 Darkanians {'agree': 30, 'decisions': 30, 'queues_made': 7, 'dec_all_blocked': 12, 'dec_rq': 8}
  rq by making: {'a mine plan was compared and lost or tied': 5, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 45, 'other (power_tf/tile/conv/family restore)': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-210-gate-quartet-e-one-game-s1.txt
  stale check (33 class): {'still banned without queue, new coords': 2, 'open without queue, new coords': 1}
  range_site off (33 class): {'keep decisions': 3, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 3, 'keep next owner 2026-12-14': 1, 'clear decisions': 3, 'clear open': 1, 'clear chose mine': 0, 'clear rs_left': 0, 'clear next owner 2026-12-14': 1, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 2, 'keep next prune': 2, 'clear next prune': 1}
```

<sub>agentmaco · 커밋 a07f20e8 · 2027-01-01T14:43:45+09:00 → 2027-01-01T14:53:27+09:00</sub>
