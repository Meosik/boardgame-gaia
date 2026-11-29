# 149-fednav-academy-route-one-game — 완료

148b 판 다시(사용자 11-30 「일단 해봐」, 이론 단계 한 판 예외; HANDOFF E399 · E400). 148b와 같은 명령 · 같은 시드 e362-20388 Firaks · Itars · BalTaks · Xenos · 같은 공장 ..._formedmine_fednav cap60-p2 비교 4, --single 1판 6R. 148b 이후 달라진 것: E398/E399 고정 오프닝(1R 아카데미 자금 길 = 남은 사슬 전체 비용 · 파워 행동 · 테라포밍 0→1 연구/연구소 타일 +2광석 · 무료 환전으로 1R 안에 되면 직행 · 부족분 줄이는 수만 허용, 환전 · 연구소 기술 선택도 길 유지 재확인, 길 없으면 자유 선택) + prune_scores가 마지막 살아 있는 후보를 막지 않음(E396 (ㄴ)) + FROZEN.json 재기록. 덤프는 켜져 있음. 목표 4좌석 연방 ≥3(E394). 판정 없음(관찰). 볼 것(정리 턴): ① 1R 26번째 결정(BalTaks)을 넘는지, 완주 여부 ② 실패하면 no-continuation 덤프의 단계 · 후보별 blocked ③ 1R 끝 좌석별 아카데미 여부(파이락 · 아이타 · 발타크 · 제노스 중 고정 목표 좌석), 발타크 두 번째 연구소 여부, 테라포밍 1 연구 · 파워 행동을 자금으로 쓴 횟수(fixed audit mode fund-opening) ④ 완주하면 좌석별 연방 수 · 라운드별 시점 · 최종 VP · 1–3R 충전(참고), 146 · 140과 나란히. 건강: 종료 코드 0, 오류 · 타임아웃 0, 폴백, 최대 결정 시간(≈80초 이내). 예상 ≈10분(재실패) – 2시간(완주), 제한 4시간. 리플레이 게시는 정리 턴 제안.

종료 코드 0

```
{"game": "runs/lab-149-fednav-academy-route-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 91, "1": 86, "2": 117, "3": 72}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 59 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 58 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 59 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 53 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 117 / 112 |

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
   "A_decisions": 83,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 59,
   "A_unsearched_comparisons": 7784,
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
   "A_decisions": 80,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 58,
   "A_unsearched_comparisons": 5657,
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
   "B_decisions": 73,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 59,
   "B_unsearched_comparisons": 8017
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
   "B_decisions": 73,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 53,
   "B_unsearched_comparisons": 6825
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 163,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 117,
   "A_unsearched_comparisons": 13441,
   "B_decisions": 146,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 112,
   "B_unsearched_comparisons": 14842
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

<sub>agentmaco · 커밋 6670bca · 2026-11-30T00:39:39+09:00 → 2026-11-30T01:27:54+09:00</sub>
