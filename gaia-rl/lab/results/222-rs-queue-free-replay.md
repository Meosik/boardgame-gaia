# 222-rs-queue-free-replay — 실패

E911 (ㄱ) ⏩(221 토론 1/1 뒤 코덱스 이상 없음, 메모: 두 팔 전체 QIC 지출 포함). 221 런의 B팔 20좌석(10판 × 2)을 lab/scratch_221_replay.py로 재생(220 스크립트 방식, 211 엔진, 좌석 교사 재구성 · 매 결정 choose · observe). rs_queue_free가 루트 결정에서 발동할 때 큐가 강제하려던 수(round_queue.next_index 가로챔)와 실제 선택을 비교해 unchanged · changed to mine · changed to non-mine으로 나누고, 고른 광산의 range_qic와 그때 QIC를 적음; 판마다 네 좌석 R1–R3 QIC 지출(자기 수에서 QIC 순감소 합, 두 팔 모두 — 221 사전 등록 (다) 마무리). 판정 없음(관찰). 검증: 좌석마다 agree = decisions, hits = recorded hits(합 36). 읽을 것: (가) 36 발동 = 그대로 · 광산으로 바뀜 · 비광산으로 바뀜 수(종족별); (나) 광산 range_qic 분포; (다) A팔 vs B팔 R1–R3 QIC 지출(같은 좌석 종족, 판 줄이 B좌석마다 두 번 찍히니 판당 한 번만 셈). 다음 단계(E911): 비광산으로 바뀜이 발동의 절반 이상(≥18/36)이면 (ㄷ) 스위치를 「해제 뒤 검색이 광산을 고를 때만」으로 좁힌 뒤 2단계, 아니면 (ㄴ) 다섯 종족 2단계 충전 A/B. 출력 꼬리가 잘리면 gaia-lab lab/scratch_221_out.txt에 전 줄. 봇 턴 시험: pair-000/game-0-A02 s1 파이락 agree 37/37, hits 2 = recorded 2(그대로 1 · 광산 1, range_qic 1), 1분 미만 → 20좌석 ≈15분, 제한 1시간.

종료 코드 1

```
221 pair-002/game-0-A03 s2 Ambas arm B {'agree': 21, 'decisions': 21, 'recorded hits': 0}
  qic spent R1-R3: HadschHallas(A) 7 · Xenos(B) 8 · Ambas(B) 2 · Terrans(A) 6
221 pair-002/game-1-A12 s0 HadschHallas arm B {'agree': 43, 'decisions': 43, 'recorded hits': 1, 'hits': 1, 'changed to non-mine': 1}
  R1 step 39 changed to non-mine: forced RebellionGainTechTile -> chose RebellionGainTechTile@None range_qic None qic_now 3 recorded_hit True
  qic spent R1-R3: HadschHallas(B) 5 · Xenos(A) 6 · Ambas(A) 2 · Terrans(B) 5
221 pair-002/game-1-A12 s3 Terrans arm B {'agree': 37, 'decisions': 37, 'recorded hits': 3, 'hits': 3, 'changed to non-mine': 1, 'unchanged': 2}
  R1 step 27 changed to non-mine: forced Upgrade -> chose Upgrade@-1,0 range_qic None qic_now 1 recorded_hit True
  R1 step 34 unchanged: forced ExploreSpaceship -> chose ExploreSpaceship@None range_qic None qic_now 2 recorded_hit True
  R1 step 38 unchanged: forced ResearchAdvance -> chose ResearchAdvance@None range_qic None qic_now 1 recorded_hit True
  qic spent R1-R3: HadschHallas(B) 5 · Xenos(A) 6 · Ambas(A) 2 · Terrans(B) 5
221 pair-003/game-0-A13 s0 Tinkeroids arm B {'agree': 39, 'decisions': 39, 'recorded hits': 5, 'hits': 5, 'unchanged': 1, 'changed to non-mine': 4}
  R1 step 22 unchanged: forced Upgrade -> chose Upgrade@-7,1 range_qic None qic_now 1 recorded_hit True
  R1 step 30 changed to non-mine: forced ResearchAdvance -> chose PowerAction@None range_qic None qic_now 1 recorded_hit True
  R1 step 36 changed to non-mine: forced ResearchAdvance -> chose ResearchAdvance@None range_qic None qic_now 1 recorded_hit True
  R1 step 40 changed to non-mine: forced Upgrade -> chose ExploreSpaceship@None range_qic None qic_now 2 recorded_hit True
  R1 step 43 changed to non-mine: forced Upgrade -> chose SpaceshipCreditTerraform@-5,-3 range_qic None qic_now 1 recorded_hit True
  qic spent R1-R3: Tinkeroids(B) 6 · Geodens(A) 4 · Moweyds(B) 5 · Taklons(A) 1
221 pair-003/game-0-A13 s2 Moweyds arm B {'agree': 30, 'decisions': 30, 'recorded hits': 0}
  qic spent R1-R3: Tinkeroids(B) 6 · Geodens(A) 4 · Moweyds(B) 5 · Taklons(A) 1
221 pair-003/game-1-A02 s1 Geodens arm B {'agree': 38, 'decisions': 38, 'recorded hits': 0}
  qic spent R1-R3: Tinkeroids(A) 1 · Geodens(B) 5 · Moweyds(A) 5 · Taklons(B) 1
221 pair-003/game-1-A02 s3 Taklons arm B {'agree': 20, 'decisions': 20, 'recorded hits': 0}
  qic spent R1-R3: Tinkeroids(A) 1 · Geodens(B) 5 · Moweyds(A) 5 · Taklons(B) 1
221 pair-004/game-0-A01 s2 SpaceGiants arm B {'agree': 34, 'decisions': 34, 'recorded hits': 2, 'hits': 2, 'changed to mine': 2}
  R1 step 22 changed to mine: forced Upgrade -> chose SpaceGiantsBuildMine@-6,7 range_qic 1 qic_now 3 recorded_hit True
  R2 step 73 changed to mine: forced Upgrade -> chose SpaceGiantsBuildMine@-9,7 range_qic 1 qic_now 2 recorded_hit True
  qic spent R1-R3: Terrans(A) 6 · Darkanians(A) 5 · SpaceGiants(B) 4 · Xenos(B) 4
221 pair-004/game-0-A01 s3 Xenos arm B {'agree': 36, 'decisions': 36, 'recorded hits': 1, 'hits': 1, 'changed to non-mine': 1}
  R1 step 23 changed to non-mine: forced ResearchAdvance -> chose Upgrade@-5,4 range_qic None qic_now 2 recorded_hit True
  qic spent R1-R3: Terrans(A) 6 · Darkanians(A) 5 · SpaceGiants(B) 4 · Xenos(B) 4
221 pair-004/game-1-A23 s0 Terrans arm B {'agree': 32, 'decisions': 32, 'recorded hits': 6, 'hits': 6, 'changed to non-mine': 2, 'unchanged': 4}
  R1 step 19 changed to non-mine: forced ExploreSpaceship -> chose Upgrade@-3,5 range_qic None qic_now 2 recorded_hit True
  R1 step 26 unchanged: forced Upgrade -> chose Upgrade@-3,5 range_qic None qic_now 2 recorded_hit True
  R1 step 34 unchanged: forced ExploreSpaceship -> chose ExploreSpaceship@None range_qic None qic_now 2 recorded_hit True
  R1 step 40 changed to non-mine: forced TechTileSpecialAction -> chose GaiaFormation@-3,6 range_qic None qic_now 1 recorded_hit True
  R1 step 46 unchanged: forced TechTileSpecialAction -> chose TechTileSpecialAction@None range_qic None qic_now 1 recorded_hit True
  R2 step 88 unchanged: forced RebellionGainTechTile -> chose RebellionGainTechTile@None range_qic None qic_now 3 recorded_hit True
  qic spent R1-R3: Terrans(B) 4 · Darkanians(B) 2 · SpaceGiants(A) 2 · Xenos(A) 4
221 pair-004/game-1-A23 s1 Darkanians arm B {'agree': 41, 'decisions': 41, 'recorded hits': 0}
  qic spent R1-R3: Terrans(B) 4 · Darkanians(B) 2 · SpaceGiants(A) 2 · Xenos(A) 4
```

<sub>agentmaco · 커밋 a9f7143f · 2027-01-01T15:40:52+09:00 → 2027-01-01T15:53:29+09:00</sub>
