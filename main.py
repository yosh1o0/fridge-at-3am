#!/usr/bin/env python3
"""The Fridge at 3 A.M. — one deterministic PNG, Python standard library only.

Scene: the night guard (a milk carton with a flashlight) has just caught the
cake slice mid-bite, while the leftovers hold their meeting below and the
eggs sleep through everything. Drawn with a tiny raster canvas (shapes,
alpha blending) and a hand-rolled PNG writer, so it runs anywhere Python 3
does — no PIL, no network, no randomness. Same bytes on every run.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c, a=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if a >= 1.0:
                self.px[i:i + 3] = bytes(c)
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - a) + c[k] * a)

    def fill(self, c):
        self.px[:] = bytes(c) * (self.w * self.h)

    def vgrad(self, top, bottom, y0=0, y1=None):
        y1 = self.h if y1 is None else y1
        for y in range(y0, y1):
            t = (y - y0) / max(1, y1 - y0 - 1)
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            row = bytes(c) * self.w
            self.px[y * self.w * 3:(y + 1) * self.w * 3] = row

    def rect(self, x0, y0, x1, y1, c, a=1.0):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, c, a)

    def rrect(self, x0, y0, x1, y1, r, c, a=1.0):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                dx = max(x0 + r - x, 0, x - (x1 - r - 1))
                dy = max(y0 + r - y, 0, y - (y1 - r - 1))
                if dx * dx + dy * dy <= r * r:
                    self.set(x, y, c, a)

    def ellipse(self, cx, cy, rx, ry, c, a=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c, a)

    def ring(self, cx, cy, r, thick, c, a=1.0):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                d = math.hypot(x - cx, y - cy)
                if r - thick <= d <= r:
                    self.set(x, y, c, a)

    def poly(self, pts, c, a=1.0):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(max(0, int(nodes[i])), min(self.w, int(nodes[i + 1]) + 1)):
                    self.set(x, y, c, a)

    def line(self, x0, y0, x1, y1, thick, c, a=1.0):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         thick / 2, thick / 2, c, a)

    def arc(self, cx, cy, r, a0, a1, thick, c, alpha=1.0):
        steps = max(8, int(abs(a1 - a0) * r))
        for i in range(steps + 1):
            t = a0 + (a1 - a0) * i / steps
            self.ellipse(cx + r * math.cos(t), cy + r * math.sin(t),
                          thick / 2, thick / 2, c, alpha)

    def png_bytes(self):
        raw = b''.join(b'\x00' + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
                       for y in range(self.h))

        def chunk(tag, data):
            return (struct.pack('>I', len(data)) + tag + data
                    + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))

        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


# palette
INK = (24, 30, 52)
WALL_T, WALL_B = (52, 84, 128), (26, 44, 82)
SHELF = (150, 190, 220)
SHELF_D = (90, 130, 170)
CREAM = (255, 246, 224)
WHITE = (250, 252, 255)
RED = (232, 72, 84)
PINK = (255, 158, 178)
YELLOW = (255, 205, 66)
ORANGE = (250, 140, 50)
GREEN = (84, 190, 110)
DGREEN = (38, 130, 74)
BROWN = (146, 90, 52)
DBROWN = (96, 56, 32)
TEAL = (64, 190, 196)
PURPLE = (150, 110, 220)


def eyes(cv, cx, cy, gap, r, look=(0, 0), sleepy=False):
    for s in (-1, 1):
        ex = cx + s * gap
        if sleepy:
            cv.arc(ex, cy, r, math.pi * 0.15, math.pi * 0.85, 5, INK)
        else:
            cv.ellipse(ex, cy, r, r * 1.25, WHITE)
            cv.ellipse(ex + look[0], cy + look[1], r * 0.5, r * 0.62, INK)
            cv.ellipse(ex + look[0] + r * 0.18, cy + look[1] - r * 0.22,
                       r * 0.16, r * 0.16, WHITE)


def blush(cv, cx, cy, gap):
    for s in (-1, 1):
        cv.ellipse(cx + s * gap, cy, 13, 8, PINK, 0.75)


def draw():
    cv = Canvas(W, H)
    # fridge interior
    cv.vgrad(WALL_T, WALL_B)
    cv.rect(0, 0, W, 46, (18, 30, 58))
    cv.rect(0, H - 40, W, H, (18, 30, 58))
    cv.rect(0, 0, 40, H, (22, 38, 70))
    cv.rect(W - 40, 0, W, H, (22, 38, 70))
    # cold glow from the little fridge light, top centre
    for r, a in ((330, 0.05), (240, 0.06), (150, 0.08)):
        cv.ellipse(512, 70, r, r * 0.62, (190, 225, 255), a)
    cv.rrect(462, 52, 562, 88, 16, (225, 244, 255))
    cv.rrect(462, 52, 562, 88, 16, WHITE, 0.0)
    # back-wall vent slits
    for i in range(4):
        cv.rrect(96, 96 + i * 22, 210, 108 + i * 22, 6, (30, 54, 96))

    def shelf(y):
        cv.rect(48, y, W - 48, y + 16, SHELF)
        cv.rect(48, y + 16, W - 48, y + 26, SHELF_D)
        for x in range(90, W - 80, 64):
            cv.rect(x, y + 26, x + 8, y + 40, SHELF_D, 0.7)

    # ---- wall clock: three o'clock sharp
    cv.ellipse(856, 168, 74, 74, WHITE)
    cv.ring(856, 168, 74, 10, RED)
    for k in range(12):
        t = k * math.pi / 6
        cv.ellipse(856 + 56 * math.cos(t), 168 + 56 * math.sin(t), 5, 5, INK)
    cv.line(856, 168, 856, 126, 9, INK)          # minute hand up
    cv.line(856, 168, 892, 168, 11, INK)         # hour hand on 3
    cv.ellipse(856, 168, 9, 9, RED)

    # ---- top shelf: sleepy eggs, cheese, jam with a party hat
    shelf(348)
    # egg carton
    cv.rrect(96, 292, 330, 350, 12, (196, 164, 120))
    cv.rrect(96, 292, 330, 316, 12, (216, 186, 142))
    for i, ex in enumerate((146, 213, 280)):
        cv.ellipse(ex, 262, 34, 44, CREAM)
        eyes(cv, ex, 262, 13, 7, sleepy=True)
        cv.arc(ex, 282, 8, math.pi * 0.1, math.pi * 0.9, 4, INK)
    # cheese wedge, grinning
    cv.poly([(400, 348), (560, 348), (560, 252)], YELLOW)
    cv.poly([(400, 348), (560, 348), (560, 252)], YELLOW)
    for hx, hy, hr in ((512, 322, 15), (478, 338, 10), (536, 286, 9)):
        cv.ellipse(hx, hy, hr, hr, (232, 168, 40))
    eyes(cv, 505, 306, 17, 9, look=(-3, 2))
    cv.arc(505, 316, 13, math.pi * 0.05, math.pi * 0.95, 5, INK)
    # jam jar in a party hat
    cv.rrect(640, 238, 748, 350, 20, (206, 48, 80))
    cv.rrect(656, 258, 690, 336, 14, WHITE, 0.28)
    cv.rrect(632, 220, 756, 246, 10, YELLOW)
    cv.poly([(694, 128), (650, 222), (738, 222)], TEAL)
    for dx, dy in ((694, 168), (678, 196), (712, 198)):
        cv.ellipse(dx, dy, 8, 8, YELLOW)
    cv.ellipse(694, 124, 13, 13, PINK)
    eyes(cv, 694, 292, 18, 10, look=(3, -2))
    cv.ellipse(694, 320, 9, 11, INK)
    blush(cv, 694, 314, 36)

    # ---- middle shelf: the guard and the culprit
    shelf(700)
    # faint beam wash on the wall; the bright core is drawn over the cake
    # later so the culprit sits inside the spotlight, bite and all
    cv.poly([(268, 548), (618, 470), (618, 676)], (255, 238, 170), 0.20)

    # milk carton, standing guard
    cv.poly([(120, 470), (168, 404), (252, 404), (300, 470)], (214, 232, 248))
    cv.poly([(168, 404), (252, 404), (252, 440), (168, 440)], RED)
    cv.rrect(120, 470, 300, 700, 10, WHITE)
    cv.rrect(120, 560, 300, 640, 8, (74, 144, 226))
    cv.ellipse(210, 600, 30, 30, WHITE)
    cv.ellipse(210, 600, 19, 19, (74, 144, 226))
    # guard cap
    cv.poly([(150, 442), (270, 442), (252, 404), (168, 404)], (38, 64, 120))
    cv.rrect(140, 436, 282, 456, 9, (28, 48, 96))
    cv.ellipse(211, 424, 11, 11, YELLOW)
    # stern eyes looking right, flat mouth
    eyes(cv, 210, 508, 26, 13, look=(5, 0))
    cv.line(172, 484, 196, 494, 7, INK)
    cv.line(248, 484, 224, 494, 7, INK)
    cv.line(192, 540, 230, 540, 6, INK)
    # arm holding the flashlight out
    cv.line(292, 580, 340, 552, 20, WHITE)
    cv.poly([(332, 528), (372, 540), (366, 574), (328, 562)], (52, 60, 84))
    cv.ellipse(368, 556, 10, 18, (255, 244, 190))
    # other arm akimbo
    cv.line(128, 584, 92, 624, 20, WHITE)
    cv.line(92, 624, 126, 652, 20, WHITE)

    # cake slice, caught with a bite missing
    cv.ellipse(742, 694, 150, 22, (196, 220, 240))
    cv.ellipse(742, 686, 150, 22, WHITE)
    # the slice with its pointed tip bitten clean off: the right edge is a
    # jagged crumb line where the missing chunk used to be
    cv.poly([(640, 686), (640, 540), (784, 642), (770, 658), (794, 670),
             (784, 686)], (255, 226, 170))
    cv.poly([(640, 686), (640, 612), (742, 686)], PINK)
    cv.poly([(640, 574), (640, 540), (688, 574)], (255, 240, 200))
    # frosting drips along the top edge, stopping where the bite starts
    for t in range(7):
        fx = 652 + t * 20
        fy = 548 + t * 14
        cv.ellipse(fx, fy, 17, 15, PINK)
    # crumb dots along the bitten edge
    for bx, by in ((778, 648), (776, 664), (788, 676), (764, 652)):
        cv.ellipse(bx, by, 4, 4, (214, 164, 102))
    # spotlight core over the culprit
    cv.poly([(372, 548), (640, 486), (640, 672)], (255, 240, 175), 0.13)
    # one guilty sweat drop, flying off the raised hand
    cv.poly([(598, 532), (584, 558), (612, 558)], (150, 215, 255))
    cv.ellipse(598, 558, 14, 13, (150, 215, 255))
    cv.ellipse(593, 554, 4, 5, WHITE, 0.85)
    # guilty face: eyes sliding left toward the guard, wobbly mouth
    eyes(cv, 706, 612, 24, 13, look=(-6, -3))
    cv.arc(706, 648, 12, math.pi * 1.08, math.pi * 1.92, 5, INK)
    blush(cv, 706, 640, 44)
    # cherry on top, tiny hands up
    cv.ellipse(664, 516, 24, 24, RED)
    cv.ellipse(656, 507, 8, 8, WHITE, 0.8)
    cv.arc(664, 500, 20, math.pi * 1.15, math.pi * 1.75, 6, DGREEN)
    cv.line(648, 640, 606, 600, 13, (255, 226, 170))
    cv.line(762, 656, 800, 614, 13, (255, 226, 170))
    # crumbs on the shelf
    for cx, cy, cr in ((600, 692, 7), (632, 696, 5), (866, 692, 6), (574, 694, 4)):
        cv.ellipse(cx, cy, cr, cr * 0.7, (226, 182, 120))

    # ---- bottom: the leftovers' meeting
    shelf(952)
    # round container, chairing the meeting (lid ajar like a hat)
    cv.rrect(150, 812, 356, 952, 26, TEAL)
    cv.rrect(150, 812, 356, 856, 22, (110, 214, 218))
    cv.poly([(170, 812), (196, 764), (372, 788), (356, 826)], (64, 160, 170))
    eyes(cv, 253, 892, 26, 13, look=(4, 0))
    cv.ellipse(253, 924, 10, 12, INK)
    blush(cv, 253, 918, 48)
    # tall container taking notes
    cv.rrect(430, 780, 586, 952, 24, PURPLE)
    cv.rrect(430, 780, 586, 824, 20, (178, 146, 232))
    eyes(cv, 508, 866, 24, 12, look=(-4, 3))
    cv.line(490, 898, 526, 898, 6, INK)
    cv.rrect(540, 884, 616, 946, 8, WHITE)          # notepad
    for i in range(3):
        cv.line(552, 902 + i * 14, 604, 902 + i * 14, 4, (150, 170, 200))
    cv.line(586, 900, 556, 922, 15, PURPLE)
    # small container, asleep on the job
    cv.rrect(660, 846, 830, 952, 24, ORANGE)
    cv.rrect(660, 846, 830, 884, 20, (252, 168, 92))
    eyes(cv, 745, 908, 22, 10, sleepy=True)
    cv.ellipse(745, 932, 8, 10, INK)
    for i, (zx, zy, zr) in enumerate(((842, 842, 9), (868, 812, 12), (900, 776, 16))):
        cv.ring(zx, zy, zr, 5, (190, 220, 250), 0.9)
    # carrot leaning in to listen
    cv.poly([(892, 952), (936, 952), (914, 838)], ORANGE)
    for ang in (-0.5, 0.0, 0.5):
        cv.line(914, 842, 914 + 34 * math.sin(ang), 842 - 44 * math.cos(ang), 11, GREEN)
    eyes(cv, 914, 896, 11, 7, look=(-3, 0))
    cv.arc(914, 910, 8, math.pi * 0.1, math.pi * 0.9, 4, INK)

    # vignette corners for the 3 a.m. mood
    for r, a in ((760, 0.10), (900, 0.12)):
        cv.ring(512, 512, r, 240, (6, 10, 26), a)
    return cv


def main():
    out_dir = os.environ.get('ENTRY_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    data = draw().png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    with open(os.path.join(out_dir, 'entry.png'), 'wb') as f:
        f.write(data)


if __name__ == '__main__':
    main()
