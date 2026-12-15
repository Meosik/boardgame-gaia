# 191-prefilter-s207-timing — 완료

사용자 12-15 「그렇게 수정해. 모든 종족이 적용되게」(E738): prefilter(ec7f3fd) — 금지 · 가지치기 · 위성 더 많은 연방을 점수 매기기 전에 뺌. 190c step 207(엠바스 R5, 후보 13,087, 기록 313초 = root_rank 131.8 + 계획 탐색 181, 고른 수 광산 Build 2,-2)을 새 코드로 explain_decision 재생. 같은 엔진 복사본 재사용(엔진 변경 없음). 사전 등록: ① 결정 시간(time real)이 기록 313초보다 크게 줄었나(목표 60초 이하) ② 고른 수가 Build 2,-2와 같은가(계획 기억 없이 시작하므로 다르면 이유 확인, 판정 아님) ③ 루트 순위에서 prefilter 사유로 막힌 후보 수. 오류 · 'No eligible' 이면 실패. 예상 ≈5–15분, 제한 1시간.

종료 코드 0

```
seed quartet-c-75715 · 결정 207 · 5라운드 · 좌석 2 Ambas (A팔, teacher_patches:teacher_current)
VP 4 · 후보 13087개
실제로 둔 수: [10] Build {"coord":"2,-2"}
지금 다시 고른 수: [9] Build {"coord":"1,-6"}  ← 다름 (실제 판의 계획 기억이 없어서일 수 있음)

기본 순위 (한 수 앞 점수, 상위 8개)
★ [10]     2.45  Build {"coord":"2,-2"}
            └ native faction preview: paid state delta + explicit soft opportunity terms; mine that links our buildings for a federati
  [13057]     0.00  Pass {"booster_id":2}
            └ native faction preview: paid state delta + explicit soft opportunity terms
  [13084]    -0.22  TwilightRangeBuild {"coord":"6,-1"}
            └ native faction preview: paid state delta + explicit soft opportunity terms
  [13059]    -0.80  Pass {"booster_id":8}
            └ native faction preview: paid state delta + explicit soft opportunity terms
  [13032]    -2.12  FreeAction {"kind":"OreToCredit","count":1}
            └ native faction preview: paid state delta + explicit soft opportunity terms
  [13058]    -4.13  Pass {"booster_id":4}
            └ native faction preview: paid state delta + explicit soft opportunity terms
  [13033]    -4.23  FreeAction {"kind":"OreToCredit","count":2}
            └ native faction preview: paid state delta + explicit soft opportunity terms
  [0]    -4.69  Build {"coord":"-2,3"}
            └ native faction preview: paid state delta + explicit soft opportunity terms
 ◆[9]    -9.01  Build {"coord":"1,-6"}  (지금 다시 고른 수, 순위 밖)

비교한 계획 4개 (선택: fed-seed@1,-6)
  current-choice            68.87  완료  첫 수 [10] Build {"coord":"2,-2"}
  fed-queue                 72.99  완료  첫 수 [9] Build {"coord":"1,-6"}
  root-13057                70.82  완료  첫 수 [13057] Pass {"booster_id":2}
  fed-seed@1,-6             76.65  완료  첫 수 [9] Build {"coord":"1,-6"}

★ 실제로 둔 수  ◆ 지금 다시 고른 수

real	6m43.100s
user	6m43.298s
sys	0m0.975s
```

<sub>agentmaco · 커밋 7d149196 · 2026-12-15T21:16:43+09:00 → 2026-12-15T21:23:27+09:00</sub>
