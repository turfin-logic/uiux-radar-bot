"""
Living Real-World UI/UX, Motion, WebGL & Inspiration Atlas.
Teaches UI/UX Radar Bot where elite real-world UI/UX components, 3D/particle/WebGL
experiences, Pinterest/Dribbble/Behance/Mobbin inspiration, and Game HUDs actually live —
and lets users/agents permanently teach the bot new reference URLs (`--learn-site`).
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional
from urllib.parse import urlparse

from engine.re_inspector import is_safe_public_url, reverse_engineer_ui_surface, scrub_text

DEFAULT_ATLAS: List[Dict] = [
    # --- Animated Component Registries ---
    {
        "id": "atlas:21st.dev",
        "name": "21st.dev",
        "url": "https://21st.dev/",
        "category": "WEBSITE",
        "cluster": "ANIMATED_COMPONENTS",
        "tags": ["react", "tailwind", "shadcn", "animated-components", "registry", "mcp"],
        "why_elite": "Production React + Tailwind animated UI component registry (heroes, cards, shaders, micro-interactions) built by real design engineers.",
    },
    {
        "id": "atlas:reactbits.dev",
        "name": "React Bits",
        "url": "https://reactbits.dev/",
        "category": "MATERIAL",
        "cluster": "ANIMATED_COMPONENTS",
        "tags": ["react", "text-animations", "webgl-backgrounds", "gsap", "motion"],
        "why_elite": "Open-source animated React components: split-text reveals, aurora/particle WebGL backgrounds, magnetic buttons, and interactive cards.",
    },
    {
        "id": "atlas:magicui.design",
        "name": "Magic UI",
        "url": "https://magicui.design/",
        "category": "WEBSITE",
        "cluster": "ANIMATED_COMPONENTS",
        "tags": ["react", "tailwind", "framer-motion", "bento", "marquee", "particles"],
        "why_elite": "150+ animated landing-page components (marquees, bento grids, border beams, orbiting circles, animated lists).",
    },
    {
        "id": "atlas:ui.aceternity.com",
        "name": "Aceternity UI",
        "url": "https://ui.aceternity.com/",
        "category": "WEBSITE",
        "cluster": "ANIMATED_COMPONENTS",
        "tags": ["react", "framer-motion", "3d-cards", "spotlight", "beams"],
        "why_elite": "High-impact motion UI primitives: 3D tilt cards, hero parallax, lamp/spotlight effects, and tracing beams.",
    },
    {
        "id": "atlas:uiverse.io",
        "name": "Uiverse.io",
        "url": "https://uiverse.io/",
        "category": "MATERIAL",
        "cluster": "ANIMATED_COMPONENTS",
        "tags": ["css", "tailwind", "buttons", "loaders", "toggles", "cards", "mit"],
        "why_elite": "Community-built open-source CSS & Tailwind micro-interactions (buttons, toggles, loaders, cards) ready to inspect and adapt.",
    },
    {
        "id": "atlas:motion-primitives.com",
        "name": "Motion Primitives",
        "url": "https://motion-primitives.com/",
        "category": "MATERIAL",
        "cluster": "ANIMATED_COMPONENTS",
        "tags": ["motion", "react", "micro-interactions", "spring", "open-source"],
        "why_elite": "Open-source spring-physics UI kit for fluid dialogs, text morphs, magnetic hovers, and dock menus.",
    },
    # --- 3D / WebGL / Particles / Generative Art ---
    {
        "id": "atlas:particles.casberry.in",
        "name": "Casberry AI Particle Simulator",
        "url": "https://particles.casberry.in/",
        "category": "MATERIAL",
        "cluster": "WEBGL_3D_GENERATIVE",
        "tags": ["webgl", "threejs", "particles", "3d-swarm", "generative-art", "interactive"],
        "why_elite": "Real-time 3D particle swarm & generative art platform — elite benchmark for GPU-accelerated canvas motion and interactive controls.",
    },
    {
        "id": "atlas:codepen.io",
        "name": "CodePen Trending & Spark",
        "url": "https://codepen.io/trending",
        "category": "MATERIAL",
        "cluster": "WEBGL_3D_GENERATIVE",
        "tags": ["css", "gsap", "webgl", "threejs", "svg", "live-demos"],
        "why_elite": "Live inspectable HTML/CSS/JS/GSAP/Shader experiments from top creative developers.",
    },
    {
        "id": "atlas:threejs.org/examples",
        "name": "Three.js Official Examples",
        "url": "https://threejs.org/examples/",
        "category": "MATERIAL",
        "cluster": "WEBGL_3D_GENERATIVE",
        "tags": ["threejs", "webgl", "shaders", "particles", "postprocessing"],
        "why_elite": "Canonical library of WebGL/WebGPU shaders, instanced particles, physics, and 3D camera choreography.",
    },
    {
        "id": "atlas:rive.app/community",
        "name": "Rive Interactive Motion Community",
        "url": "https://rive.app/community/",
        "category": "APP",
        "cluster": "WEBGL_3D_GENERATIVE",
        "tags": ["rive", "state-machine", "interactive-animation", "flutter", "react", "game-ui"],
        "why_elite": "State-machine driven interactive vector animations usable across Web, Flutter, React Native, and Games.",
    },
    {
        "id": "atlas:spline.design/community",
        "name": "Spline 3D Community",
        "url": "https://spline.design/community",
        "category": "WEBSITE",
        "cluster": "WEBGL_3D_GENERATIVE",
        "tags": ["3d", "webgl", "interactive", "hero-scenes"],
        "why_elite": "Interactive browser-ready 3D scenes, glass materials, and cursor-reactive hero objects.",
    },
    # --- Real-World Animated Website Showcases ---
    {
        "id": "atlas:awwwards.com",
        "name": "Awwwards Sites of the Day",
        "url": "https://www.awwwards.com/websites/sites_of_the_day/",
        "category": "WEBSITE",
        "cluster": "WEBSITE_SHOWCASES",
        "tags": ["awwwards", "gsap", "lenis", "webgl", "editorial", "motion"],
        "why_elite": "Global gold-standard benchmark for animated, scroll-choreographed, and art-directed websites.",
    },
    {
        "id": "atlas:godly.website",
        "name": "Godly Website Gallery",
        "url": "https://godly.website/",
        "category": "WEBSITE",
        "cluster": "WEBSITE_SHOWCASES",
        "tags": ["animated-websites", "saas", "editorial", "motion", "typography"],
        "why_elite": "Curated gallery of the most fluid, motion-rich modern websites with live video previews and stack tags.",
    },
    {
        "id": "atlas:land-book.com",
        "name": "Land-book",
        "url": "https://land-book.com/",
        "category": "WEBSITE",
        "cluster": "WEBSITE_SHOWCASES",
        "tags": ["landing-pages", "saas", "agency", "portfolio"],
        "why_elite": "Clean real-world landing page layouts for SaaS, agencies, and service businesses.",
    },
    {
        "id": "atlas:lapa.ninja",
        "name": "Lapa Ninja",
        "url": "https://www.lapa.ninja/",
        "category": "WEBSITE",
        "cluster": "WEBSITE_SHOWCASES",
        "tags": ["landing-pages", "conversion", "typography"],
        "why_elite": "Thousands of categorized real landing pages with full-page visual hierarchy references.",
    },
    # --- Real UI/UX Moodboards, App Flows & Case Studies ---
    {
        "id": "atlas:pinterest.com/uiux",
        "name": "Pinterest UI/UX & Motion Boards",
        "url": "https://www.pinterest.com/awwwards/",
        "category": "APP",
        "cluster": "APP_FLOWS_MOODBOARDS",
        "tags": ["pinterest", "moodboards", "ui-ux", "mobile-ui", "web-ui", "branding"],
        "why_elite": "Visual discovery engine for real UI/UX layouts, color palettes, typography pairings, mobile screens, and game HUD moodboards.",
    },
    {
        "id": "atlas:mobbin.com",
        "name": "Mobbin Real App Flows",
        "url": "https://mobbin.com/",
        "category": "APP",
        "cluster": "APP_FLOWS_MOODBOARDS",
        "tags": ["ios", "android", "web-apps", "onboarding", "flows", "production-ui"],
        "why_elite": "Hundreds of thousands of real production iOS, Android, and Web app screenshots & user flows.",
    },
    {
        "id": "atlas:dribbble.com",
        "name": "Dribbble Popular UI/UX & Motion",
        "url": "https://dribbble.com/shots/popular/web-design",
        "category": "APP",
        "cluster": "APP_FLOWS_MOODBOARDS",
        "tags": ["dribbble", "ui-design", "micro-interactions", "dashboards", "mobile"],
        "why_elite": "Daily visual design explorations, dashboard concepts, icon systems, and motion prototypes.",
    },
    {
        "id": "atlas:behance.net",
        "name": "Behance UI/UX Case Studies",
        "url": "https://www.behance.net/galleries/ui-ux",
        "category": "APP",
        "cluster": "APP_FLOWS_MOODBOARDS",
        "tags": ["behance", "case-studies", "design-systems", "branding", "ux-research"],
        "why_elite": "End-to-end UI/UX case studies showing wireframes, design tokens, component libraries, and final polish.",
    },
    {
        "id": "atlas:refero.design",
        "name": "Refero Design",
        "url": "https://refero.design/",
        "category": "WEBSITE",
        "cluster": "APP_FLOWS_MOODBOARDS",
        "tags": ["web-apps", "saas-ui", "screens", "ux-patterns"],
        "why_elite": "Real production SaaS & web application screens searchable by UX pattern (pricing, onboarding, tables, settings).",
    },
    # --- Game UI & HUD Databases ---
    {
        "id": "atlas:gameuidatabase.com",
        "name": "Game UI Database",
        "url": "https://www.gameuidatabase.com/",
        "category": "GAME",
        "cluster": "GAME_UI_HUD",
        "tags": ["game-ui", "hud", "menus", "inventory", "aaa-games"],
        "why_elite": "50,000+ real AAA & indie game UI screenshots searchable by screen type (HUD, inventory, skill tree, shop, pause menu).",
    },
    {
        "id": "atlas:interfaceingame.com",
        "name": "Interface In Game",
        "url": "https://interfaceingame.com/",
        "category": "GAME",
        "cluster": "GAME_UI_HUD",
        "tags": ["game-ui", "hud", "menus", "diegetic-ui"],
        "why_elite": "Curated collection of video game interfaces, diegetic HUDs, and tactile menu animations.",
    },
    # --- Typography Foundries, Font Pairings & Text Knowledge ---
    {
        "id": "atlas:fontshare.com",
        "name": "Fontshare (Indian Type Foundry)",
        "url": "https://www.fontshare.com/",
        "category": "TYPOGRAPHY",
        "cluster": "TYPOGRAPHY_FOUNDRIES",
        "tags": ["fonts", "free-commercial", "clash-display", "satoshi", "cabinet-grotesk", "general-sans", "typography"],
        "why_elite": "100% free commercial-grade display & sans typefaces (Clash Display, Satoshi, Cabinet Grotesk, General Sans) with instant CDN.",
    },
    {
        "id": "atlas:velvetyne.fr",
        "name": "Velvetyne Type Foundry",
        "url": "https://velvetyne.fr/",
        "category": "TYPOGRAPHY",
        "cluster": "TYPOGRAPHY_FOUNDRIES",
        "tags": ["open-source-fonts", "experimental", "display-type", "editorial", "game-titles"],
        "why_elite": "Avant-garde open-source display typefaces for standout hero headlines, posters, and stylized game titles.",
    },
    {
        "id": "atlas:typewolf.com",
        "name": "Typewolf (Real-World Font Pairings)",
        "url": "https://www.typewolf.com/",
        "category": "TYPOGRAPHY",
        "cluster": "TYPOGRAPHY_FOUNDRIES",
        "tags": ["font-pairings", "typography", "editorial", "site-of-the-day"],
        "why_elite": "Daily breakdowns of exact font pairings used on real production websites and top design studios.",
    },
    {
        "id": "atlas:fonts.google.com/knowledge",
        "name": "Google Fonts Typography Knowledge",
        "url": "https://fonts.google.com/knowledge",
        "category": "TYPOGRAPHY",
        "cluster": "TYPOGRAPHY_FOUNDRIES",
        "tags": ["typography-knowledge", "variable-fonts", "optical-sizing", "hierarchy", "readability"],
        "why_elite": "Canonical engineering & design library on type hierarchy, variable axes (wght/opsz/wdth), tracking, and legibility.",
    },
    {
        "id": "atlas:fontpair.co",
        "name": "Fontpair",
        "url": "https://www.fontpair.co/",
        "category": "TYPOGRAPHY",
        "cluster": "TYPOGRAPHY_FOUNDRIES",
        "tags": ["font-pairings", "google-fonts", "ui-typography", "free"],
        "why_elite": "Curated free heading + body font pairings ready for websites, SaaS dashboards, and mobile apps.",
    },
    {
        "id": "atlas:ilovetypography.com",
        "name": "I Love Typography",
        "url": "https://ilovetypography.com/",
        "category": "TYPOGRAPHY",
        "cluster": "TYPOGRAPHY_FOUNDRIES",
        "tags": ["typography", "type-design", "serif", "sans", "craft"],
        "why_elite": "Deep editorial articles on typeface anatomy, visual rhythm, and contemporary font releases.",
    },
]


def _default_atlas_path() -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "vault", "uiux_atlas.json")


def load_atlas(path: Optional[str] = None) -> List[Dict]:
    atlas_path = path or _default_atlas_path()
    merged: Dict[str, Dict] = {entry["id"]: dict(entry) for entry in DEFAULT_ATLAS}
    if os.path.exists(atlas_path):
        try:
            with open(atlas_path, "r", encoding="utf-8") as fh:
                saved = json.load(fh)
            for entry in saved.get("sites") or []:
                eid = str(entry.get("id") or "").strip()
                if eid:
                    merged[eid] = entry
        except Exception:
            pass
    return list(merged.values())


def save_atlas(sites: List[Dict], path: Optional[str] = None) -> str:
    atlas_path = path or _default_atlas_path()
    os.makedirs(os.path.dirname(os.path.abspath(atlas_path)), exist_ok=True)
    with open(atlas_path, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                "count": len(sites),
                "sites": sites,
            },
            fh,
            indent=2,
        )
    return atlas_path


def query_atlas(
    category: str = "ALL",
    cluster: str = "ALL",
    search: str = "",
    path: Optional[str] = None,
) -> List[Dict]:
    sites = load_atlas(path)
    cat = (category or "ALL").upper()
    clu = (cluster or "ALL").upper()
    q = (search or "").strip().lower()
    out: List[Dict] = []
    for s in sites:
        if cat != "ALL" and str(s.get("category") or "").upper() != cat:
            continue
        if clu != "ALL" and str(s.get("cluster") or "").upper() != clu:
            continue
        if q:
            blob = f"{s.get('name', '')} {s.get('url', '')} {s.get('why_elite', '')} {' '.join(s.get('tags') or [])}".lower()
            if q not in blob:
                continue
        out.append(s)
    return out


def learn_reference_site(
    url: str,
    name: str = "",
    category: str = "WEBSITE",
    cluster: str = "CUSTOM_LEARNED",
    notes: str = "",
    tags: Optional[List[str]] = None,
    path: Optional[str] = None,
    fetcher=None,
) -> Dict:
    """
    Teaches the bot a new real-world UI/UX or animated showcase URL:
    live-dissects its stack/motion/tokens and persists it into vault/uiux_atlas.json.
    """
    clean_url = str(url or "").strip()
    if not is_safe_public_url(clean_url):
        raise ValueError(f"Refused unsafe or invalid URL: {clean_url}")

    host = (urlparse(clean_url).hostname or "site").lower().removeprefix("www.")
    site_id = f"atlas:{host}"
    re_info = reverse_engineer_ui_surface(
        {"title": name or host, "url": clean_url, "demo_url": clean_url, "license": "STUDY_PATTERNS_ONLY"},
        fetcher=fetcher,
    )

    sites = load_atlas(path)
    new_entry = {
        "id": site_id,
        "name": scrub_text(name or host, 80),
        "url": clean_url,
        "category": (category or "WEBSITE").upper(),
        "cluster": (cluster or "CUSTOM_LEARNED").upper(),
        "tags": list(dict.fromkeys([t.lower() for t in (tags or [])] + [s.lower().split()[0] for s in re_info.get("detected_stack") or []]))[:8],
        "why_elite": scrub_text(notes or f"User-taught live reference ({re_info.get('motion_richness', 'VERIFIED')}).", 240),
        "motion_richness": re_info.get("motion_richness", "STATIC_MINIMAL"),
        "detected_stack": re_info.get("detected_stack") or [],
        "colors": (re_info.get("colors") or [])[:6],
        "fonts": (re_info.get("fonts") or [])[:4],
        "learned_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }

    updated = [s for s in sites if s.get("id") != site_id]
    updated.insert(0, new_entry)
    saved_path = save_atlas(updated, path)
    return {"saved_to": saved_path, "entry": new_entry, "re_inspection": re_info}


def fetch_atlas_showcase_candidates(path: Optional[str] = None, limit: int = 6) -> List[Dict]:
    """Converts Atlas showcase/animated-component sites into huntable items for live RE dissection."""
    sites = load_atlas(path)
    # Prioritize animated components, WebGL/3D generative, and custom learned sites
    priority_clusters = {"CUSTOM_LEARNED": 0, "ANIMATED_COMPONENTS": 1, "WEBGL_3D_GENERATIVE": 2, "WEBSITE_SHOWCASES": 3, "GAME_UI_HUD": 4, "APP_FLOWS_MOODBOARDS": 5}
    ranked = sorted(sites, key=lambda s: priority_clusters.get(str(s.get("cluster") or ""), 9))
    items: List[Dict] = []
    for s in ranked[:limit]:
        items.append(
            {
                "id": s["id"],
                "category": s.get("category", "WEBSITE"),
                "source": f"UI/UX Atlas ({s.get('cluster', 'SHOWCASE')})",
                "title": s["name"],
                "description": s.get("why_elite", ""),
                "url": s["url"],
                "demo_url": s["url"],
                "stars": 0,
                "license": "STUDY_PATTERNS_ONLY",
                "topics": s.get("tags") or [],
            }
        )
    return items
