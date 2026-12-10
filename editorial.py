"""A/C editorial system: generated photography, deterministic Korean typography."""
import base64
import html
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).parent
PALETTES = {
    "lime": ("#e4ff50", "#141810", "#247844", "#f5f9e7"),
    "mint": ("#baf4d5", "#09291f", "#176c4c", "#f2faf5"),
    "forest": ("#163d30", "#ffffff", "#dbff74", "#f1f8ee"),
    "tangerine": ("#fff1db", "#24170e", "#f14b22", "#fff8ee"),
    "tomato": ("#ff673e", "#24130e", "#ffffff", "#fff3ec"),
    "lilac": ("#dbd0ff", "#241540", "#6b34c8", "#f7f3ff"),
    "pink": ("#ffd5e1", "#3a1627", "#b01d58", "#fff5f8"),
    "cobalt": ("#cce7ff", "#092644", "#1260cc", "#f1f7ff"),
    "navy": ("#122b49", "#ffffff", "#a8e1ff", "#eff7ff"),
    "sky": ("#c4f0f6", "#0e3340", "#036782", "#f1fbfc"),
    "yellow": ("#ffe365", "#28200d", "#765800", "#fffbed"),
    "cream": ("#f3ecde", "#24221d", "#a23d16", "#fffcf6"),
}


def esc(s):
    return html.escape(str(s)).replace("\n", "<br>")


def title_html(title):
    return "".join('<span class="title-line">' + re.sub(r"\*(.+?)\*", r"<em>\1</em>", esc(line)) + "</span>"
                   for line in title.splitlines())


@lru_cache(maxsize=40)
def data_uri(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT.resolve()) or not path.is_file():
        raise ValueError(f"Missing or invalid design asset: {relative}")
    mime = "font/woff2" if path.suffix == ".woff2" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


@lru_cache(maxsize=1)
def font_css():
    return "\n".join(f"@font-face{{font-family:Kaltoe;src:url('{data_uri('branding/fonts/Pretendard-'+name+'.woff2')}');font-weight:{weight};font-display:block}}"
                     for name, weight in [("Medium", 500), ("Black", 900)])


CSS = """
*{box-sizing:border-box;margin:0;padding:0}html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:Kaltoe,'Noto Sans CJK KR',sans-serif;font-weight:500;color:var(--ink);background:var(--bg);word-break:keep-all}
.canvas{width:1080px;height:1350px;position:relative;overflow:hidden}
.brand{position:absolute;left:64px;top:48px;font-size:38px;font-weight:900;letter-spacing:-2px;z-index:5}
.tag{position:absolute;right:64px;top:54px;font-size:22px;font-weight:900;letter-spacing:1px;z-index:5}
.topic{font-size:22px;font-weight:900;letter-spacing:1px;display:inline-block;border:2px solid currentColor;border-radius:100px;padding:8px 20px;margin-bottom:18px}
.cover-copy{position:absolute;left:64px;right:64px;top:140px;z-index:4}
.cover-title{font-size:116px;font-weight:900;letter-spacing:-6px;line-height:1.13}
.title-line{display:block;white-space:nowrap}.cover-title em{font-style:normal;background:var(--accent);color:var(--accent-ink);padding:0 10px;box-decoration-break:clone}
.sub{font-size:32px;line-height:1.4;margin-top:20px;font-weight:900;letter-spacing:-1px;max-width:920px}
.person{position:absolute;right:-30px;bottom:0;width:690px;height:730px;object-fit:contain;object-position:bottom;z-index:3}
.halo{position:absolute;width:670px;height:670px;border-radius:50%;right:-100px;bottom:60px;background:var(--accent);opacity:.22}
.cue{position:absolute;left:64px;bottom:214px;max-width:335px;font-size:37px;font-weight:900;line-height:1.4;z-index:4}
.cue small{display:block;font-size:21px;letter-spacing:2px;margin-bottom:18px;opacity:.65}
.cover-foot{position:absolute;left:64px;right:64px;bottom:44px;z-index:5;display:flex;justify-content:space-between;align-items:center;font-weight:900;font-size:25px}
.next{background:var(--ink);color:var(--bg);padding:15px 22px;border-radius:100px;font-size:24px}
.a-split .person{width:670px;height:700px;right:-44px;bottom:62px}
.a-split .halo{border-radius:28px;transform:rotate(12deg);right:-100px;bottom:40px}
.a-split .cover-copy{top:154px}.a-split .cover-title{font-size:112px}
.a-split .cue{bottom:230px;background:var(--ink);color:var(--bg);padding:25px;border-radius:5px;max-width:340px;font-size:32px;transform:rotate(-3deg)}
.scene{position:absolute;left:0;bottom:0;width:1080px;height:700px;object-fit:cover;object-position:center;z-index:1}
.c-band .cover-copy,.c-cut .cover-copy{top:142px}.c-band .cover-title,.c-cut .cover-title{font-size:112px}
.c-band .photo-edge{position:absolute;left:-20px;right:-20px;top:620px;height:55px;background:var(--accent);transform:rotate(-3deg);z-index:3}
.c-band .cover-foot,.c-cut .cover-foot{left:0;right:0;bottom:0;padding:24px 56px;background:var(--bg)}
.c-cut .scene{left:46px;bottom:105px;width:988px;height:605px;border-radius:28px}
.c-cut .photo-edge{position:absolute;left:28px;bottom:93px;width:1024px;height:630px;border:5px solid var(--accent);border-radius:32px;transform:rotate(2deg);z-index:0}
.c-cut .sub{font-size:33px}.c-band .sub{font-size:33px}
.body-slide{background:var(--paper);color:#172026}
.body-head{position:absolute;left:64px;right:64px;top:142px}
.step-label{font-size:24px;letter-spacing:2px;font-weight:900;color:var(--accent-dark);margin-bottom:20px}
.heading{font-size:67px;line-height:1.18;letter-spacing:-3px;font-weight:900}
.body-text{font-size:35px;line-height:1.55;letter-spacing:-.5px;margin-top:24px;max-width:930px}
.visual-frame{position:absolute;left:64px;right:64px;top:510px;height:550px;border-radius:24px;background:#fff;border:2px solid #17202618;padding:28px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.visual-inner{max-width:100%;transform-origin:center;flex-shrink:0}
.tip-box{position:absolute;left:64px;right:64px;bottom:120px;font-size:28px;line-height:1.45;background:var(--bg);color:var(--ink);padding:23px 28px;border-radius:16px}
.tip-box b{font-weight:900;margin-right:14px}.slide-foot{position:absolute;left:64px;right:64px;bottom:48px;display:flex;justify-content:space-between;font-size:23px;font-weight:900;opacity:.78}
.body-slide .brand{font-size:29px;letter-spacing:-1.2px}.body-slide .tag{font-size:20px;color:#172026}
.body-slide:after{content:'';position:absolute;top:0;bottom:0;left:0;width:15px;background:var(--accent)}
.body-alt .body-head{top:150px}.body-alt .visual-frame{border-radius:3px;box-shadow:12px 12px 0 var(--bg);border:2px solid #172026}
.idea{width:820px;padding:40px;font-weight:900;text-align:center}.idea .big{font-size:130px;line-height:1.1;color:var(--accent-dark)}
.idea .label{font-size:43px;line-height:1.45;margin-top:28px;max-width:740px}
.note-card{width:820px;padding:38px 34px;position:relative;text-align:left}.note-card .note-label{font-size:23px;font-weight:900;color:var(--accent-dark);margin-bottom:30px;letter-spacing:2px}.note-card .note-copy{font-size:43px;line-height:1.55;font-weight:900;letter-spacing:-1.2px;border-left:9px solid var(--accent);padding-left:30px;overflow-wrap:anywhere}
.keys{display:flex;flex-wrap:wrap;gap:16px;justify-content:center;align-items:center;max-width:830px}
.key{font-size:45px;font-weight:900;border:3px solid #172026;border-bottom-width:10px;border-radius:16px;padding:18px 25px;background:var(--paper)}.plus{font-size:36px}
.vis{margin:0}.sheet{border-collapse:collapse;font-size:28px;background:#fff;color:#172026;white-space:nowrap}
.sheet td,.sheet th{padding:14px 18px;border:1px solid #cbd5d8}.sheet th,.sheet .rn{background:#e9efed;font-size:22px;color:#51615b}.sheet .hl{background:#ccf5de;outline:3px solid #1b8654;outline-offset:-3px}.sheet .bad{background:#ffe0df;color:#ad2222}.sheet .warn{background:#fff0bc}.sheet .mute{color:#a6afb1}
.fx{display:flex;background:#f2f4f6;font-size:25px;border:1px solid #cbd5d8}.fx b{padding:12px 18px;background:#dce5e0;font-style:italic}.fx span{padding:12px;font-family:Consolas,monospace}.sheet-label{font-size:24px;font-weight:900;margin-bottom:16px}
.code{font-family:Consolas,'Noto Sans Mono',Kaltoe,monospace;font-size:31px;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.6;color:#fff;background:#17272a;border-radius:15px;padding:30px;width:820px}
.code .lbl{display:block;color:#c9f6cb;font-family:Kaltoe;font-size:23px;margin-bottom:18px}
.path{display:flex;align-items:center;justify-content:center;gap:16px;flex-wrap:wrap;width:820px}.step{background:var(--paper);border:2px solid #cdd7d3;border-radius:14px;padding:22px 26px;font-size:31px;font-weight:900}.sep{font-size:35px;color:#72847b}.step.last{background:#d5f4df}
.checks{display:flex;flex-direction:column;gap:17px;width:820px}.check{display:flex;align-items:flex-start;gap:20px;background:var(--paper);padding:22px 26px;border-radius:14px;font-size:31px;line-height:1.5}.check i{font-style:normal;flex:none}
.chat{display:flex;flex-direction:column;gap:24px;width:820px}.bubble{font-size:30px;line-height:1.55;background:#edf3f0;padding:24px 28px;border-radius:20px}.bubble.me{background:#d8f5e6;margin-left:45px}.bubble .who{display:block;font-size:20px;font-weight:900;margin-bottom:10px;opacity:.6}
.prompt-card{width:820px;border-radius:20px;padding:34px 38px;background:#17262b;color:#fff;text-align:left}
.prompt-label{font-size:23px;font-weight:900;letter-spacing:1px;color:#c5ef91;margin-bottom:24px;display:flex;justify-content:space-between}
.prompt-copy{font-family:Kaltoe,sans-serif;font-size:44px;line-height:1.5;font-weight:900;letter-spacing:-.8px;overflow-wrap:anywhere;white-space:pre-wrap}
.prompt-copy mark{background:#dcff96;color:#17262b;padding:1px 5px;border-radius:5px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.prompt-hint{margin-top:26px;border-top:1px solid #ffffff35;padding-top:18px;font-size:24px;line-height:1.45;color:#e1e9e7}
.prompt-slide .visual-frame{top:465px;height:615px;background:transparent;border:0;box-shadow:none;padding:0;overflow:visible}
.prompt-slide .body-text{max-width:910px;font-size:34px}.prompt-slide .prompt-card{width:940px;padding:38px 42px}
.prompt-slide .body-head{top:142px}.prompt-slide .tip-box{font-size:28px}
.code{font-size:36px}.bubble{font-size:35px}.bubble .who{font-size:23px;color:#1c553d;opacity:1}.bubble.me{font-weight:900}
.ba{display:flex;align-items:center;gap:24px}.arrow{font-size:48px}
.cta-title{position:absolute;left:64px;right:64px;top:170px;font-size:88px;line-height:1.2;letter-spacing:-4px;font-weight:900}
.cta-title em{font-style:normal;color:var(--accent-dark)}.cta-card{position:absolute;left:64px;right:64px;top:520px;padding:38px;background:var(--bg);color:var(--ink);border-radius:25px}
.cta-card strong{font-size:46px;display:block;margin-bottom:24px}.cta-card p{font-size:31px;line-height:1.6}.save{position:absolute;left:64px;right:64px;top:1020px;font-size:38px;font-weight:900;line-height:1.5}
"""


def page(c, inner, classes=""):
    cfg = c["art_direction"]
    bg, ink, accent, paper = PALETTES[cfg["palette"]]
    accent_ink = "#15221a" if cfg["palette"] in ("forest", "navy", "tomato") else "#ffffff"
    dark = accent if cfg["palette"] not in ("forest", "navy", "tomato") else "#205e4a"
    vars_ = f"--bg:{bg};--ink:{ink};--accent:{accent};--paper:{paper};--accent-ink:{accent_ink};--accent-dark:{dark}"
    return '<!doctype html><html lang="ko"><meta charset="utf-8"><style>' + font_css() + CSS + '</style><body style="' + vars_ + '"><main class="canvas ' + classes + '">' + inner + '</main></body></html>'


def brand(c, acc):
    return f'<div class="brand">칼퇴연구소</div><div class="tag">{esc(c["art_direction"]["category"])}</div>'


def prompt_card(text, label="입력할 프롬프트"):
    copy = re.sub(r"(\[[^\]\n]+\])", r"<mark>\1</mark>", html.escape(text))
    hint = "강조된 [대괄호]를 내 상황에 맞게 바꿔 입력하세요." if "[" in text else "이 문장을 복사한 뒤 내 상황에 맞게 바꿔보세요."
    return f'<div class="prompt-card"><div class="prompt-label"><span>{esc(label)}</span><span>복사해서 입력 ↗</span></div><div class="prompt-copy">{copy}</div><div class="prompt-hint">{hint}</div></div>'


def slides(c, acc, visual_html):
    cfg = c["art_direction"]
    mode = cfg["layout"]
    photo = data_uri("branding/editorial/" + cfg["asset"] + ".png")
    cv = c["cover"]
    copy = f'<div class="cover-copy" data-fit="cover"><div class="topic">{esc(cv["kicker"].split("|")[-1].strip())}</div><h1 class="cover-title">{title_html(cv["title"])}</h1><p class="sub">{esc(cv["subtitle"])}</p></div>'
    foot = f'<div class="cover-foot"><span>{esc(acc["handle"])}</span><span class="next">넘겨서 확인 →</span></div>'
    if mode.startswith("a-"):
        photo_html = f'<div class="halo"></div><img class="person" src="{photo}" alt="AI 가상 인물"><div class="cue"><small>오늘의 칼퇴 팁</small>{esc(cfg["cue"])}</div>'
    else:
        photo_html = f'<div class="photo-edge"></div><img class="scene" src="{photo}" alt="AI로 제작한 업무 장면">'
    out = [page(c, brand(c, acc) + copy + photo_html + foot, mode)]
    n = len(c["slides"]) + 2
    for i, s in enumerate(c["slides"], 1):
        body_text = s["body"]
        prompt = s.get("prompt")
        v = s.get("visual", {})
        if not prompt and cfg["category"] == "AI" and v.get("type") == "code" and c["topic"] not in ("AI 장애 대처", "AI 서비스 장애") and "status.openai.com" not in v.get("text", ""):
            prompt = v["text"]
        if prompt:
            visual = prompt_card(prompt, s.get("prompt_label", "입력할 프롬프트"))
        elif s.get("visual"):
            visual = visual_html(s["visual"])
        elif s.get("keys"):
            visual = '<div class="keys">' + '<span class="plus">+</span>'.join(f'<span class="key">{esc(k)}</span>' for k in s["keys"]) + '</div>'
        else:
            sentences = re.split(r'(?<=[.!?])\s+', body_text)
            if len(sentences) > 1:
                body_text, focal = sentences[0], " ".join(sentences[1:])
            else:
                body_text, focal = "이 단계의 핵심을 확인하고 내 업무에 적용해 보세요.", body_text
            visual = f'<div class="note-card"><div class="note-label">기억할 한 가지 · {i:02d}</div><div class="note-copy">{esc(focal)}</div></div>'
        tip = s.get("tip") or cfg.get("takeaway", "직접 적용한 뒤 결과를 한 번 더 확인하세요.")
        inner = brand(c, acc) + f'<section class="body-head" data-fit="body"><div class="step-label">STEP {i:02d} / {len(c["slides"]):02d}</div><h2 class="heading">{esc(s["heading"])}</h2><p class="body-text">{esc(body_text)}</p></section>'
        inner += f'<section class="visual-frame"><div class="visual-inner">{visual}</div></section><div class="tip-box"><b>CHECK</b>{esc(tip)}</div><div class="slide-foot"><span>저장하고 직접 써보세요</span><span>{i+1:02d} / {n:02d}</span></div>'
        out.append(page(c, inner, "body-slide" + (" body-alt" if (i + cfg["variation"]) % 2 else "") + (" prompt-slide" if prompt else "")))
    inner = brand(c, acc) + '<div class="cta-title">오늘 배운 팁,<br><em>내일 바로</em><br>써먹으세요.</div>'
    inner += f'<section class="cta-card"><strong>정리본은 DM으로 받아요</strong><p>① {esc(acc["handle"])} 팔로우<br>② 이 게시물에 댓글 남기기<br>③ DM 안내에 따라 정리본 열기</p></section><div class="save">저장해두면 다시 찾기 쉬워요.<br>필요한 동료에게도 공유해 주세요.</div><div class="slide-foot"><span>{esc(acc["handle"])}</span><span>{n:02d} / {n:02d}</span></div>'
    out.append(page(c, inner, "body-slide"))
    return out


FIT_JS = """() => {
  const shrink = (el, maxW, maxH, min) => {
    if (!el) return;
    let size = parseFloat(getComputedStyle(el).fontSize);
    while ((el.scrollWidth > maxW + 1 || el.scrollHeight > maxH + 1) && size > min) {
      el.style.fontSize = (--size) + 'px';
    }
  };
  const title = document.querySelector('.cover-title');
  if(title) shrink(title,952,330,75);
  const head = document.querySelector('.body-head');
  if(head) {
    shrink(head.querySelector('.heading'),952,165,48);
    const body=head.querySelector('.body-text');
    const maxH=(document.querySelector('.prompt-slide')?435:480)-body.getBoundingClientRect().top;
    shrink(body,952,maxH,29);
  }
  const frame=document.querySelector('.visual-frame');
  if(frame) {
    const inner=frame.querySelector('.visual-inner');
    const rect=inner.getBoundingClientRect();
    const inset=document.querySelector('.prompt-slide')?0:60;
    const scale=Math.min(1,(frame.clientWidth-inset)/rect.width,(frame.clientHeight-inset)/rect.height);
    inner.style.transform=`scale(${scale})`;
    inner.dataset.scale=String(scale);
  }
  const tip=document.querySelector('.tip-box');
  if(tip) shrink(tip,tip.clientWidth,150,24);
}"""


def prepare_page(pg):
    pg.evaluate("() => document.fonts.ready")
    pg.evaluate("() => Promise.all([...document.images].map(i => i.decode().catch(() => null)))")
    pg.evaluate(FIT_JS)


def validate_page(pg):
    return pg.evaluate("""() => {
      const issues=[];
      for(const q of ['.cover-copy','.body-head','.tip-box','.cta-title','.cta-card','.save']) {
        const e=document.querySelector(q);if(!e)continue;
        const r=e.getBoundingClientRect();
        if(r.right>1040 || r.left<40 || r.bottom>1280 || e.scrollWidth>e.clientWidth+2) issues.push(q+' bounds');
      }
      const head=document.querySelector('.body-head');
      if(head && head.getBoundingClientRect().bottom>492) issues.push('body/visual overlap');
      const cover=document.querySelector('.cover-copy');
      if(cover && cover.getBoundingClientRect().bottom>638) issues.push('cover/photo overlap');
      const inner=document.querySelector('.visual-inner');
      if(inner && Number(inner.dataset.scale)<0.58) issues.push('visual too small');
      const prompt=document.querySelector('.prompt-copy');
      if(prompt && parseFloat(getComputedStyle(prompt).fontSize)*Number(inner.dataset.scale)<35)issues.push('prompt too small');
      if(head && document.querySelector('.prompt-slide') && head.getBoundingClientRect().bottom>450)issues.push('prompt header overlap');
      if([...document.images].some(i=>!i.complete||!i.naturalWidth))issues.push('image missing');
      return issues;
    }""")
