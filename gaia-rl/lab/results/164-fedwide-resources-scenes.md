# 164-fedwide-resources-scenes — 완료

사용자(2026-12-05 「수를 줄이는건 의미가 없지 않나? 자원을 더 받으면 모를까. lab에서 확인해」; HANDOFF E579): 첫 연방의 넓은 큐(fed_queue_wide)를 따르면 자원을 더 받는가. 161–163에서 넓은 큐가 좁은 큐와 처음 달라지는 장면 9곳 + 수 우선(MOVE 1000)과 자원만(MOVE 0)이 갈리는 장면 1곳. 장면마다 같은 교사(…_qicore, 비교 4, 60초)로 5R 시작까지 이어 둠: teacher = 교사 마음대로, moves · resources = 그 좌석이 넓은 큐를 먼저 두고 그 뒤 교사(두 큐가 같으면 한 번만). 게임별 엔진 사본 사용. 팔마다 한 번씩이라 관찰이고 채택 판정 아님. 먼저 볼 것: ① 그 좌석이 장면부터 5R 시작까지 받은 자원(수마다 순증가, 자기 환전 제외; 파워로 환산 광석 3 · 돈 1 · QIC 4 · 지식 4 · 충전 1) 큐 − teacher, 장면별과 평균, 더 받은 장면 수 ② 얻은 충전 환산(charges_gained; 1–3R 창이 아니라 장면부터 5R까지라 A/B 판정값과 다름). 함께: 큐가 끝까지 두어졌는지(done · broken), 첫 연방 라운드 · 건물 · 위성, 연방 수, 건물 수, 60초 초과 결정. 읽는 법: 받은 자원이 늘지 않으면 수나 건물을 아낀 것만으로는 이득으로 치지 않음. 예상 2–4시간, 제한 8시간.

종료 코드 0

```
finished 161 97 moves=resources 
finished 162 70 teacher 
finished 162 70 moves=resources 
finished 162 72 teacher 
finished 162 72 moves=resources 
finished 162 77 teacher 
finished 162 77 moves 
finished 162 116 teacher 
finished 162 77 resources 
finished 162 116 moves=resources 
finished 163 66 teacher 
finished 163 66 moves=resources 
finished 163 67 moves=resources 
finished 163 67 teacher 
finished 163 114 teacher 
finished 163 114 moves=resources 
game row round faction | arm | queue | received (power) ore credits qic knowledge charged | charges | buildings | federations (first) | over 60 s
161 82 R2 Bescods | teacher | none | 161 22 11 7 9 20 | 133.9 | 10 | 2 (R2: 4 buildings, 4 mines, 3 satellites) | 0
161 82 R2 Bescods | moves=resources | done | 156 22 26 2 9 20 | 108.0 | 10 | 1 (R2: 5 buildings, 3 mines, 5 satellites) | 0
161 90 R2 BalTaks | teacher | none | 205 15 34 9 18 18 | 157.0 | 6 | 1 (R2: 4 buildings, 2 mines, 3 satellites) | 0
161 90 R2 BalTaks | moves=resources | done | 186 17 34 6 15 17 | 127.3 | 7 | 1 (R2: 4 buildings, 2 mines, 3 satellites) | 0
161 97 R2 Xenos | teacher | none | 170 20 34 1 11 28 | 84.5 | 11 | 1 (R2: 4 buildings, 1 mines, 6 satellites) | 0
161 97 R2 Xenos | moves=resources | done | 170 20 34 1 11 28 | 84.5 | 11 | 1 (R2: 4 buildings, 1 mines, 6 satellites) | 0
162 70 R2 Nevlas | teacher | none | 142 17 17 2 11 22 | 84.2 | 8 | 1 (R2: 5 buildings, 3 mines, 4 satellites) | 0
162 70 R2 Nevlas | moves=resources | done | 172 16 36 2 15 20 | 126.7 | 8 | 1 (R2: 4 buildings, 1 mines, 3 satellites) | 0
162 72 R2 BalTaks | teacher | none | 175 19 30 3 13 24 | 85.5 | 9 | 1 (R2: 4 buildings, 2 mines, 6 satellites) | 0
162 72 R2 BalTaks | moves=resources | done | 157 14 32 3 13 19 | 69.0 | 9 | 1 (R2: 3 buildings, 0 mines, 6 satellites) | 0
162 77 R2 Nevlas | teacher | none | 148 17 27 2 13 10 | 106.2 | 8 | 1 (R2: 5 buildings, 3 mines, 4 satellites) | 0
162 77 R2 Nevlas | moves | done | 129 13 30 2 9 16 | 50.7 | 7 | 1 (R2: 4 buildings, 1 mines, 4 satellites) | 0
162 77 R2 Nevlas | resources | done | 139 15 26 2 10 20 | 90.4 | 7 | 1 (R2: 4 buildings, 1 mines, 3 satellites) | 0
162 116 R3 Xenos | teacher | none | 129 16 12 0 12 21 | 59.9 | 8 | 1 (R3: 3 buildings, 0 mines, 4 satellites) | 0
162 116 R3 Xenos | moves=resources | done | 166 21 13 2 15 22 | 119.9 | 11 | 1 (R3: 3 buildings, 0 mines, 3 satellites) | 0
163 66 R2 Nevlas | teacher | none | 213 18 24 4 20 39 | 155.2 | 6 | 1 (R2: 3 buildings, 0 mines, 2 satellites) | 0
163 66 R2 Nevlas | moves=resources | done | 197 19 30 4 15 34 | 127.8 | 6 | 1 (R2: 3 buildings, 0 mines, 2 satellites) | 1
163 67 R2 BalTaks | teacher | none | 196 16 30 6 20 14 | 102.8 | 7 | 1 (R2: 4 buildings, 2 mines, 3 satellites) | 0
163 67 R2 BalTaks | moves=resources | broken before station@-7,0 | 190 13 32 6 18 23 | 81.6 | 6 | 1 (R3: 3 buildings, 0 mines, 1 satellites) | 0
163 114 R3 Xenos | teacher | none | 90 14 14 0 7 6 | 26.8 | 10 | 1 (R3: 5 buildings, 3 mines, 5 satellites) | 0
163 114 R3 Xenos | moves=resources | done | 102 13 28 0 7 7 | 41.8 | 11 | 1 (R3: 4 buildings, 1 mines, 4 satellites) | 0
moves - teacher, 10 scenes: received_in_power -0.4 charges_gained -5.9 buildings +0.3 federations -0.1 vp -2.2 | more resources in 3
resources - teacher, 10 scenes: received_in_power +0.6 charges_gained -1.9 buildings +0.3 federations -0.1 vp -2.7 | more resources in 3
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
   "arm": "teacher",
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
   ]
  },
  {
   "game": "161",
   "row": 82,
   "round": 2,
   "faction": "Bescods",
   "arm": "moves=resources",
   "why": [
    "wide"
   ],
   "queue": "done",
   "received": {
    "ore": 22,
    "credits": 26,
    "qic": 2,
    "knowledge": 9,
    "charged": 20
   },
   "received_in_power": 156,
   "charges_gained": 108.0,
   "left": {
    "ore": 12,
    "credits": 18,
    "qic": 1,
    "knowledge": 4,
    "power": {
     "bowl1": 0,
     "bowl2": 3,
     "bowl3": 3,
     "gaia_bowl": 0,
     "gaia_forming": 0,
     "brainstone": null
    }
   },
   "buildings": 10,
   "federations": 1,
   "first_federation": {
    "round": 2,
    "buildings": 5,
    "mines": 3,
    "satellites": 5
   },
   "vp": 20,
   "end_round": 5,
   "decisions": 120,
   "over_60s": 0,
   "moves_of_the_round": [
    "Build -6,0",
    "QicToOre",
    "Upgrade TradingStation -6,0",
    "FormFederation",
    "Pass"
   ]
  },
  {
   "game": "161",
   "row": 90,
   "round": 2,
   "faction": "BalTaks",
   "arm": "teacher",
   "why": [
    "wide"
   ],
   "queue": "none",
   "received": {
    "ore": 15,
    "credits": 34,
    "qic": 9,
    "knowledge": 18,
    "charged": 18
   },
   "received_in_power": 205,
   "charges_gained": 157.0,
   "left": {
    "ore": 7,
    "credits": 28,
    "qic": 4,
    "knowledge": 6,
    "power": {
     "bowl1": 0,
     "bowl2": 7,
     "bowl3": 1,
     "gaia_bowl": 0,
     "gaia_forming": 0,
     "brainstone": null
    }
   },
   "buildings": 6,
   "federations": 1,
   "first_federation": {
    "round": 2,
    "buildings": 4,
    "mines": 2,
    "satellites": 3
   },
   "vp": 23,
   "end_round": 5,
   "decisions": 109,
   "over_60s": 0,
   "moves_of_the_round": [
    "Build -5,-2",
    "GaiaformerToQic",
    "RebellionGainTechTile",
    "RebellionFreeTradingStation -6,1",
    "FormFederation",
    "AcademyQicAction",
    "Pass"
   ]
  },
  {
   "game": "161",
   "row": 90,
   "round": 2,
   "faction": "BalTaks",
   "arm": "moves=resources",
   "why": [
    "wide"
   ],
   "queue": "done",
   "received": {
    "ore": 17,
    "credits": 34,
    "qic": 6,
    "knowle
```

<sub>agentmaco · 커밋 94ef6f6e · 2026-12-05T04:49:11+09:00 → 2026-12-05T05:46:35+09:00</sub>
