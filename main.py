#!/usr/bin/env python3
"""One day's world news in one image: Thursday 26 November 2026.

A pure-standard-library Python program. It draws a newspaper front page
summarising five stories first reported on 26 November 2026 and writes it
as a deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png). No network, no randomness, no clock, no fonts
from disk: text is drawn with a small 5x7 bitmap font defined below, and
the PNG bytes are encoded by hand with zlib.

Stories baked in (all first reported on Thu 26 Nov 2026):
  1. Yemen's Houthis say they hit Saudi Arabia's largest oil refinery,
     and Iran says tankers struck mines in the Strait of Hormuz; oil
     prices climb on supply fears.
  2. North Korea's Kim Jong Un calls for wider deployment of tactical
     nuclear weapons and expanded production of nuclear material.
  3. A fuel tanker overturns on Cairo's Ring Road and bursts into
     flames, killing at least 31 people and injuring 21.
  4. Rescuers resume the search for 13 workers trapped in an illegal
     gold mine in West Java, Indonesia, after 13 are confirmed dead.
  5. The US communications regulator clears SpaceX to deploy a million
     data centres in space.
Ticker: South Korea lifts rates to 3.25%; North Korea expels a Swiss
diplomat; US proposes tariffs of up to 25% on India; Puerto Rico's
Jennifer Barreto crowned Miss Universe 2026.
"""

import binascii
import os
import struct
import zlib

W = 1024
H = 1024

# Palette: warm newsprint, deep navy ink, red, gold.
PAPER = (247, 242, 230)
PAPER2 = (238, 231, 214)
INK = (24, 32, 52)
NAVY = (18, 36, 64)
NAVY2 = (36, 60, 94)
GOLD = (198, 158, 38)
RED = (172, 44, 34)
RED2 = (132, 30, 24)
TEAL = (36, 100, 92)
SKY = (126, 178, 212)
SKY2 = (176, 212, 230)
SEA = (36, 88, 118)
SEA2 = (22, 60, 84)
SAND = (212, 184, 138)
GREY = (88, 96, 108)
GREY2 = (56, 64, 76)
WHITE = (255, 255, 255)
ORANGE = (228, 118, 42)
YELLOW = (242, 194, 64)
GREEN = (72, 122, 72)
BROWN = (122, 84, 52)
DARK = (16, 16, 20)

# A 5x7 bitmap font. Each glyph is 7 rows of 5 characters, '#' = ink.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ### ", "#   #", "#    ", "#    ", "#    ", "#   #", " ### "),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ### ", "#   #", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "-": ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "(": ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ")": ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
    "+": ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    "*": ("     ", " # # ", " ### ", "#####", " ### ", " # # ", "     "),
    "[": (" ### ", " #   ", " #   ", " #   ", " #   ", " #   ", " ### "),
    "]": (" ### ", "   # ", "   # ", "   # ", "   # ", "   # ", " ### "),
    "<": ("   # ", "  #  ", " #   ", "#    ", " #   ", "  #  ", "   # "),
    ">": (" #   ", "  #  ", "   # ", "    #", "   # ", "  #  ", " #   "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "@": (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    "•": ("     ", "     ", " ### ", " ### ", " ### ", "     ", "     "),
    "—": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
}


class Canvas:
    """An RGB framebuffer with small flat drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.clip = None
        self.fill_rect(0, 0, w, h, bg)

    def clip_to(self, x, y, w, h):
        self.clip = (int(x), int(y), int(x + w), int(y + h))

    def unclip(self):
        self.clip = None

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, color):
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            if not (cx0 <= x < cx1 and cy0 <= y < cy1):
                return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            x0 = max(x0, cx0)
            y0 = max(y0, cy0)
            x1 = min(x1, cx1)
            y1 = min(y1, cy1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, color, t=2):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def disc(self, cx, cy, r, color):
        cx = int(round(cx))
        cy = int(round(cy))
        r = int(r)
        if r <= 0:
            self.set(cx, cy, color)
            return
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def triangle(self, p1, p2, p3, color):
        # Flat-shaded triangle via horizontal scanlines.
        pts = sorted([p1, p2, p3], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return

        def edge_x(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(int(y0), int(y2) + 1):
            if y < y1:
                xa = edge_x(x0, y0, x1, y1, y)
                xb = edge_x(x0, y0, x2, y2, y)
            else:
                xa = edge_x(x1, y1, x2, y2, y)
                xb = edge_x(x0, y0, x2, y2, y)
            lo, hi = (xa, xb) if xa <= xb else (xb, xa)
            self.fill_rect(int(lo), y, int(hi) - int(lo) + 1, 1, color)

    def flame(self, cx, base_y, w, h, color1, color2):
        # A stylised flame: outer triangle in color1, inner in color2.
        self.triangle((cx - w // 2, base_y), (cx + w // 2, base_y),
                      (cx, base_y - h), color1)
        self.triangle((cx - w // 4, base_y), (cx + w // 4, base_y),
                      (cx, base_y - int(h * 0.55)), color2)


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, color):
    """Draw uppercase text; unknown glyphs render as a blank."""
    s = s.upper()
    cx = int(x)
    for ch in s:
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "#":
                    cv.fill_rect(cx + col_i * scale, y + row_i * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap_text(s, max_chars):
    """Greedy word wrap to at most max_chars per line."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, line_h=None):
    if line_h is None:
        line_h = 7 * scale + 4
    lines = wrap_text(s.upper(), max_chars)
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * line_h, ln, scale, color)
    return y + len(lines) * line_h


# ---------------------------------------------------------------- illustrations
# Every illustration draws inside (x, y, w, h) with coordinates relative
# to h, so the same drawing works at any panel height.

def draw_refinery(cv, x, y, w, h):
    """Oil refinery towers with flames, a tanker at sea below."""
    cv.fill_rect(x, y, w, h, SKY2)
    cv.disc(x + w - 52, y + 34, 22, YELLOW)          # sun
    sea = y + h - 46
    cv.fill_rect(x, sea, w, 46, SEA)                 # sea
    cv.fill_rect(x, sea, w, 3, WHITE)                # wave line
    # tanker ship
    cv.fill_rect(x + 26, sea + 12, 150, 16, RED2)
    cv.fill_rect(x + 140, sea - 2, 26, 14, WHITE)
    cv.fill_rect(x + 146, sea - 12, 6, 10, GREY2)
    # refinery towers
    for i, tx in enumerate((x + 210, x + 268, x + 326)):
        tw = 34
        th = 96 - i * 12
        cv.fill_rect(tx, sea - th, tw, th, GREY2)
        cv.fill_rect(tx + 4, sea - th - 10, tw - 8, 10, GREY)
        cv.fill_rect(tx + 8, sea - th + 14, tw - 16, 8, GOLD)
        cv.fill_rect(tx + 8, sea - th + 34, tw - 16, 8, GOLD)
    # storage tank
    cv.disc(x + 396, sea - 18, 18, WHITE)
    cv.fill_rect(x + 378, sea - 18, 36, 18, WHITE)
    cv.fill_rect(x + 378, sea - 18, 36, 4, RED)
    # flames on two towers
    cv.flame(x + 227, sea - 96 - 8, 26, 34, ORANGE, YELLOW)
    cv.flame(x + 343, sea - 72 - 8, 22, 28, ORANGE, YELLOW)
    # smoke
    cv.disc(x + 250, y + 52, 12, GREY)
    cv.disc(x + 268, y + 38, 15, GREY)
    cv.disc(x + 290, y + 26, 12, GREY)
    # mine markers in the sea
    cv.disc(x + 90, sea + 22, 5, DARK)
    cv.disc(x + 120, sea + 28, 5, DARK)


def draw_missile(cv, x, y, w, h):
    """A tactical missile launching at night."""
    cv.fill_rect(x, y, w, h, NAVY)
    for i in range(12):
        sx = x + 14 + (i * 37) % (w - 28)
        sy = y + 10 + (i * 29) % (h // 3)
        cv.disc(sx, sy, 2, WHITE)
    cv.disc(x + w - 30, y + 22, 13, YELLOW)          # moon
    mx = x + w // 2
    ground = y + h - 8
    cv.fill_rect(x, ground, w, 8, GREEN)
    # launcher
    cv.fill_rect(mx - 44, ground - 12, 88, 12, GREY2)
    cv.fill_rect(mx - 28, ground - 24, 56, 12, GREY)
    # missile body: nose, body, band, fins, flame
    body_top = y + 8
    body_h = int(h * 0.35)
    cv.fill_rect(mx - 11, body_top + 10, 22, body_h, WHITE)
    cv.triangle((mx - 11, body_top + 10), (mx + 11, body_top + 10),
                (mx, body_top), RED)
    cv.fill_rect(mx - 11, body_top + 10 + body_h - 14, 22, 7, RED)
    fin_y = body_top + 10 + body_h
    cv.triangle((mx - 11, fin_y), (mx - 26, fin_y + 14),
                (mx - 11, fin_y + 14), RED)
    cv.triangle((mx + 11, fin_y), (mx + 26, fin_y + 14),
                (mx + 11, fin_y + 14), RED)
    cv.flame(mx, ground, 26, int(h * 0.30), ORANGE, YELLOW)


def draw_cairo_fire(cv, x, y, w, h):
    """Overturned fuel tanker in flames on a highway, cars behind."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + w - 44, y + 24, 15, YELLOW)
    road = y + h - int(h * 0.30)
    cv.fill_rect(x, road, w, h - (road - y), GREY2)   # road
    cv.fill_rect(x, road, w, 3, WHITE)
    for lx in range(x + 10, x + w - 10, 46):
        cv.fill_rect(lx, road + int(h * 0.16), 22, 3, YELLOW)
    # cars in the background, small
    for i, cx in enumerate((x + 300, x + 352, x + 404)):
        cv.fill_rect(cx, road - 18, 40, 18, (150 + i * 20, 60, 50))
        cv.fill_rect(cx + 6, road - 28, 26, 10, SKY2)
    # overturned tanker: tank + tipped cab
    tank_h = int(h * 0.34)
    cv.fill_rect(x + 30, road - tank_h, 150, tank_h, WHITE)
    cv.fill_rect(x + 30, road - tank_h, 150, 7, RED)
    cv.fill_rect(x + 186, road - tank_h + 10, 44, tank_h - 10, ORANGE)
    cv.disc(x + 60, road - 4, 9, DARK)
    cv.disc(x + 150, road - 4, 9, DARK)
    # big flames above the tank
    cv.flame(x + 90, road - tank_h, 52, int(h * 0.34), ORANGE, YELLOW)
    cv.flame(x + 150, road - tank_h, 40, int(h * 0.26), ORANGE, YELLOW)
    cv.flame(x + 208, road - tank_h + 10, 30, int(h * 0.20), ORANGE, YELLOW)
    # smoke
    cv.disc(x + 100, y + 14, 11, GREY)
    cv.disc(x + 124, y + 6, 13, GREY)


def draw_mine(cv, x, y, w, h):
    """A mountain with a mine tunnel, helmets and rescue lamps."""
    cv.fill_rect(x, y, w, h, SKY2)
    cv.disc(x + 40, y + 16, 12, YELLOW)
    # mountain
    cv.triangle((x + 10, y + h - 8), (x + w // 2, y + 4),
                (x + w - 10, y + h - 8), BROWN)
    cv.triangle((x + w // 2 - 26, y + 22), (x + w // 2, y + 4),
                (x + w // 2 + 26, y + 22), WHITE)
    # tunnel mouth
    tun_h = int(h * 0.55)
    cv.fill_rect(x + w // 2 - 18, y + h - tun_h, 36, tun_h, DARK)
    cv.disc(x + w // 2, y + h - tun_h, 18, DARK)
    # ground
    cv.fill_rect(x, y + h - 8, w, 8, SAND)
    # rescue helmets
    for hx in (x + 40, x + 76, x + w - 76, x + w - 40):
        cv.disc(hx, y + h - 18, 9, YELLOW)
        cv.fill_rect(hx - 11, y + h - 18, 22, 4, YELLOW)
    # lamp beams from the tunnel
    cv.line(x + w // 2 - 16, y + h - tun_h + 12, x + w // 2 - 80,
            y + h - 10, YELLOW, 2)
    cv.line(x + w // 2 + 16, y + h - tun_h + 12, x + w // 2 + 80,
            y + h - 10, YELLOW, 2)


def draw_space(cv, x, y, w, h):
    """A rocket climbing past a grid of satellites above Earth."""
    cv.fill_rect(x, y, w, h, NAVY)
    for i in range(12):
        sx = x + 12 + (i * 41) % (w - 24)
        sy = y + 8 + (i * 23) % (h // 2)
        cv.disc(sx, sy, 2, WHITE)
    # satellite grid (data centres in orbit)
    for gx in range(4):
        for gy in range(2):
            sx = x + 30 + gx * 32
            sy = y + 12 + gy * 24
            cv.fill_rect(sx, sy, 15, 9, GOLD)
            cv.fill_rect(sx - 7, sy + 2, 7, 5, SKY)
            cv.fill_rect(sx + 15, sy + 2, 7, 5, SKY)
    # rocket on the right
    rx = x + w - 84
    body_h = int(h * 0.55)
    cv.fill_rect(rx - 9, y + 8, 18, body_h, WHITE)
    cv.triangle((rx - 9, y + 8), (rx + 9, y + 8), (rx, y - 2), RED)
    cv.fill_rect(rx - 9, y + 8 + body_h - 6, 18, 6, RED)
    fin_y = y + 8 + body_h
    cv.triangle((rx - 9, fin_y), (rx - 21, fin_y + 11),
                (rx - 9, fin_y + 11), RED)
    cv.triangle((rx + 9, fin_y), (rx + 21, fin_y + 11),
                (rx + 9, fin_y + 11), RED)
    cv.flame(rx, fin_y + 11, 20, int(h * 0.28), ORANGE, YELLOW)
    # Earth arc at the bottom
    cv.disc(x + w // 2 - 60, y + h + 150, 160, SEA)
    cv.disc(x + w // 2 - 100, y + h + 20, 30, GREEN)


# ---------------------------------------------------------------- layout

def panel(cv, x, y, w, h, kicker, headline, body, illu, illu_h,
          head_scale=3):
    cv.fill_rect(x, y, w, h, PAPER)
    cv.rect(x, y, w, h, INK, 2)
    draw_text(cv, x + 14, y + 12, kicker, 2, RED)
    hy = y + 38
    for ln in wrap_text(headline.upper(), max(1, (w - 28) // (6 * head_scale))):
        draw_text(cv, x + 14, hy, ln, head_scale, INK)
        hy += 7 * head_scale + 5
    iy = hy + 6
    cv.clip_to(x + 14, iy, w - 28, illu_h)
    illu(cv, x + 14, iy, w - 28, illu_h)
    cv.unclip()
    by = iy + illu_h + 10
    draw_para(cv, x + 14, by, body, 2, GREY2, max(1, (w - 28) // 12), 18)


def build():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    cv.fill_rect(16, 16, 992, 112, NAVY)
    cv.fill_rect(16, 124, 992, 6, RED)
    draw_centered(cv, 512, 30, "THE WORLD TODAY", 5, WHITE)
    draw_centered(cv, 512, 82, "THURSDAY 26 NOVEMBER 2026", 3, GOLD)
    draw_centered(cv, 512, 108, "ONE DAY  •  ONE PAGE  •  FIVE STORIES",
                  2, WHITE)
    # ---- lead story: Houthis / Hormuz
    lx, ly, lw, lh = 16, 140, 992, 300
    cv.fill_rect(lx, ly, lw, lh, PAPER)
    cv.rect(lx, ly, lw, lh, INK, 2)
    draw_text(cv, lx + 16, ly + 12, "LEAD  —  MIDDLE EAST", 2, RED)
    cv.clip_to(lx + 16, ly + 40, 470, 244)
    draw_refinery(cv, lx + 16, ly + 40, 470, 244)
    cv.unclip()
    tx = lx + 502
    hy = ly + 40
    for ln in wrap_text("HOUTHIS HIT SAUDI REFINERY; MINES THREATEN HORMUZ SHIPPING",
                        26):
        draw_text(cv, tx, hy, ln, 3, INK)
        hy += 26
    draw_para(cv, tx, hy + 8,
              "Yemen's Houthis say they struck Saudi Arabia's largest oil "
              "refinery, and Iran says several tankers hit mines in the "
              "Strait of Hormuz. Oil prices rose on fears of disruption to "
              "supplies through the world's busiest oil chokepoint.",
              2, GREY2, 39, 18)
    # ---- row 2: North Korea | Cairo
    panel(cv, 16, 456, 488, 248, "ASIA  —  SECURITY",
          "KIM ORDERS MORE TACTICAL NUCLEAR WEAPONS",
          "Kim Jong Un says North Korea should deploy tactical nuclear "
          "weapons more widely, state media reports.",
          draw_missile, 70)
    panel(cv, 520, 456, 488, 248, "EGYPT  —  DISASTER",
          "31 KILLED AS FUEL TANKER FIRE ENGULFS CAIRO ROAD",
          "A fuel tanker overturned on Cairo's Ring Road, killing at least "
          "31 and injuring 21. Dozens of vehicles burned.",
          draw_cairo_fire, 70)
    # ---- row 3: Indonesia mine | SpaceX
    panel(cv, 16, 720, 488, 196, "INDONESIA  —  RESCUE",
          "13 DEAD, 13 TRAPPED IN GOLD MINE",
          "Rescuers hunt for 13 trapped in an illegal gold mine; 13 dead.",
          draw_mine, 48)
    panel(cv, 520, 720, 488, 196, "SPACE  —  TECHNOLOGY",
          "A MILLION DATA CENTRES IN ORBIT FOR SPACEX",
          "US regulator clears SpaceX to deploy a million data centres "
          "in orbit.",
          draw_space, 48)
    # ---- ticker
    cv.fill_rect(16, 928, 992, 52, RED)
    draw_para(cv, 30, 934,
              "ALSO TODAY: S. KOREA LIFTS RATES TO 3.25%  •  N. KOREA "
              "EXPELS SWISS DIPLOMAT  •  US TARIFFS UP TO 25% ON INDIA  •  "
              "MISS UNIVERSE: PUERTO RICO",
              2, WHITE, 77, 18)
    # ---- footer
    draw_centered(cv, 512, 992,
                  "SOURCES: REUTERS  •  AP  •  KCNA  —  ALL STORIES FIRST "
                  "REPORTED ON 26 NOVEMBER 2026",
                  2, GREY)
    return cv


# ---------------------------------------------------------------- PNG

def png_chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    row_len = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * row_len:(y + 1) * row_len]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n"
            + png_chunk(b"IHDR", ihdr)
            + png_chunk(b"IDAT", idat)
            + png_chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
