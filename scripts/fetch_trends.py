"""Fetch public Google Trends daily search topics for India.

This is a lightweight topic-discovery signal, not a guarantee of YouTube virality.
The workflow continues with a clearly marked fallback if the public feed is unavailable.
"""
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
import json

URL = "https://trends.google.com/trending/rss?geo=IN"
OUT = Path("output")
OUT.mkdir(exist_ok=True)

def main():
    result = {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": URL,
        "country": "IN",
        "status": "unavailable",
        "topics": [],
        "note": "Public trends feed could not be fetched; use the evergreen story pack."
    }
    try:
        request = Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; ATPShortsBot/1.0)"})
        with urlopen(request, timeout=20) as response:
            xml_data = response.read()
        root = ElementTree.fromstring(xml_data)
        topics = []
        for item in root.findall(".//item"):
            title = (item.findtext("title") or "").strip()
            traffic = (item.findtext("{https://trends.google.com/trending/rss}approx_traffic") or "").strip()
            if title and title not in topics:
                topics.append({"topic": title, "approx_traffic": traffic or "Not provided"})
            if len(topics) >= 20:
                break
        if topics:
            result.update({
                "status": "ok",
                "topics": topics,
                "note": "Google Trends India daily search topics. Search interest is not YouTube view data."
            })
    except Exception as exc:
        result["note"] = f"Trend feed unavailable ({type(exc).__name__}); evergreen story pack remains available."
    (OUT / "trending-topics-in.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [
        "# India Trending Search Topics",
        "",
        f"Fetched: {result['fetched_at_utc']}",
        f"Status: {result['status']}",
        f"Source: {URL}",
        "",
        result["note"],
        ""
    ]
    for index, item in enumerate(result["topics"], 1):
        md.append(f"{index}. **{item['topic']}** — {item['approx_traffic']}")
    if not result["topics"]:
        md.append("No live topics were returned in this run.")
    (OUT / "trending-topics-in.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Trend scan status: {result['status']}; topics: {len(result['topics'])}")

if __name__ == "__main__":
    main()
