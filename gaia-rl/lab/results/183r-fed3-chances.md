# 183r-fed3-chances — 완료

E683 (ㄱ)(토론 1/1 수정 뒤 코덱스 이상 없음 → 진행, 사용자 2026-11-13 규칙): 183-allrules-fed3-observe 12판을 183이 쓴 엔진 사본(runs/lab-183-allrules-fed3-observe-engine, 없으면 lab gaia-rl/python)으로 재생 — 작업 트리 엔진은 12판 중 1판만 재생. 게임 없음, 판정 없음(관찰). 재생 검증: 매 걸음 재생 후보 행동 = 기록 chosen.action, 어긋난 판은 기록 전부 빼고 errors에. 기록: ① 좌석별 누적 연방 수, **연방 2개 보유 중** 행동 결정마다 합법 FormFederation 후보 수 · 최소 위성 · 대신 둔 수 · 라운드 ② 결성 직후 그릇 토큰(1+2+3구역 + 타클론 브레인스톤) · 연방 토큰, R1–6, 몇 번째 연방인지 ③ 게임 끝 좌석별 연방 토큰(뒤집힘 · 미사용) · 그릇. 읽는 법(사전 등록): 재생 통과 판 수 먼저(12 아니면 통과 판만, 그 수와 함께), 통과 판 연방 합이 183 결정 기록과 같은지(전체 90); 그다음(토론 1/1, E685: 나중에 3연방을 만든 좌석의 일시 연기를 섞지 않음, 스크립트 5ee6400) **끝까지 2연방에 머문 좌석(at_two_stayed)** 중 합법 결성이 한 번이라도 있던 좌석 비율과 그 좌석들의 마지막 합법 기회(stayed_last_chance)에서 둔 수 — 대부분 없으면 「기회 없음」(연방 만들 재료 · 자리 문제, 다음은 2번째 연방 뒤 건물 · 파워 흐름), 있었는데 다른 수를 뒀으면 「기회 안 잡음」(그 결정들의 대신 둔 수 · 라운드로 다음 사이클); 2번째 연방이 R6에야 생긴 좌석은 따로 표시. 그릇 <2 건수는 사용자 규칙(≥2) 확인용. 스크립트 `lab/scratch_183r_fed3.py`(d6ac67f). 예상 5–15분, 제한 1시간.

종료 코드 0

```
engine /home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-183-allrules-fed3-observe-engine/gaia_rl/__init__.py
{"games_replayed": 12, "errors": 0, "federations_formed_per_seat": {"1": 10, "2": 34, "3": 4}, "total_federations": 90, "at_two_stayed": {"seats_ever_two": 34, "seats_with_legal_fed": 0, "decisions_with_legal_fed": 0, "played_fed": 0, "played_instead": {}, "legal_by_round": {}}, "at_two_reached3": {"seats_ever_two": 4, "seats_with_legal_fed": 4, "decisions_with_legal_fed": 5, "played_fed": 4, "played_instead": {"Upgrade": 1}, "legal_by_round": {"5": 1, "6": 4}}, "stayed_last_chance": [], "fed_events_bowls_lt2": 12, "fed_events_bowls_lt2_by_fed_index": {"1": {"formed": 48, "bowls_lt2": 0}, "2": {"formed": 38, "bowls_lt2": 10}, "3": {"formed": 4, "bowls_lt2": 2}}, "end_n_tokens": {"0": 9, "1": 32, "2": 6, "3": 1}}
```

지표

```json
{
 "summary": {
  "games_replayed": 12,
  "errors": 0,
  "federations_formed_per_seat": {
   "1": 10,
   "2": 34,
   "3": 4
  },
  "total_federations": 90,
  "at_two_stayed": {
   "seats_ever_two": 34,
   "seats_with_legal_fed": 0,
   "decisions_with_legal_fed": 0,
   "played_fed": 0,
   "played_instead": {},
   "legal_by_round": {}
  },
  "at_two_reached3": {
   "seats_ever_two": 4,
   "seats_with_legal_fed": 4,
   "decisions_with_legal_fed": 5,
   "played_fed": 4,
   "played_instead": {
    "Upgrade": 1
   },
   "legal_by_round": {
    "5": 1,
    "6": 4
   }
  },
  "stayed_last_chance": [],
  "fed_events_bowls_lt2": 12,
  "fed_events_bowls_lt2_by_fed_index": {
   "1": {
    "formed": 48,
    "bowls_lt2": 0
   },
   "2": {
    "formed": 38,
    "bowls_lt2": 10
   },
   "3": {
    "formed": 4,
    "bowls_lt2": 2
   }
  },
  "end_n_tokens": {
   "0": 9,
   "1": 32,
   "2": 6,
   "3": 1
  }
 },
 "errors": [],
 "fed_events": [
  {
   "game": "pair-000/game-0-A02",
   "step": 60,
   "round": 1,
   "seat": 0,
   "faction": "Ivits",
   "fed_index": 1,
   "bowls": 5,
   "power": {
    "bowl1": 1,
    "bowl2": 3,
    "bowl3": 1,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "federation_tokens": [
    15
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-0-A02",
   "step": 106,
   "round": 2,
   "seat": 3,
   "faction": "Lantids",
   "fed_index": 1,
   "bowls": 4,
   "power": {
    "bowl1": 4,
    "bowl2": 0,
    "bowl3": 0,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "federation_tokens": [
    3
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-0-A02",
   "step": 152,
   "round": 4,
   "seat": 1,
   "faction": "Firaks",
   "fed_index": 1,
   "bowls": 3,
   "power": {
    "bowl1": 2,
    "bowl2": 0,
    "bowl3": 1,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "federation_tokens": [
    3
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-0-A02",
   "step": 166,
   "round": 4,
   "seat": 2,
   "faction": "Nevlas",
   "fed_index": 1,
   "bowls": 4,
   "power": {
    "bowl1": 4,
    "bowl2": 0,
    "bowl3": 0,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "federation_tokens": [
    3
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-000/game-0-A02",
   "step": 189,
   "round": 5,
   "seat": 0,
   "faction": "Ivits",
   "fed_index": 2,
   "bowls": 9,
   "power": {
    "bowl1": 0,
    "bowl2": 6,
    "bowl3": 3,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "federation_tokens": [
    15,
    12
   ],
   "n_tokens": 2
  },
  {
   "game": "pair-001/game-0-A01",
   "step": 58,
   "round": 1,
   "seat": 3,
   "faction": "Ivits",
   "fed_index": 1,
   "bowls": 5,
   "power": {
    "bowl1": 0,
    "bowl2": 3,
    "bowl3": 2,
    "gaia_bowl": 0,
    "gaia_forming": 0,
    "brainstone": null
   },
   "federation_tokens": [
    10
   ],
   "n_tokens": 1
  },
  {
   "game": "pair-001/game-0-A01",
   "st
```

<sub>agentmaco · 커밋 8a6d879e · 2026-12-13T19:15:29+09:00 → 2026-12-13T19:15:36+09:00</sub>
