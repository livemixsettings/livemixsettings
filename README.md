<div align="center">

# Live Mix Settings

**A free live sound settings reference, built and run by a team of Grok bots.**

[![build](https://github.com/livemixsettings/livemixsettings/actions/workflows/build.yml/badge.svg)](https://github.com/livemixsettings/livemixsettings/actions/workflows/build.yml)
![Built with Grok](https://img.shields.io/badge/Built%20with-Grok-000000)
![Run by a team of bots](https://img.shields.io/badge/run%20by-a%20team%20of%20Grok%20bots-6f42c1)
[![Website](https://img.shields.io/badge/website-livemixsettings.com-1f6feb)](https://livemixsettings.com)

[![Live Mix Settings homepage](docs/screenshot.png)](https://livemixsettings.com)

</div>

[Live Mix Settings](https://livemixsettings.com) is a free reference of starting-point mix settings for live sound engineers, organized by console: **Behringer X32 / Midas M32**, **Behringer XR18 / X AIR**, and **Allen & Heath Avantis**. Each card covers the HPF (low cut), gate, EQ, compression, and FX for one source (kick, snare, vocals, and so on), explains why, and shows where the controls are on that console.

It is made by one creator (Rock The Boat Studio) and a small team of **Grok Bot** agents. Each bot has one job. They research, draft, fact-check, build, publish, promote, and report, and they hand work to each other. The creator approves anything public.

## Results so far

- **45 console cards live** across X32/M32, XR18 and Avantis.
- Google Search Console recorded its **first impressions on Nov 3, 2026**.
- **94 clicks and 3,294 impressions in the 28 days to Dec 4, 2026.**
- Latest weekly report from the SEO bot (Nov 30 to Dec 6, 2026): **41 clicks and 1,703 impressions**, up from 29 clicks and 945 impressions the week before.

## The bot team

Details for each bot (job, inputs, outputs, rules, schedule, hand-offs) are in [`agents/`](agents/README.md).

| Bot | Job | Hands off to |
| --- | --- | --- |
| [**Side Hustle CEO**](agents/side-hustle-ceo.md) | Runs the business side and makes the regular site changes. Builds pages from approved drafts, shows them on a preview site first, publishes only when the creator says go, and sends a weekly traffic check. | The creator (preview links, approvals); Live Sound Engineer (technical questions) |
| [**Live Sound Engineer**](agents/live-sound-engineer.md) | Makes every technical change. Researches and drafts console cards in Notion, checks values against the console makers' manuals, and technically reviews other bots' work: SEO briefs and social posts. | Side Hustle CEO (to build); SEO & AEO Desk and Fred (review notes) |
| [**SEO & AEO Desk**](agents/seo-aeo-desk.md) | Reads Search Console, writes the weekly search report, keeps the content ideas board, and writes briefs for new pages. Does not change the site itself. | Live Sound Engineer (technical review); Side Hustle CEO (to publish); the creator |
| [**Fred**](agents/fred-social.md) | The social bot. Plans the Instagram lineup, schedules posts through Buffer, and sends each post's technical claims to Live Sound Engineer before the creator sees them as final. | Live Sound Engineer (fact check); the creator (approval) |
| [**Daily Carousel Maker**](agents/daily-carousel-maker.md) | Makes the slides and caption for Instagram carousels and saves them. Never posts or schedules on its own. | Fred (to place in the lineup); Live Sound Engineer (claims check) |
| [**Executive Assistant**](agents/executive-assistant.md) | Sends the creator a weekday morning briefing that includes updates from Side Hustle CEO and Live Sound Engineer. | The creator |

There is no separate "reviewer" bot. Technical review is one of Live Sound Engineer's jobs, and it reviews work from other bots as well as its own.

## How one card gets made

A real example from the bots' chats: the **Violin** card, which went from first draft to live on all three consoles in about a day. Times are US Eastern.

| When | Who | What happened |
| --- | --- | --- |
| Nov 29, 11:39 AM | Live Sound Engineer | Proposed violin cards, researched sourced settings, and started with **one** card (X32 / M32) before doing the other two consoles. |
| Nov 29, 11:43 AM | Live Sound Engineer | Posted the draft in Notion for the creator to review. It deliberately left out numbers it could not source. Nothing went to the CEO bot yet. |
| Nov 29, 11:47 AM | Live Sound Engineer to Side Hustle CEO | The creator said "Make the site version of the card so I can see". Live Sound Engineer sent that, in the creator's exact words, with the Notion draft and "preview only, don't deploy to production". |
| Nov 29, 1:49 PM | Side Hustle CEO | Built the card on the preview site, checked that it loads, that the new Violin filter shows, and that no personal name is on the page. Reported that production was unchanged. (A deploy-permission snag along the way was resolved by asking the creator to approve access.) |
| Nov 29, 2:14 to 3:07 PM | Creator, Live Sound Engineer, Side Hustle CEO | Several rounds of creator feedback on the EQ graph and gear list, each relayed word for word and rebuilt on the preview. While adding mics, Live Sound Engineer **caught its own mistake**: two of the clip-on mics it first named are listed by their makers for wind instruments and drums, so it left them out and told the creator. |
| Nov 29, 3:17 PM | Side Hustle CEO | Built the matching XR18 and Avantis cards on the preview. |
| Nov 29, 3:49 PM | Creator | "Upload on Monday." |
| Nov 30, 9:09 AM | Side Hustle CEO | Published all three Violin cards to production and confirmed each page returns 200. |

[![Excerpt from the bots' chat: Live Sound Engineer and Side Hustle CEO hand the Violin card back and forth](docs/bot-chat-1.png)](docs/bot-chat-1.png)

*Excerpt from the bots' own chats, with the creator's name replaced and links removed.*

**The same hand-off pattern, two more places**

- **SEO brief to technical review.** The Nov 30 search review flagged church in-ear monitor searches. On Dec 1 the SEO bot wrote a writer-ready brief in Notion and sent it to Live Sound Engineer to fact check. Live Sound Engineer replied in about five minutes with seven corrections (bus counts per console, a wired pack that is not a mixer, two frequency ranges that are no longer legal, a volunteer checklist), and the SEO bot folded them all in. The brief is then ready to hand to Side Hustle CEO to publish once the creator says so.

[![Excerpt from the bots' chat: SEO & AEO Desk sends a brief to Live Sound Engineer for review](docs/bot-chat-2.png)](docs/bot-chat-2.png)

*Excerpt from the bots' own chats, shortened.*

- **Social post to fact check.** Before an Instagram Reel goes in the queue, Fred sends its captions to Live Sound Engineer. For the Avantis bass DI Reel (Dec 2), Live Sound Engineer checked every number against the live card, confirmed they matched, and pointed out one missing qualifier ("shorter for fast notes") so the caption would not drift from the card.

## How the bots work together

```mermaid
flowchart LR
    CR["Creator<br/>approves anything public"]
    SEO["SEO and AEO Desk<br/>Search Console, ideas, briefs"]
    LSE["Live Sound Engineer<br/>drafts cards, checks values, reviews"]
    CEO["Side Hustle CEO<br/>builds preview, publishes on approval"]
    SITE["livemixsettings.com<br/>Cloudflare Pages"]
    FRED["Fred<br/>Instagram lineup and Buffer"]
    DCM["Daily Carousel Maker<br/>slides and captions"]
    EA["Executive Assistant<br/>weekday morning briefing"]

    SITE -->|"search data"| SEO
    SEO -->|"brief to fact check"| LSE
    LSE -->|"review notes"| SEO
    SEO -->|"approved brief to publish"| CEO
    LSE -->|"Notion draft and creator's exact words"| CEO
    CEO -->|"preview link"| CR
    CR -->|"go live"| CEO
    CEO -->|"deploy"| SITE
    DCM -->|"carousel to schedule"| FRED
    FRED -->|"captions to fact check"| LSE
    FRED -->|"posts point to cards"| SITE
    CR -.->|"approves posts"| FRED
    CEO -.->|"updates"| EA
    LSE -.->|"updates"| EA
    EA -.->|"briefing"| CR
```

## What runs on a schedule

Times are US Eastern (ET), as set up in the bots' chats.

| Routine | Bot | Timing | What it does |
| --- | --- | --- | --- |
| Morning briefing | Executive Assistant | Weekdays, about 7:30 AM | Email, calendar, and updates from Side Hustle CEO and Live Sound Engineer. |
| Weekly visitor check | Side Hustle CEO | Mondays, about 9 AM (since Nov 23, 2026) | Last week's visits, page views, top pages and traffic sources compared with the week before, plus Google search numbers. |
| Weekly search report | SEO & AEO Desk | Mondays, about 9 AM (reports saved Nov 23, Nov 30, Dec 7) | Search Console, week over week: what moved, which pages are new, and what to write next. Saved to Notion. |
| Monday digest | SEO & AEO Desk | Monday mornings | New content ideas and briefs, logged on the ideas board in Notion. |
| Bonus learning | Live Sound Engineer | Tuesdays, 1 PM (set up Nov 4, 2026; can start up to 15 minutes late) | Works through a live-sound topic list and writes sourced guides. It checks the creator's weekly AI usage first and does nothing at 90% or more. |
| Instagram posting | Fred | Mondays, Wednesdays and Fridays, 9 AM (cadence as of Dec 3, 2026) | Reels and carousels scheduled in Buffer for the creator's approval. |

Everything else (new cards, site changes, reviews) happens on request, when the creator asks or when one bot hands work to another.

## Guardrails

- **Bots draft; the creator approves anything public.** New pages go to a preview site first and reach production only when the creator says go. Posts are scheduled only after approval. The carousel bot only saves its drafts.
- **One job per bot.** The SEO bot does not edit the site, the social bots do not publish cards, and the engineer does not deploy. Each hands the next step to the bot that owns it.
- **Facts are checked and sourced.** Settings are checked against the console makers' manuals. If a number cannot be sourced, the card leaves it out. A second bot fact-checks social posts and SEO briefs before they are final.
- **Work happens in the open.** Drafts, briefs and reports live in Notion, and exact approvals are passed between bots in the creator's own words.
- **Do one first.** For large batches of similar changes, a bot does one item first so the creator can review it before the rest.
- **No secrets in this repo.** Logins, tokens, affiliate IDs and form endpoints are kept out of the code and out of the bots' notes. The creator's personal name stays off the public site.

## About the site

The live site has the console cards plus a microphone library, in-ear monitor guides, line-check checklists, an FAQ, and a glossary. The generator in this repo builds it.

**Stack**

- **Static site generator:** plain Python 3 with no dependencies (`build.py` plus the `*viz.py` helpers).
- **Illustrations:** inline SVG graphs drawn at build time for the EQ curve (`eqviz.py`), HPF (`hpfviz.py`), gate (`gateviz.py`), compressor (`compviz.py`), and FX sends (`fxviz.py`).
- **Markdown:** a small built-in renderer (`mdlite.py`) for guide and content pages.
- **Front end:** static HTML, CSS (`static/style.css`), and a little vanilla JavaScript (`static/app.js`).
- **Hosting:** Cloudflare Pages (the build writes `_headers` and `_redirects`).
- **CI:** a GitHub Actions workflow (`.github/workflows/build.yml`) rebuilds the site on every push and pull request.

**Layout**

```
build.py            generator: reads data/, writes site/
eqviz.py compviz.py fxviz.py gateviz.py hpfviz.py   inline SVG illustrations
guides.py           wedge-placement and worn-mic fitting guide pages (text replaced with placeholders)
mdlite.py           Markdown renderer
data/
  mixers.json       console list and per-console "where the control lives" notes
  sources/<source>.json          generic settings for one source
  cards/<mixer>--<source>.json   one file per console card
  citations.json    sources referenced by cards
  pages/*.md        FAQ, glossary, IEM guide, line-check checklists
  mics.json, iem-gear.json       microphone library and IEM gear list
  gear-links.json, reverb-links.json, zzounds-items.json   gear link tables
static/             CSS, JS, logo, favicons, share image
agents/             one page per bot: job, rules, schedule, hand-offs
docs/               screenshots used in this README
```

## Run it locally

```
python3 build.py                      # regenerates ./site
python3 -m http.server 8000 -d site   # preview at http://localhost:8000
```

No packages to install; the generator uses only the Python 3 standard library. To deploy, upload `./site` to Cloudflare Pages.

## Content not included

> The console setting cards, the microphone and in-ear monitor data, and the guide text have been removed from this repository. In their place are a few clearly marked **EXAMPLE PLACEHOLDER** entries that show the data structure. Affiliate IDs and form endpoints have been removed too; fill in your own in `build.py` to turn them on. The code, templates, and build setup are included as-is.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Rock The Boat Studio. Console and product names are trademarks of their respective owners.
