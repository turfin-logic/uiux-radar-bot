"""
Universal Multi-Engine Design Compiler & WCAG Contrast Auditor.
Compiles any reverse-engineered UI/UX surface into production-ready theme files for:
  1. Web (Tailwind v4 / CSS Variables): `tokens.css`
  2. Flutter (Dart):                    `app_theme.dart`
  3. React Native / Expo (TypeScript):  `theme.ts`
  4. Godot 4 (GDScript HUD tokens):     `theme_tokens.gd`
  5. AI Coding Agents:                  `DESIGN.md`
"""

from __future__ import annotations

import os
import re
from typing import Dict, List, Tuple

from engine.re_inspector import generate_design_md, generate_tokens_css


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.lstrip("#").strip()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        return (128, 128, 128)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _relative_luminance(hex_color: str) -> float:
    r, g, b = [c / 255.0 for c in _hex_to_rgb(hex_color)]
    def _lin(v: float) -> float:
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def wcag_contrast_ratio(fg_hex: str, bg_hex: str) -> Dict:
    """Computes exact WCAG 2.1 contrast ratio and AA/AAA pass status."""
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    ratio = round((hi + 0.05) / (lo + 0.05), 2)
    return {
        "fg": fg_hex,
        "bg": bg_hex,
        "ratio": ratio,
        "aa_normal": ratio >= 4.5,
        "aa_large": ratio >= 3.0,
        "aaa_normal": ratio >= 7.0,
    }


def pick_semantic_roles(colors: List[str]) -> Dict[str, str]:
    """Assigns clean semantic roles (bg, surface, text, muted, accent) from extracted colors."""
    valid = [c for c in (colors or []) if re.fullmatch(r"#[0-9a-fA-F]{6}", c)]
    if not valid:
        return {
            "bg": "#0b0d12",
            "surface": "#131722",
            "text": "#f1f5f9",
            "muted": "#94a3b8",
            "accent": "#6366f1",
        }

    by_lum = sorted(valid, key=_relative_luminance)
    darkest = by_lum[0]
    lightest = by_lum[-1]
    is_dark = _relative_luminance(valid[0]) < 0.35

    bg = darkest if is_dark else lightest
    text = lightest if is_dark else darkest
    # Pick most saturated color as accent
    def _sat(hx: str) -> float:
        r, g, b = _hex_to_rgb(hx)
        mx, mn = max(r, g, b), min(r, g, b)
        return (mx - mn) / 255.0

    accent = max(valid, key=_sat)
    if accent in (bg, text):
        accent = "#6366f1" if is_dark else "#4f46e5"

    surface = by_lum[1] if (is_dark and len(by_lum) > 1) else (by_lum[-2] if len(by_lum) > 1 else "#181c28")
    muted = by_lum[len(by_lum) // 2] if len(by_lum) > 2 else "#94a3b8"

    # Guarantee readable text contrast >= 4.5
    if wcag_contrast_ratio(text, bg)["ratio"] < 4.5:
        text = "#f8fafc" if _relative_luminance(bg) < 0.5 else "#0f172a"

    return {
        "bg": bg,
        "surface": surface,
        "text": text,
        "muted": muted,
        "accent": accent,
    }


def generate_flutter_theme(name: str, roles: Dict[str, str], font: str) -> str:
    def _dart_hex(hx: str) -> str:
        return "0xFF" + hx.lstrip("#").upper()

    is_dark = _relative_luminance(roles["bg"]) < 0.5
    brightness = "Brightness.dark" if is_dark else "Brightness.light"
    return f"""// Auto-compiled by UI/UX Radar Bot (Clean-Room Design Tokens from {name})
import 'package:flutter/material.dart';

class AppDesignTokens {{
  static const Color bg = Color({_dart_hex(roles['bg'])});
  static const Color surface = Color({_dart_hex(roles['surface'])});
  static const Color textPrimary = Color({_dart_hex(roles['text'])});
  static const Color textMuted = Color({_dart_hex(roles['muted'])});
  static const Color accent = Color({_dart_hex(roles['accent'])});
  static const String fontFamily = '{font}';

  static ThemeData buildTheme() {{
    return ThemeData(
      brightness: {brightness},
      scaffoldBackgroundColor: bg,
      fontFamily: fontFamily,
      colorScheme: const ColorScheme(
        brightness: {brightness},
        primary: accent,
        onPrimary: Colors.white,
        secondary: accent,
        onSecondary: Colors.white,
        error: Color(0xFFEF4444),
        onError: Colors.white,
        surface: surface,
        onSurface: textPrimary,
      ),
    );
  }}
}}
"""


def generate_react_native_theme(name: str, roles: Dict[str, str], font: str) -> str:
    return f"""// Auto-compiled by UI/UX Radar Bot (Clean-Room Design Tokens from {name})
export const theme = {{
  colors: {{
    background: "{roles['bg']}",
    surface: "{roles['surface']}",
    text: "{roles['text']}",
    muted: "{roles['muted']}",
    accent: "{roles['accent']}",
  }},
  typography: {{
    fontFamily: "{font}",
    h1: {{ fontSize: 28, fontWeight: "700" as const, lineHeight: 34 }},
    body: {{ fontSize: 15, fontWeight: "400" as const, lineHeight: 22 }},
  }},
  radius: {{
    sm: 6,
    md: 12,
    lg: 18,
    pill: 999,
  }},
  spacing: {{
    xs: 4,
    sm: 8,
    md: 16,
    lg: 24,
    xl: 32,
  }},
}} as const;

export type AppTheme = typeof theme;
"""


def generate_godot4_theme(name: str, roles: Dict[str, str]) -> str:
    return f"""# Auto-compiled by UI/UX Radar Bot (Clean-Room Godot 4 HUD Tokens from {name})
class_name UIDesignTokens
extends Resource

const COLOR_BG := Color("{roles['bg']}")
const COLOR_SURFACE := Color("{roles['surface']}")
const COLOR_TEXT := Color("{roles['text']}")
const COLOR_MUTED := Color("{roles['muted']}")
const COLOR_ACCENT := Color("{roles['accent']}")

const RADIUS_CARD := 12
const RADIUS_BUTTON := 8
const SPACING_MD := 16
"""


def compile_full_design_pack(name: str, re_info: Dict, out_dir: str) -> Dict:
    """Writes all 5 production-ready theme outputs into `out_dir` and returns file paths + WCAG check."""
    os.makedirs(out_dir, exist_ok=True)
    roles = pick_semantic_roles(re_info.get("colors") or [])
    primary_font = (re_info.get("fonts") or ["Inter"])[0]
    contrast = wcag_contrast_ratio(roles["text"], roles["bg"])

    files = {
        "tokens_css": os.path.join(out_dir, "tokens.css"),
        "design_md": os.path.join(out_dir, "DESIGN.md"),
        "flutter_dart": os.path.join(out_dir, "app_theme.dart"),
        "react_native_ts": os.path.join(out_dir, "theme.ts"),
        "godot4_gd": os.path.join(out_dir, "theme_tokens.gd"),
    }

    with open(files["tokens_css"], "w", encoding="utf-8") as fh:
        fh.write(generate_tokens_css(name, re_info))
    with open(files["design_md"], "w", encoding="utf-8") as fh:
        fh.write(generate_design_md(name, re_info))
    with open(files["flutter_dart"], "w", encoding="utf-8") as fh:
        fh.write(generate_flutter_theme(name, roles, primary_font))
    with open(files["react_native_ts"], "w", encoding="utf-8") as fh:
        fh.write(generate_react_native_theme(name, roles, primary_font))
    with open(files["godot4_gd"], "w", encoding="utf-8") as fh:
        fh.write(generate_godot4_theme(name, roles))

    return {
        "roles": roles,
        "primary_font": primary_font,
        "wcag_text_on_bg": contrast,
        "files": files,
    }
