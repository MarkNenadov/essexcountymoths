# essexcountymoths
essexcountymoths.com

An old legacy site (soon to be updated?)

## Updating Data

* Species Reports pages: see [report_generator/README.md](report_generator/README.md)
* "How Essex Compares" leaderboard: see the DATA SOURCE comment in `index.html`

## Old Build

npx tailwindcss -i ./src/input.css -o ./src/output.css --watch

tailwind.config.js:

```
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{html,js}"],
  theme: {
    extend: {},
  },
  plugins: [],
}
```
