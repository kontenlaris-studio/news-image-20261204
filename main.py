#!/usr/bin/env python3
"""News Image — 4 December 2026. Pure stdlib (struct/zlib) PNG renderer.

Story: Nvidia CEO Jensen Huang was grilled for three hours by the US
Senate Banking Committee on Thursday 3 December (reported Friday 4
December) over Nvidia AI chips reaching China in breach of export
controls. Both parties attacked him — chair Tim Scott said national
security had been jeopardised, Elizabeth Warren said he had lied —
and Huang admitted he believed computers were being smuggled into
China carrying Nvidia chips. Sources: Reuters (3 Dec 2026), USA Today
(3 Dec 2026).

One 1024x1024 PNG, drawn entirely in code: a software RGB canvas,
a built-in 5x7 pixel font, and a hand-rolled PNG encoder. No network,
no external assets, deterministic bytes.
"""

import binascii
import hashlib
import math
import os
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

NAVY = (11, 30, 58)
NAVY_DARK = (7, 20, 40)
RED = (178, 24, 34)
RED_DARK = (132, 14, 22)
GOLD = (232, 184, 75)
CREAM = (246, 240, 224)
WOOD = (96, 64, 38)
WOOD_DARK = (66, 44, 26)
WOOD_LIGHT = (128, 92, 56)
GREEN = (34, 139, 34)
GREEN_BRIGHT = (74, 200, 90)
GREEN_DARK = (16, 70, 30)
SKIN = (216, 172, 132)
HAIR = (28, 22, 18)
LEATHER = (22, 22, 26)
LEATHER_SHEEN = (58, 58, 66)
GREY = (150, 158, 168)
WHITE = (240, 240, 235)

# 5x7 pixel font: '#' = on, '.' = off. Only the glyphs this poster needs.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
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
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
}


class Canvas:
    """Minimal software RGB canvas."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        row = bytes(c) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, c, thick=1):
        self.rect(x0, y, x1, y + thick, c)

    def vline(self, x, y0, y1, c, thick=1):
        self.rect(x, y0, x + thick, y1, c)

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            t = (y - cy) / r
            if abs(t) > 1:
                continue
            dx = int(r * math.sqrt(1 - t * t))
            self.rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def polygon(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, c)

    def star(self, cx, cy, r, c):
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((int(cx + rr * math.cos(ang)),
                        int(cy + rr * math.sin(ang))))
        self.polygon(pts, c)

    def _glyph(self, ch, x, y, scale, c):
        g = FONT.get(ch, FONT[" "])
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == "1":
                    self.rect(x + col * scale, y + r * scale,
                              x + (col + 1) * scale,
                              y + (r + 1) * scale, c)

    def text(self, s, cx, y, scale, c):
        """Centered text."""
        x = cx - (len(s) * 6 * scale - scale) // 2
        for ch in s:
            self._glyph(ch, x, y, scale, c)
            x += 6 * scale

    def text_left(self, s, x, y, scale, c):
        for ch in s:
            self._glyph(ch, x, y, scale, c)
            x += 6 * scale


def png_bytes(cv):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = b"".join(
        b"\x00" + bytes(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
        for y in range(cv.h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def us_flag(cv, x, y, w, h):
    """Stars and stripes, drawn in code."""
    stripe = h // 13
    for i in range(13):
        cv.rect(x, y + i * stripe, x + w, y + (i + 1) * stripe,
                RED if i % 2 == 0 else WHITE)
    canton_w = int(w * 0.4)
    canton_h = stripe * 7
    cv.rect(x, y, x + canton_w, y + canton_h, NAVY)
    for r in range(4):
        for col in range(5):
            cv.disc(x + 6 + col * 9, y + 6 + r * 9, 2, WHITE)


def china_flag(cv, x, y, w, h):
    cv.rect(x, y, x + w, y + h, (222, 32, 40))
    cv.star(x + int(w * 0.22), y + int(h * 0.3), 8, GOLD)
    for sx, sy in [(0.55, 0.14), (0.68, 0.28), (0.68, 0.5), (0.55, 0.62)]:
        cv.star(x + int(w * sx), y + int(h * sy), 4, GOLD)


def ai_chip(cv, cx, cy, s):
    """A glowing AI chip: body, pins, circuit traces."""
    # Traces radiating from the chip (cardinal directions only).
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        x0 = cx + dx * (s // 2)
        y0 = cy + dy * (s // 2)
        x1 = cx + dx * (s // 2 + 20)
        y1 = cy + dy * (s // 2 + 20)
        if dx == 0:
            cv.vline(min(x0, x1), min(y0, y1), max(y0, y1), GREEN_DARK, 3)
        else:
            cv.hline(min(x0, x1), max(x0, x1), (y0 + y1) // 2,
                     GREEN_DARK, 3)
        cv.disc(x1, y1, 4, GREEN_BRIGHT)
    # Diagonal traces, stepped.
    for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        for k in range(0, 21, 5):
            cv.rect(cx + dx * (s // 2 + k) - 2,
                    cy + dy * (s // 2 + k) - 2,
                    cx + dx * (s // 2 + k) + 2,
                    cy + dy * (s // 2 + k) + 2, GREEN_DARK)
        cv.disc(cx + dx * (s // 2 + 24), cy + dy * (s // 2 + 24), 4,
                GREEN_BRIGHT)
    # Pins on all four sides.
    for i in range(6):
        off = -s // 2 + 14 + i * ((s - 28) // 5)
        cv.rect(cx + off, cy - s // 2 - 12, cx + off + 10,
                cy - s // 2, GREEN_BRIGHT)
        cv.rect(cx + off, cy + s // 2, cx + off + 10,
                cy + s // 2 + 12, GREEN_BRIGHT)
        cv.rect(cx - s // 2 - 12, cy + off, cx - s // 2,
                cy + off + 10, GREEN_BRIGHT)
        cv.rect(cx + s // 2, cy + off, cx + s // 2 + 12,
                cy + off + 10, GREEN_BRIGHT)
    # Body + die.
    cv.rect(cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2, GREEN)
    cv.rect(cx - s // 2, cy - s // 2, cx + s // 2, cy - s // 2 + 8,
            GREEN_BRIGHT)
    inner = s // 2 - 18
    cv.rect(cx - inner, cy - inner, cx + inner, cy + inner, GREEN_DARK)
    cv.rect(cx - inner + 8, cy - inner + 8, cx + inner - 8,
            cy + inner - 8, (10, 40, 18))
    # Circuit lines on the die.
    for yy in (-22, 0, 22):
        cv.hline(cx - inner + 14, cx + inner - 14, cy + yy, GREEN_BRIGHT, 2)
    for xx in (-22, 22):
        cv.vline(cx + xx, cy - inner + 14, cy + inner - 14,
                 GREEN_BRIGHT, 2)


def senator(cv, cx, y, skin, suit, hair_c):
    """A seated senator: head, shoulders, microphone."""
    cv.disc(cx, y, 20, skin)
    cv.disc(cx, y - 10, 18, hair_c)  # hair cap
    cv.rect(cx - 20, y - 4, cx + 20, y + 20, skin)  # face below hair
    cv.polygon([(cx - 44, y + 58), (cx - 30, y + 18), (cx - 12, y + 12),
                (cx + 12, y + 12), (cx + 30, y + 18), (cx + 44, y + 58)],
               suit)
    cv.polygon([(cx - 8, y + 14), (cx + 8, y + 14), (cx, y + 34)], WHITE)
    cv.vline(cx + 34, y + 30, y + 58, (30, 30, 34), 3)
    cv.disc(cx + 34, y + 28, 6, (30, 30, 34))


def render():
    cv = Canvas(W, H, NAVY)

    # Wood-panelled hearing room, y 200-830.
    top, bottom = (112, 78, 46), (72, 48, 28)
    for y in range(200, 830):
        t = (y - 200) / 629
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        cv.hline(0, W, y, c)
    for x in range(0, W, 128):
        cv.vline(x, 200, 830, WOOD_DARK, 4)
    cv.hline(0, W, 200, WOOD_LIGHT, 6)

    # Headline band.
    cv.rect(0, 0, W, 200, NAVY)
    cv.rect(0, 200, W, 206, GOLD)
    cv.rect(0, 6, W, 10, GOLD)
    cv.text("CHIPS ON", W // 2, 24, 12, CREAM)
    cv.text("TRIAL", W // 2, 112, 12, GOLD)

    # Evidence screen: the chip, and the road it took.
    cv.rect(322, 236, 702, 452, (12, 12, 16))
    cv.rect(332, 246, 692, 442, (10, 26, 20))
    ai_chip(cv, 496, 330, 120)
    # Dashed red route from the chip to a small Chinese flag.
    x, y = 588, 386
    while x < 640 and y < 416:
        cv.rect(x, y, x + 8, y + 4, RED)
        x += 12
        y += 5
    china_flag(cv, 640, 408, 44, 30)

    # US flag on the left wall.
    cv.vline(60, 250, 372, WOOD_LIGHT, 5)
    cv.disc(60, 248, 5, GOLD)
    us_flag(cv, 68, 262, 120, 78)

    # The dais: five senators behind a long desk, gavel at the end.
    for cx, skin, suit, hair_c in [
            (170, (226, 188, 152), (52, 58, 78), (200, 200, 200)),
            (340, (190, 140, 108), (44, 44, 52), (60, 60, 66)),
            (512, (216, 172, 132), (30, 46, 78), (90, 90, 96)),
            (684, (232, 196, 160), (58, 40, 40), (150, 120, 70)),
            (854, (200, 156, 122), (36, 52, 40), (40, 40, 44))]:
        senator(cv, cx, 512, skin, suit, hair_c)
    cv.rect(70, 566, 954, 640, WOOD_DARK)
    cv.rect(70, 566, 954, 578, WOOD_LIGHT)
    cv.rect(70, 632, 954, 640, (40, 26, 14))
    # Nameplates on the dais: the chair and the ranking member.
    cv.rect(392, 584, 472, 612, CREAM)
    cv.text("SCOTT", 432, 590, 2, NAVY_DARK)
    cv.rect(556, 584, 648, 612, CREAM)
    cv.text("WARREN", 602, 590, 2, NAVY_DARK)
    # Gavel resting on the dais, in the gap between two senators.
    cv.rect(736, 534, 766, 570, WOOD_DARK)
    cv.rect(736, 548, 766, 556, WOOD_LIGHT)
    cv.rect(766, 548, 812, 556, WOOD_LIGHT)
    cv.rect(736, 570, 766, 574, (40, 26, 14))

    # The witness: Huang in his black leather jacket, behind his table.
    cv.disc(512, 668, 32, SKIN)
    cv.disc(512, 652, 30, HAIR)
    cv.rect(480, 656, 544, 700, SKIN)
    cv.polygon([(512 - 74, 768), (512 - 58, 688), (512 - 26, 678),
                (512 + 26, 678), (512 + 58, 688), (512 + 74, 768)],
               LEATHER)
    cv.polygon([(512 - 60, 700), (512 - 26, 682), (512, 700),
                (512 + 26, 682), (512 + 60, 700)], LEATHER_SHEEN)
    cv.polygon([(512 - 12, 680), (512 + 12, 680), (512, 716)], WHITE)
    # Witness-table microphone and nameplate.
    cv.vline(452, 726, 764, (30, 30, 34), 3)
    cv.disc(452, 724, 7, (30, 30, 34))
    cv.rect(372, 768, 652, 830, WOOD_DARK)
    cv.rect(372, 768, 652, 780, WOOD_LIGHT)
    cv.rect(452, 782, 572, 816, CREAM)
    cv.text("HUANG", 512, 790, 3, NAVY_DARK)

    # Bottom fact strip.
    cv.rect(0, 830, W, H, NAVY_DARK)
    cv.rect(0, 830, W, 836, GOLD)
    cv.text("3-HOUR SENATE GRILLING", W // 2, 856, 4, CREAM)
    cv.text("CHIPS SMUGGLED TO CHINA, HE ADMITS", W // 2, 900, 4, GOLD)
    cv.text("BOTH PARTIES: SECURITY AT RISK", W // 2, 944, 4, CREAM)
    cv.text_left("WORLD NEWS IN ONE IMAGE", 48, 986, 3, GREY)
    cv.text_left("4 DECEMBER 2026", 1024 - 48 - 16 * 18, 986, 3, GOLD)
    return cv


def main():
    os.makedirs("/output", exist_ok=True)
    data = png_bytes(render())
    with open(OUT, "wb") as f:
        f.write(data)
    print("wrote", OUT, len(data), "bytes",
          hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
