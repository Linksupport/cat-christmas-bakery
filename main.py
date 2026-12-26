import zlib, binascii, struct, os, random, math

W = H = 1024
buf = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = c

def blend(x, y, c, a):
    if not (0 <= x < W and 0 <= y < H):
        return
    i = (y * W + x) * 3
    r, g, b = buf[i], buf[i+1], buf[i+2]
    cr, cg, cb = c
    buf[i] = int(r + (cr - r) * a)
    buf[i+1] = int(g + (cg - g) * a)
    buf[i+2] = int(b + (cb - b) * a)

def rect(x0, y0, x1, y1, c):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, c)

def circle(cx, cy, r, c):
    r2 = r * r
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx = x - cx; dy = y - cy
            if dx * dx + dy * dy <= r2:
                set_px(x, y, c)

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                set_px(x, y, c)

def polygon(pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1 = min(xs), max(xs); y0, y1 = min(ys), max(ys)
    n = len(pts)
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(W, int(x1) + 1)):
            inside = False
            j = n - 1
            for k in range(n):
                xi, yi = pts[k]; xj, yj = pts[j]
                if (yi > y) != (yj > y):
                    xin = (xj - xi) * (y - yi) / (yj - yi) + xi
                    if x < xin:
                        inside = not inside
                j = k
            if inside:
                set_px(x, y, c)

def thick_line(x0, y0, x1, y1, r, c):
    steps = int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, c)

def round_rect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for (cx, cy) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)

def polyline(pts, r, c):
    for a, b in zip(pts, pts[1:]):
        thick_line(a[0], a[1], b[0], b[1], r, c)

def round_rect_outline(x0, y0, x1, y1, r, t, c):
    polyline([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
              (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r),
              (x0 + r, y0)], t, c)

def bezier(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n; mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt*mt*t * p1[0] + 3 * mt*t*t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt*mt*t * p1[1] + 3 * mt*t*t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts

def glow(cx, cy, r, c, a):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d < r:
                blend(x, y, c, a * (1 - d / r))

def ginger_man(cx, cy, s, body, icing):
    circle(cx, cy, 10 * s, body)
    ellipse(cx, cy + 16 * s, 11 * s, 15 * s, body)
    thick_line(cx - 13 * s, cy + 11 * s, cx - 24 * s, cy + 20 * s, 3.5 * s, body)
    thick_line(cx + 13 * s, cy + 11 * s, cx + 24 * s, cy + 20 * s, 3.5 * s, body)
    thick_line(cx - 7 * s, cy + 27 * s, cx - 9 * s, cy + 39 * s, 3.5 * s, body)
    thick_line(cx + 7 * s, cy + 27 * s, cx + 9 * s, cy + 39 * s, 3.5 * s, body)
    for dx, dy in ((0, 8 * s), (0, 18 * s), (-9 * s, 20 * s), (9 * s, 20 * s), (0, 0)):
        circle(cx + dx, cy + dy, 2.0 * s, icing)

def pawprint(cx, cy, s, c):
    ellipse(cx, cy, 8 * s, 9 * s, c)
    for a in (0, 120, 240):
        circle(cx + math.cos(math.radians(a)) * 10 * s, cy + math.sin(math.radians(a)) * 10 * s - 6 * s, 3.5 * s, c)

def candy_jar(cx, top, base):
    rect(cx - 22, top, cx + 22, base, GLASS)
    round_rect(cx - 24, top - 14, cx + 24, top, 6, WHITE)
    for i in range(6):
        yy = top + 8 + i * 14
        rect(cx - 18, yy, cx + 18, min(yy + 8, base), RED if i % 2 else WHITE)

# ---- palette ----
TEAL = (16, 36, 52)
WIN = (24, 48, 66)
SNOW = (230, 238, 246)
FRAME = (120, 140, 160)
OVEN = (52, 46, 44)
OVEN_D = (40, 36, 34)
GLOW = (255, 176, 74)
GLOW2 = (255, 120, 40)
BREAD = (198, 124, 58)
BREAD_HI = (236, 170, 96)
BREAD_CR = (150, 90, 44)
WOOD = (128, 84, 50)
WOOD_T = (160, 108, 64)
FUR = (235, 156, 86)
STRIPE = (168, 96, 44)
CREAM = (250, 224, 190)
EARIN = (232, 150, 140)
DARK = (34, 30, 34)
EYE = (120, 180, 80)
EYE_HI = (240, 250, 230)
RED = (196, 54, 48)
GREEN = (70, 132, 76)
WHITE = (245, 244, 240)
PIN = (176, 124, 74)
GB = (168, 104, 52)
ICING = (250, 250, 245)
GLASS = (200, 220, 235)
LGREEN = (46, 110, 60)
LGREEN2 = (30, 84, 48)
BERRY = (190, 44, 40)
FLOUR = (245, 240, 228)
PAWPRINT = (150, 110, 70)
SIGN = (150, 60, 40)
TRAY = (214, 186, 150)
TRAY_D = (184, 152, 118)
SHEET = (126, 116, 104)
SACK = (232, 210, 174)
SACK_T = (214, 186, 148)
HOUSE = (150, 96, 54)
ICINGW = (245, 246, 250)
DOUGH = (226, 196, 156)

random.seed(7)

# ---- background ----
rect(0, 0, W, H, TEAL)

# ---- string lights (wire + bulbs) ----
wire = [(0, 70), (180, 96), (360, 64), (540, 100), (720, 64), (900, 100), (1024, 70)]
polyline(wire, 4, (90, 110, 120))
bulbs = [RED, GREEN, (255, 196, 60), (90, 140, 240)]
for i, (bx, by) in enumerate(wire[1:-1]):
    circle(bx, by, 12, bulbs[i % 4])
    circle(bx - 3, by - 4, 4, (255, 255, 255))

# ---- window (left) + snow + frame ----
win_x0, win_y0, win_x1, win_y1 = 60, 120, 360, 440
round_rect(win_x0, win_y0, win_x1, win_y1, 24, WIN)
for _ in range(90):
    sx = random.randint(win_x0 + 8, win_x1 - 8)
    sy = random.randint(win_y0 + 8, win_y1 - 8)
    circle(sx, sy, random.randint(2, 5), SNOW)
thick_line(win_x0 + 150, win_y0 + 8, win_x0 + 150, win_y1 - 8, 6, FRAME)
thick_line(win_x0 + 8, win_y0 + 160, win_x1 - 8, win_y0 + 160, 6, FRAME)
round_rect_outline(win_x0, win_y0, win_x1, win_y1, 24, 8, FRAME)

# ---- closed sign hanging on the window (rounded rect + two strings, no letters) ----
thick_line(195, 215, 215, 132, 2, (60, 40, 30))
thick_line(235, 215, 215, 132, 2, (60, 40, 30))
round_rect(185, 215, 245, 265, 10, SIGN)
round_rect(192, 222, 238, 258, 6, (120, 46, 30))

# ---- shelf + jars + bowl (left wall) ----
round_rect(60, 480, 360, 500, 6, WOOD)
candy_jar(110, 405, 480)
ellipse(190, 462, 24, 16, (240, 200, 160))
candy_jar(270, 415, 480)
candy_jar(330, 440, 480)

# ---- warm glow pools under string lights ----
for (bx, by) in wire[1:-1]:
    glow(bx, by + 46, 62, (255, 180, 80), 0.20)

# ---- oven (right): panel -> glass -> bread -> glow -> outline ----
ov_x0, ov_y0, ov_x1, ov_y1 = 610, 210, 970, 600
round_rect(ov_x0, ov_y0, ov_x1, ov_y1, 28, OVEN)
round_rect(ov_x0 + 18, ov_y0 + 18, ov_x1 - 18, ov_y1 - 18, 20, OVEN_D)
gx0, gy0, gx1, gy1 = ov_x0 + 60, ov_y0 + 90, ov_x1 - 60, ov_y1 - 60
round_rect(gx0, gy0, gx1, gy1, 16, GLOW)
for bx in (gx0 + 40, gx0 + 120, gx0 + 200):
    ellipse(bx, gy1 - 60, 42, 58, BREAD)
    ellipse(bx - 10, gy1 - 92, 26, 26, BREAD_HI)
    thick_line(bx - 14, gy1 - 96, bx + 2, gy1 - 80, 3, BREAD_CR)
    thick_line(bx + 0, gy1 - 98, bx + 14, gy1 - 84, 3, BREAD_CR)
for y in range(gy0, gy1):
    for x in range(gx0, gx1):
        d = ((x - (gx0 + gx1) / 2) ** 2 + (y - (gy0 + gy1) / 2) ** 2) ** 0.5
        if d < 120:
            blend(x, y, GLOW2, 0.18)
round_rect_outline(gx0, gy0, gx1, gy1, 16, 10, OVEN_D)
thick_line(gx0, gy0 - 40, gx1, gy0 - 40, 8, (90, 80, 76))

# ---- wreath on oven ----
wcx, wcy, wr = ov_x0 + 40, ov_y0 + 40, 46
for a in range(0, 360, 12):
    circle(wcx + math.cos(math.radians(a)) * wr * 0.55, wcy + math.sin(math.radians(a)) * wr * 0.55, 14, LGREEN if a % 24 else LGREEN2)
for a in range(0, 360, 45):
    circle(wcx + math.cos(math.radians(a)) * wr * 0.55, wcy + math.sin(math.radians(a)) * wr * 0.55, 6, BERRY)

# ---- cat tail (smooth curve up the right side) + stripe bands ----
tp = bezier((620, 650), (760, 600), (860, 560), (900, 460))
polyline(tp, 24, FUR)
for i in range(6, len(tp) - 4, 6):
    x0, y0 = tp[i - 1]; x1, y1 = tp[i + 1]
    dx, dy = x1 - x0, y1 - y0
    L = (dx * dx + dy * dy) ** 0.5 or 1.0
    px, py = -dy / L, dx / L
    mx, my = tp[i]
    thick_line(mx - px * 20, my - py * 20, mx + px * 20, my + py * 20, 5, STRIPE)

# ---- cat torso (behind counter) + apron ----
ellipse(470, 560, 185, 190, FUR)
ellipse(460, 585, 125, 150, CREAM)
for sx, sy in ((-40, 460), (-60, 510), (-70, 570), (-50, 630)):
    thick_line(470 + sx, sy, 470 + sx + 120, sy - 10, 10, STRIPE)
polygon([(355, 505), (585, 505), (615, 700), (325, 700)], RED)
polygon([(355, 505), (585, 505), (595, 525), (345, 525)], WHITE)
thick_line(355, 505, 350, 410, 8, GREEN)
thick_line(585, 505, 590, 410, 8, GREEN)
circle(470, 600, 26, WHITE)
circle(470, 600, 20, GREEN)

# ---- cat head ----
ellipse(470, 360, 155, 145, FUR)
polygon([(335, 305), (355, 195), (410, 275)], FUR)
polygon([(605, 305), (585, 195), (530, 275)], FUR)
polygon([(345, 290), (358, 213), (402, 272)], EARIN)
polygon([(595, 290), (582, 213), (538, 272)], EARIN)
for sx in (-70, -25, 25, 70):
    thick_line(470 + sx, 240, 470 + sx, 295, 8, STRIPE)
ellipse(470, 425, 86, 62, CREAM)
ellipse(415, 355, 26, 32, WHITE)
ellipse(525, 355, 26, 32, WHITE)
circle(415, 357, 17, EYE)
circle(525, 357, 17, EYE)
circle(415, 357, 6, DARK)
circle(525, 357, 6, DARK)
circle(409, 351, 4, EYE_HI)
circle(519, 351, 4, EYE_HI)
polygon([(470, 400), (455, 415), (485, 415)], (200, 90, 100))
thick_line(470, 415, 470, 429, 3, DARK)
thick_line(470, 429, 447, 437, 3, DARK)
thick_line(470, 429, 493, 437, 3, DARK)
for (wx, wy, dx) in ((330, 408, -52), (330, 424, -54), (330, 440, -50),
                     (610, 408, 52), (610, 424, 54), (610, 440, 50)):
    thick_line(wx, wy, wx + dx, wy + 6, 2, (250, 250, 240))

# ---- toque (baker hat) ----
ellipse(470, 218, 96, 44, WHITE)
rect(418, 196, 522, 224, WHITE)
circle(470, 150, 58, WHITE)
circle(440, 180, 30, WHITE)
circle(505, 176, 30, WHITE)
thick_line(440, 224, 500, 224, 4, (215, 215, 210))

# ---- counter (raised foreground) ----
rect(0, 640, W, 780, WOOD_T)
rect(0, 780, W, H, WOOD)
thick_line(0, 780, W, 780, 3, (100, 64, 38))
round_rect_outline(180, 830, 400, 960, 12, 5, (100, 64, 38))
round_rect_outline(624, 830, 844, 960, 12, 5, (100, 64, 38))
circle(210, 895, 6, (100, 64, 38))
circle(814, 895, 6, (100, 64, 38))

# ---- flour dusting + paw-print trail (on counter top) ----
for _ in range(140):
    fx = random.randint(30, W - 30); fy = random.randint(650, 772)
    circle(fx, fy, random.randint(1, 3), FLOUR)
for (ppx, ppy) in ((130, 728), (220, 742), (315, 730), (410, 745), (520, 738), (700, 748), (795, 740), (880, 750)):
    pawprint(ppx, ppy, 1.1, FLOUR)

# ---- counter props: flour sack, baking sheet, candy jars, dough+pin, house ----
ellipse(150, 690, 58, 72, SACK)
ellipse(150, 612, 26, 16, SACK_T)
thick_line(140, 608, 160, 608, 3, (150, 110, 70))
round_rect(252, 700, 430, 744, 8, SHEET)
for sx in (285, 330, 375, 420):
    ginger_man(sx, 720, 0.55, GB, ICING)
candy_jar(45, 600, 745)
candy_jar(940, 610, 745)
ellipse(665, 700, 55, 30, DOUGH)
thick_line(600, 660, 730, 660, 16, PIN)
thick_line(586, 660, 600, 660, 11, PIN)
thick_line(730, 660, 744, 660, 11, PIN)
rect(765, 655, 880, 750, HOUSE)
polygon([(745, 655), (900, 655), (822, 565)], ICINGW)
round_rect(808, 700, 837, 750, 6, (120, 70, 40))
circle(830, 725, 3, (255, 196, 60))
for (hx, hy, hc) in ((772, 668, RED), (872, 668, GREEN), (772, 738, ICING), (872, 738, RED)):
    circle(hx, hy, 5, hc)

# ---- cat arms + paws (reach over counter) ----
thick_line(400, 480, 352, 582, 20, FUR)
thick_line(555, 480, 660, 646, 20, FUR)
ellipse(350, 588, 28, 22, FUR)
ellipse(350, 592, 14, 10, CREAM)
ellipse(662, 652, 28, 22, FUR)
ellipse(662, 656, 14, 10, CREAM)

# ---- held tray with 3 gingerbread men (clear tray, left paw) ----
round_rect(250, 528, 432, 576, 10, TRAY)
round_rect(258, 535, 424, 569, 8, TRAY_D)
for mx in (300, 341, 382):
    ginger_man(mx, 540, 0.95, GB, ICING)

# ---- warm light overlay (subtle) ----
for y in range(0, H):
    for x in range(0, W):
        d = ((x - 790) ** 2 + (y - 380) ** 2) ** 0.5
        if d < 520:
            blend(x, y, (255, 150, 60), 0.04)

# ---- PNG encode ----
def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', binascii.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', comp) + chunk(b'IEND', b'')

outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(outdir, exist_ok=True)
out = os.path.join(outdir, 'entry.png')
data = png_bytes()
with open(out, 'wb') as f:
    f.write(data)

def px(x, y):
    i = (y * W + x) * 3
    return (buf[i], buf[i+1], buf[i+2])

print('size', len(data), 'bytes')
print('bg(15,15)         ', px(15, 15))
print('sign(215,240)     ', px(215, 240))
print('shelf(90,490)     ', px(90, 490))
print('oven body(625,215)', px(625, 215))
print('oven glow(800,410)', px(800, 410))
print('bread(790,478)    ', px(790, 478))
print('cat fur(470,320)  ', px(470, 320))
print('cat cream(470,450)', px(470, 450))
print('apron(470,545)    ', px(470, 545))
print('counter(512,800)  ', px(512, 800))
print('ginger(300,555)   ', px(300, 555))
