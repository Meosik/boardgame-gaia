# 155-openingneeds-one-game — 완료

154 뒤 규칙을 모두 켠 한 판 관찰(사용자 2026-12-03 「2번 왜 안켜?」 → 「돌려봐」, 이론 단계 한 판 예외; HANDOFF E489). 154와 같은 시드 · 예산(비교 4, 60초), 공장은 …_targetmine → …_targetmine_formerqic_tsfirst_fedseed_fedreach_formtokens_creditpaths. 154 뒤 달라진 것 전부가 함께 들어감: 오프닝 필수 opening_needs(E487 · E488), 아이타 의회 타일 순서(E487), 포머를 QIC로 셈(E462), 선언 전 교역소(E469), fed_seed · fed_reach(E471 · E475), 포밍 토큰 하한 · 6R 포밍 금지(E474 · E477), 7돈 행동 우선 수정(E483), credit_paths(E485). 그래서 154와의 차이를 한 규칙의 효과로 돌리지 않는다. 판정 없음(관찰). 볼 것(정리 턴): ① 완주 ② 좌석별 시작 부스터와 1R 끝 건물, opening_needs가 앞에 둔 오프닝대로 됐는지(154 재계산: 발타크 부스터 1위 4충전+큰 건물, 파이락은 싼 교역소 2곳이 안 돼 연구소+광산 2가 앞) ③ 발타크 가이아 4 라운드(154: R1)가 부스터가 바뀌어도 유지되는지 ④ 아이타 의회를 지었으면 능력 타일과 들어온 라운드(state round + 1), 2삽 이상 새 종류 행성의 공짜 광산 ⑤ credit_paths가 비교에 든 결정 수 · 이긴 수, 좌석별 R2–R6 돈 수입과 남긴 돈 · 광석(154 돈 수입: 파이락 · 아이타 · 발타크 18, 제노스 42) ⑥ 포밍 뒤 남은 토큰(2개 미만 0이어야 함), 6R 포밍 0 ⑦ 154 대비 좌석별 연방 수(154: 1 · 1 · 2 · 2) · 최종 전력(14 · 16 · 14 · 22) · 1–3R 충전; 최종 VP(75 · 73 · 90 · 114)는 참고, 한 판. 건강: 종료 코드 0, 오류 · 타임아웃 0, `No eligible continuation` 없음. 예상 ≈1–2시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-155-openingneeds-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 74, "1": 85, "2": 93, "3": 118}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 54 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 54 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 51 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 76 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 108 / 127 |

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
   "A_decisions": 64,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 54,
   "A_unsearched_comparisons": 6022,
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
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 72,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 54,
   "A_unsearched_comparisons": 4663,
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
   "B_decisions": 77,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 51,
   "B_unsearched_comparisons": 6996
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
   "B_decisions": 90,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 76,
   "B_unsearched_comparisons": 9026
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 136,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 108,
   "A_unsearched_comparisons": 10685,
   "B_decisions": 167,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 127,
   "B_unsearched_comparisons": 16022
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

<sub>agentmaco · 커밋 22be0dd · 2026-12-03T13:07:57+09:00 → 2026-12-03T14:02:31+09:00</sub>
