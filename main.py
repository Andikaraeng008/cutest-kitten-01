"""Cutest Kitten Picture Showdown - make.fun entry.

A tiny ginger kitten in a warm morning sunbeam on a wooden windowsill,
head tilted up, huge glossy eyes locked on a little orange butterfly
hovering just above its nose, one paw lifted toward it, a red yarn ball
at its feet. Drawn from scratch with Python stdlib only (raw PNG encoder),
fully deterministic: two runs produce byte-identical output.
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024
img = bytearray(W * H * 3)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def row(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    n = x1 - x0 + 1
    img[(y * W + x0) * 3:(y * W + x1 + 1) * 3] = bytes(c) * n


def ell(cx, cy, rx, ry, c, c2=None):
    """Filled ellipse, optionally with a vertical gradient c -> c2."""
    for dy in range(-ry, ry + 1):
        t = dy / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - t * t)))
        col = c if c2 is None else mix(c, c2, (dy + ry) / (2.0 * ry))
        row(cy + dy, cx - dx, cx + dx, col)


def disc(cx, cy, r, c, c2=None):
    ell(cx, cy, r, r, c, c2)


def poly(pts, c):
    ymin = max(0, min(y for _, y in pts))
    ymax = min(H - 1, max(y for _, y in pts))
    n = len(pts)
    for y in range(ymin, ymax + 1):
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            row(y, int(xs[i]), int(xs[i + 1]), c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        if 0 <= x0 < W and 0 <= y0 < H:
            o = (y0 * W + x0) * 3
            img[o:o + 3] = bytes(c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += img[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---- palette ----
WALL_TOP = (251, 238, 208)
WALL_BOT = (246, 219, 168)
FLOOR_TOP = (201, 155, 106)
FLOOR_BOT = (168, 123, 78)
FUR = (233, 151, 66)
FUR_DARK = (203, 118, 40)
FUR_LIGHT = (246, 182, 108)
CREAM = (250, 226, 182)
CREAM_LIGHT = (253, 240, 213)
PINK = (242, 160, 160)
NOSE = (224, 102, 118)
EYE_RIM = (122, 74, 18)
EYE_OUT = (185, 122, 24)
EYE_MID = (224, 154, 38)
EYE_IN = (245, 192, 74)
BLACK = (30, 20, 14)
WHITE = (255, 255, 255)
WHISKER = (250, 240, 220)


def background():
    # warm cream wall
    for y in range(0, 790):
        row(y, 0, W - 1, mix(WALL_TOP, WALL_BOT, y / 790.0))
    # soft morning glow, upper left: nested spans per row, each ring
    # blended toward the wall colour of its own row, so no hard edge
    glow_c = (255, 244, 208)
    for dy in range(-300, 301):
        y = 210 + dy
        if y < 0 or y >= 790:
            continue
        t = dy / 300.0
        base = math.sqrt(max(0.0, 1.0 - t * t))
        wy = mix(WALL_TOP, WALL_BOT, y / 790.0)
        fv = 1.0 - abs(t)
        for k in range(5, 0, -1):
            frac = k / 5.0
            s = 0.55 * fv * (1.0 - 0.85 * frac)
            dx = int(430 * base * frac)
            row(y, 300 - dx, 300 + dx, mix(wy, glow_c, s))
    # wooden floor
    for y in range(790, H):
        row(y, 0, W - 1, mix(FLOOR_TOP, FLOOR_BOT, (y - 790) / 234.0))
    for y in (846, 902, 958):
        row(y, 0, W - 1, (150, 108, 66))
        row(y + 1, 0, W - 1, (150, 108, 66))
    for x in (300, 700):
        for y in range(790, H):
            o = (y * W + x) * 3
            img[o:o + 3] = bytes((150, 108, 66))


def tail():
    # curled tail sweeping up the right side, behind the body:
    # many overlapping discs along a smooth curve so it reads as one tail
    p0 = (695, 905)
    p1 = (875, 865)
    p2 = (790, 635)
    pts = []
    for k in range(37):
        t = k / 36.0
        x = int((1 - t) * (1 - t) * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0])
        y = int((1 - t) * (1 - t) * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
        pts.append((x, y))
    for (x, y) in pts:
        disc(x, y, 34, FUR)
    for (x, y) in pts:
        disc(x, y, 27, FUR, FUR_LIGHT)
    # dark tabby rings on the tail
    for k in (12, 20, 28):
        x, y = pts[k]
        x2, y2 = pts[k + 1]
        dx, dy = x2 - x, y2 - y
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        line(int(x - 24 * nx), int(y - 24 * ny),
             int(x + 24 * nx), int(y + 24 * ny), FUR_DARK)
    disc(pts[-1][0], pts[-1][1], 27, FUR_LIGHT)


def body():
    ell(520, 790, 215, 185, FUR, FUR_DARK)
    # cream chest and belly
    ell(520, 815, 130, 125, CREAM, (240, 205, 155))
    # raised foreleg reaching up-left toward the butterfly
    poly([(385, 845), (318, 722), (352, 700), (420, 840)], FUR)
    disc(335, 705, 40, FUR)
    disc(335, 705, 34, CREAM)
    line(328, 716, 328, 734, FUR_DARK)
    line(342, 716, 342, 734, FUR_DARK)
    # resting front paws
    ell(455, 935, 56, 38, FUR)
    ell(455, 935, 48, 32, CREAM)
    ell(590, 935, 56, 38, FUR)
    ell(590, 935, 48, 32, CREAM)
    for px in (448, 462, 583, 597):
        line(px, 948, px, 966, FUR_DARK)
    # fur tufts along the body outline
    for k in range(24):
        a = math.radians(200 + k * 6)
        x = int(520 + 212 * math.cos(a))
        y = int(790 + 182 * math.sin(a))
        line(x, y, x + int(10 * math.cos(a)), y + int(10 * math.sin(a)),
             FUR_DARK)


def head():
    # ears first, head overlaps their bases
    poly([(362, 336), (392, 188), (472, 302)], FUR)
    poly([(598, 302), (652, 192), (690, 340)], FUR)
    poly([(392, 312), (406, 232), (448, 292)], PINK)
    poly([(610, 292), (640, 228), (662, 314)], PINK)
    # head with a slight warm gradient
    ell(515, 445, 180, 160, FUR, FUR_LIGHT)
    # cheek fluff
    for (x, y) in ((348, 500), (352, 540), (682, 500), (678, 540)):
        poly([(x, y - 18), (x + 16, y + 6), (x - 6, y + 16)], FUR_LIGHT)
    # forehead tabby stripes
    for (x0, y0, x1, y1) in ((470, 320, 478, 352), (515, 312, 515, 346),
                             (560, 320, 552, 352)):
        line(x0, y0, x1, y1, FUR_DARK)
        line(x0 + 2, y0, x1 + 2, y1, FUR_DARK)
    # cream muzzle
    ell(478, 548, 42, 30, CREAM_LIGHT)
    ell(556, 548, 42, 30, CREAM_LIGHT)
    # pink nose
    poly([(502, 508), (536, 508), (519, 530)], NOSE)
    disc(519, 528, 7, NOSE)
    # little mouth
    line(519, 532, 505, 548, (150, 80, 50))
    line(519, 532, 533, 548, (150, 80, 50))
    # blush
    ell(415, 500, 24, 14, (244, 170, 150))
    ell(618, 495, 24, 14, (244, 170, 150))
    # whiskers
    for (x0, y0, x1, y1) in ((440, 540, 330, 520), (440, 552, 336, 552),
                             (440, 564, 344, 584), (598, 540, 708, 518),
                             (598, 552, 702, 550), (598, 564, 694, 582)):
        line(x0, y0, (x0 + x1) // 2, (y0 + y1) // 2, WHISKER)
        line((x0 + x1) // 2, (y0 + y1) // 2, x1, y1, WHISKER)


def eye(cx, cy):
    # dark rim, amber iris with radial shading, tall pupil, gloss
    ell(cx, cy, 50, 56, EYE_RIM)
    ell(cx, cy, 45, 51, EYE_OUT)
    ell(cx, cy, 38, 44, EYE_MID)
    ell(cx, cy, 28, 34, EYE_IN)
    ell(cx, cy, 16, 20, (250, 214, 110))
    # pupil shifted up-left: gaze locked on the butterfly
    ell(cx - 8, cy - 8, 11, 32, BLACK)
    # glossy highlights
    disc(cx - 16, cy - 20, 12, WHITE)
    disc(cx + 14, cy + 16, 5, WHITE)


def butterfly():
    bx, by = 340, 160
    # wings with dark outline, orange fill, white dots
    ell(bx - 26, by - 18, 36, 28, (160, 70, 20))
    ell(bx + 26, by - 18, 36, 28, (160, 70, 20))
    ell(bx - 26, by - 18, 31, 23, (240, 138, 46))
    ell(bx + 26, by - 18, 31, 23, (240, 138, 46))
    ell(bx - 20, by + 16, 22, 17, (160, 70, 20))
    ell(bx + 20, by + 16, 22, 17, (160, 70, 20))
    ell(bx - 20, by + 16, 18, 13, (246, 166, 70))
    ell(bx + 20, by + 16, 18, 13, (246, 166, 70))
    disc(bx - 26, by - 20, 5, WHITE)
    disc(bx + 26, by - 20, 5, WHITE)
    disc(bx - 18, by - 8, 3, WHITE)
    disc(bx + 18, by - 8, 3, WHITE)
    # body and antennae
    ell(bx, by, 5, 15, BLACK)
    line(bx - 3, by - 12, bx - 12, by - 30, BLACK)
    line(bx + 3, by - 12, bx + 12, by - 30, BLACK)


def props():
    # potted plant, left
    ell(140, 822, 17, 58, (94, 155, 78))
    ell(172, 800, 18, 68, (110, 175, 88))
    ell(112, 832, 15, 48, (84, 140, 70))
    poly([(108, 878), (202, 878), (192, 952), (118, 952)], (201, 111, 74))
    row(878, 108, 202, (180, 96, 62))
    # red yarn ball, right, with a loose strand to the kitten
    disc(848, 936, 46, (217, 79, 79))
    disc(848, 936, 40, (226, 96, 96))
    for k in range(5):
        a = math.radians(20 + k * 30)
        x0 = int(848 + 38 * math.cos(a))
        y0 = int(936 + 38 * math.sin(a))
        x1 = int(848 + 38 * math.cos(a + 0.5))
        y1 = int(936 + 38 * math.sin(a + 0.5))
        line(x0, y0, x1, y1, (180, 55, 55))
    line(812, 918, 760, 880, (217, 79, 79))
    line(760, 880, 700, 862, (217, 79, 79))


def main():
    background()
    props()
    tail()
    body()
    head()
    eye(445, 415)
    eye(595, 410)
    butterfly()
    os.makedirs("/output", exist_ok=True)
    size = save_png("/output/entry.png")
    print("wrote /output/entry.png", size, "bytes")


if __name__ == "__main__":
    main()
