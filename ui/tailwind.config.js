/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          700: "#1E3A8A",
          600: "#2563EB",
          400: "#60A5FA",
        },
        ink: {
          900: "#0B1220",
          600: "#475569",
        },
        surface: {
          100: "#F7F9FC",
          0: "#FFFFFF",
        },
      },
      fontFamily: {
        sans: ["PingFang SC", "Microsoft YaHei", "Segoe UI", "sans-serif"],
      },
    },
  },
  plugins: [],
};
