"""
UI/UX Curator, Balanced Multi-Category Ranker & Daily Reverse-Engineered Brief Formatter.
Guarantees balanced daily coverage across:
  [GAME] · [APP] · [WEBSITE] · [MATERIAL]
with extracted design tokens, UX psychology notes, and clean-room reuse guidance.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Set

from engine.re_inspector import reverse_engineer_ui_surface


CATEGORY_LABELS = {
    "GAME": "🎮 Game UI / HUD / Shaders",
    "APP": "📱 Mobile App UI & Flows",
    "WEBSITE": "🌐 Website / SaaS Design Systems",
    "MATERIAL": "✨ Creative Material / Motion / Tokens",
    "TYPOGRAPHY": "🔤 Typography, Foundries & Kinetic Text",
}


def _ux_why_it_works(item: Dict, re_info: Dict) -> str:
    cat = item.get("category", "WEBSITE")
    stack = re_info.get("detected_stack") or []
    ux = re_info.get("ux_checks") or []
    if cat == "GAME":
        return "Focused visual feedback & spatial hierarchy — study HUD clarity, state transitions, and juicy tactile micro-feedback."
    if cat == "APP":
        return "Touch-first ergonomics & thumb-zone flow — inspect navigation rhythm, gesture states, and low-friction onboarding."
    if stack:
        return f"Production-proven UI stack ({', '.join(stack[:3])}) with {', '.join(ux[:2]) or 'clean layout structure'} — strong reference for reusable component architecture."
    return "High-signal visual craft & interaction design — study spacing rhythm, typographic hierarchy, and state transitions."


def curate_and_reverse_engineer(
    items: List[Dict],
    seen_ids: Optional[Set[str]] = None,
    per_category: int = 2,
    max_total: int = 8,
    html_fetcher: Optional[Callable[[str], tuple[int, str]]] = None,
) -> List[Dict]:
    """Selects fresh items balanced across GAME/APP/WEBSITE/MATERIAL and runs live RE inspection."""
    seen = seen_ids or set()
    fresh = [it for it in items if it.get("id") not in seen]

    # Group by category, best stars / open-source first
    buckets: Dict[str, List[Dict]] = {"GAME": [], "APP": [], "WEBSITE": [], "MATERIAL": [], "TYPOGRAPHY": []}
    for it in fresh:
        cat = it.get("category", "WEBSITE")
        buckets.setdefault(cat, []).append(it)

    for cat in buckets:
        buckets[cat].sort(
            key=lambda x: (1 if x.get("source", "").startswith("GitHub") else 0, int(x.get("stars") or 0)),
            reverse=True,
        )

    selected: List[Dict] = []
    selected_ids: Set[str] = set()
    for cat in ("GAME", "APP", "WEBSITE", "MATERIAL", "TYPOGRAPHY"):
        for it in buckets.get(cat, [])[:per_category]:
            if len(selected) >= max_total:
                break
            selected.append(it)
            selected_ids.add(it["id"])

    # Fill any remaining slots up to max_total
    if len(selected) < max_total:
        for it in fresh:
            if len(selected) >= max_total:
                break
            if it["id"] not in selected_ids:
                selected.append(it)
                selected_ids.add(it["id"])

    curated: List[Dict] = []
    for it in selected:
        re_info = reverse_engineer_ui_surface(it, fetcher=html_fetcher)
        score = 50
        if re_info.get("verified_live"):
            score += 20
        if str(re_info.get("license_verdict", "")).startswith("REUSABLE"):
            score += 15
        if re_info.get("colors") or re_info.get("fonts") or re_info.get("detected_stack"):
            score += 10
        if re_info.get("motion_richness") in ("CINEMATIC_3D_MOTION", "RICH_INTERACTIVE_MOTION"):
            score += 8
        if int(it.get("stars") or 0) >= 50:
            score += 5

        enriched = dict(it)
        enriched["quality_score"] = min(99, score)
        enriched["re_inspection"] = re_info
        enriched["ux_insight"] = _ux_why_it_works(it, re_info)
        curated.append(enriched)

    curated.sort(key=lambda x: x.get("quality_score", 0), reverse=True)
    return curated


def format_uiux_brief(
    curated: List[Dict],
    total_scanned: int,
    source_health: Optional[List[Dict]] = None,
) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# 🎨 UI/UX Radar — Daily Verified & Reverse-Engineered Design Drops",
        "",
        f"- **Generated:** {now}",
        f"- **Total Sources Scanned:** `{total_scanned}` | **Verified & Reverse-Engineered Picks:** `{len(curated)}`",
        "",
    ]
    if source_health:
        lines.extend(["### 📡 Collector Health", "| Source | Status | Found |", "|---|---|---|"])
        for s in source_health:
            icon = "✅" if s.get("status") == "ok" else "⚠️"
            lines.append(f"| {s.get('source')} | {icon} `{s.get('status')}` | `{s.get('count', 0)}` |")
        lines.append("")

    lines.extend(["---", ""])

    for idx, it in enumerate(curated, 1):
        re_info = it.get("re_inspection") or {}
        cat_label = CATEGORY_LABELS.get(it.get("category", "WEBSITE"), it.get("category", "UI/UX"))
        live_badge = f"✅ HTTP {re_info.get('http_status')}" if re_info.get("verified_live") else "⚠️ Unverified/Offline"
        colors = ", ".join(f"`{c}`" for c in (re_info.get("colors") or [])[:6]) or "_none detected in static HTML_"
        fonts = ", ".join(f"`{f}`" for f in (re_info.get("fonts") or [])[:4]) or "_system / bundled_"
        stack = ", ".join(re_info.get("detected_stack") or []) or (it.get("language") or "Custom / Native")
        motion_tier = re_info.get("motion_richness") or "STATIC_MINIMAL"
        motion_sigs = ", ".join(re_info.get("motion_signals") or []) or "none"
        ux_checks = ", ".join(re_info.get("ux_checks") or []) or "manual audit needed"
        stars_txt = f" · `{it['stars']:,}⭐`" if it.get("stars") else ""

        lines.extend(
            [
                f"## {idx}. [{it['title']}]({it['url']}) — {cat_label}",
                f"- **Quality Score:** `{it['quality_score']}/99` | **Motion Tier:** `{motion_tier}` | **Live Check:** {live_badge}{stars_txt}",
                f"- **License Hygiene:** `{re_info.get('license_verdict', 'STUDY_PATTERNS_ONLY')}` | **Source:** `{it.get('source')}`",
                f"- **Summary:** {it.get('description') or 'Inspect link for live visuals.'}",
                f"- **🔬 Reverse-Engineered Stack:** {stack}",
                f"- **🎬 Motion & 3D Signals:** `{motion_sigs}`",
                f"- **🎨 Extracted Palette:** {colors}",
                f"- **🔤 Detected Fonts:** {fonts}",
                f"- **♿ UX & A11y Signals:** `{ux_checks}`",
                f"- **💡 Why It Works & How to Use:** {it.get('ux_insight')}",
                "",
            ]
        )
    return "\n".join(lines)


def load_seen_ids(path: str) -> Set[str]:
    if path and os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return set(json.load(fh).get("seen_ids", []))
        except Exception:
            pass
    return set()


def save_seen_ids(path: str, seen_ids: Set[str]) -> None:
    if not path:
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"seen_ids": sorted(seen_ids)[-3000:]}, fh, indent=2)
