# 211-gate-ordinal-chances — 완료

211(E895 (ㄱ), 토론 1/1 · 2/2 뒤 사용자 「진행」): PPO 관문 선별 다섯 판(206–210) 묶음 — 새 판 없음, 기존 결정 기록 재생만, 판정 없음. federation_chances.py --by-ordinal(948e462): 좌석마다 첫째 · 둘째 · 셋째 연방을 formed / legal_not_taken(합법 후보 있었는데 안 고름) / no_candidate(그 순번에 도달했는데 엔진 후보 0) / unreached(앞 순번 못 함)로 나눔. 재생은 원래 판과 같은 env(GAIA_FEDERATION_SATELLITE_CAP=4,5 · GAIA_FEDERATION_ONE_ROUTE=1 · RESOURCE_BALANCE)로 — 봇 작업 트리에서는 그 env 없이 재생해 IndexError였음. 건강: 종료 코드 0(재생 실패는 IndexError로 멈춤), formed 수가 206–210 결과표(아이비츠 3 · 파이락 2 · 란티다 2 · 네블라 1 / 매드 안드로이드 2 · 아이타 1 · 발타크 0 · 글린 0 / 하드쉬 할라 2 · 제노스 2 · 엠바스 1 · 테란 1 / 팅커로이드 2 · 타클론 2 · 지오덴 2 · 모웨이드 1 / 제노스 3 · 다카니안 2 · 스페이스 자이언트 2 · 테란 1)와 같아야 함, 다르면 집계 무효. 결과 뒤 봇 턴: no_candidate는 결정 시점 룰북 결성 조건 경로를 입증한 경우만 후보 생성 누락, 아니면 준비 부족 또는 미판정(토론 2/2). 예상 ≈5–10분(재생 5판).

종료 코드 0

```
lab-206-gate-quartet-a-one-game/pair-000/game-0-A02 seat 0 Ivits: #1 formed R2 (first legal R2, legal 1/12), #2 formed R5 (first legal R5, legal 3/26), #3 formed R6 (first legal R6, legal 1/8)
lab-206-gate-quartet-a-one-game/pair-000/game-0-A02 seat 1 Firaks: #1 formed R3 (first legal R3, legal 1/18), #2 formed R6 (first legal R6, legal 1/35), #3 no_candidate (0/4, R6)
lab-206-gate-quartet-a-one-game/pair-000/game-0-A02 seat 2 Nevlas: #1 formed R6 (first legal R6, legal 7/45), #2 no_candidate (0/1, R6), #3 unreached
lab-206-gate-quartet-a-one-game/pair-000/game-0-A02 seat 3 Lantids: #1 formed R4 (first legal R4, legal 6/21), #2 formed R6 (first legal R6, legal 4/15), #3 no_candidate (0/4, R6)
lab-207-gate-quartet-b-one-game/pair-000/game-0-A02 seat 0 Bescods: #1 formed R2 (first legal R2, legal 1/17), #2 formed R5 (first legal R5, legal 5/19), #3 no_candidate (0/12, R5-R6)
lab-207-gate-quartet-b-one-game/pair-000/game-0-A02 seat 1 BalTaks: #1 no_candidate (0/46, R1-R6), #2 unreached, #3 unreached
lab-207-gate-quartet-b-one-game/pair-000/game-0-A02 seat 2 Itars: #1 formed R3 (first legal R3, legal 1/22), #2 no_candidate (0/23, R3-R6), #3 unreached
lab-207-gate-quartet-b-one-game/pair-000/game-0-A02 seat 3 Gleens: #1 legal_not_taken (first legal R3, legal 13/31), #2 unreached, #3 unreached
lab-208-gate-quartet-c-one-game/pair-000/game-0-A02 seat 0 HadschHallas: #1 formed R1 (first legal R1, legal 1/13), #2 formed R6 (first legal R6, legal 2/44), #3 no_candidate (0/5, R6)
lab-208-gate-quartet-c-one-game/pair-000/game-0-A02 seat 1 Xenos: #1 formed R4 (first legal R4, legal 1/34), #2 formed R6 (first legal R6, legal 1/24), #3 no_candidate (0/9, R6)
lab-208-gate-quartet-c-one-game/pair-000/game-0-A02 seat 2 Ambas: #1 formed R4 (first legal R4, legal 1/18), #2 no_candidate (0/12, R4-R6), #3 unreached
lab-208-gate-quartet-c-one-game/pair-000/game-0-A02 seat 3 Terrans: #1 formed R6 (first legal R6, legal 1/45), #2 no_candidate (0/12, R6), #3 unreached
lab-209-gate-quartet-d-one-game/pair-000/game-0-A02 seat 0 Tinkeroids: #1 formed R2 (first legal R2, legal 1/13), #2 formed R6 (first legal R6, legal 1/25), #3 no_candidate (0/8, R6)
lab-209-gate-quartet-d-one-game/pair-000/game-0-A02 seat 1 Geodens: #1 formed R3 (first legal R3, legal 1/20), #2 formed R6 (first legal R6, legal 3/27), #3 no_candidate (0/10, R6)
lab-209-gate-quartet-d-one-game/pair-000/game-0-A02 seat 2 Moweyds: #1 formed R3 (first legal R3, legal 1/16), #2 no_candidate (0/23, R3-R6), #3 unreached
lab-209-gate-quartet-d-one-game/pair-000/game-0-A02 seat 3 Taklons: #1 formed R5 (first legal R5, legal 1/28), #2 formed R6 (first legal R6, legal 1/20), #3 no_candidate (0/6, R6)
lab-210-gate-quartet-e-one-game/pair-000/game-0-A02 seat 0 Terrans: #1 formed R5 (first legal R5, legal 1/35), #2 no_candidate (0/20, R5-R6), #3 unreached
lab-210-gate-quartet-e-one-game/pair-000/game-0-A02 seat 1 Darkanians: #1 formed R3 (first legal R3, legal 1/18), #2 formed R6 (first legal R6, legal 3/44), #3 no_candidate (0/1, R6)
lab-210-gate-quartet-e-one-game/pair-000/game-0-A02 seat 2 SpaceGiants: #1 formed R3 (first legal R3, legal 9/20), #2 formed R6 (first legal R6, legal 3/20), #3 no_candidate (0/15, R6)
lab-210-gate-quartet-e-one-game/pair-000/game-0-A02 seat 3 Xenos: #1 formed R3 (first legal R3, legal 1/18), #2 formed R6 (first legal R6, legal 5/24), #3 formed R6 (first legal R6, legal 1/2)

by federation ordinal, per faction (formed / legal_not_taken / no_candidate / unreached)
Ambas         #1 1/0/0/0   #2 0/0/1/0   #3 0/0/0/1
BalTaks       #1 0/0/1/0   #2 0/0/0/1   #3 0/0/0/1
Bescods       #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Darkanians    #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Firaks        #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Geodens       #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Gleens        #1 0/1/0/0   #2 0/0/0/1   #3 0/0/0/1
HadschHallas  #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Itars         #1 1/0/0/0   #2 0/0/1/0   #3 0/0/0/1
Ivits         #1 1/0/0/0   #2 1/0/0/0   #3 1/0/0/0
Lantids       #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Moweyds       #1 1/0/0/0   #2 0/0/1/0   #3 0/0/0/1
Nevlas        #1 1/0/0/0   #2 0/0/1/0   #3 0/0/0/1
SpaceGiants   #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Taklons       #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Terrans       #1 2/0/0/0   #2 0/0/2/0   #3 0/0/0/2
Tinkeroids    #1 1/0/0/0   #2 1/0/0/0   #3 0/0/1/0
Xenos         #1 2/0/0/0   #2 2/0/0/0   #3 1/0/1/0
```

<sub>agentmaco · 커밋 33a0a34f · 2026-12-31T14:49:13+09:00 → 2026-12-31T14:49:15+09:00</sub>
