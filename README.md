# The World in One Image — Friday, 4 December 2026

A one-page newspaper front for the make.fun bounty **news-image-20261204**: "Sum up 4 December's world news in one image".

Bounty: https://make.fun/bounty/news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/travallgar1122/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/travallgar1122/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

![poster](entry.png)

## The poster

A 1024 × 1024 front page dated **Friday, 4 December 2026**, with eight stories:

- **Lead:** the Russian strike on a Kyiv shopping mall on Thursday, following Wednesday's deadly wave of attacks.
- **Six cards:** Rubio's warning to NATO allies about Russia and peace talks, Maria Ressa's ICC testimony in the Duterte trial, India's RBI rate decision due today, Sara Duterte's scheduled impeachment testimony, the UAE leaving the Sudan Quad, and Anthropic joining the Nasdaq 100.
- **Closing strip:** the UN warning that the strongest El Niño on record is set to peak.

Each story carries a category and place label, a short headline and a one-paragraph summary. Events from earlier in the week are labelled with their actual day, and the RBI decision is shown as due today, with no outcome stated.

## How it works

- `render.py` runs at build time only. It needs Pillow and the Liberation fonts, draws the page, wraps text by measured pixel width, picks the largest card type that fits, and writes `entry.png`.
- `main.py` is the graded program and uses only the Python standard library. It copies the committed `entry.png` into `$MAKEFUN_OUTPUT_DIR` (default `/output`), creating the directory if needed, so every run writes byte-identical output.

## License

MIT, see [LICENSE](LICENSE).
