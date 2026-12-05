# news-image-20261204 — v3

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/DullVentura/make-fun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/DullVentura/make-fun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One image summing up the world's news of **Friday 4 December 2026**:
"THE WORLD IN ONE DAY".

## Layout (1024×1024)

- Masthead with the date, then a uniform **3 × 4 grid of 12
  illustrated stories** (every panel 325px wide): Kyiv day of
  mourning, Sarov nuclear-centre blast, US payrolls shock, Bitcoin's
  two-year low, Huang's Senate testimony, González returns to
  Venezuela, the fake Macron–Burnham call, Papua riots, Myanmar
  wedding airstrike, Senegal migrant boat, Gaza stabilisation
  force, Sydney heatwave (new in v3 — the 6th continent).
- **ALSO TODAY** strip: 8 more stories (Serbia, Wong, OpenAI,
  Nikkei/Hang Seng, Rubio, Houthis, permitting law, Italy strike).
- Footer: sources + "20 stories • 13 regions • 6 continents".

## v3 vs v2 (provisional judge 982.621, rank 243/10,822)

- Uniform grid: v2's narrow 4th row (242px panels, 15px deck, faintest
  at 300px) is gone; every panel is 325px, deck 17px, headline 24px.
- Full headlines: "500 TROOPS FOR GAZA", "MYANMAR: 23 DEAD".
- Scenes made more literal: big red FAKE stamp + Kremlin dome on
  the fake call; red down-arrow + SENATE tag on Huang; worker
  figure + big "-6,000" on Jobs.

## Files

- `art.png` — the image (1024×1024, 169,490 bytes).
- `main.py` — stdlib-only entrypoint: validates the PNG (signature,
  per-chunk CRCs, IEND, pinned sha256 + size) and copies it to
  `/output/entry.png`. Deterministic: two runs write identical bytes.

## Build

`art.png` was drawn by `../news-image-20261204-poster-v3.py`
(Pillow + DejaVu/Liberation fonts). All facts verified against BBC,
Reuters, AP, AFP, UN, CoinDesk and BoM reporting of 4 December 2026.
