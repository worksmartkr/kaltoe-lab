"""렌더된 캐러셀을 Instagram에 게시 (Instagram API with Instagram Login).

Instagram API는 이미지를 '공개 URL'로만 받습니다. 그래서:
  1) 이미지를 공개 저장소에 올리고 (기본: 공개 GitHub 저장소 → raw URL)
  2) 각 URL로 캐러셀 아이템 컨테이너 생성
  3) CAROUSEL 컨테이너 생성 → media_publish

사용:
  python publish.py output/work/20261125_엑셀-단축키
  python publish.py output/work/20261125_엑셀-단축키 --dry-run

.env:
  IG_WORK_USER_ID=...   IG_WORK_TOKEN=...      (계정 키 대문자)
  IMAGE_REPO_DIR=C:/path/to/public-image-repo  (로컬 clone 경로)
  IMAGE_BASE_URL=https://raw.githubusercontent.com/<user>/<repo>/main
"""
import argparse, datetime, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
_TOK = os.getenv("IG_WORK_TOKEN", "")
# IGAA… 로 시작하면 인스타 로그인 토큰 → graph.instagram.com, 아니면 페이스북 로그인 토큰 → graph.facebook.com
API = os.getenv("IG_API_BASE") or ("https://graph.instagram.com/v25.0" if _TOK.startswith("IG")
                                   else "https://graph.facebook.com/v25.0")


def creds(key):
    uid, tok = os.getenv(f"IG_{key.upper()}_USER_ID"), os.getenv(f"IG_{key.upper()}_TOKEN")
    if not (uid and tok):
        sys.exit(f".env에 IG_{key.upper()}_USER_ID / IG_{key.upper()}_TOKEN 설정 필요")
    return uid, tok


def host_images(folder: Path, key: str):
    repo = Path(os.environ["IMAGE_REPO_DIR"])
    base = os.environ["IMAGE_BASE_URL"].rstrip("/")
    imgs = sorted(folder.glob("*.jpg"))
    files = imgs + list(folder.glob("reel.mp4")) + list(folder.glob("story.jpeg"))
    digest = hashlib.sha256()
    for f in files:
        digest.update(f.name.encode())
        digest.update(f.read_bytes())
    # A new video/music revision gets a new URL, avoiding stale Pages/CDN audio.
    rel = Path("images") / key / folder.name / digest.hexdigest()[:12]
    dst = repo / rel
    dst.mkdir(parents=True, exist_ok=True)
    for f in files:
        shutil.copy2(f, dst / f.name)
    paths = [rel.as_posix()]
    from pages import slug_for
    page = Path("p") / slug_for((folder / "caption.txt").read_text(encoding="utf-8"))
    if (repo / page).exists():
        paths.append(page.as_posix())
    subprocess.run(["git", "-C", str(repo), "add", "--", *paths], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-m", f"add {rel.as_posix()}"], check=False)
    subprocess.run(["git", "-C", str(repo), "push"], check=True)
    gh_tok, gh_repo = os.getenv("GITHUB_TOKEN"), os.getenv("GITHUB_REPOSITORY")
    if gh_tok and gh_repo:  # GitHub Pages 재배포 요청 (봇 push는 자동 배포가 안 될 수 있음)
        r = requests.post(f"https://api.github.com/repos/{gh_repo}/pages/builds",
                          headers={"Authorization": f"Bearer {gh_tok}", "Accept": "application/vnd.github+json"}, timeout=30)
        print("Pages 빌드 요청:", r.status_code)
    urls = [f"{base}/{rel.as_posix()}/{f.name}" for f in imgs]
    if (folder / "reel.mp4").exists():
        urls.append(f"{base}/{rel.as_posix()}/reel.mp4")
    wait = list(urls)
    if (folder / "story.jpeg").exists():
        wait.append(f"{base}/{rel.as_posix()}/story.jpeg")
    wait.append(f"{base}/{page.as_posix()}/")
    for u in wait:  # GitHub Pages 배포 대기 (보통 1~2분)
        for _ in range(100):
            if requests.head(u, timeout=10).status_code == 200:
                break
            time.sleep(3)
        else:
            sys.exit("공개 이미지/정리본 배포 대기 시간 초과 — 게시하지 않음")
    return urls


def post(path, tok, **data):
    r = requests.post(f"{API}/{path}", data={**data, "access_token": tok}, timeout=60)
    if not r.ok:
        error = r.json().get("error", {})
        sys.exit(f"API 오류 HTTP {r.status_code}, code={error.get('code')}, subcode={error.get('error_subcode')}")
    return r.json()


def wait_ready(cid, tok, tries=30):
    for _ in range(tries):
        response = requests.get(f"{API}/{cid}", params={"fields": "status_code", "access_token": tok}, timeout=30)
        if not response.ok:
            sys.exit(f"컨테이너 조회 실패 HTTP {response.status_code}")
        r = response.json()
        if r.get("status_code") == "FINISHED":
            return
        if r.get("status_code") == "ERROR":
            sys.exit("인스타 미디어 컨테이너 처리 실패")
        time.sleep(3)
    sys.exit("미디어 컨테이너 준비 시간 초과 — 게시하지 않음")


def publish_reel_only(folder):
    """이미 캐러셀을 올린 게시물의 릴스만 따로 올릴 때"""
    folder = Path(folder)
    key = folder.parent.name
    caption = (folder / "caption.txt").read_text(encoding="utf-8")
    uid, tok = creds(key)
    if posted_record(key, folder.name, "reel"):
        print("성공 이력이 있는 릴스 — 건너뜀")
        clear_pending_reel(key, folder.name)
        return
    if find_posted(uid, tok, caption, "REELS"):
        print("이미 게시된 릴스 — 업로드 없이 종료")
        clear_pending_reel(key, folder.name)
        return
    urls = host_images(folder, key)
    if not urls[-1].endswith(".mp4"):
        sys.exit("reel.mp4 없음 — 먼저 python reel.py 실행")
    try:
        publish_reel(uid, tok, key, folder.name, urls[-1], caption)
    except (SystemExit, requests.RequestException) as exc:
        mark_pending_reel(key, folder.name, exc)
        raise


def find_posted(uid, tok, caption, kind=None):
    """캡션 첫 줄이 같은 최근 게시물 찾기 (kind: FEED / REELS / None)"""
    first = caption.strip().split("\n")[0].strip()
    response = requests.get(f"{API}/{uid}/media", params={"fields": "id,caption,media_product_type", "limit": 100,
                                                         "access_token": tok}, timeout=30)
    if not response.ok:
        sys.exit(f"중복 조회 실패 HTTP {response.status_code} — 게시하지 않음")
    payload = response.json()
    if not isinstance(payload.get("data"), list):
        sys.exit("중복 조회 응답 형식 오류 — 게시하지 않음")
    data = payload["data"]
    return next((m for m in data if (m.get("caption") or "").strip().split("\n")[0].strip() == first
                 and (kind is None or m.get("media_product_type") == kind)), None)


def publish_checked(uid, tok, cid, caption, kind):
    """media_publish 가 오류를 돌려줘도 실제로 올라갔으면 성공으로 처리 (2026-12 인스타 가짜 403 대응)"""
    try:
        return post(f"{uid}/media_publish", tok, creation_id=cid)["id"]
    except (SystemExit, requests.RequestException) as e:
        time.sleep(10)
        m = find_posted(uid, tok, caption, kind)
        if m:
            print(f"게시 응답은 오류였지만 실제로 올라감 → 성공 처리 ({kind} {m['id']})")
            return m["id"]
        raise e


def publish(folder, dry=False):
    folder = Path(folder)
    key = folder.parent.name
    imgs = sorted(folder.glob("*.jpg"))
    if not 2 <= len(imgs) <= 10:
        sys.exit(f"캐러셀은 2~10장이어야 해요 (현재 {len(imgs)}장)")
    caption = (folder / "caption.txt").read_text(encoding="utf-8")
    if dry:
        print(f"[dry-run] {key}: {len(imgs)}장\n{caption}")
        return
    uid, tok = creds(key)
    # 이미 올라간 글이면 다시 올리지 않음 (run_daily 가 다음 글로 넘어감)
    dup = find_posted(uid, tok, caption, "FEED")
    if dup:
        print(f"이미 게시된 글 — 건너뜀 (media_id={dup['id']})")
        log_post(key, folder.name, dup["id"], "carousel")
        result = publish_extras_only(folder)
        return result or "dup"
    if not all((folder / name).exists() for name in ("reel.mp4", "story.jpeg")):
        sys.exit("릴스/스토리 파일 누락 — 세 형식을 모두 생성한 뒤 게시하세요")
    urls = host_images(folder, key)
    reel_url = urls.pop() if urls[-1].endswith(".mp4") else None
    children = []
    for u in urls:
        c = post(f"{uid}/media", tok, image_url=u, is_carousel_item="true")["id"]
        wait_ready(c, tok)
        children.append(c)
    car = post(f"{uid}/media", tok, media_type="CAROUSEL", children=",".join(children), caption=caption)["id"]
    wait_ready(car, tok)
    media_id = publish_checked(uid, tok, car, caption, "FEED")
    log_post(key, folder.name, media_id, "carousel")
    print(f"게시 완료: {key} media_id={media_id}")
    first_comment(media_id, tok)
    return publish_extras(folder, uid, tok, urls[0].rsplit("/", 1)[0], reel_url, caption)


def posted_record(key, name, kind):
    path = ROOT / "posted.jsonl"
    if path.exists():
        for line in reversed(path.read_text(encoding="utf-8").splitlines()):
            if line.strip():
                record = json.loads(line)
                if (record.get("account"), record.get("folder"), record.get("type")) == (key, name, kind):
                    return record
    return None


def publish_extras_only(folder):
    """Recover only missing formats of an already published feed item."""
    folder = Path(folder)
    key, name = folder.parent.name, folder.name
    if all(posted_record(key, name, kind) for kind in ("reel", "story")):
        print("릴스·스토리 모두 게시 완료 — 건너뜀")
        return
    uid, tok = creds(key)
    caption = (folder / "caption.txt").read_text(encoding="utf-8")
    if not posted_record(key, name, "carousel") and not find_posted(uid, tok, caption, "FEED"):
        sys.exit("원본 피드 게시를 확인하지 못했습니다 — 복구 중단")
    urls = host_images(folder, key)
    reel_url = urls.pop() if urls[-1].endswith(".mp4") else None
    return publish_extras(folder, uid, tok, urls[0].rsplit("/", 1)[0], reel_url, caption)


def publish_extras(folder, uid, tok, base_url, reel_url, caption):
    """Attempt each missing format independently; a partial failure fails the run."""
    key, name = folder.parent.name, folder.name
    failed = []
    for kind in ("story", "reel"):
        if posted_record(key, name, kind):
            print(f"{kind} 성공 이력 확인 — 건너뜀")
            continue
        try:
            if kind == "story":
                if not (folder / "story.jpeg").exists():
                    raise RuntimeError("story.jpeg missing")
                publish_story(uid, tok, key, name, base_url + "/story.jpeg")
            else:
                if not reel_url:
                    raise RuntimeError("reel.mp4 missing")
                publish_reel(uid, tok, key, name, reel_url, caption)
        except (Exception, SystemExit) as exc:
            if kind == "story":
                save_pending_story(key, name, error=exc)
            else:
                mark_pending_reel(key, name, exc)
            failed.append(kind)
            print(f"{kind} 실패(피드는 게시됨): {type(exc).__name__}")
    return "extras_failed" if failed else None


def publish_reel(uid, tok, key, name, video_url, caption):
    record = posted_record(key, name, "reel")
    if record:
        clear_pending_reel(key, name)
        return record["media_id"]
    duplicate = find_posted(uid, tok, caption, "REELS")
    if duplicate:
        print("릴스가 이미 게시되어 건너뜀")
        log_post(key, name, duplicate["id"], "reel")
        clear_pending_reel(key, name)
        return duplicate["id"]
    # share_to_feed=false → 프로필 그리드엔 캐러셀만, 릴스 탭·추천에 릴스 노출
    rid = post(f"{uid}/media", tok, media_type="REELS", video_url=video_url,
               caption=caption, share_to_feed="false")["id"]
    wait_ready(rid, tok, tries=100)  # 영상 처리 최대 약 5분
    media_id = publish_checked(uid, tok, rid, caption, "REELS")
    log_post(key, name, media_id, "reel")
    clear_pending_reel(key, name)
    print(f"릴스 게시 완료: {key} media_id={media_id}")
    first_comment(media_id, tok)
    return media_id


def mark_pending_reel(key, name, error):
    """Persist a missed reel for explicit recovery without reposting the feed."""
    path = ROOT / "reel_pending" / key / (name + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Only known locally produced errors may be logged; never persist request URLs/tokens.
    reason = str(error) if isinstance(error, SystemExit) else type(error).__name__
    path.write_text(json.dumps({"account": key, "folder": name,
        "failed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "error": reason, "recovery": "post-reel workflow with content/<account>/<folder>.json"},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clear_pending_reel(key, name):
    (ROOT / "reel_pending" / key / (name + ".json")).unlink(missing_ok=True)


def publish_story(uid, tok, key, name, image_url):
    record = posted_record(key, name, "story")
    pending = ROOT / "story_pending" / key / (name + ".json")
    if record:
        pending.unlink(missing_ok=True)
        return record["media_id"]
    state = json.loads(pending.read_text(encoding="utf-8")) if pending.exists() else {}
    sid = state.get("container_id")
    if sid:
        status = container_status(sid, tok)
        if status == "PUBLISHED":
            # Stories have no caption to reconcile against. Preserve the confirmed
            # container instead of inventing a media ID or creating a duplicate.
            log_post(key, name, None, "story", container_id=sid)
            pending.unlink(missing_ok=True)
            print("스토리 기존 컨테이너 게시 완료 확인")
            return
        if status in ("ERROR", "EXPIRED"):
            sid = None
        elif status not in ("FINISHED", "IN_PROGRESS"):
            sys.exit("스토리 이전 게시 상태 불명 — 중복 방지를 위해 중단")
    if not sid:
        sid = post(f"{uid}/media", tok, media_type="STORIES", image_url=image_url)["id"]
        save_pending_story(key, name, container_id=sid)
    wait_ready(sid, tok)
    try:
        media_id = post(f"{uid}/media_publish", tok, creation_id=sid)["id"]
    except (SystemExit, requests.RequestException):
        time.sleep(10)
        if container_status(sid, tok) != "PUBLISHED":
            raise
        media_id = None
    log_post(key, name, media_id, "story", container_id=sid)
    pending.unlink(missing_ok=True)
    print(f"스토리 게시 완료: {key} media_id={media_id}")
    return media_id


def container_status(cid, tok):
    response = requests.get(f"{API}/{cid}", params={"fields": "status_code", "access_token": tok}, timeout=30)
    if not response.ok:
        sys.exit(f"컨테이너 조회 실패 HTTP {response.status_code}")
    status = response.json().get("status_code")
    if not status:
        sys.exit("컨테이너 조회 응답 형식 오류")
    return status


def save_pending_story(key, name, container_id=None, error=None):
    path = ROOT / "story_pending" / key / (name + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    state.update(account=key, folder=name, updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
    if container_id:
        state["container_id"] = container_id
    if error is not None:
        state["error"] = str(error) if isinstance(error, SystemExit) else type(error).__name__
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


FIRST_COMMENTS = [
    "📩 댓글 아무거나 남겨주시면 오늘 내용 정리본 DM으로 보내드려요!",
    "📩 복사해서 바로 쓰는 정리본 필요하시면 댓글 아무거나 남겨주세요! DM으로 보내드려요",
    "📩 이모지 하나만 남겨도 정리본 DM으로 보내드려요 🙌",
]


def first_comment(media_id, tok):
    """게시 직후 내 계정으로 첫 댓글 (댓글 유도). 실패해도 게시에는 영향 없음
    끄려면 환경변수 FIRST_COMMENT=0"""
    import random
    if os.getenv("FIRST_COMMENT") == "0":
        return
    try:
        r = requests.post(f"{API}/{media_id}/comments",
                          data={"message": random.choice(FIRST_COMMENTS), "access_token": tok}, timeout=30)
        print("첫 댓글:", r.status_code)
    except Exception as e:
        print("첫 댓글 실패:", type(e).__name__)


def log_post(key, name, media_id, kind, **extra):
    if posted_record(key, name, kind):
        return
    meta = ROOT / "output" / key / name / "reel_meta.json"
    if kind == "reel" and meta.exists():
        extra["music_track"] = json.loads(meta.read_text(encoding="utf-8"))["music_track"]
    with (ROOT / "posted.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"account": key, "folder": name, "media_id": media_id, "type": kind,
                            "posted_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="seconds"), **extra}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--reel-only", action="store_true")
    ap.add_argument("--extras-only", action="store_true", help="기존 피드의 누락 릴스·스토리만 복구")
    a = ap.parse_args()
    if a.dry_run and (a.reel_only or a.extras_only):
        ap.error("--dry-run은 단독으로 사용하세요")
    if a.reel_only and a.extras_only:
        ap.error("복구 형식을 하나만 선택하세요")
    result = publish_extras_only(a.folder) if a.extras_only else publish_reel_only(a.folder) if a.reel_only else publish(a.folder, a.dry_run)
    if result == "extras_failed":
        sys.exit("누락된 형식이 있습니다 — pending 이력을 확인하세요")
