# The Friday Globe — news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/raz-indri/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/raz-indri/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper that sums up the world news of **Friday 4 December 2026**:
the mines in the Strait of Hormuz and the US blockade turning back 163 ships,
Kyiv's day of mourning, Kim ending his state visit to China, India's women's
reservation bills, Nvidia's chief grilled on China chip curbs, and more —
drawn entirely in code.

## How it works

`main.py` (Python 3.13, standard library only, no network) draws the whole
front page — masthead, headlines, decks and pictograms — with a hand-written
5x7 bitmap font and a hand-written PNG encoder, and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

Run it:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The output is deterministic: two runs produce byte-identical PNGs
(1024x1024, well under the 1 MiB limit).
