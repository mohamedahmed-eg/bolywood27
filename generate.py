#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد موقع «بوليود في ملخص» الثابت من episodes.json"""
import json, html, os, re, unicodedata
from pathlib import Path

BASE_URL = "https://mohamedahmed-eg.github.io/bolywood27"  # غيّر الدومين من هنا فقط
SITE_NAME = "بوليود في ملخص"
CHANNEL_URL = "https://www.youtube.com/@Bolywood27"
ROOT = Path(__file__).parent

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,'Segoe UI',Tahoma,Arial,sans-serif;background:#0f0a1e;color:#f5f0ff;line-height:1.8}
a{color:#ffb347;text-decoration:none}a:hover{text-decoration:underline}
header{background:linear-gradient(135deg,#2b1055,#7597de);padding:28px 16px;text-align:center}
header h1{margin:0;font-size:2rem}header p{margin:6px 0 0;opacity:.9}
main{max-width:900px;margin:0 auto;padding:20px 16px 48px}
.search{width:100%;padding:14px 16px;border-radius:14px;border:2px solid #6d4fc2;background:#1c1233;color:#fff;font-size:1rem;margin:8px 0 24px}
.card{background:#1c1233;border:1px solid #3a2766;border-radius:16px;padding:14px;margin:0 0 18px;display:flex;gap:14px;align-items:center}
.card img{width:160px;aspect-ratio:16/9;object-fit:cover;border-radius:10px;flex:none}
.card h2{margin:0 0 6px;font-size:1.05rem}.card time{color:#b9a8e3;font-size:.85rem}
.facade{position:relative;aspect-ratio:16/9;background:#000;border-radius:16px;overflow:hidden;cursor:pointer}
.facade img{width:100%;height:100%;object-fit:cover;opacity:.85}
.facade .play{position:absolute;inset:0;display:grid;place-items:center;font-size:4rem;color:#fff;text-shadow:0 2px 18px #000}
.facade iframe{width:100%;height:100%;border:0}
.kw span{display:inline-block;background:#2b1b52;border-radius:999px;padding:2px 12px;margin:3px;font-size:.85rem}
footer{text-align:center;padding:24px;color:#b9a8e3;border-top:1px solid #3a2766}
@media(max-width:560px){.card{flex-direction:column;align-items:stretch}.card img{width:100%}}
"""

SLUGS = {"رحلة لاكشمي": "rihlat-lakshmi", "حياة قلبي": "hayat-qalbi", "بارينيتي": "parineetii", "الفريق الأول": "alfareeq-alawal"}

def slugify(ep):
    series = ep.get("series","episode")
    for ar, en in SLUGS.items():
        if ar in series:
            num = f"-{ep['episode']}" if ep.get('episode') else ""
            return f"{en}{num}-{ep['video_id']}.html"
    s = unicodedata.normalize("NFKD", series).encode("ascii","ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+","-",s).strip("-").lower() or "episode"
    num = f"-{ep['episode']}" if ep.get('episode') else ""
    return f"{s}{num}-{ep['video_id']}.html"

def esc(x): return html.escape(str(x), quote=True)

def head(title, desc, url, image, keywords, extra=""):
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="google-site-verification" content="wBFg8TpW4XPWJ5yadsCkHSn428j08Sg089zSK38suoA" />
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(', '.join(keywords))}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:type" content="video.other"><meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(url)}"><meta property="og:image" content="{esc(image)}">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>{extra}</head>"""

def episode_page(ep, eps):
    fname = slugify(ep); url = f"{BASE_URL}/episodes/{fname}"
    thumb = f"https://i.ytimg.com/vi/{ep['video_id']}/hqdefault.jpg"
    ld = {"@context":"https://schema.org","@type":"VideoObject","name":ep["title"],
          "description":ep["summary"],"thumbnailUrl":[thumb],"uploadDate":ep["date"],
          "embedUrl":f"https://www.youtube-nocookie.com/embed/{ep['video_id']}",
          "contentUrl":f"https://www.youtube.com/watch?v={ep['video_id']}",
          "publisher":{"@type":"Organization","name":SITE_NAME,"url":CHANNEL_URL}}
    extra = f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>'
    others = "".join(
        f'<div class="card"><img loading="lazy" src="https://i.ytimg.com/vi/{o["video_id"]}/mqdefault.jpg" alt="{esc(o["title"])}"><div><h2><a href="{slugify(o)}">{esc(o["title"])}</a></h2><time>{esc(o["date"])}</time></div></div>'
        for o in eps if o["video_id"] != ep["video_id"]) or "<p>حلقات جديدة كل يوم إن شاء الله.</p>"
    page = head(f'{ep["title"]} | {SITE_NAME}', ep["summary"][:160], url, thumb, ep.get("keywords",[]), extra) + f"""
<body><header><h1><a href="../index.html" style="color:#fff">{SITE_NAME}</a></h1>
<p>ملخصات المسلسلات الهندية كل يوم بالعربي</p></header><main>
<h1>{esc(ep['title'])}</h1><p><time datetime="{esc(ep['date'])}">{esc(ep['date'])}</time> · {esc(ep.get('series',''))} · الحلقة {esc(ep.get('episode',''))}</p>
<div class="facade" data-id="{esc(ep['video_id'])}" role="button" aria-label="تشغيل الفيديو">
<img src="{thumb}" alt="{esc(ep['title'])}" fetchpriority="high"><div class="play">▶</div></div>
<h2>ملخص الحلقة</h2><p>{esc(ep['summary'])}</p>
<p>شاهد الملخص كاملًا على قناتنا: <a href="https://www.youtube.com/watch?v={esc(ep['video_id'])}" rel="noopener">يوتيوب</a>
· <a href="{CHANNEL_URL}" rel="noopener">اشترك في القناة</a></p>
<div class="kw">{''.join(f'<span>{esc(k)}</span>' for k in ep.get('keywords',[]))}</div>
<h2>حلقات أخرى</h2>{others}</main>
<footer>{SITE_NAME} — حلقة جديدة كل يوم 7 بالليل بتوقيت مصر</footer>
<script>document.querySelector('.facade').addEventListener('click',function(){{this.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+this.dataset.id+'?autoplay=1&rel=0" allow="autoplay;encrypted-media;picture-in-picture" allowfullscreen title="فيديو الحلقة"></iframe>';}});</script>
</body></html>"""
    (ROOT/"episodes").mkdir(exist_ok=True)
    (ROOT/"episodes"/fname).write_text(page, encoding="utf-8")
    return fname

def main():
    eps = json.loads((ROOT/"episodes.json").read_text(encoding="utf-8"))
    eps.sort(key=lambda e: e.get("date",""), reverse=True)
    files = [episode_page(ep, eps) for ep in eps]
    cards = "".join(
        f'<article class="card" data-search="{esc(ep.get("series",""))} {esc(ep.get("episode",""))} {esc(ep["title"])}">'
        f'<img loading="lazy" src="https://i.ytimg.com/vi/{ep["video_id"]}/mqdefault.jpg" alt="{esc(ep["title"])}">'
        f'<div><h2><a href="episodes/{slugify(ep)}">{esc(ep["title"])}</a></h2><time>{esc(ep["date"])}</time>'
        f'<p>{esc(ep["summary"][:140])}…</p></div></article>' for ep in eps)
    index = head(f"{SITE_NAME} | ملخصات المسلسلات الهندية كل يوم",
        "ملخصات سريعة ومفصلة للمسلسلات الهندية بالعربي كل يوم، حلقة جديدة كل يوم 7 بالليل بتوقيت مصر.",
        BASE_URL+"/", f"https://i.ytimg.com/vi/{eps[0]['video_id']}/hqdefault.jpg" if eps else "",
        ["ملخصات مسلسلات هندية","رحلة لاكشمي","مسلسلات هندية مدبلجة","بوليود في ملخص"]) + f"""
<body><header><h1>{SITE_NAME}</h1><p>ملخصات المسلسلات الهندية كل يوم بالعربي 🎬</p></header><main>
<input class="search" id="q" type="search" placeholder="ابحث برقم الحلقة أو اسم المسلسل…" aria-label="بحث">
{cards}</main><footer><a href="{CHANNEL_URL}" rel="noopener">قناتنا على يوتيوب</a> — حلقة جديدة كل يوم 7 بالليل بتوقيت مصر</footer>
<script>document.getElementById('q').addEventListener('input',function(){{var v=this.value.trim();document.querySelectorAll('.card').forEach(function(c){{c.style.display=c.dataset.search.includes(v)?'':'none';}});}});</script>
</body></html>"""
    (ROOT/"index.html").write_text(index, encoding="utf-8")
    urls = [BASE_URL+"/"] + [f"{BASE_URL}/episodes/{f}" for f in files]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "\n".join(f"<url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n"
    (ROOT/"sitemap.xml").write_text(sm, encoding="utf-8")
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"Generated index + {len(files)} episode page(s), sitemap.xml, robots.txt")

if __name__ == "__main__":
    main()
