# 운영 및 복구

## 기준 파일

- 대기 문안: `queue/work/`; 게시된 문안: `content/work/`; 성공 이력: `posted.jsonl`.
- 새 디자인: `editorial.py`, `branding/editorial/plan.json`, 게시물별 `art_direction`.
- 렌더·정리본: `render.py`, `pages.py`. 정리본 주소는 캡션의 첫 유효 줄을 NFC 정규화한 SHA1 앞 10자리이다. **게시 후 캡션 첫 줄을 바꾸지 않는다.**
- 음악: `branding/music/01.m4a`~`05.m4a`, 목록 `tracks.json`, 자체 합성 원본 알고리즘 `music.py`.
- DM Worker: `dm-worker/worker.js`, 설정 `wrangler.jsonc`. 운영 URL https://polished-smoke-95d2.worksmart-kr.workers.dev

## 확인된 범위 (2026-12-10)

- 69건 483장 전체 렌더 및 레이아웃 검사 통과. 설명의 모든 앱 동작을 실제 Office에서 실행해 본 것은 아니다.
- Python 16개, Worker 9개 회귀 테스트 통과.
- 계정 확인, 게시 한도 조회, comments/messages 웹훅 구독, 최근 미디어 조회 성공.
- 사용자가 다른 Instagram 계정에서 댓글을 남겨 **DM과 정리본 링크 실제 도착을 확인**했다.
- 009 피드는 실제 API 게시 시각(2026-12-09 20:35 KST)과 ID를 확인해 대기열에서 보관함으로 정리했다.
- 프로필은 사용자가 승인한 매거진 로고가 `branding/profile/kaltoe-magazine-20261210.png`에 있다. 업로드 권한 문제로 이 시점에는 인스타에 적용하지 않았고 사용자의 다운로드 폴더에 전달했다.

## 게시 실패 복구

API 응답 오류가 나더라도 게시가 실제 완료됐을 수 있다. 이 경우 최근 미디어를 재조회해 성공을 확인한다. 조회 자체가 실패하면 게시를 중단한다. 같은 글을 반복 게시하지 않는다. 2026-12-11부터 매일 피드·릴스·스토리를 모두 게시한다. 수동 복구와 당일 새 글은 다른 문안이므로 서로의 릴스를 생략하지 않는다. 당일 피드가 이미 있으면 같은 문안의 누락 형식만 복구한다.

피드 성공 후 릴스·스토리 중 하나가 실패해도 다른 형식은 시도한다. 피드 문안은 보관하고 `reel_pending/work/<이름>.json` 또는 `story_pending/work/<이름>.json`에 누락을 남기며 Actions를 실패로 표시한다. `recover-missing-formats` 작업에 `content/work/<이름>.json`을 넣으면 누락된 형식만 복구한다. 성공 이력이 있는 형식은 재게시하지 않는다. 스토리는 게시 전 컨테이너 ID를 저장하고, 응답 오류 시 그 컨테이너 상태를 확인한다. PUBLISHED가 확인되면 중복 없이 성공 처리하며, 미디어 ID를 받지 못했다면 null과 확인된 컨테이너 ID를 기록한다. 조회 실패나 알 수 없는 상태는 새 스토리를 만들지 않고 중단한다. 오류 코드 4/2207051(활동 제한)이 계속되면 반복 실행하지 말고 Instagram 계정 상태를 확인하고 충분한 시간을 둔 뒤 재시도한다. 플랫폼 제한 해제는 이 코드가 보장하지 않는다.

2026-12-09 기록에는 영상 생성 성공 후 `media_publish` 403이 반환됐다. 실제 피드는 올라갔지만 기존 코드가 중단해 릴스 단계에 도달하지 못한 사례였다. 게시 성공 재조회, 실패 종료 코드, 누락 이력, 공유 잠금으로 이 경로를 수정했다.

## 자격 증명

GitHub 저장소: `worksmartkr/kaltoe-lab`. Actions Secrets: `IG_WORK_USER_ID`, `IG_WORK_TOKEN`. GitHub 기본 `GITHUB_TOKEN`은 이미지 저장과 Pages 빌드 요청에 사용한다.

Worker Secrets: `IG_TOKEN`, `IG_USER_ID`는 공개 ID 변수, `APP_SECRET`, `VERIFY_TOKEN`, `GH_DISPATCH_TOKEN`. 토큰 만료·권한 철회 시 `check`와 실행 로그로 확인하고, 갱신 토큰을 GitHub와 Worker 양쪽에 반영한다. 이 저장소는 Instagram 인증 토큰의 자동 재발급을 보장하지 않는다. 비밀값을 로그·문서·채팅에 출력하지 않는다.

Cloudflare 배포: `cd dm-worker` 후 `npx wrangler@4.172.1 deploy`. `keep_vars`로 기존 비밀값을 유지한다. Worker health GET은 200, 서명 없는 webhook POST는 401이어야 한다. 2026-12-10 배포 버전: `04241f37-5214-438a-908c-1fc225b5b7d6`. 이전 운영 버전: `cf957441-5f54-4af2-9f6b-311f36a63102`.

## 콘텐츠 보충

69건이 소진되기 전에 새 문안을 검수해 queue에 넣는다. 캡션 첫 줄은 다른 게시물과 중복되지 않게 작성한다. 파일명은 게시 순서다. 새 글은 기존 이미지를 무조건 반복하지 말고 주제·헤드라인·레이아웃을 함께 검수한다. `tools/batch_*.py`는 기존 대기/게시 문안을 덮어쓰지 않는다. `tools/redesign_queue.py`는 최초 개편용이므로 일반 운영 중 재실행하지 않는다.

실제 게시와 미리보기는 구분한다. 채팅의 Codex가 상시 실행되는 것이 아니라 GitHub/Cloudflare가 등록된 예약 작업을 실행한다.
