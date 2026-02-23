/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#e74c3c',
        secondary: '#3498db',
      },
      spacing: {
        '128': '32rem',
      },
    },
  },
  plugins: [],
}
