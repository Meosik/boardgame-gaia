# 166-fedroundkeep-search-picks — 완료

사용자(2026-12-05 「라운드 큐 내에 연방 큐가 들어가야하는거 아냐?」 → E584 구조 확인, ⏩ 코덱스 이상 없음; HANDOFF E585): 연방 큐 지키기를 라운드 큐로 합친 `fed_round_keep`(E584)을 켜고 165와 같은 장면 10곳 · 같은 두 팔(narrow = fed_queue_wide 꺼짐, wide = 켬, 교사 자유 선택, …_qicore, 비교 4, 60초, 5R 시작까지). 165와 다른 점은 fed_round_keep 켬 하나(병렬 워커 만들기 전에 켬). 팔마다 한 번 = 관찰, 채택 판정 아님. 먼저 볼 것: 팔마다 165와 같은 팔을 장면별로 대조(seat_moves: 좌석의 모든 수 · 결정 번호 · 그 수 앞뒤 라운드 큐 길이 · broken, 5R 시작까지) — 실제 수가 165와 갈린 장면 수 · 첫 갈림 결정과 라운드, 그 갈림이 첫 연방 선언 앞인지 뒤인지, 갈림 직전 라운드 큐가 깨졌는지(broken) · 재탐색했는지(queue_turns rescan), 첫 연방 선언 라운드 · 결정. 읽는 법(토론 1/1 코덱스 지적 수용): 같은 설정 반복이 없으므로 165와의 차이 원인(fed_round_keep인지 60초 예산 · 병렬 흔들림인지)은 미확정으로 적음; 165 안 narrow · wide 차이는 기능 차이가 섞여 잡음 기준으로 쓰지 않음. 「선언 앞에서 갈림」은 E584 테스트(선언까지 수 같음)와 어긋나는 쪽이라 표시만 함. 함께: 4R 시작까지 충전(charges_to_r4), 첫 연방 라운드 · 건물 · 광산 · 위성, 연방 수, 60초 초과 결정. 받은 자원은 근거로 안 씀(E580 토론). 예상 1–1.5시간, 제한 6시간.

종료 코드 0

```
finished 163 66 narrow 
finished 163 66 wide 
finished 163 67 narrow 
finished 163 67 wide 
finished 163 114 narrow 
finished 163 114 wide 
turns of the seat before its first federation: queue compared / won / (wide) compared queue differs from the narrow one / won and differs
161 82 R2 Bescods | narrow | turns 3 compared 1 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 100.1 | federations 2 (R2: 4 buildings, 4 mines, 3 satellites) | over 60 s 0
161 82 R2 Bescods | wide | turns 3 compared 1 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 98.1 | federations 2 (R2: 4 buildings, 4 mines, 3 satellites) | over 60 s 1
161 90 R2 BalTaks | narrow | turns 5 compared 1 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 1 | first won None | charges to R4 119.4 | federations 1 (R2: 4 buildings, 2 mines, 3 satellites) | over 60 s 0
161 90 R2 BalTaks | wide | turns 10 compared 4 won 0 | differs 3 won+differs 0 | round queue broken by a better federation queue 1 | first won None | charges to R4 108.3 | federations 1 (R3: 3 buildings, 0 mines, 1 satellites) | over 60 s 0
161 97 R2 Xenos | narrow | turns 3 compared 0 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 60.0 | federations 1 (R2: 4 buildings, 1 mines, 6 satellites) | over 60 s 0
161 97 R2 Xenos | wide | turns 3 compared 1 won 1 | differs 1 won+differs 1 | round queue broken by a better federation queue 0 | first won ['power@3', 'station@-10,8', 'declare'] | charges to R4 60.0 | federations 1 (R2: 4 buildings, 1 mines, 6 satellites) | over 60 s 0
162 70 R2 Nevlas | narrow | turns 2 compared 1 won 1 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won ['station@-7,0', 'declare'] | charges to R4 77.4 | federations 1 (R2: 5 buildings, 3 mines, 4 satellites) | over 60 s 0
162 70 R2 Nevlas | wide | turns 3 compared 1 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 72.1 | federations 1 (R2: 5 buildings, 3 mines, 4 satellites) | over 60 s 1
162 72 R2 BalTaks | narrow | turns 6 compared 2 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 1 | first won None | charges to R4 79.5 | federations 1 (R2: 4 buildings, 2 mines, 6 satellites) | over 60 s 0
162 72 R2 BalTaks | wide | turns 5 compared 1 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 78.9 | federations 1 (R2: 5 buildings, 4 mines, 6 satellites) | over 60 s 1
162 77 R2 Nevlas | narrow | turns 2 compared 0 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 89.7 | federations 1 (R2: 5 buildings, 3 mines, 4 satellites) | over 60 s 0
162 77 R2 Nevlas | wide | turns 1 compared 1 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 83.6 | federations 1 (R2: 5 buildings, 3 mines, 4 satellites) | over 60 s 0
162 116 R3 Xenos | narrow | turns 5 compared 2 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 48.3 | federations 1 (R3: 3 buildings, 0 mines, 4 satellites) | over 60 s 0
162 116 R3 Xenos | wide | turns 5 compared 2 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 48.3 | federations 1 (R3: 3 buildings, 0 mines, 4 satellites) | over 60 s 0
163 66 R2 Nevlas | narrow | turns 3 compared 1 won 1 | differs 0 won+differs 0 | round queue broken by a better federation queue 1 | first won ['station@-11,3', 'declare'] | charges to R4 95.8 | federations 1 (R2: 3 buildings, 0 mines, 2 satellites) | over 60 s 0
163 66 R2 Nevlas | wide | turns 11 compared 2 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 96.0 | federations 1 (R3: 3 buildings, 0 mines, 2 satellites) | over 60 s 0
163 67 R2 BalTaks | narrow | turns 6 compared 0 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 73.2 | federations 1 (R2: 4 buildings, 2 mines, 3 satellites) | over 60 s 0
163 67 R2 BalTaks | wide | turns 6 compared 1 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 73.2 | federations 1 (R2: 4 buildings, 2 mines, 3 satellites) | over 60 s 0
163 114 R3 Xenos | narrow | turns 4 compared 2 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 2 | first won None | charges to R4 20.3 | federations 1 (R3: 5 buildings, 3 mines, 5 satellites) | over 60 s 0
163 114 R3 Xenos | wide | turns 4 compared 2 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 1 | first won None | charges to R4 20.3 | federations 1 (R3: 5 buildings, 3 mines, 5 satellites) | over 60 s 0
narrow 10 scenes: turns 39 compared 10 won 2 scenes where it won 2 differs 0 won+differs 0 rescans 5
wide 10 scenes: turns 51 compared 16 won 1 scenes where it won 1 differs 12 won+differs 1 rescans 2
161 82 seat moves before its first federation, narrow vs wide: differ from turn 1: ['Upgrade PlanetaryInstitute -10,1', 'Build -5,-4', 'FormFederation'] vs ['Build -5,-4', 'Upgrade PlanetaryInstitute -10,1', 'FormFederation']
161 90 seat moves before its first federation, narrow vs wide: differ from turn 1: ['Build -5,-2', 'GaiaformerToQic', 'RebellionGainTechTile'] vs ['RebellionGainTechTile', 'AcademyQicAction', 'GaiaformerToQic']
161 97 seat moves before its first federation, narrow vs wide: same
162 70 seat moves before its first federation, narrow vs wide: differ from turn 2: ['FormFederation'] vs ['Upgrade ResearchLab -7,0', 'FormFederation']
162 72 seat moves before its first federation, narrow vs wide: differ from turn 2: ['GaiaformerToQic', 'Build 2,-4', 'RoundBoosterTerraformBuild 3,-6'] vs ['Build 2,-2', 'PowerToOre', 'Build 2,-4']
162 77 seat moves before its first federation, narrow vs wide: differ from turn 1: ['Upgrade ResearchLab -7,0', 'FormFederation'] vs ['FormFederation']
162 116 seat moves before its first federation, narrow vs wide: same
163 66 seat moves before its first federation, narrow vs wide: differ from turn 2: ['Upgrade TradingStation -11,3', 'FormFederation'] vs ['RebellionCreditsAndQic', 'QicToOre', 'Upgrade ResearchLab -12,4']
163 67 seat moves before its first federation, narrow vs wide: same
163 114 seat moves before its first federation, narrow vs wide: same
scenes where the seat played differently before its first federation: 6
```

지표

```json
{
 "errors": 0,
 "rows": [
  {
   "game": "161",
   "row": 82,
   "round": 2,
   "faction": "Bescods",
   "arm": "narrow",
   "why": [
    "wide"
   ],
   "queue": "none",
   "received": {
    "ore": 22,
    "credits": 11,
    "qic": 7,
    "knowledge": 9,
    "charged": 20
   },
   "received_in_power": 161,
   "spent": {
    "ore": 20,
    "credits": 19,
    "qic": 4,
    "knowledge": 8
   },
   "spent_in_power": 127,
   "charges_to_r4": 100.1,
   "charges_gained": 133.9,
   "left": {
    "ore": 9,
    "credits": 5,
    "qic": 2,
    "knowledge": 4,
    "power": {
     "bowl1": 0,
     "bowl2": 4,
     "bowl3": 3,
     "gaia_bowl": 0,
     "gaia_forming": 0,
     "brainstone": null
    }
   },
   "buildings": 10,
   "federations": 2,
   "first_federation": {
    "round": 2,
    "buildings": 4,
    "mines": 4,
    "satellites": 3,
    "decision": 94
   },
   "vp": 29,
   "end_round": 5,
   "decisions": 116,
   "over_60s": 0,
   "moves_of_the_round": [
    "Upgrade PlanetaryInstitute -10,1",
    "Build -5,-4",
    "FormFederation",
    "Pass"
   ],
   "queue_turns": [
    {
     "round": 2,
     "compared": true,
     "won": false,
     "rescan": null,
     "move": "Upgrade PlanetaryInstitute -10,1",
     "steps": null
    },
    {
     "round": 2,
     "compared": false,
     "won": false,
     "rescan": false,
     "move": "Build -5,-4",
     "steps": null
    },
    {
     "round": 2,
     "compared": false,
     "won": false,
     "rescan": false,
     "move": "FormFederation",
     "steps": null
    }
   ],
   "seat_moves": [
    {
     "round": 2,
     "decision": 82,
     "move": "Upgrade PlanetaryInstitute -10,1",
     "queue_before": 0,
     "queue_after": 2,
     "forced": false,
     "broken": false
    },
    {
     "round": 2,
     "decision": 88,
     "move": "Build -5,-4",
     "queue_before": 2,
     "queue_after": 1,
     "forced": false,
     "broken": false
    },
    {
     "round": 2,
     "decision": 94,
     "move": "FormFederation",
     "queue_before": 1,
     "queue_after": 0,
     "forced": false,
     "broken": false
    },
    {
     "round": 2,
     "decision": 99,
     "move": "Pass",
     "queue_before": 0,
     "queue_after": 0,
     "forced": false,
     "broken": false
    },
    {
     "round": 3,
     "decision": 106,
     "move": "Build -6,0",
     "queue_before": 0,
     "queue_after": 3,
     "forced": false,
     "broken": false
    },
    {
     "round": 3,
     "decision": 113,
     "move": "BescodsLowestResearchAdvance",
     "queue_before": 3,
     "queue_after": 2,
     "forced": false,
     "broken": false
    },
    {
     "round": 3,
     "decision": 119,
     "move": "EclipseResearchBoost",
     "queue_before": 2,
     "queue_after": 1,
     "forced": false,
     "broken": false
    },
    {
     "round": 3,
     "decision": 124,
     "move": "Build -7,-3",
     "queue_before": 1,
     "queue_after": 0,
     "forced": false,
     "broken": false
    },
    {
     "round": 3,
     "decision": 128,
 
```

<sub>agentmaco · 커밋 a8449242 · 2026-12-05T16:01:24+09:00 → 2026-12-05T17:00:38+09:00</sub>
