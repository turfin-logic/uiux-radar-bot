"""
Interactive Visual HTML Gallery Generator (`docs/index.html`) for UI/UX Radar Bot.
Renders real clickable color swatches, category filters, stack tags, license badges,
and 1-click Copy CSS Tokens — zero external build tools required (works on GitHub Pages!).
"""

from __future__ import annotations

import html
import json
import os
from datetime import datetime, timezone
from typing import Dict, List


def generate_visual_gallery(curated: List[Dict], output_path: str) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    cards_html: List[str] = []

    for it in curated:
        re_info = it.get("re_inspection") or {}
        cat = str(it.get("category") or "WEBSITE").upper()
        title = html.escape(str(it.get("title") or ""))
        desc = html.escape(str(it.get("description") or "Inspect live link for visual reference."))
        url = html.escape(str(it.get("demo_url") or it.get("url") or "#"))
        repo_url = html.escape(str(it.get("url") or "#"))
        lic = html.escape(str(re_info.get("license_verdict") or "STUDY_PATTERNS_ONLY"))
        is_reusable = lic.startswith("REUSABLE")
        colors = (re_info.get("colors") or [])[:6]
        fonts = (re_info.get("fonts") or [])[:3]
        stack = (re_info.get("detected_stack") or [])[:4]
        css_snippet = ":root { " + " ".join(f"--c{i+1}: {c};" for i, c in enumerate(colors)) + " }"

        swatches = "".join(
            f'<button class="swatch" style="background:{html.escape(c)}" title="Copy {html.escape(c)}" '
            f'onclick="copyText(\'{html.escape(c)}\', this)"><span>{html.escape(c)}</span></button>'
            for c in colors
        ) or '<span class="muted">Inspect repo source (no static demo colors)</span>'

        tags = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in (stack + fonts)) or '<span class="tag">Native / Custom</span>'
        lic_cls = "badge-green" if is_reusable else "badge-amber"

        cards_html.append(
            f"""
            <article class="card" data-cat="{html.escape(cat)}">
              <div class="card-top">
                <span class="cat-pill">{html.escape(cat)}</span>
                <span class="badge {lic_cls}">{lic}</span>
              </div>
              <h3><a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a></h3>
              <p class="desc">{desc}</p>
              <div class="swatches">{swatches}</div>
              <div class="tags">{tags}</div>
              <div class="card-actions">
                <a class="btn" href="{repo_url}" target="_blank" rel="noopener noreferrer">Source</a>
                {f'<button class="btn btn-primary" onclick="copyText({json.dumps(css_snippet)}, this)">Copy CSS Tokens</button>' if colors else ''}
              </div>
            </article>
            """
        )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>UI/UX Radar — Verified Design & Token Gallery</title>
  <style>
    :root {{ --bg: #0b0d12; --card: #131722; --border: #242b3d; --text: #e8ecf4; --muted: #8b95ab; --accent: #6366f1; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); padding: 28px 20px; }}
    header {{ max-width: 1120px; margin: 0 auto 24px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 12px; }}
    h1 {{ margin: 0; font-size: 1.65rem; letter-spacing: -0.02em; }}
    .sub {{ color: var(--muted); font-size: 0.9rem; margin-top: 6px; }}
    .filters {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .filter-btn {{ background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 7px 14px; border-radius: 999px; cursor: pointer; font-size: 0.85rem; }}
    .filter-btn.active {{ background: var(--accent); border-color: var(--accent); }}
    main {{ max-width: 1120px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 16px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; display: flex; flex-direction: column; gap: 12px; }}
    .card-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .cat-pill {{ font-size: 0.72rem; font-weight: 700; letter-spacing: 0.05em; color: #a5b4fc; background: #1e2235; padding: 3px 9px; border-radius: 6px; }}
    .badge {{ font-size: 0.7rem; padding: 3px 8px; border-radius: 6px; font-weight: 600; }}
    .badge-green {{ background: #102a1f; color: #4ade80; }}
    .badge-amber {{ background: #2b2110; color: #fbbf24; }}
    h3 {{ margin: 0; font-size: 1.05rem; line-height: 1.3; }}
    h3 a {{ color: var(--text); text-decoration: none; }}
    h3 a:hover {{ text-decoration: underline; }}
    .desc {{ margin: 0; color: var(--muted); font-size: 0.86rem; line-height: 1.45; }}
    .swatches {{ display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }}
    .swatch {{ width: 42px; height: 28px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.18); cursor: pointer; position: relative; padding: 0; }}
    .swatch span {{ position: absolute; bottom: -18px; left: 0; font-size: 0.62rem; color: var(--muted); display: none; }}
    .swatch:hover span {{ display: block; }}
    .muted {{ color: var(--muted); font-size: 0.78rem; }}
    .tags {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .tag {{ font-size: 0.74rem; background: #1b2130; color: #cbd5e1; padding: 3px 8px; border-radius: 5px; }}
    .card-actions {{ margin-top: auto; display: flex; gap: 8px; padding-top: 6px; }}
    .btn {{ font-size: 0.8rem; padding: 6px 11px; border-radius: 7px; border: 1px solid var(--border); background: transparent; color: var(--text); text-decoration: none; cursor: pointer; }}
    .btn-primary {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>🎨 UI/UX Radar — Verified Design &amp; Token Gallery</h1>
      <div class="sub">Updated {now} · Click any swatch to copy hex · Open-Source (MIT)</div>
    </div>
    <div class="filters">
      <button class="filter-btn active" onclick="filterCat('ALL', this)">All</button>
      <button class="filter-btn" onclick="filterCat('GAME', this)">🎮 Game</button>
      <button class="filter-btn" onclick="filterCat('APP', this)">📱 App</button>
      <button class="filter-btn" onclick="filterCat('WEBSITE', this)">🌐 Website</button>
      <button class="filter-btn" onclick="filterCat('MATERIAL', this)">✨ Material</button>
    </div>
  </header>
  <main>
    {''.join(cards_html)}
  </main>
  <script>
    function filterCat(cat, btn) {{
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.card').forEach(c => {{
        c.style.display = (cat === 'ALL' || c.dataset.cat === cat) ? 'flex' : 'none';
      }});
    }}
    function copyText(txt, el) {{
      navigator.clipboard.writeText(txt);
      const prev = el.textContent;
      if (el.classList.contains('btn')) {{ el.textContent = 'Copied!'; setTimeout(() => el.textContent = prev, 1200); }}
    }}
  </script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write(page)
    return output_path
