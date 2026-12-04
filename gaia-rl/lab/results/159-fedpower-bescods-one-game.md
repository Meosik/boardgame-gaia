# 159-fedpower-bescods-one-game — 완료

파이락 대신 매드 안드로이드를 넣고 157 뒤에 고친 것을 켠 보통 교사 한 판(관찰; 사용자 2026-12-04 「바꿔보자. 아직 건물 21을 못올리는 종족이 있나?」 → 「돌려.」, 이론 단계 한 판 예외; HANDOFF E530–E531). 시드 e362-20388은 157과 같고(맵 · 연구판 · 최종 점수 타일 같음 확인) 첫 좌석만 파이락 → 매드 안드로이드, 예산 같음(비교 4, 60초). 네 좌석 모두 공장 …_passalt_tsonward_labtwo_tsspare_pilab_fedpower. 157 공장과 다른 것: lab_two(제노스 둘째 연구소 기본 점수 62, E522) · fed_ts_spare(선언 전 교역소로 위성 절약, E524) · pi_after_lab(파이락만, 이 판에는 해당 없음) · fed_engine_power(연방 전력에 매드 안드로이드 의회 뒤 회색 +1과 잊혀진 행성 광산 1, E531). first_open · firaks_twilight는 끔. 판정 없음(한 판, 종족과 규칙이 함께 바뀜): 157과의 차이를 한 규칙의 효과로 돌리지 않는다. 볼 것(정리 턴): ① 건강: 종료 코드 0, 오류 · 타임아웃 0, `No eligible continuation` 없음, 결정 시간(157 최대 60.1초) ② 좌석별 연방 수와 라운드, 최종 건물 전력을 목표 21(제노스 의회 18)과 비교(`lab/scratch_power21.py`, `lab/scratch_154_all_feds.py`; 157 파이락 · 아이타 · 발타크 · 제노스 연방 1 · 2 · 2 · 2, 전력 16 · 19 · 16 · 20; 목표 좌석마다 연방 3) ③ 1–3R 충전(`lab/scratch_151d_charges.py`; 157 114.6 · 138.0 · 180.7 · 81.2) ④ 매드 안드로이드: 의회 라운드, 회색 건물 수, 맺은 연방의 전력 · 위성 · 남는 전력, 교역소가 쌓이는지(ts_onward 예외 종족) ⑤ 제노스: 연구소 · 기술 타일 수와 라운드(157 연구소 1 · 타일 1), 라운드 시작 돈 ⑥ fed_ts_spare가 바꾼 선언, 잊혀진 행성 광산이 연방 계산에 든 좌석 ⑦ 연방이 3 미만인 좌석마다 막힌 까닭: 전력 · 자리 · 토큰. 최종 VP는 참고. 예상 ≈1–1.5시간(157 55분), 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-159-fedpower-bescods-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 97, "1": 38, "2": 160, "3": 104}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 86 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 46 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 33 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 57 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 132 / 90 |

```

지표

```json
{
 "factions": {
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 109,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 86,
   "A_unsearched_comparisons": 8672,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 66,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 46,
   "A_unsearched_comparisons": 5485,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Itars": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 41,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 33,
   "B_unsearched_comparisons": 4696
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 79,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 57,
   "B_unsearched_comparisons": 9355
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 175,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 132,
   "A_unsearched_comparisons": 14157,
   "B_decisions": 120,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 90,
   "B_unsearched_comparisons": 14051
  }
 },
 "failures": {},
 "games_planned": 1,
 "games_complete": 1,
 "pairs_complete": 0,
 "seeds_repeated": 0,
 "single": true,
 "pairs": []
}
```

<sub>agentmaco · 커밋 f78a128 · 2026-12-04T13:54:48+09:00 → 2026-12-04T14:59:42+09:00</sub>
