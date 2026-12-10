"""Render every redesigned post and build a browsable cover gallery. No publishing."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import html
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def render_one(filename):
    from playwright.sync_api import sync_playwright
    import render
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            source = ROOT / "queue/work" / filename
            if not source.exists():
                source = ROOT / "content/work" / filename
            folder = render.render(source, browser)
            browser.close()
        return {"file": filename, "ok": True, "slides": len(list(folder.glob("[0-9][0-9].jpg")))}
    except Exception as exc:
        return {"file": filename, "ok": False, "error": str(exc)}


def gallery(plan, results):
    dest = ROOT / "preview/redesign"
    dest.mkdir(parents=True, exist_ok=True)
    ok = {r["file"] for r in results if r["ok"]}
    cards = []
    for item in plan:
        if item["file"] not in ok:
            continue
        stem = Path(item["file"]).stem
        folder = ROOT / "output/work" / stem
        shutil.copy2(folder / "01.jpg", dest / (stem + ".jpg"))
        deck = dest / "slides" / stem
        deck.mkdir(parents=True, exist_ok=True)
        images = sorted(folder.glob('[0-9][0-9].jpg'))
        for img in images:
            shutil.copy2(img, deck / img.name)
        frames = ''.join(f'<img loading="lazy" src="slides/{stem}/{img.name}" alt="{html.escape(item["topic"])} {i+1}장">' for i,img in enumerate(images))
        (dest / (stem + '.html')).write_text('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(item['topic'])+' · 칼퇴연구소</title><style>body{background:#f6f5f0;font-family:system-ui;color:#222;margin:0;padding:20px}header,main{max-width:720px;margin:auto}img{display:block;width:100%;margin:24px 0;border-radius:12px}a{color:#205d42}p{line-height:1.7}</style><header><a href="index.html">← 전체 주제</a><h1>'+html.escape(item['topic'])+'</h1><p>표지·본문·마지막 안내 전체 7장 미리보기. 검수용이며 게시 완료 표시가 아닙니다.</p></header><main>'+frames+'</main></html>',encoding='utf-8')
        cards.append(f'<article data-category="{item["category"]}"><a href="{stem}.html"><img loading="lazy" src="{stem}.jpg" alt="{html.escape(item["topic"])}"></a><h2>{html.escape(item["topic"])}</h2><p>전체 7장 보기 →</p></article>')
    doc = '''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>칼퇴연구소 새 표지 모아보기</title><style>
    *{box-sizing:border-box}body{margin:0;padding:32px;background:#f7f5ef;color:#222;font-family:system-ui,sans-serif}header{max-width:1500px;margin:0 auto 28px}h1{font-size:32px}header p{line-height:1.7;color:#555}nav{display:flex;gap:10px;flex-wrap:wrap}button{border:1px solid #ccc;border-radius:24px;padding:10px 18px;background:white;cursor:pointer}button.active{background:#1b3328;color:white}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:24px;max-width:1500px;margin:auto}article{background:#fff;border-radius:16px;overflow:hidden;padding-bottom:14px}img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover}h2{font-size:18px;margin:16px 16px 6px}article p{font-size:12px;color:#777;margin:0 16px}footer{max-width:1500px;margin:30px auto;color:#666;font-size:13px}</style>
    <header><h1>칼퇴연구소 · 새 콘텐츠 모아보기</h1><p>A형 인물 강조와 C형 업무 장면을 섞은 주제별 콘텐츠입니다. 표지를 누르면 본문 포함 전체 7장을 볼 수 있어요.<br>사진 속 인물과 장면은 AI로 제작한 가상 이미지입니다. 검수용이며 게시 완료 목록이 아닙니다.<br><a href="../music/">밝은 배경음 5곡 미리듣기 →</a></p><nav>'''
    for cat in ["전체", "EXCEL", "AI", "PPT", "WORD", "OUTLOOK", "WINDOWS"]:
        doc += f'<button onclick="filterCards(this,\'{cat}\')">{cat}</button>'
    doc += '</nav></header><main>' + ''.join(cards) + '</main><footer>칼퇴연구소 @worksmart.kr · 2026-12-10 디자인 개편</footer><script>function filterCards(b,c){document.querySelectorAll("article").forEach(a=>a.hidden=c!=="전체"&&a.dataset.category!==c);document.querySelectorAll("button").forEach(x=>x.classList.toggle("active",x===b));}document.querySelector("button").click();</script></html>'
    (dest / "index.html").write_text(doc, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    full_plan = json.loads((ROOT / "branding/editorial/plan.json").read_text(encoding="utf-8"))
    plan = full_plan
    if args.only:
        plan = [p for p in plan if p["file"] in args.only]
    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(render_one, item["file"]) for item in plan]
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print(json.dumps(result, ensure_ascii=False), flush=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    if args.only and (ROOT / "reports/render-review.json").exists():
        previous = json.loads((ROOT / "reports/render-review.json").read_text(encoding="utf-8"))
        merged = {r["file"]: r for r in previous}
        merged.update({r["file"]: r for r in results})
        results = list(merged.values())
    (ROOT / "reports/render-review.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    gallery(full_plan, results)
    print(f"Passed {sum(r['ok'] for r in results)}/{len(results)}; gallery: preview/redesign/index.html")
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
