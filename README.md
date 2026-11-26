# The World in Numbers — 25 November 2026

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b100-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b100-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

One page, 1024×1024, summing up Wednesday 25 November 2026 in numbers:
**50 stories across 10 regions** — 3 heroes, 10 cards, 37 more in ALSO.

## The angle: NUMBERS

A six-number strip leads the page — Kospi −6.16%, a 20% tariff on China,
76 hostages freed in Cartagena, 31 killed in the Cairo tanker fire,
9,500 lbs of explosive blown up in Iowa, $740M of Australian aid to the
Solomon Islands — and every hero and card carries its own big-number badge.

## The three heroes

1. **Trump hits 14 partners with new tariffs** — China 20%, EU 15%,
   Vietnam 20%. The biggest US trade salvo since February.
2. **Kospi crashes 6.16%** — Samsung −9.87%, SK Hynix −11.05% as AI
   spending fears spread through Asian markets.
3. **First foreign astronaut boards Tiangong** — Pakistan's Muhammad
   Zeeshan Ali, 40, docks with Shenzhou-24 after a 3.5-hour flight.

Each hero carries a one-line WHY IT MATTERS. The Bogor gold mine flood
(9 dead, 17 trapped) is one of the ten cards.

## How to read it

- **DATE CHECK** — the date is verified twice: the masthead date and a
  left-out list of lookalike stories from other days (PIF Tower 24 Nov,
  Huawei verdict 24 Nov, Huang reinstated 23 Nov).
- **HOW SURE** — every story is marked C (confirmed), R (reported) or
  CL (claim, one source only).
- **World map** — 13 numbered places that made the news.
- **Timeline** — six milestones, all in UTC.
- **Region bar** — the 50 stories split across 10 regions.

## Verified

- `python3 gen.py` renders `entry.png` (1024×1024, under 1 MiB) with
  0 headlines or decks overflowing their boxes (checked programmatically).
- `main.py` was simulated grader-style: fresh venv without Pillow, a
  different working directory, an empty output dir, and a read-only
  copy of the repo — exit 0, output hash identical to `entry.png`.
  (See the build report in the submission notes.)

## How it is built

- `gen.py` (Pillow, build time only) renders `entry.png` from the data
  in this repo. Run `python3 gen.py`.
- `main.py` (Python standard library only) copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`. The grader runs `main.py` in a
  stdlib-only environment.
- Sources: Reuters, AP, BBC, CNN, Xinhua, Korea Exchange, pm.gov.au.
  All events are from 25 November 2026 unless marked otherwise.
