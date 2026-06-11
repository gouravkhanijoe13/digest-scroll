# doomscroll-learn — frontend

A React + Vite + Tailwind viewer for the swipeable slide decks the backend
produces. See the [top-level README](../README.md) for the project overview.

## Develop

```bash
npm install
npm run dev      # http://localhost:5173
```

With no backend running it renders a bundled sample deck. Start the backend
(`uvicorn doomscroll.api.main:app --reload` in `../backend`) and the upload panel
will POST PDFs to it — `/api` is proxied to `localhost:8000` in dev.

## Build

```bash
npm run build    # outputs to dist/
npm run preview  # serve the production build
```

## Layout

```
src/
├── App.jsx                      # upload screen <-> story screen
├── components/
│   ├── UploadPanel.jsx          # PDF upload + sample-deck fallback
│   ├── SwipeableCarousel.jsx    # swipe / keyboard navigation
│   └── SlideCard.jsx            # one full-bleed slide
├── slideTheme.js                # per-slide-type colors + verdict badges
└── sampleDeck.js                # bundled demo deck (matches backend Deck shape)
```
