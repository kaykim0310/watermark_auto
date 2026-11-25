# SARA AI 홍보 영상 — 주식회사 힐스

주식회사 힐스(THE HEALSE)의 AI 안전 코디네이터 **SARA AI** 유튜브 홍보 영상(2분 55초)과 제작 소스입니다.
2027년 대·중소기업 안전보건 상생협력사업의 신설 '산업안전 AI 서비스'(최대 80% 지원)를 도입 기회로 소개합니다.

## 완성본 (`output/`)
| 파일 | 설명 |
|---|---|
| `SARA_AI_주식회사힐스_홍보영상.mp4` | 본 영상 · 1920×1080 · 30fps · -14 LUFS(유튜브 표준 음량) |
| `thumbnail.jpg` | 유튜브 썸네일 1280×720 |
| `subtitles_ko.srt` | 한국어 자막 (나레이션과 싱크) |
| `youtube_upload.md` | 제목 후보 · 설명란(챕터·연락처 포함) · 태그 · 업로드 팁 |

## 영상 구성
| 시간 | 장면 |
|---|---|
| 00:00 | SARA AI 로고 — 주식회사 힐스가 만든 AI 안전 코디네이터 |
| 00:07 | "위험" 글자가 흩어지고 새싹 — 위험이 사라지다 |
| 00:11 | 문제: TBM·위험성평가·개선기록이 따로 노는 현실 |
| 00:25 | STEP 1 음성 TBM → 위험요인 자동 수집 |
| 00:42 | STEP 2~3 관리자 선별 → AI 위험성평가 → 개선활동 |
| 00:55 | 상시 위험성평가 루프 |
| 01:07 | 2027 산업안전 AI 서비스: 최대 80%, 컨소시엄당 1억 원, 지원 유형 2가지 |
| 01:35 | 구독료 지원 요건 4가지 ↔ SARA AI 대응, 사용증빙 |
| 02:10 | "SARA AI는 판단을 대신하지 않습니다" |
| 02:26 | 지원기간 · CTA · 소유권(주식회사 힐스) · 연락처 |
| 02:48 | HealSE 홈페이지 메시지 — Understanding Today. Improving Tomorrow. · www.ihealse.com |

연락처: T. 055-252-8820 · ihealse@ihealse.com · www.ihealse.com · sara.ihealse.com
SARA AI의 소유권 및 모든 권리는 주식회사 힐스에 있습니다.

## 유튜브 쇼츠 (`output/shorts/`)
| 파일 | 설명 |
|---|---|
| `SARA_AI_쇼츠.mp4` | 세로 1080×1920 · 56초 · 자막 화면 삽입 · -14 LUFS |
| `shorts_upload.md` | 쇼츠 제목 · 설명란 · 해시태그 · 업로드 팁 |

구성: 훅(중소기업 위험성평가 AI 도입 비용 최대 80%) → SARA AI 로고(주식회사 힐스) → 음성 TBM → 관리자 선별·AI 위험성평가·개선 → 지원기간·연락처 → "위험이 사라지다"
소스: `project/shorts_body.html`, `project/shorts.js`, `project/shorts_timing.py` (나레이션 1.08배속 `audio/s_*.mp3`)
```bash
python3 shorts_timing.py ../audio . && python3 build_shorts.py
W=1080 H=1920 PAGE=shorts.html node render.js 0 1700 shorts.mp4
python3 mix.py ../audio shorts_mix shorts.wav 151.36 0.25
```

## 제작 방식 (참고용)
- **나레이션**: ElevenLabs v4 (Higgsfield 경유), 장면별 클립 → `audio/` (`v2_*`·`v3_*` = 수정본)
- **배경음악**: ElevenLabs Music v2.5 (인스트루멘털) → `audio/bgm.mp3`
- **현장 사진**: AI 생성 이미지 4장(4K 업스케일) → `project/assets/`
- **로고**: SARA AI, THE HEALSE(금장·네이비·가로형) 제공 이미지
- **모션그래픽**: HTML/CSS + GSAP 타임라인을 Playwright로 프레임 단위 렌더링 → ffmpeg 인코딩
- **효과음**: 파이썬으로 직접 합성(무저작권), 나레이션 구간 자동 덕킹

### 다시 렌더링하려면 (개발자용)
```bash
cd project && npm install                     # gsap, pretendard, lucide-static
python3 timing_v2.py ../audio .               # 장면 순서·타이밍 계산
python3 -m http.server 8765 --bind 127.0.0.1 &
node preview.js shots 5 50 100                # 특정 시점 미리보기 JPG
node render.js 0 5261 video.mp4               # 전체 프레임 렌더 (30fps)
python3 mix.py ../audio . mix.wav 32.67       # 사운드 믹스 (음악 시작 오프셋)
ffmpeg -i video.mp4 -i mix.wav -c:v copy -c:a aac -b:a 256k final.mp4
```
장면 순서는 `project/timing_v2.py`, 화면은 `project/index.html`, 애니메이션은 `project/main.js`에서 수정합니다.
