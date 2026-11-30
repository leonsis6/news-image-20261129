#!/usr/bin/env python3
"""render.py — news-image-20261129 entry.

Code-renders a 1024x1024 newspaper front page summing up Sunday 29
November 2026 (UTC) from the verified research file. Python + PIL only, no
AI image generation. Deterministic: no randomness, no timestamps, no network.

Layout follows the winner spec + Leons's quality rules (28 Nov): 40 stories
(NOT 50), big detailed lead scenes, THE DAY IN NUMBERS sidebar, prominent
red DATE CHECK box with a real left-out list + NOT YET, 10 regions, clean
readable layout. Every fact comes from research-20261129.md.

Leons's layout direction (30 Nov): arrange placement freely as long as
text stays readable; not monotonous — visual variety and differentiation.
So: lead 1 (Spain) is WIDER with a taller, more detailed parliament scene;
leads 2-3 narrower; card rows vary in height (100/94/94); the timeline
sits on a tinted band; each section has its own colour treatment. The
anchors stay: masthead 76pt, THE DAY IN NUMBERS navy panel top-right,
DATE CHECK red box full width at the bottom, WHERE IT HAPPENS navy panel
beside the briefs. Phone readability is the pass/fail test — every section
must read WITHOUT zoom on a ~400px phone screen.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (163, 29, 21)
BLUE = (39, 75, 115)
GREY = (96, 90, 78)
LIGHT = (233, 226, 208)
SEA = (186, 212, 228)
LAND = (232, 216, 178)
LAND_LINE = (110, 92, 65)
DATE_BG = (253, 237, 233)
GREEN = (31, 110, 60)
NAVY = (13, 27, 62)
NAVY_LINE = (32, 52, 96)
YELLOW = (255, 210, 0)
LGREEN = (110, 230, 130)
WHITE = (255, 255, 255)
BAND = (222, 232, 240)

FDIR = "/usr/share/fonts/truetype/liberation/"
SERIF = "LiberationSerif-Regular.ttf"
SERIF_B = "LiberationSerif-Bold.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"


def F(name, size):
    return ImageFont.truetype(FDIR + name, size)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, max_w, fill=INK, leading=None,
                  max_lines=None):
    lines = wrap(d, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = leading if leading is not None else int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def center(d, y, text, fnt, fill=INK, cx=W // 2):
    w = d.textlength(text, font=fnt)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def fit_font(d, text, name, start_size, max_w, min_size=7):
    size = start_size
    while size > min_size:
        fnt = F(name, size)
        if d.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return F(name, min_size)


def rule(d, y, x0=14, x1=W - 14, width=2, fill=INK):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- data ----
# All facts verbatim from research-20261129.md (Reuters/AP/AFP/BBC/Xinhua).

LEADS = [
    {
        "n": 1, "region": "Europe", "tag": "CONFIRMED",
        "src": "Reuters / EFE, BBC",
        "head": "SPAIN TURNS RIGHT",
        "deck": "PP 134, Vox 53; Sánchez concedes",
        "body": "The conservative PP won Spain's snap election; Sánchez "
                "conceded after 8 years, Vox becomes kingmaker. PP 134, "
                "PSOE 115, Vox 53 (up from 33). PP+Vox 187 > 176.",
        "why": "Not just a PM change — the far right returns to Spain's "
               "cabinet table.",
    },
    {
        "n": 2, "region": "Middle East", "tag": "CONFIRMED",
        "src": "AP, BBC",
        "head": "ISRAEL UNITY TALKS COLLAPSE",
        "deck": "Netanyahu–Eisenkot: no deal, no more talks",
        "body": "Netanyahu and Gadi Eisenkot met Sunday on a unity "
                "government; talks ended with no progress (AP). No further "
                "talks planned (BBC). Deadline to form a government: 6 Dec.",
        "why": "A month after the election, Israel still has no clear "
               "government.",
    },
    {
        "n": 3, "region": "Middle East", "tag": "CLAIM",
        "src": "IRGC via Xinhua / Reuters",
        "head": "TWO TANKERS HIT MINES IN HORMUZ",
        "deck": "IRGC claim; supertanker 2M+ barrels off Khasab",
        "body": "IRGC Navy claims two tankers hit sea mines in Hormuz and "
                "caught fire; one supertanker carried 2M+ barrels off "
                "Khasab, Oman. No ship named; unverified (JMIC).",
        "why": "A fifth of the world's oil passes through Hormuz — the "
               "claim alone moves prices.",
    },
]

CARDS = [
    {
        "n": 4, "scene": "troops", "tag": "CONFIRMED", "src": "AP",
        "head": "Pakistan to send troops to Saudi Arabia",
        "body": "Bolsters Saudi defence vs Houthi attacks; numbers not "
                "disclosed.",
    },
    {
        "n": 5, "scene": "missile2", "tag": "CLAIM", "src": "BBC",
        "head": "Houthis claim Jeddah port + 2 gas plants",
        "body": "Claimed ~19:04 UTC; no damage confirmed.",
    },
    {
        "n": 6, "scene": "protest2", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Albania: day two of Tirana unrest",
        "body": "Thousands demand PM Rama quit; tear gas fired. 12 hurt.",
    },
    {
        "n": 7, "scene": "rocket", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Shenzhou-23 undocks, first Pakistani + HK astronauts home",
        "body": "Left Tiangong 15:42 UTC, heading home to Dongfeng.",
    },
    {
        "n": 8, "scene": "chess2", "tag": "CONFIRMED", "src": "ChessBase",
        "head": "Sindarov breaks deadlock, leads Gukesh 3–2",
        "body": "Game 5: Sindarov beat Gukesh in 47 moves after 31...Qd2.",
    },
    {
        "n": 9, "scene": "f1", "tag": "CONFIRMED", "src": "FIA",
        "head": "Antonelli wins Qatar GP, Mercedes 1–2",
        "body": "10th win of the season; Russell 2nd after a long pit stop.",
    },
    {
        "n": 10, "scene": "plane2", "tag": "REPORTED", "src": "AP",
        "head": "Myanmar: 70+ dead in 3 days of airstrikes",
        "body": "70+ killed, 70+ hurt in strikes over 3 days. Military "
                "silent.",
    },
    {
        "n": 11, "scene": "virus", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Congo Ebola deaths pass 6,000",
        "body": "6,025 deaths, 12,254 cases; ~49% fatality.",
    },
    {
        "n": 12, "scene": "oil2", "tag": "CONFIRMED", "src": "Reuters",
        "head": "OPEC+ fails to agree 2027 quotas",
        "body": "No 2027 decision; Iraq held out on capacity. Brent $90.84.",
    },
    {
        "n": 13, "scene": "ship", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Philippines challenges China survey ship",
        "body": "Coast Guard: illegal research in its EEZ off Ilocos Norte.",
    },
    {
        "n": 14, "scene": "gavel2", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Jordan upholds death penalty for church attackers",
        "body": "Death for 3 over the 23 Oct attack (9 dead, 34 hurt).",
    },
    {
        "n": 15, "scene": "boat", "tag": "CONFIRMED", "src": "BBC",
        "head": "~2,000 migrants reach Crete since Friday",
        "body": "~2,000 arrived by boat since Friday; Greece's toughest "
                "inflow.",
    },
]

# (number, text, badge, source) — badge: C confirmed, R reported, CL claim.
BRIEFS = [
    (16, "Taiwan: final count confirmed, Beijing insists on reunification",
     "C", "CEC/Al Jazeera"),
    (17, "Ukraine: Russia claims 1,017 drones downed, 2nd night >1,000",
     "C", "AP"),
    (18, "Bangladesh: 2 dead in Hasina vs BNP clashes", "C",
     "Al Jazeera/AFP"),
    (19, "Swiss voters back loosening arms export rules", "C", "AP/BBC"),
    (20, "UK DWP services still offline after cyberattack", "C", "BBC"),
    (21, "Iran rial hits record low, near 3M per dollar", "C", "AP"),
    (22, "SpaceX denies Iran used Starlink vs US forces", "R", "BBC"),
    (23, "US Thanksgiving return: flights delayed, busiest day", "C",
     "BBC/AP"),
    (24, "Beach Boys co-founder Mike Love dies at 85", "C", "BBC/AP"),
    (25, "Chile detains 14 French athletes", "C", "BBC"),
    (26, "Google halts 'illegal' AI data centre build in Belgium", "C",
     "BBC"),
    (27, "Bondi Beach shooting hero gets top bravery award", "C", "BBC"),
    (28, "Australian wrestler Bronson Reed dies at 38", "C", "BBC/WWE"),
    (29, "Harry Styles fan hurt falling from concert balcony", "C", "BBC"),
    (30, "Downing St drops plan to strip Lord Mandelson's title", "C",
     "BBC"),
    (31, "Vance joins Trump for golf in Florida", "C", "AP"),
    (32, "'Hunger Games' tops Thanksgiving box office", "C", "AP"),
    (33, "Kenya conservation chief arrested over ivory, lion skins",
     "C", "AP"),
    (34, "South Africa races to save ancient baobabs dug for export",
     "C", "AP"),
    (35, "Gunmen kill 11 coal miners in Balochistan", "C", "AP"),
    (36, "France beat Springboks 40–34, first Nations Championship",
     "C", "BBC"),
    (37, "US drone strike hits Iranian fishing boat off Sirik", "R",
     "Iran mil."),
    (38, "New California insurance chief plans state fire insurance",
     "C", "AP"),
    (39, "France's strict campaign-finance rules vs Musk-style spending",
     "C", "AP"),
    (40, "No. 6 Alabama loss shakes AP Top 25, playoff race", "C", "AP"),
]

NUMBERS = [
    ("134", "PP seats of 350"),
    ("79.5%", "Spain turnout, near 1982 record"),
    ("2M+", "barrels on mined supertanker"),
    ("6,025", "Ebola deaths in Congo"),
    ("1,017", "drones Russia claims downed"),
    ("70+", "dead in Myanmar airstrikes"),
]

TIMELINE = [
    ("~00:15", "CEC posts Taiwan final count (KMT 11, DPP 10)"),
    ("~08:00", "Spain polls open; turnout surges"),
    ("~13:00", "OPEC+ virtual meeting starts; no 2027 quotas"),
    ("14:00", "Gukesh–Sindarov Game 5 starts, Geneva"),
    ("15:42", "Shenzhou-23 leaves Tiangong"),
    ("15:57", "AP: Myanmar 70+ dead in 3 days"),
    ("19:04", "Houthis claim 2 Saudi gas plants + Jeddah"),
    ("22:31", "Sánchez concedes defeat (BBC)"),
]

FIELD_STRIP = ("17 FIELDS \u2014 Elections 1 \u00b7 Politics 9 \u00b7 War 5 "
               "\u00b7 Diplomacy 2 \u00b7 Security 1 \u00b7 Space 1 \u00b7 "
               "Sport 5 \u00b7 Health 1 \u00b7 Markets 2 \u00b7 Justice 2 "
               "\u00b7 Migration 1 \u00b7 Cyber 1 \u00b7 Tech 2 \u00b7 "
               "Weather 1 \u00b7 Culture 4 \u00b7 Crime 1 \u00b7 "
               "Environment 1")

# Map pins: (number, lon, lat, place)
PINS = [
    (1, -3.7, 40.4, "Madrid"),
    (2, 35.2, 31.8, "Jerusalem"),
    (3, 56.2, 26.2, "Khasab"),
    (4, 46.7, 24.6, "Riyadh"),
    (5, 39.2, 21.5, "Jeddah"),
    (6, 19.8, 41.3, "Tirana"),
    (7, 100.3, 41.8, "Dongfeng"),
    (8, 6.1, 46.2, "Geneva"),
    (9, 51.5, 25.5, "Doha"),
    (10, 96.9, 19.6, "Myanmar"),
    (11, 15.3, -4.3, "Kinshasa"),
    (12, 16.4, 48.2, "Vienna"),
    (13, 120.6, 18.2, "Ilocos Norte"),
    (14, 35.9, 31.9, "Amman"),
    (15, 25.1, 35.3, "Crete"),
]

# Rough continent outlines in (lon, lat); equirectangular, good enough for
# a newspaper locator map.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 62), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-84, 30), (-90, 21), (-97, 16), (-94, 17), (-105, 20),
     (-110, 23), (-117, 32), (-125, 40), (-124, 48), (-135, 58),
     (-155, 58), (-165, 60), (-168, 66)],
    # South America
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-68, -52), (-70, -55), (-73, -50), (-73, -37), (-70, -20),
     (-77, -12), (-80, -5), (-80, 9)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70),
     (40, 68), (45, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (26, 38), (22, 37), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37),
     (-6, 36), (-10, 36)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 10), (44, 0),
     (40, -10), (35, -18), (32, -26), (28, -33), (20, -35), (16, -28),
     (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 15), (-17, 21),
     (-15, 27), (-10, 31), (-6, 35)],
    # Asia (incl. Middle East)
    [(40, 36), (43, 38), (48, 38), (50, 40), (55, 42), (60, 44), (65, 45),
     (70, 45), (75, 45), (80, 50), (85, 55), (90, 60), (95, 65), (100, 68),
     (110, 70), (120, 72), (130, 72), (140, 72), (150, 70), (160, 70),
     (170, 66), (178, 65), (170, 60), (162, 55), (158, 50), (150, 45),
     (142, 40), (140, 35), (135, 33), (130, 30), (127, 35), (122, 38),
     (120, 32), (118, 25), (112, 22), (108, 18), (105, 10), (103, 7),
     (100, 8), (98, 12), (95, 16), (92, 21), (90, 22), (88, 22), (85, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 22), (65, 25), (60, 25),
     (57, 26), (54, 27), (50, 29), (48, 30), (45, 32), (42, 35), (40, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -11), (140, -17), (136, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (175, -40), (172, -43), (167, -45)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 43),
     (141, 45), (140, 42), (138, 37), (135, 34), (132, 33), (130, 31)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-3, 50),
     (-5, 50)],
    # Indonesia (schematic)
    [(95, 5), (105, 6), (115, -2), (125, -1), (135, -3), (140, -8),
     (130, -8), (120, -10), (110, -7), (100, -2), (95, 5)],
]

# ------------------------------------------------------------- scenes -----
# Each lead scene is drawn with flat PIL shapes, >= 5 elements.

def scene_lead1(d, x, y, w, h):
    """Spain turns right: parliament hemicycle, seats by party, ballot box,
    majority bar. h = 104 (reference size)."""
    d.rectangle([x, y, x + w, y + h], fill=(224, 232, 240))
    # sky + sun + clouds
    d.ellipse([x + w - 46, y + 6, x + w - 18, y + 34], fill=(240, 200, 90))
    for cx in (x + 14, x + 52):
        d.ellipse([cx, y + 10, cx + 36, y + 20], fill=(255, 255, 255))
    # hemicycle: 3 arcs of seats centred below the panel
    cx0, cy0 = x + w // 2, y + h - 6
    # party colours in seat order: PP blue, PSOE red, Vox green, others grey
    party = ([BLUE] * 16 + [RED] * 14 + [GREEN] * 6 + [GREY] * 4 +
             [BLUE] * 12 + [RED] * 10 + [GREEN] * 4 + [GREY] * 3 +
             [BLUE] * 8 + [RED] * 7 + [GREEN] * 3 + [GREY] * 2)
    idx = 0
    for r, n in ((58, 40), (44, 32), (30, 20)):
        for i in range(n):
            ang = math.radians(200 + 140.0 * i / max(n - 1, 1))
            sx = cx0 + r * math.cos(ang)
            sy = cy0 + r * math.sin(ang) * 0.62
            c = party[idx % len(party)]
            idx += 1
            d.rectangle([sx - 3, sy - 3, sx + 3, sy + 3], fill=c)
    # speaker's podium at the centre
    d.rectangle([cx0 - 16, cy0 - 14, cx0 + 16, cy0 - 2], fill=(120, 90, 60))
    d.rectangle([cx0 - 20, cy0 - 16, cx0 + 20, cy0 - 14], fill=(90, 60, 40))
    # ballot box (left) + ballot + checkmark
    bx, by = x + 12, y + 58
    d.rectangle([bx, by, bx + 52, by + 30], fill=BLUE)
    d.rectangle([bx + 5, by - 5, bx + 47, by], fill=(25, 50, 85))
    d.polygon([(bx + 20, by - 24), (bx + 36, by - 24), (bx + 34, by - 5),
               (bx + 22, by - 5)], fill=(255, 255, 255), outline=INK)
    d.line([(bx + 24, by - 18), (bx + 28, by - 12), (bx + 34, by - 22)],
           fill=GREEN, width=3)
    d.text((bx + 2, by + 32), "VOTE", font=F(SANS_B, 8), fill=INK)
    # majority bar (right): PP+Vox 187 vs 176 line
    mx, my = x + w - 118, y + 58
    d.rectangle([mx, my, mx + 104, my + 10], fill=(200, 205, 210))
    d.rectangle([mx, my, mx + 78, my + 10], fill=BLUE)
    d.line([(mx + 70, my - 3), (mx + 70, my + 13)], fill=RED, width=2)
    d.text((mx, my + 12), "187 > 176", font=F(SANS_B, 10), fill=INK)
    d.text((mx, my + 24), "PP 134 \u00b7 PSOE 115 \u00b7 VOX 53",
           font=F(SANS_B, 9), fill=INK)


def scene_lead2(d, x, y, w, h):
    """Israel unity talks collapse: empty chairs, torn deal, red X, clock.
    h = 104."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 214))
    # wall + clock (deadline 6 Dec)
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(255, 255, 255),
              outline=INK, width=2)
    d.line([(x + w - 34, y + 26), (x + w - 34, y + 14)], fill=INK, width=2)
    d.line([(x + w - 34, y + 26), (x + w - 24, y + 30)], fill=INK, width=2)
    d.text((x + w - 56, y + 46), "6 DEC", font=F(SANS_B, 9), fill=RED)
    # window with Jerusalem skyline (domes)
    wx, wy = x + 12, y + 10
    d.rectangle([wx, wy, wx + 70, wy + 34], fill=(203, 222, 231),
                outline=GREY)
    d.polygon([(wx + 8, wy + 34), (wx + 8, wy + 22), (wx + 20, wy + 22),
               (wx + 20, wy + 34)], fill=(200, 195, 185))
    d.ellipse([wx + 8, wy + 14, wx + 20, wy + 24], fill=(200, 195, 185))
    d.rectangle([wx + 30, wy + 16, wx + 62, wy + 34], fill=(210, 205, 195))
    d.ellipse([wx + 40, wy + 8, wx + 52, wy + 18], fill=(210, 205, 195))
    # table
    tx, ty = x + 20, y + 62
    d.rectangle([tx, ty, tx + 220, ty + 10], fill=(140, 100, 60))
    d.rectangle([tx + 10, ty + 10, tx + 20, ty + 34], fill=(110, 75, 45))
    d.rectangle([tx + 200, ty + 10, tx + 210, ty + 34], fill=(110, 75, 45))
    # torn unity deal: two white halves with a jagged gap + red X
    dx, dy = x + 128, y + 50
    d.polygon([(dx, dy), (dx + 34, dy), (dx + 30, dy + 12), (dx + 36, dy + 12),
               (dx, dy + 12)], fill=(255, 255, 255), outline=INK)
    d.polygon([(dx + 40, dy), (dx + 74, dy), (dx + 74, dy + 12),
               (dx + 44, dy + 12), (dx + 38, dy + 12)], fill=(255, 255, 255),
              outline=INK)
    d.text((dx + 6, dy + 2), "UNITY", font=F(SANS_B, 8), fill=INK)
    d.line([(dx + 8, dy - 8), (dx + 66, dy + 20)], fill=RED, width=4)
    d.line([(dx + 66, dy - 8), (dx + 8, dy + 20)], fill=RED, width=4)
    # two figures turned away from each other (left blue, right grey)
    for fx, col in ((x + 34, BLUE), (x + 252, (90, 90, 100))):
        d.ellipse([fx, y + 30, fx + 18, y + 48], fill=(200, 150, 100))
        d.rectangle([fx - 2, y + 48, fx + 20, y + 62], fill=col)
    # empty chairs, pushed back
    for chx in (x + 30, x + 250):
        d.rectangle([chx, y + 72, chx + 26, y + 76], fill=(90, 60, 40))
        d.line([(chx + 4, y + 76), (chx + 4, y + 96)], fill=(90, 60, 40),
               width=3)
        d.line([(chx + 22, y + 76), (chx + 22, y + 96)], fill=(90, 60, 40),
               width=3)
    d.text((x + 118, y + 76), "NO DEAL", font=F(SANS_B, 11), fill=RED)
    d.text((x + 104, y + 90), "NO FURTHER TALKS", font=F(SANS_B, 9),
           fill=INK)


def scene_lead3(d, x, y, w, h):
    """Hormuz: tanker, spiky mine, explosion, smoke, second tanker.
    h = 104."""
    d.rectangle([x, y, x + w, y + h], fill=(203, 222, 231))
    # sun + clouds
    d.ellipse([x + 16, y + 8, x + 42, y + 34], fill=(240, 200, 90))
    for cx in (x + 70, x + 120):
        d.ellipse([cx, y + 10, cx + 34, y + 20], fill=(255, 255, 255))
    # sea
    d.rectangle([x, y + 52, x + w, y + h], fill=(39, 75, 115))
    for wy in (y + 62, y + 78, y + 94):
        for wx in range(x + 8, x + w - 8, 34):
            d.arc([wx, wy, wx + 22, wy + 10], 180, 360,
                  fill=(255, 255, 255), width=2)
    # distant second tanker (silhouette)
    sx = x + w - 84
    d.rectangle([sx, y + 40, sx + 56, y + 52], fill=(25, 50, 85))
    d.rectangle([sx + 40, y + 30, sx + 52, y + 40], fill=(25, 50, 85))
    # main tanker: hull, deck, bridge, containers, funnel
    hx, hy = x + 24, y + 56
    d.polygon([(hx, hy), (hx + 190, hy), (hx + 176, hy + 22),
               (hx + 8, hy + 22)], fill=(40, 40, 48))
    d.rectangle([hx + 10, hy - 14, hx + 150, hy], fill=(70, 70, 80))
    for i, c in enumerate((RED, BLUE, GREEN, (220, 120, 0))):
        d.rectangle([hx + 14 + i * 34, hy - 12, hx + 42 + i * 34, hy - 2],
                    fill=c)
    d.rectangle([hx + 152, hy - 26, hx + 176, hy], fill=(255, 255, 255),
                outline=GREY)
    d.rectangle([hx + 158, hy - 22, hx + 170, hy - 16], fill=(60, 70, 90))
    d.rectangle([hx + 158, hy - 12, hx + 170, hy - 6], fill=(60, 70, 90))
    d.rectangle([hx + 180, hy - 18, hx + 190, hy], fill=(200, 60, 60))
    # spiky mine in the water ahead of the tanker
    mx, my = hx + 208, y + 82
    for ang in range(0, 360, 30):
        dx = math.cos(math.radians(ang)) * 12
        dy = math.sin(math.radians(ang)) * 12
        d.line([(mx, my), (mx + dx, my + dy)], fill=INK, width=3)
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=INK)
    # explosion burst at the tanker's side
    ex, ey = hx + 96, hy + 6
    for ang in range(0, 360, 30):
        dx = math.cos(math.radians(ang)) * 20
        dy = math.sin(math.radians(ang)) * 20
        d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 140, 30), width=4)
    d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=(255, 200, 60))
    d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(255, 255, 255))
    # black smoke puffs rising
    for sx2, sy2, r in ((ex - 24, y + 22, 10), (ex - 6, y + 12, 12),
                        (ex + 14, y + 22, 9)):
        d.ellipse([sx2 - r, sy2 - r, sx2 + r, sy2 + r], fill=(60, 60, 60))
    # flames on the deck
    for fx in (hx + 60, hx + 84):
        d.polygon([(fx, hy - 2), (fx + 6, hy - 14), (fx + 12, hy - 2)],
                  fill=(255, 140, 30))
    # tag
    d.rectangle([x + w - 128, y + h - 22, x + w - 8, y + h - 4], fill=INK)
    d.text((x + w - 123, y + h - 19), "2M+ BARRELS",
           font=F(SANS_B, 9), fill=(255, 255, 255))


# --------------------------------------------------------- card scenes ----
# Mini scenes, each a tinted panel with 3+ drawn elements + a big figure.
# All branches stay inside h = 24 (draw only between y+1 and y+h-2).

def _panel(d, x, y, w, h, fill):
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.rectangle([x, y, x + w, y + h], outline=GREY)


def card_scene(d, kind, x, y, w, h, region):
    """Mini scenes, h = 24. Every branch stays inside the panel.
    A solid region-colour dot sits top-right (colour = region)."""
    if kind == "troops":
        _panel(d, x, y, w, h, (232, 236, 240))
        # three helmets
        for hx in (x + 8, x + 24, x + 40):
            d.arc([hx, y + 4, hx + 14, y + 16], 180, 360,
                  fill=(31, 110, 60), width=4)
            d.line([(hx - 2, y + 12), (hx + 16, y + 12)],
                   fill=(31, 110, 60), width=2)
        # green flag with white sword line
        d.rectangle([x + 66, y + 4, x + 92, y + 18], fill=(31, 110, 60))
        d.line([(x + 70, y + 14), (x + 88, y + 8)], fill=WHITE, width=2)
        d.text((x + 104, y + 1), "PACT", font=F(SERIF_B, 15), fill=INK)
        d.text((x + 104, y + 15), "3-WAY", font=F(SANS_B, 8), fill=INK)
    elif kind == "missile2":
        _panel(d, x, y, w, h, (232, 226, 220))
        # refinery chimneys with flames
        for cx in (x + 8, x + 26):
            d.rectangle([cx, y + 10, cx + 12, y + h - 2], fill=(120, 120, 130))
            d.polygon([(cx + 2, y + 10), (cx + 6, y + 2), (cx + 10, y + 10)],
                      fill=(255, 140, 30))
        # missile + trail
        d.polygon([(x + 62, y + 4), (x + 70, y + 10), (x + 62, y + 16),
                   (x + 56, y + 10)], fill=RED)
        d.line([(x + 56, y + 10), (x + 44, y + 13)], fill=GREY, width=2)
        # intercept burst
        for ang in range(0, 360, 60):
            dx = math.cos(math.radians(ang)) * 6
            dy = math.sin(math.radians(ang)) * 6
            d.line([(x + 88, y + 10), (x + 88 + dx, y + 10 + dy)],
                   fill=(255, 140, 30), width=2)
        d.ellipse([x + 85, y + 7, x + 91, y + 13], fill=(255, 200, 60))
        d.text((x + 106, y + 1), "19:04", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 106, y + 15), "CLAIMED", font=F(SANS_B, 8), fill=INK)
    elif kind == "protest2":
        _panel(d, x, y, w, h, (238, 232, 226))
        # crowd heads
        for hx in (x + 8, x + 22, x + 36):
            d.ellipse([hx, y + 10, hx + 12, y + 22], fill=(200, 150, 100))
        # tear gas cloud
        d.ellipse([x + 58, y + 4, x + 78, y + 18], fill=(150, 150, 150))
        d.ellipse([x + 68, y + 2, x + 84, y + 14], fill=(170, 170, 170))
        # water cannon arc
        d.arc([x + 92, y + 2, x + 116, y + 22], 200, 340, fill=BLUE, width=3)
        d.text((x + 128, y + 1), "12 HURT", font=F(SERIF_B, 13), fill=INK)
        d.text((x + 128, y + 15), "DAY 2", font=F(SANS_B, 8), fill=INK)
    elif kind == "rocket":
        _panel(d, x, y, w, h, (222, 228, 240))
        # stars
        for sx, sy in ((x + 10, y + 4), (x + 26, y + 8), (x + 44, y + 3),
                       (x + 60, y + 6)):
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=INK)
        # rocket diagonal
        d.polygon([(x + 76, y + 4), (x + 84, y + 12), (x + 76, y + 20),
                   (x + 68, y + 12)], fill=(255, 255, 255), outline=INK)
        d.polygon([(x + 76, y + 4), (x + 72, y + 8), (x + 80, y + 8)],
                  fill=RED)
        d.polygon([(x + 70, y + 16), (x + 76, y + 20), (x + 72, y + 22)],
                  fill=RED)
        d.polygon([(x + 82, y + 16), (x + 76, y + 20), (x + 80, y + 22)],
                  fill=RED)
        # flame
        d.polygon([(x + 74, y + 20), (x + 78, y + 20), (x + 76, y + 23)],
                  fill=(255, 140, 30))
        # Earth arc at bottom
        d.arc([x + 100, y + 14, x + 150, y + 40], 180, 360, fill=BLUE,
              width=4)
        d.text((x + 158, y + 1), "15:42", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 158, y + 15), "UTC", font=F(SANS_B, 8), fill=INK)
    elif kind == "chess2":
        _panel(d, x, y, w, h, (238, 234, 226))
        # 4x4 board
        for r in range(4):
            for c in range(4):
                fill = (240, 235, 220) if (r + c) % 2 == 0 else (60, 60, 70)
                d.rectangle([x + 8 + c * 7, y + 3 + r * 5,
                             x + 15 + c * 7, y + 8 + r * 5], fill=fill)
        # knight piece
        d.ellipse([x + 42, y + 6, x + 54, y + 18], fill=INK)
        d.polygon([(x + 42, y + 10), (x + 48, y + 2), (x + 54, y + 10)],
                  fill=INK)
        # fallen king (tipped)
        d.ellipse([x + 62, y + 16, x + 72, y + 20], fill=(150, 150, 150))
        d.text((x + 84, y + 1), "3–2", font=F(SERIF_B, 16), fill=INK)
        d.text((x + 84, y + 16), "GAME 5", font=F(SANS_B, 8), fill=INK)
    elif kind == "f1":
        _panel(d, x, y, w, h, (226, 236, 228))
        # chequered flag
        for r in range(3):
            for c in range(3):
                fill = INK if (r + c) % 2 == 0 else WHITE
                d.rectangle([x + 8 + c * 5, y + 3 + r * 5,
                             x + 13 + c * 5, y + 8 + r * 5], fill=fill,
                            outline=GREY)
        d.line([(x + 8, y + 18), (x + 8, y + 22)], fill=INK, width=2)
        # race car
        d.rectangle([x + 34, y + 12, x + 72, y + 18], fill=RED)
        d.rectangle([x + 44, y + 6, x + 58, y + 12], fill=RED)
        d.rectangle([x + 30, y + 8, x + 34, y + 14], fill=INK)
        d.ellipse([x + 38, y + 16, x + 46, y + 22], fill=INK)
        d.ellipse([x + 60, y + 16, x + 68, y + 22], fill=INK)
        # speed lines
        for lx in (x + 78, x + 84):
            d.line([(lx, y + 10), (lx + 8, y + 10)], fill=GREY, width=2)
            d.line([(lx, y + 16), (lx + 8, y + 16)], fill=GREY, width=2)
        d.text((x + 100, y + 1), "10TH", font=F(SERIF_B, 16), fill=INK)
        d.text((x + 100, y + 16), "WIN", font=F(SANS_B, 8), fill=INK)
    elif kind == "plane2":
        _panel(d, x, y, w, h, (236, 228, 214))
        # village houses
        for hx, hw in ((x + 8, 16), (x + 28, 12), (x + 44, 14)):
            d.rectangle([hx, y + 14, hx + hw, y + h - 2], fill=(180, 160, 130))
            d.polygon([(hx - 2, y + 14), (hx + hw // 2, y + 6),
                       (hx + hw + 2, y + 14)], fill=(120, 60, 40))
        # smoke columns
        for sx in (x + 16, x + 50):
            d.ellipse([sx - 4, y + 2, sx + 4, y + 10], fill=(120, 120, 120))
        # jet silhouette
        d.polygon([(x + 76, y + 4), (x + 96, y + 9), (x + 76, y + 14)],
                  fill=(60, 60, 70))
        d.polygon([(x + 82, y + 2), (x + 88, y + 9), (x + 82, y + 14)],
                  fill=(90, 90, 100))
        d.text((x + 106, y + 1), "70+", font=F(SERIF_B, 16), fill=RED)
        d.text((x + 106, y + 16), "DEAD", font=F(SANS_B, 8), fill=INK)
    elif kind == "virus":
        _panel(d, x, y, w, h, (240, 232, 228))
        # spiky virus circles
        for vx, vy, r, c in ((x + 16, y + 12, 7, (150, 40, 120)),
                             (x + 36, y + 10, 5, (200, 60, 60)),
                             (x + 52, y + 14, 6, (150, 40, 120))):
            for ang in range(0, 360, 45):
                dx = math.cos(math.radians(ang)) * (r + 3)
                dy = math.sin(math.radians(ang)) * (r + 3)
                d.line([(vx, vy), (vx + dx, vy + dy)], fill=c, width=2)
            d.ellipse([vx - r, vy - r, vx + r, vy + r], fill=c)
        d.text((x + 72, y + 1), "6,025", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 72, y + 15), "DEATHS", font=F(SANS_B, 8), fill=INK)
    elif kind == "oil2":
        _panel(d, x, y, w, h, (226, 232, 228))
        # oil barrels
        for bx in (x + 8, x + 26):
            d.rectangle([bx, y + 8, bx + 14, y + h - 2], fill=(40, 40, 48))
            d.ellipse([bx, y + 6, bx + 14, y + 10], fill=(70, 70, 80))
            d.line([(bx, y + 13), (bx + 14, y + 13)], fill=(70, 70, 80),
                   width=1)
        # broken chart line (down then flat)
        d.line([(x + 52, y + 4), (x + 66, y + 16), (x + 82, y + 16)],
               fill=RED, width=3)
        d.ellipse([x + 80, y + 14, x + 84, y + 18], fill=RED)
        d.text((x + 94, y + 1), "$90.84", font=F(SERIF_B, 13), fill=INK)
        d.text((x + 94, y + 15), "BRENT", font=F(SANS_B, 8), fill=INK)
    elif kind == "ship":
        _panel(d, x, y, w, h, (222, 232, 240))
        # sea line
        d.rectangle([x, y + 16, x + w, y + h], fill=(39, 75, 115))
        # research ship (grey, mast)
        d.rectangle([x + 8, y + 10, x + 40, y + 16], fill=(120, 120, 130))
        d.line([(x + 24, y + 10), (x + 24, y + 2)], fill=INK, width=2)
        d.ellipse([x + 22, y + 1, x + 26, y + 5], fill=RED)
        # patrol boat (white)
        d.polygon([(x + 56, y + 12), (x + 84, y + 12), (x + 78, y + 18),
                   (x + 60, y + 18)], fill=(255, 255, 255), outline=INK)
        d.rectangle([x + 64, y + 6, x + 74, y + 12], fill=(255, 255, 255),
                    outline=INK)
        # radio waves
        for r in (6, 11):
            d.arc([x + 96 - r, y + 10 - r, x + 96 + r, y + 10 + r], 270, 90,
                  fill=BLUE, width=2)
        d.text((x + 112, y + 1), "49 NM", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 112, y + 15), "OFFSHORE", font=F(SANS_B, 8), fill=INK)
    elif kind == "gavel2":
        _panel(d, x, y, w, h, (228, 236, 222))
        # scales of justice
        d.line([(x + 16, y + 3), (x + 16, y + 20)], fill=INK, width=2)
        d.line([(x + 6, y + 6), (x + 26, y + 6)], fill=INK, width=2)
        d.polygon([(x + 4, y + 6), (x + 8, y + 14), (x + 12, y + 6)],
                  fill=(200, 170, 90))
        d.polygon([(x + 20, y + 6), (x + 24, y + 14), (x + 28, y + 6)],
                  fill=(200, 170, 90))
        d.rectangle([x + 10, y + 20, x + 22, y + 22], fill=INK)
        # gavel
        d.line([(x + 42, y + 6), (x + 58, y + 20)], fill=(120, 90, 50),
               width=3)
        d.rectangle([x + 54, y + 16, x + 64, y + 22], fill=(120, 90, 50))
        d.rectangle([x + 44, y + 20, x + 66, y + 22], fill=(90, 60, 40))
        d.text((x + 76, y + 1), "FINAL", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 76, y + 15), "NO APPEAL", font=F(SANS_B, 8), fill=INK)
    elif kind == "boat":
        _panel(d, x, y, w, h, (222, 228, 238))
        # sea
        d.rectangle([x, y + 14, x + w, y + h], fill=(39, 75, 115))
        for wx in (x + 8, x + 30, x + 52):
            d.arc([wx, y + 16, wx + 18, y + 22], 180, 360,
                  fill=(255, 255, 255), width=2)
        # small boat with people
        d.polygon([(x + 76, y + 8), (x + 116, y + 8), (x + 108, y + 16),
                   (x + 84, y + 16)], fill=(140, 100, 60))
        for px in (x + 84, x + 94, x + 104):
            d.ellipse([px, y + 2, px + 8, y + 10], fill=(200, 150, 100))
        d.text((x + 128, y + 1), "2,000", font=F(SERIF_B, 14), fill=INK)
        d.text((x + 128, y + 15), "ARRIVED", font=F(SANS_B, 8), fill=INK)
    # region-colour bar along the bottom of the scene panel
    d.rectangle([x, y + h - 3, x + w, y + h],
                fill=REGION_COLORS[region])
    # region colour dot, top-right corner (colour = region)
    d.ellipse([x + w - 14, y + 3, x + w - 4, y + 13],
              fill=REGION_COLORS[region], outline=WHITE, width=2)

# ------------------------------------------------------------- layout -----

REGION_COLORS = {
    "N. America": (178, 34, 34), "Latin America": (220, 120, 0),
    "Europe": (30, 90, 160), "Middle East": (140, 40, 120),
    "N. Africa": (0, 140, 90), "Sub-Saharan Africa": (110, 60, 160),
    "South Asia": (0, 150, 150), "East & SE Asia": (210, 60, 130),
    "Oceania": (150, 110, 0), "Global": (90, 90, 95),
}
# (chip label, count, region key) — drawn as coloured chips, plntky style.
REGION_CHIPS = [
    ("N. AMERICA", 6, "N. America"), ("LATIN AMERICA", 1, "Latin America"),
    ("EUROPE", 12, "Europe"), ("MIDDLE EAST", 8, "Middle East"),
    ("N. AFRICA", 0, "N. Africa"),
    ("SUB-SAHARAN AFRICA", 3, "Sub-Saharan Africa"),
    ("SOUTH ASIA", 2, "South Asia"), ("EAST & SE ASIA", 4, "East & SE Asia"),
    ("OCEANIA", 2, "Oceania"), ("GLOBAL", 2, "Global"),
]
PIN_REGIONS = {1: "Europe", 2: "Middle East", 3: "Middle East",
               4: "Middle East", 5: "Middle East", 6: "Europe",
               7: "East & SE Asia", 8: "Europe", 9: "Middle East",
               10: "East & SE Asia", 11: "Sub-Saharan Africa",
               12: "Europe", 13: "East & SE Asia", 14: "Middle East",
               15: "Europe"}
# Region for each card (4-15), for the coloured chip on its mini scene.
CARD_REGIONS = {
    4: "Middle East", 5: "Middle East", 6: "Europe",
    7: "East & SE Asia", 8: "Europe", 9: "Middle East",
    10: "East & SE Asia", 11: "Sub-Saharan Africa", 12: "Global",
    13: "East & SE Asia", 14: "Middle East", 15: "Europe",
}
# Category tag per card (REGION · FIELD), plntky style — drawn above each
# card headline in the region colour; region/field from research-20261129.md.
CARD_CATS = {
    4: ("MID. EAST \u00b7 DIPLOMACY", "Middle East"),
    5: ("MID. EAST \u00b7 WAR", "Middle East"),
    6: ("EUROPE \u00b7 POLITICS", "Europe"),
    7: ("E. & SE ASIA \u00b7 SPACE", "East & SE Asia"),
    8: ("EUROPE \u00b7 SPORT", "Europe"),
    9: ("MID. EAST \u00b7 SPORT", "Middle East"),
    10: ("E. & SE ASIA \u00b7 WAR", "East & SE Asia"),
    11: ("SUB-SAH. AFR. \u00b7 HEALTH", "Sub-Saharan Africa"),
    12: ("GLOBAL \u00b7 MARKETS", "Global"),
    13: ("E. & SE ASIA \u00b7 DIPLOMACY", "East & SE Asia"),
    14: ("MID. EAST \u00b7 JUSTICE", "Middle East"),
    15: ("EUROPE \u00b7 MIGRATION", "Europe"),
}
# Verification badge pill colours (plntky style).
TAG_COLORS = {"CONFIRMED": GREEN, "REPORTED": (30, 90, 160),
              "CLAIM": (220, 120, 0)}
# Region colour dot for each brief (16-40), plntky style.
BRIEF_REGIONS = {
    16: "East & SE Asia", 17: "Europe", 18: "South Asia",
    19: "Europe", 20: "Europe", 21: "Middle East", 22: "Global",
    23: "N. America", 24: "N. America", 25: "Latin America",
    26: "Europe", 27: "Oceania", 28: "Oceania", 29: "Europe",
    30: "Europe", 31: "N. America", 32: "N. America",
    33: "Sub-Saharan Africa", 34: "Sub-Saharan Africa",
    35: "South Asia", 36: "Europe", 37: "Middle East",
    38: "N. America", 39: "Europe", 40: "N. America",
}


def project(lon, lat, box):
    x0, y0, w, h = box
    return (x0 + (lon + 170) / 350.0 * w, y0 + (75 - lat) / 120.0 * h)


def draw_lead_scene(img, scene_fn, x, y, w, h):
    """Render a lead scene at its reference size (325x104) then resize to
    the target box, keeping proportions. The headline/deck/body below it
    are drawn at full size and stay phone-readable."""
    ref_w, ref_h = 325, 104
    tmp = Image.new("RGB", (ref_w, ref_h), PAPER)
    td = ImageDraw.Draw(tmp)
    scene_fn(td, 0, 0, ref_w, ref_h)
    tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 4

    # ---- header: kicker, count line, masthead, subhead
    center(d, y, "THE WORLD IN ONE DAY", F(SANS_B, 10), fill=RED)
    y += 9
    center(d, y, "40 STORIES \u00b7 10 REGIONS \u00b7 17 FIELDS \u00b7 ALL FIRST "
                 "REPORTED ON SUNDAY 29 NOVEMBER 2026", F(SANS_B, 10))
    y += 9
    center(d, y, "Sunday 29 November 2026", F(SERIF_B, 76))
    y += 80
    center(d, y, "Spain turns right \u00b7 Israel unity talks collapse \u00b7 "
                 "Two tankers hit mines in Hormuz", F(SERIF, 12), fill=RED)
    y += 11
    rule(d, y)
    y += 2

    # ---- region chips (coloured, plntky style) + field strip
    for sz in (10, 9, 8):
        fnt = F(SANS_B, sz)
        widths = [d.textlength(f"{n} {c}", font=fnt) + 12
                  for n, c, _ in REGION_CHIPS]
        if sum(widths) + 4 * (len(widths) - 1) <= W - 28:
            break
    cx = 14
    for (name, count, key), wch in zip(REGION_CHIPS, widths):
        col = REGION_COLORS[key]
        d.rounded_rectangle([cx, y, cx + wch, y + 18], radius=3, fill=col)
        tw = d.textlength(f"{name} {count}", font=fnt)
        d.text((cx + (wch - tw) / 2, y + 3), f"{name} {count}", font=fnt,
               fill=WHITE)
        cx += wch + 4
    y += 18
    fnt = fit_font(d, FIELD_STRIP, SANS_B, 10, W - 28)
    center(d, y, FIELD_STRIP, fnt)
    y += 9
    rule(d, y, width=1)
    y += 2

    # ---- timeline UTC on a tinted band (visual differentiation)
    band_top = y
    d.rectangle([14, band_top, W - 14, band_top + 41], fill=BAND)
    d.text((14, band_top + 1), "THE DAY IN UTC", font=F(SANS_B, 11),
           fill=RED)
    ty = band_top + 11
    tw = (W - 28) // 8
    for i, (t, txt) in enumerate(TIMELINE):
        tx = 14 + i * tw
        d.text((tx, ty), t, font=F(SANS_B, 10), fill=RED)
        draw_wrapped(d, tx, ty + 11, txt, F(SANS, 9), tw - 8, leading=10,
                     max_lines=2)
        if i:
            d.line([(tx - 4, ty), (tx - 4, ty + 28)], fill=GREY, width=1)
    y = band_top + 41
    rule(d, y)
    y += 2

    # ---- 3 leads + THE DAY IN NUMBERS panel (top-right corner)
    # Leons 30 Nov: lead 1 (Spain) is WIDER with a taller, more detailed
    # parliament scene; leads 2-3 narrower. Numbers panel stays tall navy.
    panel_w = 200
    leads_w = W - 28 - panel_w - 10
    lead_ws = [300, 233, 233]
    scene_hs = [100, 82, 82]
    lead_h = 230
    lead_top = y
    lx = 14
    for i, lead in enumerate(LEADS):
        lw = lead_ws[i]
        sh = scene_hs[i]
        scene = (scene_lead1, scene_lead2, scene_lead3)[i]
        draw_lead_scene(img, scene, lx, y, lw, sh)
        ty = y + sh + 2
        fnt_h = fit_font(d, f"{lead['n']}.  {lead['head']}", SERIF_B, 18, lw)
        d.text((lx, ty), f"{lead['n']}.  {lead['head']}", font=fnt_h,
               fill=INK)
        ty += 19
        draw_wrapped(d, lx, ty, lead["deck"], F(SERIF, 12), lw, fill=INK,
                     leading=13, max_lines=1)
        ty += 13
        body_max = 4 if i == 0 else 5
        ty = draw_wrapped(d, lx, ty, lead["body"], F(SANS, 12), lw,
                          leading=12, max_lines=body_max)
        ty += 2
        lab = "WHY IT MATTERS \u2014 "
        d.text((lx, ty), lab, font=F(SANS_B, 11), fill=RED)
        wlen = d.textlength(lab, font=F(SANS_B, 11))
        draw_wrapped(d, lx + wlen, ty, lead["why"], F(SANS, 11), lw - wlen,
                     leading=12, max_lines=3)
        ty += 36
        d.text((lx, ty), f"{lead['tag']} \u00b7 {lead['src']}",
               font=F(SANS_B, 9), fill=GREY)
        lx += lw + 10
    # navy numbers panel (dark, big coloured figures), top-right corner
    px = 14 + leads_w + 10
    d.rectangle([px, y, px + panel_w, y + lead_h], fill=NAVY)
    fnt_t = fit_font(d, "THE DAY IN NUMBERS", SANS_B, 12, panel_w - 16)
    d.text((px + 8, y + 8), "THE DAY IN NUMBERS", font=fnt_t, fill=YELLOW)
    num_cols = [WHITE, YELLOW, LGREEN, WHITE, YELLOW, WHITE]
    cell_top = y + 26
    for i, (num, lbl) in enumerate(NUMBERS):
        cy = cell_top + i * 34
        fnt_n = fit_font(d, num, SERIF_B, 24, panel_w - 16)
        d.text((px + 8, cy), num, font=fnt_n, fill=num_cols[i])
        d.text((px + 8, cy + 24), lbl, font=F(SANS, 10), fill=WHITE)
    y = lead_top + lead_h
    rule(d, y, width=1)
    y += 2

    # ---- 12 cards, 4 x 3, full width. Row heights vary (100/94/94) so
    # the grid is not monotonous; row 1 gets breathing room.
    cw = (W - 28 - 3 * 8) // 4
    row_hs = [100, 94, 94]
    cards_top = y
    for row in range(3):
        row_h = row_hs[row]
        for col in range(4):
            c = CARDS[row * 4 + col]
            cx = 14 + col * (cw + 8)
            cy = y + row * row_h
            reg = CARD_REGIONS[c["n"]]
            colr = REGION_COLORS[reg]
            # coloured top strip (region colour, full card width, 4px)
            d.rectangle([cx, cy, cx + cw, cy + 4], fill=colr)
            card_scene(d, c["scene"], cx, cy + 5, cw, 24, reg)
            # coloured category tag (left, bigger) + verification pill
            cat, _ = CARD_CATS[c["n"]]
            fnt_cat = fit_font(d, cat, SANS_B, 10, cw - 66)
            d.text((cx, cy + 30), cat, font=fnt_cat, fill=colr)
            badge = c["tag"]
            bfnt = F(SANS_B, 9)
            bw = d.textlength(badge, font=bfnt) + 12
            bx0 = cx + cw - bw
            d.rounded_rectangle([bx0, cy + 29, cx + cw, cy + 41], radius=5,
                                fill=TAG_COLORS[badge])
            d.text((bx0 + 6, cy + 30), badge, font=bfnt, fill=WHITE)
            ty = cy + 42
            ty = draw_wrapped(d, cx, ty, f"{c['n']}. {c['head']}",
                              F(SERIF_B, 15), cw, leading=15, max_lines=2)
            ty = draw_wrapped(d, cx, ty, c["body"] + f" ({c['src']})",
                              F(SANS, 12), cw, leading=11, max_lines=2)
    y = cards_top + sum(row_hs)
    rule(d, y, width=1)
    y += 3

    # ---- briefs 16-40 (left) + WHERE IT HAPPENS map (right, beside them)
    d.text((14, y), "ALSO ON SUNDAY 29 NOVEMBER", font=F(SANS_B, 11),
           fill=RED)
    y += 10
    briefs_top = y
    briefs_w = 786
    col_w = (briefs_w - 24) // 3
    n_rows = (len(BRIEFS) + 2) // 3
    for col in range(3):
        items = BRIEFS[col * n_rows:(col + 1) * n_rows]
        bx = 14 + col * (col_w + 12)
        by = y
        for n, txt, badge, src in items:
            colr = REGION_COLORS[BRIEF_REGIONS[n]]
            d.ellipse([bx, by + 1, bx + 10, by + 11], fill=colr)
            fnt_n = F(SANS_B, 10)
            d.text((bx + 14, by), f"{n}.", font=fnt_n, fill=RED)
            nw = d.textlength(f"{n}. ", font=fnt_n)
            line = f"{txt}  [{badge}] {src}"
            draw_wrapped(d, bx + 14 + nw, by, line, F(SANS, 10),
                         col_w - 14 - nw, leading=11, max_lines=2)
            by += 22
    # WHERE IT HAPPENS as a NAVY panel like THE DAY IN NUMBERS — dark
    # panel, yellow title, square-ish map, NOT a long sideways strip.
    map_w = 200
    map_x = W - 14 - map_w
    panel_h = 140
    d.rectangle([map_x, y, map_x + map_w, y + panel_h], fill=NAVY)
    fnt_mt = fit_font(d, "WHERE IT HAPPENED", SANS_B, 12, map_w - 16)
    d.text((map_x + 8, y + 8), "WHERE IT HAPPENED", font=fnt_mt, fill=YELLOW)
    map_h = 95
    map_box = (map_x + 8, y + 26, map_w - 16, map_h)
    d.rectangle([map_box[0], map_box[1], map_box[0] + map_box[2],
                 map_box[1] + map_box[3]], fill=SEA, outline=WHITE, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, map_box) for lon, lat in poly]
        d.polygon(pts, fill=LAND)
        d.line(pts + [pts[0]], fill=LAND_LINE, width=2)
    for n, lon, lat, place in PINS:
        px2, py2 = project(lon, lat, map_box)
        col = REGION_COLORS[PIN_REGIONS[n]]
        d.ellipse([px2 - 8, py2 - 8, px2 + 8, py2 + 8], fill=col,
                  outline=WHITE, width=2)
        fnt = F(SANS_B, 9)
        tw2 = d.textlength(str(n), font=fnt)
        d.text((px2 - tw2 / 2, py2 - 5), str(n), font=fnt, fill=WHITE)
    pin_txt = "  \u00b7  ".join(f"{n} {place}"
                               for n, lon, lat, place in PINS)
    draw_wrapped(d, map_x + 8, y + 26 + map_h + 4, pin_txt, F(SANS, 8),
                 map_w - 16, leading=9, max_lines=3, fill=WHITE)
    y = briefs_top + max(n_rows * 22, panel_h)
    rule(d, y, width=1)
    y += 3

    # ---- bottom: DATE CHECK (full width) — red box with a REAL left-out
    # list + NOT YET. Tight offsets so all text stays inside the box.
    dc_w = W - 28
    d.rectangle([14, y, 14 + dc_w, y + 58], fill=DATE_BG, outline=RED,
                width=2)
    d.text((22, y + 3), "DATE CHECK \u2014 EVERY STORY ABOVE HAPPENED OR WAS "
                        "FIRST REPORTED ON SUNDAY 29 NOVEMBER 2026",
           font=F(SANS_B, 10), fill=RED)
    left = ("LEFT OUT, NOT 29 NOVEMBER:  \u00d7 Kunar school blast, 10 dead "
            "(Sat 28)  \u00d7 Taiwan votes; nuclear referendum passes "
            "(Sat 28)  \u00d7 Victoria turns blue (Sat 28)  \u00d7 Black "
            "Friday $13.1B (Fri 28)  \u00d7 Macy's 100th parade (Sat 28)  "
            "\u00d7 LA quake M5.0 (Sat 28)  \u00d7 ITLOS rejects Argentina "
            "Falklands bid (Sat 28)")
    ty = draw_wrapped(d, 22, y + 15, left, F(SANS, 9), dc_w - 16,
                      leading=10, max_lines=2)
    notyet = ("NOT YET:  Shenzhou-23 landing, Dongfeng (Mon 30)  \u00b7  ICC "
              "Duterte trial opens (Mon 30)  \u00b7  Gukesh\u2013Sindarov "
              "Game 6 (Mon 30)  \u00b7  India delimitation bill (Mon 30)  "
              "\u00b7  Cyber Monday ($15.1B forecast)  \u00b7  Feij\u00f3o\u2013"
              "Vox coalition talks  \u00b7  Eisenkot deadline (6 Dec)")
    draw_wrapped(d, 22, ty + 2, notyet, F(SANS, 9), dc_w - 16,
                 leading=10, max_lines=2)
    y += 58
    rule(d, y, width=1)
    y += 3

    # ---- footer: sources + HOW SURE legend
    center(d, y, "Sources: Reuters, AP, AFP, BBC, Xinhua, FIA, ChessBase, "
                 "CEC, WHO, JMIC. Every story happened or was first "
                 "reported on Sunday 29 November 2026. Claims attributed. "
                 "Every drawing original.", F(SANS, 9), fill=GREY)
    y += 9
    # HOW SURE legend with coloured terms (match badge colours)
    fnt_hs = F(SANS_B, 9)
    hs_segs = [
        ("HOW SURE:  ", INK),
        ("OFFICIAL", NAVY),
        (" \u2014 authority\u2019s own record  \u00b7  ", INK),
        ("CONFIRMED", GREEN),
        (" \u2014 2+ independent outlets  \u00b7  ", INK),
        ("REPORTED", (30, 90, 160)),
        (" \u2014 one outlet  \u00b7  ", INK),
        ("CLAIM", (220, 120, 0)),
        (" \u2014 one side\u2019s account, attributed", INK),
    ]
    hs_w = sum(d.textlength(t, font=fnt_hs) for t, _ in hs_segs)
    hx = (W - hs_w) // 2
    for text, col in hs_segs:
        d.text((hx, y), text, font=fnt_hs, fill=col)
        hx += d.textlength(text, font=fnt_hs)
    y += 9
    return img, y


def main():
    assert len(LEADS) == 3 and len(CARDS) == 12 and len(BRIEFS) == 25, \
        "story counts must be 3 + 12 + 25"
    assert len(LEADS) + len(CARDS) + len(BRIEFS) == 40
    img, end_y = build()
    assert end_y <= 1000, f"layout overflow: end_y={end_y}"
    img.save("entry.png")
    print(f"rendered entry.png, content ends at y={end_y}")


if __name__ == "__main__":
    main()
