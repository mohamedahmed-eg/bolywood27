#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يجلب أحدث فيديوهات القناة من YouTube RSS ويضيف الجديد إلى episodes.json"""
import json, re, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CHANNEL_ID = "UCN3tRmD4H9CNEjURu93jP9g"
RSS = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
ROOT = Path(__file__).parent
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2005"}

def parse_title(title):
    m = re.search(r"الحلقة\s*(\d+)", title)
    episode = int(m.group(1)) if m else ""
    series = re.sub(r"^مسلسل\s+", "", title)
    series = re.split(r"الحلقة\s*\d+", series)[0].strip(" -–|")
    hook = ""
    if m:
        hook = title[m.end():].strip(" -–|")
    return series or "مسلسل هندي", episode, hook

def main():
    data = urllib.request.urlopen(RSS, timeout=30).read()
    root = ET.fromstring(data)
    eps_path = ROOT / "episodes.json"
    eps = json.loads(eps_path.read_text(encoding="utf-8"))
    known = {e["video_id"] for e in eps}
    added = 0
    for entry in root.findall("a:entry", NS):
        vid = entry.findtext("yt:videoId", namespaces=NS)
        if not vid or vid in known:
            continue
        title = entry.findtext("a:title", namespaces=NS) or ""
        date = (entry.findtext("a:published", namespaces=NS) or "")[:10]
        series, episode, hook = parse_title(title)
        summary = (f"في ملخص الحلقة {episode} من مسلسل {series}، {hook}. "
                   f"تابع معنا أهم أحداث الحلقة وتطوراتها لحظة بلحظة بالعربي، "
                   f"واكتشف ما سيحدث في الحلقات القادمة من {series}.") if hook else \
                  (f"ملخص الحلقة {episode} من مسلسل {series} بالعربي، "
                   f"أهم الأحداث والتطورات لحظة بلحظة، وحلقة جديدة كل يوم على قناة بوليود في ملخص.")
        eps.append({"title": title, "series": series, "episode": episode,
                    "video_id": vid, "date": date, "summary": summary,
                    "keywords": [series, f"{series} الحلقة {episode}", f"ملخص {series}",
                                 "مسلسلات هندية مدبلجة", "بوليود في ملخص"]})
        added += 1
    eps.sort(key=lambda e: e.get("date", ""), reverse=True)
    eps_path.write_text(json.dumps(eps, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Added {added} new episode(s); total {len(eps)}")

if __name__ == "__main__":
    main()
