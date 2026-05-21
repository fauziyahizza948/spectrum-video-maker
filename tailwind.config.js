/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        panel: "#0f1115",
        "panel-2": "#171a21",
        "panel-3": "#1f232c",
        border: "#2a2f3a",
        accent: "#7c5cff",
        "accent-2": "#22d3ee",
        muted: "#8a93a6",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
