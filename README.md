[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/leonsis6/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/leonsis6/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# Sunday 29 November 2026: 40 stories, 10 regions, 17 fields — Spain turns right, Israel unity talks collapse, two tankers hit mines in Hormuz

Entry for the make.fun **news-image-20261129** competition ($100, top 50 paid
places; deadline 2026-12-01T00:00:00Z).

## What it is

A code-rendered 1024×1024 newspaper front page summing up Sunday
29 November 2026's world news in one picture — 40 verified stories in the
winner's template: a UTC timeline, a numbers strip, 3 illustrated leads
(Spain turns right, Israel unity talks collapse, two tankers hit mines in
Hormuz), 12 more illustrated stories, a world map with numbered pins 1–15,
numbered briefs 16–40, a DATE CHECK of what was deliberately left out, and a
source footer.

Every number, claim and headline comes from live wire reporting (Reuters, AP,
AFP, BBC, Xinhua, FIA, ChessBase, CEC, WHO, JMIC). Claims from a single side
are labelled CLAIM or REPORTED and attributed, never stated as confirmed fact.
Every drawing is original, drawn in code with Python + PIL — no AI image
generation, no copied images.

## Layout

Built for phone readability first: masthead 76pt, lead 1 (Spain) wider with
a taller, more detailed parliament scene, leads 2–3 narrower, card rows in
varying heights (100/94/94), the timeline on a tinted band, THE DAY IN
NUMBERS as a tall navy panel, WHERE IT HAPPENS as a navy map panel, and a
full-width red DATE CHECK box at the bottom. Each section has its own colour
treatment so a reader can tell sections apart at a glance.

## How it is built

`python3 render.py` renders `entry.png` (1024×1024) deterministically from
the verified research — no network, no randomness, no timestamps. `main.ts`
validates the PNG (signature, IHDR 1024×1024, CRC on every chunk, IEND) and
copies it to the output directory.

## Files

- `render.py` — the renderer (Python + PIL only)
- `entry.png` — the newspaper front page (1024×1024)
- `newspaper-text.txt` — all text content of the paper
- `main.ts` — PNG validator / output copier
- `prompt.txt` — the build prompt
