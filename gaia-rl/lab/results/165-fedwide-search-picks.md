# 165-fedwide-search-picks — 완료

사용자(2026-12-05 「넓은 큐를 왜 끄자고 하지? 판단할때 도움되라고 하는건데?」 → 「그렇게 해. 다음에 내가 지시할때까지 실험 돌려도 돼.」; HANDOFF E580 정정 · E582): 넓은 큐를 켜면 탐색이 그 큐를 고르는가. 164와 같은 장면 10곳(161–163, 2–3R)에서 5R 시작까지, 같은 교사(…_qicore, 비교 4, 60초), 두 팔 모두 교사가 자유롭게 고름: narrow = fed_queue_wide 꺼짐, wide = 켬(네 좌석 모두). 게임별 엔진 사본. 팔마다 한 번 = 관찰, 채택 판정 아님. 먼저 볼 것(wide 팔): 장면 좌석의 첫 연방 전 차례마다 큐가 비교에 들었는지 · 이겼는지 · 좁은 큐와 달랐는지, 합계와 이긴 장면 수, 「달랐는데 이김」 횟수. 또 좌석의 실제 수(첫 연방 전 차례마다)와, 넓은 큐가 보여서 지키던 라운드 큐가 깨진 횟수(재탐색, E538). 읽는 법(토론 1/1 코덱스 지적 수용): 「달랐는데 이김」 0은 「넓은 큐의 직접 승리 미관찰」일 뿐(재탐색으로 다른 후보가 이겨도 수가 바뀔 수 있음) → 실제 수가 narrow와 갈린 장면 수와 재탐색 횟수를 같이 읽음; 갈린 장면은 그 수를 다음 판단 재료로 봄. 스위치는 병렬 워커를 만들기 전에 켬. narrow 팔은 같은 집계(좁은 큐가 이긴 횟수)와 비교용. 함께: 4R 시작까지 충전(charges_to_r4), 첫 연방 라운드 · 건물 · 광산 · 위성, 연방 수, 60초 초과 결정. 받은 자원은 수마다 순증가의 합이라 이 실험의 근거로 쓰지 않음(E580 토론). 예상 1–1.5시간, 제한 6시간.

종료 코드 0

```
finished 163 66 wide 
finished 163 66 narrow 
finished 163 67 narrow 
finished 163 67 wide 
finished 163 114 narrow 
finished 163 114 wide 
turns of the seat before its first federation: queue compared / won / (wide) compared queue differs from the narrow one / won and differs
161 82 R2 Bescods | narrow | turns 3 compared 1 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 100.1 | federations 2 (R2: 4 buildings, 4 mines, 3 satellites) | over 60 s 0
161 82 R2 Bescods | wide | turns 3 compared 1 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 98.1 | federations 2 (R2: 4 buildings, 4 mines, 3 satellites) | over 60 s 1
161 90 R2 BalTaks | narrow | turns 5 compared 1 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 1 | first won None | charges to R4 119.4 | federations 1 (R2: 4 buildings, 2 mines, 3 satellites) | over 60 s 0
161 90 R2 BalTaks | wide | turns 8 compared 4 won 0 | differs 3 won+differs 0 | round queue broken by a better federation queue 1 | first won None | charges to R4 84.8 | federations 1 (R3: 3 buildings, 0 mines, 1 satellites) | over 60 s 0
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
163 66 R2 Nevlas | wide | turns 11 compared 2 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 93.9 | federations 1 (R3: 3 buildings, 0 mines, 2 satellites) | over 60 s 0
163 67 R2 BalTaks | narrow | turns 6 compared 0 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 73.2 | federations 1 (R2: 4 buildings, 2 mines, 3 satellites) | over 60 s 0
163 67 R2 BalTaks | wide | turns 6 compared 1 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 0 | first won None | charges to R4 73.2 | federations 1 (R2: 4 buildings, 2 mines, 3 satellites) | over 60 s 0
163 114 R3 Xenos | narrow | turns 4 compared 2 won 0 | differs 0 won+differs 0 | round queue broken by a better federation queue 2 | first won None | charges to R4 20.3 | federations 1 (R3: 5 buildings, 3 mines, 5 satellites) | over 60 s 0
163 114 R3 Xenos | wide | turns 4 compared 2 won 0 | differs 1 won+differs 0 | round queue broken by a better federation queue 1 | first won None | charges to R4 20.3 | federations 1 (R3: 5 buildings, 3 mines, 5 satellites) | over 60 s 0
narrow 10 scenes: turns 39 compared 10 won 2 scenes where it won 2 differs 0 won+differs 0 rescans 5
wide 10 scenes: turns 49 compared 16 won 1 scenes where it won 1 differs 12 won+differs 1 rescans 2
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
    "satellites": 3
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
   ]
  },
  {
   "game": "161",
   "row": 82,
   "round": 2,
   "faction": "Bescods",
   "arm": "wide",
   "why": [
    "wide"
   ],
   "queue": "none",
   "received": {
    "ore": 24,
    "credits": 11,
    "qic": 6,
    "knowledge": 7,
    "charged": 25
   },
   "received_in_power": 160,
   "spent": {
    "ore": 20,
    "credits": 19,
    "qic": 6,
    "knowledge": 4
   },
   "spent_in_power": 119,
   "charges_to_r4": 98.1,
   "charges_gained": 120.2,
   "left": {
    "ore": 8,
    "credits": 5,
    "qic": 1,
    "knowledge": 6,
    "power": {
     "bowl1": 0,
     "bowl2": 5,
     "bowl3": 2,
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
    "satellites": 3
   },
   "vp": 24,
   "end_round": 5,
   "decisions": 122,
   "over_60s": 1,
   "moves_of_the_round": [
    "Build -5,-4",
    "Upgrade PlanetaryInstitute -10,1",
    "FormFederation",
    "Pass"
   ],
   "queue_turns": [
    {
     "round": 2,
     "compared": true,
     "won": false,
     "rescan": null,
     "move": "Build -5,-4",
     "steps": null,
     "differs": true
    },
    {
     "round": 2,
     "compared": false,
     "won": false,
     "rescan": false,
     "move": "Upgrade PlanetaryInstitute -10,1",
     "steps": null
    },
    {
     "round": 2,
     "compared": false,
     "won": false,
     "rescan": false,
     "move": "FormFederation",
 
```

<sub>agentmaco · 커밋 7b0e05af · 2026-12-05T14:58:06+09:00 → 2026-12-05T15:56:17+09:00</sub>
