#!/usr/bin/env python3
"""THE WORLD TODAY -- Sunday 29 November 2026.

A code-drawn newspaper front page summing up the world's news of
Sunday 29 November 2026. Pure standard library: the picture is drawn
into a palette buffer with a hand-made 5x7 bitmap font, then written
out as a PNG with zlib. No network, no files read, fully deterministic.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# Palette: 0 white, 1 ink, 2 red, 3 light grey, 4 mid grey, 5 paper tint.
PALETTE = [(255, 255, 255), (18, 18, 18), (178, 34, 34),
           (238, 238, 236), (110, 110, 110), (250, 248, 240)]
WHITE, INK, RED, LGREY, MGREY, PAPER = range(6)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one glyph = 7 rows of 5 bits ("1" = ink).
# Written fresh for this page.
FONT = {
'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
'j': ("00100", "00000", "00100", "00100", "00100", "10100", "01100"),
'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
't': ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
'0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
'1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
'2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
'3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
'4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
'5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
'6': ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
'7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
'8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
'9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
'.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
'!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
'?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
"'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
'"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
'(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
'-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
'/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
'%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
'&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
'+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
'=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
'*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
'$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
'#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
'[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
'_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H)  # palette index per pixel; 0 = WHITE


def fill_rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes([color]) * (x1 - x0)
    for yy in range(y0, y1):
        buf[yy * W + x0: yy * W + x1] = row


def hline(x, y, w, color, t=1):
    fill_rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    fill_rect(x, y, t, h, color)


def rect_outline(x, y, w, h, color, t=1):
    hline(x, y, w, color, t)
    hline(x, y + h - t, w, color, t)
    vline(x, y, h, color, t)
    vline(x + w - t, y, h, color, t)


def _glyph_runs(ch):
    """Contiguous ink runs per glyph row: [(row, c0, c1), ...]."""
    glyph = FONT.get(ch, FONT['?'])
    runs = []
    for r, row in enumerate(glyph):
        c = 0
        while c < 5:
            if row[c] == '1':
                c0 = c
                while c < 5 and row[c] == '1':
                    c += 1
                runs.append((r, c0, c))
            else:
                c += 1
    return runs


def text_width(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(x, y, s, scale, color, bold=False):
    """Draw text at (x, y); top-left of the glyph cells."""
    cx = x
    for ch in s:
        for (r, c0, c1) in _glyph_runs(ch):
            fill_rect(cx + c0 * scale, y + r * scale,
                      (c1 - c0) * scale, scale, color)
            if bold:
                fill_rect(cx + c0 * scale + 1, y + r * scale,
                          (c1 - c0) * scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(y, s, scale, color, cx=W // 2, bold=False):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, color, bold)


def wrap_text(s, width, scale):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    max_chars = max(1, width // (6 * scale))
    lines = []
    for chunk in s.split('\n'):
        words = chunk.split(' ')
        cur = ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                while len(wd) > max_chars:
                    lines.append(wd[:max_chars])
                    wd = wd[max_chars:]
                cur = wd
        if cur or not lines:
            lines.append(cur)
    return lines


def draw_para(x, y, w, s, scale, color, leading=None, bold=False):
    """Draw a wrapped paragraph; returns the y just below it."""
    if leading is None:
        leading = 7 * scale + 3
    for line in wrap_text(s, w, scale):
        draw_text(x, y, line, scale, color, bold)
        y += leading
    return y

# ---------------------------------------------------------------- map
def line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(x0, y0, 1, 1, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_poly(pts, color):
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)


def stroke_poly(pts, color):
    n = len(pts)
    for i in range(n):
        line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], color)


# Rough continent outlines in (lon, lat). Schematic, not survey-grade.
CONTINENTS = [
    [(-168, 66), (-145, 70), (-130, 71), (-120, 72), (-110, 73), (-95, 80),
     (-85, 73), (-78, 71), (-76, 62), (-65, 60), (-55, 52), (-60, 46),
     (-70, 44), (-75, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-90, 21), (-95, 16), (-97, 16), (-92, 15), (-86, 13), (-83, 9),
     (-79, 8), (-83, 10), (-90, 14), (-95, 16), (-100, 18), (-105, 20),
     (-110, 23), (-114, 29), (-120, 34), (-124, 40), (-124, 48), (-130, 55),
     (-140, 60), (-150, 61), (-158, 58), (-165, 60)],
    [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68), (-25, 70),
     (-22, 74), (-30, 76), (-40, 80), (-55, 78), (-60, 74)],
    [(-79, 9), (-77, 4), (-80, 0), (-81, -5), (-81, -12), (-78, -18),
     (-72, -20), (-70, -25), (-65, -30), (-62, -38), (-66, -45), (-68, -50),
     (-70, -54), (-74, -53), (-74, -45), (-73, -35), (-72, -25), (-75, -15),
     (-77, -8)],
    [(-10, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 50), (2, 51),
     (5, 53), (8, 55), (8, 58), (10, 59), (13, 56), (18, 56), (21, 55),
     (21, 59), (24, 60), (28, 62), (30, 65), (32, 70), (35, 68), (40, 68),
     (44, 66), (40, 62), (38, 58), (35, 55), (32, 52), (30, 47), (28, 44),
     (24, 40), (22, 40), (19, 42), (15, 44), (12, 44), (8, 44), (4, 43),
     (0, 40), (-2, 37), (-6, 36)],
    [(-17, 15), (-16, 20), (-13, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (25, 32), (30, 31), (32, 31), (34, 28),
     (37, 22), (40, 18), (43, 12), (48, 11), (51, 11), (48, 5), (44, 0),
     (41, -5), (40, -10), (37, -15), (35, -20), (33, -25), (30, -30),
     (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (12, -12),
     (10, -5), (9, 0), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8),
     (-17, 12)],
    [(30, 70), (40, 68), (45, 68), (55, 69), (65, 69), (75, 72), (85, 73),
     (95, 75), (105, 76), (115, 73), (125, 72), (135, 72), (145, 72),
     (155, 70), (162, 68), (170, 66), (178, 65), (170, 60), (162, 58),
     (158, 52), (155, 48), (150, 45), (145, 42), (142, 40), (140, 38),
     (138, 35), (135, 34), (132, 33), (129, 32), (127, 35), (124, 38),
     (121, 38), (120, 35), (119, 30), (117, 25), (113, 22), (110, 20),
     (108, 15), (105, 10), (103, 8), (100, 8), (98, 10), (95, 15),
     (93, 18), (90, 22), (88, 22), (85, 20), (82, 17), (80, 13), (78, 8),
     (76, 10), (74, 15), (72, 20), (70, 23), (67, 25), (63, 25), (60, 25),
     (57, 26), (55, 26), (52, 28), (50, 29), (48, 30), (46, 29), (44, 29),
     (42, 31), (40, 35), (38, 38), (36, 40), (34, 42), (32, 44), (30, 46),
     (30, 50), (32, 55), (35, 60), (38, 64), (35, 66)],
    [(95, 5), (98, 6), (100, 3), (103, 1), (105, -2), (108, -4), (110, -7),
     (114, -8), (118, -9), (122, -10), (126, -9), (130, -8), (134, -6),
     (138, -5), (141, -6), (141, -8), (136, -8), (132, -6), (128, -4),
     (124, -2), (120, 0), (116, 2), (112, 4), (108, 5), (104, 6), (100, 7)],
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 36), (140, 38),
     (141, 40), (142, 42), (144, 44), (145, 44), (143, 42), (141, 39),
     (139, 37), (137, 36), (135, 34), (133, 33)],
    [(113, -22), (114, -28), (115, -33), (116, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (143, -39), (146, -39), (149, -37), (150, -35), (153, -32),
     (153, -28), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (141, -13), (138, -14), (136, -12), (135, -15),
     (132, -12), (130, -13), (127, -14), (124, -15), (121, -18),
     (118, -20), (115, -21)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-2, 50)],
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (178, -37), (175, -40), (172, -42), (169, -44)],
    [(44, -16), (47, -15), (50, -16), (50, -20), (48, -24), (45, -25),
     (43, -22), (43, -18)],
]


def draw_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


# ---------------------------------------------------------------- page
MX = 26
CW = 972
RX = MX + CW


def draw_page():
    y = 10
    hline(MX, y, CW, INK, 3)
    y = 16
    draw_centered(y, "THE WORLD TODAY", 7, INK)
    y = 72
    draw_text(MX, y, "MORNING EDITION", 2, INK)
    draw_centered(y, "SUNDAY 29 NOVEMBER 2026", 2, INK, bold=True)
    rtxt = "ONE DAY'S NEWS"
    draw_text(RX - text_width(rtxt, 2), y, rtxt, 2, INK)
    y = 94
    hline(MX, y, CW, INK, 2)
    hline(MX, y + 4, CW, INK, 1)
    y = 106
    draw_centered(y, "Every story on this page happened, or was first reported, on 29 November 2026.",
                  2, INK)
    y = 128
    draw_centered(y, "SPAIN DECIDES", 2, RED, bold=True)
    y = 146
    draw_centered(y, "SPAIN VOTES IN SNAP ELECTION", 4, INK)
    y = 178
    draw_centered(y, "AS FAR RIGHT NEARS POWER", 4, INK)
    y = 212
    for line in wrap_text("38.7 million Spaniards choose a new parliament today. Polls put "
                          "Feijoo's conservatives ahead - but they may need the far right to govern.",
                          CW, 2):
        draw_centered(y, line, 2, INK)
        y += 17
    y = 256
    hline(MX, y, CW, INK, 1)

    # ---- lead story + right rail
    y0 = 266
    lx, lw = MX, 600
    rx, rw = 648, 350
    yy = draw_para(lx, y0, lw,
                   "MADRID - Spaniards vote today in a snap election that could end eight "
                   "years of Socialist rule and bring the far right into national government "
                   "for the first time since Franco. Polls open 09:00-20:00 CET; 38.7m people "
                   "are eligible to vote for all 350 seats in Congress.",
                   2, INK, leading=16)
    yy += 8
    yy = draw_para(lx, yy, lw,
                   "Final polls put Alberto Nunez Feijoo's conservative People's Party narrowly "
                   "ahead of Prime Minister Pedro Sanchez's Socialists, with Santiago Abascal's "
                   "Vox third. No party is expected to win alone: a PP-Vox deal looks the "
                   "likeliest route to a majority. First results are due from about 21:00 CET.",
                   2, INK, leading=16)
    yy += 8
    yy = draw_para(lx, yy, lw,
                   "Sanchez called the snap vote in October after parliament rejected his "
                   "housing measures. Housing and immigration dominated the campaign.",
                   2, INK, leading=16)
    lead_bottom = yy

    # right rail: today's finals
    fill_rect(rx, y0, rw, 24, INK)
    draw_centered(y0 + 5, "TODAY'S FINALS", 2, WHITE, cx=rx + rw // 2, bold=True)
    ry = y0 + 24
    rail_items = [
        ("DAVIS CUP", "Spain v Italy, Bologna. Alcaraz leads Spain in after a 2-0 win over Britain."),
        ("CHESS", "Game 5, Geneva, 15:00 CET. Gukesh v Sindarov, 2-2. First to 7.5 wins."),
        ("RUGBY", "France v South Africa, Nations Championship final, tonight at Twickenham."),
    ]
    for head, body in rail_items:
        ry += 8
        draw_text(rx + 12, ry, head, 2, RED, bold=True)
        ry += 16
        ry = draw_para(rx + 12, ry, rw - 24, body, 2, INK, leading=16)
        ry += 4
        hline(rx + 12, ry, rw - 24, MGREY, 1)
    rail_bottom = ry
    y = max(lead_bottom, rail_bottom) + 6

    # ---- map
    draw_text(MX, y, "WHERE TODAY'S NEWS IS", 2, INK, bold=True)
    y += 18
    map_x, map_y, map_w, map_h = MX, y, 620, 130
    rect_outline(map_x, map_y, map_w, map_h, INK, 1)
    mx2, my2, mw2, mh2 = map_x + 10, map_y + 8, map_w - 20, map_h - 16

    def proj(lon, lat):
        return (int(mx2 + (lon + 170) / 360 * mw2),
                int(my2 + (75 - lat) / 130 * mh2))

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        fill_poly(pts, LGREY)
        stroke_poly(pts, MGREY)
    # numbered dots: (lon, lat, number, number dx, number dy)
    dots = [
        (-3.7, 40.4, "1", -14, 4),    # Madrid
        (11.3, 44.5, "2", 8, 3),      # Bologna
        (6.1, 46.2, "3", 2, -14),     # Geneva
        (-0.1, 51.5, "4", -14, -9),   # London
        (77.2, 28.6, "5", 8, -2),     # New Delhi
        (88.4, 22.6, "6", 8, -2),     # Kolkata
    ]
    for lon, lat, num, dx, dy in dots:
        dx0, dy0 = proj(lon, lat)
        draw_circle(dx0, dy0, 4, RED)
        draw_circle(dx0, dy0, 2, WHITE)
        draw_text(dx0 + dx, dy0 + dy, num, 1, RED, bold=True)
    # key
    kx, kw = 658, 340
    rect_outline(kx, map_y, kw, map_h, INK, 1)
    ky = map_y + 12
    for num, place, what in [
            ("1", "MADRID", "Spain votes"),
            ("2", "BOLOGNA", "Davis Cup final"),
            ("3", "GENEVA", "Chess, Game 5"),
            ("4", "LONDON", "Rugby final"),
            ("5", "NEW DELHI", "Law university"),
            ("6", "KOLKATA", "Kanabar final")]:
        draw_text(kx + 12, ky, num, 2, RED, bold=True)
        draw_text(kx + 28, ky, place + " - " + what, 2, INK)
        ky += 19
    y = map_y + map_h + 8

    # ---- also today
    draw_text(MX, y, "ALSO TODAY", 2, INK, bold=True)
    y += 18
    cols = [
        ("INDIA", "Jammu and Kashmir gets a National Law University, based in Budgam."),
        ("TENNIS", "Jensi Kanabar, 14, plays the Kolkata final a day after her record win."),
        ("BADMINTON", "Tanvi Sharma plays the Syed Modi International final today."),
        ("CULTURE", "Joe Biden's new memoir flops; critics call it 'startlingly dull'."),
    ]
    col_w = 476
    row_y = y
    for i, (head, body) in enumerate(cols):
        cx = MX + (i % 2) * (col_w + 20)
        cy = row_y + (i // 2) * 50
        draw_text(cx, cy, head, 2, RED, bold=True)
        draw_para(cx, cy + 18, col_w, body, 2, INK)
    y = row_y + 2 * 50 + 2

    # ---- date check: big stories that are NOT today's news
    box_y = y
    draw_text(MX, y + 4, "DATE CHECK - BIG STORIES THAT ARE NOT TODAY'S NEWS", 2, RED, bold=True)
    y += 24
    hline(MX, y, CW, RED, 1)
    y += 4
    checks = [
        "TAIWAN: Vote Sat 28 Nov. KMT won 11 of 22 posts; nuclear vote passed, 62% yes.",
        "LOS ANGELES: M5.0 quake off Manhattan Beach, Sat 28 Nov. Biggest since 2014.",
        "MYANMAR: Moe Bye wedding strike killed about 21, incl. 5 children, Sat 28 Nov.",
        "UKRAINE: Russian drones killed at least 10 civilians Sat 28 Nov, 7 in Nizhyn.",
        "AFGHANISTAN: Blast beside a Kunar school killed 10, hurt 110, Sat 28 Nov.",
        "HORMUZ: Iran claims two tankers hit mines, Fri 27 Nov. Unconfirmed.",
        "FALKLANDS: Court rejected Argentina's bid to halt Sea Lion oil, Sat 28 Nov.",
        "GAZA: Hamas says Israel tried to kill its chief's son, Fri 27 Nov. He survived.",
        "RUSSIA: Putin commissioned the submarine Perm on Fri 27 Nov.",
        "RIYADH: The deadly airport strike that killed 12 was on 10 Oct, not today.",
    ]
    for item in checks:
        draw_text(MX + 4, y, item, 2, INK)
        y += 16
    rect_outline(MX, box_y, CW, y - box_y + 4, RED, 2)
    y += 6

    # ---- footer
    draw_text(MX, y, "Sources: Reuters, AP, Al Jazeera, CNA, FIDE, The Hindu, India Today, 1News. "
                    "Morning edition. Drawn by code. @tibo-gp for make.fun",
              1, MGREY)
    print("page bottom y =", y + 8)


# ---------------------------------------------------------------- png
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)


def png_bytes():
    rtab = bytes([PALETTE[i][0] if i < len(PALETTE) else 0 for i in range(256)])
    gtab = bytes([PALETTE[i][1] if i < len(PALETTE) else 0 for i in range(256)])
    btab = bytes([PALETTE[i][2] if i < len(PALETTE) else 0 for i in range(256)])
    r = buf.translate(rtab)
    g = buf.translate(gtab)
    b = buf.translate(btab)
    rgb = bytearray(3 * W * H)
    rgb[0::3] = r
    rgb[1::3] = g
    rgb[2::3] = b
    raw = bytearray()
    stride = 3 * W
    for yy in range(H):
        raw.append(0)
        raw += rgb[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    print("wrote", path)


if __name__ == "__main__":
    main()
