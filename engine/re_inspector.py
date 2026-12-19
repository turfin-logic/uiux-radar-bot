"""
UI/UX Reverse-Engineering & Real CSS Token Extractor v2.
- NEVER scrapes github.com's own chrome as fake palette tokens.
- Follows up to 2 same-origin/CDN <link rel="stylesheet"> CSS files to extract REAL
  production color palettes, CSS custom properties (--tokens), fonts, radii, and motion stack.
- Exports ready-to-use `tokens.css` and `DESIGN.md` directly usable in React/Next/Flutter/Godot/Claude!
"""

from __future__ import annotations

import ipaddress
import re
import urllib.request
from collections import Counter
from typing import Callable, Dict, List, Optional
from urllib.parse import urljoin, urlparse


USER_AGENT = "Mozilla/5.0 (compatible; UIUXRadarRE/2.0; +https://github.com/turfin-logic/uiux-radar-bot)"

_BIDI_AND_ZERO_WIDTH = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]")
_HEX_COLOR_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_CSS_VAR_RE = re.compile(r"(--[a-zA-Z0-9_-]{2,36})\s*:\s*([^;}{]{2,48})")
_GFONT_RE = re.compile(r"fonts\.googleapis\.com/css2?\?family=([A-Za-z0-9+:%_-]+)", re.IGNORECASE)
_FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;}{]{3,70})", re.IGNORECASE)
_STYLESHEET_RE = re.compile(r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)["\']', re.IGNORECASE)
_STYLESHEET_RE_ALT = re.compile(r'<link[^>]+href=["\']([^"\']+\.css[^"\']*)["\'][^>]+rel=["\']stylesheet["\']', re.IGNORECASE)

_STACK_SIGNATURES = {
    "Tailwind CSS": ("tailwind", "--tw-", "bg-slate-", "bg-zinc-", "flex-col"),
    "Radix / shadcn": ("data-radix-", "data-slot=", "radix-ui", "shadcn"),
    "21st.dev / Animated Registries": ("21st.dev", "aceternity", "magicui", "reactbits", "motion-primitives", "uiverse"),
    "Framer Motion / Motion": ("framer-motion", "data-framer-", "motion.dev", "data-projection-id"),
    "GSAP / ScrollTrigger": ("gsap", "scrolltrigger", "greensock"),
    "Lenis Smooth Scroll": ("lenis", "data-lenis"),
    "Three.js / R3F": ("three.js", "three.min.js", "three.module", "@react-three", "three/build"),
    "WebGL / GLSL Shaders": ("webgl", "webgl2", "gl_fragcolor", "gl_position", "shadermaterial", "glsl"),
    "Canvas / Particle Engine": ("<canvas", "tsparticles", "particles.js", "particle", "requestanimationframe"),
    "Rive Interactive": ("rive-app", "@rive-app", ".riv"),
    "Spline 3D": ("spline.design", "@splinetool", "spline-viewer"),
    "PixiJS / Phaser": ("pixi.js", "pixijs", "phaser"),
    "Lottie": ("lottie", "dotlottie"),
    "Next.js / React": ("__next_data__", "_next/static", "react-dom"),
    "Vue / Nuxt": ("__nuxt__", "data-v-"),
    "Svelte / Astro": ("astro-island", "__svelte"),
}

_KEYFRAMES_RE = re.compile(r"@keyframes\s+([a-zA-Z0-9_-]+)", re.IGNORECASE)

_PERMISSIVE_LICENSES = {"MIT", "APACHE-2.0", "BSD-2-CLAUSE", "BSD-3-CLAUSE", "ISC", "CC0-1.0", "MPL-2.0", "UNLICENSE"}


def scrub_text(text: str, max_len: int = 300) -> str:
    clean = _BIDI_AND_ZERO_WIDTH.sub("", str(text or ""))
    clean = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", clean)
    return re.sub(r"\s+", " ", clean).strip()[:max_len]


def is_safe_public_url(url: str) -> bool:
    try:
        parsed = urlparse(str(url or "").strip())
    except Exception:
        return False
    if parsed.scheme not in ("https", "http") or not parsed.netloc:
        return False
    if parsed.username or parsed.password:
        return False
    host = (parsed.hostname or "").strip().lower()
    if not host or host in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or host.endswith(".local"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False
    except ValueError:
        pass
    return True


def _fetch_text(url: str, timeout: int = 8, max_bytes: int = 160_000) -> tuple[int, str]:
    if not is_safe_public_url(url):
        raise ValueError("Unsafe URL")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = getattr(resp, "status", 200)
        body = resp.read(max_bytes).decode("utf-8", errors="ignore")
    return status, body


def _normalize_hex(c: str) -> str:
    c = c.lower()
    if len(c) == 4:
        return f"#{c[1]*2}{c[2]*2}{c[3]*2}"
    return c


def reverse_engineer_ui_surface(
    item: Dict,
    fetcher: Optional[Callable[[str], tuple[int, str]]] = None,
) -> Dict:
    """
    Verifies a live demo/website URL and parses both HTML + up to 2 linked CSS
    stylesheets to extract REAL color tokens, fonts, motion stack, and a11y checks.
    Skips scraping github.com chrome so GitHub's own colors never pollute real tokens.
    """
    demo_url = str(item.get("demo_url") or "").strip()
    fallback_url = str(item.get("url") or "").strip()
    is_github_only = (not demo_url) and ("github.com" in fallback_url.lower())
    target_url = demo_url or fallback_url

    lic = str(item.get("license") or "UNSPECIFIED").upper()
    reusable_code = lic in _PERMISSIVE_LICENSES

    re_report: Dict = {
        "verified_live": False,
        "http_status": 0,
        "inspected_url": target_url,
        "has_live_demo": bool(demo_url),
        "license_verdict": f"REUSABLE ({lic})" if reusable_code else f"STUDY_PATTERNS_ONLY ({lic})",
        "colors": [],
        "css_tokens": [],
        "fonts": [],
        "typography_signals": [],
        "detected_stack": [],
        "motion_signals": [],
        "motion_richness": "STATIC_MINIMAL",
        "ux_checks": [],
        "stylesheets_parsed": 0,
    }

    if not target_url or not is_safe_public_url(target_url):
        return re_report

    get_fn = fetcher or _fetch_text
    try:
        status, html = get_fn(target_url)
    except Exception:
        return re_report

    re_report["http_status"] = status
    re_report["verified_live"] = 200 <= status < 400
    if not html or is_github_only:
        # Don't scrape github.com's own UI chrome as if it belonged to the repo!
        return re_report

    # Pull up to 2 external CSS stylesheets for real design tokens
    css_blobs = [html]
    css_hrefs = _STYLESHEET_RE.findall(html) + _STYLESHEET_RE_ALT.findall(html)
    parsed_css = 0
    for href in css_hrefs:
        if parsed_css >= 2:
            break
        full_css_url = urljoin(target_url, href)
        if not is_safe_public_url(full_css_url) or "fonts.googleapis.com" in full_css_url.lower():
            continue
        try:
            c_status, c_body = get_fn(full_css_url)
            if 200 <= c_status < 400 and c_body:
                css_blobs.append(c_body)
                parsed_css += 1
        except Exception:
            continue
    re_report["stylesheets_parsed"] = parsed_css

    combined = "\n".join(css_blobs)
    low = combined.lower()

    # 1. Rank real colors by frequency across HTML + CSS (most used palette colors first!)
    color_counts = Counter(_normalize_hex(c) for c in _HEX_COLOR_RE.findall(combined))
    re_report["colors"] = [c for c, _ in color_counts.most_common(8)]

    # 2. Extract semantic CSS custom properties (--color-*, --bg-*, --primary, --radius, etc.)
    css_tokens: List[str] = []
    seen_vars = set()
    for var_name, var_val in _CSS_VAR_RE.findall(combined):
        vn_l = var_name.lower()
        if vn_l in seen_vars or vn_l.startswith("--tw-"):
            continue
        if any(k in vn_l for k in ("color", "bg", "surface", "primary", "accent", "text", "border", "font", "radius", "shadow", "brand")):
            seen_vars.add(vn_l)
            css_tokens.append(f"{var_name}: {scrub_text(var_val, 40)}")
            if len(css_tokens) >= 12:
                break
    re_report["css_tokens"] = css_tokens

    # 3. Extract Google Fonts & CSS font-family declarations
    fonts: List[str] = []
    for m in _GFONT_RE.findall(combined):
        fname = m.split(":")[0].replace("+", " ").strip()
        if fname and fname not in fonts:
            fonts.append(fname)
    for m in _FONT_FAMILY_RE.findall(combined):
        fname = scrub_text(m.split(",")[0].strip(" \"'"), 32)
        if (
            fname
            and not fname.startswith("var(")
            and fname.lower() not in ("inherit", "sans-serif", "serif", "monospace", "system-ui", "-apple-system", "ui-sans-serif", "initial")
            and fname not in fonts
        ):
            fonts.append(fname)
        if len(fonts) >= 5:
            break
    re_report["fonts"] = fonts[:5]

    # 3b. Detect Typography Craft & Kinetic Text-FX Signals
    typo_signals: List[str] = []
    if "api.fontshare.com" in low:
        typo_signals.append("fontshare-foundry")
    if "font-variation-settings" in low or "opsz" in low or "wght@" in low:
        typo_signals.append("variable-font-axes")
    if "clamp(" in low and "font-size" in low:
        typo_signals.append("fluid-clamp-scale")
    if "tabular-nums" in low:
        typo_signals.append("tabular-numerals")
    if "background-clip: text" in low or "-webkit-background-clip: text" in low:
        typo_signals.append("gradient-clip-text")
    if "text-stroke" in low:
        typo_signals.append("hollow-text-stroke")
    if "letter-spacing: -0.0" in low or "letter-spacing:-0.0" in low:
        typo_signals.append("tight-display-tracking")
    if any(k in low for k in ("splittext", "splittype", "line-mask", "split-char", "char-reveal")):
        typo_signals.append("kinetic-split-text")
    re_report["typography_signals"] = typo_signals

    # 4. Detect UI / Motion / 3D stack
    re_report["detected_stack"] = [
        label for label, sigs in _STACK_SIGNATURES.items() if any(sig in low for sig in sigs)
    ]

    # 4b. Detect animation / WebGL / micro-interaction depth
    motion_signals: List[str] = []
    keyframes = set(_KEYFRAMES_RE.findall(combined))
    if keyframes:
        motion_signals.append(f"css-keyframes:{len(keyframes)}")
    if "cubic-bezier(" in low or "spring(" in low:
        motion_signals.append("custom-easing")
    if "backdrop-filter" in low:
        motion_signals.append("glass-blur-depth")
    if "perspective(" in low or "transform-style: preserve-3d" in low or "translate3d(" in low:
        motion_signals.append("3d-transforms")
    if "scroll-timeline" in low or "view-transition" in low or "scrolltrigger" in low or "lenis" in low:
        motion_signals.append("scroll-choreography")
    if "<canvas" in low or "webgl" in low or "three" in low or "particle" in low or "shader" in low:
        motion_signals.append("canvas-webgl-interactive")
    re_report["motion_signals"] = motion_signals

    stack_set = set(re_report["detected_stack"])
    if stack_set & {"Three.js / R3F", "WebGL / GLSL Shaders", "Spline 3D", "Rive Interactive", "PixiJS / Phaser"} or "canvas-webgl-interactive" in motion_signals:
        re_report["motion_richness"] = "CINEMATIC_3D_MOTION"
    elif stack_set & {"GSAP / ScrollTrigger", "Framer Motion / Motion", "Lenis Smooth Scroll", "21st.dev / Animated Registries"} or len(keyframes) >= 3 or "scroll-choreography" in motion_signals:
        re_report["motion_richness"] = "RICH_INTERACTIVE_MOTION"
    elif motion_signals:
        re_report["motion_richness"] = "SUBTLE_MICRO_INTERACTIONS"
    else:
        re_report["motion_richness"] = "STATIC_MINIMAL"

    # 5. UX & Accessibility signals
    ux_checks: List[str] = []
    if "viewport" in low:
        ux_checks.append("mobile-viewport")
    if "aria-" in low or "<main" in low or "<nav" in low:
        ux_checks.append("semantic-a11y")
    if "prefers-reduced-motion" in low:
        ux_checks.append("reduced-motion-aware")
    if "prefers-color-scheme" in low or "dark:" in low:
        ux_checks.append("dark-mode-ready")
    re_report["ux_checks"] = ux_checks

    return re_report


def generate_tokens_css(name: str, re_info: Dict) -> str:
    """Generates a ready-to-drop CSS variables file from reverse-engineered tokens."""
    lines = [
        f"/* Reverse-Engineered Design Tokens from: {name} */",
        f"/* Source: {re_info.get('inspected_url', '')} | License: {re_info.get('license_verdict', '')} */",
        ":root {",
    ]
    for idx, color in enumerate(re_info.get("colors") or [], 1):
        lines.append(f"  --palette-{idx}: {color};")
    for tok in re_info.get("css_tokens") or []:
        lines.append(f"  {tok};")
    if re_info.get("fonts"):
        lines.append(f"  --font-primary: '{re_info['fonts'][0]}', system-ui, sans-serif;")
    lines.append("}")
    return "\n".join(lines) + "\n"


def generate_design_md(name: str, re_info: Dict) -> str:
    """Generates an AI-ready DESIGN.md you can pass straight to Antigravity/Claude/Cursor."""
    colors = ", ".join(f"`{c}`" for c in (re_info.get("colors") or [])) or "_none extracted_"
    fonts = ", ".join(f"`{f}`" for f in (re_info.get("fonts") or [])) or "_system-ui_"
    typo_sigs = ", ".join(re_info.get("typography_signals") or []) or "_standard_"
    stack = ", ".join(re_info.get("detected_stack") or []) or "_custom_"
    motion = ", ".join(re_info.get("motion_signals") or []) or "_none detected_"
    richness = re_info.get("motion_richness") or "STATIC_MINIMAL"
    ux = ", ".join(re_info.get("ux_checks") or []) or "_verify manually_"
    tokens_block = "\n".join(f"- `{t}`" for t in (re_info.get("css_tokens") or [])) or "- _(No semantic CSS custom properties exposed in static HTML/CSS)_"
    return "\n".join(
        [
            f"# DESIGN.md — Reverse-Engineered Reference ({name})",
            "",
            f"- **Inspected URL:** {re_info.get('inspected_url', '')}",
            f"- **Status:** HTTP `{re_info.get('http_status', 0)}` | **Stylesheets Parsed:** `{re_info.get('stylesheets_parsed', 0)}` | **Motion Tier:** `{richness}`",
            f"- **License Hygiene:** `{re_info.get('license_verdict', 'STUDY_PATTERNS_ONLY')}` *(Never copy branding/copy/logos — study layout, rhythm & tokens only)*",
            "",
            "## 1. Color Palette (Frequency-Ranked)",
            colors,
            "",
            "## 2. Semantic CSS Tokens",
            tokens_block,
            "",
            "## 3. Typography Stack",
            fonts,
            f"- **Typography & Kinetic Text Signals:** `{typo_sigs}`",
            "",
            "## 4. UI & Motion Stack",
            stack,
            f"- **Motion Signals:** `{motion}`",
            "",
            "## 5. UX & Accessibility Signals",
            ux,
            "",
            "## 6. Clean-Room Implementation Prompt",
            f"> Use the color tokens, typography scale, and layout hierarchy above as reference. Do NOT copy brand copy or logos. Respect `prefers-reduced-motion` and build complete loading/empty/error/focus states.",
            "",
        ]
    )
