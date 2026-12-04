# 163-nevlas-qicore-one-game — 완료

162와 같은 판을 새 규칙으로 한 번 더(관찰; 사용자 2026-12-05 「돌려봐」, 이론 단계 한 판 예외; HANDOFF E564). 맵 · 시드 · 종족 · 예산(비교 4, 60초) · 엔진 만드는 법은 162와 같음. 162 공장(…_bigfirst_order_idlecredit)과 다른 것: E557의 결함 둘 고침(큐 고르기 · big_first 자금 길) · keep_token(그릇에 토큰 2개, E558–E559) · nevlas_tracks(경제 2 → 과학 3 → 항해 2, E561) · qic_ore(마지막 광석 1을 QIC로, 비교 1개, E563). 엔진 사본은 runs/lab-163-nevlas-qicore-one-game-engine, **이 판을 재생하는 분석은 그 사본 폴더를 sys.path 맨 앞에 놓을 것**. 판정 없음(한 판, 규칙 넷이 함께 바뀌어 어느 규칙의 효과인지 나누어 읽지 않음). 볼 것(정리 턴, 162와 나란히): ① 건강: complete true, 오류 · 타임아웃 · 폴백 0, 걸린 시간(162는 37분), 60초 초과 결정 ② 네블라: 의회 라운드(목표 1R; 162는 끝까지 없음), 라운드별 트랙(경제 2 · 과학 3 · 항해 2), knowledge-four 비교 수와 뽑힌 수 ③ 토큰: 좌석 · 라운드마다 내 수 뒤 그릇 토큰이 2개 미만인 때(1–5R 목표 0), 빈 그릇이라 거절한 충전 ④ qic_ore: 비교 이름 qic-ore · qic-kept가 나온 결정 수, 이긴 수, 값 차이, QIC → 광석을 둔 수마다 바로 지은 건물과 그 뒤 QIC가 모자라 못 한 수, 조건이 맞았는데 첫 root 자리가 차서 비교가 빠진 결정 수 ⑤ 좌석별 연방 수 · 라운드 · 위성 수 · 최종 전력(목표 좌석마다 연방 3; 162는 3 · 1 · 2 · 3) ⑥ 1–3R 충전(`lab/scratch_151d_charges.py`) ⑦ 연방이 3 미만인 좌석마다 막힌 까닭. 최종 VP는 참고. 예상 ≈40분–1.5시간(빌드 포함), 제한 4시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-163-nevlas-qicore-one-game-engine/gaia_rl/__init__.py 3f075cf931618e3c88fd6e77ccc1a4cda9dbd7de5d622f87d6e0aedff263f210
{"game": "runs/lab-163-nevlas-qicore-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 91, "1": 109, "2": 100, "3": 86}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 15 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 14 / 0 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 19 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 12 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 29 / 31 |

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
   "A_decisions": 90,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1500,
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
   "A_decisions": 64,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 14,
   "A_unsearched_comparisons": 1281,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Nevlas": {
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
   "B_decisions": 87,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 19,
   "B_unsearched_comparisons": 1526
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
   "B_unsearched_decisions": 12,
   "B_unsearched_comparisons": 1682
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 154,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 29,
   "A_unsearched_comparisons": 2781,
   "B_decisions": 166,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 31,
   "B_unsearched_comparisons": 3208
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

<sub>agentmaco · 커밋 99363936 · 2026-12-05T01:04:12+09:00 → 2026-12-05T01:28:36+09:00</sub>
