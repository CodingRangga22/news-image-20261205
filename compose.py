#!/usr/bin/env python3
"""Composer + validator for news-image-20261205 (revision, format 3-5-5).

Reads news.json, validates every story, then renders entry.png at
1024x1024: 1 hero, 13 illustrated cards in rows of 3, 5 and 5, and a
24-item index whose labels must fit whole - a label that does not fit
is a hard error, never a silent ellipsis.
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
CHIP_COLORS = {"OFFICIAL": "#1d6f4e", "CONFIRMED": "#20588a",
               "REPORTED": "#8a6d1f", "CLAIM": "#8a2f2f"}
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
BG = "#f4efe4"
INK = "#1b1e24"
MUTED = "#5a5e66"
RULE = "#1b1e24"
CARD_ORDER = [2, 3, 8, 6, 4, 5, 7, 10, 11, 12, 14, 18, 22]
STATS = [
    ("71", "Wairarapa winning margin"),
    ("189", "final Hamilton East margin"),
    ("1,773", "Gambia polling stations"),
    ("about 24", "hostages at Reko Diq, official says"),
]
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
    words, lines, cur = text.split(), [], ""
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


def fit_line(draw, text, fnt, width, what="line"):
    if tw(draw, text, fnt) > width:
        raise SystemExit("TEXT DOES NOT FIT (%s): %r" % (what, text))
    return text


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
    if len(stories) != 38:
        raise SystemExit("story count %d != 38" % len(stories))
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
    by_id = {s["id"]: s for s in stories}
    if by_id[13]["chip"] != "REPORTED":
        raise SystemExit("Monza must be REPORTED (single sports outlet)")
    if by_id[22]["chip"] != "CLAIM" or "claims" not in by_id[22]["headline"]:
        raise SystemExit("Hormuz card must stay CLAIM with claim wording")
    if sorted(s["id"] for s in stories if s["tier"] == "card") != sorted(CARD_ORDER):
        raise SystemExit("card set does not match the 3-5-5 order list")
    regions = sorted({st["region"] for st in stories})
    lines.append("REGIONS %d: %s" % (len(regions), ", ".join(regions)))
    return lines, len(regions)


def chip_tag(cv, x, y, chip, size=11):
    fnt = font(F_BOLD, size)
    wdt = tw(cv.d, chip, fnt) + 10
    cv.d.rectangle([x, y, x + wdt, y + size + 5], fill=CHIP_COLORS[chip])
    cv.text(x + 5, y + 2, chip, fnt, color="#ffffff", tag="chip")
    return wdt


def render(stories, n_regions):
    cv = Canvas()
    d = cv.d
    by_id = {s["id"]: s for s in stories}
    main = [s for s in stories if s["tier"] == "main"][0]
    cards = [by_id[i] for i in CARD_ORDER]
    index = [s for s in stories if s["tier"] == "index"]
    if len(cards) != 13 or len(index) != 24:
        raise SystemExit("tier split wrong: %d cards %d index" % (len(cards), len(index)))

    # ---- masthead ----
    y = 14
    cv.text(MARGIN, y, "THE WORLD IN ONE PAGE", font(F_BOLD, 20), tag="kicker")
    cv.text(W - MARGIN - tw(d, "WORLD DESK", font(F_BOLD, 20)), y,
            "WORLD DESK", font(F_BOLD, 20), color=MUTED, tag="desk")
    y += 28
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=3)
    y += 7
    cv.text(MARGIN, y, "SATURDAY 5 December 2026", font(F_SERIF, 52), tag="date")
    y += 60
    hook = "In Farasan, a coalition says a Houthi missile hit a pier."
    cv.text(MARGIN, y, "HOOK", font(F_BOLD, 15), color="#8a2f2f", tag="hooktag")
    hx = MARGIN + tw(d, "HOOK", font(F_BOLD, 15)) + 10
    d.line([hx, y + 1, hx, y + 18], fill=MUTED, width=2)
    cv.text(hx + 10, y, hook, font(F_SANS, 18), tag="hook")
    y += 24
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- hero ----
    y += 7
    top = y
    scene = Image.open(os.path.join(ASSETS, "scene-01.png")).resize((288, 132))
    cv.img.paste(scene, (MARGIN, top))
    tx = MARGIN + 304
    twidth = W - MARGIN - tx
    wdt = chip_tag(cv, tx, top, main["chip"], size=12)
    cv.text(tx + wdt + 10, top + 2, main["location"].upper() + " - " + main["source"],
            font(F_BOLD, 13), color=MUTED, tag="mainloc")
    ly = top + 23
    for line in wrap(d, "Zaporizhzhia: " + main["headline"], font(F_BOLD, 25), twidth):
        cv.text(tx, ly, line, font(F_BOLD, 25), tag="mainhead")
        ly += 30
    for line in wrap(d, main["support"], font(F_SANS, 16), twidth)[:3]:
        cv.text(tx, ly + 2, line, font(F_SANS, 16), color="#33363c", tag="mainsup")
        ly += 21
    y = top + 136
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- stats strip (4) ----
    y += 7
    colw = CW // 4
    fval, fcap = font(F_BOLD, 24), font(F_SANS, 13)
    for i, (val, cap) in enumerate(STATS):
        x = MARGIN + i * colw
        cv.text(x, y, val, fval, color="#20588a", tag="stat")
        cy = y + 30
        for cl in wrap(d, cap, fcap, colw - 12)[:2]:
            cv.text(x, cy, cl, fcap, color=MUTED, tag="statcap")
            cy += 16
        if i:
            d.line([x - 8, y + 2, x - 8, y + 56], fill="#c9c2ae", width=1)
    y += 52
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- cards: rows of 3, 5, 5 ----
    y += 7
    rows = [(cards[0:3], 164), (cards[3:8], 120), (cards[8:13], 120)]
    for row, rh in rows:
        n = len(row)
        gap = 8
        cw = (CW - (n - 1) * gap) // n
        big = n == 3
        fhead = font(F_BOLD, 18 if big else 14)
        fsup = font(F_SANS, 11 if big else 10)
        ftag = font(F_BOLD, 11 if big else 9)
        for k, st in enumerate(row):
            cx = MARGIN + k * (cw + gap)
            d.rectangle([cx, y, cx + cw, y + rh], fill="#ffffff",
                        outline="#d8d2bf", width=1)
            th_w, th_h = (cw - 12, 36) if big else (cw - 12, 24)
            thumb = Image.open(os.path.join(
                ASSETS, "scene-%02d.png" % st["id"])).resize((th_w, th_h))
            cv.img.paste(thumb, (cx + 6, y + 5))
            cy = y + th_h + 9
            cwd = chip_tag(cv, cx + 6, cy, st["chip"], size=10)
            cv.text(cx + 6 + cwd + 8, cy + 1, st["region"].upper(),
                    ftag, color=MUTED, tag="cardtag")
            cy += 19
            label = "%s: %s" % (st["location"].split(",")[0], st["headline"])
            max_head = 2 if big else 3
            hlines = wrap(d, label, fhead, cw - 12)
            if len(hlines) > max_head:
                raise SystemExit("CARD OVERFLOW story %s: %r" % (st["id"], hlines))
            for line in hlines:
                cv.text(cx + 6, cy, line, fhead, tag="card")
                cy += (22 if big else 17)
            slines = wrap(d, st["support"], fsup, cw - 12)
            room = (y + rh - 4 - cy) // (13 if big else 12)
            if len(slines) > room:
                raise SystemExit("CARD SUPPORT OVERFLOW story %s: %r" % (st["id"], slines))
            for line in slines:
                cv.text(cx + 6, cy, line, fsup, color="#44484f", tag="cardsup")
                cy += (13 if big else 12)
        y += rh + 5
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- index: 2 columns x 12 rows, whole labels only ----
    y += 5
    cv.text(MARGIN, y, "ALSO ON SATURDAY - THE INDEX", font(F_BOLD, 15), tag="idxhead")
    y += 20
    fidx = font(F_SANS, 14)
    col_w = (CW - 12) // 2
    row_h = 16
    for idx, st in enumerate(index):
        cx = MARGIN + (idx % 2) * (col_w + 12)
        cy = y + (idx // 2) * row_h
        label = "%s - %s" % (st["location"].split(",")[0], st["headline"])
        if st["chip"] in ("REPORTED", "CLAIM"):
            label += " [" + st["chip"] + "]"
        fit_line(d, label, fidx, col_w - 4, "index story %s" % st["id"])
        cv.text(cx, cy, label, fidx, color="#26292f", tag="idx")
    y += ((len(index) + 1) // 2) * row_h + 1
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=3)

    # ---- footer ----
    y += 5
    dateline = ("%d stories from %d regions - each anchored to Saturday 5 December 2026 "
                "in local time, by its event or by its first public disclosure."
                % (len(stories), n_regions))
    for line in wrap(d, dateline, font(F_BOLD, 12), CW):
        cv.text(MARGIN, y, line, font(F_BOLD, 12), tag="dateline")
        y += 16
    legend = ("OFFICIAL = official source  |  CONFIRMED = wire-confirmed  |  "
              "REPORTED = reported, single chain  |  CLAIM = unverified claim")
    cv.text(MARGIN, y, fit_line(d, legend, font(F_SANS, 12), CW, "legend"),
            font(F_SANS, 12), color=MUTED, tag="legend")
    if y + 16 > H - 6:
        raise SystemExit("page overflow: footer ends at %d" % y)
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
