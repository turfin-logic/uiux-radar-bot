# DESIGN.md — Reverse-Engineered Reference (stripe.com)

- **Inspected URL:** https://stripe.com
- **Status:** HTTP `200` | **Stylesheets Parsed:** `2`
- **License Hygiene:** `STUDY_PATTERNS_ONLY (STUDY_PATTERNS_ONLY)` *(Never copy branding/copy/logos — study layout, rhythm & tokens only)*

## 1. Color Palette (Frequency-Ranked)
`#000000`, `#ffffff`, `#181818`, `#ffd601`, `#ee30fb`, `#635bff`, `#010202`, `#d563fb`

## 2. Semantic CSS Tokens
- `--hds-button-border-width: 1px`
- `--navigation-border-radius: var(--hds-space-core-radius-md)`
- `--hds-card-accent-direction: 90deg`
- `--hds-card-accent-slice-offset: calc( var(--hds-card-accent-slice-index)`
- `--hds-card-accent-slice-size: calc( var(--hds-card-accent-slice-count)`
- `--hds-card-accent-slice-position: var(--hds-card-accent-slice-offset) 0`
- `--hds-card-accent-thickness: var(--hds-space-core-150)`
- `--hds-card-accent-background: linear-gradient( var(--hds-card-accent-d`
- `--hds-card-accent-shutter-band: calc(100% / 13)`
- `--hds-color-button-secondary-bg: var(--hds-color-action-bg-transparent)`
- `--hds-color-button-secondary-border: var(--hds-color-action-border-quiet)`
- `--hds-color-button-secondary-text: var(--hds-color-action-text-solid)`

## 3. Typography Stack
`sohne-var`, `SourceCodePro`

## 4. UI & Motion Stack
Three.js / WebGL

## 5. UX & Accessibility Signals
mobile-viewport, semantic-a11y, reduced-motion-aware

## 6. Clean-Room Implementation Prompt
> Use the color tokens, typography scale, and layout hierarchy above as reference. Do NOT copy brand copy or logos. Respect `prefers-reduced-motion` and build complete loading/empty/error/focus states.
