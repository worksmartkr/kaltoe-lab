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


def feed_today(key):
    import publish
    uid, tok = publish.creds(key)
    r = requests.get(f"{publish.API}/{uid}/media", params={"fields": "id,caption,timestamp,media_product_type", "limit": 25, "access_token": tok}, timeout=30)
    if not r.ok:
        raise RuntimeError(f"오늘 게시 여부 조회 실패 (HTTP {r.status_code}); 게시를 중단합니다")
    data = r.json()
    if "data" not in data or not isinstance(data["data"], list):
        raise RuntimeError("게시 조회 응답 형식이 잘못되었습니다")
    today = dt.datetime.now(KST).date()
    return next((m for m in data["data"] if m.get("media_product_type") == "FEED" and
               dt.datetime.fromisoformat(m["timestamp"].replace("Z", "+00:00")).astimezone(KST).date() == today
               ), None)


def posted_today(key):
    return feed_today(key) is not None


def recover_today(key, media, browser):
    import render, publish, reel
    from pages import slug_for
    caption = media.get("caption") or ""
    if not caption.strip():
        raise RuntimeError("오늘 피드 문안을 식별할 수 없습니다 — 추가 게시 중단")
    paths = list((ROOT / "content" / key).glob("*.json")) + list((ROOT / "queue" / key).glob("*.json"))
    matches = [path for path in paths if slug_for(json.loads(path.read_text(encoding="utf-8"))["caption"]) == slug_for(caption)]
    if len(matches) != 1:
        raise RuntimeError("오늘 피드와 일치하는 원본 문안이 하나가 아닙니다 — 추가 게시 중단")
    path = matches[0]
    publish.log_post(key, path.stem, media["id"], "carousel")
    if not all(publish.posted_record(key, path.stem, kind) for kind in ("reel", "story")):
        out = render.render(path, browser)
        if not publish.posted_record(key, path.stem, "reel"):
            reel.make_reel(out)
        result = publish.publish_extras_only(out)
    else:
        print(f"[{key}] 오늘 피드·릴스·스토리 모두 게시 완료")
        result = None
    if path.parent.parent.name == "queue":
        archive_post(path, key)
    if result == "extras_failed":
        raise RuntimeError("누락 형식 복구 실패 — pending 이력을 확인하세요")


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
    if do_publish and skip_today:
        today = feed_today(key)
        if today is not None:
            print(f"[{key}] 오늘 피드 확인 — 누락된 릴스·스토리 점검")
            recover_today(key, today, browser)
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
        if with_reel:
            reel.make_reel(out)
        if do_publish:
            result = publish.publish(out)
            archive_post(path, key)
            if result == "extras_failed":
                raise RuntimeError("피드는 게시됐지만 릴스·스토리 중 누락이 있습니다. pending을 확인하세요")
            if result == "dup":
                return
        return
    raise RuntimeError("중복 큐가 100개를 넘습니다. 게시 이력을 확인하세요")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--accounts", nargs="+", default=["work"])
    ap.add_argument("--skip-if-posted-today", action="store_true")
    ap.add_argument("--no-reel", action="store_true", help="로컬 렌더 검수용")
    args = ap.parse_args(argv)
    if args.publish and args.no_reel:
        ap.error("--no-reel은 미리보기 전용입니다. 실제 게시는 세 형식을 모두 올립니다")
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
