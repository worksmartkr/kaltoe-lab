# 칼퇴연구소 운영 코드

Instagram **@worksmart.kr**의 콘텐츠 렌더링, 예약 게시, 댓글 DM 정리본 전달을 관리합니다. 현재 운영 계정은 `work` 하나이며, 기본 경로에서 유료 AI API로 글을 자동 생성하지 않습니다.

- 콘텐츠 미리보기: https://worksmartkr.github.io/kaltoe-lab/preview/redesign/
- 밝은 배경음 5곡: https://worksmartkr.github.io/kaltoe-lab/preview/music/
- 운영 절차와 복구: [OPERATIONS.md](OPERATIONS.md)
- 자산 출처: [branding/ASSET_RIGHTS.md](branding/ASSET_RIGHTS.md)

## 현재 구성

`queue/work/*.json` → 렌더(표지 + 본문 5장 + 안내 1장) → 공개 이미지·정리본 확인 → Instagram 게시 → `content/work/`로 이동합니다. 게시 이력은 `posted.jsonl`에 남깁니다.

2026-12-10 개편: 대기 콘텐츠 69건, 생성 사진 14개, A/C 4개 레이아웃, 12색 조합. 본문은 설명·표·수식·프롬프트 등 실제 내용으로 구성하며 프롬프트의 바꿀 부분을 강조합니다. 과거 게시물의 캡션 첫 줄과 정리본 주소는 유지합니다.

Cloudflare는 매일 **18:50 KST**에 게시 작업을 요청합니다. GitHub의 **18:45 KST** 예약 실행이 보조 역할을 합니다. 실제 노출 시각은 렌더·배포·Instagram 처리 시간에 따라 달라집니다. 두 작업은 같은 동시 실행 잠금을 사용하며, 매일 같은 문안의 **피드·릴스·스토리를 모두 게시**합니다. 오늘 피드가 이미 있으면 그 글의 누락 형식만 복구합니다. 중복 여부는 날짜가 아닌 글·형식별 성공 이력으로 판단하므로, 과거 누락분을 복구해도 오늘 새 글의 릴스가 생략되지 않습니다.

릴스는 자체 합성한 밝은 5곡을 1→2→3→4→5 순환합니다. **릴스 게시 성공 때만 다음 곡으로 이동**합니다. 프롬프트를 읽을 수 있도록 본문 길이에 따라 장당 5.5~9초로 표시합니다. 가요 라이브러리 연동은 설정하지 않았습니다.

## 로컬 검수

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python.exe -m playwright install chromium
.venv/Scripts/python.exe tools/render_review.py
.venv/Scripts/python.exe -m pytest -q
node --test dm-worker/worker.test.js
```

`output/`에는 게시용 JPG, 캡션, 스토리 이미지가 생깁니다. `preview/redesign/`에는 표지와 전체 7장 보기 페이지가 생깁니다. 로컬 검수는 게시하지 않습니다. 릴스는 `python reel.py output/work/<이름>`으로 생성합니다. 시스템 FFmpeg가 없으면 패키지에 포함된 FFmpeg를 사용합니다.

## GitHub 작업

- `validate`: Python/Worker 테스트. 게시하지 않음.
- `preview`: 문안 파일 하나를 렌더·영상으로 만들어 artifact에 저장. 게시하지 않음.
- `check`: 계정·게시 한도·웹훅·최근 게시물을 읽기 전용으로 확인. DM/게시/구독 변경 없음.
- `daily-carousel`: 기본 수동 실행은 미리보기, `publish=true`일 때 실제 게시.
- `recover-missing-formats`: 이미 게시한 글의 누락 릴스·스토리만 복구. 피드는 다시 올리지 않음.
- `post-reel`: 이미 게시한 글의 누락 릴스를 복구. 실제 게시 작업이므로 중복 조회 후 실행.

비밀값은 GitHub Actions Secrets 및 Cloudflare Worker Secrets에만 저장합니다. 공개 저장소에 토큰이나 `.env`를 올리지 마세요. 기본 일일 작업은 `ANTHROPIC_API_KEY`가 필요하지 않습니다.
