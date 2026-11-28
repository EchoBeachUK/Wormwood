# Round 7: castle furniture redrawn with shading (one colour + black per piece, so
# the Spectrum's two colours per cell hold up), replacing the flat shapes.
import math
from zxpic import *

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

def dark(x, y, t):
    """True if a pixel at shade t (0 light .. 1 dark) should be black"""
    return BAYER[y & 3][x & 3] < t * 16

def fill_shaded(p, x0, y0, x1, y1, c, shade):
    """shade(x, y) -> 0..1"""
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            p.px(x, y, BLACK if dark(x, y, shade(x, y)) else c)

def cyl(x0, x1, hl=0.3, edge=0.85):
    """cylinder shading across x: light at hl, dark at the edges"""
    w = max(1, x1 - x0)
    def f(x, y):
        u = (x - x0) / w
        d = abs(u - hl) / max(hl, 1 - hl)
        return min(1, max(0, (d - 0.25) * edge * 1.6))
    return f

def outline_rect(p, x0, y0, x1, y1, c=BLACK):
    p.rect(x0, y0, x1, y0, c); p.rect(x0, y1, x1, y1, c)
    p.rect(x0, y0, x0, y1, c); p.rect(x1, y0, x1, y1, c)

# ------------------------------------------------------------------ back-of-floor pieces
def armour(p, x, y):
    c = WHITE + B
    # legs and feet
    for lx in (x + 3, x + 9):
        fill_shaded(p, lx, y - 17, lx + 3, y - 2, c, cyl(lx, lx + 3, 0.3))
        p.rect(lx - 1, y - 2, lx + 4, y, c); p.rect(lx - 1, y, lx + 4, y, BLACK)
    p.rect(x + 3, y - 12, x + 12, y - 12, BLACK)               # knee joints
    # body: breastplate with a ridge
    fill_shaded(p, x + 1, y - 31, x + 14, y - 18, c, cyl(x + 1, x + 14, 0.35))
    p.line([(x + 7, y - 30), (x + 7, y - 19)], WHITE)
    p.rect(x + 1, y - 18, x + 14, y - 17, BLACK)               # belt
    p.rect(x + 6, y - 18, x + 8, y - 17, YELLOW + B)
    # pauldrons and arms
    p.ell(x - 2, y - 32, x + 4, y - 27, c); p.ell(x + 11, y - 32, x + 17, y - 27, c)
    fill_shaded(p, x - 1, y - 27, x + 1, y - 18, c, cyl(x - 1, x + 1, 0.2))
    fill_shaded(p, x + 14, y - 27, x + 16, y - 18, c, cyl(x + 14, x + 16, 0.2))
    # helmet with visor slits and a plume
    p.ell(x + 2, y - 42, x + 13, y - 31, c)
    fill_shaded(p, x + 2, y - 40, x + 13, y - 32, c, cyl(x + 2, x + 13, 0.35))
    for vy in (y - 37, y - 35):
        p.rect(x + 4, vy, x + 11, vy, BLACK)
    p.line([(x + 7, y - 42), (x + 5, y - 46), (x + 2, y - 47)], RED + B, 2)
    # halberd
    p.line([(x + 19, y - 48), (x + 19, y)], YELLOW)
    p.poly([(x + 19, y - 50), (x + 24, y - 45), (x + 24, y - 41), (x + 19, y - 43)], WHITE + B, outline=BLACK)
    p.px(x + 19, y - 51, WHITE + B)

def table(p, x, y, c=YELLOW):
    # oak table: top with front edge, turned legs, a cloth runner
    p.rect(x, y - 15, x + 31, y - 13, c)
    p.rect(x, y - 12, x + 31, y - 12, BLACK)
    for xx in range(x, x + 32, 3): p.px(xx, y - 14, BLACK)  # wood grain
    p.rect(x + 8, y - 16, x + 23, y - 15, RED + B)            # runner
    for lx in (x + 2, x + 27):
        fill_shaded(p, lx, y - 11, lx + 2, y, c, cyl(lx, lx + 2, 0.3))
        p.rect(lx - 1, y - 6, lx + 3, y - 5, c)
    # candlestick and a Christmas pudding with holly
    p.rect(x + 5, y - 22, x + 6, y - 16, WHITE + B)
    p.rect(x + 3, y - 16, x + 8, y - 16, YELLOW + B)
    p.px(x + 5, y - 24, YELLOW + B); p.px(x + 6, y - 23, YELLOW + B)
    p.ell(x + 16, y - 22, x + 25, y - 15, RED)
    fill_shaded(p, x + 16, y - 20, x + 25, y - 16, RED, cyl(x + 16, x + 25, 0.3))
    p.ell(x + 18, y - 23, x + 23, y - 20, WHITE + B)
    p.px(x + 20, y - 24, GREEN + B); p.px(x + 21, y - 24, RED + B)

def chair(p, x, y, c=RED, face=1):
    bx = x if face > 0 else x + 9
    fill_shaded(p, bx, y - 24, bx + 2, y, c, cyl(bx, bx + 2, 0.3))
    p.ell(bx - 1, y - 26, bx + 3, y - 22, c)                  # finial
    for yy in (y - 20, y - 15): p.rect(min(bx, x + 4), yy, max(bx + 2, x + 7), yy, c)
    p.rect(x, y - 10, x + 11, y - 8, c)
    p.rect(x, y - 8, x + 11, y - 8, BLACK)
    p.rect(x + 1, y - 11, x + 10, y - 11, RED + B)            # cushion
    lx = x + (9 if face > 0 else 0)
    fill_shaded(p, lx, y - 7, lx + 2, y, c, cyl(lx, lx + 2, 0.3))

def clock(p, x, y):
    c = YELLOW
    # case with a hood and a carved base
    fill_shaded(p, x + 1, y - 34, x + 12, y - 2, c, cyl(x + 1, x + 12, 0.3))
    p.rect(x - 1, y - 46, x + 14, y - 34, c)
    p.poly([(x - 1, y - 46), (x + 6, y - 50), (x + 14, y - 46)], c)
    p.rect(x - 1, y - 3, x + 14, y, c)
    p.rect(x - 1, y - 3, x + 14, y - 3, BLACK)
    p.ell(x + 1, y - 45, x + 12, y - 35, WHITE + B)          # face
    for a in range(12):
        t = a * math.pi / 6
        p.px(round(x + 6.5 + 4 * math.cos(t)), round(y - 40 + 4 * math.sin(t)), BLACK)
    p.line([(x + 6, y - 40), (x + 6, y - 43)], BLACK)
    p.line([(x + 6, y - 40), (x + 9, y - 39)], BLACK)
    p.rect(x + 4, y - 30, x + 9, y - 8, BLACK)                # pendulum window
    p.line([(x + 6, y - 30), (x + 6, y - 14)], YELLOW + B)
    p.ell(x + 4, y - 15, x + 9, y - 10, YELLOW + B)

def bookcase(p, x, y):
    c = RED
    p.rect(x, y - 42, x + 23, y, c)
    p.rect(x - 1, y - 44, x + 24, y - 42, c)
    for sy in (y - 40, y - 28, y - 16):
        p.rect(x + 2, sy, x + 21, sy + 10, BLACK)
        bx = x + 2
        k = sy
        while bx < x + 21:
            w = 1 + ((bx * 5 + k) % 3 == 0)
            h = 7 + ((bx * 7 + k) % 4)
            col = [YELLOW + B, WHITE + B, CYAN + B, GREEN + B][(bx * 3 + k) % 4]
            p.rect(bx, sy + 10 - h, bx + w - 1, sy + 10, col)
            p.px(bx, sy + 12 - h, BLACK)
            bx += w + 1
        p.rect(x + 1, sy + 11, x + 22, sy + 11, c)
    p.rect(x + 2, y - 4, x + 21, y - 1, BLACK)

def chest(p, x, y):
    c = YELLOW
    fill_shaded(p, x, y - 12, x + 19, y, c, lambda xx, yy: 0.15 + 0.5 * ((yy - (y - 12)) / 12))
    p.ell(x, y - 18, x + 19, y - 7, c)
    fill_shaded(p, x + 1, y - 17, x + 18, y - 13, c, lambda xx, yy: 0.1)
    for bx in (x + 3, x + 16):                              # iron bands
        p.rect(bx, y - 17, bx, y, BLACK)
    p.rect(x, y - 12, x + 19, y - 12, BLACK)
    p.rect(x + 8, y - 11, x + 11, y - 7, WHITE + B)          # lock
    p.px(x + 9, y - 9, BLACK); p.px(x + 10, y - 9, BLACK)

def sofa(p, x, y, c=MAGENTA):
    fill_shaded(p, x, y - 22, x + 39, y - 10, c, lambda xx, yy: 0.1 + 0.35 * ((yy - (y - 22)) / 12))
    for bx in range(x + 4, x + 38, 6):                       # buttons
        p.px(bx, y - 17, BLACK)
    p.rect(x + 2, y - 10, x + 37, y - 4, c)
    p.rect(x + 2, y - 10, x + 37, y - 10, BLACK)
    p.rect(x + 20, y - 9, x + 20, y - 4, BLACK)              # two cushions
    p.ell(x - 4, y - 17, x + 5, y - 3, c); p.ell(x + 34, y - 17, x + 43, y - 3, c)
    p.ell(x - 3, y - 17, x + 4, y - 13, c)
    for ax in (x - 4, x + 34):
        p.line([(ax + 2, y - 12), (ax + 7, y - 12)], BLACK)
    p.rect(x + 1, y - 3, x + 3, y, BLACK); p.rect(x + 36, y - 3, x + 38, y, BLACK)

def barrel(p, x, y):
    p.ell(x, y - 19, x + 13, y, YELLOW)
    fill_shaded(p, x + 1, y - 17, x + 12, y - 2, YELLOW, cyl(x + 1, x + 12, 0.35))
    for yy in (y - 15, y - 4):
        p.rect(x + 1, yy, x + 12, yy, BLACK)
    p.ell(x + 2, y - 20, x + 11, y - 17, YELLOW + B)
    p.ell(x + 4, y - 19, x + 9, y - 18, BLACK)

def throne(p, x, y):
    c = RED + B
    p.rect(x, y - 38, x + 17, y - 10, YELLOW + B)            # gilded frame
    fill_shaded(p, x + 3, y - 34, x + 14, y - 12, RED + B, cyl(x + 3, x + 14, 0.4))
    for i in range(3):
        p.poly([(x + 1 + i * 6, y - 38), (x + 3 + i * 6, y - 43), (x + 5 + i * 6, y - 38)], YELLOW + B)
    p.rect(x - 3, y - 15, x + 20, y - 10, YELLOW + B)
    p.rect(x - 3, y - 10, x + 20, y - 10, BLACK)
    p.rect(x + 7, y - 30, x + 10, y - 27, WHITE + B)         # a jewel
    for lx in (x - 1, x + 16):
        p.rect(lx, y - 9, lx + 2, y, YELLOW + B)
    p.ell(x - 4, y - 18, x + 1, y - 13, YELLOW + B); p.ell(x + 16, y - 18, x + 21, y - 13, YELLOW + B)

def piano(p, x, y):
    p.rect(x, y - 30, x + 31, y - 6, BLACK)
    p.rect(x + 1, y - 29, x + 30, y - 29, WHITE)
    p.rect(x + 3, y - 26, x + 28, y - 16, BLACK)
    for i in range(4):                                       # carved panel
        p.rect(x + 5 + i * 6, y - 24, x + 8 + i * 6, y - 18, WHITE)
    p.rect(x + 1, y - 13, x + 30, y - 9, WHITE + B)          # keys
    for k in range(x + 2, x + 30, 2):
        p.px(k, y - 13, BLACK); p.px(k, y - 12, BLACK)
    p.rect(x + 12, y - 32, x + 19, y - 30, WHITE + B)        # music
    p.rect(x + 2, y - 5, x + 3, y, BLACK); p.rect(x + 28, y - 5, x + 29, y, BLACK)

PIECES = {'table': table, 'chair': chair, 'chairL': lambda p, x, y: chair(p, x, y, face=-1), 'armour': armour,
          'clock': clock, 'bookcase': bookcase, 'chest': chest, 'sofa': sofa, 'barrel': barrel,
          'throne': throne, 'piano': piano}

# ------------------------------------------------------------------ mid-floor pieces (whole cells)
def fg_crate(p, x, y):
    p.rect(x, y, x + 23, y + 23, BLACK)
    fill_shaded(p, x + 1, y + 1, x + 22, y + 22, YELLOW, lambda xx, yy: 0.0)
    for yy in (y + 1, y + 8, y + 15, y + 22):               # planks
        p.rect(x + 1, yy, x + 22, yy, BLACK)
    for xx in range(x + 1, x + 23):
        for yy in range(y + 2, y + 22):
            if (xx * 5 + (yy // 7) * 3) % 11 == 0: p.px(xx, yy, BLACK)   # grain
    p.rect(x + 1, y + 1, x + 3, y + 22, YELLOW + B)          # frame
    p.rect(x + 20, y + 1, x + 22, y + 22, YELLOW + B)
    p.line([(x + 4, y + 21), (x + 19, y + 2)], YELLOW + B, 2)
    for (a, b) in ((x + 2, y + 2), (x + 21, y + 2), (x + 2, y + 21), (x + 21, y + 21)):
        p.px(a, b, BLACK)                                      # nails

def fg_barrel(p, x, y):
    p.rect(x, y, x + 15, y + 23, BLACK)
    p.ell(x, y, x + 15, y + 23, YELLOW)
    fill_shaded(p, x + 1, y + 3, x + 14, y + 20, YELLOW, cyl(x + 1, x + 14, 0.35))
    for yy in (y + 5, y + 18):
        p.rect(x + 1, yy, x + 14, yy + 1, BLACK)
    p.ell(x + 2, y, x + 13, y + 4, YELLOW + B)
    p.ell(x + 4, y + 1, x + 11, y + 3, YELLOW)

def fg_chest(p, x, y):
    p.rect(x, y, x + 23, y + 15, BLACK)
    p.ell(x + 1, y, x + 22, y + 9, RED + B)
    fill_shaded(p, x + 1, y + 5, x + 22, y + 14, RED + B, lambda xx, yy: 0.1 + 0.45 * (yy - y - 5) / 9)
    p.rect(x + 1, y + 6, x + 22, y + 6, BLACK)
    for bx in (x + 4, x + 19):
        p.rect(bx, y + 1, bx, y + 14, BLACK)
    p.rect(x + 10, y + 7, x + 13, y + 11, BLACK)
    p.rect(x + 11, y + 8, x + 12, y + 9, RED + B)

def fg_plant(p, x, y):
    p.rect(x, y, x + 15, y + 23, BLACK)
    import random
    rnd = random.Random(x * 3 + y)
    for i in range(9):                                       # leaves
        a = -math.pi / 2 + (i - 4) * 0.35
        r = 6 + rnd.random() * 3
        cx, cy = x + 8 + r * math.cos(a), y + 13 + r * math.sin(a)
        p.ell(cx - 2, cy - 2, cx + 2, cy + 2, GREEN + B)
        p.line([(x + 8, y + 15), (round(cx), round(cy))], GREEN + B)
    for i in range(14):
        xx, yy = x + 2 + rnd.randrange(12), y + 2 + rnd.randrange(12)
        if p.get(xx, yy) == GREEN + B and (xx + yy) % 2: p.px(xx, yy, BLACK)
    p.poly([(x + 2, y + 16), (x + 13, y + 16), (x + 11, y + 23), (x + 4, y + 23)], RED + B)
    fill_shaded(p, x + 3, y + 17, x + 12, y + 22, RED + B, cyl(x + 3, x + 12, 0.3))
    p.rect(x + 2, y + 16, x + 13, y + 16, BLACK)

def fg_drum(p, x, y):
    p.rect(x, y, x + 23, y + 15, BLACK)
    fill_shaded(p, x + 1, y + 3, x + 22, y + 13, CYAN + B, cyl(x + 1, x + 22, 0.35))
    p.ell(x + 1, y, x + 22, y + 5, CYAN + B)
    p.ell(x + 3, y + 1, x + 20, y + 4, WHITE + B) if False else None
    for i in range(0, 20, 5):
        p.line([(x + 2 + i, y + 5), (x + 6 + i, y + 12)], BLACK)
    p.ell(x + 1, y + 11, x + 22, y + 15, CYAN + B)
    p.rect(x + 1, y + 13, x + 22, y + 13, BLACK)

# ---- round 7b: mid-floor pieces drawn in ONE dark ink on the floor's white paper.
# Anything left undrawn is floor colour, so white gaps make the highlights.
def _hl(x, y, t):
    """True = leave a white highlight pixel at strength t (0..1)"""
    return BAYER[y & 3][x & 3] < t * 16

def fg_crate(p, x, y, k=RED):
    for yy in range(y, y + 24):
        for xx in range(x, x + 24):
            edge = xx in (x, x + 23) or yy in (y, y + 23)
            plank = (yy - y) % 8 == 0
            brace = abs((xx - x) - (23 - (yy - y))) <= 1 and 3 <= xx - x <= 20
            frame = xx - x in (1, 2, 21, 22)
            if edge or plank: p.px(xx, yy, k); continue
            if brace: p.px(xx, yy, k); continue
            if frame: 
                if not _hl(xx, yy, 0.25): p.px(xx, yy, k)
                continue
            # boards: mostly wood with grain streaks of light
            if ((xx * 3 + (yy // 8) * 5) % 7) == 0 or _hl(xx, yy, 0.12): continue
            p.px(xx, yy, k)

def fg_barrel(p, x, y, k=RED):
    for yy in range(y, y + 24):
        v = (yy - y - 11.5) / 12
        half = 8 * math.sqrt(max(0, 1 - (v * 0.55) ** 2)) - 0.5
        for xx in range(x, x + 16):
            u = (xx - x - 7.5)
            if abs(u) > half: continue
            hoop = (yy - y) in (4, 5, 18, 19)
            rim = (yy - y) in (0, 23)
            lit = (u + half) / (2 * half)                 # 0 left .. 1 right
            hl = max(0, 0.55 - abs(lit - 0.3) * 2.2)      # a shine left of centre
            if hoop or rim: p.px(xx, yy, k); continue
            if (xx - x) in (4, 11): p.px(xx, yy, k); continue   # staves
            if _hl(xx, yy, hl): continue
            p.px(xx, yy, k)

def fg_chest(p, x, y, k=BLUE):
    for yy in range(y, y + 16):
        for xx in range(x, x + 24):
            dx, dy = xx - x, yy - y
            lid = dy < 6
            if lid:
                # rounded lid
                cu = (dx - 11.5) / 12
                if dy < 5 * (1 - math.sqrt(max(0, 1 - cu * cu))) : continue
            band = dx in (4, 5, 18, 19) or dy in (6, 15) or dx in (0, 23)
            lock = 10 <= dx <= 13 and 8 <= dy <= 11
            if lock:
                if (dx, dy) in ((11, 9), (12, 9), (11, 10), (12, 10)): p.px(xx, yy, k)
                continue
            if band: p.px(xx, yy, k); continue
            t = 0.35 if lid else 0.1
            if _hl(xx, yy, t): continue
            p.px(xx, yy, k)

def fg_plant(p, x, y, k=GREEN, pot=RED):
    import random
    rnd = random.Random(x * 3 + y)
    for i in range(11):
        a = -math.pi / 2 + (i - 5) * 0.3
        r = 6 + rnd.random() * 3.5
        cx, cy = x + 7.5 + r * math.cos(a), y + 15 + r * math.sin(a) * 1.15
        for yy in range(int(cy) - 3, int(cy) + 4):
            for xx in range(int(cx) - 2, int(cx) + 3):
                if (xx - cx) ** 2 / 5 + (yy - cy) ** 2 / 9 <= 1 and y <= yy < y + 16 and x <= xx < x + 16:
                    if (xx + yy * 2) % 7 == 0: continue        # veins
                    p.px(xx, yy, k)
    for yy in range(y + 16, y + 24):
        dy = yy - y - 16
        for xx in range(x + 2 + dy // 3, x + 14 - dy // 3):
            if dy == 1 or (dy > 2 and _hl(xx, yy, 0.3) and xx < x + 7): continue
            p.px(xx, yy, pot)

def fg_drum(p, x, y, k=MAGENTA):
    for yy in range(y, y + 16):
        for xx in range(x, x + 24):
            dx, dy = xx - x, yy - y
            cu = (dx - 11.5) / 12
            top = 2.5 * (1 - math.sqrt(max(0, 1 - cu * cu)))
            if dy < top or dy > 15 - top: continue
            skin = dy < 5 - top and dy > top + 0.5
            if skin:
                if (dx + dy) % 3: continue
                p.px(xx, yy, k); continue
            zig = abs(((dx + 2 * (dy - 5)) % 10) - 5) < 1
            if dy in (5, 13) or zig: p.px(xx, yy, k); continue
            if _hl(xx, yy, 0.2 if dx < 8 else 0.05): continue
            p.px(xx, yy, k)

def fg_barrel(p, x, y, k=RED):
    for yy in range(y, y + 24):
        dy = yy - y
        v = (dy - 11.5) / 11.5
        half = 5.2 + 2.6 * math.cos(v * math.pi / 2)
        for xx in range(x, x + 16):
            u = xx - x - 7.5
            if abs(u) > half: continue
            if dy <= 3:                                   # the lid seen from above
                e = ((u / half) ** 2 + ((dy - 1.8) / 1.9) ** 2)
                if e > 1.25: continue
                if e < 0.55 and (xx + dy) % 2: continue
                p.px(xx, yy, k); continue
            hoop = dy in (6, 7, 17, 18)
            lit = (u + half) / (2 * half)
            if hoop:
                if dy in (6, 17) and 0.15 < lit < 0.45: continue
                p.px(xx, yy, k); continue
            hl = max(0, 0.6 - abs(lit - 0.3) * 2.4)
            if abs(u) > half - 1: p.px(xx, yy, k); continue
            if _hl(xx, yy, hl): continue
            if int(lit * 6) != int((lit + 0.5 / half) * 6) and dy % 3 == 0: continue
            p.px(xx, yy, k)

def fg_crate(p, x, y, k=RED):
    for yy in range(y, y + 24):
        for xx in range(x, x + 24):
            dx, dy = xx - x, yy - y
            if dx in (0, 23) or dy in (0, 23): p.px(xx, yy, k); continue
            frame = dx <= 3 or dx >= 20 or dy <= 3 or dy >= 20
            brace = abs(dx - (23 - dy)) <= 1
            if frame or brace:
                if (dx, dy) in ((2, 2), (21, 2), (2, 21), (21, 21)): p.px(xx, yy, k); continue
                if dx in (3, 20) or dy in (3, 20): p.px(xx, yy, k); continue   # inner edge
                if brace and abs(dx - (23 - dy)) == 1 and not frame: p.px(xx, yy, k); continue
                continue                                    # light wood
            if dy % 6 == 2: continue                        # gaps between boards
            if (dx * 7 + dy * 3) % 13 == 0: continue        # grain
            p.px(xx, yy, k)
