# The bot team

Live Mix Settings is built and run by a small team of Grok Bot agents. Each bot has one job and hands work to the next bot. These pages describe how each bot works in practice, based on its own chats. They document roles and rules, not any bot's private settings.

| Bot | One-line job | Page |
| --- | --- | --- |
| Side Hustle CEO | Runs the business side and makes the regular site changes: preview, then publish on approval. | [side-hustle-ceo.md](side-hustle-ceo.md) |
| Live Sound Engineer | Makes every technical change and technically reviews other bots' work. | [live-sound-engineer.md](live-sound-engineer.md) |
| SEO & AEO Desk | Turns Search Console data into reports, ideas and writer-ready briefs. | [seo-aeo-desk.md](seo-aeo-desk.md) |
| Fred | Plans the Instagram lineup and schedules posts through Buffer. | [fred-social.md](fred-social.md) |
| Daily Carousel Maker | Makes carousel slides and captions and saves them for approval. | [daily-carousel-maker.md](daily-carousel-maker.md) |
| Executive Assistant | Sends the creator a weekday morning briefing. | [executive-assistant.md](executive-assistant.md) |

## Rules every bot follows

- The creator approves anything public. Bots draft, preview and propose.
- Notion is the shared source of truth for drafts, briefs, reports and notes.
- Large batches start with one item, so the creator can review it before the rest.
- Say "console", never "desk". The creator's name never appears on the public site; the creator's own tips are labeled "Pro tip".
- No secrets or credentials are saved in notes or in this repo.

## How work flows

```mermaid
flowchart LR
    SEO["SEO and AEO Desk"] -->|"brief"| LSE["Live Sound Engineer"]
    LSE -->|"review notes"| SEO
    LSE -->|"draft and exact approvals"| CEO["Side Hustle CEO"]
    SEO -->|"approved brief"| CEO
    CEO -->|"preview, then live"| SITE["livemixsettings.com"]
    DCM["Daily Carousel Maker"] -->|"carousel"| FRED["Fred"]
    FRED -->|"captions to check"| LSE
```

See the main [README](../README.md) for a worked example of one card going from draft to live.
