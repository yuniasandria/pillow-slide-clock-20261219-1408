#!/usr/bin/env python3
"""World's worst alarm clock: it jacks the bed into a slide; the cat sleeps on.

Standard library only. Renders entry.png (1024x1024) deterministically.
No text anywhere in the image.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)

INK = (38, 34, 64)
CREAM = (255, 243, 214)
CREAM2 = (255, 228, 178)
TEAL = (18, 150, 160)
TEAL_D = (10, 105, 118)
TEAL_L = (94, 205, 205)
RED = (232, 72, 72)
RED_D = (178, 42, 52)
ORANGE = (246, 141, 38)
ORANGE_D = (214, 102, 24)
ORANGE_L = (255, 190, 96)
WHITE = (255, 252, 245)
PURPLE = (126, 92, 196)
PURPLE_D = (94, 64, 158)
PINK = (255, 150, 160)
YELLOW = (255, 201, 60)
BROWN = (146, 94, 52)
GREY = (120, 124, 140)


def _set(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            px[i], px[i + 1], px[i + 2] = c
        else:
            f = a / 255.0
            px[i] = int(px[i] * (1 - f) + c[0] * f)
            px[i + 1] = int(px[i + 1] * (1 - f) + c[1] * f)
            px[i + 2] = int(px[i + 2] * (1 - f) + c[2] * f)


def poly(pts, c, a=255):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(H - 1, int(max(ys)) + 1)
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = max(0, int(xs[i])), min(W - 1, int(xs[i + 1]))
            for x in range(xa, xb + 1):
                _set(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, ang=0.0, a=255):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    ca, sa = math.cos(ang), math.sin(ang)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2) + 2
    exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2) + 2
    for y in range(max(0, int(cy - exty)), min(H - 1, int(cy + exty) + 1)):
        dy = y - cy
        for x in range(max(0, int(cx - ext)), min(W - 1, int(cx + ext) + 1)):
            dx = x - cx
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                _set(x, y, c, a)


def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, 0.0, a)


def line(x1, y1, x2, y2, w, c, a=255):
    x1, y1, x2, y2, w = x1 * S, y1 * S, x2 * S, y2 * S, w * S
    dx, dy = x2 - x1, y2 - y1
    ln2 = dx * dx + dy * dy or 1.0
    r = w / 2.0
    for y in range(max(0, int(min(y1, y2) - r - 1)), min(H - 1, int(max(y1, y2) + r + 1))):
        for x in range(max(0, int(min(x1, x2) - r - 1)), min(W - 1, int(max(x1, x2) + r + 1))):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / ln2))
            ex, ey = x1 + t * dx - x, y1 + t * dy - y
            if ex * ex + ey * ey <= r * r:
                _set(x, y, c, a)


def outlined_ellipse(cx, cy, rx, ry, c, ang=0.0, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, INK, ang)
    ellipse(cx, cy, rx, ry, c, ang)


def outlined_poly(pts, c, ow=7):
    # stroke each edge thick, then fill
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        line(x1, y1, x2, y2, ow * 2, INK)
    poly(pts, c)


def arc(cx, cy, r, a0, a1, w, c, alpha=255):
    steps = max(8, int(abs(a1 - a0) * r / 6))
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(t), cy + r * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c, alpha)
        prev = p


def star(cx, cy, r, c):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(pts, c)


def draw():
    # background: warm wall, floor band, sparse dots
    for y in range(H):
        t = y / H
        c = tuple(int(CREAM[i] * (1 - t) + CREAM2[i] * t) for i in range(3))
        row = bytes(c) * W
        px[y * W * 3:(y + 1) * W * 3] = row
    poly([(0, 900), (1024, 900), (1024, 1024), (0, 1024)], (240, 196, 140))
    line(0, 900, 1024, 900, 6, INK)
    for (x, y) in [(90, 120), (920, 110), (820, 230), (120, 760), (950, 470), (640, 90)]:
        circle(x, y, 9, (244, 205, 150))
    star(905, 150, 26, YELLOW)
    star(110, 90, 20, YELLOW)
    star(700, 150, 16, (255, 214, 110))

    # floor shadows
    ellipse(560, 935, 420, 42, (214, 164, 104), a=160)
    ellipse(845, 925, 150, 30, (214, 164, 104), a=170)

    # ---- scissor jack under the raised end of the bed ----
    # top plate touching mattress underside, base plate on floor
    outlined_poly([(268, 585), (478, 655), (462, 692), (252, 622)], GREY, 5)
    outlined_poly([(238, 872), (500, 872), (518, 908), (220, 908)], GREY, 5)
    for (x1, y1, x2, y2) in [(290, 640, 470, 875), (470, 680, 275, 875),
                             (300, 700, 455, 800), (455, 730, 300, 815)]:
        line(x1, y1, x2, y2, 34, INK)
        line(x1, y1, x2, y2, 22, RED)
    circle(372, 758, 20, INK)
    circle(372, 758, 12, YELLOW)
    # screw rod from jack up to the crank
    line(430, 640, 505, 455, 20, INK)
    line(430, 640, 505, 455, 11, GREY)
    for t in (0.18, 0.38, 0.58, 0.78):
        x = 430 + (505 - 430) * t
        y = 640 + (455 - 640) * t
        line(x - 13, y + 6, x + 13, y - 6, 7, INK)

    # ---- bed tilted into a slide (big diagonal) ----
    # headboard (raised, left)
    outlined_poly([(128, 330), (218, 368), (196, 640), (106, 600)], BROWN, 6)
    outlined_poly([(146, 372), (200, 394), (188, 596), (134, 574)], (178, 124, 74), 4)
    circle(158, 322, 24, INK)
    circle(158, 322, 16, YELLOW)
    # mattress slab
    outlined_poly([(185, 505), (885, 782), (872, 852), (172, 575)], TEAL, 7)
    # mattress top surface (lighter) + stripes along the slope
    poly([(185, 505), (885, 782), (880, 812), (180, 535)], TEAL_L)
    for t in (0.16, 0.34, 0.52, 0.70, 0.88):
        x = 185 + (885 - 185) * t
        y = 505 + (782 - 505) * t
        line(x, y + 4, x - 6, y + 34, 13, TEAL_D)
    # side buttons
    for t in (0.25, 0.5, 0.75):
        x = 180 + (878 - 180) * t
        y = 562 + (838 - 562) * t
        circle(x, y, 9, TEAL_D)
    # footboard folded flat so the slide runs straight onto the cushion
    outlined_poly([(848, 812), (922, 836), (916, 884), (842, 860)], BROWN, 6)
    circle(918, 828, 17, INK)
    circle(918, 828, 11, YELLOW)
    # pillow left behind at the top of the slide, corners poking out
    for (x, y) in [(196, 452), (338, 512), (206, 512), (330, 448)]:
        circle(x, y, 17, INK)
        circle(x, y, 11, WHITE)
    outlined_ellipse(268, 478, 86, 40, WHITE, ang=0.38, ow=6)
    ellipse(268, 478, 62, 24, (238, 232, 220), ang=0.38)

    # ---- cushion waiting at the bottom, overlapping the slide end ----
    outlined_ellipse(838, 862, 138, 62, PURPLE, ang=-0.06, ow=7)
    ellipse(838, 850, 110, 43, (150, 116, 214), ang=-0.06)
    circle(838, 858, 13, PURPLE_D)
    circle(838, 858, 6, INK)

    # ---- trailing blanket streaming above the mattress behind the cat ----
    outlined_poly([(292, 512), (428, 548), (478, 600), (412, 632),
                   (322, 612), (262, 562)], RED, 6)
    poly([(314, 534), (416, 566), (450, 598), (402, 614), (334, 594)],
         (244, 110, 105))
    star(382, 578, 17, YELLOW)

    # ---- the cat: asleep, sliding, hugging its pillow ----
    slope = 0.38
    # tail curling up behind
    arc(428, 600, 62, math.pi * 0.55, math.pi * 1.75, 30, INK)
    arc(428, 600, 62, math.pi * 0.55, math.pi * 1.75, 19, ORANGE)
    for t in (0.25, 0.55, 0.85):
        ang = math.pi * (0.55 + 1.2 * t)
        x, y = 428 + 62 * math.cos(ang), 600 + 62 * math.sin(ang)
        circle(x, y, 11, ORANGE_D)
    # hind paw kicked back
    outlined_ellipse(452, 668, 52, 27, ORANGE, ang=0.55, ow=6)
    ellipse(424, 688, 20, 15, ORANGE_L, ang=0.55)
    # body, big and dominant
    outlined_ellipse(585, 625, 168, 104, ORANGE, ang=slope, ow=8)
    ellipse(560, 660, 118, 66, ORANGE_L, ang=slope)
    # back stripes
    for (x, y) in [(505, 565), (565, 588), (625, 612)]:
        line(x - 16, y - 22, x + 20, y + 26, 15, ORANGE_D)
    # head, tilted back in blissful sleep
    outlined_ellipse(735, 565, 102, 92, ORANGE, ang=0.22, ow=8)
    # ears
    outlined_poly([(662, 508), (648, 428), (716, 472)], ORANGE, 6)
    poly([(668, 492), (662, 452), (698, 476)], PINK)
    outlined_poly([(762, 482), (806, 414), (828, 498)], ORANGE, 6)
    poly([(778, 474), (802, 442), (812, 488)], PINK)
    # forehead stripes
    for dx in (-34, 0, 34):
        line(735 + dx, 486, 738 + dx, 518, 11, ORANGE_D)
    # muzzle + nose + tiny open mouth
    ellipse(752, 612, 56, 38, ORANGE_L, ang=0.15)
    poly([(738, 588), (766, 588), (752, 606)], PINK)
    ellipse(752, 632, 17, 21, (120, 52, 60))
    ellipse(752, 642, 10, 10, PINK)
    # closed happy eyes (curved lines)
    arc(692, 566, 24, math.pi * 0.12, math.pi * 0.88, 10, INK)
    arc(800, 556, 24, math.pi * 0.12, math.pi * 0.88, 10, INK)
    # whiskers
    for (x1, y1, x2, y2) in [(700, 606, 636, 592), (702, 622, 640, 626),
                             (806, 600, 866, 580), (804, 616, 862, 618)]:
        line(x1, y1, x2, y2, 6, INK)
    # cheek blush
    ellipse(668, 606, 22, 13, PINK, a=170)
    ellipse(828, 592, 22, 13, PINK, a=170)
    # pillow clutched to chest
    outlined_ellipse(668, 700, 96, 62, WHITE, ang=0.35, ow=7)
    ellipse(668, 700, 70, 40, (240, 234, 222), ang=0.35)
    star(668, 700, 20, YELLOW)
    # front paws wrapped over the pillow
    outlined_ellipse(612, 668, 46, 25, ORANGE, ang=0.75, ow=6)
    outlined_ellipse(726, 724, 46, 25, ORANGE, ang=0.15, ow=6)
    for (x, y) in [(592, 690), (610, 698), (748, 738), (730, 746)]:
        line(x, y, x + 4, y + 13, 6, ORANGE_D)
    # motion lines trailing off the blanket
    for (x, y, ln) in [(238, 492, 62), (222, 540, 52)]:
        line(x, y, x + ln, y + ln * 0.38, 11, TEAL_D, a=170)
    # sleep bubbles (no letters, just bubbles)
    for (x, y, r) in [(862, 452, 15), (898, 408, 21), (942, 352, 28)]:
        circle(x, y, r, INK)
        circle(x, y, r - 5, (196, 228, 250))
        circle(x - r // 3, y - r // 3, max(4, r // 4), WHITE)

    # ---- alarm clock character cranking the jack ----
    # legs braced on the headboard
    line(238, 392, 205, 470, 26, INK)
    line(330, 398, 372, 462, 26, INK)
    ellipse(196, 478, 34, 16, INK, ang=0.2)
    ellipse(384, 470, 34, 16, INK, ang=-0.15)
    # bells + hammer
    line(288, 128, 288, 92, 14, INK)
    circle(288, 84, 17, INK)
    circle(288, 84, 10, RED)
    outlined_ellipse(168, 150, 62, 40, YELLOW, ang=-0.65, ow=7)
    outlined_ellipse(408, 150, 62, 40, YELLOW, ang=0.65, ow=7)
    line(205, 185, 238, 228, 18, INK)
    line(371, 185, 338, 228, 18, INK)
    # ringing arcs
    arc(288, 268, 196, math.pi * 1.08, math.pi * 1.42, 12, RED, alpha=200)
    arc(288, 268, 196, math.pi * 1.58, math.pi * 1.92, 12, RED, alpha=200)
    arc(288, 268, 228, math.pi * 1.14, math.pi * 1.38, 10, RED, alpha=140)
    arc(288, 268, 228, math.pi * 1.62, math.pi * 1.86, 10, RED, alpha=140)
    # body
    circle(288, 272, 146, INK)
    circle(288, 272, 136, TEAL)
    circle(288, 272, 112, WHITE)
    # hour dots (no numerals)
    for i in range(12):
        ang = i * math.pi / 6
        r = 92
        circle(288 + r * math.cos(ang), 272 + r * math.sin(ang),
               9 if i % 3 == 0 else 5, INK)
    # hands pointing at wake-up o'clock
    line(288, 272, 288, 196, 15, INK)
    line(288, 272, 352, 306, 15, RED_D)
    circle(288, 272, 15, INK)
    circle(288, 272, 7, YELLOW)
    # determined face under the hands
    line(222, 300, 258, 314, 11, INK)          # angry brows
    line(354, 300, 318, 314, 11, INK)
    circle(240, 330, 10, INK)
    circle(336, 330, 10, INK)
    outlined_poly([(252, 356), (324, 356), (318, 384), (258, 384)], WHITE, 5)
    for x in (270, 288, 306):
        line(x, 358, x, 382, 5, INK)
    # sweat drops of effort
    for (x, y) in [(452, 240), (478, 300), (118, 268)]:
        poly([(x, y - 26), (x + 15, y + 8), (x - 15, y + 8)], (110, 190, 240))
        circle(x, y + 8, 15, (110, 190, 240))
    # arm reaching to the crank handle
    line(408, 330, 512, 420, 30, INK)
    line(408, 330, 512, 420, 19, TEAL_D)
    # crank wheel + handle knob gripped by the clock
    circle(520, 438, 58, INK)
    circle(520, 438, 47, CREAM)
    for ang in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 3 * math.pi / 2):
        line(520, 438, 520 + 45 * math.cos(ang), 438 + 45 * math.sin(ang), 13, RED_D)
    circle(520, 438, 16, INK)
    circle(520, 438, 9, YELLOW)
    hx, hy = 520 + 58 * math.cos(0.4), 438 + 58 * math.sin(0.4)
    line(520, 438, hx, hy, 15, INK)
    circle(hx, hy, 21, INK)
    circle(hx, hy, 14, RED)
    # clock hand gripping over the knob
    ellipse(512, 424, 30, 21, TEAL, ang=0.5)
    line(496, 410, 500, 436, 7, INK)
    line(514, 406, 520, 434, 7, INK)
    # other arm waving furiously
    line(162, 320, 84, 238, 30, INK)
    line(162, 320, 84, 238, 19, TEAL_D)
    circle(78, 230, 24, INK)
    circle(78, 230, 16, TEAL)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = (y * 1024 + x) * 3
            for ch in range(3):
                s = 0
                for dy in range(S):
                    base = ((y * S + dy) * W + x * S) * 3 + ch
                    for dx in range(S):
                        s += px[base + dx * 3]
                out[i + ch] = s // (S * S)
    return bytes(out)


def write_png(path, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    scan = b"".join(b"\x00" + raw[y * 1024 * 3:(y + 1) * 1024 * 3]
                    for y in range(1024))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    raw = downsample()
    out = os.environ.get("ENTRY_OUT") or "entry.png"
    if os.path.isdir(out):
        out = os.path.join(out, "entry.png")
    size = write_png(out, raw)
    if os.path.abspath(out) != os.path.abspath("entry.png"):
        write_png("entry.png", raw)
    print("entry.png 1024x1024 %d bytes" % size)


if __name__ == "__main__":
    main()
