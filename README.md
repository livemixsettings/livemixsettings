# Live Mix Settings: site code and workflow

[Live Mix Settings](https://livemixsettings.com) is a free reference of starting-point mix settings for live sound engineers, organized by console. The live consoles are **Behringer X32 / Midas M32**, **Behringer XR18 / X AIR**, and **Allen & Heath Avantis**. Each console card covers the HPF (low cut), gate, EQ, compression, and FX for one source (kick, snare, vocals, and so on), explains the reasoning behind each value, and shows where the controls are on that console. The site also has a microphone library, in-ear monitor guides, line-check checklists, an FAQ, and a glossary.

> **The content is not included.** The console setting cards, the microphone and in-ear monitor data, and the guide text (mic, wedge placement, worn-mic fitting, IEM, and line check) have been removed from this repository. In their place are a few clearly marked **EXAMPLE PLACEHOLDER** entries that show the data structure. The code, templates, and build setup are included as-is.

## Stack

- **Static site generator:** plain Python 3 with no dependencies (`build.py` plus the `*viz.py` helpers).
- **Illustrations:** inline SVG graphs drawn at build time for the EQ curve (`eqviz.py`), HPF (`hpfviz.py`), gate (`gateviz.py`), compressor (`compviz.py`), and FX sends (`fxviz.py`).
- **Markdown:** a small built-in Markdown renderer (`mdlite.py`) for the guide and content pages.
- **Front end:** static HTML, CSS (`static/style.css`), and a little vanilla JavaScript (`static/app.js`) for search, filters, and the card mode tabs.
- **Hosting:** Cloudflare Pages (the build writes `_headers` and `_redirects`).

## Layout

```
build.py            generator: reads data/, writes site/
eqviz.py compviz.py fxviz.py gateviz.py hpfviz.py   inline SVG illustrations
guides.py           wedge-placement and worn-mic fitting guide pages (text replaced with placeholders)
mdlite.py           Markdown renderer
data/
  mixers.json       console list (active / coming soon) and per-console "where the control lives" notes
  sources/<source>.json          generic settings for one source
  cards/<mixer>--<source>.json   one file per console card; can override any source field, plus skill level,
                                 "Going further" tips, and optional modes
  citations.json    sources referenced by cards
  pages/*.md        FAQ, glossary, IEM guide, line-check checklists (Markdown)
  mics.json         microphone library
  iem-gear.json     IEM gear list
  gear-links.json, reverb-links.json, zzounds-items.json   gear link tables for the affiliate link renderer
  guides/*.svg      diagram assets for the guide pages
static/             CSS, JS, logo, favicons, share image
```

## Build

```
python3 build.py                      # regenerates ./site
python3 -m http.server 8000 -d site   # preview at http://localhost:8000
```

To deploy, upload `./site` to Cloudflare Pages.

## Content pipeline and workflow

The site is built and run with AI agents built with **Grok Bot**, working under the owner's direction:

1. **Draft.** The agents research and draft card and guide content (from common practice and the console makers' manuals) into the JSON and Markdown files in `data/`.
2. **Review.** The owner reviews each card and checks it against real gigs before it is marked reviewed.
3. **Build.** `build.py` turns the data into static pages: card pages, console hubs, guide pages, the sitemap, robots.txt, SEO tags, and JSON-LD.
4. **Deploy.** The generated `site/` folder is deployed to Cloudflare Pages.
5. **Social.** The agents plan and schedule posts for the [@livemixsettings Instagram](https://www.instagram.com/livemixsettings/) that point back to specific cards.
6. **Affiliate links.** Gear links are managed centrally in the `data/*links*.json` tables and rendered with a paid-link label. The affiliate IDs (Awin, zZounds) and the form endpoints (Formspree, Kit) have been removed from this repository. Fill in your own in `build.py` to turn them on.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Rock The Boat Studio. Console and product names are trademarks of their respective owners.
