# 🎨 UI/UX Radar Bot v3 (Open Source + Native MCP Server)

**Zero-Dependency UI/UX Reverse-Engineering Toolkit, Multi-Engine Design Compiler & Daily Visual Hunter.**

Point it at **any live website or app**, and it reverse-engineers real CSS stylesheets into **5 production-ready theme files** (with WCAG AA/AAA contrast verification) + searches **200,000+ free MIT/CC0 SVG icons** — usable directly from the CLI or as a **native MCP Server** inside Antigravity, Claude Code, and Cursor.

## 🔥 What It Compiles From ANY Live URL (1 Command, $0 API Cost)
```bash
python uiux_radar.py --compile https://linear.app
```
Generates 5 clean-room files in `vault/compiled/<domain>/`:
1. **`tokens.css`** — Web / Tailwind v4 `:root` CSS variables
2. **`app_theme.dart`** — Flutter `ThemeData` & `ColorScheme`
3. **`theme.ts`** — React Native / Expo typed design tokens
4. **`theme_tokens.gd`** — Godot 4 HUD `Color(...)` & spacing constants
5. **`DESIGN.md`** — AI-ready design specification (feed straight into Claude/Antigravity)

## 🎯 Free Open-Source SVG Icon Search (200,000+ Icons, Zero API Key)
```bash
python uiux_radar.py --icons "sword" --pack game
python uiux_radar.py --icons "wallet" --pack ui
```

## 🤖 Connect as a Native MCP Server (Antigravity / Claude Code / Cursor)
Add to your `mcp_config.json`:
```json
{
  "mcpServers": {
    "uiux-radar": {
      "command": "python",
      "args": ["/path/to/uiux-radar-bot/mcp_server.py"]
    }
  }
}
```
Exposes 5 live MCP tools: `dissect_website_ui`, `compile_design_pack`, `search_free_icons`, `check_wcag_contrast`, and `get_latest_uiux_drops`.

## 📅 Daily Autonomous UI/UX Hunt + Visual Gallery
```bash
python uiux_radar.py --hunt --max 8
```
Hunts across **Games, Mobile Apps, Websites, and Creative Material**, verifies live URLs & licenses, and builds an interactive clickable color-swatch gallery at `docs/index.html`.

## License
MIT
