#!/usr/bin/env python3
"""Billing Explained videos for mysurgassist.com.au.

Builds one page per video at /resources/billing-explained/<slug>/ and the
Billing Explained section on /resources/, from tools/videos.json (titles,
descriptions, lengths and the approved scripts, in posting order).

Videos and covers live in /assets/videos/<slug>.mp4 and <slug>.jpg.
Safe to run again: the Resources section sits between marker comments and is
replaced, and the video pages are rewritten whole.

Run from the repo root:  python3 tools/videos.py
Then run tools/seo.py and tools/analytics.py.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = json.loads((ROOT / "tools/videos.json").read_text(encoding="utf-8"))
TEMPLATE = ROOT / "resources/how-you-get-paid/index.html"
RES = ROOT / "resources/index.html"
BASE = "/resources/billing-explained/"
SITE = "https://www.mysurgassist.com.au"
N = len(VIDEOS)

START, END = "<!-- billing-explained -->", "<!-- /billing-explained -->"
CSS_START, CSS_END = "/* billing-explained */", "/* /billing-explained */"

e = html.escape

# ---------- shared CSS (desktop, then phone rules inside the page's own media query) ----------
CSS = CSS_START + """
.vrow{box-sizing:border-box;width:100%;display:grid;grid-template-columns:72px minmax(0,1fr) 64px;gap:20px;align-items:center;min-height:40px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,0.09);color:#ffffff}
.vrow .vn{font-size:10.5px;color:rgba(255,255,255,0.45)}
.vrow .vt{font-family:'Bebas Neue',sans-serif;font-size:22px;letter-spacing:1.4px;line-height:1;color:rgba(255,255,255,0.62)}
.vrow .vl{font-size:10.5px;text-align:right;color:rgba(255,255,255,0.5)}
.vrow:hover .vt{color:#5bb8f5}
.vrow.on .vn{color:#5bb8f5}.vrow.on .vt{color:#ffffff}
.bx-player{position:relative;display:block;width:405px;height:720px;border-radius:6px;overflow:hidden;border:1px solid rgba(255,255,255,0.12);background:#0a0b16}
.bx-player img{display:block;width:100%;height:100%;object-fit:cover}
.play{position:absolute;left:50%;top:84%;width:84px;height:84px;margin:-42px 0 0 -42px;border-radius:50%;border:1px solid rgba(255,255,255,0.7);background:rgba(8,8,11,0.35);display:flex;align-items:center;justify-content:center}
.bx-player:hover .play{border-color:#5bb8f5}
.vplayer video{display:block;width:405px;height:720px;border-radius:6px;border:1px solid rgba(255,255,255,0.12);background:#0a0b16}
.vscript p{margin:0 0 18px 0;font-size:16px;line-height:1.8;color:rgba(255,255,255,0.78)}
.vnav a{display:flex;flex-direction:column;gap:8px;max-width:520px}
.vnav .vnt{font-family:'Bebas Neue',sans-serif;font-size:26px;letter-spacing:1.4px;line-height:1;color:#ffffff}
.vnav a:hover .vnt{color:#5bb8f5}
""" + CSS_END

CSS_PHONE = CSS_START + """
.bx > .bx-player{order:-1;align-self:center;width:250px !important;height:444px !important}
.play{width:60px;height:60px;margin:-30px 0 0 -30px}
.vrow{grid-template-columns:52px minmax(0,1fr) 44px;gap:10px;min-height:44px;padding:8px 0}
.vrow .vt{font-size:20px;letter-spacing:1.2px;line-height:1.05}
.bx-title{font-size:36px !important}
.vgrid > .vplayer{order:-1;position:static !important;width:100% !important;display:flex;justify-content:center}
.vplayer video{width:300px;height:533px}
.vnav{flex-direction:column !important;gap:22px !important}
.vnav a{align-items:flex-start !important;text-align:left !important}
.vnav .vnt{font-size:22px}
""" + CSS_END


def add_css(page: str) -> str:
    """Desktop rules before the phone media query, phone rules inside it."""
    page = re.sub(re.escape(CSS_START) + ".*?" + re.escape(CSS_END) + "\n?", "", page, flags=re.S)
    i = page.index("@media (max-width: 767px){")
    page = page[:i] + CSS + "\n" + page[i:]
    j = page.index("@media (max-width: 767px){") + len("@media (max-width: 767px){")
    return page[:j] + "\n" + CSS_PHONE + page[j:]


def url(v):
    return BASE + v["slug"] + "/"


# ---------- the Resources section ----------
def section() -> str:
    first = VIDEOS[0]
    rows = "".join(
        f'<a class="vrow{" on" if i == 0 else ""}" href="{url(v)}" data-i="{i}">'
        f'<span class="micro vn">[ {i + 1:02d} ]</span><span class="vt">{e(v["title"])}</span>'
        f'<span class="micro vl">{v["len"]}</span></a>'
        for i, v in enumerate(VIDEOS)
    )
    data = json.dumps([{"t": v["title"], "d": v["desc"], "len": v["len"], "u": url(v),
                        "img": f'/assets/videos/{v["slug"]}.jpg'} for v in VIDEOS], ensure_ascii=False)
    return f"""{START}
<section id="billing-explained" style="width: 1440px; box-sizing: border-box; flex-shrink: 0; padding: 96px 48px; background: linear-gradient(180deg, #08080b 0%, #0a0c1c 55%, #08080b 100%); display: flex; flex-direction: column; gap: 48px; border-top: 1px solid rgba(255,255,255,0.08);">
<div style="display: flex; flex-direction: column; gap: 18px; max-width: 900px;"><div class="micro" style="color: rgba(255,255,255,0.55);">[ Billing Explained ]</div><h2 style="margin: 0; font-family: 'Instrument Serif', serif; font-weight: 400; font-size: 42px; line-height: 1.12; letter-spacing: -0.3px; color: #ffffff;">15 short videos. <em style="font-style: italic;">The ins and outs of surgical assistant billing.</em></h2></div>
<div class="bx" style="display: grid; grid-template-columns: minmax(0, 1fr) 405px; gap: 72px; align-items: start;">
<div style="display: flex; flex-direction: column; gap: 36px;">
<div style="display: flex; flex-direction: column; gap: 14px;">
<div class="micro" id="bx-n" style="color: rgba(255,255,255,0.55);">[ 01 of {N} ]</div>
<div class="bx-title" id="bx-t" style="font-family: 'Bebas Neue', sans-serif; font-size: 44px; letter-spacing: 1.8px; line-height: 1; color: #ffffff;">{e(first["title"])}</div>
<p id="bx-d" style="margin: 0; font-size: 15px; line-height: 1.7; color: rgba(255,255,255,0.74);">{e(first["desc"])}</p>
<a id="bx-link" href="{url(first)}" class="micro" style="align-self: flex-start; font-size: 10.5px; color: #ffffff; padding-bottom: 3px; border-bottom: 1px solid rgba(255,255,255,0.5);">Watch and read the script &rarr;</a>
</div>
<div style="display: flex; flex-direction: column; border-top: 1px solid rgba(255,255,255,0.14);">{rows}</div>
</div>
<a class="bx-player" id="bx-player" href="{url(first)}" aria-label="Watch {e(first["title"])}"><img id="bx-img" src="/assets/videos/{first["slug"]}.jpg" alt="" width="405" height="720" loading="lazy"><span class="play"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linejoin="round"/></svg></span><span class="micro" id="bx-len" style="position: absolute; right: 14px; bottom: 14px; font-size: 10.5px; color: rgba(255,255,255,0.85);">[ {first["len"]} ]</span></a>
</div>
</section>
<script>
(function(){{
  var V={data};
  var rows=document.querySelectorAll('#billing-explained .vrow');
  function $(id){{return document.getElementById(id);}}
  rows.forEach(function(r){{r.addEventListener('click',function(ev){{
    if(window.innerWidth<768) return;
    ev.preventDefault();
    var i=+r.getAttribute('data-i'),v=V[i];
    rows.forEach(function(x){{x.classList.toggle('on',x===r);}});
    $('bx-n').textContent='[ '+String(i+1).padStart(2,'0')+' of {N} ]';
    $('bx-t').textContent=v.t;$('bx-d').textContent=v.d;
    $('bx-link').href=v.u;$('bx-player').href=v.u;$('bx-player').setAttribute('aria-label','Watch '+v.t);
    $('bx-img').src=v.img;$('bx-len').textContent='[ '+v.len+' ]';
  }});}});
}})();
</script>
{END}"""


def build_resources():
    page = RES.read_text(encoding="utf-8")
    page = re.sub(re.escape(START) + ".*?" + re.escape(END) + "\n?", "", page, flags=re.S)
    marker = '<section style="width: 1440px; min-height: 440px;'
    i = page.index(marker)
    page = page[:i] + section() + "\n" + page[i:]
    RES.write_text(add_css(page), encoding="utf-8")
    print("resources/index.html                          Billing Explained section")


# ---------- one page per video ----------
def paragraphs(v):
    text = " ".join(v["script"])
    if v["slug"] == "overview":  # one paragraph per billing type
        keys = ["No Gap.", "Known Gap.", "Gap. The patient", "Self funded.", "Hourly rate.", "WorkCover and CTP.", "There are endless"]
        for k in keys:
            text = text.replace(" " + k, "\n" + k)
        return text.split("\n")
    return v["script"]


def video_page(i: int, tpl: str) -> str:
    v = VIDEOS[i]
    head_end = tpl.index('<section class="hero"')
    head = tpl[:head_end]
    hero = tpl[head_end:tpl.index("</section>", head_end) + len("</section>")]
    tail = tpl[tpl.index("<!-- FOOTER."):]
    # drop the stats counter script, keep the menu script
    tail = re.sub(r"\n<script>\n\(function\(\)\{\n  var stats=.*?</script>", "", tail, flags=re.S)
    page_url = SITE + url(v)
    head = head.replace(SITE + "/resources/how-you-get-paid/", page_url)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", head, flags=re.S)
    head = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE}/assets/videos/{v["slug"]}.jpg">', head)
    head = add_css(head)

    bg = re.findall(r'<img src="/assets/(?:mark|outline-mask)\.png"[^>]*>', hero)
    header = re.search(r"<header .*?</header>", hero, re.S).group(0)
    prev_v = VIDEOS[i - 1] if i > 0 else None
    next_v = VIDEOS[i + 1] if i < N - 1 else None
    def nav(w, label, align):
        if not w:
            return "<span></span>"
        return (f'<a href="{url(w)}" style="align-items: {align}; text-align: {"right" if align == "flex-end" else "left"};">'
                f'<span class="micro" style="font-size: 10.5px; color: rgba(255,255,255,0.5);">{label}</span>'
                f'<span class="vnt">{e(w["title"])}</span></a>')
    script = "".join(f"<p>{e(p)}</p>" for p in paragraphs(v))
    body = f"""<section class="hero" style="width: 1440px; box-sizing: border-box; position: relative; flex-shrink: 0; padding: 150px 48px 96px; background: linear-gradient(180deg, #0a0b16 0%, #08080b 70%); overflow: hidden;">
{chr(10).join(bg)}
{header}<div style="position: absolute; left: 48px; top: 96px;"><a href="/resources/#billing-explained" class="micro" style="font-size: 10.5px; color: rgba(255,255,255,0.5);">&larr; &nbsp;Billing Explained</a></div>
<div class="vgrid" style="position: relative; display: grid; grid-template-columns: minmax(0, 1fr) 405px; gap: 96px; align-items: start;">
<div style="display: flex; flex-direction: column; gap: 22px;">
<div class="micro" style="color: rgba(255,255,255,0.6);">[ Billing Explained &middot; {i + 1:02d} of {N} ]</div>
<h1 style="margin: 0; font-family: 'Bebas Neue', sans-serif; font-weight: 400; font-size: 84px; line-height: 0.95; letter-spacing: 3px; color: #ffffff;">{e(v["title"])}</h1>
<p style="margin: 0; max-width: 680px; font-size: 18px; line-height: 1.7; color: rgba(255,255,255,0.82);">{e(v["desc"])}</p>
<div style="display: flex; flex-direction: column; gap: 18px; padding-top: 22px; margin-top: 10px; border-top: 1px solid rgba(255,255,255,0.12); max-width: 680px;"><div class="micro" style="color: rgba(255,255,255,0.55);">[ The Script ]</div><div class="vscript">{script}</div></div>
</div>
<div class="vplayer" style="position: sticky; top: 40px;"><video controls playsinline preload="metadata" poster="/assets/videos/{v["slug"]}.jpg" width="405" height="720"><source src="/assets/videos/{v["slug"]}.mp4" type="video/mp4"></video></div>
</div>
<div class="vnav" style="position: relative; display: flex; justify-content: space-between; gap: 48px; margin-top: 80px; padding-top: 26px; border-top: 1px solid rgba(255,255,255,0.12);">{nav(prev_v, "&larr; &nbsp;Previous", "flex-start")}{nav(next_v, "Next &nbsp;&rarr;", "flex-end")}</div>
</section>
"""
    return head + body + "\n" + tail


def build_pages():
    tpl = TEMPLATE.read_text(encoding="utf-8")
    for i, v in enumerate(VIDEOS):
        out = ROOT / "resources/billing-explained" / v["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(video_page(i, tpl), encoding="utf-8")
        print(f"resources/billing-explained/{v['slug']}/index.html")
    # the folder itself goes to the section on Resources
    stub = ROOT / "resources/billing-explained/index.html"
    stub.write_text('<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>Billing Explained | MySurgAssist</title>'
                    '<meta http-equiv="refresh" content="0; url=/resources/#billing-explained">'
                    '<link rel="canonical" href="https://www.mysurgassist.com.au/resources/"></head>'
                    '<body><a href="/resources/#billing-explained">Billing Explained</a></body></html>\n', encoding="utf-8")


if __name__ == "__main__":
    build_resources()
    build_pages()
