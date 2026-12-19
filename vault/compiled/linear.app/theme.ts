// Auto-compiled by UI/UX Radar Bot (Clean-Room Design Tokens from linear.app)
export const theme = {
  colors: {
    background: "#000000",
    surface: "#08090a",
    text: "#9c9da1",
    muted: "#08090a",
    accent: "#6366f1",
  },
  typography: {
    fontFamily: "Inter",
    h1: { fontSize: 28, fontWeight: "700" as const, lineHeight: 34 },
    body: { fontSize: 15, fontWeight: "400" as const, lineHeight: 22 },
  },
  radius: {
    sm: 6,
    md: 12,
    lg: 18,
    pill: 999,
  },
  spacing: {
    xs: 4,
    sm: 8,
    md: 16,
    lg: 24,
    xl: 32,
  },
} as const;

export type AppTheme = typeof theme;
