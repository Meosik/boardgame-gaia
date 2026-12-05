# 169r-fedroundkeep-toggle-baltaks — 완료

169 재실행(사용자 2026-12-05 「그대로 해」): 169는 교사 seed = 판 seed(문자열) + k에서 TypeError로 0판 실패 → 444b631에서 teacher_seed(seed, k) 수정(k 0 = 판 seed 그대로, k>0 = '<seed>+k<k>'). 설계 · 읽는 법은 169 그대로(E590): 161 발타크 90행 장면(wide) 시작 상태를 기록 판에서 되살리고 같은 교사(…_qicore, 비교 4, 시계 없음 = 결정적, 직렬, fed_queue_wide 켬)가 fed_round_keep만 끔/켬으로 이어 둠, k 0–2. 좌석의 첫 연방 결성(또는 4R 시작)까지 좌석 차례마다 수 · 라운드 큐 · 연방 큐 메모리 · 연방 큐 비교/이김 기록. 읽는 법: k마다 끔/켬 수가 처음 갈리는 차례와 그때 두 큐 내용. ① 켬에서 연방 결성이 라운드 큐 안 자기 순서로 밀리고(끔은 연방 큐가 끼어들어 먼저 결성) 그 차례 전까지 수가 같으면 「fed_round_keep이 166의 순서를 고르게 함」 확인 ② k 모두 끔/켬 같으면 「시계 없음 · 직렬에서는 효과 미관측, 165 · 166 차이의 원인은 미확정」까지만(60초 · 병렬 조건 효과는 배제 못 함) ③ 첫 갈림이 연방 큐와 무관한 차례면 표시만. 성능(충전) 비교는 그다음. 깨끗하고 ①이거나 해가 없으면(오류 0, 선언 앞 이상한 수 없음) `…_qicore_fedround`로 한 판(163 판 설정) 큐(E590 (4)). 관찰, 채택 판정 아님. 168r 다음. 예상 30–60분, 제한 3시간.

종료 코드 0

```
161 90 R2 BalTaks ['wide'] narrow [] {'moves=resources': ['mine@-5,-2', 'station@-5,-2', 'declare']}
finished 161 90 keep 1 0 
finished 161 90 keep 0 2 
finished 161 90 keep 0 0 
finished 161 90 keep 0 1 
finished 161 90 keep 1 2 
finished 161 90 keep 1 1 
161 90 k 0 | first federation {'off': (3, 131), 'on': (3, 125)} | charges to R4 off None on None
   first different turn index 7:
    off R3 decision 126 move GaiaformerToQic
        round_queue_before ['GaiaformerToQic', 'RebellionGainTechTile', 'FormFederation', 'Upgrade ResearchLab -6,1', 'ResearchAdvance', 'QicToOre', 'Upgrade ResearchLab -8,1', 'PowerAction 5', 'ResearchAdvance'] (fed False)
        fed_queue_before None
    on  R3 decision 125 move FormFederation
        round_queue_before ['FormFederation', 'GaiaformerToQic', 'RebellionGainTechTile', 'ResearchAdvance', 'Upgrade ResearchLab -6,1', 'QicToOre', 'Upgrade ResearchLab -8,1', 'ExploreSpaceship', 'PowerAction 5', 'ResearchAdvance'] (fed False)
        fed_queue_before None
161 90 k 1 | first federation {'off': (3, 131), 'on': (3, 125)} | charges to R4 off None on None
   first different turn index 7:
    off R3 decision 126 move GaiaformerToQic
        round_queue_before ['GaiaformerToQic', 'RebellionGainTechTile', 'FormFederation', 'Upgrade ResearchLab -6,1', 'ResearchAdvance', 'QicToOre', 'Upgrade ResearchLab -8,1', 'PowerAction 5', 'ResearchAdvance'] (fed False)
        fed_queue_before None
    on  R3 decision 125 move FormFederation
        round_queue_before ['FormFederation', 'GaiaformerToQic', 'RebellionGainTechTile', 'ResearchAdvance', 'Upgrade ResearchLab -6,1', 'QicToOre', 'Upgrade ResearchLab -8,1', 'ExploreSpaceship', 'PowerAction 5', 'ResearchAdvance'] (fed False)
        fed_queue_before None
161 90 k 2 | first federation {'off': (3, 125), 'on': (3, 125)} | charges to R4 off None on None
   moves of the seat: same
k where moves differ before the first federation: 2 of 3
```

지표

```json
{
 "errors": 0,
 "rows": [
  {
   "game": "161",
   "row": 90,
   "faction": "BalTaks",
   "keep": 0,
   "k": 0,
   "turns": [
    {
     "round": 2,
     "decision": 90,
     "move": "RebellionGainTechTile",
     "seconds": 25.5,
     "round_queue_before": null,
     "round_queue_fed": null,
     "fed_queue_before": "None",
     "round_queue_after": [
      "AcademyQicAction",
      "GaiaformerToQic"
     ],
     "compared": true,
     "won": false,
     "won_steps": null
    },
    {
     "round": 2,
     "decision": 95,
     "move": "AcademyQicAction",
     "seconds": 0.7,
     "round_queue_before": [
      "AcademyQicAction",
      "GaiaformerToQic"
     ],
     "round_queue_fed": false,
     "fed_queue_before": "None",
     "round_queue_after": [
      "GaiaformerToQic"
     ],
     "compared": false,
     "won": false,
     "won_steps": null
    },
    {
     "round": 2,
     "decision": 100,
     "move": "GaiaformerToQic",
     "seconds": 26.8,
     "round_queue_before": [
      "GaiaformerToQic"
     ],
     "round_queue_fed": false,
     "fed_queue_before": "None",
     "round_queue_after": null,
     "compared": true,
     "won": false,
     "won_steps": null
    },
    {
     "round": 2,
     "decision": 101,
     "move": "Pass",
     "seconds": 28.4,
     "round_queue_before": null,
     "round_queue_fed": null,
     "fed_queue_before": "None",
     "round_queue_after": null,
     "compared": true,
     "won": false,
     "won_steps": null
    },
    {
     "round": 3,
     "decision": 107,
     "move": "RebellionFreeTradingStation -6,1",
     "seconds": 41.6,
     "round_queue_before": null,
     "round_queue_fed": null,
     "fed_queue_before": "None",
     "round_queue_after": [
      "RoundBoosterTerraformBuild -4,0",
      "Upgrade TradingStation -8,1",
      "GaiaformerToQic",
      "RebellionGainTechTile",
      "FormFederation",
      "Upgrade ResearchLab -6,1",
      "ResearchAdvance",
      "QicToOre",
      "Upgrade ResearchLab -8,1",
      "PowerAction 5",
      "ResearchAdvance"
     ],
     "compared": true,
     "won": false,
     "won_steps": null
    },
    {
     "round": 3,
     "decision": 113,
     "move": "RoundBoosterTerraformBuild -4,0",
     "seconds": 4.5,
     "round_queue_before": [
      "RoundBoosterTerraformBuild -4,0",
      "Upgrade TradingStation -8,1",
      "GaiaformerToQic",
      "RebellionGainTechTile",
      "FormFederation",
      "Upgrade ResearchLab -6,1",
      "ResearchAdvance",
      "QicToOre",
      "Upgrade ResearchLab -8,1",
      "PowerAction 5",
      "ResearchAdvance"
     ],
     "round_queue_fed": false,
     "fed_queue_before": "None",
     "round_queue_after": [
      "Upgrade TradingStation -8,1",
      "GaiaformerToQic",
      "RebellionGainTechTile",
      "FormFederation",
      "Upgrade ResearchLab -6,1",
      "ResearchAdvance",
      "QicToOre",
      "Upgrade ResearchLab -8,1",
      "PowerAction 5",
      "ResearchAdvance"
     ],
     "compared": false,
     "won": fal
```

<sub>agentmaco · 커밋 8147a13c · 2026-12-05T19:51:17+09:00 → 2026-12-05T20:04:51+09:00</sub>
