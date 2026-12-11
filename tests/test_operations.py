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
    monkeypatch.setattr(publish, 'publish', lambda *a: 'extras_failed')
    with pytest.raises(RuntimeError, match='누락'):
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


def output_folder(tmp_path):
    folder = tmp_path / "output/work/new"
    folder.mkdir(parents=True)
    (folder / "story.jpeg").write_bytes(b"story")
    (folder / "caption.txt").write_text("new caption", encoding="utf-8")
    return folder


def test_all_formats_are_default_even_after_another_reel_today(tmp_path, monkeypatch):
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    monkeypatch.delenv("STORY", raising=False)
    monkeypatch.delenv("REEL_EVERY_DAY", raising=False)
    publish.log_post("work", "old", "old-reel", "reel")
    publish.mark_pending_reel("work", "another", requests.Timeout())
    folder = output_folder(tmp_path)
    calls = []
    monkeypatch.setattr(publish, "publish_story", lambda *a: calls.append("story"))
    monkeypatch.setattr(publish, "publish_reel", lambda *a: calls.append("reel"))
    assert publish.publish_extras(folder, "uid", "token", "https://media.test", "reel.mp4", "caption") is None
    assert calls == ["story", "reel"]


@pytest.mark.parametrize("failed_kind", ["story", "reel"])
def test_one_extra_failure_does_not_skip_the_other(tmp_path, monkeypatch, failed_kind):
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    folder = output_folder(tmp_path)
    calls = []
    def attempt(kind):
        def run(*a):
            calls.append(kind)
            if kind == failed_kind:
                raise requests.Timeout("request URL with secret must not be logged")
        return run
    monkeypatch.setattr(publish, "publish_story", attempt("story"))
    monkeypatch.setattr(publish, "publish_reel", attempt("reel"))
    assert publish.publish_extras(folder, "uid", "token", "https://media.test", "reel.mp4", "caption") == "extras_failed"
    assert calls == ["story", "reel"]
    pending = tmp_path / (failed_kind + "_pending/work/new.json")
    assert json.loads(pending.read_text("utf-8"))["error"] == "Timeout"


def test_finished_recovery_does_not_publish_or_host_again(tmp_path, monkeypatch):
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    folder = output_folder(tmp_path)
    for kind in ("carousel", "reel", "story"):
        publish.log_post("work", "new", kind + "-id", kind)
    def forbidden(*a, **k):
        pytest.fail("already complete item must not make requests")
    monkeypatch.setattr(publish, "creds", forbidden)
    monkeypatch.setattr(publish, "host_images", forbidden)
    publish.publish_extras_only(folder)


def test_recovery_skips_successful_reel_and_publishes_only_story(tmp_path, monkeypatch):
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    folder = output_folder(tmp_path)
    publish.log_post("work", "new", "feed-id", "carousel")
    publish.log_post("work", "new", "reel-id", "reel")
    monkeypatch.setattr(publish, "creds", lambda k: ("uid", "token"))
    monkeypatch.setattr(publish, "host_images", lambda *a: ["https://media.test/01.jpg"])
    calls = []
    monkeypatch.setattr(publish, "publish_story", lambda *a: calls.append("story"))
    monkeypatch.setattr(publish, "publish_reel", lambda *a: pytest.fail("reel already published"))
    assert publish.publish_extras_only(folder) is None
    assert calls == ["story"]


@pytest.mark.parametrize("known_container", [False, True])
def test_story_uncertain_success_never_creates_a_duplicate(tmp_path, monkeypatch, known_container):
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    monkeypatch.setattr(publish.time, "sleep", lambda _: None)
    monkeypatch.setattr(publish, "wait_ready", lambda *a: None)
    monkeypatch.setattr(publish, "container_status", lambda *a: "PUBLISHED")
    if known_container:
        publish.save_pending_story("work", "new", container_id="container-1")
    calls = []
    def post(path, tok, **data):
        calls.append(path)
        if path.endswith("/media"):
            return {"id": "container-1"}
        assert json.loads((tmp_path / "story_pending/work/new.json").read_text("utf-8"))["container_id"] == "container-1"
        raise requests.Timeout()
    monkeypatch.setattr(publish, "post", post)
    publish.publish_story("uid", "token", "work", "new", "https://media.test/story.jpeg")
    record = publish.posted_record("work", "new", "story")
    assert record["media_id"] is None
    assert record["container_id"] == "container-1"
    assert calls == ([] if known_container else ["uid/media", "uid/media_publish"])
    assert not (tmp_path / "story_pending/work/new.json").exists()
    calls.clear()
    publish.publish_story("uid", "token", "work", "new", "https://media.test/story.jpeg")
    assert not calls


def test_story_retry_reuses_ready_container(tmp_path, monkeypatch):
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    publish.save_pending_story("work", "new", container_id="original")
    publish.save_pending_story("work", "new", error=requests.Timeout())
    monkeypatch.setattr(publish, "container_status", lambda *a: "FINISHED")
    monkeypatch.setattr(publish, "wait_ready", lambda *a: None)
    calls = []
    def post(path, tok, **data):
        calls.append((path, data))
        return {"id": "story-id"}
    monkeypatch.setattr(publish, "post", post)
    assert publish.publish_story("uid", "token", "work", "new", "url") == "story-id"
    assert calls == [("uid/media_publish", {"creation_id": "original"})]


def test_unknown_story_status_blocks_new_publication(tmp_path, monkeypatch):
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    publish.save_pending_story("work", "new", container_id="original")
    monkeypatch.setattr(publish, "container_status", lambda *a: "UNKNOWN")
    monkeypatch.setattr(publish, "post", lambda *a, **k: pytest.fail("must not publish"))
    with pytest.raises(SystemExit, match="상태 불명"):
        publish.publish_story("uid", "token", "work", "new", "url")


def test_second_daily_run_repairs_today_without_consuming_next_post(tmp_path, monkeypatch):
    import render, reel
    monkeypatch.setattr(run_daily, "ROOT", tmp_path)
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    content = tmp_path / "content/work"; content.mkdir(parents=True)
    (content / "today.json").write_text('{"caption":"today caption"}', encoding="utf-8")
    queue = tmp_path / "queue/work"; queue.mkdir(parents=True)
    (queue / "next.json").write_text('{"caption":"next caption"}', encoding="utf-8")
    media = {"id": "feed-id", "caption": "today caption\nextra text"}
    monkeypatch.setattr(run_daily, "feed_today", lambda k: media)
    calls = []
    monkeypatch.setattr(render, "render", lambda path, b: calls.append(path.name) or tmp_path / "output/work/today")
    monkeypatch.setattr(reel, "make_reel", lambda out: calls.append("render reel"))
    def recover(out):
        calls.append("recover extras")
        publish.log_post("work", "today", "reel-id", "reel")
        publish.log_post("work", "today", "story-id", "story")
    monkeypatch.setattr(publish, "publish_extras_only", recover)
    monkeypatch.setattr(publish, "publish", lambda *a: pytest.fail("must not publish feed again"))
    run_daily.run_account("work", None, do_publish=True, skip_today=True)
    assert calls == ["today.json", "render reel", "recover extras"]
    assert (queue / "next.json").exists()
    calls.clear()
    run_daily.run_account("work", None, do_publish=True, skip_today=True)
    assert calls == []
