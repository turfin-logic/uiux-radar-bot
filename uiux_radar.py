#!/usr/bin/env python3
"""
UI/UX Radar Bot v3 — Universal UI/UX Reverse-Engineering Toolkit & Multi-Engine Design Compiler.

CLI Modes:
  1. Daily Autonomous Hunt + Visual Gallery:
       python uiux_radar.py --hunt --max 8
  2. Multi-Engine Design Pack Compiler (Web CSS + Flutter + React Native + Godot 4 + DESIGN.md):
       python uiux_radar.py --compile https://linear.app
  3. Instant URL Dissection:
       python uiux_radar.py --dissect https://linear.app
  4. Free 200k+ SVG Icon Search (Iconify — Lucide, Phosphor, Game Icons, Zero API Key):
       python uiux_radar.py --icons "sword" --pack game
  5. MCP Server Mode (connects to Antigravity / Claude Code / Cursor):
       python mcp_server.py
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
from engine.free_assets import search_free_icons
from engine.gallery import generate_visual_gallery
from engine.re_inspector import generate_design_md, generate_tokens_css, reverse_engineer_ui_surface
from engine.theme_compiler import compile_full_design_pack

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE_DIR, "vault")
DISSECT_DIR = os.path.join(VAULT_DIR, "dissected")
COMPILED_DIR = os.path.join(VAULT_DIR, "compiled")
SEEN_PATH = os.path.join(VAULT_DIR, "seen_uiux.json")
LATEST_MD = os.path.join(VAULT_DIR, "latest_uiux_brief.md")
LATEST_JSON = os.path.join(VAULT_DIR, "latest_uiux_catalog.json")
GALLERY_HTML = os.path.join(BASE_DIR, "docs", "index.html")


def run_compile(url: str) -> dict:
    host = (urlparse(url).hostname or "site").lower()
    slug = re.sub(r"[^a-z0-9._-]+", "_", host).strip("_") or "site"
    out_dir = os.path.join(COMPILED_DIR, slug)
    print(f"[*] Reverse-engineering & compiling 5-engine Design Pack from: {url}")
    re_info = reverse_engineer_ui_surface(
        {"title": host, "url": url, "demo_url": url, "license": "STUDY_PATTERNS_ONLY"}
    )
    pack = compile_full_design_pack(host, re_info, out_dir)
    wcag = pack["wcag_text_on_bg"]
    print(f"[+] Status: HTTP {re_info['http_status']} | Stylesheets parsed: {re_info['stylesheets_parsed']}")
    print(f"[+] Semantic Roles : bg={pack['roles']['bg']} | surface={pack['roles']['surface']} | text={pack['roles']['text']} | accent={pack['roles']['accent']}")
    print(f"[+] WCAG Contrast  : {wcag['ratio']}:1 (AA={wcag['aa_normal']} | AAA={wcag['aaa_normal']})")
    print(f"[+] Compiled Files -> {out_dir}:")
    for k, p in pack["files"].items():
        print(f"    - {k}: {p}")
    return pack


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

    print(f"[+] Saved: {css_path} & {md_path}")
    return re_info


def run_icons(query: str, pack: str = "all", limit: int = 10) -> dict:
    res = search_free_icons(query=query, pack=pack, limit=limit)
    print(f"[+] Iconify Free SVG Search ('{query}', pack={pack}): {res.get('total', 0)} matches")
    for it in res.get("icons") or []:
        print(f"    - {it['id']} ({it['license']}) -> {it['svg_url']}")
    return res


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
    return curated


def main() -> None:
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="UI/UX Radar Bot v3 CLI")
    parser.add_argument("--hunt", action="store_true", help="Run daily UI/UX discovery & visual gallery build")
    parser.add_argument("--compile", type=str, help="Reverse-engineer a live URL into 5 framework themes (Web/Flutter/RN/Godot4/DESIGN.md)")
    parser.add_argument("--dissect", type=str, help="Reverse-engineer a live URL into tokens.css + DESIGN.md")
    parser.add_argument("--icons", type=str, help="Search 200,000+ free MIT/CC0 SVG icons (Iconify API)")
    parser.add_argument("--pack", type=str, default="all", choices=["all", "ui", "game"], help="Icon pack filter for --icons")
    parser.add_argument("--max", type=int, default=8, help="Max curated items for --hunt (default 8)")
    parser.add_argument("--dry-run", action="store_true", help="Do not update seen_uiux.json")
    args = parser.parse_args()

    if args.compile:
        run_compile(args.compile)
    elif args.dissect:
        run_dissect(args.dissect)
    elif args.icons:
        run_icons(args.icons, pack=args.pack)
    elif args.hunt:
        run_hunt(max_total=args.max, dry_run=args.dry_run)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
