<div align="center">

# Live Mix Settings

**Starting-point mix settings for the console in front of you: a live sound reference built and run with Grok Bot agents.**

[![build](https://github.com/livemixsettings/livemixsettings/actions/workflows/build.yml/badge.svg)](https://github.com/livemixsettings/livemixsettings/actions/workflows/build.yml)
![Built with Grok](https://img.shields.io/badge/Built%20with-Grok-000000)
[![Website](https://img.shields.io/badge/website-livemixsettings.com-1f6feb)](https://livemixsettings.com)

[![Live Mix Settings homepage](docs/screenshot.png)](https://livemixsettings.com)

</div>

[Live Mix Settings](https://livemixsettings.com) is a free reference of starting-point mix settings for live sound engineers, organized by console. The live consoles are **Behringer X32 / Midas M32**, **Behringer XR18 / X AIR**, and **Allen & Heath Avantis**. Each console card covers the HPF (low cut), gate, EQ, compression, and FX for one source (kick, snare, vocals, and so on), explains the reasoning behind each value, and shows where the controls are on that console. The site also has a microphone library, in-ear monitor guides, line-check checklists, an FAQ, and a glossary.

## About this project

Live Mix Settings is built and run by a solo creator under **Rock The Boat Studio**, entirely with AI agents built with **Grok Bot**. The agents draft and update the console cards, review them, build and deploy the static site, and plan the Instagram posts, all under the creator's direction.

The live site has **45 console cards** across X32/M32, XR18 and Avantis. Google Search Console recorded its first impressions on **Nov 3, 2026**, followed by **94 clicks and 3,294 impressions in the 28 days to Dec 4, 2026**.

## The bot team

The site isn't run by one do-everything chatbot. It's a small team of Grok bots, each with one job, that hand work to each other:

| Bot | Job |
| --- | --- |
| **CEO bot** | Runs the business side: sets priorities, plans what gets built next, and handles regular site changes. |
| **Live Sound Engineer bot** | Handles every technical change: drafts and updates console cards and guides, and works on the generator code. |
| **Technical reviewer bot** | Checks mix values against the console makers' manuals before a card is marked reviewed. |
| **SEO bot** | Turns Search Console data into keyword ideas, page titles, meta descriptions, and briefs for new cards. |
| **Social bot** | Plans and schedules Instagram posts through Buffer that point back to specific cards. |

The creator directs the team and approves anything that goes public. Splitting the work this way keeps each bot focused, makes its output easy to check, and lets one bot's result become the next bot's input.

## Agent workflow

```mermaid
flowchart LR
    M[Manufacturer manuals] --> E[Engineering bot<br/>drafts and updates console cards]
    E --> R[Technical reviewer bot<br/>checks the mix values]
    R --> B[build.py<br/>generates the static site]
    B --> C[Cloudflare Pages<br/>livemixsettings.com]
    C --> S[Social bot<br/>schedules Instagram posts via Buffer]
    C --> G[Google Search Console<br/>search performance]
    G --> O[SEO bot<br/>keywords, titles, briefs]
    O -- what to write next --> E
    X[CEO bot<br/>plans the work] -.-> E
    X -.-> O
    X -.-> S
```

1. **Draft.** An engineering bot drafts and updates card and guide content from common practice and the console makers' manuals, into the JSON and Markdown files in `data/`.
2. **Review.** A technical reviewer bot checks the mix values before a card is marked reviewed.
3. **Build.** `build.py` turns the data into static pages: card pages, console hubs, guide pages, the sitemap, robots.txt, SEO tags, and JSON-LD.
4. **Deploy.** The generated `site/` folder is deployed to Cloudflare Pages.
5. **Social.** A social bot plans and schedules posts for the [@livemixsettings Instagram](https://www.instagram.com/livemixsettings/) through Buffer. The posts point back to specific cards.
6. **SEO.** An SEO bot reads Search Console data (which searches and pages get impressions and clicks), finds keyword gaps, tunes titles and descriptions, and writes briefs for the next cards to create.
7. **Affiliate links.** Gear links are managed centrally in the `data/*links*.json` tables and rendered with a paid-link label. The affiliate IDs (Awin, zZounds) and the form endpoints (Formspree, Kit) have been removed from this repository. Fill in your own in `build.py` to turn them on.

## What's in this repo

**Stack**

- **Static site generator:** plain Python 3 with no dependencies (`build.py` plus the `*viz.py` helpers).
- **Illustrations:** inline SVG graphs drawn at build time for the EQ curve (`eqviz.py`), HPF (`hpfviz.py`), gate (`gateviz.py`), compressor (`compviz.py`), and FX sends (`fxviz.py`).
- **Markdown:** a small built-in Markdown renderer (`mdlite.py`) for the guide and content pages.
- **Front end:** static HTML, CSS (`static/style.css`), and a little vanilla JavaScript (`static/app.js`) for search, filters, and the card mode tabs.
- **Hosting:** Cloudflare Pages (the build writes `_headers` and `_redirects`).
- **CI:** a GitHub Actions workflow (`.github/workflows/build.yml`) rebuilds the site on every push and pull request.

**Layout**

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
docs/               screenshot used in this README
```

## Run it locally

```
python3 build.py                      # regenerates ./site
python3 -m http.server 8000 -d site   # preview at http://localhost:8000
```

No packages to install; the generator uses only the Python 3 standard library. To deploy, upload `./site` to Cloudflare Pages.

## Content not included

> The console setting cards, the microphone and in-ear monitor data, and the guide text (mic, wedge placement, worn-mic fitting, IEM, and line check) have been removed from this repository. In their place are a few clearly marked **EXAMPLE PLACEHOLDER** entries that show the data structure. The code, templates, and build setup are included as-is.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Rock The Boat Studio. Console and product names are trademarks of their respective owners.
