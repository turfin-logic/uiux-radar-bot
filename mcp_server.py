#!/usr/bin/env python3
"""
UI/UX Radar MCP Server (Pure Python Stdlib JSON-RPC 2.0 over stdio — Zero pip dependencies).

Exposes 5 live UI/UX reverse-engineering & design-compilation tools to Antigravity,
Claude Code, Cursor, or any MCP-compatible coding agent:
  1. dissect_website_ui     — Live CSS & HTML token extractor for any public URL
  2. compile_design_pack    — Compiles Web (CSS), Flutter (Dart), React Native (TS), Godot 4 (GD), + DESIGN.md
  3. search_free_icons      — Searches 200,000+ free MIT/CC0 SVG icons (Iconify: Lucide, Phosphor, Game Icons)
  4. check_wcag_contrast    — Computes WCAG 2.1 AA/AAA contrast ratio for any fg/bg hex pair
  5. get_latest_uiux_drops  — Returns curated daily verified UI/UX drops by category
"""

from __future__ import annotations

import json
import os
import re
import sys
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from collectors.uiux_atlas import learn_reference_site, query_atlas
from engine.free_assets import search_free_icons
from engine.re_inspector import reverse_engineer_ui_surface
from engine.theme_compiler import compile_full_design_pack, wcag_contrast_ratio
from engine.typography_lab import get_typography_recommendations


TOOLS = [
    {
        "name": "dissect_website_ui",
        "description": "Live reverse-engineer any public website/app URL: parses HTML + external CSS stylesheets to extract frequency-ranked hex colors, semantic CSS tokens, fonts, UI/motion stack, and UX/a11y signals.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public https:// URL to reverse-engineer (e.g. https://linear.app)"}
            },
            "required": ["url"],
        },
    },
    {
        "name": "compile_design_pack",
        "description": "Reverse-engineer a live website URL and compile 5 clean-room, production-ready theme files: tokens.css (Web/Tailwind), app_theme.dart (Flutter), theme.ts (React Native/Expo), theme_tokens.gd (Godot 4 HUD), and DESIGN.md + WCAG contrast check.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public https:// URL to dissect and compile"},
                "out_dir": {"type": "string", "description": "Optional output directory path; defaults to vault/compiled/<domain>"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "search_free_icons",
        "description": "Search 200,000+ free open-source SVG icons via Iconify (no API key): Lucide, Phosphor, Tabler, Heroicons, and Game Icons. Returns direct SVG URLs and license info.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Icon search term (e.g. 'sword', 'wallet', 'dashboard', 'play')"},
                "pack": {"type": "string", "enum": ["all", "ui", "game"], "description": "Icon set filter: ui (Lucide/Phosphor/Tabler), game (Game Icons/Phosphor), or all"},
                "limit": {"type": "integer", "description": "Max icons to return (1-30, default 10)"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "check_wcag_contrast",
        "description": "Calculate exact WCAG 2.1 contrast ratio and AA/AAA accessibility pass status for foreground and background hex colors.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "fg": {"type": "string", "description": "Foreground hex color (e.g. #ffffff)"},
                "bg": {"type": "string", "description": "Background hex color (e.g. #0b0d12)"},
            },
            "required": ["fg", "bg"],
        },
    },
    {
        "name": "get_latest_uiux_drops",
        "description": "Read the latest verified & reverse-engineered daily UI/UX catalog (optionally filtered by GAME, APP, WEBSITE, or MATERIAL).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["ALL", "GAME", "APP", "WEBSITE", "MATERIAL", "TYPOGRAPHY"]},
            },
        },
    },
    {
        "name": "browse_uiux_atlas",
        "description": "Browse the curated real-world UI/UX, Animated Component & WebGL/3D Atlas (21st.dev, Casberry Particles, React Bits, Magic UI, Aceternity, Uiverse, Awwwards, Godly, Pinterest, Mobbin, Dribbble, Behance, Game UI Database).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["ALL", "GAME", "APP", "WEBSITE", "MATERIAL", "TYPOGRAPHY"]},
                "cluster": {"type": "string", "enum": ["ALL", "ANIMATED_COMPONENTS", "WEBGL_3D_GENERATIVE", "WEBSITE_SHOWCASES", "APP_FLOWS_MOODBOARDS", "GAME_UI_HUD", "TYPOGRAPHY_FOUNDRIES", "CUSTOM_LEARNED"]},
                "search": {"type": "string", "description": "Optional keyword (e.g. 'particles', 'pinterest', 'gsap', '21st', 'hud')"},
            },
        },
    },
    {
        "name": "learn_reference_site",
        "description": "Teach the UI/UX Radar bot a new real-world UI/UX, animated component, or WebGL/3D showcase URL. Live-dissects its motion stack, tokens, and saves it permanently to vault/uiux_atlas.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Public https:// URL to learn and dissect"},
                "name": {"type": "string", "description": "Optional display name"},
                "category": {"type": "string", "enum": ["WEBSITE", "APP", "GAME", "MATERIAL"]},
                "notes": {"type": "string", "description": "Why this site is a strong UI/UX or animation reference"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "get_typography_system",
        "description": "Get elite typography pairings (Fontshare Clash Display/Satoshi/Cabinet Grotesk, Instrument Serif, Syne, JetBrains Mono), fluid clamp() scales, kinetic text-FX patterns, and typography craft rules for WEBSITE, APP, or GAME.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string", "enum": ["ALL", "WEBSITE", "APP", "GAME"]},
                "search": {"type": "string", "description": "Optional keyword (e.g. 'luxury', 'hud', 'saas', 'clash', 'serif')"},
            },
        },
    },
]


def handle_tool_call(name: str, args: dict) -> dict:
    if name == "dissect_website_ui":
        url = str(args.get("url") or "").strip()
        host = (urlparse(url).hostname or "site").lower()
        return reverse_engineer_ui_surface({"title": host, "url": url, "demo_url": url, "license": "STUDY_PATTERNS_ONLY"})

    if name == "compile_design_pack":
        url = str(args.get("url") or "").strip()
        host = (urlparse(url).hostname or "site").lower()
        slug = re.sub(r"[^a-z0-9._-]+", "_", host).strip("_") or "site"
        out_dir = str(args.get("out_dir") or "").strip() or os.path.join(BASE_DIR, "vault", "compiled", slug)
        re_info = reverse_engineer_ui_surface({"title": host, "url": url, "demo_url": url, "license": "STUDY_PATTERNS_ONLY"})
        pack = compile_full_design_pack(host, re_info, out_dir)
        return {"url": url, "re_summary": {"http_status": re_info["http_status"], "stylesheets_parsed": re_info["stylesheets_parsed"], "detected_stack": re_info["detected_stack"], "ux_checks": re_info["ux_checks"]}, **pack}

    if name == "search_free_icons":
        return search_free_icons(
            query=str(args.get("query") or ""),
            pack=str(args.get("pack") or "all"),
            limit=int(args.get("limit") or 10),
        )

    if name == "check_wcag_contrast":
        return wcag_contrast_ratio(str(args.get("fg") or "#ffffff"), str(args.get("bg") or "#000000"))

    if name == "get_latest_uiux_drops":
        cat = str(args.get("category") or "ALL").upper()
        cat_path = os.path.join(BASE_DIR, "vault", "latest_uiux_catalog.json")
        if not os.path.exists(cat_path):
            return {"count": 0, "items": [], "note": "Run `python uiux_radar.py --hunt` first to populate catalog."}
        with open(cat_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        items = data.get("curated") or []
        if cat != "ALL":
            items = [it for it in items if str(it.get("category") or "").upper() == cat]
        return {"category": cat, "count": len(items), "items": items}

    if name == "browse_uiux_atlas":
        sites = query_atlas(
            category=str(args.get("category") or "ALL"),
            cluster=str(args.get("cluster") or "ALL"),
            search=str(args.get("search") or ""),
        )
        return {"count": len(sites), "sites": sites}

    if name == "learn_reference_site":
        return learn_reference_site(
            url=str(args.get("url") or ""),
            name=str(args.get("name") or ""),
            category=str(args.get("category") or "WEBSITE"),
            notes=str(args.get("notes") or ""),
        )

    if name == "get_typography_system":
        return get_typography_recommendations(
            target=str(args.get("target") or "ALL"),
            search=str(args.get("search") or ""),
        )

    raise ValueError(f"Unknown tool: {name}")


def process_jsonrpc(req: dict) -> dict | None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "uiux-radar-mcp", "version": "5.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        try:
            res = handle_tool_call(params.get("name", ""), params.get("arguments") or {})
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2)}], "isError": False},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = process_jsonrpc(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
