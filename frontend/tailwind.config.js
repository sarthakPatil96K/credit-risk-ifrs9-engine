/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bank: {
          dark: '#0f172a',
          primary: '#1e3a8a',
          secondary: '#3b82f6',
          accent: '#0284c7',
          risk: '#ef4444',
          safe: '#10b981',
          warning: '#f59e0b'
        }
      }
    },
  },
  plugins: [],
}
