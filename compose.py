#!/usr/bin/env python3
"""Composer + validator for news-image-20261205.

Reads news.json, validates every story (chip vocabulary, dated
evidence fields, IANA timezone that really resolves, source date
equal to the edition day), checks that no two text boxes overlap
and no text overflows its box, then renders entry.png at 1024x1024
from the scene assets produced by draw-cards-20261205.py.
Writes validation.log next to the image. Any failure raises and
no image is produced.
"""
import json
import os
import sys
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "news.json")
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "entry.png")
LOG = os.path.join(HERE, "validation.log")

W = H = 1024
MARGIN = 24
CW = W - 2 * MARGIN
DAY = "2026-12-05"
CHIPS = ("OFFICIAL", "CONFIRMED", "REPORTED", "CLAIM")
CHIP_COLORS = {
    "OFFICIAL": "#1d6f4e",
    "CONFIRMED": "#20588a",
    "REPORTED": "#8a6d1f",
    "CLAIM": "#8a2f2f",
}
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")

BG = "#f4efe4"
INK = "#1b1e24"
MUTED = "#5a5e66"
RULE = "#1b1e24"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def tw(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_line(draw, text, fnt, width):
    if tw(draw, text, fnt) <= width:
        return text
    while text and tw(draw, text + "...", fnt) > width:
        text = text[:-1]
    return text.rstrip() + "..."


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), BG)
        self.d = ImageDraw.Draw(self.img)
        self.boxes = []

    def text(self, x, y, s, fnt, color=INK, tag=""):
        wdt = tw(self.d, s, fnt)
        hgt = fnt.size + 2
        self.boxes.append((x, y, x + wdt, y + hgt, tag + ":" + s[:24]))
        self.d.text((x, y), s, font=fnt, fill=color)
        return y + hgt

    def check_collisions(self):
        bad = []
        for i in range(len(self.boxes)):
            for j in range(i + 1, len(self.boxes)):
                a, b = self.boxes[i], self.boxes[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    bad.append((a[4], b[4]))
        if bad:
            raise SystemExit("TEXT COLLISION: %r" % (bad[:4],))


def validate(stories):
    lines = []
    try:
        ZoneInfo("America/New_York")
    except Exception as exc:
        raise SystemExit("zoneinfo unavailable: %s" % exc)
    if len(stories) != 36:
        raise SystemExit("story count %d != 36" % len(stories))
    seen = set()
    for st in stories:
        sid = st["id"]
        if sid in seen:
            raise SystemExit("duplicate id %s" % sid)
        seen.add(sid)
        if st["chip"] not in CHIPS:
            raise SystemExit("story %s bad chip %s" % (sid, st["chip"]))
        for field in ("headline", "location", "region", "source",
                      "first_reported", "event_location", "event_timezone"):
            if not str(st.get(field, "")).strip():
                raise SystemExit("story %s missing %s" % (sid, field))
        if st["source_dates"] != [DAY]:
            raise SystemExit("story %s source_dates %r" % (sid, st["source_dates"]))
        ZoneInfo(st["event_timezone"])
        lines.append("OK %02d [%s] %s | %s | %s" % (
            sid, st["chip"], st["event_location"], st["event_timezone"],
            st["first_reported"]))
    regions = sorted({st["region"] for st in stories})
    lines.append("REGIONS %d: %s" % (len(regions), ", ".join(regions)))
    return lines, len(regions)


STATS = [
    ("950", "rescued at Reko Diq"),
    ("4.94 m", "Paraguay River level"),
    ("19,683", "McAnulty votes, Wairarapa"),
    ("10 hrs", "Rottnest Island search"),
    ("33", "tanker crew safe, Fujairah"),
    ("1,773", "Gambia polling stations"),
]


def chip_tag(cv, x, y, chip):
    fnt = font(F_BOLD, 12)
    label = chip
    wdt = tw(cv.d, label, fnt) + 12
    cv.d.rectangle([x, y, x + wdt, y + 17], fill=CHIP_COLORS[chip])
    cv.text(x + 6, y + 2, label, fnt, color="#ffffff", tag="chip")
    return wdt


def render(stories, n_regions):
    cv = Canvas()
    d = cv.d
    main = [s for s in stories if s["tier"] == "main"][0]
    cards = [s for s in stories if s["tier"] == "card"]
    index = [s for s in stories if s["tier"] == "index"]
    if len(cards) != 14 or len(index) != 21:
        raise SystemExit("tier split wrong: %d cards %d index" % (len(cards), len(index)))

    # ---- masthead ----
    y = 16
    cv.text(MARGIN, y, "THE WORLD IN ONE PAGE", font(F_BOLD, 21), tag="kicker")
    cv.text(W - MARGIN - tw(d, "WORLD DESK", font(F_BOLD, 21)), y,
            "WORLD DESK", font(F_BOLD, 21), color=MUTED, tag="desk")
    y += 30
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=3)
    y += 8
    cv.text(MARGIN, y, "SATURDAY 5 December 2026", font(F_SERIF, 55), tag="date")
    y += 64
    hook = "In Doha, the MI6 chief warns of potentially catastrophic AI risks."
    cv.text(MARGIN, y, "HOOK", font(F_BOLD, 16), color="#8a2f2f", tag="hooktag")
    hx = MARGIN + tw(d, "HOOK", font(F_BOLD, 16)) + 10
    d.line([hx, y + 1, hx, y + 19], fill=MUTED, width=2)
    cv.text(hx + 10, y, hook, font(F_SANS, 19), tag="hook")
    y += 26
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- main story ----
    y += 8
    main_top = y
    scene = Image.open(os.path.join(ASSETS, "scene-01.png")).resize((296, 156))
    cv.img.paste(scene, (MARGIN, main_top))
    tx = MARGIN + 312
    twidth = W - MARGIN - tx
    wdt = chip_tag(cv, tx, main_top, main["chip"])
    cv.text(tx + wdt + 10, main_top + 2, main["location"].upper(),
            font(F_BOLD, 14), color=MUTED, tag="mainloc")
    ly = main_top + 24
    for line in wrap(d, "Zaporizhzhia: " + main["headline"], font(F_BOLD, 27), twidth):
        cv.text(tx, ly, line, font(F_BOLD, 27), tag="mainhead")
        ly += 33
    for line in wrap(d, main["support"], font(F_SANS, 17), twidth)[:3]:
        cv.text(tx, ly + 2, line, font(F_SANS, 17), color="#33363c", tag="mainsup")
        ly += 23
    y = main_top + 164
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- stats strip ----
    y += 8
    colw = CW // 6
    fval, fcap = font(F_BOLD, 23), font(F_SANS, 12)
    for i, (val, cap) in enumerate(STATS):
        x = MARGIN + i * colw
        cv.text(x, y, val, fval, color="#20588a", tag="stat")
        clines = wrap(d, cap, fcap, colw - 10)
        cy = y + 29
        for cl in clines[:2]:
            cv.text(x, cy, cl, fcap, color=MUTED, tag="statcap")
            cy += 14
        if i:
            d.line([x - 6, y + 2, x - 6, y + 48], fill="#c9c2ae", width=1)
    y += 54
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- cards: 2 columns x 7 rows ----
    y += 8
    card_h, card_gap = 48, 4
    col_w = (CW - 12) // 2
    fhead = font(F_BOLD, 17)
    for idx, st in enumerate(cards):
        cx = MARGIN + (idx % 2) * (col_w + 12)
        cy = y + (idx // 2) * (card_h + card_gap)
        d.rectangle([cx, cy, cx + col_w, cy + card_h], fill="#ffffff",
                    outline="#d8d2bf", width=1)
        thumb = Image.open(os.path.join(
            ASSETS, "scene-%02d.png" % st["id"])).resize((76, 38))
        cv.img.paste(thumb, (cx + 5, cy + 5))
        txt_x = cx + 89
        txt_w = col_w - 97
        label = "%s: %s" % (st["location"].split(",")[0], st["headline"])
        all_lines = wrap(d, label, fhead, txt_w)
        if len(all_lines) > 2:
            raise SystemExit("CARD OVERFLOW story %s: %r" % (st["id"], all_lines))
        lines = all_lines[:2]
        if len(lines) == 1:
            lines.append(st["source"] + " - " + st["chip"])
            cv.text(txt_x, cy + 5, lines[0], fhead, tag="card")
            cv.text(txt_x, cy + 28, lines[1], font(F_SANS, 13),
                    color=MUTED, tag="cardsrc")
        else:
            cv.text(txt_x, cy + 3, lines[0], fhead, tag="card")
            cv.text(txt_x, cy + 25, lines[1], fhead, tag="card")
    y += 7 * (card_h + card_gap)
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- index: 2 columns x 11 rows ----
    y += 6
    cv.text(MARGIN, y, "ALSO ON SATURDAY - THE INDEX", font(F_BOLD, 16), tag="idxhead")
    y += 22
    fidx = font(F_SANS, 14)
    row_h = 18
    for idx, st in enumerate(index):
        cx = MARGIN + (idx % 2) * (col_w + 12)
        cy = y + (idx // 2) * row_h
        label = "%s - %s" % (st["location"].split(",")[0], st["headline"])
        label = fit_line(d, label, fidx, col_w - 8)
        cv.text(cx, cy, label, fidx, color="#26292f", tag="idx")
    y += 11 * row_h + 2
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=3)

    # ---- footer ----
    y += 6
    dateline = "%d stories from %d regions, all dated Saturday 5 December 2026, local time." % (
        len(stories), n_regions)
    cv.text(MARGIN, y, dateline, font(F_BOLD, 16), tag="dateline")
    y += 21
    legend = ("OFFICIAL = official source  |  CONFIRMED = wire-confirmed  |  "
              "REPORTED = reported, single chain  |  CLAIM = unverified claim")
    cv.text(MARGIN, y, fit_line(d, legend, font(F_SANS, 13), CW),
            font(F_SANS, 13), color=MUTED, tag="legend")

    cv.check_collisions()
    cv.img.save(OUT)
    return OUT


def main():
    with open(DATA, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    stories = sorted(data["stories"], key=lambda s: s["id"])
    lines, n_regions = validate(stories)
    render(stories, n_regions)
    size = os.path.getsize(OUT)
    if size > 1024 * 1024:
        raise SystemExit("entry.png too big: %d" % size)
    with Image.open(OUT) as im:
        if im.size != (1024, 1024):
            raise SystemExit("bad size %r" % (im.size,))
    lines.append("RENDER OK entry.png %d bytes 1024x1024" % size)
    lines.append("CLEAR %d stories, %d regions" % (len(stories), n_regions))
    with open(LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[-3:]))


if __name__ == "__main__":
    sys.exit(main())
