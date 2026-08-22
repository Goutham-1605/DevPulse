/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0B0D10",
        surface: "#14171C",
        border: "#262B33",
        ink: "#ECE9E2",
        muted: "#7B8494",
        amber: "#FFB300",
        info: "#4C8DFF",
        warning: "#FFB300",
        error: "#FF5C5C",
      },
      fontFamily: {
        mono: ["'IBM Plex Mono'", "monospace"],
        sans: ["Inter", "sans-serif"],
      },
    },
  },
  plugins: [],
};