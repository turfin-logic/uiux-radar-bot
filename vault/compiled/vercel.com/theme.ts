// Auto-compiled by UI/UX Radar Bot (Clean-Room Design Tokens from vercel.com)
export const theme = {
  colors: {
    background: "#ffffff",
    surface: "#fafafa",
    text: "#000000",
    muted: "#eaeaea",
    accent: "#de2670",
  },
  typography: {
    fontFamily: "Geist Mono",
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
