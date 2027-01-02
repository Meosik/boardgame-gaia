# 228b-fedup-violations-gate-replays — 완료

228b(E928 (ㄱ) ⏩, 코덱스 이상 없음 + 메모 1 반영): 고치기 전(E926 전) 관문 판 206(quartet-a) · 207(quartet-b) · 209(quartet-d) · 210(quartet-e)에 tools/fedup_violations.py 재생만 — 208 밖에도 연방 안 업그레이드 누수(non_lab · over_cap · outside)가 있었는지. 새 판 없음, 228과 같은 엔진 환경 변수. 코덱스 메모 1: 도구는 여러 경로 중 일부 누락을 경고하지 않고 재생 중단 때도 부분 집계를 내므로 판마다 따로 실행하고, 각 판 앞에 '== <판> games=<game 폴더 수>'를 찍음. 판정(사전 등록): 건강 = 네 판 모두 games=1 · 'replay diverged' 줄 없음 · 'EXIT' 줄 없음; 하나라도 어기면 그 판 집계 무효(0건이어도 닫지 않음, 원인 확인 · 재실행). 유효한 네 판 TOTAL 모두 0 → 「208 밖 fed_up 누수 없음」, fed_up 갈래 닫고 관문 본줄기(전력 부족)로; 어느 판이든 > 0 → 그 결정을 explain해 QIC 후속 경로(E926이 이미 막음)인지 다른 경로인지 가리고, 다른 경로면 그 시드만 고친 뒤 관찰 한 판. 예상 ≈10분(빌드 + 재생 4회), 제한 1시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-228b-fedup-violations-gate-replays-engine/gaia_rl/__init__.py aa1fb466a8b896c4e9589232fe59b9f425dcb3dd834561537c602ef03749025c
== lab-206-gate-quartet-a-one-game games=1
pair-000/game-0-A02 step 70 R2 s0 Ivits lab_ok {"type":"Upgrade","coord":"1,-2","to":"ResearchLab","tech_tile_choice":{"kind":"Standard","tile":12,
pair-000/game-0-A02 step 100 R3 s1 Firaks lab_ok {"type":"TwilightFreeResearchLab","coord":"-2,-1","tech_tile_choice":{"kind":"Advanced","track":"Eco
faction        fed_up  non_lab  lab_ok  over_cap  outside
Firaks              1        0       1         0        0
Ivits               1        0       1         0        0
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== lab-207-gate-quartet-b-one-game games=1
pair-000/game-0-A02 step 171 R5 s0 Bescods lab_ok {"type":"Upgrade","coord":"2,0","to":"ResearchLab","tech_tile_choice":{"kind":"Standard","tile":8,"a
faction        fed_up  non_lab  lab_ok  over_cap  outside
Bescods             1        0       1         0        0
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== lab-209-gate-quartet-d-one-game games=1
pair-000/game-0-A02 step 145 R4 s2 Moweyds lab_ok {"type":"Upgrade","coord":"-9,4","to":"ResearchLab","tech_tile_choice":{"kind":"Standard","tile":3,"
pair-000/game-0-A02 step 234 R6 s0 Tinkeroids lab_ok {"type":"Upgrade","coord":"3,-5","to":"ResearchLab","tech_tile_choice":{"kind":"Standard","tile":4,"
pair-000/game-0-A02 step 268 R6 s3 Taklons lab_ok {"type":"Upgrade","coord":"2,-1","to":"ResearchLab","tech_tile_choice":{"kind":"Standard","tile":9,"
faction        fed_up  non_lab  lab_ok  over_cap  outside
Moweyds             1        0       1         0        0
Taklons             1        0       1         0        0
Tinkeroids          1        0       1         0        0
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== lab-210-gate-quartet-e-one-game games=1
pair-000/game-0-A02 step 120 R3 s1 Darkanians lab_ok {"type":"Upgrade","coord":"-2,2","to":"ResearchLab","tech_tile_choice":{"kind":"Advanced","track":"N
faction        fed_up  non_lab  lab_ok  over_cap  outside
Darkanians          1        0       1         0        0
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== summary (228b)
== lab-206-gate-quartet-a-one-game games=1
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== lab-207-gate-quartet-b-one-game games=1
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== lab-209-gate-quartet-d-one-game games=1
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== lab-210-gate-quartet-e-one-game games=1
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
```

<sub>agentmaco · 커밋 61fa3afc · 2027-01-02T16:10:44+09:00 → 2027-01-02T16:10:47+09:00</sub>
