#!/usr/bin/env python3
"""Draw a one-page newspaper front page summarising one day's world news.

Reads news.json next to this file and writes a deterministic 1024x1024
PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Python 3.13, standard library only. No network, no clock, no system fonts:
all text uses an embedded 5x7 bitmap font, so repeated runs are
byte-identical.
"""

import json
import math
import os
import struct
import sys
import zlib
from pathlib import Path

# ---------------------------------------------------------------- font ----

# 5x7 bitmap glyphs: each glyph is 7 rows of 5 bits, written as strings.
# Uppercase only; input is uppercased before drawing. Any character not
# listed here renders as a blank 5-wide space, never as a smear.
FONT = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ";": ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "\u2014": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "\u2022": ["00000", "00000", "01100", "01100", "01100", "00000", "00000"],
    "\u00b0": ["01100", "10010", "10010", "01100", "00000", "00000", "00000"],
}

BLANK = ["00000"] * 7
CHAR_ADVANCE = 6  # 5 px glyph + 1 px gap, times the scale


def text_width(text, scale):
    """Pixel width of text at the given bitmap scale."""
    if not text:
        return 0
    return len(text) * CHAR_ADVANCE * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines, all uppercased."""
    words = text.upper().split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# -------------------------------------------------------------- canvas ----

PAPER = (246, 241, 229)
INK = (26, 26, 26)
NAVY = (20, 38, 78)
RED = (179, 39, 30)
TEAL = (14, 107, 98)
GOLD = (176, 125, 16)
SLATE = (90, 98, 112)
WHITE = (255, 255, 255)
BORDER = (196, 188, 172)

PAGE_W, PAGE_H = 1024, 1024


class Canvas:
    def __init__(self):
        self.pixels = bytearray(PAPER * (PAGE_W * PAGE_H))

    def put(self, x, y, color):
        if 0 <= x < PAGE_W and 0 <= y < PAGE_H:
            off = (y * PAGE_W + x) * 3
            self.pixels[off:off + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def circle(self, cx, cy, r, color, thick=2):
        for deg in range(0, 360):
            rad = math.radians(deg)
            px = int(round(cx + r * math.cos(rad)))
            py = int(round(cy + r * math.sin(rad)))
            self.rect(px, py, thick, thick, color)

    def draw_text(self, x, y, text, scale, color):
        """Draw uppercased text; top-left origin, y is the top row."""
        cursor = x
        for ch in text.upper():
            rows = FONT.get(ch, BLANK)
            for row_i, row in enumerate(rows):
                for col_i, bit in enumerate(row):
                    if bit == "1":
                        self.rect(
                            cursor + col_i * scale,
                            y + row_i * scale,
                            scale, scale, color,
                        )
            cursor += CHAR_ADVANCE * scale
        return cursor

    def draw_text_centred(self, cx, y, text, scale, color):
        x = cx - text_width(text.upper(), scale) // 2
        self.draw_text(x, y, text, scale, color)

    def wave(self, x0, x1, y, amp, period, color, thick=3):
        """A horizontal sine wave between x0 and x1, centred on y."""
        for xx in range(x0, x1):
            yy = y + int(round(amp * math.sin(2 * math.pi * (xx - x0) / period)))
            self.rect(xx, yy, 1, thick, color)


# -------------------------------------------------------------- png -------

def png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    chunk += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return chunk


def encode_png(canvas):
    raw = bytearray()
    for y in range(PAGE_H):
        raw.append(0)  # filter: none
        start = y * PAGE_W * 3
        raw += canvas.pixels[start:start + PAGE_W * 3]
    ihdr = struct.pack(">IIBBBBB", PAGE_W, PAGE_H, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + png_chunk(b"IEND", b"")
    )


# ------------------------------------------------------------ layout ------

COLORS = {"navy": NAVY, "red": RED, "teal": TEAL, "gold": GOLD}


def check_fit(news):
    """Warn on stderr when any text wraps past its allotted slot."""
    warnings = []
    lead = news["lead"]
    head = wrap_text(lead["headline"], 4, 912)
    if len(head) > 2:
        warnings.append("fit: lead headline wraps to %d lines" % len(head))
    summ = wrap_text(lead["summary"], 3, 912)
    if len(summ) > 3:
        warnings.append("fit: lead summary wraps to %d lines" % len(summ))
    for story in news["stories"]:
        h = wrap_text(story["headline"], 3, 440)
        if len(h) > 3:
            warnings.append("fit: %s headline wraps to %d lines"
                            % (story["kicker"], len(h)))
        s = wrap_text(story["summary"], 3, 440)
        if len(s) > 2:
            warnings.append("fit: %s summary wraps to %d lines"
                            % (story["kicker"], len(s)))
    also = wrap_text(news["also"], 3, 928)
    if len(also) > 3:
        warnings.append("fit: also strip wraps to %d lines" % len(also))
    for w in warnings:
        print(w, file=sys.stderr)
    return warnings


def draw_globe(canvas, cx, cy, r, color):
    canvas.circle(cx, cy, r, color, thick=2)
    canvas.hline(cx - r, cy, 2 * r, color, thick=2)
    canvas.vline(cx, cy - r, 2 * r, color, thick=2)


def render(news):
    c = Canvas()

    # Masthead band.
    c.rect(0, 0, PAGE_W, 132, NAVY)
    c.draw_text_centred(512, 24, news["masthead"], 5, WHITE)
    c.hline(392, 70, 240, GOLD, thick=3)
    c.draw_text_centred(512, 84, news["date"], 4, GOLD)
    draw_globe(c, 52, 66, 30, WHITE)
    draw_globe(c, 972, 66, 30, WHITE)
    c.rect(0, 132, PAGE_W, 8, RED)

    # Lead story card.
    lx, ly, lw, lh = 28, 156, 968, 268
    c.rect(lx, ly, lw, lh, WHITE)
    c.rect(lx, ly, lw, 2, BORDER)
    c.rect(lx, ly + lh - 2, lw, 2, BORDER)
    c.rect(lx, ly, 2, lh, BORDER)
    c.rect(lx + lw - 2, ly, 2, lh, BORDER)
    c.rect(lx, ly, 10, lh, RED)
    lead = news["lead"]
    c.draw_text(lx + 28, ly + 16, lead["kicker"], 3, RED)
    for i, line in enumerate(wrap_text(lead["headline"], 4, 912)):
        c.draw_text(lx + 28, ly + 48 + i * 34, line, 4, INK)
    for i, line in enumerate(wrap_text(lead["summary"], 3, 912)):
        c.draw_text(lx + 28, ly + 124 + i * 28, line, 3, SLATE)
    for k in range(3):
        c.wave(lx + 28, lx + lw - 28, ly + lh - 34 + k * 8, 3, 64, TEAL)

    # Four story cards, 2x2 grid.
    for idx, story in enumerate(news["stories"]):
        col = idx % 2
        row = idx // 2
        x = 28 + col * 496
        y = 440 + row * 208
        color = COLORS[story["color"]]
        c.rect(x, y, 480, 192, WHITE)
        c.rect(x, y, 480, 6, color)
        c.rect(x, y, 480, 2, BORDER)
        c.rect(x, y + 190, 480, 2, BORDER)
        c.rect(x, y, 2, 192, BORDER)
        c.rect(x + 478, y, 2, 192, BORDER)
        c.draw_text(x + 20, y + 18, story["kicker"], 3, color)
        for i, line in enumerate(wrap_text(story["headline"], 3, 440)):
            c.draw_text(x + 20, y + 50 + i * 28, line, 3, INK)
        for i, line in enumerate(wrap_text(story["summary"], 3, 440)):
            c.draw_text(x + 20, y + 140 + i * 28, line, 3, SLATE)

    # Also strip.
    ax, ay, aw, ah = 28, 852, 968, 100
    c.rect(ax, ay, aw, ah, TEAL)
    for i, line in enumerate(wrap_text(news["also"], 3, 928)):
        c.draw_text(ax + 20, ay + 14 + i * 28, line, 3, WHITE)

    # Footer.
    c.draw_text_centred(512, 976, news["footer"], 2, SLATE)
    return c


def main():
    here = Path(__file__).resolve().parent
    with open(here / "news.json", encoding="utf-8") as fh:
        news = json.load(fh)
    warnings = check_fit(news)
    canvas = render(news)
    data = encode_png(canvas)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    out_path.write_bytes(data)
    print("wrote %s (%d bytes)" % (out_path, len(data)))
    if warnings:
        print("%d fit warning(s)" % len(warnings), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
