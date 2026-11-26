#!/usr/bin/env python3
"""Render the one-page newspaper image for news-image-20261125 (b100, NUMBERS).

Build-time only: requires Pillow. The graded entry point is main.py
(stdlib-only), which just copies the pre-rendered entry.png.
Run:  python3 gen.py   -> writes entry.png (1024x1024, < 1 MiB).
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 16
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
TEAL = (13, 110, 110)
GOLD = (176, 132, 20)
GREY = (90, 88, 80)
LIGHT = (232, 227, 214)
CERT_C = (27, 120, 55)
CERT_R = (176, 132, 20)
CERT_CL = (185, 28, 28)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    """Greedy wrap; raises if a single word is wider than max_w."""
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(wd, font=fnt) > max_w:
                raise ValueError("word too wide: %r" % wd)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, fnt, max_w, max_lines, where):
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        raise ValueError("overflow at %s: %r -> %d lines" % (where, text, len(lines)))
    return lines


# ---------------------------------------------------------------- data
# cert: C = confirmed, R = reported, CL = claim (single source, unverified)
NUMBERS = [
    ("-6.16%", "KOSPI FALLS IN SEOUL"),
    ("20%", "NEW US TARIFF ON CHINA"),
    ("76", "HOSTAGES FREED IN CARTAGENA"),
    ("31", "KILLED IN CAIRO TANKER FIRE"),
    ("9,500", "LBS OF EXPLOSIVE, IOWA"),
    ("$740M", "AUSTRALIA AID, SOLOMONS"),
]

HEROES = [
    {"badge": "20%", "cert": "C", "scene": "port",
     "title": "TRUMP HITS 14 PARTNERS WITH NEW TARIFFS",
     "deck": "China faces 20%, EU 15%, Vietnam 20%; duties could start in January.",
     "why": "WHY IT MATTERS: The biggest US trade salvo since February — prices, allies and markets all move."},
    {"badge": "-6.16%", "cert": "C", "scene": "chart",
     "title": "KOSPI CRASHES 6.16% AS AI FEARS SPREAD",
     "deck": "Samsung -9.87%, SK Hynix -11.05%; Kospi falls 308.52 to 4,697.51.",
     "why": "WHY IT MATTERS: One day wiped out the whole 6% rebound from Nvidia relief."},
    {"badge": "1ST", "cert": "C", "scene": "rocket",
     "title": "FIRST FOREIGN ASTRONAUT BOARDS TIANGONG",
     "deck": "Pakistan's Muhammad Zeeshan Ali, 40, docks with Shenzhou-24 after a 3.5-hour flight.",
     "why": "WHY IT MATTERS: China opens its space station to the world — a first for Tiangong."},
]

CARDS = [
    {"badge": "4 DEAD", "cert": "C", "scene": "blast", "region": "Middle East",
     "title": "ISRAEL KILLS SENIOR HAMAS SECURITY CHIEF",
     "sub": "Abuelouf, wife, two daughters die."},
    {"badge": "31 DEAD", "cert": "C", "scene": "fire", "region": "Africa",
     "title": "FUEL TANKER FIRE ENGULFS CAIRO RING ROAD",
     "sub": "27 vehicles burn; 39 ambulances in."},
    {"badge": "76 FREED", "cert": "C", "scene": "rescue", "region": "South America",
     "title": "ALL 76 HOSTAGES FREED IN CARTAGENA RAID",
     "sub": "Dawn storm ends 18-hour siege."},
    {"badge": "9 DEAD", "cert": "C", "scene": "mine", "region": "Southeast Asia",
     "title": "FLOODED GOLD MINE TRAPS 26 IN BOGOR",
     "sub": "17 still missing in 100-m shaft."},
    {"badge": "$740M", "cert": "C", "scene": "pact", "region": "Oceania",
     "title": "AUSTRALIA SIGNS $740M SOLOMONS PACT",
     "sub": "Canberra is primary security partner."},
    {"badge": "9,500 LBS", "cert": "C", "scene": "blast", "region": "North America",
     "title": "ARMY BLOWS UP 5 TONS OF TOXIC EXPLOSIVE",
     "sub": "Entire US lead azide stockpile gone."},
    {"badge": "90 DAYS", "cert": "C", "scene": "plane", "region": "Europe",
     "title": "ABREGO GARCIA LANDS FREE IN MADRID",
     "sub": "Enters Spain on 90-day tourist visa."},    {"badge": "-3.9%", "cert": "C", "scene": "chart", "region": "North America",
     "title": "S&P PUTS NVIDIA ON DOWNGRADE WATCH",
     "sub": "Shares close $149.30 after turmoil."},
    {"badge": "100TH", "cert": "C", "scene": "balloon", "region": "North America",
     "title": "MACY'S PARADE DELAYED BY STORM",
     "sub": "First weather delay in 100 years."},
    {"badge": "19 DEAD", "cert": "R", "scene": "drone", "region": "Africa",
     "title": "RSF DRONE STRIKES REPORTED IN BLUE NILE",
     "sub": "19 killed, 20 hurt; reported 25 Nov."},
]

# 37 ALSO items: (text, cert, region)
ALSO = [
    ("EU tariff capped at 15%", "C", "Europe"),
    ("Vietnam 20%, or 35% if talks fail", "C", "Southeast Asia"),
    ("India 17%, or 25% if talks fail", "C", "South Asia"),
    ("Indonesia, Malaysia, Thailand at 18%", "C", "Southeast Asia"),
    ("Singapore lowest of the 14 at 10%", "C", "Southeast Asia"),
    ("Mexico and Norway escape the list for now", "C", "North America"),
    ("Brazil Embraer jets face a 10% tariff", "C", "South America"),
    ("China rate could rise to 40% if truce ends 10 Jan", "CL", "East Asia"),
    ("Tariffs follow an 8-month Section 301 probe", "C", "North America"),
    ("Public hearing on the tariffs set for 25 Jan", "C", "North America"),
    ("S&P 500 slips 0.25% on tariff day", "C", "North America"),
    ("US Q3 GDP revised up to 4.3%", "C", "North America"),
    ("US core inflation 3.3%, still high", "C", "North America"),
    ("US consumer confidence highest in nearly 2 years", "C", "North America"),
    ("Kospi falls 308.52 points to 4,697.51", "C", "East Asia"),
    ("Kospi circuit breaker trips at 09:08", "C", "East Asia"),
    ("Foreign funds sell \u20a91.95tn of Korean shares", "C", "East Asia"),
    ("Taiwan Taiex slides 4.8%", "R", "East Asia"),
    ("Japan Nikkei drops 2.8%", "R", "East Asia"),
    ("Shenzhou-24 docks at 11:56 Beijing time", "C", "East Asia"),
    ("Crew enters Tiangong at 06:35 GMT", "C", "East Asia"),
    ("China's 18th crewed spaceflight", "C", "East Asia"),
    ("Ali stays 5-10 days, returns on Shenzhou-23", "C", "East Asia"),
    ("Gaza: second Hamas security chief killed in 24 hours", "C", "Middle East"),
    ("Gaza victims: colonel, wife, daughters 15 and 13", "C", "Middle East"),
    ("Cairo fire spreads to 27 vehicles", "C", "Africa"),
    ("39 ambulances race to Cairo crash", "C", "Africa"),
    ("21 injured in Cairo tanker fire", "C", "Africa"),
    ("Cartagena siege began after failed truck robbery", "C", "South America"),
    ("One captor killed, four arrested in Cartagena", "C", "South America"),
    ("Cartagena flights diverted to Barranquilla", "C", "South America"),
    ("Solomons deal: $670m grants plus $70m loans", "C", "Oceania"),
    ("Treaty bars any foreign military base in Solomons", "C", "Oceania"),
    ("Iowa blast: 68 barrels of degraded lead azide", "C", "North America"),
    ("EPA finds 0.0 \u00b5g/m\u00b3 lead after Iowa blast", "C", "North America"),
    ("Macy's parade moved to Sat 28 Nov, 08:30 ET", "C", "North America"),
    ("Nvidia closes at $149.30, down 3.9%", "C", "North America"),
]

UTC_STRIP = [
    ("00:08", "Kospi sidecar trips"),
    ("00:18", "Shenzhou-24 launches"),
    ("03:56", "Shenzhou-24 docks"),
    ("06:30", "Cartagena rescue ends"),
    ("15:00", "Iowa blast goes off"),
    ("17:00", "Cairo tanker fire"),
]

# map pins: (number, label, lon, lat, dy) dy staggers the number tag
PINS = [
    (1, "Washington", -77.0, 39.0, -14),
    (2, "Seoul", 127.0, 37.5, -14),
    (3, "Jiuquan", 98.5, 39.7, 12),
    (4, "Gaza City", 34.5, 31.5, -14),
    (5, "Cairo", 31.2, 30.0, 12),
    (6, "Cartagena", -75.5, 10.4, -14),
    (7, "Bogor", 106.8, -6.6, -14),
    (8, "Honiara", 160.0, -9.4, -14),
    (9, "Middletown, IA", -91.2, 40.8, 12),
    (10, "Madrid", -3.7, 40.4, -14),
    (11, "New York", -74.0, 40.7, 12),
    (12, "Damazin", 34.5, 11.8, 12),
    (13, "Taipei", 121.5, 25.0, 12),
]

CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
           (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
           (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
           (-155, 58), (-165, 60)],
    "SA": [(-80, 9), (-72, 11), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
           (-48, -28), (-58, -35), (-65, -41), (-70, -52), (-73, -40),
           (-72, -20), (-77, -12), (-80, -3)],
    "EU": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
           (18, 56), (21, 55), (24, 59), (28, 60), (30, 70), (40, 68),
           (35, 60), (30, 55), (28, 45), (23, 40), (19, 42), (12, 44),
           (3, 43), (-2, 37)],
    "AF": [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (40, 15),
           (43, 11), (48, 11), (51, 12), (44, 0), (40, -10), (35, -18),
           (32, -28), (26, -34), (19, -35), (15, -27), (12, -18), (9, -1),
           (9, 4), (-8, 4), (-13, 8), (-17, 15), (-17, 21), (-15, 27), (-10, 31)],
    "AS": [(30, 70), (60, 73), (90, 75), (120, 73), (150, 72), (170, 66),
           (178, 65), (170, 60), (162, 56), (158, 52), (142, 50), (140, 40),
           (130, 42), (127, 35), (122, 30), (120, 22), (110, 20), (105, 10),
           (100, 8), (98, 15), (92, 21), (88, 22), (80, 13), (77, 8),
           (73, 20), (66, 25), (60, 25), (56, 26), (52, 28), (48, 30),
           (44, 30), (40, 36), (36, 36), (33, 42), (30, 46), (30, 55), (30, 65)],
    "OC": [(113, -22), (114, -30), (115, -33), (120, -34), (129, -32),
           (135, -35), (140, -38), (145, -38), (150, -37), (153, -32),
           (153, -27), (150, -22), (146, -19), (142, -11), (137, -12),
           (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
}


# ---------------------------------------------------------------- scenes
def draw_scene(d, kind, x, y, w, h):
    """Simple flat mini-scene; badge/chip are drawn on top by the caller."""
    if kind == "port":
        d.rectangle([x, y, x + w, y + h], fill=(58, 96, 140))
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(38, 68, 104))
        for i, c in enumerate([(185, 28, 28), (176, 132, 20), (27, 120, 55),
                               (30, 58, 95), (200, 90, 40)]):
            bx = x + 8 + i * (w // 6)
            d.rectangle([bx, y + h * 0.42, bx + w // 7, y + h * 0.62], fill=c,
                        outline=(255, 255, 255))
        d.line([x + w * 0.7, y + 6, x + w * 0.7, y + h * 0.62], fill=(255, 255, 255), width=3)
        d.line([x + w * 0.7, y + 6, x + w * 0.98, y + 14], fill=(255, 255, 255), width=3)
        d.rectangle([x + w * 0.1, y + h * 0.2, x + w * 0.3, y + h * 0.34], fill=(247, 243, 232))
    elif kind == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(24, 32, 44))
        for gy in range(1, 4):
            yy = y + h * gy / 4
            d.line([x + 6, yy, x + w - 6, yy], fill=(70, 80, 96), width=1)
        pts = [(x + 8 + i * (w - 16) / 6, y + h * (0.22 + 0.11 * i) + (6 if i % 2 else -4))
               for i in range(7)]
        d.line(pts, fill=(220, 60, 60), width=4, joint="curve")
        d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4],
                  fill=(255, 255, 255))
    elif kind == "rocket":
        d.rectangle([x, y, x + w, y + h], fill=(12, 16, 34))
        for sx, sy in [(0.12, 0.2), (0.3, 0.12), (0.55, 0.3), (0.78, 0.15),
                       (0.88, 0.4), (0.2, 0.45), (0.45, 0.08)]:
            d.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2, y + h * sy + 2],
                      fill=(255, 255, 255))
        cx = x + w * 0.32
        d.polygon([(cx, y + h * 0.12), (cx - 9, y + h * 0.34), (cx + 9, y + h * 0.34)],
                  fill=(220, 60, 60))
        d.rectangle([cx - 9, y + h * 0.34, cx + 9, y + h * 0.72], fill=(247, 243, 232))
        d.polygon([(cx - 9, y + h * 0.72), (cx - 16, y + h * 0.88), (cx - 3, y + h * 0.72)],
                  fill=(255, 170, 60))
        d.polygon([(cx + 9, y + h * 0.72), (cx + 16, y + h * 0.88), (cx + 3, y + h * 0.72)],
                  fill=(255, 170, 60))
        d.rectangle([x + w * 0.62, y + h * 0.3, x + w * 0.92, y + h * 0.42], fill=(90, 140, 200))
        d.rectangle([x + w * 0.7, y + h * 0.42, x + w * 0.84, y + h * 0.52], fill=(140, 180, 230))
    elif kind == "fire":
        d.rectangle([x, y, x + w, y + h], fill=(40, 22, 18))
        d.rectangle([x, y + h * 0.55, x + w, y + h * 0.62], fill=(90, 88, 80))
        for fx, fr, c in [(0.25, 0.16, (255, 120, 30)), (0.45, 0.22, (255, 170, 40)),
                          (0.65, 0.18, (255, 110, 20)), (0.8, 0.12, (255, 190, 60))]:
            d.ellipse([x + w * fx - w * fr, y + h * 0.62 - h * fr * 1.6,
                       x + w * fx + w * fr, y + h * 0.62 + 4], fill=c)
        d.rectangle([x + w * 0.1, y + h * 0.18, x + w * 0.35, y + h * 0.4], fill=(120, 60, 50))
    elif kind == "blast":
        d.rectangle([x, y, x + w, y + h], fill=(52, 44, 36))
        cx, cy = x + w * 0.5, y + h * 0.55
        for r, c in [(0.30, (255, 140, 40)), (0.22, (255, 190, 70)), (0.13, (255, 240, 160))]:
            d.ellipse([cx - w * r, cy - h * r * 1.4, cx + w * r, cy + h * r * 1.4], fill=c)
        for sx in (0.15, 0.85):
            d.ellipse([x + w * sx - 8, y + h * 0.15 - 6, x + w * sx + 8, y + h * 0.15 + 6],
                      fill=(150, 145, 135))
    elif kind == "rescue":
        d.rectangle([x, y, x + w, y + h], fill=(110, 140, 170))
        d.rectangle([x + w * 0.1, y + h * 0.2, x + w * 0.9, y + h], fill=(200, 190, 170))
        d.rectangle([x + w * 0.42, y + h * 0.55, x + w * 0.58, y + h], fill=(60, 60, 70))
        for fx in (0.25, 0.62, 0.82):
            d.ellipse([x + w * fx - 4, y + h * 0.78 - 10, x + w * fx + 4, y + h * 0.78 - 2],
                      fill=(30, 58, 95))
            d.rectangle([x + w * fx - 3, y + h * 0.78 - 2, x + w * fx + 3, y + h * 0.78 + 10],
                        fill=(185, 28, 28))
    elif kind == "mine":
        d.rectangle([x, y, x + w, y + h], fill=(44, 34, 26))
        d.rectangle([x + w * 0.15, y + h * 0.25, x + w * 0.85, y + h * 0.85], fill=(20, 16, 12))
        d.rectangle([x + w * 0.15, y + h * 0.25, x + w * 0.85, y + h * 0.38], fill=(70, 120, 160))
        for lx in (0.3, 0.5, 0.7):
            d.ellipse([x + w * lx - 3, y + h * 0.45 - 3, x + w * lx + 3, y + h * 0.45 + 3],
                      fill=(255, 220, 120))
        d.line([x + w * 0.3, y + h * 0.7, x + w * 0.7, y + h * 0.7], fill=(200, 170, 90), width=3)
    elif kind == "pact":
        d.rectangle([x, y, x + w, y + h], fill=(30, 58, 95))
        d.rectangle([x + w * 0.12, y + h * 0.2, x + w * 0.44, y + h * 0.55], fill=(200, 60, 50))
        d.rectangle([x + w * 0.56, y + h * 0.2, x + w * 0.88, y + h * 0.55], fill=(20, 90, 140))
        d.rectangle([x + w * 0.3, y + h * 0.6, x + w * 0.7, y + h * 0.88], fill=(247, 243, 232))
        d.line([x + w * 0.36, y + h * 0.68, x + w * 0.64, y + h * 0.68], fill=(17, 17, 17), width=2)
        d.line([x + w * 0.36, y + h * 0.76, x + w * 0.64, y + h * 0.76], fill=(17, 17, 17), width=2)
    elif kind == "plane":
        d.rectangle([x, y, x + w, y + h], fill=(120, 170, 210))
        for cx, cy, s in [(0.2, 0.2, 10), (0.7, 0.15, 13), (0.5, 0.3, 9)]:
            d.ellipse([x + w * cx - s, y + h * cy - s * 0.55, x + w * cx + s,
                       y + h * cy + s * 0.55], fill=(255, 255, 255))
        px, py = x + w * 0.5, y + h * 0.62
        d.ellipse([px - w * 0.3, py - 7, px + w * 0.3, py + 7], fill=(247, 243, 232))
        d.polygon([(px + w * 0.18, py - 4), (px + w * 0.3, py - 16), (px + w * 0.34, py - 4)],
                  fill=(247, 243, 232))
        d.polygon([(px - w * 0.05, py + 4), (px + w * 0.05, py + 18), (px + w * 0.12, py + 4)],
                  fill=(247, 243, 232))
    elif kind == "balloon":
        d.rectangle([x, y, x + w, y + h], fill=(140, 185, 220))
        bx, by = x + w * 0.5, y + h * 0.38
        d.ellipse([bx - w * 0.26, by - h * 0.3, bx + w * 0.26, by + h * 0.3],
                  fill=(185, 28, 28))
        d.ellipse([bx - w * 0.12, by - h * 0.3, bx + w * 0.12, by + h * 0.3],
                  fill=(247, 243, 232))
        d.line([bx - 8, by + h * 0.3, bx - 6, by + h * 0.44], fill=(17, 17, 17), width=2)
        d.line([bx + 8, by + h * 0.3, bx + 6, by + h * 0.44], fill=(17, 17, 17), width=2)
        d.rectangle([bx - 9, by + h * 0.44, bx + 9, by + h * 0.56], fill=(120, 80, 40))
    elif kind == "drone":
        d.rectangle([x, y, x + w, y + h], fill=(90, 100, 110))
        cx, cy = x + w * 0.5, y + h * 0.5
        d.rectangle([cx - 14, cy - 6, cx + 14, cy + 6], fill=(30, 30, 34))
        for dx, dy in [(-20, -12), (20, -12), (-20, 12), (20, 12)]:
            d.line([cx + dx - 10, cy + dy, cx + dx + 10, cy + dy], fill=(220, 220, 220), width=3)
            d.ellipse([cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3], fill=(17, 17, 17))


def cert_color(cert):
    return {"C": CERT_C, "R": CERT_R, "CL": CERT_CL}[cert]


def draw_cert(d, cert, x, y, size=15):
    """Small cert letter chip; returns its width."""
    fnt = font(9, bold=True)
    w = 15 if cert != "CL" else 22
    d.rounded_rectangle([x, y, x + w, y + size], radius=3, fill=cert_color(cert))
    d.text((x + w / 2, y + size / 2 + 0.5), cert, font=fnt, fill=(255, 255, 255),
           anchor="mm")
    return w


def draw_badge(d, text, x_right, y, fnt_size=12):
    """Number badge, right-aligned inside its scene with 6px inset; never clips."""
    fnt = font(fnt_size, bold=True)
    tw = d.textlength(text, font=fnt)
    bw, bh = tw + 14, fnt_size + 9
    bx = x_right - bw
    d.rounded_rectangle([bx, y, bx + bw, y + bh], radius=4, fill=(17, 17, 17))
    d.text((bx + bw / 2, y + bh / 2 + 0.5), text, font=fnt, fill=(255, 210, 60),
           anchor="mm")
    return bx, y, bw, bh


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.text((W // 2, 26), "THE WORLD IN NUMBERS", font=font(30, bold=True),
           fill=INK, anchor="mm")
    d.text((W // 2, 50), "WEDNESDAY, NOVEMBER 25, 2026  —  50 STORIES FROM ONE DAY",
           font=font(13, bold=True), fill=RED, anchor="mm")
    d.line([M, 60, W - M, 60], fill=INK, width=2)

    # ---- DATE CHECK (2 lines)
    d.rectangle([M, 64, W - M, 90], fill=NAVY)
    d.text((W // 2, 71), "DATE CHECK — WEDNESDAY, NOVEMBER 25, 2026",
           font=font(10, bold=True), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 83),
           "LEFT OUT — NOT 25 NOV:  PIF TOWER STRIKE (24 NOV)  •  HUAWEI VERDICT (24 NOV)  •  HUANG BACK AT NVIDIA (23 NOV)",
           font=font(9), fill=(210, 220, 235), anchor="mm")

    # ---- NUMBERS strip: 6 biggest numbers of the day
    d.text((M, 98), "THE DAY IN SIX NUMBERS", font=font(11, bold=True), fill=INK)
    strip_y, strip_h, cell_w, gap = 112, 58, 158, 8
    for i, (num, label) in enumerate(NUMBERS):
        x = M + i * (cell_w + gap)
        d.rectangle([x, strip_y, x + cell_w, strip_y + strip_h], fill=(255, 255, 255),
                    outline=INK, width=1)
        d.text((x + cell_w / 2, strip_y + 16), num, font=font(24, bold=True),
               fill=RED, anchor="mm")
        lab = fit_text(d, label, font(9, bold=True), cell_w - 10, 2, "numbers label")
        for j, ln in enumerate(lab):
            d.text((x + cell_w / 2, strip_y + 36 + j * 11), ln, font=font(9, bold=True),
                   fill=INK, anchor="mm")

    # ---- heroes (3 columns)
    hero_y, hero_h, hero_w = 178, 216, 325
    for i, hero in enumerate(HEROES):
        x = M + i * (hero_w + 8)
        d.rectangle([x, hero_y, x + hero_w, hero_y + hero_h], fill=(255, 255, 255),
                    outline=INK, width=1)
        draw_scene(d, hero["scene"], x + 1, hero_y + 1, hero_w - 2, 90)
        draw_cert(d, hero["cert"], x + 7, hero_y + 7)
        draw_badge(d, hero["badge"], x + hero_w - 7, hero_y + 7, 13)
        ty = hero_y + 98
        for j, ln in enumerate(fit_text(d, hero["title"], font(16, bold=True),
                                        hero_w - 14, 2, "hero title")):
            d.text((x + 7, ty + j * 19), ln, font=font(16, bold=True), fill=INK)
        dy = ty + 40
        for j, ln in enumerate(fit_text(d, hero["deck"], font(11), hero_w - 14, 2, "hero deck")):
            d.text((x + 7, dy + j * 13), ln, font=font(11), fill=(40, 40, 40))
        wy = dy + 28
        for j, ln in enumerate(fit_text(d, hero["why"], font(10), hero_w - 14, 2, "hero why")):
            d.text((x + 7, wy + j * 12), ln, font=font(10), fill=NAVY)

    # ---- UTC timeline strip
    utc_y = 400
    d.rectangle([M, utc_y, W - M, utc_y + 32], fill=LIGHT, outline=INK, width=1)
    d.text((M + 8, utc_y + 16), "TIMELINE (UTC)", font=font(10, bold=True),
           fill=INK, anchor="lm")
    tx = M + 118
    for t, label in UTC_STRIP:
        d.text((tx, utc_y + 8), t, font=font(11, bold=True), fill=RED, anchor="la")
        lab = fit_text(d, label, font(9), 128, 1, "utc label")
        d.text((tx, utc_y + 20), lab[0], font=font(9), fill=INK)
        tx += 146
    d.line([M, utc_y + 32, W - M, utc_y + 32], fill=INK, width=1)

    # ---- world map with numbered pins 1-13
    map_label_y = 440
    d.text((M, map_label_y), "WORLD MAP — 13 PLACES THAT MADE THE NEWS",
           font=font(11, bold=True), fill=INK)
    d.text((W - M, map_label_y), "1 Washington  2 Seoul  3 Jiuquan  4 Gaza City  5 Cairo  6 Cartagena  7 Bogor",
           font=font(8), fill=GREY, anchor="ra")
    mx, my, mw, mh = M, 456, W - 2 * M, 102

    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw, my + (75 - lat) / 130 * mh)

    d.rectangle([mx, my, mx + mw, my + mh], fill=(178, 208, 228), outline=INK, width=1)
    for poly in CONTINENTS.values():
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(214, 200, 160),
                  outline=(150, 135, 105))
    for n, label, lon, lat, dy in PINS:
        px, py = proj(lon, lat)
        tx2, ty2 = px, py + dy
        d.line([px, py, tx2, ty2], fill=RED, width=1)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
        d.ellipse([tx2 - 8, ty2 - 8, tx2 + 8, ty2 + 8], fill=RED, outline=(255, 255, 255))
        d.text((tx2, ty2 + 0.5), str(n), font=font(8, bold=True), fill=(255, 255, 255),
               anchor="mm")
    d.text((W - M, my + mh - 4), "8 Honiara  9 Middletown, IA  10 Madrid  11 New York  12 Damazin  13 Taipei",
           font=font(8), fill=(40, 40, 40), anchor="rb")

    # ---- 10 cards (5 x 2)
    cards_y = 570
    d.text((M, cards_y), "THE DAY IN TEN", font=font(11, bold=True), fill=INK)
    card_w, card_h, cgap = 192, 94, 8
    for i, card in enumerate(CARDS):
        row, col = divmod(i, 5)
        x = M + col * (card_w + cgap)
        y = cards_y + 16 + row * (card_h + 8)
        d.rectangle([x, y, x + card_w, y + card_h], fill=(255, 255, 255),
                    outline=INK, width=1)
        draw_scene(d, card["scene"], x + 1, y + 1, card_w - 2, 46)
        draw_cert(d, card["cert"], x + 6, y + 6)
        draw_badge(d, card["badge"], x + card_w - 6, y + 6, 11)
        ty = y + 50
        for j, ln in enumerate(fit_text(d, card["title"], font(11, bold=True),
                                        card_w - 12, 2, "card title")):
            d.text((x + 6, ty + j * 13), ln, font=font(11, bold=True), fill=INK)
        sy = ty + 27
        for j, ln in enumerate(fit_text(d, card["sub"], font(9), card_w - 12, 1, "card sub")):
            d.text((x + 6, sy + j * 11), ln, font=font(9), fill=(60, 60, 60))
    return img, d


def render_also_footer(img, d):
    # ---- ALSO: 37 more stories, two columns
    also_y = 786
    d.text((M, also_y), "ALSO — 37 MORE STORIES", font=font(11, bold=True), fill=INK)
    d.line([M, also_y + 14, W - M, also_y + 14], fill=INK, width=1)
    col_w = (W - 2 * M - 16) // 2
    row_h = 8.5  # 19 rows: last row ends 804 + 18*8.5 + 8 = 965, above footer rule at 972
    for i, (text, cert, region) in enumerate(ALSO):
        col, row = divmod(i, 19)
        x = M + col * (col_w + 16)
        y = also_y + 18 + row * row_h
        # small coloured cert square + letter (8px chip, 6px bold letter)
        d.rectangle([x, y - 1, x + 9, y + 7], fill=cert_color(cert))
        d.text((x + 4.5, y + 2.5), cert, font=font(6, bold=True), fill=(255, 255, 255),
               anchor="mm")
        item = fit_text(d, text, font(8), col_w - 16, 1, "also item")
        d.text((x + 13, y), item[0], font=font(8), fill=INK)

    # ---- footer: HOW SURE legend + region bar + sources
    fy = 972
    d.line([M, fy, W - M, fy], fill=INK, width=1)
    d.text((M, fy + 8),
           "HOW SURE:  C = CONFIRMED — official records and wire reports   •   R = REPORTED — credible outlets, not yet officially confirmed   •   CL = CLAIM — one source only, unverified",
           font=font(8), fill=INK)
    # hero regions: tariff = North America, kospi = East Asia, shenzhou = Space
    regions = {"North America": 1, "East Asia": 1, "Space": 1}
    for c in CARDS:
        regions[c["region"]] = regions.get(c["region"], 0) + 1
    for _t, _c, r in ALSO:
        regions[r] = regions.get(r, 0) + 1
    total = sum(regions.values())
    order = ["North America", "East Asia", "Southeast Asia", "South Asia",
             "South America", "Europe", "Middle East", "Africa", "Oceania", "Space"]
    bar = "  •  ".join("%s %d" % (r.upper(), regions.get(r, 0)) for r in order)
    d.text((M, fy + 20), "REGIONS (10) — " + bar, font=font(8, bold=True), fill=INK)
    d.text((M, fy + 32),
           "SOURCES: Reuters, AP, BBC, CNN, Xinhua, Korea Exchange, pm.gov.au — all events 25 Nov 2026 unless marked. 50 STORIES TOTAL.",
           font=font(8), fill=GREY)
    return total, len(regions)


def main():
    img, d = render()
    total, n_regions = render_also_footer(img, d)
    n_stories = len(HEROES) + len(CARDS) + len(ALSO)
    assert n_stories == 50, "story count %d != 50" % n_stories
    assert total == 50, "region total %d != 50" % total
    assert n_regions == 10, "regions %d != 10" % n_regions
    assert len(PINS) == 13, "pins %d != 13" % len(PINS)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    raw = open(out, "rb").read()
    print("stories=%d regions=%d pins=%d" % (n_stories, n_regions, len(PINS)))
    print("bytes=%d sha256=%s" % (len(raw), hashlib.sha256(raw).hexdigest()))
    assert len(raw) < 1024 * 1024, "entry.png over 1 MiB"
    print("OK", out)


if __name__ == "__main__":
    main()
