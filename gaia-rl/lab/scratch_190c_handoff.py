import re
P = 'gaia-rl/lab/HANDOFF.md'
A = 'gaia-rl/lab/HANDOFF-archive.md'
L = open(P).read().split('\n')

row = ('| 190c | **190b 같은 시드 · 첫 연방 위성 4 · 유물 기준 6 한 판 — command, 190b 스펙 + 2b17946 · 9694061, 관찰 · 판정 없음**'
       '(사용자 12-15 「진행해」, E735) — 제노스 · 테란 · 엠바스 · 하드쉬 할라, quartet-c-75715, 1판, 6R, b3ea4587, 66분 | '
       '**건강: 완주 1/1, 오류 · 타임아웃 0, 폴백 6(전부 엠바스 R5 3 · R6 3), 최대 312.9초**(엠바스 R5 step 207, 후보 13,087, root_rank 131.8초; 190b 141.0), '
       'root_rank > 60초 6개 모두 엠바스, 결정 317. 190b와 첫 분기 R3 step 116 하드쉬 할라(파워 액션 → 교역소 업그레이드), R1–R2 같은 판. '
       '연방 제노스 3 · 하드쉬 할라 2 · 테란 1(R4, 190b R5) · **엠바스 1(R6, 위성 4; 190b 0)** = 7(190b 6), 첫 연방 R3 이하 2/4, 첫 연방 위성 3 · 4 · 3 · 4, 상한 위반 0. '
       'switch_hits fed_sat5 엠바스 11 · 테란 4 · 하드쉬 할라 2, artifact_refill 엠바스 10 · 테란 9; 유물 엠바스 R6 1 · 하드쉬 할라 R6 1. '
       '**하드쉬 할라 의회 R4 step 166**(190b R5). 1–3R 충전(참고) 256 · 97 · 98 · 114(190b 257 · 94 · 98 · 139), 최종 83 · 69 · 47 · 82 '
       '(`lab/scratch_184_feds.py` · `scratch_190c_acts.py`, `charge_rounds.py --games`) | '
       '관찰(한 판): 위성 4로 엠바스 첫 연방이 생겼으나 R6 · 47점 꼴찌, 하드쉬 할라 의회 R4 처음 충족(분기 경로라 원인 분리 안 됨). '
       '엠바스 후반 결정 후보 수천–1만 3천 → root_rank 시간 병목. 결과 쪽 검수 절 없음. 코드 · 배포 변경 없음, lab 큐 비어 있음. '
       '**다음 제안(큐 안 넣음, 5a E736)**: (ㄱ) 엠바스 step 207 후보 13,087 분해(봇 턴) → 후보 생성 줄이기 수정안 (ㄴ) 엠바스 R1–R3 연방 재료 계획 보정 '
       '(ㄷ) 다른 시드 한 판(≈75분, 시드는 사용자). 봇 추천 (ㄱ) → (ㄴ) |')

ent = ('- E736(2026-12-15 10:50) **190c-fedsat4-artkeep6-seed2-one-game 완료** → 사이클 문서 `research/strategy/cycles/190c-fedsat4-artkeep6-seed2-one-game.md`. '
       '완주 1/1, 오류 · 타임아웃 0, 폴백 6(전부 엠바스), **최대 312.9초**(엠바스 R5 step 207, 후보 13,087, root_rank 131.8초). '
       '190b와 R3 step 116(하드쉬 할라)에서 갈림. 엠바스 연방 0 → **1(R6, 위성 4)**, 테란 첫 연방 R5 → R4, 하드쉬 할라 의회 R5 → **R4**, 연방 합 7, 첫 연방 R3 이하 2/4, 상한 위반 0. '
       '1–3R 충전(참고) 256 · 97 · 98 · 114, 최종 83 · 69 · 47 · 82. 결과 쪽 검수 절 없음. '
       '**사용자 답 대기(큐 안 넣음)**: (ㄱ) 엠바스 step 207 후보 13,087 분해(봇 턴: 후보 종류별 수 · root_rank 시간 배분) → 후보 생성 줄이기 수정안 '
       '(ㄴ) 엠바스 R1–R3 연방 재료 계획 보정((ㄱ) 뒤) (ㄷ) 다른 시드 한 판(≈75분, 시드는 사용자). 봇 추천 (ㄱ) → (ㄴ).')

rows = [i for i, l in enumerate(L[:90]) if re.match(r'\| \d', l)]
last = rows[-1]
assert L[last].startswith('| 190b |')
L.insert(last + 1, row)
oldest = L.pop(rows[0])
e = next(i for i, l in enumerate(L) if l.startswith('- E735('))
L.insert(e, ent)
k = next(i for i, l in enumerate(L) if l.startswith('- **lab(12-14 낮)**'))
L[k] = L[k].replace('**lab 큐 비어 있음.** E732–E734: 첫 연방 위성 모든 라운드 4(2b17946), 유물 전 남길 토큰 6(9694061), 폴백 = 엠바스 root_rank 86–138초(후보 수천).',
    'E732–E734: 첫 연방 위성 모든 라운드 4(2b17946), 유물 전 남길 토큰 6(9694061), 폴백 = 엠바스 root_rank 86–138초(후보 수천). '
    '190c-fedsat4-artkeep6-seed2-one-game 완료(E736: 엠바스 연방 R6 1, 하드쉬 할라 의회 R4, 폴백 6 · 최대 313초). **lab 큐 비어 있음.** 사용자 답 대기: E736 (ㄱ)–(ㄷ),')
L[k] = L[k].replace('사용자 답 대기: E736 (ㄱ)–(ㄷ), 사용자 답 대기:', '사용자 답 대기: E736 (ㄱ)–(ㄷ),')
assert 'E736' in L[k]
open(P, 'w').write('\n'.join(L))
num = oldest.split('|')[1].strip()
open(A, 'a').write('\n## 2장 결과표 ' + num + ' (2026-12-15 HANDOFF 2장에서 그대로 이동, 190c 정리 커밋)\n\n' + oldest + '\n')
print('archived', num)
