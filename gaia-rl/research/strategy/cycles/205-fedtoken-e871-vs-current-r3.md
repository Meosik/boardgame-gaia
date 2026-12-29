# Cycle 205 — current vs fed_token_e871 — 같은 연방 안에서 E871 값 최고 연방 타일만, 3R

A = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`(199 스펙). B = `tools/teacher-current-allrules-advlead-bigbooster-fedtoken-cmp4-cap15-p4.json`:
A + 스위치 `fed_token_e871`(owner_bans 25번, a578eba · c9d77204 · ff43b801: 1–5R, 같은 연방(같은 건물 · 위성) 후보 중 E871 값 최고 타일만 남기고 나머지 금지; 값 = 점수 × charges_per_vp + 자원 단가, 토큰은 필요 수까지; 근거 E871 · E873 표). Queued 2026-12-30 by 사용자 「해」(E879, E877; 코덱스 토론 1/1 · 2/2).
Pre-registered verdict: (가) B팔 `switch_hits` `fed_token_e871`(교사 1순위 타일이 막힌 결정 = 바뀐 선택)을 종족별로 센다 — **0건이면 판정 보류(미발동)** (나) 바뀐 종족마다 R1–3 충전 B ≥ A, 연방 수 B < A 아님 (다) 통과는 후보, 채택은 새 시드 12개 재확인 뒤.
쿼텟 a–e · geo 각 2 = 12시드, 좌석 교대 2판 = 24판, 비교 4 · 15초 상한 · 4프로세스, 3R에서 멈춤,
agentmaco, commit 920ebd08, 01:28 → 01:45(17분). Result: lab/results/205-fedtoken-e871-vs-current-r3.md.

**Health: 깨끗.** 24/24 완주, 오류 · 타임아웃 · 폴백 0, 연방 상한 히트 0. 결정 수 A 1591 · B 1598.

## Charges in rounds 1–3 (the verdict)

(나)는 (가)가 0건이라 열리지 않는다. 표는 참고(charge_rounds, results.json `metrics.factions`/`pairs`, 좌석 평균).

| Faction | B parts | A | B | B−A | 95% CI | Pairs B > A | Per pair |
|---|---|---:|---:|---:|---|---:|---|
| Xenos | 스위치 미발동 | 10.0 | 7.5 | −2.5 | [−6.6, +1.6] | 0/6 (3 낮음) | |
| Ambas | 미발동 | 9.5 | 6.5 | −3.0 | [−15.7, +9.7] | 0/2 | |
| HadschHallas | 미발동 | 14.0 | 12.0 | −2.0 | [−154.5, +150.5] | 1/2 | |
| Terrans | 미발동 | 9.2 | 8.0 | −1.2 | [−4.7, +2.4] | 1/6 | |
| Darkanians · Nevlas · SpaceGiants | 미발동 | | | +1.5 · +0.5 · −1.0 | | | |
| 나머지 11종족 | 미발동 | | | 0 | [0, 0] | | 같은 충전 |
| **All (seat mean)** | | | | −0.6 | [−1.6, +0.3] | | 12 pairs |

모든 차이가 판독선 25 · 같은 코드 흔들림 ±30 안 — 읽을 수 없음. 11종족은 A · B 충전이 똑같다.

## Activation (rounds 1–3, A → B)

- B팔 `switch_hits`에 `fed_token_e871` **0건**(24판 decisions.jsonl.gz 전체, 봇 턴 python 집계). E879 금지 사유 문자열('fed_token_e871 …', FED_TOKEN_REASON)도
  어느 결정의 `blocked_reasons`에도 **없다** → 1순위가 막힌 적은 물론, 같은 연방의 다른 타일이 막힌 적도 없다. 스위치가 아무것도 바꾸지 않았다.
- 연방 결성(FormFederation이 고른 수): A 27 · B 25(종족별 같거나 테란 · 제노스 4 → 3). B의 결성 결정 25건 모두 `menu` 1개, 막힘 사유에
  `prune: pruning tables (E362)` 25/25 · `round_queue … fixed (E537)` 20/25 · `fed_by_r3` 25/25.
- 결정 기록에는 고른 수만 남고 같은 연방의 다른 토큰 후보는 남지 않아, 래퍼가 본 시점의 후보 수를 직접 셀 수 없다.
  `federation_token_counts.py --by-arm`은 lab env(`GAIA_RESOURCE_BALANCE` 등) 없이 24판 중 19판을 재생 못 해 쓸 수 없었다(봇 허용 목록이 그 env 접두를 거부).

## Reading (HANDOFF 1 order)

- ② 활성화: 0건 — 판정 보류(미발동), 사전 등록 (가) 그대로. 결과가 아니다.
- ③ 구현/범위(가장 유력, 미확인): 래퍼는 `Policies.rank` 뒤에서 `blocked`가 아닌 FormFederation 후보를 연방별로 묶는데, 같은 연방에 살아 있는 후보가 2개 이상인
  묶음만 본다. 결성 결정마다 E362 가지치기 표 · E537 round_queue가 먼저 걸려 있어, 래퍼에 오기 전 같은 연방의 다른 토큰이 이미 막혔거나
  후보 목록에서 빠졌을 가능성이 높다. 또는 `_acting`이 None. 다음 봇 턴에서 205 B팔 결성 결정 하나를 재생해 래퍼 입구의 묶음 크기를 찍어 확인.
- ① 소음: 바뀐 결정이 없으니 8종족의 −3 … +1.5 차이는 15초 상한 탐색의 시간 흔들림(같은 코드 흔들림 ±30 안).
- ④–⑦ 해당 없음(부품이 발동하지 않음).
- 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 미발동 원인 진단(봇 턴): 205 B팔 결성 결정을 재생해 `fed_token_e871_scores` 입구의 연방별 살아 있는 후보 수 · 토큰 종류를 찍는다. 원인이 앞단 가지치기면
  스위치를 그 앞(가지치기 표 전)으로 옮기거나 가지치기 표가 같은 연방 토큰 중 E871 최고만 남기게 고치고, 시험 하나 추가.
- (ㄴ) 고친 뒤 같은 설계 재실행(205b: 같은 12시드 × 2판 3R, ≈20분), 사전 등록 그대로.
Bot recommendation: (ㄱ) → (ㄴ).
