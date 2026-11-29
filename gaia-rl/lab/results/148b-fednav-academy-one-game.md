# 148b-fednav-academy-one-game — 완료

148 재실행(148은 고정 교사 지문 불일치로 1초 만에 실패 — E392 교사 파일 3개 FROZEN.json 재기록, 147r 덤프 파일을 교사 폴더 밖으로 이동, E395). 목표 4좌석 모두 연방 ≥3(E394). 사용자 11-29 「다시 시험 한번 해볼까?」(이론 단계의 한 판 예외, 147 · 147r 재시도): 147-fednav-one-game과 같은 명령 · 같은 시드 e362-20388 Firaks · Itars · BalTaks · Xenos · 같은 공장 ..._formedmine_fednav cap60-p2 비교 4, --single 1판 6R. 147 · 147r 이후 달라진 것: E392 고정 오프닝(완수 = 아카데미만, 아카데미 뒤 환전 없이 낼 광산 하나만, 아카데미 자금이 안 되면 확장 차단 없이 자유 선택) — 147의 1R 26번째 결정(BalTaks) `No eligible continuation` 원인(E390 · E391)을 겨냥. 덤프(a4d737b)는 그대로 켜져 있음. 판정 없음(관찰). 볼 것(정리 턴): ① 1R 26번째 결정을 넘는지, 완주 여부 ② 실패하면 no-continuation-*.json.gz 덤프의 단계 · 후보별 blocked ③ 완주하면 147 볼 것 그대로: 좌석별 연방 수 · 라운드별 시점 · 최종 VP · 1–3R 충전(참고), fed_group2 활성, 146과 나란히 ④ 1R 오프닝: 아카데미 좌석이 광산을 하나 더 지었는지. 건강: 종료 코드 0, 오류 · 타임아웃 0, 폴백, 최대 결정 시간(≈80초 이내). 예상 ≈10분(재실패) – 2시간(완주), 제한 4시간. 리플레이 게시는 정리 턴 제안.

종료 코드 0

```
{"game": "runs/lab-148b-fednav-academy-one-game/pair-000/game-0-A02", "complete": false, "scores": null, "failure": "error"}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 3 / 0 |
| Firaks | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 2 / 0 |
| Itars | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 0 / 3 |
| Xenos | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 0 / 1 |
| **전체 (좌석 평균)** | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 5 / 4 |

```

지표

```json
{
 "factions": {
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 4,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 3,
   "A_unsearched_comparisons": 105,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Firaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 7,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 2,
   "A_unsearched_comparisons": 244,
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
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 8,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 3,
   "B_unsearched_comparisons": 501
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 7,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 1,
   "B_unsearched_comparisons": 187
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 11,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 5,
   "A_unsearched_comparisons": 349,
   "B_decisions": 15,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 4,
   "B_unsearched_comparisons": 688
  }
 },
 "failures": {
  "error": 1
 },
 "games_planned": 1,
 "games_complete": 0,
 "pairs_complete": 0,
 "seeds_repeated": 0,
 "single": true,
 "pairs": []
}
```

<sub>agentmaco · 커밋 349d2a1 · 2026-11-29T23:37:31+09:00 → 2026-11-29T23:44:27+09:00</sub>
