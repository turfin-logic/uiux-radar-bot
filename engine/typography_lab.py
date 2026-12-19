"""
Typography Lab & Kinetic Text-FX Knowledge Engine.
Curates verified free commercial typefaces (Fontshare, Uncut.wtf, Velvetyne, Google Variable Fonts),
domain-specific font pairings (Website / SaaS / App / Game HUD), typography craft rules
(optical sizing, fluid clamp(), tracking, tabular numerals), and kinetic text animation recipes.
"""

from __future__ import annotations

from typing import Dict, List


TYPOGRAPHY_SYSTEMS: List[Dict] = [
    {
        "id": "typo:editorial-luxury-advisory",
        "target": "WEBSITE",
        "vibe": "Editorial Luxury / Advisory / High-Trust",
        "display_font": "Instrument Serif",
        "body_font": "Satoshi",
        "mono_font": "JetBrains Mono",
        "cdn_imports": [
            "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&display=swap",
            "https://api.fontshare.com/v2/css?f[]=satoshi@400,500,700&display=swap",
        ],
        "fluid_scale": {
            "hero_h1": "clamp(3.2rem, 6.2vw, 5.6rem)",
            "section_h2": "clamp(2.2rem, 4.2vw, 3.5rem)",
            "body": "clamp(0.98rem, 1.1vw, 1.08rem)",
        },
        "tracking_rules": {
            "display_letter_spacing": "-0.03em",
            "display_line_height": "0.98",
            "eyebrow_tracking": "0.14em",
            "numbers": "font-variant-numeric: tabular-nums",
        },
        "text_fx_recipe": "Split-word masked rise + italic contrast keyword in luminous gradient + subtle scroll-scrubbed opacity fill.",
    },
    {
        "id": "typo:awwwards-kinetic-bold",
        "target": "WEBSITE",
        "vibe": "Awwwards Studio / Kinetic Neo-Grotesk",
        "display_font": "Clash Display",
        "body_font": "General Sans",
        "mono_font": "JetBrains Mono",
        "cdn_imports": [
            "https://api.fontshare.com/v2/css?f[]=clash-display@500,600,700&f[]=general-sans@400,500,600&display=swap",
            "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap",
        ],
        "fluid_scale": {
            "hero_h1": "clamp(3.1rem, 6.8vw, 6.2rem)",
            "section_h2": "clamp(2.1rem, 4vw, 3.4rem)",
            "body": "1rem",
        },
        "tracking_rules": {
            "display_letter_spacing": "-0.035em",
            "display_line_height": "0.96",
            "eyebrow_tracking": "0.12em",
            "numbers": "font-variant-numeric: tabular-nums",
        },
        "text_fx_recipe": "Hollow text-stroke outline to solid fill reveal on scroll + split-character wave stagger (0.025s/char).",
    },
    {
        "id": "typo:modern-saas-ai",
        "target": "WEBSITE",
        "vibe": "Modern AI / SaaS / Developer Tool",
        "display_font": "Bricolage Grotesque",
        "body_font": "Plus Jakarta Sans",
        "mono_font": "JetBrains Mono",
        "cdn_imports": [
            "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap",
        ],
        "fluid_scale": {
            "hero_h1": "clamp(2.9rem, 5.5vw, 4.9rem)",
            "section_h2": "clamp(2rem, 3.6vw, 3rem)",
            "body": "0.98rem",
        },
        "tracking_rules": {
            "display_letter_spacing": "-0.03em",
            "display_line_height": "1.04",
            "eyebrow_tracking": "0.1em",
            "numbers": "font-variant-numeric: tabular-nums",
        },
        "text_fx_recipe": "Variable font optical-size (`opsz`) scaling + character scramble-decode on monospace badges.",
    },
    {
        "id": "typo:mobile-app-precision",
        "target": "APP",
        "vibe": "Clean Fintech / Consumer Mobile App",
        "display_font": "Cabinet Grotesk",
        "body_font": "Plus Jakarta Sans",
        "mono_font": "JetBrains Mono",
        "cdn_imports": [
            "https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@600,700,800&display=swap",
            "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500&display=swap",
        ],
        "fluid_scale": {
            "hero_h1": "clamp(2rem, 5vw, 2.75rem)",
            "section_h2": "1.4rem",
            "body": "0.94rem",
        },
        "tracking_rules": {
            "display_letter_spacing": "-0.025em",
            "display_line_height": "1.1",
            "eyebrow_tracking": "0.08em",
            "numbers": "font-variant-numeric: tabular-nums (critical for live balances & timers)",
        },
        "text_fx_recipe": "Rolling slot-machine digit transitions for balances/KPIs + crisp 160ms spring label fades.",
    },
    {
        "id": "typo:game-cyber-hud",
        "target": "GAME",
        "vibe": "Sci-Fi / Racing / Tactical Game HUD",
        "display_font": "Syne",
        "body_font": "Chakra Petch",
        "mono_font": "JetBrains Mono",
        "cdn_imports": [
            "https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Chakra+Petch:wght@500;600;700&family=JetBrains+Mono:wght@500;700&display=swap",
        ],
        "fluid_scale": {
            "hero_h1": "clamp(2.8rem, 6vw, 5.2rem)",
            "section_h2": "clamp(1.6rem, 3vw, 2.4rem)",
            "body": "0.95rem",
        },
        "tracking_rules": {
            "display_letter_spacing": "0.04em",
            "display_line_height": "0.95",
            "eyebrow_tracking": "0.18em",
            "numbers": "font-variant-numeric: tabular-nums lining-nums",
        },
        "text_fx_recipe": "Glitch/scramble telemetry decode on HUD callouts + sharp outline-stroke + chromatic aberration pulse on combo hits.",
    },
]

KINETIC_TEXT_PATTERNS: List[Dict] = [
    {
        "name": "Split-Character Masked Rise",
        "best_for": "Hero H1 Headlines (Websites & Landing Pages)",
        "mechanism": "Wrap each line/word/char in overflow:hidden span and stagger yPercent: 110 -> 0 with power4.out.",
        "css_hint": ".line-mask { overflow: hidden; display: block; }",
    },
    {
        "name": "Hollow Stroke-to-Fill Scroll Reveal",
        "best_for": "Awwwards Section Headers & Showcase Titles",
        "mechanism": "Use -webkit-text-stroke: 1px currentColor + transparent fill, then scrub background-size 0% -> 100% with background-clip: text.",
        "css_hint": "-webkit-text-stroke: 1px rgba(248,250,252,0.45); color: transparent;",
    },
    {
        "name": "Variable Font Proximity Weight Wave",
        "best_for": "Interactive Brand Marks & Studio Heroes",
        "mechanism": "Animate font-variation-settings: 'wght' 300..900 based on cursor distance to each character.",
        "css_hint": "font-variation-settings: 'wght' var(--char-wght, 500);",
    },
    {
        "name": "Cyber/Financial Scramble-Decode",
        "best_for": "Mono Eyebrows, Game HUDs, Live Counters",
        "mechanism": "Cycle random glyph frames for 220ms before locking each target character left-to-right.",
        "css_hint": "font-family: var(--font-mono); font-variant-numeric: tabular-nums;",
    },
    {
        "name": "Editorial Serif Italic Contrast",
        "best_for": "Advisory, Luxury, Portfolio & SaaS Value Props",
        "mechanism": "Pair tight geometric sans (Satoshi/General Sans) with 1–2 italicized high-contrast serif words (Instrument Serif) inside the same headline.",
        "css_hint": "h1 em { font-family: 'Instrument Serif', serif; font-style: italic; font-weight: 400; }",
    },
]

TYPOGRAPHY_CRAFT_RULES: List[str] = [
    "Tighten display headline tracking (-0.025em to -0.04em) and line-height (0.95 to 1.08); never leave big headings at default 1.4 line-height.",
    "Always apply `font-variant-numeric: tabular-nums` on prices, GST totals, timers, scores, and dashboards so digits never jitter during animations.",
    "Use 2 complementary voices max (+ 1 mono for metadata/numbers): e.g. Display Serif/Grotesk + Clean Sans + JetBrains Mono.",
    "Use fluid `clamp(min, vw, max)` type scales so headlines stay dramatic on 1440px desktop and clean on 375px mobile without jarring breakpoint jumps.",
    "Limit body copy width to 52–66ch (`max-width: 60ch`) and keep body line-height between 1.55 and 1.7 for effortless readability.",
]

LOGO_LOCKUP_CRAFT_RULES: List[str] = [
    "NEVER use a lazy single text letter inside a plain rounded square (e.g. `[P]`) as a brand logo.",
    "Craft a clean, bespoke geometric SVG emblem (2–3 balanced vector strokes/shapes representing the domain) and ship a matching `favicon.svg`.",
    "Use a proper 2-line stacked Brand Lockup: tight-tracked bold primary name on top + small uppercase wide-tracked (`0.12em`) descriptor subtitle below — never cramp firm name and subtitle inline on one line.",
    "Maintain optical alignment between the SVG emblem height (36–40px) and the combined height of the 2-line wordmark lockup.",
]


def get_typography_recommendations(target: str = "ALL", search: str = "") -> Dict:
    tgt = (target or "ALL").upper()
    q = (search or "").strip().lower()
    systems = []
    for s in TYPOGRAPHY_SYSTEMS:
        if tgt != "ALL" and s["target"] != tgt:
            continue
        if q:
            blob = f"{s['vibe']} {s['display_font']} {s['body_font']} {s['text_fx_recipe']}".lower()
            if q not in blob:
                continue
        systems.append(s)
    return {
        "target": tgt,
        "count": len(systems),
        "systems": systems,
        "kinetic_text_patterns": KINETIC_TEXT_PATTERNS,
        "craft_rules": TYPOGRAPHY_CRAFT_RULES,
        "logo_lockup_rules": LOGO_LOCKUP_CRAFT_RULES,
    }
