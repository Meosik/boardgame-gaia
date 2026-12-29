# Cycle 205 — current vs fed_token_e871 — 같은 연방 안에서 E871 값 최고 연방 타일만, 3R

A = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`(199 스펙). B = `tools/teacher-current-allrules-advlead-bigbooster-fedtoken-cmp4-cap15-p4.json`:
A + 스위치 `fed_token_e871`(owner_bans 25번, a578eba · c9d77204 · ff43b801: 1–5R, 같은 연방(같은 건물 · 위성) 후보 중 E871 값 최고 타일만 남기고 나머지 금지; 값 = 점수 × charges_per_vp + 자원 단가, 토큰은 필요 수까지; 근거 E871 · E873 표). Queued 2026-12-30 by 사용자 「해」(E879, E877; 코덱스 토론 1/1 · 2/2).
Pre-registered verdict: (가) B팔 `switch_hits` `fed_token_e871`(교사 1순위 타일이 막힌 결정 = 바뀐 선택)을 종족별로 센다 — **0건이면 판정 보류(미발동)** (나) 바뀐 종족마다 R1–3 충전 B ≥ A, 연방 수 B < A 아님 (다) 통과는 후보, 채택은 새 시드 12개 재확인 뒤.
쿼텟 a–e · geo 각 2 = 12시드, 좌석 교대 2판 = 24판, 비교 4 · 15초 상한 · 4프로세스, 3R에서 멈춤,
agentmaco, commit 920ebd08, 01:28 → 01:45(17분). Result: lab/results/205-fedtoken-e871-vs-current-r3.md.

**Health: 깨끗.** 24/24 완주, 오류 · 타임아웃 · 폴백 0, 연방 상한 히트 0. 결정 수 A 1591 · B 1598.

## Charges in rounds 1–3 (the verdict)

(나)는 (가)를 최종 기준으로 셀 수 없어(실행 코드 920ebd08) 열리지 않는다. 표는 참고(charge_rounds, results.json `metrics.factions`/`pairs`, 좌석 평균).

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

- 실행 코드 = 920ebd08: 사전 등록 최종본(51dba36 큐 note, 「실제로 둔 연방 경로 자신의 1순위가 막힌 경우만」)이 쓰는 `fed_token_e871 top <id>` 사유(ff43b801)가
  아직 없는 코드다(코덱스 토론 1/1 지적 1, 수용). 그래서 이 실행은 최종 기준으로 셀 수 없고, 205b는 최종 코드 · 최종 기준으로 돈다.
- 기록상 B팔 `switch_hits`에 `fed_token_e871` **0건**, E879 금지 사유(FED_TOKEN_REASON)도 어느 결정의 `blocked_reasons`에도 없다(24판 decisions.jsonl.gz, 봇 턴 python 집계).
- **그러나 실제로 고른 타일은 달라졌다**(지적 2, 수용; `chosen.action.token`, 재생 없이): 시드 · 종족 26조합 중 21개 같음, 5개 다름 —
  quartet-c-75715 하드쉬 할라 R2 **같은 경로(같은 건물 · 위성 2)에서 7점+6돈(5) → 8점+1QIC(2)**, 같은 시드 암바스 R3 같은 경로에서 8점+2파워(3) → 리벨리온 우주선 토큰;
  quartet-e-80721 테란 R2 6점+2지식 → R3 7점+2광석, 제노스 결성 2 → 1; quartet-c-79300 테란 결성 1 → 0. 회색 12점 타일(1번)은 A 0 · B 0.
  하드쉬 할라 건은 같은 경로 다른 토큰인데 금지 사유가 기록에 없다 — 그 결정은 `round_queue (E537)` 고정 수라, 라운드 계획 단계(기록 안 되는 경로)에서 스위치가 걸렸을 수 있다.
  즉 「스위치가 아무것도 안 바꿨다」는 과한 단정이었고, **발동은 기록으로 측정 불가**가 맞다.
- 연방 결성(FormFederation이 고른 수): A 27 · B 25(종족별 같거나 테란 · 제노스 4 → 3). B의 결성 결정 25건 모두 `menu` 1개, 막힘 사유에
  `prune: pruning tables (E362)` 25/25 · `round_queue … fixed (E537)` 20/25 · `fed_by_r3` 25/25.
- 결정 기록에는 고른 수만 남고 같은 연방의 다른 토큰 후보는 남지 않아, 래퍼가 본 시점의 후보 수를 직접 셀 수 없다.
  `federation_token_counts.py --by-arm`은 lab env(`GAIA_RESOURCE_BALANCE` 등) 없이 24판 중 19판을 재생 못 해 쓸 수 없었다(봇 허용 목록이 그 env 접두를 거부).

## Reading (HANDOFF 1 order)

- ② 활성화: 기록 0건이지만 선택 타일은 5조합에서 달라짐 — 판정 보류(발동 측정 불가, 실행 코드가 최종 기준 이전). 결과가 아니다.
- ③ 기록 경로(유력, 미확인): 바뀐 하드쉬 할라 결성이 round_queue 고정 수라, 라운드 계획 단계의 rank 호출이 switch_hits · blocked_reasons를 남기지 않을 수 있다.
  다른 가능성(남은 결정용): 래퍼는 `Policies.rank` 뒤에서 `blocked`가 아닌 FormFederation 후보를 연방별로 묶는데, 같은 연방에 살아 있는 후보가 2개 이상인
  묶음만 본다. 결성 결정마다 E362 가지치기 표 · E537 round_queue가 먼저 걸려 있어, 래퍼에 오기 전 같은 연방의 다른 토큰이 이미 막혔거나
  후보 목록에서 빠졌을 가능성이 높다. 또는 `_acting`이 None. 다음 봇 턴에서 205 B팔 결성 결정 하나를 재생해 래퍼 입구의 묶음 크기를 찍어 확인.
- ① 소음: 바뀐 결정이 없으니 8종족의 −3 … +1.5 차이는 15초 상한 탐색의 시간 흔들림(같은 코드 흔들림 ±30 안).
- ④–⑦ 해당 없음(부품이 발동하지 않음).
- 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 기록 경로 진단 · 고침(봇 턴): round_queue 계획 단계에서 `fed_token_e871`(과 다른 스위치)의 hit · 금지 사유가 결정 기록에 남는지 코드로 확인하고,
  안 남으면 고정 수 결정에 계획 때의 hit · 사유를 실어 기록하게 고친다(시험 하나). 남은 결정의 래퍼 입구 후보 수도 함께 본다.
- (ㄴ) 고친 뒤 205b: 최종 코드(ff43b801 이후) · 최종 사전 등록(51dba36 큐 note: 둔 경로 자신의 1순위가 막힌 경우만 바뀐 선택, 시드 · 종족별 A/B 토큰 목록 차이 함께), 같은 12시드 × 2판 3R, ≈20분.
Bot recommendation: (ㄱ) → (ㄴ).
