# DESIGN.md — Reverse-Engineered Reference (vercel.com)

- **Inspected URL:** https://vercel.com
- **Status:** HTTP `200` | **Stylesheets Parsed:** `2`
- **License Hygiene:** `STUDY_PATTERNS_ONLY (STUDY_PATTERNS_ONLY)` *(Never copy branding/copy/logos — study layout, rhythm & tokens only)*

## 1. Color Palette (Frequency-Ranked)
`#ffffff`, `#000000`, `#de2670`, `#eaeaea`, `#95bf47`, `#f5f5f5`, `#fafafa`, `#ef4444`

## 2. Semantic CSS Tokens
- `--themed-border: _var(--ds-gray-400)] aria-disabled:![--t`
- `--themed-bg: _var(--ds-background-100)] shadow-[0_0_0`
- `--themed-hover-bg: _var(--ds-gray-alpha-200)] [--themed-fg:`
- `--font-sans: var(--font-geist-sans)`
- `--font-mono: ui-monospace, SFMono-Regular, Menlo, Mon`
- `--color-red-50: #fef2f2`
- `--color-yellow-500: #edb200`
- `--color-slate-300: #cad5e2`
- `--color-gray-50: #f9fafb`
- `--color-gray-200: var(--ds-gray-200)`
- `--color-gray-300: var(--ds-gray-300)`
- `--color-gray-500: var(--ds-gray-500)`

## 3. Typography Stack
`Geist Mono`, `GeistSans`, `GeistSans Fallback`, `Georgia`, `GeistPixelSquare`

## 4. UI & Motion Stack
Tailwind CSS, Radix / shadcn, Next.js / React

## 5. UX & Accessibility Signals
mobile-viewport, semantic-a11y, reduced-motion-aware, dark-mode-ready

## 6. Clean-Room Implementation Prompt
> Use the color tokens, typography scale, and layout hierarchy above as reference. Do NOT copy brand copy or logos. Respect `prefers-reduced-motion` and build complete loading/empty/error/focus states.
