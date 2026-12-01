# Cycle 152 — 4좌석 같은 교사 `…_fedprog2_fedfirst_fedtokens` — 연방 토큰 보충(fed_tokens) 한 판 관찰, 6R

A = B = `…_gather3_fedprog2_fedfirst_fedtokens` cap60-p2 비교 4 (151d 교사 + fed_first_slot(E413, 첫 연방 전 합법 결성을 메뉴 1번 자리)
+ fed_tokens(E414, a8b5556: 첫 연방 전 결성은 보상 뒤 토큰 ≥2 남아야 함(R6 제외), 그런 결성이 없으면 소각 차단, 광석→토큰은 2개 안에 그런 결성이 생길 때만)).
151d 대비 두 가지가 다름(토큰 규칙만 단독 공장 없음). Queued 2026-12-01, 사용자 「일단 한판 더 돌려. 모두 2연방이 될 때쯤 한번 보지」(이론 단계 한 판 예외). 테스트 215/215 OK.
Pre-registered verdict: 없음(관찰). 볼 것: ① 완주 ② 좌석별 연방 수 · 결성 라운드 ③ 결성 뒤 남은 토큰 ④ 광석→토큰 · 소각 ⑤ R4 시작 · 최종 건물 전력
⑥ 모든 좌석이 2연방이 된 첫 행 ⑦ 최종 VP · 1–3R 충전(참고).
e362-20388 Firaks/Itars/BalTaks/Xenos(151d와 같은 시드), 1판(`--single`), 6R, agentmaco, commit d422813, 2026-12-01 19:18 → 20:17(59분).
Result: lab/results/152-fedtokens-one-game.md.

**Health: 깨끗.** 완주 1/1, 종료 코드 0, 오류 · 타임아웃 · 폴백 0, 결정 312(151d 311), 최대 60.4초 · 중앙 6.8초(151d 60.1 · 3.3; 결정 로그 `seconds`) —
중앙값 두 배는 결성 미리보기 비용으로 보임(미분해). 비교 미탐색 결정 226/312(교사 공통 구조).

## Charges in rounds 1–3 (the verdict)

관찰 판이라 A/B 쌍 없음 — 판정 표 없음. 1–3R 충전(참고, `lab/scratch_151d_charges.py` lab 빌드): Firaks 160.1 · Itars 199.4 · BalTaks 149.4 · Xenos 105.7
(151d 121.7 · 130.3 · 117.3 · 117.1). 최종 VP(참고): Firaks 93 · Itars 122 · BalTaks 96 · Xenos 79 = 390(151d 51 · 68 · 99 · 122 = 340). 한 판, 두 부품 동시 변경이라 원인 귀속 안 함.

## Activation (`lab/scratch_151d_fedleft.py`, `lab/scratch_146_buildings.py`, 결정 로그 `chosen` FreeAction 집계; 같은 시드 151d 대비)

| 좌석 | 연방(라운드) 152 | 151d | 결성 전 → 뒤 토큰(그릇 1–3) | 최종 건물 전력 |
|---|---|---|---|---:|
| Firaks | 1 (R4) | 1 (R5) | 4 → 2 | 13 (151d 15) |
| Itars | **2 (R3 · R6)** | 1 (R4) | 11 → 7 / 8 → 0(+가이아 1, R6) | 18 (15) |
| BalTaks | 1 (R3) | 2 (R4 · R6) | 9 → 6 | 14 (20) |
| Xenos | 2 (R4 · R5) | 3 (R5 · R5 · R6) | 11 → 4 / 6 → 3 | 21 (23) |
| 합 | **6**, 좌석 ≥2 2/4, ≥3 0/4 | 7, ≥3 1/4 | 첫 연방 뒤 ≥2 **4/4**(151d 0개 4/7) | 66 (73) |

- **첫 연방이 4좌석 모두 한 라운드 앞당겨짐**(R3 · R3 · R4 · R4 대 151d R5 · R4 · R4 · R5). 첫 연방 뒤 남은 토큰 2 · 7 · 6 · 4 — 규칙(≥2)대로.
  0개는 Itars R6 두 번째 연방 1건뿐(R6 · 두 번째라 규칙 밖).
- 광석→토큰(`OreToPower`) 선택 1건(Firaks R4, 첫 연방 row173 직전 라운드). 소각은 R1–3에 Firaks 2 · Itars 1(이때 차단 조건이 걸렸는지는 결정 단위 미확인).
  Xenos `OreToPowerBowl3` 5건(R4–6)은 다른 자유 행동. 파워 행동 3→토큰 2 선택 수는 안 셈.
- ⑥ **모든 좌석이 2연방이 된 행은 없음**. 가장 가까운 상태 = Itars R6 row265 결성 뒤(Firaks 1 · Itars 2 · BalTaks 1 · Xenos 2), 끝까지 그대로.
- R4 시작 건물 전력: Firaks 8 · Itars 10 · BalTaks 7 · Xenos 11 = 36(151d 9 · 7 · 9 · 10 = 35), 광산 20(21). 최종 전력은 66으로 151d 73보다 낮음:
  BalTaks는 R6에 광산 3개를 모두 교역소로(전력 14), Firaks는 R5–6 건설 1건 · 광산 수 8→7(전력 13).

## Reading (HANDOFF 1 order)

- 첫 연방 시점: ① 한 판이지만 4/4 좌석이 같은 방향(한 라운드 앞) · 남은 토큰 4/4 ≥2 — 규칙 의도와 일치하는 결과. ② 발동: 광석→토큰 1건만 결정 로그로 확인,
  소각 차단 · 결성 후보 거르기의 결정 단위 발동은 미확인. ③ 두 부품(fedfirst + fed_tokens) 동시라 어느 쪽 덕인지 못 가름.
- 연방 수 6(151d 7), ≥2 좌석 2/4: ① 잡음 범위. ③ 범위: 두 번째 연방이 안 된 Firaks(13) · BalTaks(14)는 최종 전력이 14 미만~근처 — 두 번째 7을 채울
  건물이 첫 연방 밖에 모자람(151d와 같은 1차 원인, 건물 수). BalTaks R6 광산 → 교역소 3건이 연방 밖 전력인지, Firaks R5–6 행동은 미확인.
- 검수: 결과 페이지에 `## 검수` 절 없음(관찰 command 잡).

코드 · 배포 변경 없음. 큐 비어 있음, 이론 단계 유지.

## Proposal (user decision, nothing queued)

- (ㄱ) Firaks · BalTaks 두 번째 연방 미달 재생 진단(`lab/scratch_151d_secondfed.py`를 152 판에: 첫 연방 뒤 건설 · 업그레이드의 JOIN · GROW · FAR, 연방 안 · 밖) — 봇 턴, 게임 없음.
- (ㄴ) fed_tokens 결정 단위 발동 셈(소각 차단 · 결성 후보 제외 횟수, `lab/scratch_151d_fedtokens_check.py` 응용) — 봇 턴.
- (ㄷ) 사용자에게 리플레이: 모두 2연방 행은 없어 Itars R6 row265(1 · 2 · 1 · 2) 프레임을 대신 게시 — 사용자 원하면.
Bot recommendation: (ㄱ) → (ㄴ). 다음 병목은 첫 연방 시점이 아니라 두 번째 연방용 밖 건물.
