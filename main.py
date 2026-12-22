#!/usr/bin/env python3
"""Deterministic stdlib-only illustration: a cat cashier on the night shift."""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor for smoother edges
CW = W * SS
CH = H * SS
pixels = bytearray(CW * CH * 3)

# Palette
INK = (24, 31, 43)
NAVY = (18, 42, 63)
WALL = (31, 76, 92)
WALL_DARK = (24, 61, 78)
CREAM = (255, 241, 205)
PAPER = (255, 252, 240)
ORANGE = (238, 145, 55)
ORANGE_DARK = (190, 96, 35)
ORANGE_LIGHT = (255, 190, 105)
PINK = (244, 139, 154)
TEAL = (20, 122, 126)
TEAL_DARK = (13, 86, 94)
RED = (225, 57, 61)
YELLOW = (250, 194, 64)
GREEN = (74, 184, 113)
BLUE = (76, 141, 214)
PURPLE = (126, 96, 190)
GRAY = (91, 104, 116)
LIGHT_GRAY = (205, 216, 222)
BROWN = (117, 72, 43)

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def put(x, y, color):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        pixels[i:i + 3] = bytes(color)


def rect(x, y, w, h, color):
    x0, y0 = int(round(x * SS)), int(round(y * SS))
    x1, y1 = int(round((x + w) * SS)), int(round((y + h) * SS))
    row = bytes(color) * max(0, x1 - x0)
    for yy in range(max(0, y0), min(CH, y1)):
        start = (yy * CW + max(0, x0)) * 3
        pixels[start:start + len(row)] = row


def rounded_rect(x, y, w, h, r, color):
    rect(x + r, y, w - 2 * r, h, color)
    rect(x, y + r, w, h - 2 * r, color)
    ellipse(x + r, y + r, r, r, color)
    ellipse(x + w - r, y + r, r, r, color)
    ellipse(x + r, y + h - r, r, r, color)
    ellipse(x + w - r, y + h - r, r, r, color)


def ellipse(cx, cy, rx, ry, color):
    x0 = max(0, int((cx - rx) * SS))
    x1 = min(CW - 1, int((cx + rx) * SS))
    y0 = max(0, int((cy - ry) * SS))
    y1 = min(CH - 1, int((cy + ry) * SS))
    for yy in range(y0, y1 + 1):
        dy = ((yy + 0.5) / SS - cy) / ry
        if abs(dy) > 1:
            continue
        half = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
        xa = max(0, int(round((cx - half) * SS)))
        xb = min(CW, int(round((cx + half) * SS)))
        row = bytes(color) * max(0, xb - xa)
        start = (yy * CW + xa) * 3
        pixels[start:start + len(row)] = row


def ellipse_outline(cx, cy, rx, ry, width, color):
    ellipse(cx, cy, rx, ry, color)
    ellipse(cx, cy, max(1, rx - width), max(1, ry - width), WALL)


def polygon(points, color):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0 = max(0, int(min(xs) * SS))
    x1 = min(CW - 1, int(max(xs) * SS))
    y0 = max(0, int(min(ys) * SS))
    y1 = min(CH - 1, int(max(ys) * SS))
    n = len(points)
    for yy in range(y0, y1 + 1):
        py = (yy + 0.5) / SS
        nodes = []
        for i in range(n):
            x_a, y_a = points[i]
            x_b, y_b = points[(i + 1) % n]
            if (y_a <= py < y_b) or (y_b <= py < y_a):
                nodes.append(x_a + (py - y_a) * (x_b - x_a) / (y_b - y_a))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa = max(0, int(round(nodes[i] * SS)))
            xb = min(CW, int(round(nodes[i + 1] * SS)))
            row = bytes(color) * max(0, xb - xa)
            start = (yy * CW + xa) * 3
            pixels[start:start + len(row)] = row


def line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 3))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, width / 2, color)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, color):
    steps = max(8, int(abs(end_deg - start_deg) * 1.5))
    prev = None
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


def text_width(text, scale):
    return (len(text) * 6 - 1) * scale if text else 0


def draw_text(text, x, y, scale, color, align="left"):
    text = text.upper()
    if align == "center":
        x -= text_width(text, scale) / 2
    elif align == "right":
        x -= text_width(text, scale)
    cursor = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(cursor + gx * scale, y + gy * scale, scale, scale, color)
        cursor += 6 * scale


def package(x, y, w, h, color, accent):
    rounded_rect(x, y, w, h, 7, color)
    rect(x + 7, y + 12, w - 14, 13, PAPER)
    ellipse(x + w / 2, y + h * 0.62, min(17, w * 0.28), min(17, h * 0.24), accent)
    rect(x + 9, y + h - 14, w - 18, 5, (255, 255, 255))


def shelf(x, y, w, h, seed):
    rounded_rect(x, y, w, h, 14, (37, 55, 69))
    rounded_rect(x + 10, y + 10, w - 20, h - 20, 10, (226, 232, 222))
    colors = [RED, YELLOW, BLUE, GREEN, PURPLE, (238, 112, 64), (54, 174, 183)]
    for row in range(3):
        base_y = y + 42 + row * 122
        for col in range(3):
            px = x + 24 + col * ((w - 48) / 3)
            pw = (w - 64) / 3
            package(px, base_y, pw, 88, colors[(seed + row * 3 + col) % len(colors)],
                    colors[(seed + row + col + 3) % len(colors)])
        rect(x + 14, base_y + 94, w - 28, 12, (104, 78, 55))
        rect(x + 14, base_y + 94, w - 28, 4, (150, 112, 76))


def draw_scene():
    # Wall and subtle night-store tiling.
    rect(0, 0, W, H, WALL)
    for yy in range(0, H, 86):
        rect(0, yy, W, 3, WALL_DARK)
    for xx in range(0, W, 128):
        rect(xx, 0, 3, 790, WALL_DARK)
    rect(0, 790, W, 234, (28, 52, 66))

    # Main comic sign: the whole joke reads at thumbnail size.
    rounded_rect(38, 34, 948, 168, 28, INK)
    rounded_rect(50, 46, 924, 144, 22, CREAM)
    draw_text("3:00 AM", 72, 84, 10, INK)
    rect(510, 72, 6, 92, RED)
    draw_text("STILL OPEN,", 542, 68, 6, RED)
    draw_text("BARELY.", 542, 124, 6, INK)

    # Snack shelves frame the cashier.
    shelf(28, 232, 218, 430, 0)
    shelf(778, 232, 218, 430, 3)
    rounded_rect(62, 214, 150, 38, 10, YELLOW)
    draw_text("SNACKS", 137, 222, 4, INK, "center")
    rounded_rect(812, 214, 150, 38, 10, YELLOW)
    draw_text("SNACKS", 887, 222, 4, INK, "center")

    # Cat ears behind the head.
    polygon([(278, 330), (306, 190), (414, 278)], ORANGE)
    polygon([(582, 330), (554, 190), (446, 278)], ORANGE)
    polygon([(306, 306), (322, 232), (378, 280)], PINK)
    polygon([(554, 306), (538, 232), (482, 280)], PINK)

    # Uniform/body first, then the big sleepy head.
    rounded_rect(282, 548, 306, 272, 58, TEAL)
    polygon([(374, 552), (486, 552), (430, 650)], CREAM)
    polygon([(374, 552), (430, 650), (398, 552)], TEAL_DARK)
    polygon([(486, 552), (430, 650), (462, 552)], TEAL_DARK)
    for yy in (682, 728, 774):
        ellipse(430, yy, 9, 9, CREAM)
    rounded_rect(430, 626, 108, 50, 9, PAPER)
    rect(430, 626, 108, 10, RED)
    draw_text("MISO", 484, 642, 4, INK, "center")

    ellipse(430, 408, 207, 178, ORANGE)
    ellipse(430, 482, 126, 82, ORANGE_LIGHT)
    # Forehead stripes.
    for x, tilt in ((356, -18), (430, 0), (504, 18)):
        line(x, 258, x + tilt, 322, 17, ORANGE_DARK)
    line(248, 390, 306, 402, 13, ORANGE_DARK)
    line(612, 390, 554, 402, 13, ORANGE_DARK)

    # Heavy eyelids and under-eye bags sell the 3 a.m. shift.
    ellipse(352, 418, 47, 28, PAPER)
    ellipse(508, 418, 47, 28, PAPER)
    ellipse(352, 426, 22, 18, INK)
    ellipse(508, 426, 22, 18, INK)
    ellipse(360, 418, 7, 7, PAPER)
    ellipse(516, 418, 7, 7, PAPER)
    polygon([(300, 384), (404, 384), (404, 420), (300, 406)], ORANGE)
    polygon([(456, 384), (560, 384), (560, 406), (456, 420)], ORANGE)
    arc(352, 404, 54, 34, 15, 165, 9, INK)
    arc(508, 404, 54, 34, 15, 165, 9, INK)
    arc(352, 438, 48, 24, 25, 155, 6, ORANGE_DARK)
    arc(508, 438, 48, 24, 25, 155, 6, ORANGE_DARK)

    # Muzzle, nose, tiny tired mouth, whiskers.
    polygon([(410, 474), (450, 474), (430, 498)], PINK)
    line(430, 498, 430, 516, 6, INK)
    arc(414, 508, 18, 14, 15, 150, 6, INK)
    arc(446, 508, 18, 14, 30, 165, 6, INK)
    for y1, y2 in ((472, 452), (492, 492), (512, 532)):
        line(318, y1, 210, y2, 6, PAPER)
        line(542, y1, 650, y2, 6, PAPER)

    # A wall clock locked on 3:00 and drifting Z's underline the joke.
    ellipse(706, 302, 54, 54, INK)
    ellipse(706, 302, 46, 46, PAPER)
    for angle in range(0, 360, 30):
        a = math.radians(angle)
        ellipse(706 + 36 * math.cos(a), 302 + 36 * math.sin(a), 4, 4, INK)
    line(706, 302, 706, 268, 8, INK)
    line(706, 302, 738, 302, 8, RED)
    ellipse(706, 302, 8, 8, INK)
    draw_text("Z", 626, 238, 5, CREAM)
    draw_text("Z", 666, 206, 4, CREAM)
    draw_text("Z", 696, 182, 3, CREAM)

    # Left paw holds the fifth coffee.
    line(310, 650, 176, 702, 58, TEAL)
    polygon([(70, 632), (156, 632), (146, 744), (80, 744)], PAPER)
    rect(62, 618, 102, 24, BROWN)
    rect(76, 672, 74, 48, (218, 154, 91))
    draw_text("5TH", 108, 690, 3, INK, "center")
    ellipse(184, 716, 42, 34, ORANGE)
    for dx in (-20, 0, 20):
        line(184 + dx, 694, 184 + dx, 724, 5, ORANGE_DARK)

    # Right sleeve reaches to the scanner; paw lands squarely on the glass.
    line(584, 662, 704, 700, 56, TEAL)
    line(584, 662, 704, 700, 30, TEAL_DARK)

    # Checkout counter and conveyor.
    rect(0, 786, 1024, 238, (22, 74, 84))
    rect(0, 770, 1024, 34, (238, 224, 190))
    rect(0, 798, 1024, 10, (174, 139, 96))
    for x in (86, 300, 514, 728, 914):
        rounded_rect(x, 858, 150, 112, 16, (18, 59, 70))
    rounded_rect(48, 742, 512, 62, 18, (39, 47, 58))
    rounded_rect(64, 754, 480, 38, 15, (66, 78, 90))
    for x in range(92, 540, 56):
        ellipse(x, 773, 15, 15, LIGHT_GRAY)
        ellipse(x, 773, 6, 6, GRAY)

    # The one item being bought at 3 a.m.: a can of tuna.
    rect(214, 664, 142, 92, BLUE)
    ellipse(285, 664, 71, 24, LIGHT_GRAY)
    ellipse(285, 664, 54, 16, (232, 239, 242))
    rect(214, 692, 142, 44, YELLOW)
    draw_text("TUNA", 285, 700, 5, INK, "center")
    ellipse(285, 756, 71, 18, (48, 105, 164))

    # A barcode carton beside the scanner.
    rounded_rect(584, 650, 104, 126, 10, PURPLE)
    rect(600, 668, 72, 28, PAPER)
    draw_text("OATS", 636, 676, 3, INK, "center")
    rect(604, 716, 64, 42, PAPER)
    x = 610
    for width in (3, 7, 2, 5, 3, 8, 2, 4, 6, 3):
        rect(x, 722, width, 30, INK)
        x += width + 3

    # Scanner with a glowing red read line.
    polygon([(688, 780), (716, 690), (856, 690), (892, 780)], (45, 55, 66))
    polygon([(716, 690), (856, 690), (872, 744), (700, 744)], (126, 220, 224))
    for x in range(724, 858, 24):
        line(x, 700, x + 12, 736, 5, RED)
    rounded_rect(742, 752, 104, 34, 8, (23, 34, 44))
    draw_text("BEEP", 794, 760, 3, GREEN, "center")
    ellipse(888, 716, 13, 13, RED)

    # Forearm and paw on scanner, drawn last so the action is unmistakable.
    line(572, 656, 714, 690, 54, TEAL)
    line(572, 656, 714, 690, 28, TEAL_DARK)
    ellipse(780, 692, 66, 36, ORANGE)
    ellipse(734, 708, 30, 25, ORANGE)
    ellipse(782, 716, 32, 26, ORANGE)
    ellipse(828, 708, 30, 25, ORANGE)
    for x in (734, 782, 828):
        line(x, 694, x, 722, 6, ORANGE_DARK)

    # Small foreground price strip reinforces the convenience-store setting.
    rounded_rect(326, 914, 372, 58, 14, CREAM)
    draw_text("OPEN ALL NIGHT", 512, 930, 4, INK, "center")


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            totals = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    totals[0] += pixels[i]
                    totals[1] += pixels[i + 1]
                    totals[2] += pixels[i + 2]
            j = (y * W + x) * 3
            area = SS * SS
            out[j] = (totals[0] + area // 2) // area
            out[j + 1] = (totals[1] + area // 2) // area
            out[j + 2] = (totals[2] + area // 2) // area
    return out


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw_scene()
    write_png("/output/entry.png", downsample())


if __name__ == "__main__":
    main()
