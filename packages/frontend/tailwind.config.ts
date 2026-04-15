import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#00288e",
          container: "#1e40af",
          fixed: { dim: "#b8c4ff" },
        },
        "on-primary": {
          DEFAULT: "#ffffff",
          container: "#a8b8ff",
        },
        secondary: {
          DEFAULT: "#006c49",
          container: "#6cf8bb",
          fixed: "#6ffbbe",
        },
        "on-secondary-fixed": "#002113",
        tertiary: {
          DEFAULT: "#4c2e00",
          container: "#6b4200",
          fixed: "#ffddb8",
        },
        error: {
          DEFAULT: "#ba1a1a",
          container: "#ffdad6",
        },
        "on-error-container": "#93000a",
        surface: {
          DEFAULT: "#fbf8ff",
          bright: "#fbf8ff",
          dim: "#dad9e3",
          container: {
            lowest: "#ffffff",
            low: "#f4f2fc",
            DEFAULT: "#eeedf7",
            high: "#e8e7f1",
            highest: "#e3e1eb",
          },
        },
        "on-surface": {
          DEFAULT: "#1a1b22",
          variant: "#444653",
        },
        outline: {
          DEFAULT: "#757684",
          variant: "#c4c5d5",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "Inter", "system-ui", "sans-serif"],
      },
      fontSize: {
        "display-lg": [
          "3rem",
          { fontWeight: "700", letterSpacing: "-0.02em", lineHeight: "1.1" },
        ],
        "display-sm": [
          "2.25rem",
          { fontWeight: "700", letterSpacing: "-0.02em", lineHeight: "1.15" },
        ],
        "headline-lg": [
          "1.5rem",
          { fontWeight: "600", letterSpacing: "-0.01em", lineHeight: "1.4" },
        ],
        "headline-sm": [
          "1.25rem",
          { fontWeight: "600", letterSpacing: "0", lineHeight: "1.4" },
        ],
        "body-lg": [
          "1rem",
          { fontWeight: "400", letterSpacing: "0", lineHeight: "1.5" },
        ],
        "body-md": [
          "0.875rem",
          { fontWeight: "400", letterSpacing: "0", lineHeight: "1.5" },
        ],
        "label-md": [
          "0.75rem",
          { fontWeight: "500", letterSpacing: "0.05em", lineHeight: "1.3" },
        ],
        "label-sm": [
          "0.6875rem",
          { fontWeight: "500", letterSpacing: "0.05em", lineHeight: "1.3" },
        ],
      },
      borderRadius: {
        DEFAULT: "0.125rem",
        lg: "0.25rem",
        xl: "0.5rem",
        full: "0.75rem",
      },
      boxShadow: {
        ambient:
          "0 8px 24px rgba(26, 27, 34, 0.04), 0 16px 48px rgba(0, 40, 142, 0.06)",
        "ambient-lg":
          "0 12px 32px rgba(26, 27, 34, 0.06), 0 24px 64px rgba(0, 40, 142, 0.08)",
      },
    },
  },
  plugins: [],
};

export default config;
