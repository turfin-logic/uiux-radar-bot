#!/usr/bin/env python3
"""
UI/UX Radar Bot — Open-Source Daily UI/UX Hunter & Design-Token Reverse-Engineer.
Discovers, verifies live, and extracts real CSS/font/stack/a11y tokens across
Games, Mobile Apps, Websites, and Creative Material ($0 API cost, pure Python stdlib).
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collectors.uiux_hunters import fetch_design_rss_feeds, fetch_github_uiux_repos
from engine.curator import curate_and_reverse_engineer, format_uiux_brief, load_seen_ids, save_seen_ids

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE_DIR, "vault")
SEEN_PATH = os.path.join(VAULT_DIR, "seen_uiux.json")
LATEST_MD = os.path.join(VAULT_DIR, "latest_uiux_brief.md")
LATEST_JSON = os.path.join(VAULT_DIR, "latest_uiux_catalog.json")


def run_hunt(per_category: int = 2, max_total: int = 8, dry_run: bool = False) -> list:
    gh_token = os.environ.get("GITHUB_TOKEN", "").strip()
    print("[*] Hunting open-source UI/UX repos across Games, Apps, Websites & Creative Material...")
    gh_items, gh_health = fetch_github_uiux_repos(token=gh_token, days_back=30, limit=18)
    print(f"    Collected {len(gh_items)} GitHub UI/UX candidates.")

    print("[*] Hunting Codrops, Smashing Magazine, CSS-Tricks & Product Hunt...")
    rss_items, rss_health = fetch_design_rss_feeds()
    print(f"    Collected {len(rss_items)} design/motion/launch candidates.")

    all_items = gh_items + rss_items
    source_health = [gh_health] + rss_health
    seen_ids = load_seen_ids(SEEN_PATH)

    print("[*] Verifying live URLs & reverse-engineering design tokens (colors, fonts, stack, a11y)...")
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

    if not dry_run and curated:
        for it in curated:
            if it.get("id"):
                seen_ids.add(it["id"])
        save_seen_ids(SEEN_PATH, seen_ids)

    print(f"[+] Wrote {len(curated)} verified UI/UX drops -> {LATEST_MD}")
    for i, it in enumerate(curated, 1):
        re_info = it.get("re_inspection") or {}
        print(
            f"    {i}. [{it['quality_score']}/99 | {it['category']} | live={re_info.get('verified_live')}] "
            f"{it['title']} ({re_info.get('license_verdict')})"
        )
    return curated


def main() -> None:
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="UI/UX Radar Bot CLI")
    parser.add_argument("--hunt", action="store_true", help="Run daily UI/UX discovery & reverse-engineering sweep")
    parser.add_argument("--max", type=int, default=8, help="Max curated items per run (default 8)")
    parser.add_argument("--dry-run", action="store_true", help="Do not update seen_uiux.json")
    args = parser.parse_args()

    if args.hunt:
        run_hunt(max_total=args.max, dry_run=args.dry_run)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
