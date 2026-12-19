"""
Multi-Category UI/UX Discovery Collectors v2 (Strict Anti-Noise Filtering).
Eliminates backend/interview/roadmap noise (e.g. 'system-design-mastery') and
strictly surfaces real UI/UX kits, game HUD/shaders, mobile UI libraries, and
live web motion demos. Pure Python stdlib — $0 API cost.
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


USER_AGENT = "UIUXRadarBot/2.0 (+https://github.com/turfin-logic/uiux-radar-bot)"

DESIGN_RSS_FEEDS = [
    ("Codrops (Web Motion & Creative UI)", "WEBSITE", "https://tympanus.net/codrops/feed/", 8),
    ("Smashing Magazine (UX & Design Systems)", "WEBSITE", "https://www.smashingmagazine.com/feed/", 6),
    ("CSS-Tricks (CSS & Micro-Interactions)", "MATERIAL", "https://css-tricks.com/feed/", 6),
]

# Hard noise blocklist so backend/interview/LLM-wrapper repos never pollute UI/UX drops
_NON_UI_NOISE = (
    "system-design",
    "system design",
    "interview",
    "leetcode",
    "roadmap",
    "awesome-",
    "prompt-engineering",
    "trading-bot",
    "crypto-bot",
    "mcp-server",
)

_UI_PROOF_WORDS = (
    "ui", "ux", "component", "components", "design system", "design-system",
    "tailwind", "shadcn", "css", "animation", "motion", "shader", "hud",
    "theme", "icon", "icons", "font", "typography", "swiftui", "flutter",
    "react native", "expo", "godot", "unity", "threejs", "webgl", "canvas",
    "svg", "lottie", "layout", "figma", "palette", "token", "micro-interaction",
)


def _http_get(url: str, token: str = "", accept: str = "*/*", timeout: int = 14) -> str:
    if not is_safe_public_url(url):
        raise ValueError(f"Blocked unsafe URL: {url}")
    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def is_genuine_uiux(title: str, description: str, topics: Optional[List[str]] = None) -> bool:
    blob = f"{title} {description} {' '.join(topics or [])}".lower()
    if any(bad in blob for bad in _NON_UI_NOISE):
        return False
    return any(re.search(r"\b" + re.escape(w) + r"\b", blob) for w in _UI_PROOF_WORDS)


def _classify_category(text: str, default_cat: str = "WEBSITE") -> str:
    blob = (text or "").lower()
    if any(k in blob for k in ("godot", "unity", "game ui", "hud", "shader", "bevy", "unreal", "pixel art", "rpg")):
        return "GAME"
    if any(k in blob for k in ("swiftui", "flutter", "react native", "expo", "jetpack compose", "ios", "android", "mobile")):
        return "APP"
    if any(k in blob for k in ("icon", "font", "lottie", "3d", "threejs", "webgl", "svg", "palette", "token", "animation", "motion", "glsl", "css")):
        return "MATERIAL"
    return default_cat


def fetch_github_uiux_repos(
    token: str = "",
    days_back: int = 45,
    limit: int = 18,
    fetcher: Optional[Callable[[str, str], str]] = None,
) -> Tuple[List[Dict], Dict]:
    """Discovers strictly verified UI/UX component libraries, game HUDs/shaders, and mobile UI kits."""
    since = (datetime.now(timezone.utc) - timedelta(days=days_back)).strftime("%Y-%m-%d")
    queries = [
        ("WEBSITE", f"(topic:ui-components OR topic:design-system OR topic:shadcn OR topic:tailwindcss) created:>={since} stars:>=20"),
        ("GAME", f"(topic:godot-ui OR topic:game-ui OR topic:shaders OR \"game hud\") created:>={since} stars:>=10"),
        ("APP", f"(topic:swiftui OR topic:flutter-ui OR topic:react-native-ui OR topic:jetpack-compose) created:>={since} stars:>=15"),
        ("MATERIAL", f"(topic:icons OR topic:animation OR topic:threejs OR topic:webgl OR topic:micro-interactions) created:>={since} stars:>=15"),
    ]
    get_fn = fetcher or (lambda u, t: _http_get(u, token=t, accept="application/vnd.github+json"))
    seen = set()
    items: List[Dict] = []

    for default_cat, q in queries:
        encoded = urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": 8})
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
            full_name = scrub_text(repo.get("full_name") or "", 120)
            desc = scrub_text(repo.get("description") or "", 260)
            topics = repo.get("topics") or []
            if not is_genuine_uiux(full_name, desc, topics):
                continue
            seen.add(html_url)

            homepage = str(repo.get("homepage") or "").strip()
            if homepage and (not is_safe_public_url(homepage) or "github.com" in homepage.lower()):
                homepage = ""
            stars = int(repo.get("stargazers_count") or 0)
            lic = (repo.get("license") or {}).get("spdx_id") or "UNSPECIFIED"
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

    # Prefer repos that have a real live demo_url + high stars
    items.sort(key=lambda x: (1 if x.get("demo_url") else 0, x.get("stars", 0)), reverse=True)
    items = items[:limit]
    return items, {"source": "GitHub UI/UX", "status": "ok" if items else "no_results", "count": len(items)}


def fetch_design_rss_feeds(
    fetcher: Optional[Callable[[str], str]] = None,
) -> Tuple[List[Dict], List[Dict]]:
    """Collects verified design breakdowns and motion tutorials from Codrops, Smashing, CSS-Tricks."""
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

        all_items.extend(items)
        health.append({"source": name, "status": "ok" if items else "no_results", "count": len(items)})

    return all_items, health
