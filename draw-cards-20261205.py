#!/usr/bin/env python3
"""Scene illustrator for news-image-20261205.

Every illustration used by compose.py is drawn here, procedurally,
with PIL primitives only: skyline silhouettes, sea and ships, aircraft,
ballot boxes, rivers and sport pitches. No external assets, no text
inside the artwork. Output is deterministic: same code, same PNGs.
"""
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
W, H = 300, 180

PALETTES = {
    1: ("#2b3446", "#c96a3b"),
    2: ("#3a4a3f", "#d9a441"),
    3: ("#274b5c", "#e0b64f"),
    4: ("#1f4d5a", "#e07b39"),
    5: ("#40364f", "#d9c25a"),
    6: ("#2e5d43", "#e8c547"),
    7: ("#1d4e6b", "#f0f0e8"),
    8: ("#35586b", "#ffffff"),
    9: ("#3c4a63", "#f2e6c9"),
    10: ("#2a5d5d", "#ffd97a"),
    11: ("#2f5d8a", "#7fc4e8"),
    12: ("#274e2d", "#ffffff"),
    13: ("#274e2d", "#d9d9d9"),
    14: ("#4a3f5c", "#e8dcc0"),
    15: ("#5c4a2f", "#ffe9a8"),
}


def sky(d, top, horizon):
    d.rectangle([0, 0, W, H], fill=top)
    d.rectangle([0, horizon, W, H], fill="#20242c")


def skyline(d, color, base, seed):
    x = 4
    i = 0
    while x < W - 18:
        w = 16 + ((seed * (i + 3)) % 22)
        h = 34 + ((seed * (i + 7)) % 58)
        d.rectangle([x, base - h, x + w, base], fill=color)
        x += w + 5
        i += 1


def scene_city(d, accent):
    sky(d, "#33405a", 128)
    skyline(d, "#171c26", 132, 13)
    d.ellipse([196, 26, 226, 56], fill=accent)
    d.polygon([(60, 132), (96, 84), (132, 132)], fill="#10141c")
    d.rectangle([88, 96, 104, 132], fill=accent)


def scene_desert(d, accent):
    sky(d, "#6b5a35", 120)
    d.polygon([(0, 140), (90, 92), (180, 140)], fill="#4a3d22")
    d.polygon([(120, 140), (215, 84), (300, 140)], fill="#57482a")
    d.rectangle([36, 118, 120, 130], fill=accent)
    d.rectangle([52, 102, 66, 118], fill="#20242c")


def scene_sea_ship(d, accent, big=False):
    sky(d, "#27506b", 104)
    d.rectangle([0, 104, W, H], fill="#17394f")
    for k in range(5):
        y = 118 + k * 12
        d.line([10 + k * 7, y, 120 + k * 9, y], fill="#3f708f", width=2)
    d.polygon([(70, 116), (230, 116), (208, 138), (92, 138)], fill="#141a21")
    d.rectangle([128, 88, 176, 116], fill=accent)
    d.rectangle([146, 70, 162, 88], fill="#e8e8e8")
    if big:
        d.rectangle([96, 100, 118, 116], fill="#e8e8e8")


def scene_speech(d, accent):
    sky(d, "#3c3654", 150)
    d.rectangle([110, 96, 190, 150], fill="#20242c")
    d.ellipse([136, 48, 164, 76], fill=accent)
    d.rectangle([146, 76, 154, 96], fill="#20242c")
    for px in (52, 84, 216, 248):
        d.ellipse([px, 118, px + 18, 136], fill="#59617a")
        d.rectangle([px + 2, 136, px + 16, 152], fill="#59617a")


def scene_ballot(d, accent):
    sky(d, "#2e5d43", 150)
    d.rectangle([96, 78, 204, 140], fill="#e8e8e8")
    d.rectangle([96, 78, 204, 94], fill=accent)
    d.rectangle([132, 52, 168, 80], fill="#ffffff")
    d.polygon([(140, 60), (150, 72), (166, 54)], outline="#2e5d43", width=4)


def scene_plane(d, accent):
    sky(d, "#35586b", 132)
    d.rectangle([0, 132, W, H], fill="#4c4c44")
    d.line([0, 156, W, 156], fill="#e8e8e8", width=3)
    d.polygon([(60, 104), (196, 104), (236, 88), (244, 104), (196, 118), (84, 118)], fill=accent)
    d.polygon([(120, 104), (104, 76), (128, 76), (146, 104)], fill="#d9d9d9")
    d.polygon([(120, 112), (104, 134), (128, 134), (146, 112)], fill="#d9d9d9")


def scene_bridge(d, accent):
    sky(d, "#2a5d5d", 118)
    d.rectangle([0, 118, W, H], fill="#173f4f")
    d.line([0, 96, W, 96], fill=accent, width=6)
    for x in range(20, W, 40):
        d.line([x, 60, x, 96], fill="#c9c9c9", width=3)
    d.line([0, 60, W, 60], fill="#c9c9c9", width=3)


def scene_river(d, accent):
    sky(d, "#2f5d8a", 96)
    d.rectangle([0, 96, W, H], fill="#2a6ea5")
    d.polygon([(0, 96), (90, 70), (150, 96)], fill="#3f6b3a")
    d.polygon([(170, 96), (240, 64), (300, 96)], fill="#355e33")
    d.rectangle([196, 108, 236, 124], fill=accent)
    d.polygon([(196, 108), (216, 96), (236, 108)], fill="#7a3b2e")


def scene_pitch(d, accent):
    d.rectangle([0, 0, W, H], fill="#274e2d")
    d.rectangle([14, 14, W - 14, H - 14], outline="#e8e8e8", width=3)
    d.line([W // 2, 14, W // 2, H - 14], fill="#e8e8e8", width=3)
    d.ellipse([W // 2 - 26, H // 2 - 26, W // 2 + 26, H // 2 + 26], outline="#e8e8e8", width=3)
    d.ellipse([W // 2 - 9, H // 2 - 9, W // 2 + 9, H // 2 + 9], fill=accent)


def scene_hall(d, accent):
    sky(d, "#4a3f5c", 140)
    d.rectangle([60, 60, 240, 140], fill="#2c2738")
    d.polygon([(48, 60), (252, 60), (150, 28)], fill=accent)
    for x in range(78, 230, 30):
        d.rectangle([x, 84, x + 12, 140], fill="#c9bfa5")


def scene_medal(d, accent):
    sky(d, "#5c4a2f", 150)
    d.polygon([(128, 20), (150, 66), (172, 20)], fill="#a33b3b")
    d.polygon([(150, 20), (150, 66)], fill="#3b5aa3", width=6)
    d.ellipse([112, 62, 188, 138], fill=accent)
    d.ellipse([126, 76, 174, 124], outline="#8a6d1f", width=4)


BUILDERS = {
    1: scene_city, 2: scene_desert, 3: scene_sea_ship, 4: scene_sea_ship,
    5: scene_speech, 6: scene_ballot, 7: scene_sea_ship, 8: scene_plane,
    9: scene_plane, 10: scene_bridge, 11: scene_river, 12: scene_pitch,
    13: scene_pitch, 14: scene_hall, 15: scene_medal,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for sid in range(1, 16):
        top, accent = PALETTES[sid]
        img = Image.new("RGB", (W, H), top)
        d = ImageDraw.Draw(img)
        BUILDERS[sid](d, accent)
        img.save(os.path.join(OUT, "scene-%02d.png" % sid))
    print("drew", len(BUILDERS), "scenes into", OUT)


if __name__ == "__main__":
    main()
