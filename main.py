#!/usr/bin/env python3
"""The Friday Globe -- one-page newspaper front page summing up the
world news of Friday, 4 December 2026.

Draws a 1024x1024 PNG with a hand-built 5x7 bitmap font and a tiny
stdlib-only PNG encoder (zlib + struct). No network, no randomness:
two runs produce byte-identical output.

Stories (researched 4 Dec 2026, all first reported that day):
  lead   Strait of Hormuz -- Iran says more tankers hit sea mines;
         US blockade has turned back 163 commercial vessels.
  kyiv   Kyiv observes a day of mourning after the Obolon mall strike.
  kim    Kim Jong Un ends his state visit to China; Trump-Xi G20
         meeting set for 14-15 December.
  india  Indian Parliament passes the women's reservation bills.
  chips  Nvidia chief Jensen Huang testifies to the US Senate on
         China chip export curbs.
  briefs UAE quits the Sudan Quad; UN $2.8bn Horn of Africa appeal;
         5.5 quake in Corum, Turkey; Brazil's economy shrinks;
         Canada cyberattack; Gukesh draws Game 7; Newcastle 2-1 Man Utd.
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (20, 20, 20)
RED = (163, 22, 33)
GRAY = (90, 84, 72)
SEA = (188, 214, 234)
LAND = (216, 196, 154)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, '#' = ink. Uppercase, digits and punctuation only.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", "..#..", ".#..."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", ".#..#", "#...#"),
    "&": (".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}

CHAR_W = 6  # glyph advance in font units (5 px + 1 px gap)


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap(text, max_chars):
    words = text.split(" ")
    lines, cur = [], ""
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


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            span = (x1 - x0) * 3
            self.px[base:base + span] = bytes((r, g, b)) * (x1 - x0)

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def rect(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def draw_text(self, x, y, text, scale, color):
        for ch in text:
            glyph = FONT.get(ch, FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "#":
                        self.fill_rect(x + col * scale, y + row * scale,
                                       scale, scale, color)
            x += CHAR_W * scale
        return x

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - text_width(text, scale) // 2
        self.draw_text(x, y, text, scale, color)

    def para(self, x, y, width, text, scale, color, leading=4):
        max_chars = width // (CHAR_W * scale)
        for line in wrap(text, max_chars):
            self.draw_text(x, y, line, scale, color)
            y += 7 * scale + leading
        return y


# ---------------------------------------------------------------- content
LEAD_BODY = (
    "IRAN SAID MORE TANKERS HIT SEA MINES IN THE STRAIT OF HORMUZ ON FRIDAY "
    "AS THE US NAVY BLOCKADE OF IRANIAN PORTS ENTERED A NEW PHASE. US CENTRAL "
    "COMMAND SAID IT HAD TURNED BACK 163 COMMERCIAL VESSELS. TEHRAN THREATENED "
    "TO HIT ENERGY SITES ACROSS THE REGION IF ITS OWN FACILITIES ARE STRUCK."
)

KYIV_BODY = (
    "KYIV OBSERVED A DAY OF MOURNING ON FRIDAY AFTER THREE DAYS OF RUSSIAN "
    "DAYTIME STRIKES KILLED AT LEAST 33 CIVILIANS, FOUR OF THEM AT THE OASIS "
    "MALL IN OBOLON. PRESIDENT ZELENSKYY PRESSED ALLIES FOR MORE AIR DEFENCES "
    "AS WINTER SETS IN."
)

KIM_BODY = (
    "KIM JONG UN WRAPPED UP HIS STATE VISIT TO CHINA AFTER TALKS WITH "
    "PRESIDENT XI JINPING. PRESIDENTS TRUMP AND XI ARE NOW SET TO MEET AT "
    "THE G20 ON 14-15 DECEMBER, BEFORE A US-CHINA TRADE TRUCE EXPIRES IN "
    "JANUARY."
)

INDIA_BODY = (
    "BOTH HOUSES OF PARLIAMENT PASSED THE CONSTITUTION (132ND AMENDMENT) "
    "BILL, THE DELIMITATION BILL AND A COMPANION MEASURE, CLEARING THE WAY "
    "FOR RESERVED SEATS FOR WOMEN IN LEGISLATURES."
)

CHIPS_BODY = (
    "NVIDIA CHIEF JENSEN HUANG TESTIFIED BEFORE THE US SENATE BANKING "
    "COMMITTEE ON COMPLIANCE WITH CHINA CHIP EXPORT CURBS, AS WASHINGTON "
    "WEIGHS TIGHTER CONTROLS."
)

BRIEFS = [
    "UAE QUITS THE SUDAN QUAD AS UN SEEKS $2.8BN TO FIGHT HUNGER IN AFRICA",
    "MAGNITUDE 5.5 QUAKE SHAKES CORUM, TURKEY; BRAZIL ECONOMY SHRINKS",
    "CANADA CONTAINS CYBERATTACK ON 125,000 FILES; GUKESH DRAWS GAME 7",
    "FOOTBALL: NEWCASTLE 2-1 MAN UTD; BARCELONA 2-1 ATLETICO MADRID",
]

STATS = [
    ("163", "SHIPS TURNED BACK AT HORMUZ"),
    ("4", "KILLED AT KYIV'S OASIS MALL"),
    ("$2.8BN", "UN APPEAL FOR HORN OF AFRICA"),
    ("5.5", "QUAKE MAGNITUDE IN CORUM"),
]


def draw_strait(c, x, y, w, h):
    """Simple diagram of the Strait of Hormuz: two land masses, a sea
    channel between them, a dashed blockade line and one tanker."""
    c.fill_rect(x, y, w, h, SEA)
    c.fill_rect(x, y, int(w * 0.58), 20, LAND)            # Iran (top)
    c.fill_rect(x + int(w * 0.42), y + h - 20, int(w * 0.58), 20, LAND)
    c.draw_text(x + 14, y + 3, "IRAN", 2, INK)
    c.draw_text(x + w - 14 - text_width("OMAN", 2), y + h - 17, "OMAN", 2, INK)
    mid = y + h // 2
    for sx in range(x + 8, x + w - 8, 24):                # dashed blockade
        c.fill_rect(sx, mid - 1, 14, 3, RED)
    tx = x + w // 2 - 34                                    # tanker
    c.fill_rect(tx, mid - 16, 68, 12, INK)
    c.fill_rect(tx + 48, mid - 22, 12, 6, INK)
    c.draw_text(x + 14, mid + 8, "STRAIT OF HORMUZ", 2, INK)


def story(c, x, y, w, kicker, headlines, body):
    c.draw_text(x, y, kicker, 2, RED)
    y += 14 + 4
    for line in headlines:
        c.draw_text(x, y, line, 3, INK)
        y += 21 + 2
    y = c.para(x, y, w, body, 2, INK)
    return y


def build_image():
    c = Canvas(W, H, PAPER)
    mx, mw = 28, W - 56
    y = 14
    c.hline(mx, y, mw, INK, 3)
    y += 6
    c.hline(mx, y, mw, INK, 1)
    y += 12
    c.draw_text_centered(W // 2, y, "THE FRIDAY GLOBE", 6, INK)
    y += 42 + 8
    c.draw_text_centered(W // 2, y, "FRIDAY, 4 DECEMBER 2026", 4, RED)
    y += 28 + 6
    c.hline(mx, y, mw, INK, 2)
    y += 8
    c.draw_text_centered(W // 2, y, "WORLD NEWS IN BRIEF  \u2022  LONDON - NEW YORK - SINGAPORE",
                         2, GRAY)
    y += 14 + 6
    c.hline(mx, y, mw, INK, 1)
    y += 10

    # ---- lead story: Hormuz
    c.draw_text(mx, y, "HORMUZ  \u2022  LEAD STORY", 2, RED)
    y += 14 + 4
    c.draw_text(mx, y, "MINES IN THE STRAIT", 4, INK)
    y += 28 + 2
    c.draw_text(mx, y, "US BLOCKADE TURNS BACK 163 SHIPS", 4, INK)
    y += 28 + 6
    y = c.para(mx, y, mw, LEAD_BODY, 2, INK)
    y += 4
    draw_strait(c, mx, y, mw, 56)
    y += 56 + 6
    c.draw_text_centered(W // 2, y, "THE STRAIT OF HORMUZ - THE WORLD'S OIL CHOKEPOINT",
                         2, GRAY)
    y += 14 + 8
    c.hline(mx, y, mw, INK, 1)
    y += 10

    # ---- row 1: Kyiv | Kim
    col_w = (mw - 32) // 2
    left = story(c, mx, y, col_w, "UKRAINE  \u2022  KYIV",
                 ["KYIV MOURNS ITS DEAD"], KYIV_BODY)
    right = story(c, mx + col_w + 32, y, col_w, "ASIA  \u2022  BEIJING",
                  ["KIM ENDS CHINA VISIT"], KIM_BODY)
    y = max(left, right) + 4
    c.hline(mx, y, mw, INK, 1)
    y += 10

    # ---- row 2: India | Nvidia
    left = story(c, mx, y, col_w, "INDIA  \u2022  NEW DELHI",
                 ["INDIA PASSES WOMEN'S", "RESERVATION BILLS"], INDIA_BODY)
    right = story(c, mx + col_w + 32, y, col_w, "TECH  \u2022  WASHINGTON",
                  ["NVIDIA CHIEF GRILLED", "ON CHINA CHIP CURBS"], CHIPS_BODY)
    y = max(left, right) + 4
    c.hline(mx, y, mw, INK, 1)
    y += 10

    # ---- the day in numbers
    c.draw_text(mx, y, "THE DAY IN NUMBERS", 2, RED)
    y += 14 + 6
    box_w = (mw - 3 * 12) // 4
    for i, (num, label) in enumerate(STATS):
        bx = mx + i * (box_w + 12)
        c.rect(bx, y, box_w, 74, INK, 1)
        c.draw_text_centered(bx + box_w // 2, y + 10, num, 4, RED)
        ly = y + 10 + 28 + 4
        for line in wrap(label, box_w // 12 - 1):
            c.draw_text_centered(bx + box_w // 2, ly, line, 2, INK)
            ly += 18
    y += 74 + 10

    # ---- also today
    c.draw_text(mx, y, "ALSO TODAY", 2, RED)
    y += 14 + 4
    for item in BRIEFS:
        c.draw_text(mx, y, "\u2022  " + item, 2, INK)
        y += 14 + 4
    y += 2
    c.hline(mx, y, mw, INK, 1)
    y += 8
    c.draw_text_centered(W // 2, y, "THE FRIDAY GLOBE  \u2022  FRIDAY, 4 DECEMBER 2026  \u2022  PAGE 1",
                         2, GRAY)
    y += 14
    return c.px, y


def png_bytes(rgb):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(rgb[yy * W * 3:(yy + 1) * W * 3])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    rgb, bottom = build_image()
    data = png_bytes(rgb)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("content bottom y:", bottom, "of", H)
    print("wrote", path, len(data), "bytes",
          "sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    sys.exit(main())
