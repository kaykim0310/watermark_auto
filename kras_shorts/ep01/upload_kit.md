# 화학물질 위험성평가의 한계 · EP.1 「같은 1L, 같은 위험?」 (영문 자막판)

- 영상: `output/화학물질위험성평가_EP1_같은1L_같은위험_영문자막.mp4` (1080×1920, 60초, −14 LUFS)
- 표지: `output/cover.jpg`
- 내레이션은 한국어, 화면 자막·라벨·엔딩 카드는 영어입니다.

## English title
Same 1L, same risk? Limits of Chemical Risk Assessment EP.1 #shorts

## English description
Pouring vs. spraying: is the exposure the same?

Without workplace measurement data, chemical risk assessment sets the exposure level by daily quantity and volatility (boiling point).
So with 1L of the same substance, pouring and spraying get the same grade.

But real exposure depends on the work method (spraying, stirring, brushing), task duration, distance from the source and enclosure.
- ECETOC TRA sorts tasks into PROC categories (spraying PROC 7, mixing PROC 5, transfer PROC 8a/b)
- ART factors in activity type, energy and distance

So, once more: pouring vs. spraying, is the exposure the same?

📌 Limits of Chemical Risk Assessment series (6 episodes) · Continued in EP.2

## 한국어 제목
같은 1L, 같은 위험? 화학물질 위험성평가의 한계 EP.1 #shorts

## 한국어 설명
붓는 것과 뿌리는 것, 노출이 같을까요?

화학물질 위험성평가는 작업환경측정 결과가 없으면 하루 취급량과 휘발성(끓는점)으로 노출수준을 정합니다.
그래서 같은 물질 1L면 붓든 뿌리든 같은 등급이 나옵니다.

하지만 실제 노출은 작업방식(분무·교반·브러싱), 작업시간, 발생원과의 거리, 밀폐 정도에 따라 달라집니다.
- ECETOC TRA: 작업을 PROC 코드로 나눠 봅니다 (분무 PROC 7, 혼합 PROC 5, 이송 PROC 8a/b 등)
- ART: 활동 유형과 에너지, 거리까지 반영합니다

다시 묻습니다. 붓는 것과 뿌리는 것, 노출이 같을까요?

📌 화학물질 위험성평가의 한계 시리즈 (6편) · 2편에서 계속

## 태그
#ChemicalRiskAssessment #ExposureAssessment #OccupationalHealth #ECETOC #TRA #ART #PROC #SARAAI #위험성평가 #화학물질 #노출평가 #산업보건 #안전보건 #shorts

## 장면 구성
| 시간 | 장면 | 화면 (영문 라벨) |
|---|---|---|
| 0:00 | 훅 | 붓기 → 분무 실사, "Same 1L, same risk?" |
| 0:04 | 평가 방식 | 사무실 → 1L 용기 → Pour/Spray 분할화면, "Same grade!" 도장 |
| 0:17 | 현장은 다르다 | 분무 미스트 · 교반 증기 · 브러싱 증발 |
| 0:27 | 빠진 요소 | 시계 · 거리 · 국소배기, "What goes into the exposure level?" 체크리스트 |
| 0:39 | 해외 방식 | TRA(PROC 7/5/8a·b) · ART(Activity type · Energy · Distance) |
| 0:50 | 정리: SARA | 위험 아이콘(분무·교반·브러싱)을 가리키는 SARA, "Pouring vs. spraying: is the exposure the same?" |
| 0:54 | 엔딩 | SARA "For a safe day today, SARA is with you!" + 로고 카드 |

## 게시 전 확인할 것
- 엔딩 카드 슬로건 "Where risks disappear"는 "위험이 사라지다"를 옮긴 것입니다

## 다시 만들기
`src/` 스크립트 기준 순서: `timing5.py audio .` → `build_base.py` (실사 컷 편집) → `overlay.html`을 `render_ov.js`로 투명 렌더 → `mix.py audio . mix.wav 0 0.3` → ffmpeg로 합성.
