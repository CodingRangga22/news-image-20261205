# The World in One Page: 38 dated stories, 8 regions

A one-page world front page for **Saturday 5 December 2026**: 38 dated
stories from 8 regions, rendered as a single 1024x1024 PNG by code -
every illustration is drawn procedurally by the scripts in this repo,
and every story carries dated evidence fields in `news.json`.

Layout (revision, format 3-5-5): 1 hero story, 13 illustrated cards in
rows of 3, 5 and 5 (the row of 3 gets the larger cards), a 4-figure
stats strip, and a 24-item index whose labels always print in full -
the composer fails loudly rather than ellipsising a label. Final tier
split: 1 main + 13 cards + 24 index = 38 stories.

Bounty: https://make.fun/bounty/news-image-20261205

![Competition badge](https://make.fun/badge/news-image-20261205.svg)
![Rank badge](https://make.fun/badge/news-image-20261205/CodingRangga22/news-image-20261205/rank.svg)
![Reward badge](https://make.fun/badge/news-image-20261205/CodingRangga22/news-image-20261205/reward.svg)

## Build (deterministic)

```sh
python3 draw-cards-20261205.py   # draws assets/scene-*.png
python3 compose.py               # validates news.json, renders entry.png + validation.log
```

Running the pipeline twice produces a byte-identical `entry.png`;
deleting `assets/` and `entry.png` and rebuilding from scratch
reproduces the same SHA-256.

## Files

- `news.json` - the 38 stories with per-story evidence fields
  (`source_dates`, `first_reported`, `event_location`, `event_timezone`).
- `draw-cards-20261205.py` - procedural scene illustrations (no external assets).
- `compose.py` - validator (chips, dates, IANA timezones, text-collision
  checks) and page composer.
- `main.ts` - verifies `entry.png` (PNG, 1024x1024, at most 1 MiB) and
  copies it to `MAKEFUN_OUTPUT_DIR`.
- `SOURCES.md` - one named source per story, plus risk notes.
- `validation.log` - the validator's per-story record for this build.

## License

MIT - see `LICENSE`.
