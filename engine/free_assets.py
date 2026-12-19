"""
Free, Zero-API-Key Design Asset Discovery (Iconify Public API: 200,000+ Open-Source SVGs).
Supports Phosphor (`ph`), Lucide (`lucide`), Tabler (`tabler`), Heroicons (`heroicons`),
and Game Icons (`game-icons`) for Websites, Mobile Apps, and Games!
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from typing import Callable, Dict, List, Optional


USER_AGENT = "UIUXRadarBot/3.0 (+https://github.com/turfin-logic/uiux-radar-bot)"

PREFERRED_SETS = {
    "ui": "lucide,ph,tabler,heroicons",
    "game": "game-icons,ph,lucide",
    "all": "",
}


def _http_get_json(url: str, timeout: int = 12) -> Dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def search_free_icons(
    query: str,
    pack: str = "all",
    limit: int = 12,
    fetcher: Optional[Callable[[str], Dict]] = None,
) -> Dict:
    """Searches 200,000+ MIT/CC0 SVG icons via Iconify's free public API (no API key needed)."""
    q = (query or "").strip()
    if not q:
        return {"query": "", "total": 0, "icons": []}

    params = {"query": q, "limit": str(min(max(1, limit), 30))}
    prefixes = PREFERRED_SETS.get(pack.lower(), "")
    if prefixes:
        params["prefixes"] = prefixes

    url = "https://api.iconify.design/search?" + urllib.parse.urlencode(params)
    get_fn = fetcher or _http_get_json
    try:
        data = get_fn(url)
    except Exception as exc:
        return {"query": q, "total": 0, "icons": [], "error": str(exc)}

    collections = data.get("collections") or {}
    results: List[Dict] = []
    for icon_id in data.get("icons") or []:
        if ":" not in icon_id:
            continue
        prefix, name = icon_id.split(":", 1)
        col = collections.get(prefix) or {}
        lic = (col.get("license") or {}).get("spdx") or "Open-Source"
        results.append(
            {
                "id": icon_id,
                "collection": col.get("name") or prefix,
                "license": lic,
                "svg_url": f"https://api.iconify.design/{prefix}/{name}.svg",
                "react_import_hint": f"<Icon icon=\"{icon_id}\" />",
            }
        )

    return {
        "query": q,
        "pack": pack,
        "total": int(data.get("total") or len(results)),
        "icons": results,
    }
