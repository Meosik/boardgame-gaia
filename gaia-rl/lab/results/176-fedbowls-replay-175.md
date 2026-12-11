# 176-fedbowls-replay-175 — 완료

E621 (ㄱ)(토론 1/1 뒤 코덱스 이상 없음 → 진행, 사용자 2026-11-13 규칙): 175-current-vs-kindslots-4r 24판을 lab 엔진(gaia-rl/python)으로 재생 — 작업 트리 엔진은 `candidate index 7 is out of bounds`로 재생 실패. 각 FormFederation 직후 그 좌석의 파워 그릇(bowl1+2+3, 브레인스톤 포함)과 연방 토큰 목록을 기록, 팔별 1–3R 결성 수 · 결성 직후 그릇 토큰 <2 건수(사용자 규칙 ≥2) · 결성 직후 연방 토큰 수 분포. 게임 없음, 판정 없음(관찰). 재생 검증(토론 1/1): 매 걸음 재생 후보의 행동을 기록의 chosen.action과 대조하고, 한 번이라도 어긋난 판은 그 판의 연방을 모두 집계에서 빼고 errors에 걸음 · 두 행동을 남김(작업 트리 엔진 시험에서는 24판 중 14판이 어긋나 걸러짐 — 그래서 lab 엔진). 읽는 법: 검증 통과 판 수 먼저(24 아니면 통과 판만으로, 그 수를 함께 보고), 통과 판들의 결성 수가 175 결정 기록의 같은 판 수와 같은지 확인; 그다음 그릇 <2 비율 A 대 B. 봇 턴에서 이미 한 것(이 작업 밖): compared 중복은 8건(A 7 · B 1, 같은 ordered 계획이 한 결정에서 두 번 — 175 검토의 「1건」은 B만 센 것), 상한 도달 결정의 종류별 완료 발표 간격 함선 11.0초 · root 12.6초 · bgg-opening 21.0초(B)는 비교별 실행 시간이 아니고 중단된 비교가 빠져 함선 가설을 판단 못 함 → 상한 원인 미확인(`lab/scratch_175_kindtime.py`). 예상 10–20분, 제한 1시간.

종료 코드 0

```
engine /home/sohegi/projects/gaia-lab/gaia-rl/python/gaia_rl/__init__.py
{"games_replayed": 24, "errors": 0, "summary": {"A": {"formed_r1_3": 36, "bowl_tokens_after": [5, 4, 7, 3, 7, 4, 4, 6, 4, 5, 6, 4, 3, 5, 3, 3, 5, 4, 7, 3, 7, 6, 5, 6, 7, 12, 4, 6, 4, 3, 5, 5, 5, 3, 6, 7], "under2": 0, "n_tokens_after": {"1": 36}}, "B": {"formed_r1_3": 37, "bowl_tokens_after": [3, 7, 3, 9, 4, 6, 5, 9, 6, 6, 4, 5, 4, 4, 4, 3, 3, 3, 4, 6, 5, 7, 8, 4, 5, 9, 4, 4, 4, 5, 4, 5, 5, 3, 7, 3, 4], "under2": 0, "n_tokens_after": {"1": 36, "2": 1}}}}
```

지표

```json
{
 "games_replayed": 24,
 "errors": [],
 "summary": {
  "A": {
   "formed_r1_3": 36,
   "bowl_tokens_after": [
    5,
    4,
    7,
    3,
    7,
    4,
    4,
    6,
    4,
    5,
    6,
    4,
    3,
    5,
    3,
    3,
    5,
    4,
    7,
    3,
    7,
    6,
    5,
    6,
    7,
    12,
    4,
    6,
    4,
    3,
    5,
    5,
    5,
    3,
    6,
    7
   ],
   "under2": 0,
   "n_tokens_after": {
    "1": 36
   }
  },
  "B": {
   "formed_r1_3": 37,
   "bowl_tokens_after": [
    3,
    7,
    3,
    9,
    4,
    6,
    5,
    9,
    6,
    6,
    4,
    5,
    4,
    4,
    4,
    3,
    3,
    3,
    4,
    6,
    5,
    7,
    8,
    4,
    5,
    9,
    4,
    4,
    4,
    5,
    4,
    5,
    5,
    3,
    7,
    3,
    4
   ],
   "under2": 0,
   "n_tokens_after": {
    "1": 36,
    "2": 1
   }
  }
 },
 "federations": [
  {
   "game": "pair-000/game-0-A02",
   "step": 120,
   "round": 3,
   "seat": 1,
   "faction": "Firaks",
   "arm": "B",
   "power": {
    "bowl1": 0,
    "bowl2": 2,
    "bowl3": 1,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "fed_tokens": [
    8
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-1-A13",
   "step": 100,
   "round": 3,
   "seat": 0,
   "faction": "Ivits",
   "arm": "B",
   "power": {
    "bowl1": 4,
    "bowl2": 0,
    "bowl3": 3,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "fed_tokens": [
    11
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-1-A13",
   "step": 128,
   "round": 3,
   "seat": 2,
   "faction": "Nevlas",
   "arm": "B",
   "power": {
    "bowl1": 2,
    "bowl2": 1,
    "bowl3": 0,
    "gaia_bowl": 0,
    "gaia_forming": 2,
    "brainstone": null
   },
   "fed_tokens": [
    3
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-1-A13",
   "step": 130,
   "round": 3,
   "seat": 1,
   "faction": "Firaks",
   "arm": "A",
   "power": {
    "bowl1": 3,
    "bowl2": 2,
    "bowl3": 0,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "fed_tokens": [
    12
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-1-A13",
   "step": 140,
   "round": 3,
   "seat": 3,
   "faction": "Lantids",
   "arm": "A",
   "power": {
    "bowl1": 2,
    "bowl2": 1,
    "bowl3": 1,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "fed_tokens": [
    3
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-001/game-0-A23",
   "step": 118,
   "round": 3,
   "seat": 3,
   "faction": "Ivits",
   "arm": "A",
   "power": {
    "bowl1": 0,
    "bowl2": 4,
    "bowl3": 3,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "fed_tokens": [
    10
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-001/game-0-A23",
   "step": 145,
   "round": 3,
   "seat": 1,
   "faction": "Firaks",
   "arm": "B",
   "power": {
    "bowl1": 0,
    "bowl2": 7,
    "bowl3": 2,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "fed_tokens": [
    13
   ],
   "n_token
```

<sub>agentmaco · 커밋 c2a968ae · 2026-12-12T03:40:35+09:00 → 2026-12-12T03:40:41+09:00</sub>
