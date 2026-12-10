"""Render one queued post; publish only with --publish. Fail closed on API errors."""
import argparse
import datetime as dt
import json
import shutil
from pathlib import Path

import requests

ROOT = Path(__file__).parent
KST = dt.timezone(dt.timedelta(hours=9))


def next_content(key):
    queue = sorted((ROOT / "queue" / key).glob("*.json"))
    if queue:
        return queue[0]
    raise RuntimeError(f"queue/{key} 비었음 — 검수한 문안을 추가하세요")


def posted_today(key):
    import publish
    uid, tok = publish.creds(key)
    r = requests.get(f"{publish.API}/{uid}/media", params={"fields": "timestamp,media_product_type", "limit": 25, "access_token": tok}, timeout=30)
    if not r.ok:
        raise RuntimeError(f"오늘 게시 여부 조회 실패 (HTTP {r.status_code}); 게시를 중단합니다")
    data = r.json()
    if "data" not in data or not isinstance(data["data"], list):
        raise RuntimeError("게시 조회 응답 형식이 잘못되었습니다")
    today = dt.datetime.now(KST).date()
    return any(m.get("media_product_type") == "FEED" and
               dt.datetime.fromisoformat(m["timestamp"].replace("Z", "+00:00")).astimezone(KST).date() == today
               for m in data["data"])


def archive_post(path, key):
    dst = ROOT / "content" / key / path.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if dst.read_bytes() != path.read_bytes():
            raise RuntimeError(f"게시 완료 파일 충돌: {dst.name}")
        path.unlink()
    else:
        shutil.move(str(path), str(dst))


def run_account(key, browser, do_publish=False, skip_today=False, with_reel=True):
    import render, publish, reel
    if do_publish and skip_today and posted_today(key):
        print(f"[{key}] 오늘 이미 피드 게시함 — 건너뜀")
        return
    for _ in range(100):
        path = next_content(key)
        if do_publish:
            uid, tok = publish.creds(key)
            caption = json.loads(path.read_text(encoding="utf-8"))["caption"]
            duplicate = publish.find_posted(uid, tok, caption, "FEED")
            if duplicate:
                publish.log_post(key, path.stem, duplicate["id"], "carousel")
                archive_post(path, key)
                print(f"[{key}] 이미 게시된 {path.name} 보관")
                continue
        out = render.render(path, browser)
        if with_reel and (not do_publish or publish.should_publish_reel()):
            reel.make_reel(out)
        if do_publish:
            result = publish.publish(out)
            archive_post(path, key)
            if result == "reel_failed":
                raise RuntimeError("피드는 게시됐지만 릴스가 실패했습니다. reel_pending을 확인하세요")
            if result == "dup":
                continue
        return
    raise RuntimeError("중복 큐가 100개를 넘습니다. 게시 이력을 확인하세요")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--accounts", nargs="+", default=["work"])
    ap.add_argument("--skip-if-posted-today", action="store_true")
    ap.add_argument("--no-reel", action="store_true", help="로컬 렌더 검수용")
    args = ap.parse_args(argv)
    from playwright.sync_api import sync_playwright
    failures = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for key in args.accounts:
                try:
                    run_account(key, browser, args.publish, args.skip_if_posted_today, not args.no_reel)
                except (Exception, SystemExit) as exc:
                    print(f"[{key}] 실패: {type(exc).__name__} (게시 큐와 실행 로그를 확인하세요)")
                    failures.append(key)
        finally:
            browser.close()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
