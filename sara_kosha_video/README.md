# SARA AI 홍보 영상 — 주식회사 힐스

주식회사 힐스(THE HEALSE)의 AI 안전 코디네이터 **SARA AI**를 소개하는 유튜브 홍보 영상(2분 22초)과 쇼츠(50초), 제작 소스입니다.
SARA AI만 홍보하는 버전이며, 안전보건공단 상생협력사업 관련 내용은 넣지 않았습니다. 시나리오는 `scenario_sara_only.md`에 있습니다.

## 완성본 (`output/`)
| 파일 | 설명 |
|---|---|
| `SARA_AI_주식회사힐스_홍보영상.mp4` | 본 영상 · 1920×1080 · 30fps · 2분 22초 · -14 LUFS(유튜브 표준 음량) |
| `thumbnail.jpg` | 유튜브 썸네일 1280×720 ("말로 하는 TBM이 위험성평가가 된다") |
| `subtitles_ko.srt` | 한국어 자막 (나레이션과 싱크) |
| `youtube_upload.md` | 제목 후보 · 설명란(챕터·연락처 포함) · 태그 · 업로드 팁 |
| `shorts/SARA_AI_쇼츠.mp4` | 세로 1080×1920 · 50초 · 자막 화면 삽입 · -14 LUFS |
| `shorts/shorts_upload.md` | 쇼츠 제목 · 설명란 · 해시태그 · 업로드 팁 |
| `이전버전_상생협력/` | 이전 버전(2027 상생협력사업 지원 내용 포함) 영상·썸네일·자막·업로드 문구 보관본 |

## 영상 구성 (본편)
| 시간 | 장면 |
|---|---|
| 00:00 | SARA AI 로고 — 주식회사 힐스가 만든 AI 안전 코디네이터 |
| 00:07 | "위험" 글자가 흩어지고 새싹 — 위험이 사라지다 |
| 00:11 | 현장의 현실: TBM·위험성평가·개선기록이 따로 노는 중소기업 |
| 00:25 | STEP 1 음성 TBM → 위험요인 자동 수집 |
| 00:42 | STEP 2~3 관리자 선별 → AI 위험성평가 → 개선활동 |
| 00:55 | 상시 위험성평가 루프 |
| 01:07 | 위험성평가의 핵심 4가지, SARA AI 하나로 |
| 01:30 | 모든 기록이 한곳에 (TBM 달력 · 이력) |
| 01:40 | "SARA AI는 판단을 대신하지 않습니다" |
| 01:56 | 시작하기 — 말 한마디로 시작하는 위험성평가 |
| 02:05 | 소유권(주식회사 힐스) · 연락처 |
| 02:15 | HealSE 홈페이지 메시지 — Understanding Today. Improving Tomorrow. · www.ihealse.com |

## 쇼츠 구성
훅("아직도 TBM 따로, 위험성평가 따로 하시나요?") → SARA AI 로고(주식회사 힐스) → 음성 TBM → 관리자 선별·AI 위험성평가·개선 → 시작하기·연락처 → "위험이 사라지다"

연락처: T. 055-252-8820 · ihealse@ihealse.com · www.ihealse.com · sara.ihealse.com
SARA AI의 소유권 및 모든 권리는 주식회사 힐스에 있습니다.

## 제작 방식 (참고용)
- **나레이션**: ElevenLabs v4 (Higgsfield 경유), 장면별 클립 → `audio/` (`v4_*` = 단독 홍보판에서 새로 녹음, `s_*` = 쇼츠용 1.08배속)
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
node render.js 0 4277 video.mp4               # 전체 프레임 렌더 (30fps)
DUMP_SFX=sfx.json node preview.js tmp 1       # 효과음 큐 내보내기
python3 mix.py ../audio . mix.wav 65.35       # 사운드 믹스 (음악 시작 오프셋: 음악 끝과 영상 끝을 맞춤)
ffmpeg -i video.mp4 -i mix.wav -c:v copy -c:a aac -b:a 256k final.mp4
python3 gen_srt.py ../audio . subtitles_ko.srt

# 쇼츠
python3 shorts_timing.py ../audio . && python3 build_shorts.py
W=1080 H=1920 PAGE=shorts.html node render.js 0 1507 shorts.mp4
W=1080 H=1920 PAGE=shorts.html DUMP_SFX=shorts_mix/sfx.json node preview.js tmp 1
python3 mix.py ../audio shorts_mix shorts.wav 157.75 0.25
```
장면 순서는 `project/timing_v2.py`, 화면은 `project/index.html`, 애니메이션은 `project/main.js`에서 수정합니다.
이전 버전(상생협력사업 포함)의 소스는 git 기록(커밋 `614b836`)에 남아 있습니다.
