# Cycle 150b — 4좌석 같은 교사 `…_cutbad_fedspread_gather3` — fed_gather(거리 3) 한 판 관찰, 6R

A = B = `tools/teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-prune-fedplan-balance-formedmine-fednav-cutbad-fedspread-gather3-cap60-p2.json`
(fednav + cut_bad + fed_spread + fed_gather: 연방 밖 우리 건물에서 거리 3 넘는 광산은 더 가까운 광산 후보가 남으면 뺌; N=3 가설).
Queued 2026-11-30, 사용자 「3으로 한번 해봐. 연방이 3개 만들어 지는지」(이론 단계 한 판 예외, E406/E407). 150a 테스트 192/192 통과 → 유효.
Pre-registered verdict: 없음(관찰). 볼 것: 완주, 좌석별 연방 수(목표 좌석마다 ≥3, E406), 149 대비 연방 밖 건물 무리, fed_gather가 뺀 후보 수, 최종 VP · 1–3R 충전(참고).
e362-20388 Firaks/Itars/BalTaks/Xenos, 1판(`--single`), 비교 4, cap60-p2, 6R, agentmaco, commit f8ea2d6,
2026-11-30 16:55 → 17:45(50분). Result: lab/results/150b-fedgather3-one-game.md.

**Health: 깨끗.** 완주 1/1, 종료 코드 0, 오류 · 타임아웃 · 폴백 0, 결정 312(149: 309), 최대 60.2초 · 중앙 5.5초(149: 61.9 · 4.0; 결정 로그 `seconds`).

## Charges in rounds 1–3 (the verdict)

관찰 판이라 A/B 쌍 없음 — 판정 표 없음. 1–3R 충전은 재생이 작업 트리 빌드에서 갈라져(E367) 이번에도 세지 않음.
최종 VP(참고): Firaks 64 · Itars 99 · BalTaks 110 · Xenos 65(149: 91 · 86 · 117 · 72).

## Activation (fed_split.py, 150b vs 149 같은 시드)

| 좌석 | 연방(라운드) 150b | 149 | 건물 합 · 연방 안 · 밖(150b) |
|---|---|---|---|
| Firaks | 1 (R4) | 1 (R4) | 17 · 7 · 10 |
| Itars | 2 (R4 · R6) | 1 (R4) | 17 · 15 · 2 |
| BalTaks | 1 (R2) | 1 (R2) | 19 · 8 · 11 |
| Xenos | 2 (R5 · R6) | 2 (R5 · R6) | 20 · 14 · 6 |
| 합 | **6**, 좌석 ≥3 **0/4** | 5, 0/4 | |

- 연방 하나 좌석의 연방 밖 건물: 150b 평균 10.5(첫 연방 뒤 밖에 더한 것 9.0, 안 0.5) vs 149 6.67(4.33 · 3.33).
- 연방 밖 7개 이상 좌석의 무리(OUT7): **Firaks 무리 6개**(단독 광산 5 + 2건물 무리; 무리 사이 최소 거리 2–12, 3 넘는 것 다수) — 149는 3개.
  BalTaks 무리 4개(149는 OUT7 아님). 149의 Itars OUT7(무리 4)은 150b에서 밖 2로 사라짐.
- fed_gather가 뺀 후보 수: **결정 로그에 기록 없음**(`menu_dropped`는 계획 id만, 필터 사유 없음) → 필터가 몇 번 작동했는지 확인 불가.

## Reading (HANDOFF 1 order)

- 목표(좌석마다 연방 ≥3): 0/4, 합 5 → 6. 한 판 차이는 ① 잡음 범위.
- Itars: 연방 밖 2로 모여 두 번째 연방 R6 — 방향은 의도대로지만 한 판.
- Firaks · BalTaks: 거리 3 넘는 단독 광산이 계속 생기고 첫 연방 뒤 밖에 9–11개를 더 지음 = ② 활성 미확인. fed_gather는 「더 가까운 광산 후보가 남을 때만」 빼므로
  (a) 가까운 후보가 없던 결정, (b) 필터가 메뉴 단계에서 빼도 다른 계획(테라포밍 · 연구 경로)이 같은 광산을 다시 가져온 경우, (c) ③ 「연방 밖 우리 건물」 기준이 R1–3엔 모든 건물이라 거리 3 안쪽 판정이 넓은 경우 중 어느 것인지 로그로 못 가린다.
- ⑦ 출처 기각 근거 아님. 연방 수가 안 느는 원인은 여전히 「첫 연방 뒤 밖 건물이 다음 연방 무리로 안 모임」(149 · 146과 같음).
- 건강 · 시간 깨끗.

코드 · 배포 변경 없음, 큐 비어 있음, 이론 단계 유지.

## Proposal (user decision, nothing queued)

- (ㄱ) 봇 턴 분석: 150b 결정 로그 `candidates`로 Firaks · BalTaks 광산 결정마다 「고른 광산의 연방 밖 건물까지 거리 · 거리 ≤3 광산 후보가 있었나」 셈 → (a)/(b)/(c) 가림. 비용 봇 턴 1.
- (ㄴ) fed_gather · fed_spread가 뺀 후보를 결정 로그에 기록(Sonnet, 작은 수정) — 다음 판부터 활성 직접 확인.
- (ㄷ) 리플레이 게시(Firaks 좌석).
Bot recommendation: (ㄱ) → 결과에 따라 (ㄴ).
