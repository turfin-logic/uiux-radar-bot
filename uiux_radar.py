#!/usr/bin/env python3
"""
UI/UX Radar Bot v2 — Open-Source Daily UI/UX Hunter & Live Design-Token Reverse-Engineer.

Modes:
  1. Daily Autonomous Hunt:
       python uiux_radar.py --hunt --max 8
     Discovers verified UI/UX kits across Games, Apps, Websites, and Creative Material,
     extracts real CSS tokens, and builds `docs/index.html` visual gallery + daily brief.

  2. Instant URL Dissection (`--dissect`):
       python uiux_radar.py --dissect https://linear.app
     Reverse-engineers any live public website's real CSS stylesheets into:
       - vault/dissected/<domain>_tokens.css  (drop straight into your project!)
       - vault/dissected/<domain>_DESIGN.md   (feed straight into Antigravity/Claude!)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collectors.uiux_hunters import fetch_design_rss_feeds, fetch_github_uiux_repos
from engine.curator import curate_and_reverse_engineer, format_uiux_brief, load_seen_ids, save_seen_ids
from engine.gallery import generate_visual_gallery
from engine.re_inspector import generate_design_md, generate_tokens_css, reverse_engineer_ui_surface

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE_DIR, "vault")
DISSECT_DIR = os.path.join(VAULT_DIR, "dissected")
SEEN_PATH = os.path.join(VAULT_DIR, "seen_uiux.json")
LATEST_MD = os.path.join(VAULT_DIR, "latest_uiux_brief.md")
LATEST_JSON = os.path.join(VAULT_DIR, "latest_uiux_catalog.json")
GALLERY_HTML = os.path.join(BASE_DIR, "docs", "index.html")


def run_dissect(url: str) -> dict:
    host = (urlparse(url).hostname or "site").lower()
    slug = re.sub(r"[^a-z0-9._-]+", "_", host).strip("_") or "site"
    print(f"[*] Reverse-engineering UI/UX tokens from: {url}")
    re_info = reverse_engineer_ui_surface(
        {"title": host, "url": url, "demo_url": url, "license": "STUDY_PATTERNS_ONLY"}
    )
    os.makedirs(DISSECT_DIR, exist_ok=True)
    css_path = os.path.join(DISSECT_DIR, f"{slug}_tokens.css")
    md_path = os.path.join(DISSECT_DIR, f"{slug}_DESIGN.md")

    with open(css_path, "w", encoding="utf-8") as fh:
        fh.write(generate_tokens_css(host, re_info))
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(generate_design_md(host, re_info))

    print(f"[+] Status: HTTP {re_info['http_status']} | Stylesheets parsed: {re_info['stylesheets_parsed']}")
    print(f"[+] Colors ({len(re_info['colors'])}): {', '.join(re_info['colors'][:6])}")
    print(f"[+] Fonts  ({len(re_info['fonts'])}): {', '.join(re_info['fonts'][:4])}")
    print(f"[+] Stack  : {', '.join(re_info['detected_stack']) or 'Custom'}")
    print(f"[+] Saved  : {css_path}")
    print(f"[+] Saved  : {md_path}")
    return re_info


def run_hunt(per_category: int = 2, max_total: int = 8, dry_run: bool = False) -> list:
    gh_token = os.environ.get("GITHUB_TOKEN", "").strip()
    print("[*] Hunting strictly verified UI/UX repos (Games, Apps, Websites, Material)...")
    gh_items, gh_health = fetch_github_uiux_repos(token=gh_token, days_back=45, limit=18)
    print(f"    Collected {len(gh_items)} genuine GitHub UI/UX candidates.")

    print("[*] Hunting Codrops, Smashing Magazine & CSS-Tricks...")
    rss_items, rss_health = fetch_design_rss_feeds()
    print(f"    Collected {len(rss_items)} design/motion articles.")

    all_items = gh_items + rss_items
    source_health = [gh_health] + rss_health
    seen_ids = load_seen_ids(SEEN_PATH)

    print("[*] Verifying live demos & reverse-engineering real CSS design tokens...")
    curated = curate_and_reverse_engineer(
        all_items,
        seen_ids=seen_ids,
        per_category=per_category,
        max_total=max_total,
    )

    brief_md = format_uiux_brief(curated, total_scanned=len(all_items), source_health=source_health)
    os.makedirs(VAULT_DIR, exist_ok=True)
    with open(LATEST_MD, "w", encoding="utf-8") as fh:
        fh.write(brief_md)
    with open(LATEST_JSON, "w", encoding="utf-8") as fh:
        json.dump({"source_health": source_health, "curated": curated}, fh, indent=2)
    generate_visual_gallery(curated, GALLERY_HTML)

    if not dry_run and curated:
        for it in curated:
            if it.get("id"):
                seen_ids.add(it["id"])
        save_seen_ids(SEEN_PATH, seen_ids)

    print(f"[+] Wrote {len(curated)} verified UI/UX drops -> {LATEST_MD} & {GALLERY_HTML}")
    for i, it in enumerate(curated, 1):
        re_info = it.get("re_inspection") or {}
        print(
            f"    {i}. [{it['quality_score']}/99 | {it['category']} | css={re_info.get('stylesheets_parsed',0)} | colors={len(re_info.get('colors',[]))}] "
            f"{it['title']} ({re_info.get('license_verdict')})"
        )
    return curated


def main() -> None:
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="UI/UX Radar Bot v2 CLI")
    parser.add_argument("--hunt", action="store_true", help="Run daily UI/UX discovery & reverse-engineering sweep")
    parser.add_argument("--dissect", type=str, help="Reverse-engineer any live website URL into tokens.css + DESIGN.md")
    parser.add_argument("--max", type=int, default=8, help="Max curated items per run (default 8)")
    parser.add_argument("--dry-run", action="store_true", help="Do not update seen_uiux.json")
    args = parser.parse_args()

    if args.dissect:
        run_dissect(args.dissect)
    elif args.hunt:
        run_hunt(max_total=args.max, dry_run=args.dry_run)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
