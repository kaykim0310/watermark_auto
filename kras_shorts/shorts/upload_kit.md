# SARA AI 시연 쇼츠 3편 · 유튜브 업로드용 문구

롱폼 「그 점수, 현장의 위험을 말해주나요?」의 시연 부분(4:37~6:15)을 세로 화면(1080×1920)으로 다시 짠 쇼츠입니다.
한국어 음성, 영어 자막(화면에 포함), 글꼴은 나눔스퀘어OTF입니다. 화면 속 회사명·이름·날짜는 시연용 예시입니다.

| 편 | 파일 | 길이 | 내용 |
|---|---|---|---|
| 1 | `output/SARA_쇼츠1_아침TBM_5분회의록.mp4` | 40초 | 말로 하는 TBM → AI가 위험요인 정리 → 보호구 체크·서명 → 회의록 |
| 2 | `output/SARA_쇼츠2_현장조사앱.mp4` | 32초 | 사진·음성 기록 → 공정별 자동 분류 → 근로자 의견 익명 기록 → 보고서 |
| 3 | `output/SARA_쇼츠3_AI위험성평가_서류까지.mp4` | 51초 | 사진 분석 → 등급 자동 계산 → 감소대책 순서 → 실행계획·위험지도 → 규정·계획서 |

## 1편
- 제목: 아침 5분이면 TBM 회의록 끝? SARA AI 시연 #shorts
- English title: Safety meeting record in 5 minutes? SARA AI demo #shorts
- 설명: 반장님이 평소처럼 말하면 말이 글이 되고, AI가 위험요인을 골라 위험성평가표에 넣어줍니다. 보호구 체크와 서명까지 끝나면 회의록 완성!
- 해시태그: #TBM #위험성평가 #안전보건 #SARAAI #힐스

## 2편
- 제목: 점수표가 놓친 것, 현장조사 앱으로 기록하기 | SARA AI 시연 #shorts
- English title: What your score misses: SARA AI site survey demo #shorts
- 설명: 장갑 하나 잘못 고르면, 평가는 무의미합니다. 사진과 음성으로 증거를 모으고, 근로자의 한마디는 익명으로 남깁니다.
- 해시태그: #현장조사 #위험성평가 #안전관리자 #SARAAI #힐스

## 3편
- 제목: 결과가 전부 '중간'이면 무엇부터? AI 위험성평가 시연 #shorts
- English title: Everything “medium”? See what comes first with SARA AI #shorts
- 설명: 사진에서 위험요인을 찾고, 등급을 계산하고, 감소대책과 위험지도, 실시규정까지. AI는 제안만 하고, 마지막 확인은 꼭 사람이 합니다.
- 해시태그: #위험성평가 #화학물질 #감소대책 #SARAAI #힐스

모든 편의 설명 마지막 줄: 문의 주식회사 힐스 055-252-8820 · sara.ihealse.com

## 다시 만들 때
`src/plan.py`(편별 구성) → `src/make.sh 1 2 3`. 앱 화면은 롱폼의 `overlay.html`을 그대로 쓰고, 세로 배치만 `vertical.css`와 `vertical.js`가 정합니다. 새로 생성한 장면이 없어 힉스필드 크레딧은 들지 않습니다.
