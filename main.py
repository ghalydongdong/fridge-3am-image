"""The fridge at 3 a.m. -- pure-stdlib PNG renderer (zlib + struct)."""
import os
import struct
import zlib

W = H = 900
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def line(x0, y0, x1, y1, c, w=4):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        ellipse(x, y, w, w, c)


def tri(p1, p2, p3, c):
    minx = min(p1[0], p2[0], p3[0]); maxx = max(p1[0], p2[0], p3[0])
    miny = min(p1[1], p2[1], p3[1]); maxy = max(p1[1], p2[1], p3[1])
    d = (p2[1] - p3[1]) * (p1[0] - p3[0]) + (p3[0] - p2[0]) * (p1[1] - p3[1])
    if d == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((p2[1] - p3[1]) * (x - p3[0]) + (p3[0] - p2[0]) * (y - p3[1])) / d
            b = ((p3[1] - p1[1]) * (x - p3[0]) + (p1[0] - p3[0]) * (y - p3[1])) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                set_px(x, y, c)


def eyes(cx, cy, gap=16, r=11, look=(4, 0)):
    for dx in (-gap, gap):
        circle(cx + dx, cy, r, (255, 255, 255))
        circle(cx + dx + look[0], cy + look[1], max(3, r // 2), (20, 20, 30))


FONT = {
    "0": ["111", "101", "101", "101", "111"],
    "3": ["111", "001", "111", "001", "111"],
    ":": ["000", "010", "000", "010", "000"],
}


def text(s, x, y, scale, c):
    for ch in s:
        glyph = FONT.get(ch, ["000"] * 5)
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale - 1, y + (gy + 1) * scale - 1, c)
        x += 4 * scale


def draw():
    # Dark kitchen
    rect(0, 0, W, H, (10, 12, 34))
    for i in range(60):  # faint stars/window specks
        set_px((i * 137) % W, (i * 89) % 220, (70, 80, 130))
    # Light spill from fridge
    tri((180, 90), (640, 90), (880, 900), (46, 48, 70))
    tri((180, 810), (640, 810), (880, 900), (46, 48, 70))
    # Fridge body + glowing interior
    rect(150, 60, 670, 850, (120, 135, 160))
    rect(175, 85, 645, 825, (235, 246, 255))
    rect(175, 85, 645, 150, (255, 250, 205))          # bulb glow band
    circle(410, 118, 26, (255, 230, 120))             # bulb
    circle(410, 118, 13, (255, 252, 220))
    text("03:00", 540, 96, 5, (40, 60, 110))          # clock
    # Shelves
    for sy in (330, 540):
        rect(185, sy, 635, sy + 12, (170, 195, 220))
    rect(185, 812, 635, 825, (170, 195, 220))

    # --- Top shelf: milk carton on guard, eggs watching ---
    rect(235, 190, 315, 330, (250, 250, 252))
    tri((235, 190), (315, 190), (275, 150), (220, 60, 60))
    rect(235, 235, 315, 285, (70, 130, 220))
    eyes(275, 215, 15, 10, (5, 2))
    line(330, 180, 330, 330, (150, 110, 60), 4)       # spear
    tri((318, 185), (342, 185), (330, 145), (200, 210, 220))
    for i, ex in enumerate((420, 485, 550)):          # eggs
        ellipse(ex, 292, 30, 38, (252, 244, 225))
        eyes(ex, 282, 11, 8, (4, 3))

    # --- Middle shelf: cake pretending it was never touched ---
    ellipse(300, 520, 105, 26, (200, 210, 225))       # plate
    rect(215, 440, 385, 520, (250, 190, 205))
    rect(215, 440, 385, 468, (255, 240, 245))
    tri((385, 440), (385, 520), (320, 480), (235, 246, 255))  # missing slice
    circle(262, 432, 15, (215, 40, 70))               # cherry
    eyes(272, 492, 17, 11, (6, 0))
    line(240, 512, 300, 512, (90, 40, 60), 3)         # nervous mouth
    # Cheese wedge with eyes
    tri((470, 525), (600, 525), (600, 445), (250, 205, 70))
    circle(565, 500, 14, (225, 175, 45)); circle(530, 515, 9, (225, 175, 45))
    eyes(545, 478, 13, 9, (5, 2))

    # --- Bottom: pickles' poker game (focal point) ---
    ellipse(410, 720, 215, 82, (30, 120, 75))         # table
    ellipse(410, 712, 215, 82, (42, 150, 92))
    pickles = [(238, 640), (345, 612), (478, 612), (582, 640)]
    for (cxp, cyp) in pickles:
        ellipse(cxp, cyp, 30, 52, (85, 170, 70))
        ellipse(cxp - 10, cyp - 18, 8, 22, (130, 205, 105))
        eyes(cxp, cyp - 28, 12, 9, (0, 5))
        # cards held up
        rect(cxp - 26, cyp + 18, cxp - 2, cyp + 56, (255, 255, 255))
        rect(cxp + 2, cyp + 18, cxp + 26, cyp + 56, (255, 255, 255))
        circle(cxp - 14, cyp + 36, 6, (215, 40, 70))
        circle(cxp + 14, cyp + 36, 6, (30, 30, 40))
    for i, (chx, chy, col) in enumerate([           # chips
            (360, 720, (215, 40, 70)), (395, 735, (60, 110, 230)),
            (435, 718, (250, 205, 70)), (465, 738, (215, 40, 70)),
            (410, 700, (250, 250, 250))]):
        ellipse(chx, chy, 24, 10, col)
        ellipse(chx, chy - 6, 24, 10, col)

    # Cake sweat drops + one pickle in sunglasses (caught-in-the-act gag)
    for sx, sy in ((228, 478), (352, 472)):
        tri((sx - 7, sy), (sx + 7, sy), (sx, sy - 20), (90, 170, 240))
        circle(sx, sy + 4, 7, (90, 170, 240))
    rect(452, 574, 504, 590, (15, 15, 25))            # sunglasses on pickle 3
    line(452, 580, 428, 568, (15, 15, 25), 3)
    line(504, 580, 528, 568, (15, 15, 25), 3)
    # Fridge door edge, swung open toward viewer
    tri((670, 60), (745, 130), (745, 790), (95, 110, 135))
    tri((670, 850), (745, 790), (670, 60), (95, 110, 135))
    rect(690, 300, 730, 430, (200, 220, 240))         # door shelf hint
    circle(710, 365, 16, (240, 120, 60))              # ketchup bottle top
    eyes(710, 362, 7, 5, (-3, 0))

    # --- Silhouette of the human peeking in (right foreground) ---
    ellipse(830, 430, 105, 135, (6, 7, 18))           # head
    rect(740, 540, 900, 900, (6, 7, 18))              # shoulders/body
    circle(778, 405, 13, (255, 255, 255))             # one visible eye
    circle(772, 405, 6, (10, 10, 20))
    line(752, 470, 800, 485, (60, 65, 95), 4)         # stunned mouth edge


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
