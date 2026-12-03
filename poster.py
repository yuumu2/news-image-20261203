"""Draw the competition front page with Pillow."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAPER, INK, RED, SLATE = "#FAF6EE", "#14161A", "#C8102E", "#5A6472"
RULE, PANEL = "#C9C2B5", "#FFFCF7"
WIDTH = 1024
LEFT, RIGHT = 28, 996
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

image = Image.new("RGB", (WIDTH, WIDTH), PAPER)
draw = ImageDraw.Draw(image)


@lru_cache
def font(size, bold=False):
    names = ("DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf")
    if not bold:
        names = ("DejaVuSans.ttf",) + names
    for name in names:
        try:
            return ImageFont.truetype(str(FONT_DIR / name), size)
        except OSError:
            continue
    return ImageFont.load_default()


def line(x, y, text, size, bold=False, color=INK, anchor="lt"):
    face = font(size, bold)
    left, top, right, bottom = draw.textbbox((x, y), text, font=face, anchor=anchor)
    if left < 0 or top < 0 or right > WIDTH or bottom > WIDTH:
        raise ValueError(f"Text extends outside the poster: {text}")
    draw.text((x, y), text, font=face, fill=color, anchor=anchor)


def wrap(text, width, face):
    lines = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and face.getlength(candidate) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    return lines + [current]


def block(x, y, width, text, size, max_lines, *, bold=False, color=INK,
          leading=3, minimum=None):
    minimum = size if minimum is None else minimum
    for points in range(size, minimum - 1, -1):
        face = font(points, bold)
        lines = wrap(text, width, face)
        if len(lines) <= max_lines and all(face.getlength(row) <= width for row in lines):
            for index, row in enumerate(lines):
                line(x, y + index * (points + leading), row, points, bold, color)
            return y + len(lines) * (points + leading) - leading
    raise ValueError(f"Text does not fit {width}px × {max_lines} lines: {text}")


def rule(y, color=RULE, weight=1):
    draw.line((LEFT, y, RIGHT - 1, y), fill=color, width=weight)


def masthead():
    line(LEFT, 14, "THE WORLD ON ONE PAGE · ALL TIMES UTC", 18, True, RED)
    block(LEFT, 36, RIGHT - LEFT, "THURSDAY 3 DECEMBER 2026", 61, 1,
          bold=True, minimum=45)
    rule(85, INK, 2)
    line(LEFT, 94, "ONE DAY IN 15 STORIES", 30, True)
    line(RIGHT, 102, "15 STORIES · 5 REGIONS · 8 FIELDS · EVERY STORY SOURCED, DATED & TAGGED",
         13, color=SLATE, anchor="rt")
    block(LEFT, 126, RIGHT - LEFT,
          "Strikes kill at least 17 in Ukraine as NATO meets, NASA's Europa Clipper swings past Earth, "
          "and India's upper house takes up a bigger parliament — one Thursday, fifteen stories.",
          16, 2)


def numbers():
    entries = [
        ("17+", "people killed in Russia's latest strikes across Ukraine"),
        ("60", "Patriot interceptors Ukraine seeks, awaiting Pentagon approval"),
        ("3,140 km", "Europa Clipper's closest pass to Earth on Thursday"),
        ("850", "proposed new maximum size of India's Lok Sabha"),
        ("$50B", "plea for a new US air traffic control system"),
    ]
    rule(166, INK)
    for index, (value, label) in enumerate(entries):
        x = LEFT + round(index * (RIGHT - LEFT) / 5)
        if index:
            draw.line((x, 174, x, 229), fill=RULE)
        line(x + 10, 173, value, 34, True, RED if index in (0, 2) else INK)
        block(x + 10, 205, 175, label, 12, 2, minimum=10, color=SLATE, leading=2)
    rule(235, INK)


STORIES = [
    ("EUROPE", "CONFLICT", "REPORTED", "Reuters",
     "Russia's strikes kill at least 17 across Ukraine",
     "Kyiv says 10 killed and 50+ injured in a day of drone strikes; Zelensky appeals for more air defences."),
    ("SPACE", "SCIENCE", "OFFICIAL", "NASA",
     "Europa Clipper slingshots past Earth toward Jupiter",
     "Closest pass at 3:14 p.m. EST, about 3,140 km up, west of Africa; arrival at Jupiter due in 2030."),
    ("MIDDLE EAST", "POLITICS", "REPORTED", "Al Jazeera",
     "Eisenkot–Bennett pact shakes Netanyahu's hold on power",
     'The opposition pact directly challenges the PM, who answered by calling for "Zionist unity".'),
    ("ASIA", "POLITICS", "REPORTED", "The Hindu",
     "India's delimitation bills reach the Rajya Sabha",
     "The upper house takes up bills raising the Lok Sabha cap from 550 toward 850; 363 MPs backed them on Tuesday."),
    ("EUROPE", "POLITICS", "REPORTED", "UA.NEWS",
     "EU ministers weigh new visa curbs on Russians",
     "Interior ministers discuss tighter visas for tourists, athletes and military personnel."),
    ("NORTH AMERICA", "POLITICS", "REPORTED", "PBS News",
     "Congress passes bill to force release of more Epstein records",
     "House and Senate back the release, letting states and victims sue the federal government."),
    ("EUROPE", "ENERGY", "OFFICIAL", "FuelCellWorks",
     "Fourth EU Hydrogen Bank auction opens",
     "The next round of EU support for green hydrogen production."),
    ("NORTH AMERICA", "DISASTER", "REPORTED", "Washington State Standard",
     "Trump approves disaster aid for Washington wildfires",
     "The governor says the state is getting virtually all the aid it requested."),
    ("NORTH AMERICA", "TECHNOLOGY", "CLAIM", "Times of India",
     "Parents sue Google over Gemini AI in schools",
     "The suit seeks the assistant's removal from classrooms."),
    ("NORTH AMERICA", "AVIATION", "REPORTED", "PBS News",
     "Duffy pleads for $50B air traffic control rebuild",
     "A plea to fund a new US air traffic control system."),
    ("ASIA", "MARKETS", "REPORTED", "Bloomberg",
     "Asian stocks set for modest gains as chip rally pauses",
     "Investors rotate out of chipmakers after a mixed Wall Street session."),
]
TRUST = {"OFFICIAL": "#1E7A46", "REPORTED": "#3E5C82", "CLAIM": "#B07C10"}


def icon(number, x, y, size):
    tile = Image.new("RGBA", (52, 52))
    pen = ImageDraw.Draw(tile)
    pen.rounded_rectangle((0, 0, 51, 51), radius=7, fill="#F3EADF")
    if number == 1:
        pen.polygon([(13, 32), (18, 19), (28, 17), (38, 8), (44, 8), (44, 15),
                     (35, 25), (33, 35), (21, 40)], fill=INK)
        pen.polygon([(13, 34), (19, 40), (8, 45)], fill=RED)
    elif number == 2:
        pen.ellipse((5, 22, 34, 48), outline=INK, width=3)
        pen.arc((11, 21, 27, 49), 50, 280, fill=INK, width=2)
        pen.line((7, 36, 32, 36), fill=INK, width=2)
        pen.rectangle((27, 12, 48, 18), fill=RED)
        pen.rectangle((34, 8, 41, 22), fill=INK)
    elif number == 3:
        for pole, top, color in [(10, 10, INK), (30, 17, RED)]:
            pen.line((pole, top, pole, 43), fill=INK, width=3)
            pen.polygon([(pole, top), (pole + 17, top + 4), (pole + 17, top + 16),
                         (pole, top + 12)], fill=color)
    elif number == 4:
        pen.pieslice((11, 11, 41, 43), 180, 360, fill=INK)
        pen.line((26, 6, 26, 15), fill=INK, width=3)
        pen.rectangle((8, 28, 44, 31), fill=RED)
        for column in (12, 24, 36):
            pen.rectangle((column, 32, column + 4, 42), fill=INK)
        pen.rectangle((8, 43, 44, 46), fill=INK)
    elif number == 5:
        pen.rounded_rectangle((11, 6, 41, 46), radius=4, fill=INK)
        pen.ellipse((17, 13, 35, 31), outline=PANEL, width=2)
        pen.ellipse((22, 13, 30, 31), outline=PANEL)
        pen.line((17, 22, 35, 22), fill=PANEL)
        pen.line((20, 37, 32, 37), fill=PANEL, width=2)
    elif number == 6:
        pen.line([(7, 41), (7, 12), (23, 12), (29, 18), (45, 18), (45, 41),
                  (7, 41)], fill=INK, width=3, joint="curve")
        pen.line((8, 24, 45, 24), fill=RED, width=3)
    elif number == 7:
        pen.polygon([(26, 6), (12, 27), (40, 27)], fill=INK)
        pen.ellipse((11, 17, 41, 46), fill=INK)
        pen.arc((16, 24, 34, 41), 85, 177, fill=PANEL, width=2)
    elif number == 8:
        pen.polygon([(24, 5), (35, 19), (38, 13), (45, 31), (40, 43),
                     (28, 47), (14, 42), (8, 33), (11, 23), (16, 30)], fill=RED)
        pen.polygon([(27, 26), (34, 37), (30, 45), (22, 43), (19, 37)], fill=PANEL)
    elif number == 9:
        pen.polygon([(5, 12), (17, 11), (26, 16), (35, 11), (47, 12), (47, 40),
                     (36, 38), (26, 43), (16, 38), (5, 40)], fill=INK)
        pen.line((26, 17, 26, 38), fill=PANEL, width=2)
        for row in (21, 28):
            pen.line([(10, row), (17, row), (22, row + 3)], fill=PANEL, width=2)
            pen.line([(30, row + 3), (35, row), (42, row)], fill=PANEL, width=2)
    elif number == 10:
        pen.polygon([(10, 12), (42, 12), (36, 25), (32, 25), (34, 45),
                     (18, 45), (20, 25), (16, 25)], fill=INK)
        for column in (17, 24, 31):
            pen.rectangle((column, 15, column + 4, 19), fill=PANEL)
        pen.line((26, 7, 26, 12), fill=RED, width=3)
    else:
        pen.line([(9, 9), (9, 42), (45, 42)], fill=INK, width=3)
        pen.line([(14, 34), (23, 25), (30, 29), (43, 12)], fill=RED, width=3)
        pen.polygon([(33, 13), (44, 10), (44, 21)], fill=RED)
    tile = tile.resize((size, size), Image.Resampling.LANCZOS)
    image.paste(tile, (x, y), tile)


def badge(x, y, number, radius, size):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=RED)
    line(x, y, str(number), size, True, "#FFFFFF", "mm")


def chip(right, y, text, size):
    width = round(font(size, True).getlength(text)) + 10
    draw.rounded_rectangle((right - width, y, right, y + size + 5), radius=4,
                           fill=TRUST[text])
    line(right - width / 2, y + (size + 5) / 2, text, size, True, "#FFFFFF", "mm")
    return right - width


def card(number, x, y, width, height, lead):
    region, field, trust, source, headline, support = STORIES[number - 1]
    draw.rectangle((x, y, x + width - 1, y + height - 1), fill=PANEL, outline=RULE)
    pad = 9 if lead else 7
    inner = width - 2 * pad
    right = x + width - pad
    icon_size = 47 if lead else 29
    icon(number, x + pad, y + pad, icon_size)
    badge(right - 10, y + 17, number, 10 if lead else 9, 11)
    block(x + pad + icon_size + 7, y + 14, inner - icon_size - 29,
          f"{region} · {field}", 12 if lead else 10, 2, bold=True, color=RED,
          leading=2)
    head_end = block(x + pad, y + (58 if lead else 37), inner, headline,
                     19 if lead else 14, 2 if lead else 3, bold=True,
                     minimum=16 if lead else 13, leading=1)
    support_end = block(x + pad, head_end + 3, inner, support, 13 if lead else 10,
                        2 if lead else 3, color=SLATE, minimum=10, leading=1)
    footer_y = y + height - (21 if lead else 19)
    if support_end > footer_y:
        raise ValueError(f"Story {number} support ends at {support_end}, footer starts at {footer_y}")
    chip_left = chip(right, footer_y, trust, 10 if lead else 9)
    source_size = 11 if lead else 10
    source_width = chip_left - x - pad - 4
    source_rows = wrap(source, source_width, font(source_size))
    source_y = footer_y + (2 if len(source_rows) == 1 else -3)
    if source_y < support_end:
        raise ValueError(f"Story {number} source overlaps its support")
    block(x + pad, source_y, source_width, source, source_size, 2, leading=0)


def cards():
    for number in range(1, 7):
        row, column = divmod(number - 1, 3)
        card(number, LEFT + column * 326, 241 + row * 155, 316, 150, True)
    for number in range(7, 12):
        column = number - 7
        x = LEFT + round(column * 196.1)
        card(number, x, 553, 184, 139, False)


# Schematic world coastline on an equirectangular grid.
LAND = """
....................................................................................................
....................................................................................................
.........................................#..........................................................
..........................#........########.........................................................
.................#.......##......###########........................#.......#.......................
................############..#############..........#.......#....#############........#............
...............#############...###########..........###....##################################.......
.........#################################........#####..#######################################....
........#######################.#########.........#####..##########################################.
.......#########################.#######.......#.######.###########################################.
......##########################..#####........########.############################################
..#############################......#........########.########################################.....
..############################................################################################......
.####....####################...................##########################################..#.......
.##.......#################....................###########################################..........
#..........################...................############################################..........
..............##############..................###########################################...........
..............##############.................#########################################.#............
...............###########..................##########################################..............
...............##########...................#######################################.................
...............########.....................###################...#######...#######.................
................#######....................####################....#####.....#####..................
................#######....................####################....#####.....#####..................
.................###.#.....#................##################......###.......###...................
...................#.###########.............################.........#.......###...................
......................###########.............##############...................###..................
......................############................##########.....................#######............
........................############...............########.#.....................########..........
.........................##############............########.#.......................######...#......
.........................##############............###########....................############......
..........................############..............######..#.....................#############.....
..........................############..............#####...#.....................#############.....
...........................##########...............#####........................###############....
...........................#########...................#.........................###############....
...........................########................................................#.....######.....
...........................#######........................................................#####...##
...........................######................................................................###
...........................######................................................................##.
............................####................................................................###.
.............................#......................................................................
............#......................#........................#...................#...................
#################...........########################################################################
####################################################################################################
####################################################################################################
""".strip().splitlines()


def geography():
    rule(700, INK)
    line(LEFT, 708, "WHERE IT HAPPENED", 16, True)
    line(LEFT, 729, "EUROPE 3 · N AMERICA 4 · ASIA 2 · MIDDLE EAST 1 · SPACE 1",
         12, color=SLATE)
    map_x, map_y, map_w, map_h = 38, 745, 555, 115
    for row, cells in enumerate(LAND):
        for col, cell in enumerate(cells):
            if cell == "#":
                x = map_x + (col + 0.5) * map_w / len(cells)
                y = map_y + (row + 0.5) * map_h / len(LAND)
                draw.ellipse((x - 1.1, y - 1, x + 1.1, y + 1), fill="#B8BCC1")
    pins = [
        (50.4, 30.5, 0, -6), (14.0, -25.0, 0, 0), (31.8, 35.2, 5, 5),
        (28.6, 77.2, 0, 0), (50.8, 4.4, -8, -5), (38.9, -77.0, -9, -5),
        (51.5, 5.5, 6, 6), (47.4, -120.5, 0, -8), (37.5, -122.0, 0, 8),
        (39.5, -76.5, 10, 6), (35.7, 139.7, 0, 0),
    ]
    positions = []
    for number, (lat, lon, dx, dy) in enumerate(pins, 1):
        x = round(map_x + (lon + 180) / 360 * map_w)
        y = round(map_y + (90 - lat) / 180 * map_h)
        draw.line((x, y, x + dx, y + dy), fill=RED)
        positions.append((number, x + dx, y + dy))
    for index, (number, x, y) in enumerate(positions):
        if any((x - other_x) ** 2 + (y - other_y) ** 2 < 18 ** 2
               for _, other_x, other_y in positions[:index]):
            raise ValueError(f"Map pin {number} is too close to another pin")
        badge(x, y, number, 8, 9)

    draw.line((610, 708, 610, 858), fill=RULE)
    line(626, 708, "THE DAY IN UTC", 16, True)
    entries = [
        ("OVERNIGHT", "Drone strikes on Kyiv kill 10 and injure more than 50, authorities say"),
        ("MORNING", "EU interior ministers gather to weigh new visa curbs on Russians"),
        ("DAYTIME", "India's Rajya Sabha takes up the delimitation bills passed Tuesday"),
        ("20:14 UTC", "Europa Clipper's closest pass to Earth — 3:14 p.m. EST, west of Africa"),
        ("EVENING", "NATO ministers meet in Brussels as Poland presses for missile shootdowns"),
    ]
    draw.line((629, 737, 629, 847), fill=RULE)
    for index, (time, detail) in enumerate(entries):
        y = 732 + index * 26
        draw.ellipse((626, y + 2, 632, y + 8), fill=RED)
        line(640, y, time, 11, True, RED)
        block(719, y, RIGHT - 719, detail, 12, 2, leading=0)


def closing_bands():
    rule(863, INK)
    line(LEFT, 871, "HOW SURE WE ARE", 13, True)
    for index, label in enumerate(("OFFICIAL = primary/official source",
                                   "REPORTED = established newsroom",
                                   "CLAIM = single source, unverified")):
        line(LEFT, 889 + index * 12, label, 11, color=SLATE)
    draw.line((295, 871, 295, 923), fill=RULE)
    line(307, 872, "DATE CHECK — SEEN IN THURSDAY'S ROUNDUPS, NOT FROM THURSDAY, LEFT OUT:",
         11, True)
    block(307, 890, RIGHT - 307,
          "Warren Buffett died Tue 1 Dec · Michael Caine died Tue 1 Dec · "
          "'Slopaganda' named Oxford Word of the Year Mon 1 Dec · Kim–Xi talks in Beijing Mon 1 Dec · "
          "NZ–India Test series ended Tue 1 Dec · ESA Gaia star release Wed 2 Dec · "
          "PNG voted down Bougainville's bid Wed 2 Dec · 224-dead Mauritania boat toll confirmed Wed 2 Dec",
          11, 3, color=SLATE, leading=1)
    rule(928, INK)
    line(LEFT, 935, "ALSO ON THURSDAY — 4 MORE STORIES", 16, True)
    rule(954)
    items = [
        ("EUROPE", "EU Competitiveness Council opens in Brussels (Thu–Fri): 'Made in Europe' plan"),
        ("EUROPE", "Choose Europe 2026 conference opens in Berlin: research, innovation and talent"),
        ("N AMERICA", "US Capitol Christmas Tree lit on the West Lawn — the first tree from Idaho"),
        ("N AMERICA", "Tesla holds its 2026 annual meeting on Thursday"),
    ]
    for index, (tag, headline) in enumerate(items):
        row, column = divmod(index, 2)
        x, y = LEFT + column * 490, 960 + row * 15
        line(x, y + 1, tag, 10, True, RED)
        tag_width = round(font(10, True).getlength(tag)) + 8
        block(x + tag_width, y, 478 - tag_width, headline, 12, 1, minimum=8)
    rule(992)
    line(LEFT, 1000,
         "Compiled on Thursday 3 December 2026, as the day unfolded · Sources named on every card · Pictures drawn in code, not photos",
         12, color=SLATE)


def main():
    masthead()
    numbers()
    cards()
    geography()
    closing_bands()
    image.save(Path(__file__).with_name("entry_image.jpg"), quality=88, subsampling=0)


if __name__ == "__main__":
    main()
