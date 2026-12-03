#!/usr/bin/env python3
"""THE WORLD - Thursday 3 December 2026.

A newspaper front page summing up 3 December 2026 in six stories.
Draws the whole image itself: pure-stdlib PNG writer (zlib + struct),
vector shapes and an embedded 5x7 bitmap font. Deterministic, no assets,
no network. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (176, 42, 30)
BLUE = (31, 78, 121)
TEAL = (23, 110, 110)
GREY = (110, 108, 100)
PANEL = (238, 233, 218)
LEAD_BG = (232, 237, 242)

# 5x7 bitmap font. '#' = ink, '.' = empty. Uppercase + digits + punctuation.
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
    "J": ("..###", "....#", "....#", "....#", "....#", "#...#", ".###."),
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
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - r <= d <= r * r + r:
                        self.set(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                d0 = (xx - x1) * (y0 - y1) - (yy - y1) * (x0 - x1)
                d1 = (xx - x2) * (y1 - y2) - (yy - y2) * (x1 - x2)
                d2 = (xx - x0) * (y2 - y0) - (yy - y0) * (x2 - x0)
                if (d0 >= 0 and d1 >= 0 and d2 >= 0) or (d0 <= 0 and d1 <= 0 and d2 <= 0):
                    self.set(xx, yy, c)


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, color):
    cx = x
    for ch in text:
        g = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if g[row][col] == "#":
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(text, max_w, scale):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_width(t, scale) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, text, scale, color, max_w, lh=None):
    lh = lh or 9 * scale
    for i, ln in enumerate(wrap(text, max_w, scale)):
        draw_text(cv, x, y + i * lh, ln, scale, color)
    return y + len(wrap(text, max_w, scale)) * lh


def png_bytes(cv):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------- pictograms (simple drawn shapes) ----------

def pic_train(cv, x, y, s, c):
    # armoured train: body, roof, windows, wheels, rails
    cv.rect(x, y + 14 * s, 44 * s, 16 * s, c)
    cv.rect(x + 4 * s, y + 8 * s, 36 * s, 8 * s, c)
    cv.rect(x + 2 * s, y + 30 * s, 40 * s, 2 * s, c)
    for wx in (6, 16, 26, 34):
        cv.rect(x + wx * s, y + 17 * s, 6 * s, 7 * s, PAPER)
    cv.circle(x + 10 * s, y + 34 * s, 3 * s, c)
    cv.circle(x + 34 * s, y + 34 * s, 3 * s, c)
    cv.hline(x, y + 38 * s, 44 * s, c, 2 * s)


def pic_embassy(cv, x, y, s, c):
    # building with flag, hit by a blast star
    cv.rect(x + 6 * s, y + 16 * s, 32 * s, 20 * s, c)
    cv.triangle([(x + 4 * s, y + 16 * s), (x + 40 * s, y + 16 * s),
                 (x + 22 * s, y + 6 * s)], c)
    cv.vline(x + 22 * s, y, 6 * s, c, 2 * s)
    cv.rect(x + 22 * s, y, 10 * s, 4 * s, RED)
    for wx in (10, 19, 28):
        cv.rect(x + wx * s, y + 21 * s, 5 * s, 7 * s, PAPER)
    cv.rect(x + 19 * s, y + 30 * s, 6 * s, 6 * s, PAPER)
    cx, cy = x + 40 * s, y + 4 * s
    for a, b in [(-1, -1), (1, -1), (-1, 1), (1, 1), (-1, 0), (1, 0),
                 (0, -1), (0, 1)]:
        cv.line(cx, cy, cx + a * 7 * s, cy + b * 7 * s, RED, 2 * s)
    cv.circle(cx, cy, 2 * s, RED)


def pic_capitol(cv, x, y, s, c):
    # domed capitol: base, columns, dome
    cv.rect(x, y + 30 * s, 44 * s, 6 * s, c)
    cv.rect(x + 2 * s, y + 26 * s, 40 * s, 4 * s, c)
    for cx in (6, 14, 22, 30, 38):
        cv.rect(x + cx * s, y + 14 * s, 3 * s, 12 * s, c)
    cv.rect(x + 8 * s, y + 10 * s, 28 * s, 4 * s, c)
    cv.circle(x + 22 * s, y + 10 * s, 8 * s, c)
    cv.rect(x + 14 * s, y + 2 * s, 16 * s, 8 * s, c)
    cv.vline(x + 22 * s, y - 4 * s, 6 * s, c, 2 * s)


def pic_thermo(cv, x, y, s, c):
    # thermometer past 2C: stem, bulb, red mercury high
    cv.rect(x + 18 * s, y, 8 * s, 30 * s, c)
    cv.circle(x + 22 * s, y + 32 * s, 8 * s, c)
    cv.rect(x + 20 * s, y + 4 * s, 4 * s, 26 * s, RED)
    cv.circle(x + 22 * s, y + 32 * s, 5 * s, RED)
    for ty in (6, 14, 22):
        cv.hline(x + 28 * s, y + ty * s, 6 * s, c, 2 * s)


def pic_ballot(cv, x, y, s, c):
    # ballot box with a big X vote, over an island outline
    cv.rect(x + 8 * s, y + 14 * s, 28 * s, 20 * s, c)
    cv.rect(x + 4 * s, y + 10 * s, 36 * s, 4 * s, c)
    cv.rect(x + 19 * s, y + 11 * s, 6 * s, 2 * s, PAPER)
    cv.line(x + 13 * s, y + 18 * s, x + 31 * s, y + 30 * s, RED, 3 * s)
    cv.line(x + 31 * s, y + 18 * s, x + 13 * s, y + 30 * s, RED, 3 * s)
    cv.line(x + 2 * s, y + 38 * s, x + 14 * s, y + 36 * s, c, 2 * s)
    cv.line(x + 14 * s, y + 36 * s, x + 30 * s, y + 40 * s, c, 2 * s)
    cv.line(x + 30 * s, y + 40 * s, x + 42 * s, y + 37 * s, c, 2 * s)


def pic_cricket(cv, x, y, s, c):
    # cricket bat and ball
    cv.line(x + 12 * s, y + 36 * s, x + 24 * s, y + 10 * s, c, 5 * s)
    cv.line(x + 24 * s, y + 10 * s, x + 28 * s, y + 4 * s, c, 3 * s)
    cv.circle(x + 36 * s, y + 8 * s, 4 * s, RED)
    cv.hline(x + 2 * s, y + 38 * s, 40 * s, c, 2 * s)


def pic_chess(cv, x, y, s, c):
    # 4x4 board with a pawn on it
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                cv.rect(x + col * 9 * s, y + r * 9 * s, 9 * s, 9 * s, c)
    cv.circle(x + 18 * s, y + 4 * s, 4 * s, RED)
    cv.rect(x + 15 * s, y + 8 * s, 6 * s, 8 * s, RED)
    cv.rect(x + 12 * s, y + 16 * s, 12 * s, 4 * s, RED)


# ---------- layout ----------

def panel(cv, x, y, w, h, headline, summary, tag, pic, bg=PANEL):
    cv.rect(x, y, w, h, bg)
    cv.rect(x, y, w, 3, INK)
    cv.rect(x, y, 3, h, INK)
    cv.rect(x + w - 3, y, 3, h, INK)
    cv.rect(x, y + h - 3, w, 3, INK)
    px, py = x + 14, y + 16
    pic(cv, px, py, 2, INK)
    tx = x + 118
    tw = w - 118 - 14
    draw_wrapped(cv, tx, y + 14, headline, 3, INK, tw, lh=26)
    n = len(wrap(headline, tw, 3))
    draw_wrapped(cv, tx, y + 14 + n * 26 + 6, summary, 2, INK, tw, lh=17)
    draw_text(cv, tx, y + h - 24, tag, 1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    mast = "THE WORLD"
    draw_text(cv, (W - text_width(mast, 12)) // 2, 30, mast, 12, INK)
    cv.hline(28, 138, W - 56, RED, 5)
    cv.hline(28, 148, W - 56, INK, 2)
    date = "THURSDAY 3 DECEMBER 2026"
    draw_text(cv, (W - text_width(date, 4)) // 2, 162, date, 4, RED)
    sub = "SIX STORIES THAT SHAPED THE DAY - AS REPORTED ON 3 DECEMBER 2026"
    draw_text(cv, (W - text_width(sub, 2)) // 2, 200, sub, 2, GREY)

    # lead story
    lx, ly, lw, lh = 28, 226, W - 56, 204
    cv.rect(lx, ly, lw, lh, LEAD_BG)
    cv.rect(lx, ly, lw, 4, INK)
    cv.rect(lx, ly, 4, lh, INK)
    cv.rect(lx + lw - 4, ly, 4, lh, INK)
    cv.rect(lx, ly + lh - 4, lw, 4, INK)
    pic_train(cv, lx + 26, ly + 56, 3, INK)
    draw_text(cv, lx + 190, ly + 18, "LEAD STORY", 2, RED)
    lead_head = "KIM HEADS HOME AFTER FIRST STATE VISIT TO CHINA"
    n_lead = len(wrap(lead_head, lw - 190 - 28, 4))
    draw_wrapped(cv, lx + 190, ly + 44, lead_head, 4, INK, lw - 190 - 28, lh=36)
    draw_wrapped(cv, lx + 190, ly + 44 + n_lead * 36 + 8,
                 "KIM JONG UN ENDS THREE-DAY VISIT TO CHINA AFTER TALKS "
                 "WITH XI JINPING AND A STOP IN TIANJIN.",
                 2, INK, lw - 190 - 28, lh=17)
    draw_text(cv, lx + 190, ly + lh - 28, "REUTERS / KCNA - 3 DEC", 2, GREY)

    # five more stories: 2 + 2 + 1
    gy, ph, gap = 446, 164, 16
    cw = (W - 56 - gap) // 2
    panel(cv, 28, gy, cw, ph,
          "25 KILLED IN RUSSIAN STRIKES ACROSS UKRAINE",
          "GERMAN EMBASSY IN KYIV DAMAGED IN DRONE STRIKES.",
          "BBC - 3 DEC", pic_embassy)
    panel(cv, 28 + cw + gap, gy, cw, ph,
          "SENATE PASSES EPSTEIN FILES BILL",
          "BILL GOES TO TRUMP AFTER UNANIMOUS CONSENT.",
          "AP - 3 DEC", pic_capitol)
    panel(cv, 28, gy + ph + gap, cw, ph,
          "NOVEMBER FIRST MONTH OVER 2C ABOVE PRE-INDUSTRIAL",
          "HOTTEST MONTH ON RECORD AT 2.05C ABOVE PRE-INDUSTRIAL.",
          "COPERNICUS - 3 DEC", pic_thermo)
    panel(cv, 28 + cw + gap, gy + ph + gap, cw, ph,
          "INDIA-NZ TEST DRAWN, SERIES ENDS 0-0",
          "KL RAHUL IS PLAYER OF THE SERIES.",
          "TIMES OF INDIA - 3 DEC", pic_cricket)
    panel(cv, 28, gy + 2 * (ph + gap), W - 56, ph,
          "GUKESH DRAWS GAME 7, TRAILS SINDAROV",
          "SINDAROV KEEPS A TWO-POINT LEAD AFTER SEVEN GAMES.",
          "INDIA TODAY - 3 DEC", pic_chess)

    # footer
    foot = "THE WORLD - THURSDAY 3 DECEMBER 2026 - SIX STORIES, FIVE REGIONS"
    draw_text(cv, (W - text_width(foot, 2)) // 2, 988, foot, 2, GREY)
    return cv


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote", os.path.join(out, "entry.png"), len(data), "bytes")


if __name__ == "__main__":
    main()
