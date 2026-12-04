# make-fun-news-image-20261204 — v2

[![Bounty](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/DullVentura/make-fun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/DullVentura/make-fun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

## What this is

One 1024×1024 image summing up world news on Friday, 4 December 2026:
12 illustrated stories from 12 regions, plus an ALSO TODAY strip with
6 more items — all in a single front page that can be read at a glance,
including at ~300px wide.

The lead stories are Kyiv's day of mourning (14 dead, 88 hurt in two
days of Russian strikes) and the blast at Russia's Sarov nuclear-weapons
research centre (five killed, no radiation threat). New stories from
the afternoon of 4 December: US payrolls fell 6,000 in November (far
below the +90,000 forecast), Bitcoin at a two-year low near $50,000,
and Nvidia's slide after CEO Jensen Huang told the Senate some chips
were smuggled to China. The rest: González's return to Venezuela, the
fake Macron–Burnham call, Papua riots (62 dead), a Myanmar wedding
airstrike (23 dead), 200+ migrants lost off Senegal, 500 troops for
Gaza, and Trump signing the permitting overhaul.

## How to run

```sh
python3 main.py
```

The program reads `art.png` in the same folder, validates it as a
1024×1024 truecolour PNG (signature, size, dimensions, bit depth,
colour type, CRC of every chunk, closing IEND chunk), checks its
SHA-256 and byte size against the pinned values inside `main.py`, then
copies the bytes unchanged to `$MAKEFUN_OUTPUT_DIR/entry.png`
(`/output` when the variable is unset). After copying, it reads the
copy back and confirms the SHA-256 still matches. Any failed check
prints an ERROR and exits 1.

## Notes

- Python 3.13, standard library only — no outside dependencies.
- No network: every check runs locally against the file.
- Deterministic: the bytes written are always identical to `art.png`.
- v2 replaces v1's unreadable 12px micro-index of 30 stories with a
  6-item ALSO TODAY strip at 16px, and uses the freed space for
  bigger story panels (headlines ≥22px, decks ≥15px).
