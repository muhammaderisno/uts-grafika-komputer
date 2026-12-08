
import math
import random
import sys

import pygame

W, H = 960, 600
BASE_FPS = 60

# Pembagian area (koordinat y)
GRASS_Y, FIELD_Y, ROAD_Y, PASTURE_Y, RIVER_Y = 270, 335, 420, 480, 548


# ======================================================================
# 1. ALGORITMA DASAR (koordinat & piksel)
# ======================================================================
def bresenham(x0, y0, x1, y1):
    """Algoritma garis Bresenham -> daftar titik (piksel)."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def midpoint_circle(cx, cy, r):
    """Algoritma Midpoint Circle (simetri 8 arah) -> daftar titik tepi lingkaran."""
    pts = []
    x, y = 0, int(r)
    p = 1 - int(r)
    while x <= y:
        for px, py in ((x, y), (y, x), (-x, y), (-y, x), (x, -y), (y, -x), (-x, -y), (-y, -x)):
            pts.append((cx + px, cy + py))
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
    return pts


def lerp_color(c1, c2, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


def draw_pts(surf, pts, color, size=1):
    for x, y in pts:
        surf.fill(color, (int(round(x)), int(round(y)), size, size))


def draw_line(surf, p0, p1, color, size=1):
    draw_pts(surf, bresenham(p0[0], p0[1], p1[0], p1[1]), color, size)


def fill_circle(surf, cx, cy, r, color):
    """Lingkaran terisi: tepi dari Midpoint Circle, isi dengan garis horizontal per baris.
    color boleh warna tetap atau fungsi f(y) -> warna."""
    cx, cy, r = int(round(cx)), int(round(cy)), max(1, int(round(r)))
    spans = {}
    for x, y in midpoint_circle(cx, cy, r):
        if y not in spans:
            spans[y] = [x, x]
        else:
            spans[y][0] = min(spans[y][0], x)
            spans[y][1] = max(spans[y][1], x)
    for y, (a, b) in spans.items():
        c = color(y) if callable(color) else color
        surf.fill(c, (a, y, b - a + 1, 1))


def draw_poly(surf, pts, fill=None, outline=None, size=1):
    """Poligon: isi dengan primitif pygame, tepi dengan Bresenham."""
    ipts = [(int(round(x)), int(round(y))) for x, y in pts]
    if fill is not None:
        pygame.draw.polygon(surf, fill, ipts)
    if outline is not None:
        for i in range(len(ipts)):
            draw_line(surf, ipts[i], ipts[(i + 1) % len(ipts)], outline, size)


# ======================================================================
# 2. TRANSFORMASI GEOMETRI 2D
# ======================================================================
def translate(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def rotate(pts, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


def scale(pts, sx, sy):
    return [(x * sx, y * sy) for x, y in pts]


def reflect(pts, axis):
    """axis 'x' -> cermin terhadap sumbu X (y jadi -y); 'y' -> cermin terhadap sumbu Y (x jadi -x)."""
    if axis == "x":
        return [(x, -y) for x, y in pts]
    return [(-x, y) for x, y in pts]


def rotate_about(pts, deg, pivot):
    """Rotasi terhadap titik pivot (translasi -> rotasi -> translasi balik)."""
    return translate(rotate(translate(pts, -pivot[0], -pivot[1]), deg), pivot[0], pivot[1])


def place(pts, x, y, sc=1.0, face=1, deg=0.0):
    """Pipeline transformasi objek: refleksi (arah hadap) -> scaling -> rotasi -> translasi."""
    if face == -1:
        pts = reflect(pts, "y")
    pts = scale(pts, sc, sc)
    if deg:
        pts = rotate(pts, deg)
    return translate(pts, x, y)


def pingpong(frame, speed, length, offset=0.0):
    """Gerak bolak-balik berkecepatan tetap -> (posisi 0..length, arah hadap)."""
    u = (frame * speed + offset) % (2 * length)
    return (u, 1) if u < length else (2 * length - u, -1)


# ======================================================================
# 3. LATAR STATIS (dibuat sekali)
# ======================================================================
def make_sky():
    sky = pygame.Surface((W, H))
    top, bottom = (70, 140, 225), (205, 232, 255)
    for y in range(H):
        pygame.draw.line(sky, lerp_color(top, bottom, y / GRASS_Y), (0, y), (W, y))
    return sky


def make_ground():
    """Gunung, bukit, rumput, sawah, jalan tanah, padang ternak, sungai (satu layer transparan)."""
    g = pygame.Surface((W, H), pygame.SRCALPHA)

    # gunung (poligon + garis tepi Bresenham)
    draw_poly(g, [(0, 270), (0, 215), (90, 170), (170, 215), (260, 150), (380, 240), (470, 200), (600, 270)],
              (112, 142, 172), (80, 108, 140), 2)
    draw_poly(g, [(380, 270), (520, 190), (640, 128), (760, 200), (850, 160), (960, 210), (960, 270)],
              (96, 126, 162), (70, 98, 132), 2)
    draw_poly(g, [(640, 128), (618, 152), (634, 148), (646, 160), (660, 146), (672, 152)], (245, 248, 255))  # puncak salju
    draw_poly(g, [(0, 270), (0, 250), (200, 236), (450, 256), (700, 238), (960, 250), (960, 270)],
              (92, 152, 92), (70, 125, 70), 1)

    # rumput atas
    for y in range(GRASS_Y, FIELD_Y):
        g.fill(lerp_color((128, 186, 92), (104, 164, 78), (y - GRASS_Y) / (FIELD_Y - GRASS_Y)), (0, y, W, 1))

    # sawah: petak berselang-seling + pematang
    for i, y in enumerate(range(FIELD_Y, ROAD_Y, 14)):
        g.fill((142, 192, 72) if i % 2 == 0 else (126, 178, 62), (0, y, W, min(14, ROAD_Y - y)))
    draw_line(g, (0, FIELD_Y), (W, FIELD_Y), (120, 96, 60), 3)
    draw_line(g, (0, ROAD_Y - 1), (W, ROAD_Y - 1), (120, 96, 60), 3)

    # jalan tanah + marka putus-putus
    g.fill((182, 148, 102), (0, ROAD_Y, W, PASTURE_Y - ROAD_Y))
    g.fill((160, 128, 86), (0, PASTURE_Y - 5, W, 5))
    for x in range(0, W, 60):
        draw_line(g, (x, 450), (x + 30, 450), (210, 182, 140), 2)

    # padang ternak + bunga
    g.fill((98, 162, 72), (0, PASTURE_Y, W, RIVER_Y - PASTURE_Y))
    for _ in range(70):
        fx, fy = random.randint(4, W - 4), random.randint(PASTURE_Y + 4, RIVER_Y - 8)
        fill_circle(g, fx, fy, 1, random.choice(((255, 240, 120), (255, 255, 255), (250, 170, 200))))
    for _ in range(45):
        fx, fy = random.randint(4, W - 4), random.randint(PASTURE_Y + 6, RIVER_Y - 4)
        draw_line(g, (fx, fy), (fx + random.randint(-2, 2), fy - 5), (70, 130, 55))

    # sungai
    for y in range(RIVER_Y, H):
        g.fill(lerp_color((84, 164, 224), (36, 104, 172), (y - RIVER_Y) / (H - RIVER_Y)), (0, y, W, 1))
    g.fill((168, 146, 104), (0, RIVER_Y - 5, W, 5))  # tepian pasir
    return g


# ======================================================================
# 4. FUNGSI MENGGAMBAR OBJEK
# ======================================================================
def draw_sun(surf, t):
    cx, cy, r = 120, 85, 34
    k = 1 + 0.07 * math.sin(t * 2.0)  # scaling: matahari berdenyut
    fill_circle(surf, cx, cy, r * k * 1.35, (255, 244, 170))
    for i in range(14):  # rotasi: sinar berputar
        a = t * 12 + i * 360 / 14
        p0, p1 = translate(rotate([(r * 1.45, 0), (r * 1.9, 0)], a), cx, cy)
        draw_line(surf, p0, p1, (255, 224, 80), 3)
    fill_circle(surf, cx, cy, r * k, (255, 214, 60))


CLOUD_SHAPE = [(0, 0, 22), (26, -10, 28), (56, 0, 22), (28, 8, 20), (-20, 6, 15)]


def draw_cloud(surf, x, y, s):
    for dx, dy, r in CLOUD_SHAPE:
        fill_circle(surf, x + dx * s, y + dy * s + 4, r * s, (226, 236, 250))
    for dx, dy, r in CLOUD_SHAPE:
        fill_circle(surf, x + dx * s, y + dy * s, r * s, (255, 255, 255))


def draw_bird(surf, x, y, t, phase):
    a = 24 * math.sin(t * 7 + phase) + 4
    inner = rotate([(-10, 0)], a)[0]
    tip = (inner[0] + rotate([(-9, 0)], -a * 0.6)[0][0], inner[1] + rotate([(-9, 0)], -a * 0.6)[0][1])
    left = [(0, 0), inner, tip]
    right = reflect(left, "y")  # sayap kanan = refleksi sayap kiri
    for wing in (left, right):
        w = translate(wing, x, y)
        draw_line(surf, w[0], w[1], (50, 50, 64), 2)
        draw_line(surf, w[1], w[2], (50, 50, 64), 2)


def draw_tree(surf, x, base, sc, sway):
    """Pohon tertiup angin: seluruh pohon dirotasi terhadap pangkal batang."""
    def tf(pts):
        return translate(rotate(scale(pts, sc, sc), sway), x, base)

    draw_poly(surf, tf([(-5, 0), (5, 0), (3, -48), (-3, -48)]), (112, 76, 46), (70, 46, 26))
    for cx, cy, r, col in ((0, -66, 26, (40, 120, 50)), (-20, -52, 18, (46, 130, 56)),
                           (20, -52, 18, (46, 130, 56)), (0, -86, 17, (56, 146, 64)),
                           (-8, -74, 9, (84, 172, 84))):
        px, py = tf([(cx, cy)])[0]
        fill_circle(surf, px, py, r * sc, col)


def draw_house(surf, x, base, sc, wall, roof):
    def P(pts):
        return translate(scale(pts, sc, sc), x, base)

    draw_poly(surf, P([(26, -100), (40, -100), (40, -66), (26, -66)]), (150, 150, 150), (100, 100, 100))  # cerobong
    draw_poly(surf, P([(-50, 0), (50, 0), (50, -55), (-50, -55)]), wall, (120, 100, 70), 1)              # dinding
    draw_poly(surf, P([(-66, -54), (0, -108), (66, -54)]), roof, (110, 40, 30), 2)                       # atap
    draw_poly(surf, P([(-9, 0), (9, 0), (9, -32), (-9, -32)]), (120, 78, 45), (80, 50, 28))              # pintu
    for wx in (-34, 16):                                                                                  # jendela
        win = P([(wx, -44), (wx + 18, -44), (wx + 18, -26), (wx, -26)])
        draw_poly(surf, win, (252, 236, 150), (90, 70, 45), 1)
        mid_t, mid_b = P([(wx + 9, -44)])[0], P([(wx + 9, -26)])[0]
        draw_line(surf, mid_t, mid_b, (90, 70, 45))


def draw_wheel(surf, cx, cy, r, rot, tire, rim):
    fill_circle(surf, cx, cy, r, tire)
    for k in range(12):  # alur ban berputar
        a = rot + k * 30
        p0, p1 = translate(rotate([(r, 0), (r - 4, 0)], a), cx, cy)
        draw_line(surf, p0, p1, (90, 90, 90))
    fill_circle(surf, cx, cy, r * 0.58, rim)
    for k in range(6):  # jari-jari berputar
        p1 = translate(rotate([(r * 0.58, 0)], rot + k * 60), cx, cy)[0]
        draw_line(surf, (cx, cy), p1, (255, 255, 255))
    fill_circle(surf, cx, cy, max(2, r * 0.18), (60, 60, 60))


def draw_tractor(surf, x, y, face, dist, frame):
    vib = 1.2 * math.sin(frame * 0.45)  # getaran mesin (translasi kecil)

    def P(pts):
        return place(pts, x, y + vib, 1.0, face)

    # gerobak jerami di belakang + kait
    draw_line(surf, P([(-60, -30)])[0], P([(-28, -26)])[0], (60, 60, 60), 3)
    draw_poly(surf, P([(-136, -24), (-60, -24), (-60, -48), (-136, -48)]), (146, 96, 56), (90, 58, 30), 2)
    for hx in (-118, -92):
        hp = P([(hx, -56)])[0]
        fill_circle(surf, hp[0], hp[1], 11, (232, 204, 96))
        fill_circle(surf, hp[0] - 3, hp[1] - 3, 4, (246, 226, 130))
    # sasis, kap mesin, kabin
    draw_poly(surf, P([(-32, -22), (60, -22), (60, -30), (-32, -30)]), (70, 70, 74), (40, 40, 44))
    draw_poly(surf, P([(6, -28), (58, -28), (54, -52), (6, -52)]), (52, 152, 64), (30, 100, 40), 2)
    draw_poly(surf, P([(-40, -30), (-40, -80), (2, -80), (4, -30)]), (176, 218, 242), (40, 100, 44), 2)
    draw_poly(surf, P([(-46, -80), (8, -80), (8, -87), (-46, -87)]), (52, 152, 64), (30, 100, 40))
    draw_poly(surf, P([(40, -52), (46, -52), (46, -74), (40, -74)]), (50, 50, 54))  # knalpot
    head = P([(-20, -64)])[0]  # sopir
    fill_circle(surf, head[0], head[1], 6, (230, 185, 145))
    cap = P([(-27, -68), (-13, -68), (-14, -76), (-26, -76)])
    draw_poly(surf, cap, (220, 200, 90))
    # roda: putaran = jarak / jari-jari (menggelinding tanpa selip)
    rear = P([(-26, -26)])[0]
    front = P([(36, -14)])[0]
    cart_w = P([(-98, -12)])[0]
    draw_wheel(surf, cart_w[0], cart_w[1], 12, math.degrees(dist / 12) * face, (30, 30, 30), (200, 180, 60))
    draw_wheel(surf, rear[0], rear[1], 26, math.degrees(dist / 26) * face, (28, 28, 28), (214, 190, 60))
    draw_wheel(surf, front[0], front[1], 14, math.degrees(dist / 14) * face, (28, 28, 28), (214, 190, 60))


def draw_farmer(surf, x, y, sc, face, phase):
    bob = -abs(math.sin(phase)) * 1.5

    def P(pts):
        return place(translate(pts, 0, bob), x, y, sc, face)

    a = 28 * math.sin(phase)
    hip, shoulder = (0, -26), (0, -48)
    for ang in (a, -a):  # kaki melangkah (rotasi terhadap pinggul)
        foot = rotate_about([(0, 0)], ang, hip)[0]
        h, f = P([hip])[0], P([foot])[0]
        draw_line(surf, h, f, (56, 66, 118), 4)
        fill_circle(surf, f[0], f[1], 3, (70, 44, 28))
    draw_poly(surf, P([(-8, -26), (8, -26), (7, -52), (-7, -52)]), (206, 76, 54), (130, 40, 28))  # baju
    hand_b = rotate_about([(0, -28)], -a * 0.8, shoulder)[0]  # lengan yang mengayun
    draw_line(surf, P([shoulder])[0], P([hand_b])[0], (230, 185, 145), 3)
    draw_line(surf, P([(-6, -34)])[0], P([(20, -76)])[0], (120, 82, 46), 2)  # gagang cangkul
    draw_poly(surf, P([(18, -78), (34, -76), (32, -70), (17, -72)]), (150, 154, 160), (90, 92, 98))
    draw_line(surf, P([shoulder])[0], P([(10, -42)])[0], (230, 185, 145), 3)  # lengan memegang cangkul
    hd = P([(0, -60)])[0]
    fill_circle(surf, hd[0], hd[1], 7 * sc, (232, 187, 147))
    draw_poly(surf, P([(-15, -62), (0, -82), (15, -62)]), (234, 208, 122), (170, 140, 60), 1)  # caping


def draw_cow(surf, x, y, sc, face, phase, t, gph):
    def P(pts):
        return place(pts, x, y, sc, face)

    sw = math.sin(phase)
    legs = ((-26, sw, (214, 214, 214)), (14, -sw, (214, 214, 214)), (-18, -sw, (246, 246, 246)), (22, sw, (246, 246, 246)))
    for hx, s, col in legs:  # empat kaki berayun diagonal
        leg = rotate([(-2.5, 0), (2.5, 0), (2.5, 26), (-2.5, 26)], s * 22)
        leg = translate(leg, hx, -26)
        draw_poly(surf, P(leg), col, (60, 60, 60))
        hoof = rotate([(-3, 22), (3, 22), (3, 26), (-3, 26)], s * 22)
        draw_poly(surf, P(translate(hoof, hx, -26)), (50, 44, 40))
    draw_poly(surf, P([(-32, -44), (-26, -52), (20, -52), (28, -44), (28, -24), (-32, -24)]),
              (248, 248, 248), (50, 50, 50), 2)
    for sx, sy, sr in ((-14, -40, 6), (8, -34, 5), (-2, -47, 4)):  # bercak hitam
        sp = P([(sx, sy)])[0]
        fill_circle(surf, sp[0], sp[1], sr * sc, (40, 40, 44))
    tail_tip = rotate_about([(-33, -24)], 18 * math.sin(t * 3 + gph), (-31, -46))[0]  # ekor mengibas
    draw_line(surf, P([(-31, -46)])[0], P([tail_tip])[0], (50, 50, 50), 2)
    tt = P([tail_tip])[0]
    fill_circle(surf, tt[0], tt[1], 3 * sc, (40, 40, 44))
    graze = 22 * max(0.0, math.sin(t * 0.9 + gph))  # kepala menunduk makan rumput
    piv = (26, -46)
    head = rotate_about([(24, -58), (42, -56), (48, -44), (46, -34), (30, -33), (24, -40)], graze, piv)
    draw_poly(surf, P(head), (248, 248, 248), (50, 50, 50), 2)
    muzzle = rotate_about([(42, -42), (48, -42), (46, -34), (40, -34)], graze, piv)
    draw_poly(surf, P(muzzle), (246, 170, 176))
    horn = rotate_about([(30, -58), (28, -67), (34, -58)], graze, piv)
    draw_poly(surf, P(horn), (236, 224, 190))
    ear = rotate_about([(26, -56), (17, -61), (24, -50)], graze, piv)
    draw_poly(surf, P(ear), (200, 190, 190), (50, 50, 50))
    eye = P(rotate_about([(37, -50)], graze, piv))[0]
    fill_circle(surf, eye[0], eye[1], 2, (20, 20, 20))


def draw_chicken(surf, x, y, face, t, ph, col):
    def P(pts):
        return place(pts, x, y, 1.0, face)

    for lx in (-2, 3):
        draw_line(surf, P([(lx, -3)])[0], P([(lx, 0)])[0], (230, 150, 40), 2)
    draw_poly(surf, P([(-7, -11), (-16, -20), (-8, -5)]), col, (110, 80, 50))  # ekor
    b = P([(0, -9)])[0]
    fill_circle(surf, b[0], b[1], 8, col)
    peck = 5 * max(0.0, math.sin(t * 5 + ph))  # mematuk (translasi kepala)
    h = P([(9, -17 + peck)])[0]
    fill_circle(surf, h[0], h[1], 4, col)
    draw_poly(surf, P([(12, -17 + peck), (17, -16 + peck), (12, -14 + peck)]), (240, 150, 40))
    comb = P([(9, -21 + peck)])[0]
    fill_circle(surf, comb[0], comb[1], 2, (210, 40, 40))
    eye = P([(10, -18 + peck)])[0]
    surf.fill((20, 20, 20), (int(eye[0]), int(eye[1]), 1, 1))


def draw_duck(surf, x, y, face, t, ph):
    bob = 1.2 * math.sin(t * 3 + ph)

    def P(pts):
        return place(pts, x, y + bob, 1.0, face)

    draw_line(surf, (x - 16, y + 1), (x + 16, y + 1), (170, 214, 244), 2)
    b = P([(0, -6)])[0]
    fill_circle(surf, b[0], b[1], 8, (252, 218, 72))
    tl = P([(-8, -8), (-15, -13), (-8, -3)])
    draw_poly(surf, tl, (240, 200, 60))
    h = P([(9, -14)])[0]
    fill_circle(surf, h[0], h[1], 5, (252, 218, 72))
    draw_poly(surf, P([(13, -14), (19, -13), (13, -11)]), (240, 140, 40))
    e = P([(11, -15)])[0]
    surf.fill((20, 20, 20), (int(e[0]), int(e[1]), 1, 1))


def draw_boat(surf, x, y, t):
    sway = 4 * math.sin(t * 1.8)  # perahu oleng (rotasi)
    bob = 2 * math.sin(t * 2.3)   # naik-turun (translasi)

    def P(pts):
        return place(pts, x, y + bob, 1.0, 1, sway)

    draw_poly(surf, P([(-42, -6), (42, -6), (30, 10), (-30, 10)]), (136, 90, 52), (84, 54, 30), 2)
    draw_line(surf, P([(0, -6)])[0], P([(0, -62)])[0], (84, 54, 30), 2)
    draw_poly(surf, P([(2, -60), (2, -12), (34, -12)]), (252, 252, 252), (170, 170, 180))
    draw_poly(surf, P([(0, -62), (0, -54), (-12, -58)]), (210, 50, 50))


# ======================================================================
# 5. PROGRAM UTAMA
# ======================================================================
def main():
    random.seed(11)
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Village Life - Kehidupan Pedesaan - Animasi 2D")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 22)
    title_font = pygame.font.Font(None, 30)

    sky = make_sky()
    ground = make_ground()

    clouds = [[120, 60, 1.0], [430, 110, 0.8], [760, 50, 1.2], [-200, 140, 0.7]]
    birds = [(100, 80, 0.7, 0.0), (160, 105, 0.7, 1.3), (60, 120, 0.7, 2.4)]
    trees = [(48, 332, 1.0, 0.0), (300, 334, 0.85, 1.2), (480, 331, 1.1, 2.1),
             (610, 333, 0.9, 3.3), (905, 332, 1.05, 4.0)]
    houses = [(170, 330, 1.0, (238, 218, 172), (176, 62, 46)), (775, 328, 0.8, (226, 232, 214), (70, 110, 150))]
    reeds = [(x, random.randint(30, 48), random.uniform(0, 6.28)) for x in range(20, W, 62)]
    leaves = [[random.uniform(0, W), random.uniform(190, 330), random.uniform(0, 360),
               random.choice((-1, 1)) * random.uniform(1, 4), random.uniform(0, 6.28)] for _ in range(9)]
    smoke = []  # [x, y, vx, vy, life, maxlife, r0, r1, jenis]

    fps = BASE_FPS
    wind_base = 0.8
    paused = False
    frame = 0
    direction = 1  # arah traktor (1 = kanan, -1 = kiri/refleksi)

    while True:
        # ---------------- input ----------------
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.key == pygame.K_UP:
                    fps = min(120, fps + 5)
                elif e.key == pygame.K_DOWN:
                    fps = max(10, fps - 5)
                elif e.key == pygame.K_RIGHT:
                    wind_base = min(2.0, wind_base + 0.1)
                elif e.key == pygame.K_LEFT:
                    wind_base = max(0.0, wind_base - 0.1)
                elif e.key == pygame.K_m:
                    direction *= -1

        if not paused:
            frame += 1
        t = frame / BASE_FPS
        wind = max(0.0, min(2.4, wind_base + 0.35 * math.sin(t * 0.6)))  # hembusan angin berubah-ubah

        # ---------------- posisi tractor ----------------
        total = W + 480
        s = (frame * 2.4) % total
        tx = -240 + s if direction == 1 else W + 240 - s
        t_dist = frame * 2.4
        ty = 478

        # ---------------- update ----------------
        if not paused:
            for c in clouds:
                c[0] += (0.2 + 0.5 * wind) * c[2]
                if c[0] > W + 150:
                    c[0] = -170
            for lf in leaves:
                lf[0] += 0.8 + 2.2 * wind
                lf[1] += 0.35 * math.sin(t * 2 + lf[4]) + 0.15
                lf[2] += lf[3]
                if lf[0] > W + 10 or lf[1] > 340:
                    lf[0], lf[1] = -10, random.uniform(170, 320)
            if frame % 3 == 0:
                ex = place([(43, -76)], tx, ty, 1.0, direction)[0]
                smoke.append([ex[0], ex[1], -direction * 0.5, -0.9, 38, 38, 3, 9, 0])
            if frame % 7 == 0:
                for hx, hb, hs, _, _ in houses:
                    cp = translate(scale([(33, -102)], hs, hs), hx, hb)[0]
                    smoke.append([cp[0], cp[1], 0.2, -0.7, 90, 90, 4, 15, 1])
            for p in smoke:
                p[0] += p[2] + 0.6 * wind
                p[1] += p[3]
                p[4] -= 1
            smoke[:] = [p for p in smoke if p[4] > 0]

        # ---------------- gambar (urutan = Z-order) ----------------
        screen.blit(sky, (0, 0))                           # layer 0: langit
        draw_sun(screen, t)                                # layer 1: matahari
        for cx, cy, cs in clouds:                          # layer 2: awan
            draw_cloud(screen, cx, cy, cs)
        for bx, by, bsp, bph in birds:                     # layer 3: burung
            px = (bx + frame * bsp) % (W + 120) - 60
            draw_bird(screen, px, by + 8 * math.sin(t * 1.3 + bph), t, bph)
        screen.blit(ground, (0, 0))                        # layer 4: gunung, sawah, jalan, sungai

        # layer 5: pohon & rumah (urut berdasarkan y)
        scenery = [(b, 0, (x, b, sc, (3.0 + 5.0 * wind) * math.sin(t * 1.8 + ph) + 2.5 * wind))
                   for x, b, sc, ph in trees]
        scenery += [(b, 1, (x, b, sc, wall, roof)) for x, b, sc, wall, roof in houses]
        for _, kind, args in sorted(scenery, key=lambda i: i[0]):
            if kind == 0:
                draw_tree(screen, *args)
            else:
                draw_house(screen, *args)

        # layer 6: padi bergoyang diterpa angin
        for ri, ry in enumerate((352, 368, 384, 400, 414)):
            for x in range(6 + (ri % 2) * 7, W, 14):
                sway = (2 + 4 * wind) * math.sin(t * 2.2 + x * 0.06 + ry * 0.1) + 2 * wind
                tipx, tipy = x + sway, ry - 13
                pygame.draw.line(screen, (74, 148, 40), (x, ry), (tipx, tipy), 2)
                screen.fill((232, 206, 80), (int(tipx) - 1, tipy - 1, 3, 3))

        # layer 7: aliran sungai (gelombang sinus bergerak ke kanan)
        for row, wy in enumerate((560, 574, 588)):
            prev = None
            for x in range(0, W + 1, 6):
                yy = wy + 2.6 * math.sin(x * 0.045 - t * 2.4 + row * 1.7)
                if prev is not None and (x // 18 + row) % 2 == 0:
                    draw_line(screen, prev, (x, yy), (176, 220, 248), 2)
                prev = (x, yy)

        # layer 8: tokoh & hewan (disusun berdasarkan kaki terendah -> Z-order)
        items = []
        fu, fface = pingpong(frame, 0.9, 700)
        items.append((445, "farmer", (110 + fu, 445, 1.0, fface, frame * 0.14)))
        items.append((ty, "tractor", (tx, ty, direction, t_dist, frame)))
        for i, (c0, cb, csc, cph) in enumerate(((120, 520, 1.0, 0.0), (560, 540, 0.85, 2.0))):
            cu, cf = pingpong(frame, 0.28, 220, i * 150)
            items.append((cb, "cow", (c0 + cu, cb, csc, cf, frame * 0.09 + cph, t, cph)))
        for i, (c0, cb, col, cph) in enumerate(((330, 506, (250, 250, 245), 0.0), (690, 514, (196, 120, 70), 1.7),
                                                (820, 503, (240, 238, 232), 3.1))):
            ku, kf = pingpong(frame, 0.7, 90, i * 60)
            items.append((cb, "chicken", (c0 + ku, cb, kf, t, cph, col)))
        bx = (frame * 0.9 + 200) % (W + 200) - 100
        items.append((566, "boat", (bx, 566, t)))
        for i, (d0, db, dph) in enumerate(((60, 588, 0.0), (600, 594, 2.2))):
            du, df = pingpong(frame, 0.8, 360, i * 200)
            items.append((db, "duck", (d0 + du, db, df, t, dph)))
        funcs = {"farmer": draw_farmer, "tractor": draw_tractor, "cow": draw_cow,
                 "chicken": draw_chicken, "duck": draw_duck, "boat": draw_boat}
        for _, kind, args in sorted(items, key=lambda i: i[0]):
            funcs[kind](screen, *args)

        # layer 9: ilalang tepi sungai
        for rx, rh, rph in reeds:
            sway = (2 + 4 * wind) * math.sin(t * 2.0 + rph) + 1.5 * wind
            tip = (rx + sway, RIVER_Y + 2 - rh)
            pygame.draw.line(screen, (72, 128, 56), (rx, RIVER_Y + 2), tip, 2)
            pygame.draw.line(screen, (110, 70, 40), (tip[0], tip[1] + 9), tip, 4)

        # layer 10: daun melayang & asap
        for lx, ly, la, _, _ in leaves:
            draw_poly(screen, translate(rotate([(-6, 0), (0, -3), (6, 0), (0, 3)], la), lx, ly), (124, 176, 52), (80, 120, 30))
        for px, py, _, _, life, maxlife, r0, r1, kind in smoke:
            age = 1 - life / maxlife
            col = lerp_color((70, 70, 72), (178, 178, 184), age) if kind == 0 else lerp_color((240, 240, 244), (196, 200, 210), age)
            fill_circle(screen, px, py, r0 + (r1 - r0) * age, col)

        # layer 11: HUD
        panel = pygame.Surface((400, 124), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 130))
        screen.blit(panel, (10, 10))
        screen.blit(title_font.render("Village Life - Kehidupan Pedesaan", True, (255, 255, 255)), (20, 16))
        screen.blit(font.render(f"FPS target: {fps}   FPS aktual: {clock.get_fps():.0f}"
                                f"{'   [JEDA]' if paused else ''}", True, (200, 255, 200)), (20, 44))
        screen.blit(font.render("Angin:", True, (220, 235, 255)), (20, 64))
        pygame.draw.rect(screen, (60, 70, 90), (72, 66, 120, 10))
        pygame.draw.rect(screen, (140, 210, 255), (72, 66, int(120 * min(1.0, wind / 2.4)), 10))
        screen.blit(font.render("UP/DOWN: FPS   LEFT/RIGHT: angin", True, (220, 220, 220)), (20, 82))
        screen.blit(font.render("SPACE: jeda   M: arah traktor   ESC: keluar", True, (220, 220, 220)), (20, 98))

        pygame.display.flip()
        clock.tick(fps)


if __name__ == "__main__":
    main()