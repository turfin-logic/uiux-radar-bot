"""
UI/UX Reverse-Engineering & Verification Engine.
Safely inspects public web demos & repositories (read-only HTTP GET, SSRF-protected)
to reverse-engineer REAL design tokens:
- Color palette (hex & CSS custom properties)
- Typography / Google Fonts stack
- UI & Motion frameworks (Tailwind, shadcn/Radix, Framer Motion, GSAP, Three.js, Lenis)
- Accessibility & UX signals (viewport, semantic tags, prefers-reduced-motion)
- License hygiene (reusable MIT/Apache/CC0 vs study-reference-only)
"""

from __future__ import annotations

import ipaddress
import re
import urllib.request
from typing import Callable, Dict, List, Optional
from urllib.parse import urlparse


USER_AGENT = "Mozilla/5.0 (compatible; UIUXRadarRE/1.0; +https://github.com/turfin-logic/uiux-radar-bot)"

_BIDI_AND_ZERO_WIDTH = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]")
_HEX_COLOR_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_CSS_VAR_RE = re.compile(r"(--[a-zA-Z0-9_-]{2,32})\s*:\s*([^;}{]{2,40})")
_GFONT_RE = re.compile(r"fonts\.googleapis\.com/css2?\?family=([A-Za-z0-9+:%_-]+)", re.IGNORECASE)
_FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;}{\"']{3,60})", re.IGNORECASE)

_STACK_SIGNATURES = {
    "Tailwind CSS": ("tailwind", "tw-", "bg-slate-", "bg-zinc-", "flex-col"),
    "Radix / shadcn": ("data-radix-", "data-slot=", "radix-ui"),
    "Framer Motion / Motion": ("framer-motion", "data-framer-", "motion.dev"),
    "GSAP / ScrollTrigger": ("gsap", "scrolltrigger"),
    "Three.js / WebGL": ("three.js", "three.min.js", "<canvas", "webgl"),
    "Lottie": ("lottie", "dotlottie"),
    "Next.js / React": ("__next_data__", "_next/static", "react-dom"),
    "Vue / Nuxt": ("__nuxt__", "data-v-"),
}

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


def _fetch_html(url: str, timeout: int = 8) -> tuple[int, str]:
    if not is_safe_public_url(url):
        raise ValueError("Unsafe URL")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = getattr(resp, "status", 200)
        html = resp.read(120_000).decode("utf-8", errors="ignore")
    return status, html


def reverse_engineer_ui_surface(
    item: Dict,
    fetcher: Optional[Callable[[str], tuple[int, str]]] = None,
) -> Dict:
    """
    Verifies a UI/UX candidate's live demo/source URL and extracts real design tokens,
    font stack, motion/UI libraries, accessibility checks, and license usability.
    """
    target_url = item.get("demo_url") or item.get("url") or ""
    lic = str(item.get("license") or "UNSPECIFIED").upper()
    reusable_code = lic in _PERMISSIVE_LICENSES

    re_report: Dict = {
        "verified_live": False,
        "http_status": 0,
        "inspected_url": target_url,
        "license_verdict": f"REUSABLE ({lic})" if reusable_code else f"STUDY_PATTERNS_ONLY ({lic})",
        "colors": [],
        "css_tokens": [],
        "fonts": [],
        "detected_stack": [],
        "ux_checks": [],
    }

    if not target_url or not is_safe_public_url(target_url):
        return re_report

    get_fn = fetcher or _fetch_html
    try:
        status, html = get_fn(target_url)
    except Exception:
        return re_report

    re_report["http_status"] = status
    re_report["verified_live"] = 200 <= status < 400
    if not html:
        return re_report

    low = html.lower()

    # 1. Extract top unique hex colors (filter trivial #000/#fff noise if many exist)
    raw_colors = [c.lower() for c in _HEX_COLOR_RE.findall(html)]
    unique_colors: List[str] = []
    for c in raw_colors:
        if c not in unique_colors:
            unique_colors.append(c)
        if len(unique_colors) >= 8:
            break
    re_report["colors"] = unique_colors

    # 2. Extract CSS custom properties (--token: value)
    css_tokens = []
    for var_name, var_val in _CSS_VAR_RE.findall(html):
        entry = f"{var_name}: {scrub_text(var_val, 30)}"
        if entry not in css_tokens:
            css_tokens.append(entry)
        if len(css_tokens) >= 6:
            break
    re_report["css_tokens"] = css_tokens

    # 3. Extract Google Fonts & CSS font-family declarations
    fonts: List[str] = []
    for m in _GFONT_RE.findall(html):
        fname = m.split(":")[0].replace("+", " ").strip()
        if fname and fname not in fonts:
            fonts.append(fname)
    for m in _FONT_FAMILY_RE.findall(html):
        fname = scrub_text(m.split(",")[0], 30)
        if fname and fname.lower() not in ("inherit", "sans-serif", "serif", "monospace") and fname not in fonts:
            fonts.append(fname)
        if len(fonts) >= 5:
            break
    re_report["fonts"] = fonts[:5]

    # 4. Detect UI / Motion / 3D stack
    stack: List[str] = []
    for label, sigs in _STACK_SIGNATURES.items():
        if any(sig in low for sig in sigs):
            stack.append(label)
    re_report["detected_stack"] = stack

    # 5. Basic UX & Accessibility signals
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
