# Round 7: better space and alien-base scenery, plus detail on outdoor objects.
import random, math
from zxpic import *
import scenes
from scenes2 import on, BAYER

SPACE_SEED = 77          # every space scene shares one backdrop (stored once)

def shade_ellipse(p, x0, y0, x1, y1, c, dark=BLACK, light=None, lx=0.3, ly=0.3):
    """an ellipse lit from the upper left: black dither towards the lower right"""
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            u, v = (x - cx) / rx, (y - cy) / ry
            r = u * u + v * v
            if r > 1: continue
            d = math.hypot(u - (lx * 2 - 1) * 0.6, v - (ly * 2 - 1) * 0.6)
            t = max(0, (d - 0.55) * 0.9)
            if light is not None and d < 0.28 and on(x, y, 0.5): p.px(x, y, light); continue
            p.px(x, y, dark if on(x, y, t) else c)

def stars(p, seed, n=80, ymax=136):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.randrange(1, 255), rnd.randrange(1, ymax - 1)
        if p.get(x, y) == BLACK:
            p.px(x, y, WHITE + B)
            if i % 11 == 0:                                   # a few bright twinkly ones
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if p.get(x + dx, y + dy) == BLACK: p.px(x + dx, y + dy, WHITE + B)

def space_base(seed):
    p = Pic(bg=BLACK)
    # a ringed planet in the sky
    shade_ellipse(p, 172, 6, 218, 40, MAGENTA, light=WHITE + B if False else None)
    for a in range(0, 360, 2):
        r = math.radians(a)
        x, y = 195 + 34 * math.cos(r), 24 + 6 * math.sin(r)
        if math.sin(r) > 0 or not (172 < x < 218 and 8 < y < 38):
            p.px(round(x), round(y), MAGENTA + B if False else MAGENTA)
    # mountains: lit on the left, dither shadow on the right slopes
    ys = scenes2_hill(seed, 78, 10)
    for x in range(256):
        top = int(ys[x])
        slope = ys[min(255, x + 2)] - ys[max(0, x - 2)]
        for y in range(top, 104):
            t = 0.0
            if slope < -0.5: t = 0.3                        # facing away from the light
            p.px(x, y, BLACK if on(x, y, t) else RED)
        p.px(x, top, RED + B if slope > 0.3 else RED)
    _ground(p, seed)
    stars(p, seed, ymax=100)
    return p

def scenes2_hill(seed, y0, amp):
    rnd = random.Random(seed)
    ph = rnd.random() * 6
    return [y0 + amp * math.sin(x / 30.0 + ph) + amp * 0.6 * math.sin(x / 11.0 + ph * 2) for x in range(256)]

def base(seed, door_l=True, door_r=True):
    p = Pic(bg=BLUE)
    for x in range(0, 256, 32):                             # bevelled wall panels
        p.rect(x, 6, x + 31, 99, BLUE)
        p.rect(x + 1, 8, x + 1, 97, CYAN)                    # lit left edge
        p.rect(x + 1, 8, x + 30, 8, CYAN)
        p.rect(x + 30, 8, x + 30, 97, BLACK)                  # shadowed right edge
        p.rect(x + 1, 97, x + 30, 97, BLACK)
        for yy in range(10, 96, 2):                          # a sheen line down each panel
            p.px(x + 4, yy, CYAN)
        for (rx, ry) in ((x + 4, 11), (x + 27, 11), (x + 4, 94), (x + 27, 94)):
            p.px(rx, ry, CYAN + B)                           # rivets
        p.ell(x + 12, 14, x + 19, 21, CYAN + B)              # lights
        p.ell(x + 14, 15, x + 16, 17, WHITE + B)
    # a pipe along the top
    p.rect(0, 0, 255, 5, CYAN)
    p.rect(0, 1, 255, 1, CYAN + B)
    p.rect(0, 5, 255, 5, BLACK)
    for x in range(8, 256, 32): p.rect(x, 0, x + 3, 5, WHITE)
    # skirting and a metal floor in perspective
    p.rect(0, 98, 255, 103, CYAN + B)
    p.rect(0, 103, 255, 103, BLACK)
    for y in range(104, 136):
        for x in range(256):
            p.px(x, y, WHITE)
    for k in range(-12, 13):                                 # plates converge to the back
        x0 = 128 + k * 24
        p.line([(128 + k * 14, 104), (x0, 135)], BLACK)
    for y in (108, 114, 122, 133):
        p.line([(0, y), (255, y)], BLACK)
    return p

def mill():
    p = scenes.sky_hills(seed=21)
    scenes.clouds(p, 4, 2)
    scenes.snow(p, 2)
    # tower: white boards, shaded on the right, a stone base
    for y in range(30, 105):
        f = (y - 30) / 74
        xl, xr = 112 - 16 * f, 152 + 16 * f
        for x in range(int(xl), int(xr) + 1):
            u = (x - xl) / max(1, xr - xl)
            c = WHITE + B
            if u > 0.7 and on(x, y, (u - 0.7) * 1.6): c = BLACK
            if y % 6 == 0 and u > 0.05: c = BLACK if (x + y) % 3 == 0 else c
            p.px(x, y, c)
        p.px(int(xl), y, BLACK); p.px(int(xr), y, BLACK)
    for y in range(92, 105, 4):                              # stones at the foot
        for x in range(98 + (y % 8), 168, 8):
            p.rect(x, y, x, y + 3, BLACK)
        p.line([(97, y), (168, y)], BLACK)
    p.poly([(104, 34), (132, 8), (160, 34)], RED, outline=BLACK)     # cap with shingles
    for y in range(14, 34, 4):
        for x in range(104, 161):
            if p.get(x, y) == RED and (x // 3 + y // 4) % 2: p.px(x, y, BLACK)
    p.rect(120, 74, 144, 104, BLACK)                         # door with a stone arch
    p.ell(120, 64, 144, 84, BLACK)
    p.rect(124, 44, 140, 56, CYAN, outline=BLACK)            # window with a cross
    p.line([(132, 44), (132, 56)], BLACK); p.line([(124, 50), (140, 50)], BLACK)
    # sails: a lattice frame on each arm
    cx, cy = 132, 30
    for a in (0.5, 0.5 + math.pi / 2, 0.5 + math.pi, 0.5 + 3 * math.pi / 2):
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa * 11, ca * 11
        x0, y0 = cx + 12 * ca, cy + 12 * sa
        x1, y1 = cx + 62 * ca, cy + 62 * sa
        p.poly([(x0, y0), (x1, y1), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)], YELLOW, outline=BLACK)
        for t in range(1, 9):                                # cross bars
            bx, by = x0 + (x1 - x0) * t / 9, y0 + (y1 - y0) * t / 9
            p.line([(bx, by), (bx + nx, by + ny)], BLACK)
        p.line([(x0 + nx / 2, y0 + ny / 2), (x1 + nx / 2, y1 + ny / 2)], BLACK)
        p.line([(cx, cy), (x1, y1)], BLACK, 3)
    p.ell(cx - 4, cy - 4, cx + 4, cy + 4, BLACK)
    p.ell(cx - 2, cy - 2, cx + 2, cy + 2, YELLOW + B)
    scenes.ground(p, 104)
    return p

def dome(p, x0, y0, x1, y1, c=YELLOW):
    shade_ellipse(p, x0, y0, x1, y1, c, lx=0.25, ly=0.2)
    p.d.ellipse([x0, y0, x1, y1], outline=BLACK)

def space4():
    p = space_base(SPACE_SEED)
    # our little rocket ship, landed: shaded hull, fins and a porthole
    for y in range(20, 101):
        f = (y - 20) / 80
        xl, xr = 76 - 16 * f, 76 + 16 * f
        for x in range(int(xl), int(xr) + 1):
            u = (x - xl) / max(1, xr - xl)
            p.px(x, y, BLACK if u > 0.62 and on(x, y, (u - 0.62) * 1.8) else WHITE + B)
    p.line([(76, 20), (60, 100)], BLACK); p.line([(76, 20), (92, 100)], BLACK)
    p.poly([(48, 104), (60, 80), (60, 104)], RED + B, outline=BLACK)
    p.poly([(104, 104), (92, 80), (92, 104)], RED + B, outline=BLACK)
    p.poly([(70, 104), (76, 86), (82, 104)], RED + B, outline=BLACK)
    p.ell(69, 47, 83, 61, BLACK); p.ell(71, 49, 81, 59, CYAN + B); p.px(73, 51, WHITE + B); p.px(74, 51, WHITE + B)
    p.text4(67, 76, "WORM", BLACK)
    p.text4(69, 84, "ONE", BLACK)
    for y in range(101, 104): p.line([(66 + (y - 101) * 2, y), (86 - (y - 101) * 2, y)], YELLOW + B)   # exhaust glow
    return p

def space1():
    p = space_base(SPACE_SEED)
    for (x, y, w, h) in [(30, 70, 40, 34), (180, 60, 50, 44), (110, 84, 24, 20)]:
        dome(p, x, y, x + w, y + h * 2)
    for y in range(104, 136):                                # repaint the ground the domes ran into
        for x in range(256):
            if p.get(x, y) in (YELLOW, BLACK) and y > 104: pass
    p.rect(0, 104, 255, 104, BLACK)
    _ground(p, SPACE_SEED)
    return p

def _ground(p, seed):
    for y in range(105, 136):
        for x in range(256):
            c = MAGENTA + B
            if (x + 2 * (y // 3)) % 16 == 0 and y % 3 == 0: c = BLACK
            p.px(x, y, c)
    rnd = random.Random(seed)
    for i in range(9):
        x, y = rnd.randrange(240), rnd.randrange(110, 128)
        w = 14 + rnd.randrange(12); h = w // 3
        cx, cy = x + w / 2, y + h / 2
        for yy in range(y, y + h + 1):
            for xx in range(x, x + w + 1):
                u, v = (xx - cx) / (w / 2), (yy - cy) / (h / 2)
                r = u * u + v * v
                if r > 1: continue
                if r > 0.7 and v < 0.2: p.px(xx, yy, BLACK)          # the far rim in shadow
                elif v < 0.3 and on(xx, yy, 0.5): p.px(xx, yy, BLACK)  # the hollow
                elif r > 0.75 and v > 0.3: p.px(xx, yy, WHITE + B)    # the lit near rim
                else: p.px(xx, yy, MAGENTA + B)

def space2(open_door=False):
    p = space_base(SPACE_SEED)
    dome(p, 120, 30, 260, 160)
    p.ell(154, 50, 214, 106, BLACK)
    if not open_door:
        p.ell(158, 54, 210, 102, CYAN, outline=BLACK)
        for a in range(0, 360, 45):
            r = math.radians(a)
            p.line([(184, 78), (184 + 24 * math.cos(r), 78 + 24 * math.sin(r))], BLACK)
        for y in range(56, 101):                                 # a shine on the door
            for x in range(162, 182):
                if p.get(x, y) == CYAN and on(x, y, 0.3) and (x - 170) ** 2 + (y - 66) ** 2 < 70: p.px(x, y, WHITE)
        p.ell(178, 72, 190, 84, RED + B, outline=BLACK)
    p.rect(0, 104, 255, 104, BLACK)
    _ground(p, SPACE_SEED)
    p.ell(38, 110, 90, 128, BLACK)
    p.ell(40, 112, 88, 126, RED + B, outline=BLACK)
    p.ell(48, 115, 80, 123, BLACK)
    p.sign(40, 128, "SAFETY HOLE", WHITE + B, MAGENTA)
    return p

def space3():
    p = space_base(SPACE_SEED)
    dome(p, 150, 60, 230, 140)
    p.rect(0, 104, 255, 104, BLACK)
    _ground(p, SPACE_SEED)
    # control post: a pole with a little screen
    p.rect(36, 60, 40, 103, WHITE); p.rect(39, 60, 40, 103, BLACK)
    p.rect(22, 48, 54, 63, BLACK)
    p.rect(24, 50, 52, 61, CYAN + B)
    for x in range(26, 51, 3): p.px(x, 55 + (x % 4) - 2, BLACK)
    p.ell(44, 40, 48, 44, RED + B); p.line([(46, 44), (46, 48)], BLACK)
    return p

def snowman(p, x, y):
    """x, y = bottom centre"""
    p.ell(x - 20, y - 34, x + 20, y, WHITE + B); p.ell(x - 12, y - 56, x + 12, y - 32, WHITE + B)
    p.d.ellipse([x - 20, y - 34, x + 20, y], outline=BLACK); p.d.ellipse([x - 12, y - 56, x + 12, y - 32], outline=BLACK)
    p.rect(x - 10, y - 64, x + 10, y - 55, BLACK); p.rect(x - 14, y - 56, x + 14, y - 54, BLACK)   # top hat
    p.rect(x - 10, y - 58, x + 10, y - 57, RED + B)
    p.px(x - 5, y - 47, BLACK); p.px(x + 4, y - 47, BLACK)
    p.poly([(x, y - 44), (x + 9, y - 42), (x, y - 41)], RED + B)                                  # carrot
    for k in range(5): p.px(x - 6 + k * 3, y - 37 + (1 if k in (0, 4) else 2), BLACK)            # smile
    for k in range(3): p.ell(x - 1, y - 28 + k * 8, x + 1, y - 26 + k * 8, BLACK)                # buttons
    p.rect(x - 13, y - 33, x + 13, y - 30, RED + B)                                                # scarf
    p.rect(x + 6, y - 30, x + 10, y - 20, RED + B)
    p.line([(x - 18, y - 26), (x - 30, y - 38)], BLACK); p.line([(x + 18, y - 26), (x + 30, y - 36)], BLACK)

def hills6():
    p = scenes.sky_hills(seed=31, y_far=40, y_near=64)
    scenes.clouds(p, 8, 3)
    scenes.snow(p, 6)
    scenes.ground(p, 104)
    snowman(p, 50, 103)
    # signpost: wooden arms with grain
    p.rect(197, 50, 201, 103, YELLOW); p.rect(200, 50, 201, 103, BLACK)
    for (pts, txt, tx, ty) in (([(176, 50), (236, 50), (246, 57), (236, 64), (176, 64)], "WOODSTOCK", 180, 53),
                               ([(168, 70), (226, 70), (226, 84), (168, 84), (158, 77)], "<THE MILL", 172, 73)):
        p.poly(pts, WHITE + B, outline=BLACK)
        p.text4(tx, ty, txt, BLUE)
    for x in (182, 220): p.px(x, 51, BLACK); p.px(x + 3, 83, BLACK)
    return p

def xmas_tree(p, x, y):
    """x = centre, y = foot"""
    for i, (w, ty) in enumerate([(8, y - 58), (13, y - 46), (18, y - 32), (23, y - 18)]):
        for yy in range(ty, ty + 18):
            hw = w * (yy - ty) / 18
            for xx in range(int(x - hw), int(x + hw) + 1):
                u = (xx - x + hw) / max(1, 2 * hw)
                c = GREEN
                if yy - ty < 3 and on(xx, yy, 0.6): c = WHITE + B                 # snow on each tier
                elif u > 0.65 and on(xx, yy, (u - 0.65) * 1.5): c = BLACK
                p.px(xx, yy, c)
    p.rect(x - 3, y - 2, x + 3, y + 8, RED); p.rect(x + 1, y - 2, x + 3, y + 8, BLACK)
    for (dx, dy, c) in ((-4, -48, YELLOW + B), (5, -40, RED + B), (-9, -30, CYAN + B), (8, -24, YELLOW + B),
                        (-14, -12, RED + B), (12, -8, CYAN + B), (0, -20, MAGENTA + B)):
        p.px(x + dx, y + dy, c); p.px(x + dx + 1, y + dy, c)
    p.poly([(x, y - 66), (x + 3, y - 60), (x - 3, y - 60)], YELLOW + B)        # star

def hills7():
    p = scenes.sky_hills(seed=41, y_far=36, y_near=56)
    scenes.clouds(p, 10, 2)
    scenes.snow(p, 9)
    scenes.ground(p, 104)
    # frozen pond: ice with reflections and a snowy bank
    cx, cy, rx, ry = 130, 89, 90, 15
    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            u, v = (x - cx) / rx, (y - cy) / ry
            r = u * u + v * v
            if r > 1.15: continue
            if r > 1: c = WHITE + B
            elif (x - y * 3) % 23 in (0, 1) and abs(v) < 0.6: c = WHITE + B      # streaks on the ice
            else: c = CYAN + B
            p.px(x, y, c)
    p.d.ellipse([cx - rx - 2, cy - ry - 2, cx + rx + 2, cy + ry + 2], outline=BLACK)
    xmas_tree(p, 232, 70)
    return p

def falls():
    p = scenes.sky_hills(seed=51, y_far=30, y_near=50)
    scenes.clouds(p, 12, 2)
    scenes.ground(p, 104)
    # the cliff: layered rock, lit from the left
    for y in range(10, 136):
        xl = 150 + (136 - y) * 20 / 116
        for x in range(int(xl), 256):
            band = (y + (x // 9) * 3) % 12
            c = RED
            if band == 0: c = BLACK
            elif band < 3 and on(x, y, 0.5): c = YELLOW
            elif x < xl + 4: c = YELLOW
            p.px(x, y, c)
    # the waterfall: streaks and foam
    for y in range(14, 136):
        for x in range(196, 223):
            c = BLUE + B
            if ((x * 3 + y) % 7 == 0) or ((x + y * 2) % 11 == 0): c = WHITE + B
            p.px(x, y, c)
        p.px(196, y, BLACK); p.px(222, y, BLACK)
    # the plunge pool
    for y in range(104, 136):
        for x in range(150, 256):
            c = BLUE + B
            if (x + (y // 2) * 5) % 13 < 3 and y % 2 == 0: c = WHITE + B
            if y < 112 and 190 < x < 230 and on(x, y, 0.7): c = WHITE + B          # foam
            p.px(x, y, c)
    return p

def beach(boat=False):
    p = Pic(bg=CYAN + B)
    from scenes2 import haze
    haze(p, 10, 44)
    scenes.clouds(p, 14, 3)
    for y in range(44, 104):                                 # sea: darker far away, wave crests
        for x in range(256):
            c = BLUE + B
            if y < 60 and on(x, y, 0.35 - (y - 44) / 50): c = BLUE
            if (x + (y * 7) % 24) % 24 < 8 and y % 9 == 5: c = WHITE + B
            p.px(x, y, c)
    # castle island on the horizon
    p.ell(170, 36, 250, 56, YELLOW)
    for y in range(4, 45):
        for x in range(180, 241):
            if (190 <= x <= 230 and y >= 14) or (180 <= x <= 190) or (230 <= x <= 240):
                p.px(x, y, BLACK if (y % 5 == 0 or (x + (y // 5) * 4) % 8 == 0) and on(x, y, 0.6) else WHITE)
    for x in range(190, 231, 8): p.rect(x, 10, x + 4, 14, WHITE, outline=BLACK)
    p.rect(204, 30, 216, 44, BLACK)
    # sand: ripples and shells
    for y in range(104, 136):
        for x in range(256):
            c = YELLOW + B
            if (x + (y // 4) * 6) % 16 == 0 and y % 4 == 1: c = YELLOW
            if y < 107 and on(x, y, 0.6): c = WHITE + B                         # wet edge
            p.px(x, y, c)
    p.poly([(0, 104), (60, 96), (120, 104)], YELLOW + B)
    rnd = random.Random(3)
    for i in range(8):
        x, y = rnd.randrange(10, 240), rnd.randrange(110, 132)
        p.ell(x, y, x + 3, y + 2, WHITE + B)
    p.rect(30, 112, 40, 124, RED + B); p.rect(29, 112, 41, 113, BLACK); p.rect(38, 114, 40, 124, BLACK)
    p.line([(48, 106), (56, 126)], BLACK, 2); p.rect(53, 124, 59, 130, BLACK)
    if boat:
        p.poly([(120, 80), (216, 80), (204, 100), (132, 100)], RED, outline=BLACK)
        for y in range(84, 100, 4): p.line([(124 + (y - 80) // 2, y), (212 - (y - 80) // 2, y)], BLACK)
        p.rect(166, 40, 168, 80, BLACK)
        p.poly([(170, 42), (170, 76), (204, 76)], WHITE + B, outline=BLACK)
        p.text4(140, 88, "HEADCASE II", WHITE + B)
    return p

def island():
    p = Pic(bg=CYAN + B)
    from scenes2 import haze
    haze(p, 20, 64)
    scenes.clouds(p, 16, 2)
    for y in range(64, 104):
        for x in range(256):
            p.px(x, y, WHITE + B if (x + (y * 7) % 24) % 24 < 6 and y % 7 == 3 else BLUE + B)
    # castle wall: staggered stone blocks, shaded at the bottom of each course
    for y in range(8, 104):
        for x in range(24, 233):
            row = (y - 8) // 10
            off = 0 if row % 2 else 8
            c = WHITE
            if (y - 8) % 10 == 0 or (x - 24 + off) % 16 == 0: c = BLACK
            elif (y - 8) % 10 >= 7 and on(x, y, 0.4): c = BLACK
            p.px(x, y, c)
    for x in range(24, 232, 16): p.rect(x, 2, x + 8, 8, WHITE, outline=BLACK)
    p.rect(104, 40, 152, 103, BLACK)
    p.ell(104, 24, 152, 56, BLACK)
    for x in range(110, 150, 6): p.line([(x, 34), (x, 103)], YELLOW)   # portcullis
    for y in range(44, 103, 8): p.line([(106, y), (150, y)], YELLOW)
    p.rect(40, 30, 56, 50, BLACK); p.rect(200, 30, 216, 50, BLACK)
    p.ell(40, 24, 56, 36, BLACK); p.ell(200, 24, 216, 36, BLACK)
    p.rect(66, 10, 190, 18, WHITE)
    p.text4(72, 12, "CASTLE WORMWOOD", RED)
    # rocky shore
    for y in range(104, 136):
        for x in range(256):
            p.px(x, y, YELLOW if not ((x + y * 3) % 11 == 0) else BLACK)
    rnd = random.Random(8)
    for i in range(26):
        x, y = rnd.randrange(250), rnd.randrange(108, 132)
        p.ell(x, y, x + 9, y + 5, WHITE, outline=BLACK)
        p.px(x + 2, y + 1, WHITE + B if False else WHITE)
    return p

def tunnel():
    p = scenes.sky_hills(seed=11, y_far=30, y_near=40)
    scenes.clouds(p, 9, 2)
    # big hill with a brick tunnel mouth
    shade_ellipse(p, 60, 20, 300, 180, GREEN, lx=0.3, ly=0.2)
    p.d.ellipse([60, 20, 300, 180], outline=BLACK)
    for y in range(40, 104):
        for x in range(108, 193):
            u, v = (x - 150) / 42, (y - 82) / 42
            if u * u + v * v <= 1 or (y >= 82 and 108 <= x <= 192):
                c = RED
                rowi = (y - 40) // 6
                if (y - 40) % 6 == 0 or (x + (rowi % 2) * 6) % 12 == 0: c = BLACK
                p.px(x, y, c)
    p.ell(122, 52, 178, 120, BLACK)
    p.rect(122, 82, 178, 103, BLACK)
    scenes.ground(p, 104)
    p.rect(0, 96, 255, 103, BLACK)
    for x in range(0, 256, 8): p.rect(x, 97, x + 4, 102, RED)
    p.line([(0, 98), (255, 98)], WHITE + B); p.line([(0, 101), (255, 101)], WHITE + B)
    p.rect(20, 40, 22, 88, BLACK)
    p.rect(0, 24, 63, 39, WHITE + B)
    p.text4(10, 24, "DANGER! NO", RED)
    p.text4(18, 32, "WORMS", RED)
    return p

def isp_entrance():
    """the airlock Wormwood comes in by: a heavy round hatch, open onto the planet"""
    p = base(4)
    p.rect(0, 24, 71, 103, BLACK)                                  # a dark alcove (whole cells)
    p.rect(0, 24, 71, 24, CYAN)
    p.ell(4, 28, 66, 103, WHITE)                                   # outer ring, lit top left
    for y in range(28, 104):
        for x in range(4, 67):
            if p.get(x, y) == WHITE:
                t = ((x - 35) + (y - 66) * 0.9) / 50.0 + 0.1
                if on(x, y, max(0, min(1, t))): p.px(x, y, BLACK)
    p.ell(11, 36, 59, 96, BLACK)
    for a in range(0, 360, 30):                                    # bolts round the ring
        r = math.radians(a)
        bx, by = int(35 + 27.5 * math.cos(r)), int(66 + 34 * math.sin(r))
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): p.px(bx + dx, by + dy, BLACK)
    rnd = random.Random(9)
    for i in range(26):                                            # outside: stars and red rocks
        x, y = rnd.randrange(14, 57), rnd.randrange(40, 80)
        if ((x - 35) / 22.0) ** 2 + ((y - 66) / 28.0) ** 2 < 0.9: p.px(x, y, WHITE + B)
    for y in range(70, 95):
        for x in range(12, 59):
            if ((x - 35) / 23.0) ** 2 + ((y - 66) / 29.0) ** 2 > 1: continue
            h = 82 - 4 * math.sin(x / 6.0) - 3 * math.sin(x / 2.5 + 1)
            if y > h: p.px(x, y, RED if (y < h + 2 or on(x, y, 0.35 + (y - h) / 30.0)) else BLACK)
    p.sign(88, 16, "WELCOME TO PLANET ZYP", YELLOW + B)
    p.sign(88, 24, "PLEASE WIPE YOUR FEET", WHITE + B)
    p.rect(80, 112, 143, 127, RED)                                 # the mat, on whole cells
    p.text4(102, 118, "WIPE", WHITE)
    return p

def install():
    scenes.stars = stars
    scenes.space_base = space_base
    scenes.base = base
    scenes.isp_entrance = isp_entrance
    scenes.mill = mill
    scenes.space1, scenes.space2, scenes.space3, scenes.space4 = space1, space2, space3, space4
    scenes.hills6, scenes.hills7, scenes.falls, scenes.beach, scenes.island, scenes.tunnel = hills6, hills7, falls, beach, island, tunnel
