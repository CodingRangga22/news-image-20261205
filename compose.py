#!/usr/bin/env python3
"""Composer + validator for news-image-20261205 (design-alignment round).

Reads news.json, validates every story, then renders entry.png at
1024x1024 in the 4 December visual grammar, rebuilt for this edition:
a black masthead band with a giant serif date and a three-hook line, a
local-times timeline strip, one hero, a four-figure stats strip, 13
illustrated cards in rows of 3, 5 and 5 with tall image panels (place
tag and chip printed on the image) and a one-line anchor note under
each card, a numbered 22-item index at 16px, a WHERE IT HAPPENED map
box locked to the bottom-left corner, and a black footer band.
Index labels must fit whole on one line - a label that does not fit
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
# Mixed-font system (font round, following the final 4 December
# scheme recorded in the V14 note of news-image-20261204): two
# families only. Noto Serif Display Bold for the masthead date;
# Noto Serif Bold for the other masthead text, the stat numbers,
# the hero and card headlines, the map-block title and the big
# footer date; Noto Serif Regular for the stat captions; Liberation
# Sans Bold for the place tags and status chips ( capitals, +0.5px
# tracking), the index place names, the map key numbers and the
# chart region names; Liberation Sans Regular for everything small
# (card supports, anchor lines, index text, map caption, footer
# small lines, timeline labels). Noto Serif Condensed Bold is the
# single rescue face: a card headline that the plain face wraps to
# more lines may use it at the same size if it wraps to fewer
# lines; every such use is printed by main().
FONT_DIR = "/usr/share/fonts/truetype/noto"
SANS_DIR = "/usr/share/fonts/truetype/liberation"
F_SERIF = os.path.join(FONT_DIR, "NotoSerif-Regular.ttf")
F_SERIF_BOLD = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
F_DISPLAY = os.path.join(FONT_DIR, "NotoSerifDisplay-Bold.ttf")
F_COND = os.path.join(FONT_DIR, "NotoSerif-CondensedBold.ttf")
F_SANS = os.path.join(SANS_DIR, "LiberationSans-Regular.ttf")
F_SANS_BOLD = os.path.join(SANS_DIR, "LiberationSans-Bold.ttf")
F_BOLD = F_SANS_BOLD  # legacy alias; zones set their face explicitly
TRACK = 0.5  # added letter-spacing (px) for tags and chips
COND_USED = []  # story ids whose headline needed the condensed rescue
BG = "#f4efe4"
INK = "#1b1e24"
MUTED = "#5a5e66"
RULE = "#1b1e24"
BLACK = "#14161a"
ACCENT = "#8a2f2f"
REGION_ABBR = {"Europe": "EUROPE", "Middle East": "MID. EAST",
               "Southeast Asia": "SE ASIA", "East Asia": "E. ASIA",
               "South Asia": "S. ASIA", "Latin America": "LATIN AM.",
               "Africa": "AFRICA", "Oceania": "OCEANIA",
               "North America": "N. AMERICA"}
CARD_ORDER = [3, 39, 4, 2, 6, 5, 7, 10, 11, 12, 14, 18, 22]
PANEL_H = [32, 29, 28]
# Hierarchy amendment: the Hasan execution card (39) and the Reko
# Diq card (2) get tall panels; every other card keeps its row's
# ~30px panel. The vertical cost is taken from the masthead (the
# hook line drops from five hooks to the three strongest).
TALL_PANELS = {39: 56, 2: 56}
HOOKS = ("Zaporizhzhia toll climbs \u00b7 First US military execution since 1961 \u00b7 "
         "Gambia votes")
TIMELINE = [
    ("04:54 PKT", "Reko Diq disclosed"),
    ("08:00 GMT", "Gambia polls open"),
    ("08:56 UAE", "Fujairah tanker targeted"),
    ("12:06 AST", "Farasan pier statement"),
    ("12:31 CET", "Aachen prize announced"),
    ("13:17 CT", "Hasan executed"),
    ("14:00", "Asunci\u00f3n river reading"),
    ("15:00 EET", "Zaporizhzhia toll update"),
    ("15:30 AWST", "Rottnest jet-skier found"),
    ("18:00 CET", "Meloni speech in Rome"),
]
STATS = [
    ("65", "years since the last US military execution"),
    ("1,773", "Gambia polling stations open for Saturday's vote"),
    ("189", "Hamilton East margin, confirmed after recount"),
    ("about 24", "hostages seized at Reko Diq, officials say"),
]
PINS = [  # (lat, lon) of the 14 illustrated stories
    (47.8, 35.2), (16.7, 42.0), (31.1, -97.8), (25.1, 56.3), (29.0, 62.0),
    (13.5, -16.6), (33.9, 35.5), (15.0, 115.0), (1.4, 103.8), (-25.3, -57.6),
    (51.5, -0.1), (50.8, 4.4), (25.3, 51.5), (26.5, 56.3),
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


def tw_tracked(text, fnt, extra=TRACK):
    """Advance width with `extra` px of letter-spacing per gap."""
    if not text:
        return 0
    return sum(fnt.getlength(c) for c in text) + extra * (len(text) - 1)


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


def cover(img, wdt, hgt):
    """Resize + centre-crop an image to exactly wdt x hgt."""
    iw, ih = img.size
    scale = max(wdt / iw, hgt / ih)
    nw, nh = max(wdt, int(iw * scale + 0.5)), max(hgt, int(ih * scale + 0.5))
    img = img.resize((nw, nh))
    x = (nw - wdt) // 2
    y = (nh - hgt) // 2
    return img.crop((x, y, x + wdt, y + hgt))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), BG)
        self.d = ImageDraw.Draw(self.img)
        self.boxes = []

    def text(self, x, y, s, fnt, color=INK, tag=""):
        wdt = tw(self.d, s, fnt)
        hgt = fnt.size + 1
        self.boxes.append((x, y, x + wdt, y + hgt, tag + ":" + s[:24]))
        self.d.text((x, y), s, font=fnt, fill=color)
        return y + hgt

    def text_tracked(self, x, y, s, fnt, color=INK, tag="", extra=TRACK):
        wdt = tw_tracked(s, fnt, extra)
        hgt = fnt.size + 1
        self.boxes.append((x, y, x + wdt, y + hgt, tag + ":" + s[:24]))
        cx = x
        for ch in s:
            self.d.text((cx, y), ch, font=fnt, fill=color)
            cx += fnt.getlength(ch) + extra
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
    by_id = {s["id"]: s for s in stories}
    for gone in (8, 16, 21):
        if gone in by_id:
            raise SystemExit("story %s must stay out of this edition" % gone)
    want_chip = {1: "OFFICIAL", 2: "OFFICIAL", 3: "CLAIM", 4: "OFFICIAL",
                 7: "REPORTED", 10: "OFFICIAL", 13: "REPORTED",
                 14: "OFFICIAL", 22: "CLAIM", 30: "CONFIRMED",
                 31: "CONFIRMED", 39: "OFFICIAL"}
    for sid, chip in want_chip.items():
        if by_id[sid]["chip"] != chip:
            raise SystemExit("story %s chip %s != %s" % (sid, by_id[sid]["chip"], chip))
    if "claims" not in by_id[22]["headline"]:
        raise SystemExit("Hormuz headline must name the claimant")
    if by_id[39]["region"] != "North America" or "13:17" not in by_id[39]["support"]:
        raise SystemExit("Hasan story malformed")
    cards = sorted(s["id"] for s in stories if s["tier"] == "card")
    if cards != sorted(CARD_ORDER):
        raise SystemExit("card set %r does not match the 3-5-5 order list" % cards)
    for st in stories:
        if st["tier"] == "card" and not st.get("anchor"):
            raise SystemExit("story %s missing anchor line" % st["id"])
        if st["tier"] == "index" and not st.get("index_label"):
            raise SystemExit("story %s missing index_label" % st["id"])
    regions = sorted({st["region"] for st in stories})
    if len(regions) != 9:
        raise SystemExit("region count %d != 9" % len(regions))
    lines.append("REGIONS %d: %s" % (len(regions), ", ".join(regions)))
    return lines, len(regions)


def chip_tag(cv, x, y, chip, size=10):
    fnt = font(F_SANS_BOLD, size)
    wdt = tw_tracked(chip, fnt) + 10
    cv.d.rectangle([x, y, x + wdt, y + size + 5], fill=CHIP_COLORS[chip])
    cv.text_tracked(x + 5, y + 2, chip, fnt, color="#ffffff", tag="chip")
    return wdt


def place_of(st):
    return st.get("label_place", st["location"].split(",")[0])


def place_tag(cv, x, y, st, size=10):
    fnt = font(F_SANS_BOLD, size)
    label = "%s \u00b7 %s" % (place_of(st).upper(),
                             REGION_ABBR[st["region"]])
    wdt = tw_tracked(label, fnt) + 10
    cv.d.rectangle([x, y, x + wdt, y + size + 5], fill="#141a21")
    cv.text_tracked(x + 5, y + 1, label, fnt, color="#ffffff", tag="tag")
    return wdt


def panel(cv, x, y, wdt, hgt, st):
    scene = Image.open(os.path.join(ASSETS, "scene-%02d.png" % st["id"]))
    cv.img.paste(cover(scene, wdt, hgt), (x, y))
    place_tag(cv, x + 4, y + 3, st, size=10 if wdt < 200 else 11)
    csize = 10 if wdt >= 200 else 9
    chip_tag(cv, x + 4, y + hgt - (csize + 5) - 1, st["chip"], size=csize)


# --- dotted world map, rasterised from rough continent polygons ---
def _pip(x, y, poly):
    inside = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y):
            if x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
    return inside


LAND = [
 [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62), (-78, 58), (-70, 55), (-65, 50), (-60, 46), (-70, 44), (-74, 40), (-76, 35), (-80, 32), (-80, 26), (-84, 22), (-87, 21), (-90, 20), (-94, 17), (-92, 15), (-86, 13), (-83, 9), (-79, 9), (-82, 8), (-87, 13), (-92, 15), (-97, 16), (-102, 18), (-105, 22), (-110, 24), (-114, 29), (-120, 34), (-124, 40), (-124, 47), (-130, 54), (-140, 60), (-155, 60), (-165, 60)],
 [(-45, 60), (-30, 68), (-22, 70), (-25, 76), (-35, 80), (-50, 78), (-55, 70), (-53, 64)],
 [(-79, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-50, 0), (-44, -3), (-38, -5), (-40, -10), (-42, -16), (-48, -20), (-52, -26), (-58, -32), (-62, -36), (-65, -41), (-67, -46), (-67, -50), (-68, -54), (-71, -54), (-73, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -22), (-70, -18), (-75, -15), (-79, -8), (-80, -4), (-78, 1), (-77, 4), (-79, 7)],
 [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 53), (7, 54), (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (22, 60), (18, 60), (12, 58), (5, 58), (5, 61), (10, 63), (14, 67), (20, 69), (28, 71), (35, 69), (40, 67), (45, 64), (48, 60), (45, 55), (40, 52), (38, 50), (35, 48), (30, 46), (28, 44), (23, 40), (20, 42), (18, 40), (15, 38), (10, 37), (3, 37), (-2, 37), (-6, 36)],
 [(-5, 50), (-3, 53), (-5, 56), (-7, 58), (-8, 55), (-6, 52), (-4, 50)],
 [(-17, 15), (-16, 20), (-13, 27), (-9, 31), (-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -8), (39, -15), (37, -20), (35, -25), (32, -29), (28, -33), (20, -35), (17, -32), (15, -27), (13, -20), (12, -15), (13, -10), (9, -5), (9, 0), (6, 4), (-2, 5), (-8, 5), (-13, 8), (-17, 12)],
 [(40, 67), (60, 69), (80, 70), (100, 72), (120, 72), (140, 71), (160, 69), (178, 66), (178, 64), (162, 60), (158, 55), (150, 50), (142, 48), (140, 40), (135, 35), (130, 33), (127, 30), (122, 28), (120, 25), (115, 23), (110, 20), (108, 15), (106, 9), (104, 5), (100, 8), (98, 13), (95, 16), (92, 18), (90, 22), (86, 20), (82, 16), (78, 10), (76, 8), (73, 13), (70, 20), (66, 22), (61, 25), (56, 26), (51, 28), (48, 30), (50, 25), (55, 24), (58, 22), (57, 18), (53, 15), (48, 14), (44, 12), (42, 15), (39, 21), (36, 28), (35, 31), (33, 36), (29, 36), (27, 37), (30, 41), (36, 46), (40, 50), (44, 52), (47, 55), (44, 60), (40, 64)],
 [(95, 5), (100, 2), (104, -2), (106, -5), (102, -4), (97, 1)],
 [(109, 1), (113, 4), (117, 6), (119, 2), (117, -2), (113, -3), (110, -1)],
 [(106, -6), (110, -7), (114, -8), (114, -9), (106, -8)],
 [(119, 0), (121, 1), (120, -2), (119, -3)],
 [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9), (141, -8), (136, -4), (132, -3)],
 [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 45), (138, 39), (135, 34), (131, 32)],
 [(43, -16), (47, -15), (50, -17), (49, -20), (47, -24), (45, -25), (44, -22), (43, -19)],
 [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -36), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (143, -15), (142, -11), (142, -14), (140, -18), (136, -15), (136, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20)],
 [(167, -45), (171, -42), (174, -39), (176, -38), (174, -37), (172, -40), (169, -43), (167, -46)],
]


def draw_map(cv, x, y, wdt, hgt):
    cols, rows = 72, 34
    cell = wdt / cols
    rh = hgt / rows
    for r in range(rows):
        lat = 82.5 - 5 * r
        for c in range(cols):
            lon = -177.5 + 5 * c
            if any(_pip(lon, lat, p) for p in LAND):
                cx, cy = x + c * cell, y + r * rh
                cv.d.ellipse([cx + 0.8, cy + 0.8, cx + cell - 0.8, cy + rh - 0.8],
                             fill="#8a8578")
    for lat, lon in PINS:
        px = x + (lon + 180) / 360.0 * wdt
        py = y + (85 - lat) / 170.0 * hgt
        cv.d.ellipse([px - 3.4, py - 3.4, px + 3.4, py + 3.4], fill=ACCENT,
                     outline="#ffffff")


def render(stories, n_regions):
    cv = Canvas()
    d = cv.d
    by_id = {s["id"]: s for s in stories}
    main = [s for s in stories if s["tier"] == "main"][0]
    cards = [by_id[i] for i in CARD_ORDER]
    index = [s for s in stories if s["tier"] == "index"]
    if len(cards) != 13 or len(index) != 22:
        raise SystemExit("tier split wrong: %d cards %d index" % (len(cards), len(index)))

    # ---- masthead: black band, giant serif date, hook line ----
    d.rectangle([0, 0, W, 56], fill=BLACK)
    date = "SATURDAY 5 DECEMBER 2026"
    fdate = font(F_DISPLAY, 38)
    cv.text((W - tw(d, date, fdate)) // 2, 0, date, fdate, color="#f4efe4", tag="date")
    hx = MARGIN
    cv.text(hx, 40, "WORLD DESK", font(F_SERIF_BOLD, 13), color="#f4efe4", tag="desk")
    hx += tw(d, "WORLD DESK", font(F_SERIF_BOLD, 13)) + 8
    d.line([hx, 41, hx, 54], fill=MUTED, width=2)
    cv.text(hx + 8, 40, fit_line(d, HOOKS, font(F_SERIF_BOLD, 13), W - MARGIN - hx - 8, "hooks"),
            font(F_SERIF_BOLD, 13), color="#e8e2d2", tag="hook")
    d.rectangle([0, 56, W, 58], fill=ACCENT)
    y = 59

    # ---- timeline strip: local times only, no conversions ----
    seg = CW / len(TIMELINE)
    ftime, flab = font(F_SANS_BOLD, 13), font(F_SANS, 12)
    for i, (tme, lab) in enumerate(TIMELINE):
        cx = MARGIN + i * seg + seg / 2
        cv.text(cx - tw(d, tme, ftime) / 2, y, tme, ftime, color=ACCENT, tag="tl-t")
        d.ellipse([cx - 2.5, y + 17, cx + 2.5, y + 22], fill=ACCENT)
        ly = y + 24
        lab_lines = wrap(d, lab, flab, seg - 6)
        if len(lab_lines) > 2:
            raise SystemExit("TIMELINE LABEL OVERFLOW: %r" % lab)
        for line in lab_lines:
            cv.text(cx - tw(d, line, flab) / 2, ly, line, flab, color="#33363c", tag="tl-l")
            ly += 13
    d.line([MARGIN, y + 19.5, W - MARGIN, y + 19.5], fill="#c9c2ae", width=1)
    y += 49
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- hero ----
    y += 1
    top = y
    panel(cv, MARGIN, top, 216, 82, main)
    tx = MARGIN + 232
    twidth = W - MARGIN - tx
    ly = top
    for line in wrap(d, "Zaporizhzhia: " + main["headline"], font(F_SERIF_BOLD, 22), twidth)[:2]:
        cv.text(tx, ly, line, font(F_SERIF_BOLD, 22), tag="mainhead")
        ly += 24
    sup_lines = wrap(d, main["support"], font(F_SANS, 14), twidth)
    if len(sup_lines) > 2:
        raise SystemExit("HERO SUPPORT OVERFLOW: %r" % sup_lines)
    for line in sup_lines:
        cv.text(tx, ly + 2, line, font(F_SANS, 14), color="#33363c", tag="mainsup")
        ly += 16
    y = top + 83
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- stats strip (4) ----
    y += 1
    colw = CW // 4
    fval, fcap = font(F_SERIF_BOLD, 20), font(F_SERIF, 12)
    for i, (val, cap) in enumerate(STATS):
        x = MARGIN + i * colw
        cv.text(x, y, val, fval, color="#20588a", tag="stat")
        cy = y + 23
        cap_lines = wrap(d, cap, fcap, colw - 12)
        if len(cap_lines) > 2:
            raise SystemExit("STAT CAPTION OVERFLOW: %r" % cap)
        for cl in cap_lines:
            cv.text(x, cy, cl, fcap, color=MUTED, tag="statcap")
            cy += 13
        if i:
            d.line([x - 8, y + 2, x - 8, y + 48], fill="#c9c2ae", width=1)
    y += 49
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- cards: rows of 3, 5, 5 with tall panels + anchor lines ----
    y += 1
    rows = [cards[0:3], cards[3:8], cards[8:13]]
    for ri, row in enumerate(rows):
        n = len(row)
        gap = 8
        cw = (CW - (n - 1) * gap) // n
        big = n == 3
        fhead = font(F_SERIF_BOLD, 16 if big else 14)
        fsup = font(F_SANS, 12 if big else 11)
        # Anchor floor (bank-ilmu rule): no anchor text below 12px,
        # ever - an anchor that needs more room wraps to a second
        # line or its text is shortened in news.json, never shrunk.
        fanch = font(F_SANS, 12)
        head_lh = 17 if big else 15
        sup_lh = 13 if big else 12
        anch_lh = 13
        prepared = []
        row_h = 0
        for st in row:
            panel_h = TALL_PANELS.get(st["id"], PANEL_H[ri])
            label = "%s: %s" % (place_of(st), st["headline"])
            hfont, hlines = fhead, wrap(d, label, fhead, cw - 12)
            if len(hlines) > 1:
                # Condensed rescue: same size, only if it wraps to
                # fewer lines than the plain face; every use named.
                cfont = font(F_COND, 16 if big else 14)
                clines = wrap(d, label, cfont, cw - 12)
                if len(clines) < len(hlines):
                    hfont, hlines = cfont, clines
                    COND_USED.append(st["id"])
            if len(hlines) > (2 if big else 3):
                raise SystemExit("CARD HEADLINE OVERFLOW story %s: %r" % (st["id"], hlines))
            slines = wrap(d, st["support"], fsup, cw - 12)
            if len(slines) > 4:
                raise SystemExit("CARD SUPPORT OVERFLOW story %s: %r" % (st["id"], slines))
            afont, alh = fanch, anch_lh
            alines = wrap(d, st["anchor"], afont, cw - 12)
            if len(alines) > 2:
                raise SystemExit("CARD ANCHOR OVERFLOW story %s: %r" % (st["id"], alines))
            need = (3 + panel_h + 4 + len(hlines) * head_lh + len(slines) * sup_lh
                    + len(alines) * alh + 3)
            prepared.append((st, hlines, slines, alines, afont, alh, hfont, panel_h))
            row_h = max(row_h, need)
        for k, (st, hlines, slines, alines, afont, alh, hfont, panel_h) in enumerate(prepared):
            cx = MARGIN + k * (cw + gap)
            d.rectangle([cx, y, cx + cw, y + row_h], fill="#ffffff",
                        outline="#d8d2bf", width=1)
            panel(cv, cx + 5, y + 3, cw - 10, panel_h, st)
            cy = y + 3 + panel_h + 4
            for line in hlines:
                cv.text(cx + 6, cy, line, hfont, tag="card")
                cy += head_lh
            for line in slines:
                cv.text(cx + 6, cy, line, fsup, color="#44484f", tag="cardsup")
                cy += sup_lh
            for line in alines:
                cv.text(cx + 6, cy, line, afont, color=MUTED, tag="anchor")
                cy += alh
        y += row_h + 2
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- bottom: numbered index around the WHERE IT HAPPENED box ----
    y += 1
    fidx = font(F_SANS, 16)
    fidxb = font(F_SANS_BOLD, 16)
    colw2 = (CW - 12) // 2

    def index_item(x, yy, num, st):
        num_s = "%d. " % num
        place = place_of(st)
        rest = " - " + st["index_label"]
        if st["chip"] in ("REPORTED", "CLAIM"):
            rest += " [" + st["chip"] + "]"
        total = tw(d, num_s, fidx) + tw(d, place, fidxb) + tw(d, rest, fidx)
        if total > colw2 - 4:
            raise SystemExit("INDEX LABEL DOES NOT FIT story %s: %r" % (st["id"], rest))
        cv.text(x, yy, num_s, fidx, color=ACCENT, tag="idxn")
        cv.text(x + tw(d, num_s, fidxb), yy, place, fidxb, color=ACCENT, tag="idxp")
        cv.text(x + tw(d, num_s, fidxb) + tw(d, place, fidxb), yy, rest, fidx,
                color="#26292f", tag="idx")

    for i, st in enumerate(index[:8]):
        index_item(MARGIN, y + i * 17, 15 + i, st)
    for i, st in enumerate(index[8:16]):
        index_item(MARGIN + colw2 + 12, y + i * 17, 23 + i, st)
    y += 8 * 17

    # Reserve ladder step (a): the map block shrinks first to fund
    # the tall Hasan / Reko Diq panels - box 170 -> 124, the index
    # rebalanced 8/8 beside it and 6 beside the box (numbering by
    # position is unchanged), the region chart tightened to match.
    box_h = 124
    d.rectangle([MARGIN, y, MARGIN + 482, y + box_h], fill="#efe9da",
                outline=RULE, width=2)
    cv.text(MARGIN + 10, y + 7, "WHERE IT HAPPENED", font(F_SERIF_BOLD, 13), tag="maphead")
    draw_map(cv, MARGIN + 10, y + 26, 284, 80)
    cv.text(MARGIN + 10, y + 110, "Red dots: the 14 illustrated stories.",
            font(F_SANS, 12), color=MUTED, tag="mapcap")
    counts = {}
    for st in stories:
        counts[st["region"]] = counts.get(st["region"], 0) + 1
    chart = sorted(counts.items(), key=lambda kv: -kv[1])
    flab2 = font(F_SANS_BOLD, 10)
    for i, (reg, cnt) in enumerate(chart):
        cy = y + 24 + i * 11
        cv.text(MARGIN + 306, cy, REGION_ABBR[reg], flab2, color="#33363c", tag="chart")
        bx = MARGIN + 392
        d.rectangle([bx, cy + 2, bx + int(58 * cnt / 9.0), cy + 9], fill=ACCENT)
        cv.text(bx + int(58 * cnt / 9.0) + 5, cy, str(cnt), flab2,
                color="#33363c", tag="chartn")
    for i, st in enumerate(index[16:]):
        index_item(MARGIN + colw2 + 12, y + i * 17, 31 + i, st)
    y += box_h

    # ---- footer: black band + dateline + left out + chip legend ----
    foot_h = 96
    if y > H - foot_h:
        raise SystemExit("page overflow: content ends at %d, footer needs %d" % (y, H - foot_h))
    fy = H - foot_h
    d.rectangle([0, fy, W, H], fill=BLACK)
    cv.text(MARGIN, fy + 7, "SATURDAY 5 DECEMBER 2026", font(F_SERIF_BOLD, 15),
            color="#f4efe4", tag="fdate")
    brand = "THE WORLD IN ONE PAGE"
    cv.text(W - MARGIN - tw(d, brand, font(F_SERIF_BOLD, 15)), fy + 7, brand,
            font(F_SERIF_BOLD, 15), color="#f4efe4", tag="fbrand")
    dateline = ("%d stories from %d regions - each anchored to Saturday 5 December 2026 "
                "in local time, by its event or by its first public disclosure."
                % (len(stories), n_regions))
    cv.text(MARGIN, fy + 26, fit_line(d, dateline, font(F_SANS, 12), CW, "dateline"),
            font(F_SANS, 12), color="#f4efe4", tag="dateline")
    leftout = ("Left out: Bitcoin (4 Dec low point); SpiceJet (announced 4 Dec); Sydney fire "
               "ban (4 Dec event); KwaZulu-Natal damage (4 Dec); Monet exhibition (running "
               "before 5 Dec); Gaza flooding (cumulative since 2 Dec).")
    ly = fy + 42
    lo_lines = wrap(d, leftout, font(F_SANS, 12), CW)
    if len(lo_lines) > 2:
        raise SystemExit("LEFT OUT OVERFLOW: %r" % lo_lines)
    for line in lo_lines:
        cv.text(MARGIN, ly, line, font(F_SANS, 12), color="#cfd3da", tag="leftout")
        ly += 13
    legend = ("OFFICIAL = official statement or act is the news, or official measurement \u00b7 "
              "CONFIRMED = more than one independent source, or a direct event \u00b7 "
              "REPORTED = one source chain, not yet confirmed by others \u00b7 "
              "CLAIM = a disputing party's contestable statement")
    ly = fy + 69
    lg_lines = wrap(d, legend, font(F_SANS, 12), CW)
    if len(lg_lines) > 2:
        raise SystemExit("LEGEND OVERFLOW: %r" % lg_lines)
    for line in lg_lines:
        cv.text(MARGIN, ly, line, font(F_SANS, 12), color="#cfd3da", tag="legend")
        ly += 13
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
    print("CONDENSED-BOLD RESCUE USED FOR STORIES:", COND_USED or "none")


if __name__ == "__main__":
    sys.exit(main())
