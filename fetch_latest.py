#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يجلب أحدث فيديوهات القناتين من YouTube RSS ويضيف الجديد إلى episodes.json"""
import json, re, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CHANNELS = [
    {"id": "UCN3tRmD4H9CNEjURu93jP9g", "name": "بوليود في ملخص", "default_series": ""},
    {"id": "UCNdIlhZVuaJkHyYwCeMs7Rg", "name": "قصتك في ملخص", "default_series": "الفريق الأول"},
]
ROOT = Path(__file__).parent
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2005"}

def parse_title(title, default_series=""):
    m = re.search(r"الحلقة\s*(\d+)", title)
    episode = int(m.group(1)) if m else ""
    # قناة مخصصة لمسلسل واحد: اسم المسلسل ثابت مهما كان عنوان الفيديو،
    # والعنوان نفسه هو خطاف الحلقة (عناوين «الفريق الأول» خطافات بلا رقم حلقة)
    if default_series:
        hook = title[m.end():].strip(" -–|") if m else title.strip(" -–|")
        return default_series, episode, hook
    series = re.sub(r"^(?:ملخص|أحداث)\s+", "", title)
    series = re.sub(r"^مسلسل\s+", "", series)
    series = re.split(r"الحلقة\s*\d+", series)[0].strip(" -–|")
    hook = title[m.end():].strip(" -–|") if m else ""
    return series or "مسلسل هندي", episode, hook

def fetch_channel(channel, eps, known):
    rss = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel['id']}"
    data = urllib.request.urlopen(rss, timeout=30).read()
    root = ET.fromstring(data)
    added = 0
    for entry in root.findall("a:entry", NS):
        vid = entry.findtext("yt:videoId", namespaces=NS)
        if not vid or vid in known:
            continue
        title = entry.findtext("a:title", namespaces=NS) or ""
        date = (entry.findtext("a:published", namespaces=NS) or "")[:10]
        series, episode, hook = parse_title(title, channel["default_series"])
        ep_label = f"الحلقة {episode} " if episode else ""
        summary = (f"في ملخص {ep_label}من مسلسل {series}، {hook}. "
                   f"تابع معنا أهم أحداث الحلقة وتطوراتها لحظة بلحظة بالعربي، "
                   f"واكتشف ما سيحدث في الحلقات القادمة من {series}.") if hook else \
                  (f"ملخص {ep_label}من مسلسل {series} بالعربي، "
                   f"أهم الأحداث والتطورات لحظة بلحظة، وحلقة جديدة كل يوم على قناة {channel['name']}.")
        eps.append({"title": title, "series": series, "episode": episode,
                    "video_id": vid, "date": date, "summary": summary,
                    "keywords": [series, f"مسلسل {series}", f"ملخص {series}",
                                 f"{series} الحلقة {episode}" if episode else f"أحداث {series}",
                                 "مسلسلات هندية مدبلجة", channel["name"]]})
        known.add(vid)
        added += 1
    return added

def main():
    eps_path = ROOT / "episodes.json"
    eps = json.loads(eps_path.read_text(encoding="utf-8"))
    known = {e["video_id"] for e in eps}
    added = 0
    for channel in CHANNELS:
        try:
            n = fetch_channel(channel, eps, known)
            print(f"{channel['name']}: added {n}")
            added += n
        except Exception as exc:
            print(f"{channel['name']}: ERROR {exc}")
    eps.sort(key=lambda e: e.get("date", ""), reverse=True)
    eps_path.write_text(json.dumps(eps, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Added {added} new episode(s); total {len(eps)}")

if __name__ == "__main__":
    main()
