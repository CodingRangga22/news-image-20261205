# The World in One Page: 37 dated stories, 9 regions

A one-page world front page for **Saturday 5 December 2026**: 37 dated
stories from 9 regions, rendered as a single 1024x1024 PNG by code -
every illustration is drawn procedurally by the scripts in this repo,
and every story carries dated evidence fields in `news.json`.

Layout (format 3-5-5): a black masthead band with a giant serif date
and a three-hook line; a timeline strip of ten local-time markers
(every stamp is local to its story, no UTC conversions on the page);
a 4-figure stats strip; 13 illustrated cards in rows of 3, 5 and 5 -
the place tag and the status chip are printed on the image, each
support sits on a cream block with a red left bar, and each card
carries an anchor line (local time + EVENT or FIRST DISCLOSURE +
source). Below the cards, a WHERE IT HAPPENED box at the bottom-left
(an antique-atlas world map with a thin frame and red pins for the 13
illustrated stories, plus a two-column per-region tally) sits beside
the index box: 24 further stories as an aligned table - place,
headline and a right-aligned source tag, no display numbers - whose
labels always print in full, because the composer fails loudly
rather than ellipsising a label. A black footer band closes the page
with the story count, a "Left out:" line and the chip legend. Final
tier split: 13 cards + 24 index = 37 stories. There is no separate
hero block: Zaporizhzhia is the first card of the top row, and
Farasan - the weakest of the previous top row - sits in the index.

Bounty: [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)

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

- `news.json` - the 37 stories with per-story evidence fields
  (`source_dates`, `first_reported`, `event_location`,
  `event_timezone`, plus `anchor` lines for illustrated stories and
  `index_label` short labels for index stories).
- `draw-cards-20261205.py` - procedural scene illustrations (no
  external assets); the four sea stories get deliberately different
  scenes (pier, tanker, water cannon, strait jet).
- `compose.py` - validator (story/region counts, chip assignments,
  dates, IANA timezones, text-fit and text-collision checks) and
  page composer, including the antique-atlas world map rasterised
  from continent polygons drawn in code.
- `main.ts` - verifies `entry.png` (PNG, 1024x1024, at most 1 MiB)
  and copies it to `MAKEFUN_OUTPUT_DIR`.
- `SOURCES.md` - the defence sheet: one line per story with source
  URL, local timestamp and anchor type, plus the chip-rule
  decisions, the removed stories and the risk notes.
- `validation.log` - the validator's per-story record for this
  build.

## License

MIT - see `LICENSE`.
