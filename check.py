"""Read-only Instagram health check. Never publishes, sends DMs, or changes subscriptions."""
import datetime as dt
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).parent


def main():
    load_dotenv(ROOT / ".env")
    uid, tok = os.getenv("IG_WORK_USER_ID", "").strip(), os.getenv("IG_WORK_TOKEN", "").strip()
    if not uid or not tok:
        print("Missing IG_WORK_USER_ID or IG_WORK_TOKEN")
        return 1
    base = os.getenv("IG_API_BASE") or ("https://graph.instagram.com/v25.0" if tok.startswith("IG") else "https://graph.facebook.com/v25.0")
    result = {"checked_at": dt.datetime.now(dt.timezone.utc).isoformat(), "read_only": True, "checks": {}, "recent_media": []}
    def get(name, path, **params):
        try:
            r = requests.get(base + "/" + path, params={**params, "access_token": tok}, timeout=30)
            data = r.json()
            result["checks"][name] = {"ok": r.ok and "error" not in data, "http": r.status_code}
            if not result["checks"][name]["ok"]:
                error = data.get("error", {})
                result["checks"][name]["code"] = error.get("code")
                result["checks"][name]["subcode"] = error.get("error_subcode")
                return None
            return data
        except (requests.RequestException, ValueError):
            result["checks"][name] = {"ok": False, "error": "request_or_response_failed"}
            return None
    account = get("account", uid, fields="id,username,media_count")
    if account:
        result["account"] = account
        result["checks"]["expected_account"] = {"ok": account.get("username") == "worksmart.kr"}
    quota = get("publishing_limit", uid + "/content_publishing_limit", fields="quota_usage,config")
    if quota:
        result["publishing_limit"] = quota.get("data", [])
    subscribed = get("webhook_subscription", uid + "/subscribed_apps")
    if subscribed is not None:
        result["subscription_apps"] = [{k: a.get(k) for k in ("id", "name", "subscribed_fields")} for a in subscribed.get("data", [])]
        result["checks"]["webhook_app_present"] = {"ok": bool(subscribed.get("data"))}
    media = get("recent_media", uid + "/media", fields="id,caption,timestamp,media_product_type,permalink", limit=50)
    stories = get("active_stories", uid + "/stories", fields="id,timestamp,media_product_type", limit=50)
    if stories is not None:
        result["active_stories"] = stories.get("data", [])
    if media:
        for item in media.get("data", []):
            result["recent_media"].append({**{k: item.get(k) for k in ("id", "timestamp", "media_product_type", "permalink")}, "caption_first_line": (item.get("caption") or "").strip().split("\n")[0]})
        feed = next((m for m in media.get("data", []) if m.get("media_product_type") == "FEED"), None)
        if feed:
            comments = get("latest_feed_comments", feed["id"] + "/comments", fields="id,text,username", limit=50)
            if comments is not None:
                result["latest_feed"] = {"id": feed["id"], "comment_count_returned": len(comments.get("data", [])), "own_cta_comment_present": any(c.get("username") == "worksmart.kr" and "DM" in c.get("text", "") for c in comments.get("data", []))}
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/health.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, check in result["checks"].items():
        print(name + ": " + ("OK" if check["ok"] else "FAILED") + (f" HTTP {check['http']}" if "http" in check else ""))
    if account:
        print("Account: @" + account.get("username", "unknown"))
    print("Detailed non-secret report: reports/health.json")
    return 0 if all(c["ok"] for c in result["checks"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
