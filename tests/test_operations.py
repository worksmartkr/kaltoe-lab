import datetime as dt
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish
import run_daily
import pages


def response(data, ok=True, status=200):
    return SimpleNamespace(ok=ok, status_code=status, json=lambda: data)


def test_media_lookup_failure_blocks_publication(monkeypatch):
    monkeypatch.setattr(publish.requests, "get", lambda *a, **k: response({"error": {}}, False, 403))
    with pytest.raises(SystemExit, match="중복 조회 실패"):
        publish.find_posted("id", "token", "caption", "FEED")


def test_today_ignores_reels_and_uses_kst(monkeypatch):
    monkeypatch.setattr(publish, "creds", lambda k: ("id", "token"))
    now = dt.datetime.now(run_daily.KST).isoformat()
    items = [{"timestamp": now, "media_product_type": "REELS"}]
    monkeypatch.setattr(run_daily.requests, "get", lambda *a, **k: response({"data": items}))
    assert not run_daily.posted_today("work")
    items.append({"timestamp": now, "media_product_type": "FEED"})
    assert run_daily.posted_today("work")


def test_today_lookup_error_is_not_treated_as_empty(monkeypatch):
    monkeypatch.setattr(publish, "creds", lambda k: ("id", "token"))
    monkeypatch.setattr(run_daily.requests, "get", lambda *a, **k: response({}, False, 500))
    with pytest.raises(RuntimeError):
        run_daily.posted_today("work")


def test_container_timeout_blocks_publish(monkeypatch):
    monkeypatch.setattr(publish.requests, "get", lambda *a, **k: response({"status_code": "IN_PROGRESS"}))
    monkeypatch.setattr(publish.time, "sleep", lambda _: None)
    with pytest.raises(SystemExit, match="시간 초과"):
        publish.wait_ready("cid", "token", tries=2)


@pytest.mark.parametrize("error", [SystemExit("403"), requests.Timeout("timeout")])
def test_uncertain_publish_reconciles_with_feed(monkeypatch, error):
    def fail(*a, **k):
        raise error
    monkeypatch.setattr(publish, "post", fail)
    monkeypatch.setattr(publish.time, "sleep", lambda _: None)
    monkeypatch.setattr(publish, "find_posted", lambda *a: {"id": "already-posted"})
    assert publish.publish_checked("uid", "token", "cid", "caption", "FEED") == "already-posted"


def test_failed_post_stays_in_queue(tmp_path, monkeypatch):
    import render, reel
    queue = tmp_path / "queue/work"
    queue.mkdir(parents=True)
    source = queue / "001.json"
    source.write_text(json.dumps({"caption": "test"}), encoding="utf-8")
    monkeypatch.setattr(run_daily, "ROOT", tmp_path)
    monkeypatch.setattr(publish, "creds", lambda k: ("id", "token"))
    monkeypatch.setattr(publish, "find_posted", lambda *a: None)
    monkeypatch.setattr(render, "render", lambda *a: tmp_path / "output")
    def fail(*a):
        raise SystemExit("post failed")
    monkeypatch.setattr(publish, "publish", fail)
    with pytest.raises(SystemExit):
        run_daily.run_account("work", None, do_publish=True, with_reel=False)
    assert source.exists()
    assert not (tmp_path / "content/work/001.json").exists()


def test_duplicate_is_archived_before_rendering_next_post(tmp_path, monkeypatch):
    import render
    queue = tmp_path / "queue/work"
    queue.mkdir(parents=True)
    for name, caption in [("001", "old"), ("002", "new")]:
        (queue / (name + ".json")).write_text(json.dumps({"caption": caption}), encoding="utf-8")
    monkeypatch.setattr(run_daily, "ROOT", tmp_path)
    monkeypatch.setattr(publish, "creds", lambda k: ("id", "token"))
    monkeypatch.setattr(publish, "find_posted", lambda uid, tok, caption, kind: {"id": "posted"} if caption == "old" else None)
    monkeypatch.setattr(publish, "log_post", lambda *a: None)
    rendered = []
    monkeypatch.setattr(render, "render", lambda path, b: rendered.append(path.name) or tmp_path / "output")
    monkeypatch.setattr(publish, "publish", lambda *a: None)
    run_daily.run_account("work", None, do_publish=True, with_reel=False)
    assert rendered == ["002.json"]
    assert not list(queue.glob("*.json"))
    assert len(list((tmp_path / "content/work").glob("*.json"))) == 2


def test_redesign_has_complete_assets_and_unique_slugs():
    root = Path(__file__).resolve().parents[1]
    plan = json.loads((root / "branding/editorial/plan.json").read_text(encoding="utf-8"))
    slugs = []
    for item in plan:
        path = root / "queue/work" / item["file"]
        if not path.exists():
            path = root / "content/work" / item["file"]
        data = json.loads(path.read_text(encoding="utf-8"))
        assert 2 <= len(data["slides"]) + 2 <= 10
        assert (root / "branding/editorial" / (data["art_direction"]["asset"] + ".png")).is_file()
        slugs.append(pages.slug_for(data["caption"]))
    assert len(plan) == 69
    assert len(slugs) == len(set(slugs))


def test_readonly_check_has_no_mutating_http_calls():
    import ast
    tree = ast.parse((Path(__file__).resolve().parents[1] / "check.py").read_text(encoding="utf-8"))
    calls = [n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == "requests"]
    assert calls == ["get"]


def test_reel_failure_archives_successful_feed_but_fails_run(tmp_path, monkeypatch):
    import render
    queue = tmp_path / 'queue/work'
    queue.mkdir(parents=True)
    (queue/'001.json').write_text('{"caption":"test"}', encoding='utf-8')
    monkeypatch.setattr(run_daily, 'ROOT', tmp_path)
    monkeypatch.setattr(publish, 'creds', lambda k: ('id','token'))
    monkeypatch.setattr(publish, 'find_posted', lambda *a: None)
    monkeypatch.setattr(render, 'render', lambda *a: tmp_path/'output')
    monkeypatch.setattr(publish, 'publish', lambda *a: 'reel_failed')
    with pytest.raises(RuntimeError, match='릴스가 실패'):
        run_daily.run_account('work', None, do_publish=True, with_reel=False)
    assert (tmp_path/'content/work/001.json').exists()
    assert not (queue/'001.json').exists()


def test_music_rotation_advances_only_from_successful_reel_log(tmp_path):
    import music
    path = tmp_path/'posted.jsonl'
    assert music.next_track(path) == 1
    events = [{"type":"reel","music_track":i} for i in range(1,6)]
    for i in range(1,6):
        path.write_text('\n'.join(json.dumps(x) for x in events[:i]+[{"type":"carousel"}]),encoding='utf-8')
        assert music.next_track(path) == i%5+1


def test_prompt_is_available_to_copy_in_summary_page(tmp_path, monkeypatch):
    monkeypatch.setattr(pages,'ROOT',tmp_path)
    source = Path(__file__).resolve().parents[1]/'queue/work/011_ai_email_reply.json'
    if not source.exists():
        source = source.parent.parent.parent/'content/work'/source.name
    c = json.loads(source.read_text('utf-8'))
    path = pages.build(c, {'handle':'@worksmart.kr'})
    assert '내용 붙여넣기' in path.read_text('utf-8')
    assert c['slides'][0]['prompt'].splitlines()[0] in path.read_text('utf-8')


def test_changed_reel_audio_never_reuses_previous_public_url(tmp_path, monkeypatch):
    folder=tmp_path/'output/work/sample'
    folder.mkdir(parents=True)
    (folder/'01.jpg').write_bytes(b'image')
    (folder/'reel.mp4').write_bytes(b'old-audio')
    (folder/'caption.txt').write_text('sample',encoding='utf-8')
    repo=tmp_path/'repo';repo.mkdir()
    monkeypatch.setenv('IMAGE_REPO_DIR',str(repo))
    monkeypatch.setenv('IMAGE_BASE_URL','https://example.test')
    monkeypatch.delenv('GITHUB_TOKEN',raising=False)
    monkeypatch.setattr(publish.subprocess,'run',lambda *a,**k: None)
    monkeypatch.setattr(publish.requests,'head',lambda *a,**k: response({}))
    old=publish.host_images(folder,'work')[-1]
    (folder/'reel.mp4').write_bytes(b'new-bright-audio')
    new=publish.host_images(folder,'work')[-1]
    assert old != new
    assert old.endswith('.mp4') and new.endswith('.mp4')


def test_recovered_reel_counts_toward_daily_reel_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(publish,'ROOT',tmp_path)
    monkeypatch.setenv('REEL_EVERY_DAY','1')
    assert publish.should_publish_reel()
    event={'type':'reel','account':'work','posted_at':dt.datetime.now(run_daily.KST).isoformat()}
    (tmp_path/'posted.jsonl').write_text(json.dumps(event),encoding='utf-8')
    assert not publish.should_publish_reel()


def test_failed_reel_has_a_24_hour_automatic_cooldown(tmp_path, monkeypatch):
    monkeypatch.setattr(publish,'ROOT',tmp_path)
    monkeypatch.setenv('REEL_EVERY_DAY','1')
    publish.mark_pending_reel('work','sample',SystemExit('API 오류 HTTP 403, code=4, subcode=2207051'))
    assert not publish.should_publish_reel()
    path=tmp_path/'reel_pending/work/sample.json'
    record=json.loads(path.read_text('utf-8'))
    record['failed_at']=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=25)).isoformat()
    path.write_text(json.dumps(record),encoding='utf-8')
    assert publish.should_publish_reel()
