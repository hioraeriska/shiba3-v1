"""Shiba self-portrait latte: one focused barista, one huge cup.

Pure standard library, deterministic. A small supersampled painter draws
the scene and writes a 1024x1024 PNG to MAKEFUN_OUTPUT_DIR/entry.png
(fallback /output/entry.png).
"""
import math
import os
import random
import struct
import zlib

SS = 2
SIZE = 1024
R = SIZE * SS
pix = bytearray(R * R * 3)


def rgb(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def put(x, y, col, a=255):
    if 0 <= x < R and 0 <= y < R:
        i = (y * R + x) * 3
        if a >= 255:
            pix[i], pix[i + 1], pix[i + 2] = col
        elif a > 0:
            b = 255 - a
            pix[i] = (col[0] * a + pix[i] * b) // 255
            pix[i + 1] = (col[1] * a + pix[i + 1] * b) // 255
            pix[i + 2] = (col[2] * a + pix[i + 2] * b) // 255


def hline(y, x0, x1, col, a=255):
    if y < 0 or y >= R:
        return
    x0, x1 = max(0, x0), min(R - 1, x1)
    if x1 < x0:
        return
    if a >= 255:
        row = bytes(col) * (x1 - x0 + 1)
        i = (y * R + x0) * 3
        pix[i:i + len(row)] = row
    else:
        for x in range(x0, x1 + 1):
            put(x, y, col, a)


def rect(x, y, w, h, col, a=255):
    for yy in range(int(y * SS), int((y + h) * SS)):
        hline(yy, int(x * SS), int((x + w) * SS) - 1, col, a)


def ellipse(cx, cy, rx, ry, col, a=255):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS - cy) / ry) ** 2
        if t > 1:
            continue
        dx = rx * math.sqrt(1 - t)
        hline(yy, int((cx - dx) * SS), int((cx + dx) * SS), col, a)


def poly(pts, col, a=255):
    ys = [p[1] for p in pts]
    n = len(pts)
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(yy, int(xs[i] * SS), int(xs[i + 1] * SS), col, a)


def disc(cx, cy, r, col, a=255):
    ellipse(cx, cy, r, r, col, a)


def stroke(pts, r, col, a=255):
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS / 2))
        for s in range(steps + 1):
            t = s / steps
            disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col, a)


def arc(cx, cy, rx, ry, a0, a1, r, col, a=255):
    steps = max(10, int(abs(a1 - a0) * max(rx, ry) / 3))
    pts = []
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        pts.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    stroke(pts, r, col, a)


def rrect(x, y, w, h, r, col, a=255):
    rect(x + r, y, w - 2 * r, h, col, a)
    rect(x, y + r, w, h - 2 * r, col, a)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        disc(cx, cy, r, col, a)


INK = rgb("4a2c1a")
CREAM = rgb("fff3dd")
FOAM = rgb("f7e3bd")


def background():
    top, bot = rgb("f6d9ae"), rgb("e8a96b")
    for y in range(SIZE):
        t = y / SIZE
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rect(0, y, SIZE, 1, col)
    # arched window, right, soft daylight
    rrect(700, 60, 270, 430, 130, rgb("ffe9bf"))
    rrect(722, 82, 226, 386, 110, rgb("fff6d8"))
    rect(826, 82, 10, 386, rgb("d99a5b"))
    rect(722, 262, 226, 10, rgb("d99a5b"))
    disc(890, 160, 42, rgb("ffd66e"))
    # menu board, left top, minimal chalk lines
    rrect(46, 54, 250, 190, 18, rgb("33544c"))
    rrect(60, 68, 222, 162, 12, rgb("3f665c"))
    for i, w in enumerate((150, 190, 120, 170)):
        rrect(86, 100 + i * 34, w, 9, 4, rgb("e9f2df"), 210)
    disc(104, 84, 7, rgb("ffd66e"))
    # hanging lamps
    for x in (380, 590):
        rect(x - 3, 0, 6, 78, INK)
        poly([(x - 52, 128), (x + 52, 128), (x + 26, 76), (x - 26, 76)],
             rgb("b5502f"))
        disc(x, 140, 20, rgb("ffe6a3"))
        ellipse(x, 150, 90, 46, rgb("ffdf9e"), 70)
    # shelf with cups, upper right of dog
    rect(560, 300, 190, 12, rgb("8a5632"))
    for i, c in enumerate(("d95f43", "2e7d74", "e9b44c")):
        x = 580 + i * 58
        rrect(x, 262, 40, 38, 7, rgb(c))
        arc(x + 46, 281, 12, 12, -1.2, 1.2, 4, rgb(c))
    # counter
    rect(0, 842, SIZE, 182, rgb("7c4a28"))
    rect(0, 842, SIZE, 18, rgb("a06a3a"))
    for i in range(7):
        rect(0, 884 + i * 20, SIZE, 3, rgb("68401f"), 160)
    ellipse(640, 918, 360, 58, rgb("5d3719"), 110)


def shiba():
    fur, fur_d, fur_l = rgb("e08a3c"), rgb("b96324"), rgb("f2ab5e")
    # body / apron first
    poly([(210, 1024), (250, 640), (560, 620), (620, 1024)], rgb("2e7d74"))
    poly([(300, 1024), (330, 680), (520, 668), (560, 1024)], rgb("359184"))
    stroke([(330, 690), (300, 1024)], 5, rgb("25665e"))
    stroke([(520, 678), (560, 1024)], 5, rgb("25665e"))
    rrect(372, 806, 118, 74, 10, rgb("25665e"))          # apron pocket
    disc(431, 836, 17, CREAM)                            # paw badge
    for dx, dy in ((-24, -16), (-8, -24), (9, -24), (24, -15)):
        disc(431 + dx, 836 + dy, 8, CREAM)
    rrect(452, 700, 92, 40, 9, CREAM)                    # name tag
    disc(478, 720, 11, fur)
    for dx, dy in ((-15, -10), (0, -15), (15, -10)):
        disc(478 + dx, 720 + dy, 5, fur)
    rect(498, 712, 34, 7, INK)
    rect(498, 726, 24, 7, INK)
    # ears
    poly([(196, 300), (238, 96), (356, 226)], fur_d)
    poly([(520, 226), (628, 104), (646, 316)], fur_d)
    poly([(228, 272), (252, 150), (322, 228)], rgb("f6c48b"))
    poly([(548, 230), (612, 152), (620, 282)], rgb("f6c48b"))
    # head, big and close
    ellipse(420, 404, 268, 248, fur)
    ellipse(420, 372, 248, 220, fur_l)
    ellipse(420, 500, 210, 158, rgb("f7d9ae"))           # cream cheeks
    ellipse(300, 486, 104, 96, CREAM)
    ellipse(540, 486, 104, 96, CREAM)
    ellipse(420, 536, 128, 92, CREAM)                    # muzzle
    # fur strokes, seeded
    rnd = random.Random(11)
    for _ in range(90):
        x = rnd.uniform(210, 630)
        y = rnd.uniform(210, 470)
        if ((x - 420) / 255) ** 2 + ((y - 390) / 225) ** 2 < 0.92:
            stroke([(x, y), (x + rnd.uniform(-8, 8), y + 20)], 2,
                   fur_d, 90)
    # flat cap, tilted, teal with coral button
    poly([(238, 262), (300, 168), (560, 150), (634, 238), (560, 276),
          (300, 292)], rgb("25665e"))
    poly([(262, 252), (322, 182), (548, 166), (600, 230), (548, 256),
          (322, 268)], rgb("2e7d74"))
    ellipse(566, 262, 104, 26, rgb("1f554e"))            # brim
    disc(438, 166, 17, rgb("d95f43"))
    stroke([(322, 268), (548, 256)], 5, rgb("1f554e"))
    # brows: raised, concentrating
    arc(316, 386, 52, 30, 3.5, 5.9, 9, INK)
    arc(524, 386, 52, 30, 3.5, 5.9, 9, INK)
    # eyes locked down-right toward the cup
    for cx in (318, 522):
        ellipse(cx, 438, 40, 46, rgb("ffffff"))
        disc(cx + 15, 456, 21, rgb("2b1a10"))
        disc(cx + 22, 447, 7, rgb("ffffff"))
        arc(cx, 430, 42, 44, 3.3, 6.1, 7, INK)
    # nose + mouth + tongue tip of concentration
    ellipse(420, 522, 42, 30, rgb("2b1a10"))
    ellipse(406, 512, 14, 9, rgb("6b4a35"))
    stroke([(420, 550), (420, 574)], 6, INK)
    arc(392, 566, 30, 22, 0.2, 2.6, 6, INK)
    arc(448, 566, 30, 22, 0.5, 2.9, 6, INK)
    poly([(446, 578), (502, 592), (494, 640), (446, 626)], rgb("f28ba0"))
    ellipse(470, 636, 26, 16, rgb("f28ba0"))
    stroke([(472, 598), (468, 638)], 4, rgb("d96a82"))
    # blush + sweat drop: effort joke
    ellipse(262, 540, 40, 20, rgb("f2a18a"), 170)
    ellipse(578, 540, 40, 20, rgb("f2a18a"), 170)
    poly([(664, 330), (694, 392), (634, 392)], rgb("8fd0e8"))
    disc(664, 392, 30, rgb("8fd0e8"))
    disc(652, 382, 9, rgb("ffffff"))


def arm_pitcher_cup():
    fur, fur_d = rgb("e08a3c"), rgb("b96324")
    # left paw steadying saucer edge
    stroke([(300, 760), (372, 872)], 44, fur_d)
    stroke([(300, 760), (372, 872)], 36, fur)
    ellipse(386, 884, 52, 34, rgb("f7d9ae"))
    for dx in (-30, -10, 12, 32):
        stroke([(386 + dx, 862), (386 + dx, 884)], 4, fur_d)
    # right arm reaches over, drawn before cup so cup occludes its base
    stroke([(580, 650), (750, 532)], 40, fur_d)
    stroke([(580, 650), (750, 532)], 32, fur)
    # cup body, huge foreground
    poly([(398, 742), (902, 742), (856, 952), (452, 952)], rgb("c94f38"))
    poly([(430, 742), (560, 742), (540, 952), (452, 952)], rgb("dd6a4c"))
    ellipse(650, 742, 252, 92, rgb("e8e0cf"))            # rim
    ellipse(650, 742, 228, 78, rgb("6b3a1e"))            # coffee
    ellipse(650, 738, 214, 70, rgb("7d4826"))
    # handle right
    arc(918, 830, 74, 82, -1.35, 1.35, 24, rgb("c94f38"))
    arc(918, 830, 74, 82, -1.35, 1.35, 10, rgb("dd6a4c"))
    # saucer
    ellipse(650, 968, 330, 46, rgb("e8e0cf"))
    ellipse(650, 960, 300, 38, rgb("fff6e6"))
    # latte art: the barista's own face in foam (the joke)
    poly([(548, 706), (566, 652), (614, 688)], FOAM)     # ear L
    poly([(700, 688), (742, 652), (758, 708)], FOAM)     # ear R
    ellipse(652, 730, 112, 58, FOAM)                     # face
    ellipse(652, 748, 62, 34, CREAM)                     # muzzle
    disc(606, 724, 10, rgb("5a3319"))                    # eyes
    disc(698, 724, 10, rgb("5a3319"))
    ellipse(652, 744, 17, 11, rgb("5a3319"))             # nose
    arc(634, 752, 18, 12, 0.2, 2.7, 4, rgb("5a3319"))
    arc(670, 752, 18, 12, 0.4, 2.9, 4, rgb("5a3319"))
    ellipse(572, 744, 20, 10, rgb("e8a37c"))             # blush
    ellipse(732, 744, 20, 10, rgb("e8a37c"))
    # small heart rosetta left of face
    disc(482, 716, 17, FOAM)
    disc(514, 716, 17, FOAM)
    poly([(466, 722), (530, 722), (498, 762)], FOAM)
    # steel pitcher, tilted, spout over cup
    poly([(716, 470), (858, 420), (884, 548), (770, 612), (716, 560)],
         rgb("b9c4c9"))
    poly([(716, 470), (790, 446), (800, 590), (770, 612), (716, 560)],
         rgb("d7e1e5"))
    poly([(716, 470), (676, 508), (724, 528)], rgb("9fb0b8"))  # spout
    ellipse(788, 444, 76, 26, rgb("eef4f6"))
    ellipse(788, 444, 60, 18, CREAM)                     # milk surface
    arc(884, 500, 52, 62, -1.3, 1.3, 15, rgb("8fa3ab"))  # handle
    stroke([(748, 486), (772, 580)], 8, rgb("ffffff"), 190)
    # paw gripping pitcher
    ellipse(748, 548, 54, 40, rgb("f7d9ae"))
    for dx in (-34, -12, 12, 34):
        stroke([(748 + dx, 522), (748 + dx, 548)], 5, fur_d)
    # milk stream: thin, believable, lands by foam face
    stroke([(692, 512), (700, 590), (706, 668), (708, 706)], 7,
           rgb("ffffff"))
    stroke([(692, 512), (700, 590), (706, 668), (708, 706)], 3, FOAM)
    disc(708, 712, 12, rgb("ffffff"))
    # beans + croissant on counter, sparse
    for x, y in ((180, 940), (226, 962), (150, 976)):
        ellipse(x, y, 26, 17, rgb("5a3319"))
        arc(x, y, 20, 11, 2.6, 5.6, 4, rgb("3c2110"))
    ellipse(930, 968, 58, 30, rgb("d99a4e"))
    arc(930, 962, 44, 24, 3.4, 6.0, 7, rgb("b5762f"))
    arc(906, 966, 22, 18, 3.4, 6.0, 6, rgb("b5762f"))
    arc(954, 966, 22, 18, 3.4, 6.0, 6, rgb("b5762f"))


def main():
    background()
    shiba()
    arm_pitcher_cup()
    # downsample 2x box
    out = bytearray(SIZE * SIZE * 3)
    for y in range(SIZE):
        for x in range(SIZE):
            i = (y * SIZE + x) * 3
            for c in range(3):
                s = 0
                for dy in (0, 1):
                    base = ((2 * y + dy) * R + 2 * x) * 3 + c
                    s += pix[base] + pix[base + 3]
                out[i + c] = s // 4
    raw = b"".join(b"\x00" + bytes(out[y * SIZE * 3:(y + 1) * SIZE * 3])
                   for y in range(SIZE))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(dest_dir, exist_ok=True)
    with open(os.path.join(dest_dir, "entry.png"), "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    main()
