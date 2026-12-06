# Sunday 6 December 2026 in one image — 36 stories, 12 regions

![make.fun badge](https://make.fun/badge/news-image-20261206.svg)
![make.fun badge](https://make.fun/badge/news-image-20261206/GeMseN-Test/news-image-20261206.svg)
![make.fun badge](https://make.fun/badge/news-image-20261206/GeMseN-Test/news-image-20261206/rank.svg)
![make.fun badge](https://make.fun/badge/news-image-20261206/GeMseN-Test/news-image-20261206/reward.svg)

Entry for the make.fun bounty [news-image-20261206](https://make.fun/bounty/news-image-20261206): "Sum up 6 December's world news in one image".

## What it is

A deterministic program (`draw.py`, Pillow + bundled DejaVu fonts) renders one
1024×1024 newspaper-style image from `stories.json` — 36 stories dated or
reported on Sunday 6 December 2026 — and `main.ts` copies it to
`/output/entry.png`.

The image: masthead "6 DEC 2026: 36 FLASHPOINTS", 3 leads (Hormuz tankers
ablaze, Reko Diq mine attack, first US firing squad in 65 years), a drawn
night scene of five burning tankers in the Strait of Hormuz with the seized
US drone boat, a "WAR × CRASH" big-number panel (Bitcoin −26% in a week),
12 small panels with status badges, a world map with 20 numbered flashpoints,
a 24h UTC timeline, a DATE CHECK box (6 older stories discarded), and a
markets strip. File: 308,409 bytes (inside the 200–400 KB champion zone).

## Run it

```sh
python3 draw.py   # writes entry.png (deterministic: identical bytes every run)
```

## License

MIT — see [LICENSE](LICENSE).
