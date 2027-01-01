# 220d-mine-block-changed-moves — 완료

E909 (ㄴ) ⏩(코덱스 이상 없음, 메모: keep도 비교). 220c와 같은 8좌석 · 같은 스크립트, deea2cd에서 range_site 끈 재선택(keep = 큐 유지, clear = 큐 지움)마다 기록된 실제 수와 다른지 셈: 좌석 마지막 줄 'keep changed' · 'clear changed' · 'changed to <행동 종류>', 상세 줄(lab/scratch_220c_out, 220c 것 덮어씀) 끝 'changed … to … recorded …'. 판정 없음(관찰). 읽을 것: keep changed > 0이면 220c 「keep은 아무 결정도 안 바뀜」은 틀림(광산 열림 0이어도 비광산 선택이 바뀔 수 있음, 코덱스 메모); clear changed 중 광산 9 밖의 비광산 변경 수. 검증: 좌석마다 앞 줄(agree = decisions, stale check, keep/clear open · chose mine · rs_left 0)이 220c와 같음. 참고: 220c 고른 광산 필요 QIC는 이미 상세 줄에 있음(8건 1개 · 소행성 0). 새 판 없음, 220c 10분과 같음 → 예상 ≈10분, 제한 1시간.

종료 코드 0

```
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 51, 'P1 2+ steps, terraforming < 3': 5}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-207-gate-quartet-b-one-game-s2.txt
  stale check (33 class): {'still banned without queue, same coords': 4, 'still banned without queue, new coords': 1}
  range_site off (33 class): {'keep decisions': 5, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next prune': 3, 'keep next round_queue': 5, 'clear decisions': 5, 'clear open': 5, 'clear chose mine': 2, 'clear rs_left': 0, 'clear changed': 3, 'clear changed to Build': 2, 'clear changed to PowerAction': 1}
== lab-208-gate-quartet-c-one-game 1
208 s1 Xenos {'agree': 32, 'decisions': 32, 'dec_all_blocked': 21, 'queues_made': 7, 'dec_rq': 13}
  rq by making: {'no mine live and no compared plan had a mine': 9, 'a mine plan was compared and lost or tied': 4}
  prune entries (mine x decision): {'P2 range 2+ QIC': 47, 'Xenos R8-4a': 10, 'P1 2+ steps, terraforming < 3': 4, 'P4 natural Gaia without QIC': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-208-gate-quartet-c-one-game-s1.txt
  stale check (33 class): {'still banned without queue, same coords': 5, 'still banned without queue, new coords': 4}
  range_site off (33 class): {'keep decisions': 9, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 9, 'keep next prune': 3, 'clear decisions': 9, 'clear open': 6, 'clear chose mine': 2, 'clear rs_left': 0, 'clear next prune': 3, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 3, 'clear changed': 4, 'clear changed to Build': 2, 'clear changed to PowerAction': 1, 'clear changed to FreeAction': 1}
== lab-209-gate-quartet-d-one-game 0
209 s0 Tinkeroids {'agree': 18, 'decisions': 18, 'dec_all_blocked': 13, 'dec_rq': 7, 'queues_made': 5}
  rq by making: {'queue without a recorded making': 4, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 22, 'other (power_tf/tile/conv/family restore)': 5}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-209-gate-quartet-d-one-game-s0.txt
  stale check (33 class): {'still banned without queue, same coords': 2, 'still banned without queue, new coords': 1}
  range_site off (33 class): {'keep decisions': 3, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 3, 'clear decisions': 3, 'clear open': 2, 'clear chose mine': 0, 'clear rs_left': 0, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 1, 'keep next prune': 2, 'clear changed': 1, 'clear changed to PowerAction': 1}
== lab-209-gate-quartet-d-one-game 3
209 s3 Taklons {'agree': 15, 'decisions': 15, 'dec_all_blocked': 9, 'queues_made': 4, 'dec_rq': 5}
  rq by making: {'no mine live and no compared plan had a mine': 5}
  prune entries (mine x decision): {'P1 2+ steps, terraforming < 3': 13}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-209-gate-quartet-d-one-game-s3.txt
  stale check (33 class): {'still banned without queue, same coords': 5}
  range_site off (33 class): {'keep decisions': 5, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 5, 'keep next prune': 3, 'clear decisions': 5, 'clear open': 3, 'clear chose mine': 3, 'clear rs_left': 0, 'clear changed': 4, 'clear changed to Build': 3, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 2, 'clear changed to TechTileSpecialAction': 1}
== lab-210-gate-quartet-e-one-game 0
210 s0 Terrans {'agree': 20, 'decisions': 20, 'dec_all_blocked': 18, 'queues_made': 6, 'dec_rq': 10}
  rq by making: {'no mine live and no compared plan had a mine': 5, 'a mine plan was compared and lost or tied': 5}
  prune entries (mine x decision): {'P2 range 2+ QIC': 41, 'P1 2+ steps, terraforming < 3': 9, 'P4 natural Gaia without QIC': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-210-gate-quartet-e-one-game-s0.txt
  stale check (33 class): {'still banned without queue, new coords': 2, 'still banned without queue, same coords': 3}
  range_site off (33 class): {'keep decisions': 5, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next gaia_asteroid_hold': 3, 'keep next prune': 3, 'keep next round_queue': 5, 'clear decisions': 5, 'clear open': 4, 'clear chose mine': 1, 'clear rs_left': 0, 'clear changed': 3, 'clear changed to Upgrade': 1, 'clear changed to GaiaFormation': 1, 'clear changed to Build': 1, 'clear next prune': 1, 'clear next terrans_rules R9-5': 1}
== lab-210-gate-quartet-e-one-game 1
210 s1 Darkanians {'agree': 30, 'decisions': 30, 'queues_made': 7, 'dec_all_blocked': 12, 'dec_rq': 8}
  rq by making: {'a mine plan was compared and lost or tied': 5, 'no mine live and no compared plan had a mine': 3}
  prune entries (mine x decision): {'P2 range 2+ QIC': 45, 'other (power_tf/tile/conv/family restore)': 2}
  lines -> /home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_220c_out/lab-210-gate-quartet-e-one-game-s1.txt
  stale check (33 class): {'still banned without queue, new coords': 2, 'open without queue, new coords': 1}
  range_site off (33 class): {'keep decisions': 3, 'keep open': 0, 'keep chose mine': 0, 'keep rs_left': 0, 'keep next round_queue': 3, 'keep next owner 2026-12-14': 1, 'clear decisions': 3, 'clear open': 1, 'clear chose mine': 0, 'clear rs_left': 0, 'clear next B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1)': 2, 'clear next owner 2026-12-14': 1, 'keep next prune': 2, 'clear changed': 1, 'clear changed to ExploreSpaceship': 1, 'clear next prune': 1}
```

<sub>agentmaco · 커밋 1a1e537a · 2027-01-01T15:08:35+09:00 → 2027-01-01T15:18:18+09:00</sub>
