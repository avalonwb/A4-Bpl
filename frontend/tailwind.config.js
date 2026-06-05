/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          deep: '#25364d',
          mint: '#55d6c2',
        },
      },
    },
  },
  plugins: [],
};