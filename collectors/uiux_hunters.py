"""
Multi-Category UI/UX Discovery Collectors (Games, Mobile Apps, Websites, Creative Material).
100% pure Python stdlib — zero API keys required.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from typing import Callable, Dict, List, Optional, Tuple

from engine.re_inspector import is_safe_public_url, scrub_text


USER_AGENT = "UIUXRadarBot/1.0 (+https://github.com/turfin-logic/uiux-radar-bot)"

DESIGN_RSS_FEEDS = [
    ("Codrops (Web Motion & Creative UI)", "WEBSITE", "https://tympanus.net/codrops/feed/", 8),
    ("Smashing Magazine (UX & Design Systems)", "WEBSITE", "https://www.smashingmagazine.com/feed/", 6),
    ("CSS-Tricks (CSS & Micro-Interactions)", "MATERIAL", "https://css-tricks.com/feed/", 6),
    ("Product Hunt (App & UI Launches)", "APP", "https://www.producthunt.com/feed", 8),
]


def _http_get(url: str, token: str = "", accept: str = "*/*", timeout: int = 14) -> str:
    if not is_safe_public_url(url):
        raise ValueError(f"Blocked unsafe URL: {url}")
    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _classify_category(text: str, default_cat: str = "WEBSITE") -> str:
    blob = (text or "").lower()
    if any(k in blob for k in ("godot", "unity", "game ui", "hud", "shader", "bevy", "unreal", "pixel art", "rpg")):
        return "GAME"
    if any(k in blob for k in ("swiftui", "flutter", "react native", "expo", "jetpack compose", "ios", "android", "mobile")):
        return "APP"
    if any(k in blob for k in ("icon", "font", "lottie", "3d", "threejs", "webgl", "svg", "palette", "token", "animation", "motion", "glsl")):
        return "MATERIAL"
    return default_cat


def fetch_github_uiux_repos(
    token: str = "",
    days_back: int = 30,
    limit: int = 16,
    fetcher: Optional[Callable[[str, str], str]] = None,
) -> Tuple[List[Dict], Dict]:
    """Discovers verified open-source UI/UX libraries, game UIs, mobile kits, and motion tools on GitHub."""
    since = (datetime.now(timezone.utc) - timedelta(days=days_back)).strftime("%Y-%m-%d")
    queries = [
        ("WEBSITE", f"(design-system OR shadcn OR tailwind OR ui-components OR framer-motion) created:>={since} stars:>=25"),
        ("GAME", f"(\"game ui\" OR godot-ui OR \"hud\" OR shader) created:>={since} stars:>=15"),
        ("APP", f"(swiftui OR \"react native\" OR flutter OR \"jetpack compose\") ui created:>={since} stars:>=20"),
        ("MATERIAL", f"(icons OR lottie OR threejs OR webgl OR micro-interactions) created:>={since} stars:>=20"),
    ]
    get_fn = fetcher or (lambda u, t: _http_get(u, token=t, accept="application/vnd.github+json"))
    seen = set()
    items: List[Dict] = []

    for default_cat, q in queries:
        encoded = urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": 6})
        url = f"https://api.github.com/search/repositories?{encoded}"
        try:
            data = json.loads(get_fn(url, token))
        except Exception as exc:
            print(f"[WARN] GitHub UI/UX query ({default_cat}) failed gracefully: {exc}")
            continue

        for repo in data.get("items") or []:
            html_url = str(repo.get("html_url") or "").strip()
            if not html_url or html_url in seen or not is_safe_public_url(html_url):
                continue
            seen.add(html_url)
            full_name = scrub_text(repo.get("full_name") or "", 120)
            desc = scrub_text(repo.get("description") or "", 260)
            homepage = str(repo.get("homepage") or "").strip()
            if homepage and not is_safe_public_url(homepage):
                homepage = ""
            stars = int(repo.get("stargazers_count") or 0)
            lic = (repo.get("license") or {}).get("spdx_id") or "UNSPECIFIED"
            topics = repo.get("topics") or []
            cat = _classify_category(f"{full_name} {desc} {' '.join(topics)}", default_cat=default_cat)
            items.append(
                {
                    "id": f"gh:{full_name.lower()}",
                    "category": cat,
                    "source": "GitHub Open-Source UI/UX",
                    "title": full_name,
                    "description": desc,
                    "url": html_url,
                    "demo_url": homepage,
                    "stars": stars,
                    "license": lic,
                    "language": str(repo.get("language") or ""),
                    "topics": topics[:6],
                }
            )

    items.sort(key=lambda x: x.get("stars", 0), reverse=True)
    items = items[:limit]
    return items, {"source": "GitHub UI/UX", "status": "ok" if items else "no_results", "count": len(items)}


def fetch_design_rss_feeds(
    fetcher: Optional[Callable[[str], str]] = None,
) -> Tuple[List[Dict], List[Dict]]:
    """Collects verified articles, motion breakdowns, and UI launches from top design RSS/Atom feeds."""
    get_fn = fetcher or (lambda u: _http_get(u))
    all_items: List[Dict] = []
    health: List[Dict] = []

    for name, default_cat, url, lim in DESIGN_RSS_FEEDS:
        items: List[Dict] = []
        try:
            xml_text = get_fn(url)
            root = ET.fromstring(xml_text)
        except Exception as exc:
            health.append({"source": name, "status": "error", "count": 0, "detail": str(exc)[:80]})
            continue

        channel = root.find("channel")
        if channel is not None:
            for entry in channel.findall("item")[:lim]:
                title = scrub_text(re.sub(r"<[^>]+>", " ", entry.findtext("title") or ""), 160)
                link = (entry.findtext("link") or "").strip()
                desc = scrub_text(re.sub(r"<[^>]+>", " ", entry.findtext("description") or ""), 240)
                if title and is_safe_public_url(link):
                    cat = _classify_category(f"{title} {desc}", default_cat=default_cat)
                    items.append(
                        {
                            "id": f"rss:{link.lower()}",
                            "category": cat,
                            "source": name,
                            "title": title,
                            "description": desc,
                            "url": link,
                            "demo_url": link,
                            "stars": 0,
                            "license": "STUDY_REFERENCE_ONLY",
                        }
                    )
        else:
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            entries = root.findall("atom:entry", ns) or root.findall("entry")
            for entry in entries[:lim]:
                t_el = entry.find("atom:title", ns)
                if t_el is None:
                    t_el = entry.find("title")
                l_el = entry.find("atom:link", ns)
                if l_el is None:
                    l_el = entry.find("link")
                c_el = entry.find("atom:summary", ns)
                if c_el is None:
                    c_el = entry.find("atom:content", ns)
                title = scrub_text(re.sub(r"<[^>]+>", " ", (t_el.text if t_el is not None else "") or ""), 160)
                link = ((l_el.attrib.get("href") if l_el is not None else "") or "").strip()
                desc = scrub_text(re.sub(r"<[^>]+>", " ", (c_el.text if c_el is not None else "") or ""), 240)
                if title and is_safe_public_url(link):
                    cat = _classify_category(f"{title} {desc}", default_cat=default_cat)
                    items.append(
                        {
                            "id": f"atom:{link.lower()}",
                            "category": cat,
                            "source": name,
                            "title": title,
                            "description": desc,
                            "url": link,
                            "demo_url": link,
                            "stars": 0,
                            "license": "STUDY_REFERENCE_ONLY",
                        }
                    )

        all_items.extend(items)
        health.append({"source": name, "status": "ok" if items else "no_results", "count": len(items)})

    return all_items, health
