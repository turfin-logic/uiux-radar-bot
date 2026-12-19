# 🎨 UI/UX Radar Bot (Open Source)

**24/7 Zero-Cost Autonomous UI/UX Discovery & Design-Token Reverse-Engineering Bot.**

Every day, UI/UX Radar hunts fresh, verified UI/UX references and open-source materials across **4 categories** — **Games**, **Mobile Apps**, **Websites/SaaS**, and **Creative Material/Motion** — verifies every link live, reverse-engineers its real design tokens, checks license hygiene, and delivers a clean daily brief via GitHub Issues.

## What It Reverse-Engineers Automatically (Pure Python Stdlib — $0 API Cost)
- **Live Reachability Check:** Verifies HTTP 200/3xx (with strict SSRF protection).
- **Color Palette & CSS Tokens:** Extracts real hex colors & CSS custom properties (`--primary`, `--surface`, etc.).
- **Typography Stack:** Detects Google Fonts & CSS `font-family` declarations.
- **UI & Motion Stack:** Identifies Tailwind CSS, Radix/shadcn, Framer Motion, GSAP, Three.js/WebGL, Lottie, Next.js/React, Vue/Nuxt.
- **UX & Accessibility Checks:** Checks mobile viewport, ARIA/semantic landmarks, dark-mode readiness, and `prefers-reduced-motion`.
- **License Hygiene:** Separates **reusable open-source code (`MIT / Apache-2.0 / CC0`)** from **study-patterns-only** references so you never copy unlicensed branding or assets.

## Quick Start
```bash
python uiux_radar.py --hunt --max 8
```

## License
MIT
