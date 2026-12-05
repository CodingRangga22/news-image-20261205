# The World in One Page: 26 dated stories, 6 regions

**The World in One Page: 26 dated stories, 6 regions** - one image that sums up Saturday 5 December 2026's world news, built for the make.fun bounty [news-image-20261205](https://make.fun/bounty/news-image-20261205).

![Competition badge](https://make.fun/badge/news-image-20261205.svg)
![Rank badge](https://make.fun/badge/news-image-20261205/CodingRangga22/news-image-20261205/rank.svg)
![Reward badge](https://make.fun/badge/news-image-20261205/CodingRangga22/news-image-20261205/reward.svg)

## What this is

A deterministic program that composes a single 1024x1024 front page
from a verified dataset of 26 news stories, all dated Saturday
5 December 2026 in the local time of where each story happened:

- 18 illustrated cards (a code-drawn scene, a headline, a named-source
  support line and a confidence badge per story),
- 8 further stories as a numbered index beside a world map panel
  that pins the 18 illustrated stories and counts them by region,
- a six-figure stat strip drawn from the same dataset.

Six stories from the original 32-story research list were dropped
during verification because their event or first disclosure fell on
4 December 2026 local time or could not be dated cleanly; they are
named in SOURCES.md. One story (Tehran's friendly-fire claim) is
framed strictly as a claim made on 5 December about a 4 December
event.

## How it runs

- `main.ts` (Bun) is the entrypoint: it verifies `entry.png` against
  the competition gate (at most 1 MiB, at most 1024x1024, valid PNG)
  and copies it to the output directory.
- `compose.py` (Python 3 + Pillow) rebuilds `entry.png` from
  `news.json`: it validates every story's evidence fields, dates
  and sources first (writing `validation.log`), then composes the
  page. Two runs produce byte-identical output.
- `draw-cards-20261205.py` draws the card illustrations.
- `SOURCES.md` lists every shipped story with its sources and the
  research grade behind it.

## Verification

- `validation.log`: 26 stories checked, CLEAR: 26, FLAGGED: 0, OUT: 0.
- `entry.png`: 1024x1024, 73,981 bytes, sha256
  63b849961b67f72347809bcaf65adea5516a9d9fe410895e0facca6d6535c750,
  byte-identical across two compose.py runs and two main.ts runs.
