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
    line(RIGHT, 102, "15 STORIES · 7 REGIONS · 8 FIELDS · EVERY STORY SOURCED, DATED & TAGGED",
         13, color=SLATE, anchor="rt")
    block(LEFT, 126, RIGHT - LEFT,
          "Russia's strikes kill at least 24 in Ukraine, Iran threatens US data centres over Hormuz, "
          "and Nepal declares 3,915 missing dead — one Thursday, fifteen stories.",
          16, 2)


def numbers():
    entries = [
        ("24+", "people killed across Ukraine in Russia's latest strikes"),
        ("3,915", "people missing in Nepal's August floods, declared dead on Thursday"),
        ("500", "Gaza stabilisation troops the force says it can deploy within 60 days"),
        ("€112bn", "EU output lost to the summer's extreme weather, a study published Thursday says"),
        ("3,140 km", "Europa Clipper's closest pass to Earth on Thursday"),
    ]
    rule(166, INK)
    for index, (value, label) in enumerate(entries):
        x = LEFT + round(index * (RIGHT - LEFT) / 5)
        if index:
            draw.line((x, 174, x, 229), fill=RULE)
        line(x + 10, 173, value, 34, True, RED if index in (0, 2) else INK)
        if len(wrap(label, 175, font(10))) > 2:
            block(x + 10, 205, 175, label, 10, 3, color=SLATE, leading=0)
        else:
            block(x + 10, 205, 175, label, 12, 2, minimum=10, color=SLATE, leading=2)
    rule(235, INK)


STORIES = [
    ("EUROPE", "CONFLICT", "REPORTED", "Democracy Now! / UN / Al Jazeera",
     "Russia's strikes kill at least 24 across Ukraine; Kyiv hit for a third straight day",
     "Among the most intense strikes on Kyiv since 2022, the UN says; Germany's embassy was damaged."),
    ("MIDDLE EAST", "CONFLICT", "REPORTED", "Democracy Now!",
     "Iran threatens AI data centres as Hormuz fighting escalates",
     "The IRGC says another tanker exploded on an Iranian mine in the strait; Tehran vows to hit US data centres."),
    ("SPACE", "SCIENCE", "OFFICIAL", "NASA",
     "Europa Clipper slingshots past Earth on its way to Jupiter",
     "Closest pass at 3:14 p.m. EST, about 3,140 km up, west of Africa; arrival at Jupiter due in 2030."),
    ("MIDDLE EAST", "POLITICS", "REPORTED", "Reuters",
     "Gaza force to deploy up to 500 troops within 60 days",
     "Its commander says the first troops will secure sites and routes in Rafah, with a logistics base ready."),
    ("ASIA", "POLITICS", "REPORTED", "DW / DD News",
     "India's parliament passes the delimitation bills",
     "The Rajya Sabha approved them after a marathon debate, raising the Lok Sabha cap from 550 toward 850."),
    ("NORTH AMERICA", "POLITICS", "REPORTED", "Democracy Now!",
     "Congress passes bill to force release of more Epstein records",
     "The Senate voted unanimously and the House 419–4; the Epstein Files Act II now goes to President Trump."),
    ("ASIA", "DISASTER", "REPORTED", "Al Jazeera / AFP",
     "Nepal declares 3,915 missing flood victims dead",
     "Families can now claim compensation, months after August's glacier floods."),
    ("NORTH AMERICA", "TECHNOLOGY", "REPORTED", "Reuters",
     "Tech giants urge post-quantum encryption shift",
     "Eight tech giants back the NSA call to upgrade encryption against AI threats."),
    ("EUROPE", "CLIMATE", "REPORTED", "Wall Street Journal",
     "Europe's extreme summer may cost the EU €112bn",
     "A Mannheim study published Thursday puts the output loss near Bulgaria's annual output."),
    ("AFRICA", "POLITICS", "REPORTED", "DW",
     "African leaders push to end reliance on outside money",
     "In Accra, Mahama urges one African voice and gives the Accra Reset 60 days."),
    ("NORTH AMERICA", "TECHNOLOGY", "REPORTED", "AFP",
     "Nvidia's Huang grilled by US lawmakers",
     "Senators asked about alleged chip smuggling to China after his top lawyer contradicted him."),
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
        pen.polygon([(5, 20), (46, 20), (38, 29), (12, 29)], fill=INK)
        pen.rectangle((10, 11, 19, 19), fill=INK)
        pen.rectangle((22, 15, 39, 19), fill=RED)
        pen.line([(4, 34), (11, 31), (18, 34), (25, 31), (32, 34), (39, 31), (47, 34)],
                 fill=INK, width=2)
        pen.ellipse((34, 38, 43, 47), fill=RED)
        pen.line((38, 36, 38, 49), fill=RED, width=2)
        pen.line((31, 42, 46, 42), fill=RED, width=2)
    elif number == 3:
        pen.ellipse((5, 22, 34, 48), outline=INK, width=3)
        pen.arc((11, 21, 27, 49), 50, 280, fill=INK, width=2)
        pen.line((7, 36, 32, 36), fill=INK, width=2)
        pen.rectangle((27, 12, 48, 18), fill=RED)
        pen.rectangle((34, 8, 41, 22), fill=INK)
    elif number == 4:
        pen.polygon([(12, 25), (26, 20), (40, 25), (37, 39), (26, 47), (15, 39)],
                    fill=INK)
        pen.line((24, 6, 24, 34), fill=INK, width=3)
        pen.polygon([(25, 7), (42, 9), (42, 18), (25, 16)], fill=RED)
        pen.line([(20, 33), (25, 38), (33, 29)], fill=PANEL, width=3)
    elif number == 5:
        pen.pieslice((11, 11, 41, 43), 180, 360, fill=INK)
        pen.line((26, 6, 26, 15), fill=INK, width=3)
        pen.rectangle((8, 28, 44, 31), fill=RED)
        for column in (12, 24, 36):
            pen.rectangle((column, 32, column + 4, 42), fill=INK)
        pen.rectangle((8, 43, 44, 46), fill=INK)
    elif number == 6:
        pen.line([(7, 41), (7, 12), (23, 12), (29, 18), (45, 18), (45, 41),
                  (7, 41)], fill=INK, width=3, joint="curve")
        pen.line((8, 24, 45, 24), fill=RED, width=3)
    elif number == 7:
        pen.polygon([(8, 25), (22, 11), (36, 25)], fill=INK)
        pen.rectangle((13, 23, 31, 37), fill=INK)
        pen.rectangle((20, 26, 25, 33), fill=PANEL)
        pen.polygon([(5, 36), (13, 31), (22, 35), (30, 32), (36, 24), (45, 25),
                     (40, 32), (47, 36), (47, 44), (5, 44)], fill=RED)
    elif number == 8:
        pen.rounded_rectangle((16, 6, 36, 33), radius=9, outline=INK, width=4)
        pen.rounded_rectangle((10, 23, 42, 45), radius=4, fill=INK)
        pen.ellipse((22, 28, 30, 36), fill=PANEL)
        pen.line((26, 34, 26, 40), fill=PANEL, width=3)
    elif number == 9:
        pen.ellipse((10, 12, 27, 29), fill=RED)
        for ray in [(18, 5, 18, 9), (18, 32, 18, 37), (4, 20, 8, 20),
                    (29, 20, 32, 20), (7, 9, 10, 12), (27, 12, 30, 9),
                    (7, 32, 10, 29), (27, 29, 30, 32)]:
            pen.line(ray, fill=RED, width=2)
        pen.rounded_rectangle((35, 7, 43, 39), radius=4, fill=INK)
        pen.ellipse((32, 33, 46, 47), fill=INK)
        pen.line((39, 18, 39, 40), fill=PANEL, width=2)
        pen.ellipse((36, 37, 42, 43), fill=RED)
    elif number == 10:
        pen.ellipse((6, 6, 39, 39), outline=INK, width=3)
        pen.ellipse((15, 6, 30, 39), outline=INK, width=2)
        pen.line((7, 22, 38, 22), fill=INK, width=2)
        pen.ellipse((27, 27, 47, 47), fill=RED, outline=PANEL, width=2)
        pen.ellipse((32, 32, 42, 42), outline=PANEL, width=2)
    else:
        for contact in (17, 26, 35):
            pen.line((contact, 5, contact, 47), fill=INK, width=3)
            pen.line((5, contact, 47, contact), fill=INK, width=3)
        pen.rounded_rectangle((11, 11, 41, 41), radius=4, fill=INK)
        pen.rectangle((19, 19, 33, 33), fill=RED, outline=PANEL, width=2)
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
    headline_size, headline_minimum, headline_lines = (19, 16, 2) if lead else (14, 13, 3)
    support_size = 13 if lead else 10
    if number == 1:
        headline_size, headline_minimum, headline_lines = 15, 15, 3
        support_size = 10
    head_end = block(x + pad, y + (58 if lead else 37), inner, headline,
                     headline_size, headline_lines, bold=True,
                     minimum=headline_minimum, leading=1)
    support_end = block(x + pad, head_end + 3, inner, support, support_size,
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
    line(LEFT, 729, "EUROPE 3 · MIDDLE EAST 4 · N AMERICA 3 · ASIA 2 · AFRICA 1 · S AMERICA 1 · SPACE 1",
         12, color=SLATE)
    map_x, map_y, map_w, map_h = 38, 745, 555, 115
    for row, cells in enumerate(LAND):
        for col, cell in enumerate(cells):
            if cell == "#":
                x = map_x + (col + 0.5) * map_w / len(cells)
                y = map_y + (row + 0.5) * map_h / len(LAND)
                draw.ellipse((x - 1.1, y - 1, x + 1.1, y + 1), fill="#B8BCC1")
    pins = [
        (50.4, 30.5, 0, -6), (26.5, 56.3, 0, 0), (14.0, -25.0, 0, 0),
        (31.3, 34.3, -10, 8), (28.6, 77.2, 0, 0), (38.9, -77.0, -9, -5),
        (27.7, 85.3, 10, -8), (39.5, -76.5, 10, 6), (51.5, 5.5, 6, 6),
        (5.6, -0.2, 0, 0), (40.3, -75.7, -9, 16),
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
        ("OVERNIGHT", "Russian strikes kill four more in Kyiv; the Ukraine-wide toll reaches at least 24"),
        ("MORNING", "Nepal declares 3,915 of its missing flood victims dead"),
        ("DAYTIME", "Iran threatens AI data centres as another tanker hits a Hormuz mine"),
        ("20:14 UTC", "Europa Clipper's closest pass to Earth — 3:14 p.m. EST, west of Africa"),
        ("EVENING", "Gaza force: up to 500 troops can deploy to Rafah within 60 days"),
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
          "'Slopaganda' named Oxford Word of the Year 1 Dec · Kim–Xi talks in Beijing 1 Dec · "
          "NZ–India Test series ended Tue 1 Dec · ESA's Gaia star release Wed 2 Dec · "
          "Florida's 21st execution of 2026 was 2 Dec · Mauritania boat capsized Tue 1 Dec — "
          "its 224 toll was reported Thu, but the sinking was Tuesday's",
          11, 3, color=SLATE, leading=1)
    rule(928, INK)
    line(LEFT, 935, "ALSO ON THURSDAY — 4 MORE STORIES", 16, True)
    rule(954)
    items = [
        ("MIDDLE EAST", "Storm floods more than 20,000 tents sheltering displaced Palestinians across Gaza"),
        ("MIDDLE EAST", "Debris from an intercepted Houthi missile injures 4 people in Riyadh"),
        ("S AMERICA", "Brazil's economy shrinks 0.4% in the third quarter, Rio Times reports"),
        ("EUROPE", "Fourth EU Hydrogen Bank auction opens: the next round of green hydrogen support"),
    ]
    for index, (tag, headline) in enumerate(items):
        row, column = divmod(index, 2)
        x, y = LEFT + column * 490, 960 + row * 15
        line(x, y + 1, tag, 10, True, RED)
        tag_width = round(font(10, True).getlength(tag)) + 8
        block(x + tag_width, y, 478 - tag_width, headline, 12, 1, minimum=8)
    rule(992)
    line(LEFT, 1000,
         "Compiled after Thursday 3 December 2026 ended, from the full day's reporting · Sources named on every card · Pictures drawn in code, not photos",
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
