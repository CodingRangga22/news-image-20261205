#!/usr/bin/env python3
"""Code-drawn flat illustrations for the 5 December 2026 edition.

Each card art is a simple symbolic scene drawn with PIL at 1000x500:
no text, no photographs, no depiction of identifiable real people.
The scenes only cue the story's setting or object; every fact is
carried by the card's headline and support line in compose.py.
"""
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
W, H = 1000, 500

SKY = (222, 226, 214)
GROUND = (168, 160, 132)
DARK = (35, 40, 48)
BLUE = (54, 92, 140)
TEAL = (38, 118, 118)
RED = (178, 34, 34)
GOLD = (214, 164, 62)
GREEN = (64, 122, 72)
GREY = (120, 118, 108)
WHITE = (246, 242, 230)


def base(sky=SKY, ground=GROUND):
    img = Image.new("RGB", (W, H), sky)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 340, W, H], fill=ground)
    return img, d


def sun(d, x=830, y=80, r=46):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD)


def building(d, x, y, w, h, fill=DARK):
    d.rectangle([x, y - h, x + w, y], fill=fill)
    for wy in range(y - h + 18, y - 14, 34):
        for wx in range(x + 12, x + w - 10, 30):
            d.rectangle([wx, wy, wx + 13, wy + 16], fill=(240, 220, 150))


def mine(d):
    img, dr = base()
    sun(dr)
    dr.polygon([(80, 340), (360, 150), (640, 340)], fill=(128, 116, 92))
    dr.polygon([(560, 340), (790, 190), (980, 340)], fill=(146, 132, 102))
    dr.rectangle([430, 250, 700, 340], fill=DARK)
    dr.rectangle([500, 205, 630, 250], fill=GREY)
    for x in (455, 665):
        dr.ellipse([x - 32, 318, x + 32, 382], fill=(25, 25, 25))
    dr.polygon([(120, 340), (210, 250), (300, 340)], fill=RED)
    return img


def forum(d):
    img, dr = base(sky=(206, 216, 224), ground=(188, 178, 150))
    for x in (90, 300, 510, 720):
        building(dr, x, 340, 130, 210)
    dr.ellipse([330, 120, 670, 300], outline=TEAL, width=14)
    dr.ellipse([455, 165, 545, 255], fill=GOLD)
    return img


def speech(d):
    img, dr = base(sky=(214, 220, 210), ground=(176, 168, 140))
    dr.rectangle([390, 130, 610, 340], fill=DARK)
    dr.polygon([(360, 130), (640, 130), (610, 82), (390, 82)], fill=RED)
    for x in (150, 800):
        dr.polygon([(x, 340), (x + 26, 190), (x + 52, 340)], fill=TEAL)
        dr.rectangle([x + 20, 190, x + 32, 250], fill=GOLD)
    dr.rectangle([470, 250, 530, 340], fill=BLUE)
    return img


def ai_warning(d):
    img, dr = base(sky=(196, 208, 220), ground=(160, 158, 142))
    dr.rounded_rectangle([300, 70, 700, 330], radius=36, fill=DARK)
    for x in (370, 470, 570):
        dr.ellipse([x, 130, x + 42, 172], fill=(120, 220, 220))
    dr.rectangle([350, 235, 650, 262], fill=GOLD)
    dr.polygon([(500, 18), (448, 92), (552, 92)], fill=RED)
    dr.rectangle([494, 42, 506, 66], fill=WHITE)
    dr.ellipse([495, 72, 505, 82], fill=WHITE)
    return img


def handshake(d):
    img, dr = base(sky=(220, 214, 196), ground=(178, 164, 132))
    dr.rectangle([120, 90, 300, 340], fill=GREEN)
    dr.rectangle([700, 90, 880, 340], fill=(198, 42, 52))
    dr.rectangle([130, 100, 290, 330], fill=(240, 238, 228))
    dr.ellipse([410, 170, 590, 350], fill=GOLD)
    dr.polygon([(250, 330), (470, 250), (520, 300), (330, 370)], fill=DARK)
    dr.polygon([(750, 330), (530, 250), (480, 300), (670, 370)], fill=DARK)
    return img


def missile_coast(d):
    img, dr = base(sky=(204, 216, 226), ground=(74, 116, 148))
    dr.rectangle([0, 340, W, H], fill=(74, 116, 148))
    dr.polygon([(0, 340), (360, 340), (300, 430), (0, 430)], fill=(188, 176, 140))
    dr.rectangle([90, 250, 330, 340], fill=DARK)
    dr.polygon([(560, 90), (760, 170), (735, 200), (545, 130)], fill=GREY)
    dr.polygon([(545, 130), (500, 110), (560, 90)], fill=RED)
    return img


def convoy(d):
    img, dr = base(sky=(210, 216, 204), ground=(150, 142, 120))
    dr.rectangle([0, 300, W, 360], fill=(104, 102, 96))
    for x in (120, 430, 720):
        dr.rectangle([x, 235, x + 190, 305], fill=DARK)
        dr.rectangle([x + 28, 205, x + 150, 238], fill=BLUE)
        dr.ellipse([x + 28, 288, x + 72, 332], fill=(20, 20, 20))
        dr.ellipse([x + 122, 288, x + 166, 332], fill=(20, 20, 20))
    dr.polygon([(60, 120), (180, 60), (300, 120)], outline=RED, width=10)
    return img


def tanker(d):
    img, dr = base(sky=(198, 214, 226), ground=(58, 104, 142))
    dr.rectangle([0, 330, W, H], fill=(58, 104, 142))
    dr.polygon([(140, 320), (860, 320), (790, 390), (220, 390)], fill=(44, 48, 54))
    dr.rectangle([250, 255, 700, 320], fill=RED)
    dr.rectangle([610, 195, 700, 255], fill=DARK)
    dr.rectangle([640, 155, 668, 195], fill=GREY)
    for x in (300, 390, 480):
        dr.ellipse([x, 278, x + 54, 306], fill=GOLD)
    return img


def jet_claim(d):
    img, dr = base(sky=(188, 200, 216), ground=(150, 146, 126))
    dr.polygon([(220, 300), (500, 140), (800, 300), (650, 300), (500, 220), (350, 300)], fill=DARK)
    dr.polygon([(500, 140), (560, 70), (620, 140)], fill=GREY)
    dr.ellipse([700, 90, 820, 210], outline=RED, width=16)
    dr.line([725, 185, 795, 115], fill=RED, width=16)
    return img


def rain_camps(d):
    img, dr = base(sky=(166, 180, 196), ground=(104, 124, 132))
    for x in range(60, 980, 90):
        dr.line([x, 20, x - 36, 130], fill=(230, 238, 246), width=6)
    for x in (90, 360, 630):
        dr.polygon([(x, 330), (x + 110, 215), (x + 220, 330)], fill=(226, 220, 198))
        dr.polygon([(x + 88, 330), (x + 110, 260), (x + 132, 330)], fill=DARK)
    dr.rectangle([0, 395, W, H], fill=(70, 108, 138))
    return img


def protest(d):
    img, dr = base(sky=(216, 208, 188), ground=(172, 160, 132))
    for x in (70, 760):
        building(dr, x, 340, 150, 230)
    for x in range(190, 790, 74):
        dr.ellipse([x, 250, x + 38, 288], fill=(196, 156, 116))
        dr.rectangle([x + 6, 288, x + 32, 345], fill=DARK)
    dr.rectangle([330, 150, 670, 205], fill=RED)
    return img


def palace(d):
    img, dr = base(sky=(214, 220, 224), ground=(182, 170, 142))
    dr.rectangle([250, 170, 750, 340], fill=(232, 226, 204))
    dr.polygon([(220, 170), (780, 170), (690, 105), (310, 105)], fill=DARK)
    for x in (300, 430, 560):
        dr.rectangle([x, 230, x + 70, 340], fill=BLUE)
    dr.rectangle([472, 255, 528, 340], fill=RED)
    return img


def army_report(d):
    img, dr = base()
    dr.polygon([(70, 340), (300, 170), (520, 340)], fill=(132, 120, 94))
    dr.rectangle([620, 130, 900, 330], fill=(236, 230, 210))
    for y in (170, 220, 270):
        dr.line([650, y, 870, y], fill=GREY, width=10)
    dr.polygon([(650, 70), (700, 120), (650, 170)], fill=RED)
    dr.rectangle([690, 70, 700, 190], fill=DARK)
    return img


def conference_sea(d):
    img, dr = base(sky=(202, 216, 222), ground=(70, 112, 140))
    dr.rectangle([0, 330, W, H], fill=(70, 112, 140))
    dr.rectangle([180, 150, 820, 330], fill=(234, 228, 206))
    dr.polygon([(150, 150), (850, 150), (760, 92), (240, 92)], fill=TEAL)
    for x in (250, 390, 530, 670):
        dr.rectangle([x, 205, x + 70, 330], fill=BLUE)
    return img


def force_shield(d):
    img, dr = base(sky=(204, 214, 220), ground=(170, 160, 134))
    dr.polygon([(500, 55), (690, 120), (690, 300), (500, 420), (310, 300), (310, 120)], fill=TEAL)
    dr.polygon([(500, 100), (635, 148), (635, 285), (500, 365), (365, 285), (365, 148)], fill=(232, 226, 204))
    dr.ellipse([455, 190, 545, 280], fill=GOLD)
    return img


def rubble(d):
    img, dr = base(sky=(196, 198, 192), ground=(142, 134, 116))
    for pts in ([(80, 340), (250, 230), (420, 340)], [(360, 340), (540, 210), (720, 340)], [(640, 340), (800, 240), (950, 340)]):
        dr.polygon(pts, fill=GREY)
    dr.rectangle([430, 285, 620, 330], fill=(150, 96, 52))
    dr.line([450, 285, 600, 245], fill=DARK, width=12)
    dr.line([600, 245, 600, 330], fill=DARK, width=12)
    return img


def election(d):
    img, dr = base(sky=(216, 220, 206), ground=(178, 168, 138))
    dr.rectangle([300, 120, 700, 360], fill=(238, 234, 218))
    dr.rectangle([300, 120, 700, 165], fill=TEAL)
    dr.ellipse([455, 205, 545, 295], outline=RED, width=14)
    dr.line([478, 250, 505, 278], fill=RED, width=12)
    dr.line([505, 278, 545, 222], fill=RED, width=12)
    for x in (120, 800):
        dr.rectangle([x, 190, x + 70, 340], fill=DARK)
    return img


def missiles_city(d):
    img, dr = base(sky=(172, 182, 198), ground=(148, 142, 124))
    for x in (60, 250, 450, 650, 830):
        building(dr, x, 340, 130, 190 + (x % 3) * 28)
    for x, y in ((180, 90), (430, 60), (690, 100)):
        dr.polygon([(x, y), (x + 150, y + 60), (x + 135, y + 88), (x - 10, y + 30)], fill=GREY)
        dr.polygon([(x - 10, y + 30), (x - 60, y + 5), (x, y)], fill=RED)
    return img


SCENES = {
    "reko-diq-attack": mine,
    "doha-forum-dialogue": forum,
    "araghchi-doha": speech,
    "mi6-ai-warning": ai_warning,
    "saudi-iran-fms": handshake,
    "farasan-houthi-missile": missile_coast,
    "saudi-coalition-yemen": convoy,
    "tanker-attack-uae": tanker,
    "iran-f16-claim": jet_claim,
    "gaza-rain-camps": rain_camps,
    "beirut-hezbollah-protests": protest,
    "syria-israel-deal": palace,
    "yemen-army-operations": army_report,
    "red-sea-conference": conference_sea,
    "gaza-international-force": force_shield,
    "gaza-rubble-metal": rubble,
    "gambia-election": election,
    "kyiv-russian-strikes": missiles_city,
}

for sid, fn in SCENES.items():
    img = fn(ImageDraw.Draw(Image.new("RGB", (W, H)))) if False else None

def render():
    for sid, fn in SCENES.items():
        # Each scene function takes a Draw on a fresh base via a shim:
        # simpler: scene functions build their own canvas through base()
        # only when called with a draw bound to a throwaway image is not
        # possible, so they are re-run below through their own logic.
        pass

if __name__ == "__main__":
    # Scene functions above each create their canvas from a Draw object
    # passed in; to keep them simple they expect `d` to be a Draw whose
    # image is fresh. We instead call them with a Draw on a new image
    # and keep that image.
    for sid, fn in SCENES.items():
        canvas = Image.new("RGB", (W, H), SKY)
        dr = ImageDraw.Draw(canvas)
        out = fn(dr)
        out.save(os.path.join(OUT, "img-%s.png" % sid))
    print("wrote", len(SCENES), "illustrations")
