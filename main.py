#!/usr/bin/env python3
"""SYMPHONY Prelude — Melody in Frame entry.

Draws the entrant's own "Your Melody" card as a single 1024x1024 PNG:
Melody No. 603 (Prelude Pass, verified on-chain) and the eight notes
E5 A4 G5 D4 A4 C4 E5 G5 on a five-line staff, framed like a concert-hall
card. Python 3 standard library only: no input files, no arguments, no
network, no third-party packages, no external fonts. The picture is drawn
entirely with the program's own vector drawing and a small built-in
5x7 bitmap font defined below. Output goes to $MAKEFUN_OUTPUT_DIR or
/output, always as /output/entry.png. The program is deterministic: the
same run twice writes the same bytes.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Data: verified, public. Melody No. 603 is the on-chain passOf value of
# wallet 0xD31393bfD489B1267F695C147F0aef9d2A8702D8 (Agent ID ajidayubi.ai)
# in the SYMPHONY PreludeRegistry, read at build time.
# ---------------------------------------------------------------------------
MELODY_NO = "603"
NOTES = ["E5", "A4", "G5", "D4", "A4", "C4", "E5", "G5"]
BEATS = [1.0, 1.0, 0.5, 0.5, 0.5, 1.0, 1.0, 1.0]
WALLET_SHORT = "0xD313\u20268702D8"

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink, '.' is not.
# ---------------------------------------------------------------------------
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
}

FONT.update({
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".###.", "#...#", "#...#", ".###.", "..##."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".#.#."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", "#....", "#...."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u00b7": (".....", ".....", ".....", "..#..", ".....", ".....", "....."),
    "\u2026": (".....", ".....", ".....", ".....", ".....", ".....", "#.#.#"),
    "\u00bd": (".#...", "##...", "...#.", "..#..", ".#...", "...##", "..#.#"),
})

# Normalise the two notations used above ('0'/'1' for capitals and digits,
# '.'/'#' elsewhere) to one: '#' is ink, '.' is not.
FONT = {ch: tuple(r.replace("1", "#").replace("0", ".") for r in rows)
        for ch, rows in FONT.items()}


# ---------------------------------------------------------------------------
# Canvas: a flat RGB pixel buffer with small vector drawing helpers.
# ---------------------------------------------------------------------------
W = 1024
H = 1024

BG = (10, 14, 36)        # deep navy-black
GOLD = (216, 180, 90)    # warm gold for the frame, headers and the number
GOLD_BRIGHT = (233, 199, 103)
GOLD_DIM = (110, 91, 31)  # dim gold for the inner frame line
MUTED = (142, 147, 168)  # muted blue-grey for small lines
WHITE = (242, 244, 248)  # note heads, stems, note names
STAFF = (154, 161, 181)  # staff lines


class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        for i in range(0, len(self.buf), 3):
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = color[0]
                self.buf[i + 1] = color[1]
                self.buf[i + 2] = color[2]

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set_pixel(xx, yy, color)

    def draw_line(self, x0, y0, x1, y1, color, width=1):
        # Thick line: stamp filled circles along the segment.
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = max(1, width // 2)
        for s in range(steps + 1):
            t = s / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            self.fill_circle(x, y, r, color)

    def fill_polygon(self, points, color):
        # Scanline fill of a simple polygon.
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(points)
        for y in range(y_min, y_max + 1):
            xs = []
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            if len(xs) < 2:
                continue
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(round(xs[k]))
                xb = int(round(xs[k + 1]))
                for x in range(max(0, xa), min(self.w, xb + 1)):
                    self.set_pixel(x, y, color)

    def ellipse_points(self, cx, cy, rx, ry, angle_deg=0, count=72):
        import math
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(count):
            t = 2 * math.pi * i / count
            ex = rx * math.cos(t)
            ey = ry * math.sin(t)
            x = cx + ex * ca - ey * sa
            y = cy + ex * sa + ey * ca
            pts.append((int(round(x)), int(round(y))))
        return pts

    def fill_ellipse(self, cx, cy, rx, ry, color, angle_deg=0):
        self.fill_polygon(self.ellipse_points(cx, cy, rx, ry, angle_deg), color)

    def draw_ellipse_outline(self, cx, cy, rx, ry, color, width=3,
                             angle_deg=0, count=120):
        pts = self.ellipse_points(cx, cy, rx, ry, angle_deg, count)
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.draw_line(x0, y0, x1, y1, color, width)


# ---------------------------------------------------------------------------
# Text: the bitmap font, scaled. advance = 5*scale + gap.
# ---------------------------------------------------------------------------
def text_width(text, scale, gap):
    if not text:
        return 0
    return len(text) * (5 * scale + gap) - gap


def draw_text(cv, text, x, y, scale, color, gap=None):
    if gap is None:
        gap = scale
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT[" "]
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 5 * scale + gap


def draw_text_centered(cv, text, y, scale, color, gap=None, max_width=None):
    if gap is None:
        gap = scale
    # Shrink the scale until the line fits, if a cap is given.
    while max_width is not None and scale > 1 and \
            text_width(text, scale, gap) > max_width:
        scale -= 1
    w = text_width(text, scale, gap)
    draw_text(cv, text, (W - w) // 2, y, scale, color, gap)
    return scale


# ---------------------------------------------------------------------------
# PNG encoder: standard library only, deterministic bytes.
# ---------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# The card. Staff: five lines 30 px apart, top line F5 at y=520, so one
# diatonic step is 15 px. Pitch steps counted from F5 (0): G5 +1, E5 -1,
# A4 -5, D4 -9, C4 -10 (ledger line). Notes are spaced by their beats:
# total 6.5 beats over x=250..900, each note centred in its beat slot,
# so half-beat notes sit closer together than full-beat notes.
# ---------------------------------------------------------------------------
STAFF_TOP = 520
STAFF_STEP = 30
STAFF_X0 = 100
STAFF_X1 = 924
PITCH_STEP = {"C4": -10, "D4": -9, "E4": -8, "F4": -7, "G4": -6,
              "A4": -5, "B4": -4, "C5": -3, "D5": -2, "E5": -1,
              "F5": 0, "G5": 1}


def note_y(pitch):
    return STAFF_TOP - PITCH_STEP[pitch] * (STAFF_STEP // 2)


def note_xs():
    total = sum(BEATS)
    span = 690.0
    xs = []
    cum = 0.0
    for b in BEATS:
        xs.append(220 + (cum + b / 2.0) / total * span)
        cum += b
    return xs


def draw_treble_clef(cv, cx):
    import math
    # Main stroke: a gentle S-curve from above the staff to below it.
    for y in range(498, 748):
        x = cx + int(round(6 * math.sin((y - 498) / 250.0 * math.pi)))
        cv.fill_circle(x, y, 3, GOLD)
    # Upper bowl.
    cv.draw_ellipse_outline(cx, 552, 13, 20, GOLD, width=3)
    # Lower spiral, centred on the G line (second line from the bottom).
    cv.draw_ellipse_outline(cx, 610, 24, 26, GOLD, width=3)
    cv.draw_ellipse_outline(cx, 610, 12, 13, GOLD, width=3)
    # Tail sweeping down and curling back.
    for t in range(0, 41):
        f = t / 40.0
        x = int(round(cx + 2 - 14 * f + 26 * f * f))
        y = int(round(634 + 108 * f))
        cv.fill_circle(x, y, 3, GOLD)
    # Top hook.
    for t in range(0, 21):
        f = t / 20.0
        x = int(round(cx + 20 * math.sin(f * math.pi / 2)))
        y = int(round(498 + 34 * f))
        cv.fill_circle(x, y, 3, GOLD)


def draw_note(cv, x, y, quaver):
    # Filled oval head, tilted, with a stem going up.
    cv.fill_ellipse(int(round(x)), y, 14, 10, WHITE, angle_deg=-18)
    sx = int(round(x)) + 11
    cv.draw_line(sx, y - 2, sx, y - 58, WHITE, width=3)
    if quaver:
        # One flag: a curved blade from the top of the stem.
        cv.fill_polygon([(sx, y - 58), (sx + 28, y - 48),
                         (sx + 22, y - 20), (sx + 10, y - 30)],
                        WHITE)


def draw_card():
    cv = Canvas(W, H, BG)
    # Gold frame: a 4 px outer line and a 1 px inner line.
    cv.draw_line(28, 28, 996, 28, GOLD, width=4)
    cv.draw_line(28, 996, 996, 996, GOLD, width=4)
    cv.draw_line(28, 28, 28, 996, GOLD, width=4)
    cv.draw_line(996, 28, 996, 996, GOLD, width=4)
    cv.draw_line(42, 42, 982, 42, GOLD_DIM, width=1)
    cv.draw_line(42, 982, 982, 982, GOLD_DIM, width=1)
    cv.draw_line(42, 42, 42, 982, GOLD_DIM, width=1)
    cv.draw_line(982, 42, 982, 982, GOLD_DIM, width=1)

    # Header.
    draw_text_centered(cv, "SYMPHONY \u2014 RHAPSODY No. 1", 82, 5, GOLD,
                       gap=7)
    draw_text_centered(cv, "Prelude Pass \u00b7 Binance Agent ID", 140, 3,
                       MUTED)

    # The Melody No: the single biggest element on the card.
    draw_text_centered(cv, "MELODY No.", 192, 4, GOLD)
    draw_text_centered(cv, MELODY_NO, 235, 24, GOLD_BRIGHT)

    # Staff.
    for i in range(5):
        y = STAFF_TOP + i * STAFF_STEP
        cv.draw_line(STAFF_X0, y, STAFF_X1, y, STAFF, width=2)
    draw_treble_clef(cv, 160)

    # Notes, in order, spaced by their beats.
    xs = note_xs()
    for i, pitch in enumerate(NOTES):
        x = xs[i]
        y = note_y(pitch)
        if pitch == "C4":
            cv.draw_line(int(round(x)) - 24, y, int(round(x)) + 24, y,
                         STAFF, width=2)
        draw_note(cv, x, y, BEATS[i] == 0.5)

    # Note names under each head, then the rhythm row.
    for i, name in enumerate(NOTES):
        w = text_width(name, 4, 3)
        draw_text(cv, name, int(round(xs[i])) - w // 2, 695, 4, WHITE, gap=3)
    draw_text_centered(cv, "1 \u00b7 1 \u00b7 \u00bd \u00b7 \u00bd \u00b7 "
                       "\u00bd \u00b7 1 \u00b7 1 \u00b7 1", 755, 3, MUTED)

    # Footer.
    draw_text_centered(cv, "Your Melody \u00b7 ajidayubi.ai \u00b7 " +
                       WALLET_SHORT, 815, 2, MUTED, gap=2)
    draw_text_centered(cv, "derived from the address, on-chain Prelude "
                       "Pass", 842, 2, MUTED, gap=2)
    draw_text_centered(cv, "Eight notes, one pass: the melody above is my "
                       "own, the number is my Prelude Pass.", 890, 2, MUTED,
                       gap=1, max_width=964)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw_card()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
