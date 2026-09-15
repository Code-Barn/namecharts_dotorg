/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/namecharts_dotorg/templates/**/*.html",
    "./src/namecharts_dotorg/static/js/**/*.js",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        brand: {
          teal: "#0D9488",
          "teal-dark": "#0F766E",
          "teal-light": "#CCFBF1",
        },
        canvas: {
          base: "#FAFAFA",
          paper: "#FFFFFF",
          border: "#E2E8F0",
        }
      },
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      }
    },
  },
  plugins: [],
}