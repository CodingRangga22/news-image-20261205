#!/usr/bin/env python3
"""Composer + validator for news-image-20261205 (design-alignment round).

Reads news.json, validates every story, then renders entry.png at
1024x1024 in the 4 December visual grammar, rebuilt for this edition:
a black masthead band with a giant serif date and a three-hook line, a
local-times timeline strip, a four-figure stats strip, 13
illustrated cards in rows of 3, 5 and 5 (top row: square thumbnail
with text beside it; other rows: a panel with the place tag on it;
the status chip sits in the anchor row) and an anchor note under
each card, a numbered 23-item index at 17px, a WHERE IT HAPPENED map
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
CHIP_COLORS = {"OFFICIAL": "#0f5132", "CONFIRMED": "#17456e",
               "REPORTED": "#75590d", "CLAIM": "#b30000"}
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
BG = "#faf7f0"
FOOT_H = 116
INK = "#1b1e24"
MUTED = "#5a5e66"
RULE = "#1b1e24"
BLACK = "#14161a"
ACCENT = "#cc0000"
REGION_ABBR = {"Europe": "EUROPE", "Middle East": "MID. EAST",
               "Southeast Asia": "SE ASIA", "East Asia": "E. ASIA",
               "South Asia": "S. ASIA", "Latin America": "LATIN AM.",
               "Africa": "AFRICA", "Oceania": "OCEANIA",
               "North America": "N. AMERICA"}
CARD_ORDER = [1, 39, 2, 4, 6, 5, 7, 10, 11, 12, 14, 18, 22]
# Scene-repair amendment (user, 03:21 WIB): the separate hero block
# is gone - Zaporizhzhia (1) is an ordinary card in the top row of
# three, alongside Fort Hood (39) and Fujairah (4); Farasan (3), the
# weakest of the old top row (a CLAIM of limited damage, no
# casualties), drops to the index. The vertical space freed by the
# hero goes to taller panels for every card, with a light
# hierarchy: the row of three sits slightly taller than the rows
# of five. Panel heights below are the maximum the 1024px budget
# allows with the index and map block intact (verified by build).
PANEL_H = [67, 53, 53]
TALL_PANELS = {}
HOOKS = ("Zaporizhzhia toll climbs \u00b7 First US military execution since 1961 \u00b7 "
         "Reko Diq hostage crisis")
TIMELINE = [
    ("04:54 PKT", "Reko Diq"),
    ("08:00 GMT", "Gambia polls"),
    ("08:56 UAE", "Fujairah tanker"),
    ("12:06 AST", "Farasan pier"),
    ("12:31 CET", "Aachen prize"),
    ("13:17 CT", "Hasan executed"),
    ("14:00 PYT", "Asunci\u00f3n river"),
    ("15:00 EET", "Zaporizhzhia toll"),
    ("15:30 AWST", "Rottnest found"),
    ("18:00 CET", "Meloni speech"),
]
STATS = [
    ("65 years", "since last US military execution"),
    ("1.15m", "Gambia's registered voters"),
    ("189 votes", "Hamilton East margin after recount"),
    ("two dozen", "still held at Reko Diq, officials say"),
]
PINS = [  # (lat, lon) of the 13 illustrated stories
    (47.8, 35.2), (31.1, -97.8), (25.1, 56.3), (29.0, 62.0),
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


def cover(img, wdt, hgt, focus_y=0.5):
    """Resize + crop an image to exactly wdt x hgt. The vertical
    crop window sits at focus_y of the slack (0 = top, 1 = bottom)
    so a scene's subject - not its sky - fills a thin panel."""
    iw, ih = img.size
    scale = max(wdt / iw, hgt / ih)
    nw, nh = max(wdt, int(iw * scale + 0.5)), max(hgt, int(ih * scale + 0.5))
    img = img.resize((nw, nh))
    x = (nw - wdt) // 2
    y = int((nh - hgt) * focus_y)
    return img.crop((x, y, x + wdt, y + hgt))


def wrap_first(draw, text, fnt, w_first, w_rest):
    """wrap() with a narrower first line (for the chip-prefixed
    anchor lines)."""
    words, lines, cur = text.split(), [], ""
    width = w_first
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            width = w_rest
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), BG)
        self.d = ImageDraw.Draw(self.img)
        self.boxes = []

    def text(self, x, y, s, fnt, color=INK, tag=""):
        # Record the TRUE ink box (PIL textbbox at the draw point),
        # not a nominal em box: the validator must fail hard on any
        # real overlap or clipping (bank-ilmu rule, bug round).
        box = self.d.textbbox((x, y), s, font=fnt)
        self.boxes.append((box[0], box[1], box[2], box[3],
                           tag + ":" + s[:24]))
        self.d.text((x, y), s, font=fnt, fill=color)
        return box[3]

    def text_tracked(self, x, y, s, fnt, color=INK, tag="", extra=TRACK):
        wdt = tw_tracked(s, fnt, extra)
        box = self.d.textbbox((x, y), s, font=fnt)
        self.boxes.append((box[0], box[1], x + wdt, box[3],
                           tag + ":" + s[:24]))
        cx = x
        for ch in s:
            self.d.text((cx, y), ch, font=fnt, fill=color)
            cx += fnt.getlength(ch) + extra
        return box[3]

    def check_collisions(self):
        bad = []
        for b in self.boxes:
            if b[0] < 12 or b[1] < 12 or b[2] > W - 12 or b[3] > H - 12:
                bad.append(("WITHIN 12PX OF EDGE", b[4]))
        for i in range(len(self.boxes)):
            for j in range(i + 1, len(self.boxes)):
                a, b = self.boxes[i], self.boxes[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    bad.append((a[4], b[4]))
        if bad:
            raise SystemExit("TEXT COLLISION/CLIPPING: %r" % (bad[:4],))


def validate(stories):
    lines = []
    if len(stories) != 37:
        raise SystemExit("story count %d != 37" % len(stories))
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
    wdt = tw_tracked(label, fnt) + 8
    # The location tag on the picture sits on the page's accent
    # red (user order), the same red as the masthead rule, the
    # timeline and the map pins.
    cv.d.rectangle([x, y, x + wdt, y + size + 4], fill=ACCENT)
    cv.text_tracked(x + 4, y + 1, label, fnt, color="#ffffff", tag="tag")
    return wdt


# Per-scene vertical crop focus (audited against each headline):
# most subjects sit mid-frame; Fujairah's tanker rides low and
# Beirut's crowd fills the lower half.
FOCUS_Y = {4: 0.62, 5: 0.58}


def panel(cv, x, y, wdt, hgt, st):
    scene = Image.open(os.path.join(ASSETS, "scene-%02d.png" % st["id"]))
    cv.img.paste(cover(scene, wdt, hgt, FOCUS_Y.get(st["id"], 0.5)), (x, y))
    place_tag(cv, x + 4, y + 3, st, size=9 if wdt < 200 else 10)
    # Status chip on the picture, bottom-RIGHT corner (user
    # order), its right edge 4px inside the panel like the
    # place tag's left edge.
    csize = 10 if wdt >= 200 else 9
    chip_w = tw_tracked(st["chip"], font(F_SANS_BOLD, csize)) + 10
    chip_tag(cv, x + wdt - chip_w - 4, y + hgt - (csize + 5) - 1,
             st["chip"], size=csize)


def region_tag(cv, x, y, st, size=9):
    """Region-only tag for the narrow top-row thumbnails, whose
    width cannot carry the full place + region label."""
    fnt = font(F_SANS_BOLD, size)
    label = REGION_ABBR[st["region"]]
    wdt = tw_tracked(label, fnt) + 10
    cv.d.rectangle([x, y, x + wdt, y + size + 5], fill="#141a21")
    cv.text_tracked(x + 5, y + 1, label, fnt, color="#ffffff", tag="tag")
    return wdt


def anchor_wrap(draw, st, fnt, wdt):
    """Wrap the anchor text at full card width (the status chip
    sits on the picture again, bottom-left, by the user's order).
    More than two lines is a hard error. Returns (lines, 0)."""
    lines = wrap(draw, st["anchor"], fnt, wdt)
    if len(lines) > 2:
        raise SystemExit("CARD ANCHOR OVERFLOW story %s: %r" % (st["id"], lines))
    return lines, 0


def draw_anchor(cv, x, y, st, fnt, lh, lines, indent):
    for i, line in enumerate(lines):
        cv.text(x, y + i * lh, line, fnt, color=MUTED, tag="anchor")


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
    """Antique-atlas world map, rendered from the same continent
    polygons and the same pin coordinates as the old dotted map,
    so every landmass and every red marker stays at its true
    location. The scene is drawn at 4x and downscaled, which
    melts the grid cells into continuous terrain; colours are
    picked by latitude band with a deterministic integer hash,
    so runs stay byte-identical."""
    cols, rows = 72, 34
    SS = 4
    mw, mh = int(wdt * SS), int(hgt * SS)
    # Antique newspaper atlas (user order: the blue satellite
    # ocean clashed with the page): the sea is the box's own
    # cream with a faint warm falloff, and the land is graded
    # warm parchment, tan and olive by latitude band, so the
    # map sits inside the page's palette and the red pins carry
    # the colour.
    m = Image.new("RGB", (mw, mh), (245, 241, 230))
    md = ImageDraw.Draw(m)
    for j in range(mh):
        t = j / float(mh - 1)
        md.line([0, j, mw, j], fill=(int(248 - 6 * t), int(245 - 7 * t),
                                     int(238 - 10 * t)))
    cell = mw / cols
    rh = mh / rows
    for r in range(rows):
        lat = 82.5 - 5 * r
        if lat <= -60:
            palette = [(240, 238, 230), (228, 224, 212)]
        elif lat >= 65:
            palette = [(198, 190, 168), (186, 178, 156)]
        elif 20 <= abs(lat) <= 38:
            palette = [(196, 172, 118), (208, 186, 138), (180, 156, 104),
                       (150, 158, 110)]
        elif abs(lat) < 20:
            palette = [(110, 140, 84), (124, 152, 94), (140, 164, 104),
                       (156, 172, 116)]
        else:
            palette = [(122, 146, 92), (138, 158, 104), (146, 150, 102),
                       (160, 162, 116)]
        for c in range(cols):
            lon = -177.5 + 5 * c
            if any(_pip(lon, lat, p) for p in LAND):
                col = palette[(r * 73856093 ^ c * 19349663) % len(palette)]
                cx, cy = c * cell, r * rh
                md.ellipse([cx - 1.5, cy - 1.5, cx + cell + 1.5,
                            cy + rh + 1.5], fill=col)
    m = m.resize((int(wdt), int(hgt)), Image.LANCZOS)
    cv.img.paste(m, (int(x), int(y)))
    # The red markers: same projection as before, unchanged.
    for lat, lon in PINS:
        px = x + (lon + 180) / 360.0 * wdt
        py = y + (85 - lat) / 170.0 * hgt
        cv.d.ellipse([px - 3.4, py - 3.4, px + 3.4, py + 3.4], fill=ACCENT,
                     outline="#ffffff")


def render(stories, n_regions):
    cv = Canvas()
    d = cv.d
    by_id = {s["id"]: s for s in stories}
    cards = [by_id[i] for i in CARD_ORDER]
    index = [s for s in stories if s["tier"] == "index"]
    if len(cards) != 13 or len(index) != 24:
        raise SystemExit("tier split wrong: %d cards %d index" % (len(cards), len(index)))

    # ---- masthead: black band, giant serif date, hook line ----
    d.rectangle([0, 0, W, 84], fill=BLACK)
    date = "SATURDAY 5 DECEMBER 2026"
    fdate = font(F_DISPLAY, 52)
    cv.text((W - tw(d, date, fdate)) // 2, 2, date, fdate, color="#f4efe4", tag="date")
    hx = MARGIN
    cv.text(hx, 64, "WORLD DESK", font(F_SERIF_BOLD, 13), color="#f4efe4", tag="desk")
    hx += tw(d, "WORLD DESK", font(F_SERIF_BOLD, 13)) + 8
    d.line([hx, 65, hx, 78], fill=MUTED, width=2)
    cv.text(hx + 8, 64, fit_line(d, HOOKS, font(F_SERIF_BOLD, 13), W - MARGIN - hx - 8, "hooks"),
            font(F_SERIF_BOLD, 13), color="#e8e2d2", tag="hook")
    d.rectangle([0, 84, W, 86], fill=ACCENT)
    y = 93

    # ---- timeline strip: local times only, no conversions ----
    seg = CW / len(TIMELINE)
    ftime, flab = font(F_SANS_BOLD, 14), font(F_SANS, 11)
    for i, (tme, lab) in enumerate(TIMELINE):
        cx = MARGIN + i * seg + seg / 2
        cv.text(cx - tw(d, tme, ftime) / 2, y, tme, ftime, color=ACCENT, tag="tl-t")
        d.ellipse([cx - 2.5, y + 16, cx + 2.5, y + 21], fill=ACCENT)
        # One line per label, by the user's order: a label that
        # does not fit its segment on one line is a hard error.
        fit_line(d, lab, flab, seg - 6, "timeline label")
        cv.text(cx - tw(d, lab, flab) / 2, y + 22, lab, flab,
                color="#33363c", tag="tl-l")
    d.line([MARGIN, y + 18.5, W - MARGIN, y + 18.5], fill="#d5cfbc", width=1)
    y += 38
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- no hero block (scene-repair amendment): Zaporizhzhia is
    # an ordinary illustrated card in the top row of three; the
    # freed vertical space funds the taller card panels. ----

    # ---- stats strip (4) ----
    y += 1
    colw = CW // 4
    fval, fcap = font(F_SERIF_BOLD, 30), font(F_SERIF, 11)
    for i, (val, cap) in enumerate(STATS):
        x = MARGIN + i * colw
        # Numbers and captions centred in their column (user order).
        cv.text(x + (colw - tw(d, val, fval)) / 2, y, val, fval,
                color="#20588a", tag="stat")
        # Captions: one line each at 11px (user order), so the
        # numbers above them can grow to their maximum size.
        cap_lines = wrap(d, cap, fcap, colw - 12)
        if len(cap_lines) > 1:
            raise SystemExit("STAT CAPTION NOT ONE LINE: %r" % cap)
        cv.text(x + (colw - tw(d, cap, fcap)) / 2, y + 41, cap, fcap,
                color=MUTED, tag="statcap")
        if i:
            d.line([x - 8, y + 2, x - 8, y + 56], fill="#d5cfbc", width=1)
    y += 58
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)

    # ---- cards: rows of 3, 5, 5, every card with a rectangular
    # panel on top and its headline, support and anchor below it.
    # Headlines are capped at two lines (one preferred) and
    # supports at two lines - the text in news.json is condensed
    # to fit, never the type shrunk. The place tag sits at the
    # panel's top-left, the status chip at its bottom-left. ----
    y += 6
    rows = [cards[0:3], cards[3:8], cards[8:13]]
    disp = 0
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
        head_lh = 20 if big else 18
        sup_lh = 14 if big else 13
        anch_lh = 14
        text_w = cw - 12
        # The big top row's pictures start 3px lower inside their
        # boxes, so they do not look glued to the rule above them
        # (user order).
        top_pad = 4
        prepared = []
        row_h = 0
        for st in row:
            disp += 1
            num_s = "%d. " % disp
            panel_h = TALL_PANELS.get(st["id"], PANEL_H[ri])
            # Display number before the headline (user order);
            # the numbering continues into the index at 14.
            # A story flagged no_place_prefix carries its place
            # only on its panel tag: story 7's headline must hold
            # its attribution ("..., Manila says", user order)
            # inside the two-line cap, which the place prefix
            # would push past the limit.
            if st.get("no_place_prefix"):
                label = "%s%s" % (num_s, st["headline"])
            else:
                label = "%s%s: %s" % (num_s, place_of(st), st["headline"])
            hfont, hlines = fhead, wrap(d, label, fhead, text_w)
            if len(hlines) > 1:
                # Condensed rescue: same size, only if it wraps to
                # fewer lines than the plain face; every use named.
                cfont = font(F_COND, 16 if big else 14)
                clines = wrap(d, label, cfont, text_w)
                if len(clines) < len(hlines):
                    hfont, hlines = cfont, clines
                    COND_USED.append(st["id"])
            if len(hlines) > 2:
                raise SystemExit("CARD HEADLINE OVERFLOW story %s: %r" % (st["id"], hlines))
            # The support sits in a cream block with a red
            # left bar (user order, modelled on the live
            # leader's card style), so its measure is 7px
            # narrower than the headline's: the text indents
            # past the bar.
            slines = wrap(d, st["support"], fsup, text_w - 7)
            if len(slines) > 2:
                raise SystemExit("CARD SUPPORT OVERFLOW story %s: %r" % (st["id"], slines))
            alines, aindent = anchor_wrap(d, st, fanch, text_w)
            # Fixed two-line zones for headline and support in
            # every row, so all cards 1-13 align: within a row
            # every support starts at the same height, and so
            # does every anchor line (user order). A 6px gap
            # keeps the support block clear of the headline (user order: the cream background crowded cards 1-3).
            need = (top_pad + panel_h + 4 + 2 * head_lh + 6 + 2 * sup_lh
                    + len(alines) * anch_lh + 3)
            prepared.append((st, hlines, slines, alines, aindent, hfont, panel_h, num_s))
            row_h = max(row_h, need)
        for k, (st, hlines, slines, alines, aindent, hfont, panel_h, num_s) in enumerate(prepared):
            cx = MARGIN + k * (cw + gap)
            d.rectangle([cx, y, cx + cw, y + row_h], fill="#ffffff",
                        outline="#e0dacb", width=1)
            panel(cv, cx + 5, y + top_pad, cw - 10, panel_h, st)
            tx = cx + 6
            cy = y + top_pad + panel_h + 4
            # The headline's opening segment - the display
            # number and the place - is printed in the accent
            # red (user order); the rest of the headline stays
            # in ink. Story 7 has no place prefix by design;
            # its red lead is the actor word its headline opens
            # with ("China"), flagged red_lead in news.json, so
            # it carries the same red geographic anchor as the
            # other cards.
            if st.get("red_lead"):
                if not st["headline"].startswith(st["red_lead"] + " "):
                    raise SystemExit("RED LEAD story %s: headline does "
                                     "not open with %r" % (st["id"], st["red_lead"]))
                pre = "%s%s " % (num_s, st["red_lead"])
            elif st.get("no_place_prefix"):
                pre = num_s
            else:
                pre = "%s%s: " % (num_s, place_of(st))
            for li, line in enumerate(hlines):
                if li == 0 and line.startswith(pre):
                    cv.text(tx, cy, pre, hfont, color=ACCENT, tag="cardnum")
                    # +1px: a prefix ending in a letter (story
                    # 7's "China ") has ink reaching its advance
                    # edge, which the ink-box check reads as
                    # touching the word that follows.
                    cv.text(tx + tw(d, pre, hfont) + 1, cy, line[len(pre):],
                            hfont, color="#000000", tag="card")
                else:
                    cv.text(tx, cy, line, hfont, color="#000000", tag="card")
                cy += head_lh
            cy = y + top_pad + panel_h + 4 + 2 * head_lh + 6
            # Cream block + red left bar behind the support
            # text (user order). The block spans the fixed
            # two-line support zone; there is NO second support
            # text (user order) - the single support carries
            # the style.
            d.rectangle([tx - 2, cy - 1, cx + cw - 6, cy + 2 * sup_lh - 1],
                        fill="#f0ead9")
            d.rectangle([tx - 2, cy - 1, tx + 2, cy + 2 * sup_lh - 1],
                        fill=ACCENT)
            for line in slines:
                cv.text(tx + 7, cy, line, fsup, color="#000000", tag="cardsup")
                cy += sup_lh
            cy = y + top_pad + panel_h + 4 + 2 * head_lh + 6 + 2 * sup_lh
            draw_anchor(cv, tx, cy, st, fanch, anch_lh, alines, aindent)
        # Equal breathing room between the card rows (user
        # order): the same gap under the top row as under the
        # middle row, and no row touches the lines above or
        # below it.
        y += row_h + (5 if ri < 2 else 0)

    # ---- bottom: both boxes carry their headings INSIDE, at
    # the top (user order): WHERE IT HAPPENED over the map in
    # the bottom-left box, the index title centred over the
    # two index columns in the box beside it. ----
    y += 1
    fidx = font(F_SANS, 12)
    fidxb = font(F_SANS_BOLD, 12)
    fsrc = font(F_SANS_BOLD, 10)
    box_w, box_h = 212, 230
    idx_x = MARGIN + box_w + 12
    colw2 = (W - MARGIN - idx_x - 12) // 2
    # Fill the slack above the footer: shift the whole bottom
    # block down so its boxes end 8px above the footer band
    # instead of leaving an empty band below them (user order).
    pad = (H - FOOT_H - 8) - (y + box_h)
    if pad > 0:
        y += pad
    if y + box_h > H - FOOT_H:
        raise SystemExit("page overflow: bottom block ends at %d" % (y + box_h))

    def index_row(x, yy, st, right_edge, label_x):
        # Aligned table (user order): no dash separator; the
        # place column is fixed per half so every label starts
        # at the same x, and the source tag is right-aligned
        # at the column's edge.
        place = place_of(st)
        label = st["index_label"]
        if st["chip"] in ("REPORTED", "CLAIM"):
            label += " [" + st["chip"] + "]"
        src = st["source_short"]
        src_w = tw(d, src, fsrc)
        src_x = right_edge - src_w
        # Fit rule: the label's ink must end at least 10px
        # before its source tag begins.
        if label_x + tw(d, label, fidx) > src_x - 10:
            raise SystemExit("INDEX SOURCE FIT story %s: label ends %d, "
                             "source starts %d: %r"
                             % (st["id"], label_x + tw(d, label, fidx),
                                src_x, label))
        cv.text(x, yy, place, fidxb, color=ACCENT, tag="idxp")
        cv.text(label_x, yy, label, fidx, color="#000000", tag="idx")
        cv.text(src_x, yy + 2, src, fsrc, color=MUTED, tag="idxsrc")

    # The index gets its own box, with a divider between its two
    # columns (user order) and its title centred inside the top.
    d.rectangle([idx_x - 8, y, W - MARGIN, y + box_h], fill="#ffffff",
                outline=RULE, width=2)
    idx_title = "SATURDAY IN BRIEF - 24 MORE"
    ft = font(F_SERIF_BOLD, 17)
    cv.text((idx_x - 8 + W - MARGIN) / 2 - tw(d, idx_title, ft) / 2, y + 4,
            idx_title, ft, color="#000000", tag="idxhead")
    d.line([idx_x + colw2 + 2, y + 28, idx_x + colw2 + 2, y + box_h - 6],
           fill=RULE, width=1)
    for half, hx, hedge in ((index[:12], idx_x, idx_x + colw2 + 2 - 8),
                            (index[12:], idx_x + colw2 + 8, W - MARGIN - 8)):
        label_x = hx + max(tw(d, place_of(s), fidxb) for s in half) + 10
        for i, st in enumerate(half):
            index_row(hx, y + 29 + i * 16, st, hedge, label_x)

    d.rectangle([MARGIN, y, MARGIN + box_w, y + box_h], fill="#ffffff",
                outline=RULE, width=2)
    # Both box titles at 17px (user order: the maximum that
    # fits): the map title is the binding one - at 18px it
    # would measure 201px against the box's 192px inner width.
    # The map title is centred over its box, like the index one.
    map_title = "WHERE IT HAPPENED"
    fmt = font(F_SERIF_BOLD, 17)
    cv.text(MARGIN + (box_w - tw(d, map_title, fmt)) / 2, y + 4,
            map_title, fmt, color="#000000", tag="maphead")
    draw_map(cv, MARGIN + 10, y + 28, box_w - 20, 96)
    # Thin frame around the map itself (user order).
    d.rectangle([MARGIN + 10, y + 28, MARGIN + 10 + box_w - 20,
                 y + 28 + 96], outline=RULE, width=1)
    cv.text(MARGIN + 10, y + 130, "Red dots: the 13 illustrated stories.",
            font(F_SANS, 11), color=MUTED, tag="mapcap")
    counts = {}
    for st in stories:
        counts[st["region"]] = counts.get(st["region"], 0) + 1
    chart = sorted(counts.items(), key=lambda kv: -kv[1])
    # Region counts as a two-column list at 11px, ordered
    # downward (user order): the first five regions fill the
    # left column top to bottom, the rest the right column.
    REGION_SHORT = {"Europe": "Europe", "Middle East": "Mid. East",
                    "East Asia": "E. Asia", "Southeast Asia": "SE Asia",
                    "Oceania": "Oceania", "Latin America": "Latin Am.",
                    "Africa": "Africa", "South Asia": "S. Asia",
                    "North America": "N. America"}
    ftly = font(F_SANS, 11)
    for i, (reg, cnt) in enumerate(chart):
        col = 0 if i < 5 else 1
        row = i if i < 5 else i - 5
        cv.text(MARGIN + 10 + col * 98, y + 152 + row * 14,
                "%s %d" % (REGION_SHORT[reg], cnt), ftly,
                color="#000000", tag="tally")
    y += box_h

    # ---- footer: black band + dateline + left out + chip legend.
    # Even rhythm (user order): folio +3, dateline +23, left
    # out +39/+53, legend rows +68/+85, band 116 tall. ----
    foot_h = FOOT_H
    if y > H - foot_h:
        raise SystemExit("page overflow: content ends at %d, footer needs %d" % (y, H - foot_h))
    fy = H - foot_h
    d.rectangle([0, fy, W, H], fill=BLACK)
    cv.text(MARGIN, fy + 3, "SATURDAY 5 DECEMBER 2026", font(F_SERIF_BOLD, 15),
            color="#f4efe4", tag="fdate")
    brand = "THE WORLD IN ONE PAGE"
    cv.text(W - MARGIN - tw(d, brand, font(F_SERIF_BOLD, 15)), fy + 3, brand,
            font(F_SERIF_BOLD, 15), color="#f4efe4", tag="fbrand")
    # Uniform vertical rhythm below the title (user order:
    # uneven gaps, and the OFFICIAL chip's background touched
    # the Left out line above it): dateline +23, left out
    # +39/+53, legend chips +68/+85 - every block clears the
    # one above by roughly the same air.
    dateline = ("%d stories from %d regions - each anchored to Saturday 5 December 2026 "
                "in local time, by its event or by its first public disclosure."
                % (len(stories), n_regions))
    cv.text(MARGIN, fy + 23, fit_line(d, dateline, font(F_SANS, 12), CW, "dateline"),
            font(F_SANS, 12), color="#f4efe4", tag="dateline")
    leftout = ("Left out: Bitcoin (4 Dec low point); SpiceJet (announced 4 Dec); Sydney fire "
               "ban (4 Dec event); KwaZulu-Natal damage (4 Dec); Monet exhibition (running "
               "before 5 Dec); Gaza flooding (cumulative since 2 Dec).")
    ly = fy + 39
    lo_lines = wrap(d, leftout, font(F_SANS, 12), CW)
    if len(lo_lines) > 2:
        raise SystemExit("LEFT OUT OVERFLOW: %r" % lo_lines)
    for line in lo_lines:
        cv.text(MARGIN, ly, line, font(F_SANS, 12), color="#f4efe4", tag="leftout")
        ly += 14
    # Legend: each chip word is drawn as a real chip in its
    # own colour (user order), exactly as it appears on the
    # pictures, with its definition in cream beside it. Two
    # composed lines; a line that outgrows the measure is a
    # hard error.
    fleg = font(F_SANS, 12)
    legend_rows = [
        [("chip", "OFFICIAL"),
         ("text", " = official statement or act is the news, or official measurement \u00b7 "),
         ("chip", "CONFIRMED"),
         ("text", " = more than one independent source, or a direct event \u00b7")],
        [("chip", "REPORTED"),
         ("text", " = one source chain, not yet confirmed by others \u00b7 "),
         ("chip", "CLAIM"),
         ("text", " = a disputing party's contestable statement")],
    ]
    ly = fy + 68
    for row in legend_rows:
        total = 0
        for kind, txt in row:
            total += (tw_tracked(txt, font(F_SANS_BOLD, 9)) + 10 if kind == "chip"
                      else tw(d, txt, fleg))
        if total > CW:
            raise SystemExit("LEGEND OVERFLOW: %d > %d" % (total, CW))
        x = MARGIN
        for kind, txt in row:
            if kind == "chip":
                x += chip_tag(cv, x, ly, txt, size=9)
            else:
                cv.text(x, ly + 1, txt, fleg, color="#f4efe4", tag="legend")
                x += tw(d, txt, fleg)
        ly += 17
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
