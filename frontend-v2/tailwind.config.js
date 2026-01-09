/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // 主色调
        primary: {
          DEFAULT: '#6366f1',
          hover: '#4f46e5',
        },
        secondary: '#8b5cf6',
        accent: '#06b6d4',
        // 背景色
        bg: {
          primary: '#0f172a',
          secondary: '#1e293b',
          tertiary: '#334155',
        },
        // 边框色
        border: {
          primary: '#334155',
          secondary: '#475569',
          focus: '#6366f1',
        }
      },
      backdropBlur: {
        sm: '4px',
      }
    },
  },
  plugins: [],
}
