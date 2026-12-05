#!/usr/bin/env python3
"""Scene illustrator for news-image-20261205 (motion-graphic round).

Every illustration used by compose.py is drawn here, procedurally,
with PIL primitives only. No external assets, no text inside the
artwork. Design rule for this round (user order): a reader who
only glances at a picture must know at once what news it carries,
so every scene is drawn in a flat motion-graphic style - bold
silhouettes, dynamic diagonals, dashed motion trails, smoke,
splashes and speed lines - and each scene shows the EVENT, not
just the place: missiles streaking into a night skyline, a flag
at half-mast over a barracks, smoke rising from a desert mine
camp, a drone's sight-line on a tanker, a ballot dropping into
its box, raised fists in a protest crowd, a triple water-cannon
arc, a falling smoke trail into a strait. Scenes are composed as
wide panoramas: the key elements sit in the middle horizontal
band, which is the band the composer's centre crop keeps. Output
is deterministic: same code, same PNGs.
"""
import math
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
W, H = 300, 180


def bands(d, stops):
    """Horizontal colour bands: stops = [(y_end, colour), ...]."""
    y = 0
    for y_end, colour in stops:
        d.rectangle([0, y, W, y_end], fill=colour)
        y = y_end
    d.rectangle([0, y, W, H], fill=stops[-1][1])


def figure(d, x, base, h, colour, fist=False):
    """Simple standing-person silhouette: head plus shoulders.
    With fist=True one arm is raised, motion-graphic shorthand
    for a protest crowd."""
    r = max(3, h // 7)
    d.ellipse([x - r, base - h, x + r, base - h + 2 * r], fill=colour)
    d.polygon([(x - r - 3, base), (x + r + 3, base),
               (x + r - 1, base - h + 2 * r), (x - r + 1, base - h + 2 * r)],
              fill=colour)
    if fist:
        d.line([x + r + 1, base - h + 2 * r + 4, x + r + 9, base - h - 6],
               fill=colour, width=4)
        d.ellipse([x + r + 6, base - h - 11, x + r + 13, base - h - 4],
                  fill=colour)


def burst(d, cx, cy, r, colour):
    """Eight-point flash burst (explosion / impact flash)."""
    pts = []
    for i in range(16):
        ang = math.pi * i / 8.0
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=colour)


def waves(d, y0, colour, n=4):
    for k in range(n):
        y = y0 + k * 13
        off = 12 if k % 2 else 0
        for x in range(-10 + off, W, 52):
            d.arc([x, y - 5, x + 30, y + 5], start=0, end=180, fill=colour, width=2)


def trail(d, x0, y0, x1, y1, colour, width=3, dash=9, gap=7):
    """Dashed straight motion trail from (x0, y0) to (x1, y1)."""
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    t = 0.0
    while t < dist:
        t2 = min(t + dash, dist)
        d.line([x0 + ux * t, y0 + uy * t, x0 + ux * t2, y0 + uy * t2],
               fill=colour, width=width)
        t += dash + gap


def arc_trail(d, cx, cy, r, a0, a1, colour, width=3, steps=26):
    """Dashed curved motion trail along a circle arc."""
    for i in range(steps):
        t = i / float(steps)
        t2 = (i + 0.55) / float(steps)
        ang = a0 + (a1 - a0) * t
        ang2 = a0 + (a1 - a0) * t2
        d.line([cx + r * math.cos(ang), cy + r * math.sin(ang),
                cx + r * math.cos(ang2), cy + r * math.sin(ang2)],
               fill=colour, width=width)


def smoke(d, x, y, colour, n=5, rise=13, drift=7, r0=7, grow=3):
    """A rising smoke plume: stacked ellipses drifting sideways."""
    for i in range(n):
        r = r0 + i * grow
        cx, cy = x + i * drift, y - i * rise
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=colour)


def speed(d, x, y, colour, n=3, ln=20, gap=7, width=3):
    """Horizontal speed lines trailing to the left of (x, y)."""
    for i in range(n):
        yy = y + i * gap
        d.line([x - ln, yy, x, yy], fill=colour, width=width)


# ---------------------------------------------------------------- scenes

def scene_zaporizhzhia(d):
    # Night city under a missile strike: two dashed missile
    # trails streak down into flash bursts over the skyline,
    # smoke plumes rise from the rooftops.
    bands(d, [(120, "#1d2440"), (180, "#12172a")])
    for sx, sy in ((30, 30), (84, 18), (150, 34), (238, 20), (272, 44), (196, 12)):
        d.ellipse([sx, sy, sx + 3, sy + 3], fill="#aebadd")
    d.ellipse([258, 52, 282, 76], fill="#d8dce8")  # moon
    trail(d, 26, 6, 82, 64, "#f7b733", width=4)
    trail(d, 276, 10, 204, 52, "#f7b733", width=4)
    d.polygon([(82, 64), (74, 52), (90, 56)], fill="#fff3b0")
    d.polygon([(204, 52), (196, 40), (212, 44)], fill="#fff3b0")
    burst(d, 88, 70, 30, "#e8762c")
    burst(d, 94, 74, 16, "#f7b733")
    burst(d, 202, 56, 20, "#e8762c")
    burst(d, 204, 58, 10, "#ffd23f")
    x = 2
    seed = (26, 44, 34, 58, 30, 48, 38, 54, 28, 42)
    i = 0
    while x < W - 16:
        wdt = 20 + (i * 7) % 9
        hgt = seed[i % len(seed)]
        d.rectangle([x, 148 - hgt, x + wdt, 148], fill="#05070d")
        for wy in range(148 - hgt + 7, 140, 11):
            for wx in range(x + 4, x + wdt - 4, 9):
                if (wx * 3 + wy) % 5 == 0:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill="#f2c14e")
        x += wdt + 4
        i += 1
    d.rectangle([0, 148, W, H], fill="#05070d")
    smoke(d, 96, 108, "#3a4160", n=4, rise=11, drift=5, r0=6, grow=2)
    smoke(d, 214, 116, "#3a4160", n=3, rise=10, drift=5, r0=5, grow=2)


def scene_fort_hood(d):
    # Dusk over a barracks row and a water tower, and in front a
    # flag at HALF-MAST: the universal sign of a death mourned
    # on a post. The pole is dark timber, never a pale shaft
    # (a pale pole read as a stray white line in the bug round).
    bands(d, [(104, "#c98d54"), (128, "#a06a3c"), (180, "#5d4630")])
    d.ellipse([24, 58, 58, 92], fill="#f4d58a")  # low sun
    # water tower, left
    d.polygon([(52, 78), (92, 78), (86, 96), (58, 96)], fill="#3d2f22")
    for lx in (60, 82):
        d.line([lx, 96, lx - 4, 132], fill="#3d2f22", width=4)
        d.line([lx, 96, lx + 6, 132], fill="#3d2f22", width=4)
    # barracks row, centre-right
    d.rectangle([104, 96, 292, 134], fill="#4a3826")
    d.polygon([(98, 96), (298, 96), (282, 82), (114, 82)], fill="#2e2115")
    for wx in range(116, 284, 24):
        d.rectangle([wx, 108, wx + 12, 122], fill="#f7b733")
    d.rectangle([188, 116, 204, 134], fill="#241a10")
    # flagpole with the flag lowered to half-mast
    d.line([248, 62, 248, 142], fill="#241a10", width=4)
    d.rectangle([248, 92, 278, 110], fill="#e8e4da")
    for i, sy in enumerate((92, 97, 103, 108)):
        d.rectangle([248, sy, 278, sy + 2], fill="#b03a2e")
    d.rectangle([248, 92, 261, 101], fill="#20588a")


def scene_fujairah(d):
    # A laden tanker TARGETED off a mountain port: a drone
    # overhead holds a dashed sight-line on the deck while a
    # fast boat cuts across the foreground toward it.
    bands(d, [(92, "#8fc7c2"), (180, "#1f6f7a")])
    d.polygon([(0, 92), (70, 52), (140, 92)], fill="#5d7a72")
    d.polygon([(120, 92), (205, 44), (300, 92)], fill="#4c6a62")
    d.rectangle([16, 66, 24, 108], fill="#33555e")  # port crane
    d.line([20, 66, 58, 80], fill="#33555e", width=4)
    d.line([56, 80, 56, 94], fill="#33555e", width=3)
    # tanker hull
    d.polygon([(28, 116), (278, 116), (258, 140), (50, 140)], fill="#7a2e22")
    d.rectangle([28, 106, 278, 116], fill="#20242c")
    for tx in (52, 94, 136, 178):
        d.rectangle([tx, 88, tx + 34, 106], fill="#e8e4da")
        d.rectangle([tx, 88, tx + 34, 93], fill="#b9b2a2")
    d.rectangle([232, 62, 258, 106], fill="#f0ece0")  # bridge tower
    d.rectangle([238, 70, 252, 80], fill="#20588a")
    d.rectangle([242, 50, 248, 62], fill="#20242c")
    # drone overhead, sight-line dashed onto the deck (kept
    # low, inside the band the panel crop keeps)
    trail(d, 84, 58, 150, 100, "#c23b2e", width=2, dash=6, gap=5)
    d.rectangle([72, 48, 96, 58], fill="#20242c")
    for rx in (64, 98):
        d.ellipse([rx, 44, rx + 12, 52], outline="#20242c", width=3)
    d.ellipse([81, 58, 87, 64], fill="#c23b2e")
    # fast boat in the foreground, wake trailing behind it
    speed(d, 268, 138, "#bfe3e0", n=3, ln=26, gap=6, width=3)
    d.polygon([(238, 144), (282, 144), (272, 154), (246, 154)], fill="#e8e4da")
    d.rectangle([254, 134, 268, 144], fill="#39424e")
    waves(d, 156, "#4f96a0", 2)


def scene_reko_diq(d):
    # A desert MINE CAMP under attack: headframe and pit wheel,
    # a camp block with smoke pouring from its roof, a watch
    # post and the fence line running off.
    bands(d, [(96, "#e8b06a"), (180, "#c98f4e")])
    d.ellipse([238, 22, 272, 56], fill="#fff0c0")  # sun
    d.polygon([(0, 108), (86, 58), (168, 108)], fill="#8a5f43")
    d.polygon([(110, 108), (206, 48), (300, 108)], fill="#77503a")
    d.polygon([(150, 108), (228, 66), (300, 108)], fill="#96684a")
    d.rectangle([0, 108, W, H], fill="#d9a05c")
    # mine headframe: two legs, a crossbar and the pit wheel
    d.line([128, 132, 152, 66], fill="#3a2a1a", width=6)
    d.line([184, 132, 160, 66], fill="#3a2a1a", width=6)
    d.line([132, 108, 180, 108], fill="#3a2a1a", width=4)
    d.ellipse([146, 56, 170, 80], outline="#3a2a1a", width=4)
    d.line([158, 80, 158, 128], fill="#3a2a1a", width=3)
    # camp block with smoke pouring out of it
    d.rectangle([204, 106, 268, 132], fill="#6b4a2f")
    d.polygon([(198, 106), (274, 106), (262, 94), (210, 94)], fill="#4a3421")
    d.rectangle([222, 114, 234, 132], fill="#2e2115")
    d.rectangle([242, 114, 254, 124], fill="#f7d774")
    smoke(d, 236, 92, "#5d4630", n=5, rise=12, drift=8, r0=7, grow=3)
    smoke(d, 240, 88, "#8a6a48", n=4, rise=11, drift=9, r0=5, grow=2)
    # watch post
    d.rectangle([36, 84, 62, 110], fill="#4a3421")
    d.polygon([(30, 84), (68, 84), (49, 70)], fill="#2e2115")
    d.rectangle([43, 90, 55, 100], fill="#f7d774")
    for lx in (40, 58):
        d.line([lx, 110, lx, 128], fill="#4a3421", width=4)
    # fence line running to the right
    for fx in range(86, 292, 26):
        d.line([fx, 118, fx, 136], fill="#5d4630", width=3)
    d.line([86, 122, 292, 122], fill="#5d4630", width=2)
    d.line([86, 130, 292, 130], fill="#5d4630", width=2)


def scene_farasan(d):
    # A pier on posts at Red Sea sunset, a missile streak above.
    bands(d, [(100, "#c96a3b"), (180, "#5c3a4a")])
    d.ellipse([30, 40, 62, 72], fill="#ffd9a0")
    d.line([252, 26, 150, 66], fill="#f4efe4", width=4)
    d.line([262, 36, 168, 72], fill="#e8762c", width=3)
    burst(d, 142, 70, 13, "#ffd23f")
    d.rectangle([24, 104, 276, 112], fill="#241a20")
    for x in range(38, 268, 26):
        d.line([x, 112, x, 138], fill="#241a20", width=4)
    d.rectangle([206, 62, 214, 104], fill="#241a20")
    d.line([210, 62, 258, 82], fill="#241a20", width=4)
    d.rectangle([250, 82, 268, 96], fill="#3a2b33")
    waves(d, 142, "#8a5a6a", 3)


def scene_beirut(d):
    # A protest crowd: two rows of figures, fists in the air,
    # tilted placards and a flag over the rooftops at dusk.
    bands(d, [(96, "#5a4a72"), (180, "#332a44")])
    for bx, bw, bh in ((8, 34, 52), (52, 26, 66), (226, 30, 58), (262, 32, 44)):
        d.rectangle([bx, 118 - bh, bx + bw, 118], fill="#241d33")
        for wy in range(124 - bh, 112, 13):
            d.rectangle([bx + 6, wy, bx + 11, wy + 5], fill="#e8c547")
    d.rectangle([0, 118, W, H], fill="#241d33")
    for px, ph, tilt in ((96, 44, -6), (140, 52, 5), (188, 40, -4), (228, 48, 6)):
        d.line([px, 128, px + tilt // 2, 128 - ph], fill="#e8e3d5", width=3)
        d.polygon([(px + tilt // 2 - 14, 128 - ph - 15),
                   (px + tilt // 2 + 14, 128 - ph - 18),
                   (px + tilt // 2 + 13, 128 - ph - 2),
                   (px + tilt // 2 - 13, 128 - ph + 1)], fill="#e8e3d5")
    d.line([66, 128, 66, 84], fill="#e8e3d5", width=3)  # flag pole
    d.polygon([(66, 84), (94, 90), (66, 98)], fill="#3f7a4e")
    for i, fx in enumerate(range(46, 268, 22)):
        figure(d, fx, 148, 36 + (i % 3) * 5, "#0d0a14",
               fist=(i % 3 != 1))
    for i, fx in enumerate(range(64, 250, 30)):
        figure(d, fx, 134, 26, "#171126", fist=(i % 2 == 0))


def scene_banjul(d):
    # An election at a glance: a big ballot box, the ballot
    # dropping in on dashed motion lines, voters queueing.
    bands(d, [(110, "#f2d06b"), (180, "#2e7d46")])
    d.ellipse([252, 18, 284, 50], fill="#fff3b0")
    for i in range(8):
        ang = math.pi * i / 4.0
        x0 = 268 + int(24 * math.cos(ang))
        y0 = 34 + int(24 * math.sin(ang))
        x1 = 268 + int(31 * math.cos(ang))
        y1 = 34 + int(31 * math.sin(ang))
        d.line([x0, y0, x1, y1], fill="#fff3b0", width=3)
    d.polygon([(0, 110), (70, 84), (140, 110)], fill="#2a6b3e")
    d.polygon([(180, 110), (248, 88), (300, 110)], fill="#2a6b3e")
    d.rectangle([0, 110, W, H], fill="#27703f")
    # ballot box, centre, bigger than before
    d.rectangle([112, 90, 198, 152], fill="#e8e4da")
    d.rectangle([112, 90, 198, 103], fill="#a83232")
    d.rectangle([136, 94, 174, 99], fill="#20242c")
    # the ballot, dropping in with motion dashes under it
    d.polygon([(140, 52), (172, 52), (168, 86), (144, 86)], fill="#ffffff")
    d.polygon([(148, 62), (155, 70), (166, 56)], outline="#2e7d46", width=3)
    trail(d, 148, 92, 148, 100, "#ffffff", width=3, dash=4, gap=3)
    trail(d, 164, 92, 164, 100, "#ffffff", width=3, dash=4, gap=3)
    figure(d, 88, 154, 54, "#173d24")
    figure(d, 222, 154, 54, "#173d24")
    figure(d, 60, 150, 46, "#1d4d2d")
    figure(d, 250, 150, 46, "#1d4d2d")
    figure(d, 34, 146, 40, "#173d24")
    figure(d, 276, 146, 40, "#173d24")


def scene_south_china_sea(d):
    # A water-cannon attack: a grey patrol ship fires a triple
    # arc of water that bursts in spray on a white research
    # vessel's cabin.
    bands(d, [(88, "#7ec3e8"), (180, "#1d6ea5")])
    d.ellipse([20, 16, 48, 44], fill="#fff3b0")
    # patrol ship, back right, speed dashes at its stern
    d.polygon([(168, 96), (288, 96), (272, 114), (182, 114)], fill="#5a6672")
    d.rectangle([206, 74, 248, 96], fill="#6b7885")
    d.rectangle([220, 60, 234, 74], fill="#e8e8e8")
    speed(d, 296, 128, "#bfe0f2", n=3, ln=22, gap=6, width=3)
    # research vessel, front left
    d.polygon([(18, 122), (168, 122), (148, 144), (36, 144)], fill="#e8762c")
    d.rectangle([18, 112, 168, 122], fill="#f2efe6")
    d.rectangle([52, 88, 96, 112], fill="#f2efe6")
    d.rectangle([60, 94, 88, 102], fill="#20588a")
    d.ellipse([118, 66, 140, 84], fill="#f2efe6")  # dish
    d.line([129, 84, 129, 112], fill="#39424e", width=3)
    d.line([146, 112, 162, 84], fill="#39424e", width=4)  # A-frame
    d.line([162, 84, 162, 112], fill="#39424e", width=4)
    # the cannon's triple arc, bursting where it lands
    for off in (0, 6, 12):
        for t in range(13):
            fx = 204 - t * 8
            fy = 64 + off - int(32 * (1 - ((t / 12.0) - 0.42) ** 2 * 3.4))
            d.ellipse([fx, fy, fx + 6, fy + 6], fill="#eaf6ff")
    burst(d, 92, 92, 15, "#eaf6ff")
    burst(d, 92, 92, 8, "#ffffff")
    waves(d, 148, "#5aa7cf", 3)


def scene_woodlands(d):
    # The causeway between two shores and two flags: a straight
    # bridge-road over a turquoise strait, cars at speed on it.
    bands(d, [(96, "#a8d8d0"), (180, "#2a8a96")])
    d.polygon([(0, 96), (64, 96), (52, 122), (0, 122)], fill="#3f7a4e")
    d.polygon([(300, 96), (236, 96), (248, 122), (300, 122)], fill="#35704a")
    for bx, bw, bh in ((248, 16, 44), (270, 20, 56)):
        d.rectangle([bx, 96 - bh, bx + bw, 96], fill="#7a8a99")
    for tx in range(8, 52, 14):
        d.ellipse([tx, 74, tx + 16, 94], fill="#2f6b3e")
    d.rectangle([0, 108, W, 120], fill="#39424e")  # deck
    d.rectangle([0, 106, W, 109], fill="#e8e4da")
    # two border flags over the deck: red-over-white on the left
    # shore, a striped flag with a blue canton on the right
    d.line([16, 106, 16, 74], fill="#39424e", width=3)
    d.rectangle([16, 74, 40, 82], fill="#c23b2e")
    d.rectangle([16, 82, 40, 90], fill="#f4efe4")
    d.line([284, 106, 284, 74], fill="#39424e", width=3)
    d.rectangle([260, 74, 284, 90], fill="#f4efe4")
    for i, sy in enumerate((74, 79, 85)):
        d.rectangle([260, sy, 284, sy + 2], fill="#c23b2e")
    d.rectangle([260, 74, 271, 82], fill="#20588a")
    d.ellipse([263, 76, 267, 80], fill="#f2c14e")
    for cx, col in ((52, "#c23b2e"), (128, "#e8e4da"), (206, "#20588a"), (258, "#f2c14e")):
        speed(d, cx - 4, 98, "#dff2ee", n=2, ln=14, gap=6, width=2)
        d.rectangle([cx, 96, cx + 26, 107], fill=col)
        d.ellipse([cx + 3, 105, cx + 10, 112], fill="#14181e")
        d.ellipse([cx + 17, 105, cx + 24, 112], fill="#14181e")
    waves(d, 132, "#5db3bd", 3)


def scene_asuncion(d):
    # A river at record level: the water has climbed the gauge
    # pole to its red band and laps at the steps of the house
    # on the bank.
    bands(d, [(92, "#bcd9ea"), (180, "#2a6ea5")])
    d.polygon([(0, 92), (110, 92), (84, 122), (0, 122)], fill="#4a7a44")
    d.rectangle([20, 62, 58, 92], fill="#e8e4da")
    d.polygon([(14, 62), (64, 62), (39, 46)], fill="#a83232")
    d.rectangle([34, 74, 44, 92], fill="#5d4630")
    # stepped levee into the water
    for i, sx in enumerate((150, 178, 206)):
        d.rectangle([sx, 104 + i * 14, sx + 66, 118 + i * 14], fill="#8a8578")
    # water lapping high: a bright band over the bank and steps
    d.rectangle([0, 116, W, 124], fill="#3d84b8")
    # gauge pole with tick marks and a heavy red waterline band
    d.rectangle([252, 58, 260, 158], fill="#e8e4da")
    for gy in range(66, 152, 12):
        d.line([252, gy, 246 if (gy // 12) % 2 else 238, gy], fill="#a83232", width=3)
    d.rectangle([236, 112, 262, 122], fill="#c23b2e")
    # boat riding high on the flood
    d.polygon([(96, 132), (156, 132), (144, 146), (106, 146)], fill="#7a3b2e")
    d.rectangle([118, 118, 136, 132], fill="#e8e4da")
    speed(d, 92, 140, "#bcd9ea", n=2, ln=16, gap=6, width=2)
    waves(d, 152, "#5a97c4", 2)


def scene_pitch(d):
    # A goal being scored: the ball flies on a dashed arc into
    # the top corner of a big goal frame under floodlights.
    bands(d, [(70, "#17351c"), (180, "#2c6b34")])
    for i in range(5):
        if i % 2 == 0:
            d.rectangle([i * 60, 70, i * 60 + 60, H], fill="#2c6b34")
        else:
            d.rectangle([i * 60, 70, i * 60 + 60, H], fill="#35803f")
    for px in (28, 262):
        d.line([px, 66, px, 22], fill="#c9c9c9", width=4)
        d.rectangle([px - 12, 12, px + 12, 24], fill="#f4efe4")
    # goal frame, centre
    d.rectangle([96, 66, 204, 132], outline="#f4efe4", width=5)
    for gx in range(108, 200, 16):
        d.line([gx, 66, gx, 132], fill="#9fc4a5", width=1)
    for gy in range(78, 130, 13):
        d.line([96, gy, 204, gy], fill="#9fc4a5", width=1)
    d.rectangle([126, 132, 174, 146], outline="#f4efe4", width=3)
    # the shot: a dashed arc from the lower left into the goal
    arc_trail(d, 96, 196, 118, -1.25, -0.35, "#f4efe4", width=4, steps=22)
    d.ellipse([168, 82, 190, 104], fill="#f4efe4")  # ball, top corner
    d.polygon([(175, 88), (183, 88), (179, 96)], fill="#20242c")


def scene_brussels(d):
    # A coalition recalled to the hall: a columned government
    # building under a pale disc, a waving starred flag flying
    # in front of it.
    bands(d, [(100, "#b9c9d6"), (180, "#6b7885")])
    d.ellipse([196, 16, 244, 64], fill="#e8eef2")  # pale disc
    d.rectangle([52, 84, 248, 140], fill="#d9d2c0")
    d.polygon([(40, 84), (260, 84), (150, 54)], fill="#8a8578")
    d.ellipse([140, 60, 160, 76], fill="#b9c9d6")
    for cx in range(66, 240, 28):
        d.rectangle([cx, 92, cx + 12, 140], fill="#f0ece0")
    d.rectangle([52, 136, 248, 144], fill="#8a8578")
    d.rectangle([44, 144, 256, 150], fill="#7a7568")  # steps
    d.rectangle([138, 112, 162, 140], fill="#4a4238")
    # flag on a pole in front, drawn waving
    d.line([272, 44, 272, 150], fill="#39424e", width=3)
    d.polygon([(272, 44), (300, 48), (300, 66), (272, 72)], fill="#20588a")
    for i in range(8):
        ang = 2 * math.pi * i / 8.0
        sx = 286 + int(8 * math.cos(ang))
        sy = 57 + int(7 * math.sin(ang))
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill="#f2c14e")


def scene_doha_mi6(d):
    # An AI warning: a signal tower broadcasting rings on the
    # left, and on the right a robot head built from circuit
    # traces - the "AI" of the headline, readable at a glance.
    bands(d, [(120, "#0f2e3a"), (180, "#0a1e28")])
    d.polygon([(96, 150), (106, 66), (128, 40), (150, 66), (160, 150)],
              fill="#175263")
    for wy in range(70, 142, 14):
        d.rectangle([114, wy, 142, wy + 6], fill="#7fe0d4")
    for r in (20, 34, 48):
        d.arc([128 - r, 56 - r, 128 + r, 56 + r], start=-60, end=120,
              fill="#7fe0d4", width=4)
    d.ellipse([124, 52, 132, 60], fill="#ffd23f")
    for nx, ny in ((30, 58), (48, 96), (26, 126), (168, 132)):
        d.ellipse([nx - 5, ny - 5, nx + 5, ny + 5], fill="#7fe0d4")
    d.line([35, 62, 44, 90], fill="#2a7a8c", width=2)
    d.line([31, 120, 44, 101], fill="#2a7a8c", width=2)
    # robot head, right: rounded shell, antenna, lit eyes,
    # circuit traces running down into the ground line
    d.line([240, 44, 240, 26], fill="#7fe0d4", width=4)
    d.ellipse([235, 16, 245, 26], fill="#ffd23f")
    d.rounded_rectangle([192, 44, 288, 138], radius=18, outline="#7fe0d4", width=5)
    d.ellipse([216, 76, 230, 90], fill="#ffd23f")
    d.ellipse([250, 76, 264, 90], fill="#ffd23f")
    d.line([222, 116, 258, 116], fill="#7fe0d4", width=4)
    for gx in (232, 240, 248):
        d.line([gx, 108, gx, 124], fill="#7fe0d4", width=3)
    d.line([206, 56, 206, 96], fill="#2a7a8c", width=2)
    d.line([274, 56, 274, 96], fill="#2a7a8c", width=2)
    d.ellipse([202, 96, 210, 104], fill="#7fe0d4")
    d.ellipse([270, 96, 278, 104], fill="#7fe0d4")
    d.rectangle([0, 150, W, H], fill="#07161d")


def scene_hormuz(d):
    # A jet downed over a strait: one jet crosses high with its
    # contrail; on the right a dashed falling arc and a smoke
    # plume plunge into the sea between the headlands.
    bands(d, [(100, "#c2452e"), (180, "#5c2e4a")])
    d.ellipse([126, 62, 174, 110], fill="#ffd23f")
    d.rectangle([0, 100, W, H], fill="#7a3049")
    d.polygon([(0, 96), (96, 96), (58, 150), (0, 150)], fill="#33202b")
    d.polygon([(300, 96), (204, 96), (242, 150), (300, 150)], fill="#33202b")
    d.polygon([(104, 44), (172, 36), (202, 44), (172, 52), (104, 52)],
              fill="#140d12")  # jet body
    d.polygon([(156, 36), (144, 20), (162, 20), (174, 36)], fill="#140d12")
    d.polygon([(112, 52), (96, 62), (118, 60)], fill="#140d12")
    d.line([52, 58, 100, 48], fill="#f4efe4", width=3)  # contrail
    d.line([40, 68, 98, 54], fill="#e8a58a", width=2)
    # the fall: dashed arc, smoke along it, a burst on the sea
    arc_trail(d, 168, 128, 118, -0.9, -0.12, "#f4efe4", width=3, steps=18)
    smoke(d, 252, 66, "#4a2438", n=4, rise=-12, drift=6, r0=5, grow=2)
    d.polygon([(238, 84), (250, 78), (246, 92)], fill="#140d12")
    burst(d, 282, 138, 14, "#ffd23f")
    burst(d, 282, 138, 8, "#f4efe4")
    waves(d, 146, "#a55a72", 2)


BUILDERS = {
    1: scene_zaporizhzhia, 2: scene_reko_diq, 3: scene_farasan,
    4: scene_fujairah, 5: scene_beirut, 6: scene_banjul,
    7: scene_south_china_sea, 10: scene_woodlands, 11: scene_asuncion,
    12: scene_pitch, 14: scene_brussels, 18: scene_doha_mi6,
    22: scene_hormuz, 39: scene_fort_hood,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for sid in sorted(BUILDERS):
        img = Image.new("RGB", (W, H), "#20242c")
        d = ImageDraw.Draw(img)
        BUILDERS[sid](d)
        img.save(os.path.join(OUT, "scene-%02d.png" % sid))
    print("drew", len(BUILDERS), "scenes into", OUT)


if __name__ == "__main__":
    main()
