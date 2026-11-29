/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        moolya: {
          bg: "#FCFBFE",
          lavender: "#F4EEFF",
          purple: "#7939EF",
          "purple-deep": "#5122B8",
          "purple-hover": "#6b2fe0",
          text: "#171321",
          muted: "#777184",
          border: "#E9E1F2",
          surface: "#FFFFFF",
        },
      },
      fontFamily: {
        sans: ["var(--font-manrope)", "Manrope", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "sans-serif"],
        display: ["var(--font-manrope)", "Manrope", "sans-serif"],
      },
      borderRadius: {
        "card": "22px",
        "card-lg": "26px",
      },
      boxShadow: {
        "moolya-sm": "0 2px 8px -2px rgba(121, 57, 239, 0.05), 0 1px 4px -1px rgba(23, 19, 33, 0.04)",
        "moolya-card": "0 8px 24px -6px rgba(121, 57, 239, 0.07), 0 2px 6px -1px rgba(23, 19, 33, 0.03)",
        "moolya-hover": "0 16px 36px -8px rgba(121, 57, 239, 0.12), 0 4px 12px -2px rgba(23, 19, 33, 0.04)",
        "nav-capsule": "0 8px 28px -4px rgba(81, 34, 184, 0.08), 0 2px 8px -2px rgba(23, 19, 33, 0.04)",
      },
      animation: {
        "orb-pulse": "orbPulse 3s ease-in-out infinite",
        "orb-spin": "orbSpin 12s linear infinite",
        "wave-pulse": "wavePulse 1.2s ease-in-out infinite alternate",
      },
      keyframes: {
        orbPulse: {
          "0%, 100%": { transform: "scale(1)", opacity: "0.85" },
          "50%": { transform: "scale(1.08)", opacity: "1" },
        },
        orbSpin: {
          "0%": { transform: "rotate(0deg)" },
          "100%": { transform: "rotate(360deg)" },
        },
        wavePulse: {
          "0%": { height: "20%" },
          "100%": { height: "100%" },
        },
      },
    },
  },
  plugins: [],
};
