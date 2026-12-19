import os
import tempfile
import unittest

from collectors.uiux_atlas import learn_reference_site, query_atlas
from collectors.uiux_hunters import fetch_show_hn_creative_ui
from engine.curator import curate_and_reverse_engineer, format_uiux_brief, load_seen_ids, save_seen_ids
from engine.free_assets import search_free_icons
from engine.re_inspector import is_safe_public_url, reverse_engineer_ui_surface
from engine.theme_compiler import compile_full_design_pack, wcag_contrast_ratio
from engine.typography_lab import get_typography_recommendations
from mcp_server import process_jsonrpc


class TestUIUXRadarBot(unittest.TestCase):
    def test_reverse_engineer_extracts_colors_fonts_stack_and_a11y(self):
        sample_html = """
        <!doctype html>
        <html>
          <head>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">
            <style>
              :root { --primary: #6366f1; --surface: #0f172a; }
              @media (prefers-reduced-motion: reduce) {}
            </style>
          </head>
          <body class="bg-slate-950 dark:text-white">
            <main data-radix-dialog="true" data-framer-appear-id="hero"></main>
          </body>
        </html>
        """
        item = {
            "id": "gh:dev/awesome-ui",
            "category": "WEBSITE",
            "title": "dev/awesome-ui",
            "url": "https://github.com/dev/awesome-ui",
            "demo_url": "https://awesome-ui.example.org",
            "license": "MIT",
        }
        re_info = reverse_engineer_ui_surface(item, fetcher=lambda _: (200, sample_html))
        self.assertTrue(re_info["verified_live"])
        self.assertIn("#6366f1", re_info["colors"])
        self.assertIn("Space Grotesk", re_info["fonts"])
        self.assertIn("Tailwind CSS", re_info["detected_stack"])
        self.assertIn("Radix / shadcn", re_info["detected_stack"])
        self.assertIn("Framer Motion / Motion", re_info["detected_stack"])
        self.assertIn("reduced-motion-aware", re_info["ux_checks"])
        self.assertEqual(re_info["license_verdict"], "REUSABLE (MIT)")

    def test_balanced_category_curation_and_dedupe(self):
        items = [
            {"id": "g1", "category": "GAME", "source": "GitHub Open-Source UI/UX", "title": "Godot HUD Kit", "url": "https://github.com/a/g1", "stars": 120, "license": "MIT"},
            {"id": "a1", "category": "APP", "source": "GitHub Open-Source UI/UX", "title": "SwiftUI Motion", "url": "https://github.com/a/a1", "stars": 200, "license": "MIT"},
            {"id": "w1", "category": "WEBSITE", "source": "Codrops", "title": "WebGL Scroll", "url": "https://tympanus.net/1", "stars": 0, "license": "STUDY_REFERENCE_ONLY"},
            {"id": "m1", "category": "MATERIAL", "source": "GitHub Open-Source UI/UX", "title": "Phosphor Icons", "url": "https://github.com/a/m1", "stars": 500, "license": "MIT"},
        ]
        curated = curate_and_reverse_engineer(items, seen_ids=set(), per_category=1, max_total=4, html_fetcher=lambda _: (200, "<main></main>"))
        cats = {c["category"] for c in curated}
        self.assertEqual(cats, {"GAME", "APP", "WEBSITE", "MATERIAL"})

        md = format_uiux_brief(curated, total_scanned=4, source_health=[{"source": "GitHub UI/UX", "status": "ok", "count": 3}])
        self.assertIn("UI/UX Radar", md)
        self.assertIn("Extracted Palette", md)

        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "seen.json")
            save_seen_ids(p, {"g1", "a1"})
            self.assertEqual(load_seen_ids(p), {"g1", "a1"})

    def test_ssrf_url_guard(self):
        self.assertTrue(is_safe_public_url("https://tympanus.net/codrops/"))
        self.assertFalse(is_safe_public_url("http://127.0.0.1:3000"))
        self.assertFalse(is_safe_public_url("http://169.254.169.254/latest/meta-data"))

    def test_multi_engine_compiler_wcag_iconify_and_mcp(self):
        wcag = wcag_contrast_ratio("#ffffff", "#0b0d12")
        self.assertTrue(wcag["aa_normal"])
        self.assertTrue(wcag["aaa_normal"])

        with tempfile.TemporaryDirectory() as tmp:
            re_info = {
                "inspected_url": "https://example.org",
                "http_status": 200,
                "stylesheets_parsed": 1,
                "license_verdict": "STUDY_PATTERNS_ONLY",
                "colors": ["#0b0d12", "#6366f1", "#f8fafc"],
                "css_tokens": ["--primary: #6366f1"],
                "fonts": ["Inter"],
                "detected_stack": ["Tailwind CSS"],
                "ux_checks": ["dark-mode-ready"],
            }
            pack = compile_full_design_pack("example.org", re_info, tmp)
            for p in pack["files"].values():
                self.assertTrue(os.path.exists(p))

        icons = search_free_icons(
            "sword",
            pack="game",
            fetcher=lambda _: {"total": 1, "icons": ["game-icons:broadsword"], "collections": {"game-icons": {"name": "Game Icons", "license": {"spdx": "CC-BY-3.0"}}}},
        )
        self.assertEqual(icons["icons"][0]["id"], "game-icons:broadsword")

        init_r = process_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init_r["result"]["serverInfo"]["name"], "uiux-radar-mcp")
        tools_r = process_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        self.assertEqual(len(tools_r["result"]["tools"]), 8)
        call_r = process_jsonrpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "check_wcag_contrast", "arguments": {"fg": "#ffffff", "bg": "#000000"}}})
        self.assertFalse(call_r["result"]["isError"])

    def test_real_world_atlas_motion_detection_and_show_hn(self):
        all_sites = query_atlas()
        urls = {s["url"] for s in all_sites}
        self.assertIn("https://21st.dev/", urls)
        self.assertIn("https://particles.casberry.in/", urls)
        self.assertIn("https://www.pinterest.com/awwwards/", urls)

        with tempfile.TemporaryDirectory() as tmp:
            atlas_file = os.path.join(tmp, "atlas.json")
            learned = learn_reference_site(
                "https://particles.casberry.in/",
                name="Casberry Particles",
                category="MATERIAL",
                path=atlas_file,
                fetcher=lambda _: (200, '<html><canvas id="swarm"></canvas><script src="three.min.js"></script><style>@keyframes glow{}</style></html>'),
            )
            self.assertEqual(learned["entry"]["motion_richness"], "CINEMATIC_3D_MOTION")
            self.assertIn("Three.js / R3F", learned["entry"]["detected_stack"])

        fake_hn = '{"hits": [{"objectID": "999", "title": "Show HN: Interactive WebGL Particle UI Studio", "url": "https://particles.casberry.in/", "points": 142}]}'
        hn_items, hn_health = fetch_show_hn_creative_ui(limit=5, fetcher=lambda _: fake_hn)
        self.assertEqual(hn_health["status"], "ok")
        self.assertEqual(len(hn_items), 1)
        self.assertEqual(hn_items[0]["category"], "MATERIAL")

    def test_typography_lab_and_kinetic_text_signals(self):
        typo = get_typography_recommendations(target="WEBSITE")
        self.assertGreaterEqual(typo["count"], 3)
        self.assertTrue(any(s["display_font"] == "Clash Display" for s in typo["systems"]))
        self.assertGreaterEqual(len(typo["kinetic_text_patterns"]), 5)

        typo_sites = query_atlas(cluster="TYPOGRAPHY_FOUNDRIES")
        self.assertTrue(any("fontshare.com" in s["url"] for s in typo_sites))

        re_info = reverse_engineer_ui_surface(
            {"title": "test", "url": "https://example.org", "demo_url": "https://example.org"},
            fetcher=lambda _: (
                200,
                '<link href="https://api.fontshare.com/v2/css?f[]=clash-display@700">'
                '<style>h1{font-size:clamp(3rem,6vw,5rem);letter-spacing:-0.03em;-webkit-text-stroke:1px #fff;background-clip:text;font-variant-numeric:tabular-nums;}</style>',
            ),
        )
        self.assertIn("fontshare-foundry", re_info["typography_signals"])
        self.assertIn("fluid-clamp-scale", re_info["typography_signals"])
        self.assertIn("hollow-text-stroke", re_info["typography_signals"])
        self.assertIn("tabular-numerals", re_info["typography_signals"])


if __name__ == "__main__":
    unittest.main()
