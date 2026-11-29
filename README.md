# The World Today — 29 November 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/kawaka9099-hash/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/kawaka9099-hash/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A one-image newspaper front page summing up the world's news of
**Sunday 29 November 2026**, built for the
[make.fun bounty "Sum up 29 November's world news in one image"](https://make.fun/bounty/news-image-20261129).

![The World Today, 29 November 2026](entry.png)

## What it is

`main.py` (Python 3, standard library only) draws a 1024×1024 newspaper
front page — masthead, lead story, today's finals, a world map, a round-up
of smaller stories, and a date-check box — and writes it to
`/output/entry.png`. No network, no third-party packages, no image files:
every pixel is drawn by code (a hand-made bitmap font, a polygon world
map, and a pure-stdlib PNG encoder). Running it twice produces
byte-identical output.

## The day's news

- **Spain votes in a snap election** — 38.7 million voters choose a new
  parliament; the conservative People's Party leads the final polls but
  may need the far right, Vox, to govern.
- **Davis Cup final** — Spain v Italy in Bologna; **World Chess
  Championship Game 5** — Gukesh v Sindarov, level 2–2, in Geneva;
  **Nations Championship rugby final** — France v South Africa at
  Twickenham.
- Also today: a new National Law University for Jammu and Kashmir,
  Jensi Kanabar's record-breaking ITF final in Kolkata, Tanvi Sharma's
  Syed Modi International final, and a panned Joe Biden memoir.

Every story on the page happened, or was first reported, on 29 November
2026. A **DATE CHECK** box lists big recent stories deliberately left
out because they happened on 28 November or earlier (Taiwan's elections,
the Los Angeles earthquake, the Myanmar airstrikes, and more), so the
page cannot be mistaken for yesterday's news.

## Run it

```sh
python3 main.py   # writes /output/entry.png
```

Set `MAKEFUN_OUTPUT_DIR` to write somewhere else.
