import random, math
from zxpic import *

def sky_hills(sky=CYAN+B, far=GREEN, near=GREEN+B, seed=1, y_far=50, y_near=70):
    p = Pic(bg=sky)
    p.hills(y_far, 8, far, seed, outline=BLACK)
    p.hills(y_near, 6, near, seed + 7, outline=BLACK)
    return p

def ground(p, y0=104, c1=GREEN, c2=GREEN+B, path=None):
    p.rect(0, y0, 255, 135, c2)
    rnd = random.Random(y0)
    for i in range(500):
        x, y = rnd.randrange(256), rnd.randrange(y0 + 2, 136)
        p.px(x, y, c1)
        p.px(x, y - 1, c1)
    p.line([(0, y0), (255, y0)], BLACK)
    if path:
        p.rect(0, y0 + 10, 255, y0 + 22, path)

def clouds(p, seed, n=3, c=WHITE+B):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.randrange(10, 220), rnd.randrange(4, 30)
        for k in range(4):
            p.ell(x + k * 9, y + (k % 2) * 3, x + k * 9 + 16, y + 10 + (k % 2) * 3, c)

def snow(p, seed, n=60, ymax=100):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.randrange(256), rnd.randrange(ymax)
        if p.get(x, y) in (CYAN + B, BLUE, BLACK, BLUE + B):
            p.px(x, y, WHITE + B)

# ---------------------------------------------------------------- outdoor
def station(train=False):
    p = sky_hills(seed=3)
    clouds(p, 5)
    # platform
    ground(p, 104)
    p.rect(0, 92, 255, 103, WHITE)          # platform edge stones
    for x in range(0, 256, 16):
        p.line([(x, 92), (x, 103)], BLACK)
    p.line([(0, 92), (255, 92)], BLACK)
    # rails behind platform at y 84..91
    p.rect(0, 80, 255, 91, BLACK)
    for x in range(0, 256, 8):
        p.rect(x, 82, x + 4, 90, RED)
    p.line([(0, 83), (255, 83)], WHITE + B)
    p.line([(0, 88), (255, 88)], WHITE + B)
    # station sign on two posts
    p.rect(150, 30, 152, 78, BLACK); p.rect(218, 30, 220, 78, BLACK)
    p.rect(136, 16, 239, 39, WHITE + B)
    p.text4(158, 20, "SCRUBS JUNCTION", RED)
    p.text4(150, 28, "Trains every 5 mins", BLUE)
    # bench
    p.rect(24, 64, 72, 68, YELLOW); p.rect(24, 72, 72, 75, YELLOW)
    p.rect(28, 68, 30, 79, BLACK); p.rect(66, 68, 68, 79, BLACK)
    if train:
        # steam engine + carriages on the track
        p.rect(8, 44, 120, 83, RED, outline=BLACK)          # carriage
        for x in range(16, 112, 24):
            p.rect(x, 50, x + 16, 64, CYAN + B, outline=BLACK)
        p.rect(128, 52, 220, 83, GREEN, outline=BLACK)      # boiler
        p.rect(196, 36, 236, 83, GREEN, outline=BLACK)      # cab
        p.rect(204, 42, 228, 56, CYAN + B, outline=BLACK)
        p.rect(140, 30, 152, 52, BLACK)                     # chimney
        for i, (x, y) in enumerate([(132, 20), (120, 10), (100, 4)]):
            p.ell(x, y, x + 18 + i * 4, y + 10 + i, WHITE + B)
        for x in (24, 64, 104, 144, 184, 220):
            p.ell(x - 9, 72, x + 9, 90, BLACK)
            p.ell(x - 4, 77, x + 4, 85, RED)
    return p

def tunnel():
    p = sky_hills(seed=11, y_far=30, y_near=40)
    clouds(p, 9, 2)
    # big hill with tunnel mouth
    p.ell(60, 20, 300, 180, GREEN, outline=BLACK)
    p.ell(110, 40, 190, 120, RED, outline=BLACK)            # brick arch
    p.ell(122, 52, 178, 120, BLACK)
    p.rect(110, 80, 190, 103, BLACK)
    for y in range(44, 100, 6):
        for x in range(108, 192, 12):
            if p.get(x, y) == RED:
                p.line([(x, y), (x + 8, y)], BLACK)
    ground(p, 104)
    p.rect(0, 96, 255, 103, BLACK)
    for x in range(0, 256, 8): p.rect(x, 97, x + 4, 102, RED)
    p.line([(0, 98), (255, 98)], WHITE + B); p.line([(0, 101), (255, 101)], WHITE + B)
    p.rect(20, 40, 22, 88, BLACK)
    p.rect(0, 24, 63, 39, WHITE + B)
    p.text4(10, 24, "DANGER! NO", RED)
    p.text4(18, 32, "WORMS", RED)
    return p

def mill():
    p = sky_hills(seed=21)
    clouds(p, 4, 2)
    snow(p, 2)
    # windmill tower
    p.poly([(96, 104), (112, 30), (152, 30), (168, 104)], WHITE + B, outline=BLACK)
    p.poly([(104, 34), (132, 10), (160, 34)], RED, outline=BLACK)
    for y in range(40, 100, 10):
        p.line([(108, y), (156, y)], BLACK) if y % 20 == 0 else None
    p.rect(120, 72, 144, 103, BLACK)                       # door
    p.ell(120, 64, 144, 80, BLACK)
    p.rect(124, 44, 140, 56, CYAN, outline=BLACK)          # window
    # sails
    cx, cy = 132, 30
    for a in (0.5, 0.5 + math.pi / 2, 0.5 + math.pi, 0.5 + 3 * math.pi / 2):
        x1, y1 = cx + 60 * math.cos(a), cy + 60 * math.sin(a)
        p.line([(cx, cy), (x1, y1)], BLACK, 3)
        nx, ny = -math.sin(a) * 10, math.cos(a) * 10
        p.poly([(cx + 12 * math.cos(a), cy + 12 * math.sin(a)), (x1, y1), (x1 + nx, y1 + ny),
                (cx + 12 * math.cos(a) + nx, cy + 12 * math.sin(a) + ny)], YELLOW, outline=BLACK)
    ground(p, 104)
    pass
    return p

def mill_inside():
    p = Pic(bg=YELLOW)
    # wooden planks wall
    for x in range(0, 256, 16):
        p.line([(x, 0), (x, 103)], RED)
    p.rect(0, 0, 255, 6, RED)
    # floor
    p.rect(0, 104, 255, 135, RED)
    for y in range(108, 136, 8): p.line([(0, y), (255, y)], BLACK)
    # HI FI stack in the middle
    p.rect(96, 34, 160, 103, BLACK)
    p.rect(100, 38, 156, 50, WHITE, outline=BLACK)          # record deck
    p.ell(112, 40, 136, 48, BLACK)
    p.rect(100, 54, 156, 66, WHITE, outline=BLACK)          # amp
    for x in range(104, 156, 8): p.ell(x, 57, x + 5, 62, RED + B)
    p.rect(100, 70, 156, 82, WHITE, outline=BLACK)          # tape
    p.rect(108, 73, 124, 79, BLACK); p.rect(132, 73, 148, 79, BLACK)
    p.text4(112, 86, "HI-FI", YELLOW + B)
    # speakers
    for x in (52, 172):
        p.rect(x, 40, x + 32, 103, BLACK)
        p.ell(x + 6, 46, x + 26, 66, WHITE); p.ell(x + 12, 52, x + 20, 60, BLACK)
        p.ell(x + 4, 70, x + 28, 98, WHITE); p.ell(x + 12, 78, x + 20, 90, BLACK)
    # music notes
    for (x, y) in [(20, 20), (40, 12), (210, 16), (232, 26)]:
        p.ell(x, y + 8, x + 6, y + 12, MAGENTA + B); p.line([(x + 6, y), (x + 6, y + 10)], MAGENTA + B)
    # exit door right
    p.rect(228, 56, 252, 103, BLACK)
    return p

def hills6():
    p = sky_hills(seed=31, y_far=40, y_near=64)
    clouds(p, 8, 3)
    snow(p, 6)
    # snowman
    p.ell(30, 70, 70, 103, WHITE + B, outline=BLACK)
    p.ell(38, 48, 62, 72, WHITE + B, outline=BLACK)
    p.rect(40, 40, 60, 49, BLACK); p.rect(36, 48, 64, 50, BLACK)
    p.px(45, 57, BLACK); p.px(54, 57, BLACK); p.line([(49, 61), (56, 62)], RED + B)
    # signpost
    p.rect(198, 50, 200, 103, BLACK)
    p.poly([(176, 50), (236, 50), (246, 57), (236, 64), (176, 64)], WHITE + B, outline=BLACK)
    p.text4(180, 53, "WOODSTOCK", BLUE)
    p.poly([(168, 70), (226, 70), (226, 84), (168, 84), (158, 77)], WHITE + B, outline=BLACK)
    p.text4(172, 73, "<THE MILL", BLUE)
    ground(p, 104)
    return p

def hills7():
    p = sky_hills(seed=41, y_far=36, y_near=56)
    clouds(p, 10, 2)
    snow(p, 9)
    # frozen pond
    ground(p, 104)
    p.ell(40, 74, 220, 103, CYAN + B, outline=BLACK)
    p.line([(70, 86), (110, 92)], WHITE + B); p.line([(140, 82), (190, 90)], WHITE + B)
    # christmas tree
    for i, (w, y) in enumerate([(10, 20), (16, 34), (22, 48)]):
        p.poly([(236, y - 14), (236 - w, y + 8), (236 + w, y + 8)], GREEN, outline=BLACK)
    p.rect(232, 56, 240, 70, RED)
    for (x, y) in [(230, 30), (240, 40), (228, 48), (242, 52)]: p.px(x, y, YELLOW + B)
    return p

def falls():
    p = sky_hills(seed=51, y_far=30, y_near=50)
    clouds(p, 12, 2)
    # cliff on the right with waterfall
    p.poly([(150, 136), (170, 20), (256, 10), (256, 136)], RED, outline=BLACK)
    for y in range(30, 130, 12):
        p.line([(176, y), (250, y + 6)], BLACK)
    p.rect(196, 14, 222, 135, BLUE + B)
    for y in range(16, 135, 6):
        p.line([(198 + (y % 12) // 3, y), (202 + (y % 12) // 3, y + 4)], WHITE + B)
        p.line([(212 - (y % 12) // 3, y + 2), (216 - (y % 12) // 3, y + 6)], WHITE + B)
    ground(p, 104)
    p.rect(150, 104, 255, 135, BLUE + B)
    for x in range(156, 256, 12): p.line([(x, 112), (x + 6, 112)], WHITE + B)
    p.rect(0, 104, 150, 135, GREEN + B)
    return p

def beach(boat=False):
    p = Pic(bg=CYAN + B)
    clouds(p, 14, 3)
    p.rect(0, 44, 255, 103, BLUE + B)                       # sea
    for y in range(50, 100, 9):
        for x in range((y * 7) % 20, 256, 24):
            p.line([(x, y), (x + 8, y)], WHITE + B)
    # castle island on the horizon (right)
    p.ell(170, 36, 250, 56, YELLOW)
    p.rect(190, 14, 230, 44, WHITE, outline=BLACK)
    for x in range(190, 231, 8): p.rect(x, 10, x + 4, 14, WHITE, outline=BLACK)
    p.rect(204, 30, 216, 44, BLACK)
    p.rect(180, 4, 190, 44, WHITE, outline=BLACK); p.rect(230, 4, 240, 44, WHITE, outline=BLACK)
    # sand
    p.rect(0, 104, 255, 135, YELLOW + B)
    rnd = random.Random(3)
    for i in range(300):
        p.px(rnd.randrange(256), rnd.randrange(106, 136), YELLOW)
    p.poly([(0, 104), (60, 96), (120, 104)], YELLOW + B)
    # bucket and spade
    p.rect(30, 112, 40, 124, RED + B); p.line([(48, 106), (56, 126)], BLACK, 2)
    if boat:
        p.poly([(120, 80), (216, 80), (204, 100), (132, 100)], RED, outline=BLACK)
        p.rect(166, 40, 168, 80, BLACK)
        p.poly([(170, 42), (170, 76), (204, 76)], WHITE + B, outline=BLACK)
        p.text4(140, 88, "HEADCASE II", WHITE + B)
    return p

def island():
    p = Pic(bg=CYAN + B)
    clouds(p, 16, 2)
    p.rect(0, 64, 255, 103, BLUE + B)
    # castle wall with gate
    p.rect(24, 8, 232, 103, WHITE, outline=BLACK)
    for x in range(24, 232, 16): p.rect(x, 2, x + 8, 8, WHITE, outline=BLACK)
    for y in range(16, 100, 10):
        off = 0 if (y // 10) % 2 else 8
        for x in range(24 + off, 232, 16):
            p.line([(x, y), (x + 10, y)], BLACK)
    p.rect(104, 40, 152, 103, BLACK)
    p.ell(104, 24, 152, 56, BLACK)
    for x in range(110, 150, 6): p.line([(x, 34), (x, 103)], YELLOW)   # portcullis
    for y in range(44, 103, 8): p.line([(106, y), (150, y)], YELLOW)
    p.rect(40, 30, 56, 50, BLACK); p.rect(200, 30, 216, 50, BLACK)
    p.text4(72, 12, "CASTLE WORMWOOD", RED)
    # rocky ground
    p.rect(0, 104, 255, 135, YELLOW)
    rnd = random.Random(8)
    for i in range(30):
        x, y = rnd.randrange(256), rnd.randrange(108, 134)
        p.ell(x, y, x + 8, y + 4, WHITE, outline=BLACK)
    return p

# ---------------------------------------------------------------- space
def stars(p, seed, n=80, ymax=136):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.randrange(256), rnd.randrange(ymax)
        if p.get(x, y) == BLACK: p.px(x, y, WHITE + B)

def space_base(seed):
    p = Pic(bg=BLACK)
    p.ell(170, 6, 220, 40, MAGENTA, outline=BLACK)     # another planet in the sky
    p.ell(184, 14, 194, 22, BLACK)
    p.hills(78, 10, RED, seed, outline=BLACK, step=4)
    p.rect(0, 104, 255, 135, MAGENTA + B)
    rnd = random.Random(seed)
    for i in range(14):
        x, y = rnd.randrange(256), rnd.randrange(108, 132)
        p.ell(x, y, x + 18, y + 6, MAGENTA, outline=BLACK)
    stars(p, seed)
    return p

def space4():
    p = space_base(61)
    # our little rocket ship, landed
    p.poly([(60, 100), (76, 20), (92, 100)], WHITE + B, outline=BLACK)
    p.poly([(48, 104), (60, 80), (60, 104)], RED + B, outline=BLACK)
    p.poly([(104, 104), (92, 80), (92, 104)], RED + B, outline=BLACK)
    p.ell(70, 48, 82, 60, CYAN + B, outline=BLACK)
    p.text4(64, 72, "WORM", BLUE)
    p.text4(66, 80, "ONE", BLUE)
    return p

def space1():
    p = space_base(71)
    for (x, y, w, h) in [(30, 70, 40, 34), (180, 60, 50, 44), (110, 84, 24, 20)]:
        p.ell(x, y, x + w, y + h * 2, YELLOW, outline=BLACK)
    p.rect(0, 104, 255, 135, MAGENTA + B)
    return p

def space2(open_door=False):
    p = space_base(81)
    # rocky mound with round entrance
    p.ell(120, 30, 260, 160, YELLOW, outline=BLACK)
    p.ell(156, 52, 212, 104, BLACK)
    if not open_door:
        p.ell(158, 54, 210, 102, CYAN, outline=BLACK)
        for a in range(0, 360, 45):
            r = math.radians(a)
            p.line([(184, 78), (184 + 24 * math.cos(r), 78 + 24 * math.sin(r))], BLACK)
        p.ell(178, 72, 190, 84, RED + B, outline=BLACK)
    p.rect(0, 104, 255, 135, MAGENTA + B)
    # red safety hole
    p.ell(40, 112, 88, 126, RED + B, outline=BLACK)
    p.ell(48, 115, 80, 123, BLACK)
    p.sign(40, 128, "SAFETY HOLE", WHITE + B, MAGENTA)
    return p

def space3():
    p = space_base(91)
    p.ell(150, 60, 230, 140, YELLOW, outline=BLACK)
    p.rect(0, 104, 255, 135, MAGENTA + B)
    # control post
    p.rect(36, 60, 40, 103, WHITE)
    p.rect(24, 50, 52, 62, CYAN + B, outline=BLACK)
    return p

# ---------------------------------------------------------------- inside the alien base (.ISP)
def base(seed, door_l=True, door_r=True):
    p = Pic(bg=BLUE)
    for x in range(0, 256, 32):
        p.rect(x, 0, x + 30, 100, BLUE, outline=CYAN)
        p.ell(x + 12, 8, x + 18, 14, CYAN + B)
    p.rect(0, 0, 255, 4, CYAN)
    p.rect(0, 100, 255, 103, CYAN + B)
    p.rect(0, 104, 255, 135, WHITE)
    for x in range(0, 256, 16): p.line([(x, 104), (x - 20, 135)], BLACK)
    return p

def isp_fire():
    p = base(1)
    rnd = random.Random(5)
    for x in range(0, 256, 6):
        h = rnd.randrange(30, 70)
        p.poly([(x, 103), (x + 3, 103 - h), (x + 6, 103)], RED + B)
        p.poly([(x + 1, 103), (x + 3, 103 - h // 2), (x + 5, 103)], YELLOW + B)
    p.sign(40, 8, "ROOM OF FIRE - KEEP OUT", YELLOW + B)
    # the way out at the far right: a doorway with a big EXIT sign and arrows
    p.rect(208, 24, 255, 103, BLACK)
    p.rect(208, 24, 211, 103, WHITE + B)
    p.rect(208, 24, 255, 27, WHITE + B)
    p.rect(214, 30, 250, 41, GREEN + B)
    p.text8(216, 32, "EXIT", WHITE + B)
    for i, x in enumerate((152, 168, 184)):
        p.poly([(x, 48), (x + 10, 56), (x, 64)], WHITE + B)
    return p

def isp_jacket():
    p = base(2)
    p.rect(100, 20, 156, 24, WHITE + B)                    # coat rail
    p.rect(126, 24, 130, 103, WHITE + B)
    p.sign(150, 40, "CLOAKROOM", YELLOW + B)
    return p

def isp_holes():
    p = base(3)
    for (x, c) in [(30, RED + B), (110, BLUE + B), (190, GREEN + B)]:
        p.ell(x, 110, x + 48, 126, c, outline=BLACK)
        p.ell(x + 8, 113, x + 40, 123, BLACK)
    p.sign(64, 8, "TELEPORT HOLES - MIND THE GAP", YELLOW + B)
    return p

def isp_entrance():
    p = base(4)
    p.ell(4, 40, 60, 103, BLACK, outline=CYAN + B)
    p.sign(88, 16, "WELCOME TO PLANET ZYP", YELLOW + B)
    p.sign(88, 24, "PLEASE WIPE YOUR FEET", WHITE + B)
    return p

def isp_loo():
    p = base(6)
    p.rect(104, 60, 152, 70, WHITE + B, outline=BLACK)
    p.ell(108, 66, 148, 100, WHITE + B, outline=BLACK)
    p.rect(120, 30, 136, 60, WHITE + B, outline=BLACK)
    p.sign(104, 16, "ALIEN LOO", YELLOW + B)
    return p

def isp_store():
    p = base(7)
    for x in (40, 104, 168):
        p.rect(x, 30, x + 48, 103, CYAN, outline=BLACK)
        p.line([(x + 24, 30), (x + 24, 103)], BLACK)
    p.sign(88, 16, "LOCKERS: PARACHUTES", YELLOW + B)
    return p

def isp_control():
    p = base(8)
    p.rect(40, 20, 216, 70, BLACK, outline=CYAN + B)
    stars(p, 4, 60, 70)
    for x in range(48, 210, 16):
        p.ell(x, 80, x + 8, 88, (RED + B) if x % 32 else (GREEN + B))
    p.rect(40, 76, 216, 100, WHITE, outline=BLACK)
    for x in range(48, 210, 16):
        p.ell(x, 82, x + 8, 90, (RED + B) if x % 32 else (GREEN + B))
    return p

def isp_hatch():
    p = base(9)
    p.rect(136, 24, 231, 99, CYAN + B)
    p.rect(136, 72, 231, 99, GREEN + B)
    p.ell(150, 34, 178, 44, WHITE + B); p.ell(190, 40, 222, 50, WHITE + B)
    for x in range(136, 232, 16):
        p.line([(x, 72), (x + 8, 66), (x + 16, 72)], GREEN)
    p.rect(136, 24, 231, 99, None, outline=BLACK)
    p.sign(152, 8, "JUMP HATCH", YELLOW + B)
    return p

# ---------------------------------------------------------------- laundrette inside
def laund_wall(p):
    p.rect(0, 0, 255, 103, CYAN)
    for y in range(8, 100, 12):
        p.line([(0, y), (255, y)], WHITE)
    for x in range(0, 256, 24):
        for y in range(8, 100, 24):
            p.line([(x + (y // 12 % 2) * 12, y), (x + (y // 12 % 2) * 12, y + 12)], WHITE)
    p.rect(0, 104, 255, 135, WHITE)
    for x in range(0, 256, 16):
        for y in range(104, 136, 8):
            if ((x // 16) + (y // 8)) % 2: p.rect(x, y, x + 15, y + 7, BLACK)

def washer(p, x, y=56, door=CYAN + B):
    p.rect(x, y, x + 40, y + 47, WHITE + B, outline=BLACK)
    p.rect(x, y, x + 40, y + 8, WHITE, outline=BLACK)
    p.ell(x + 30, y + 2, x + 35, y + 6, RED + B)
    p.ell(x + 6, y + 13, x + 34, y + 41, BLACK)
    p.ell(x + 9, y + 16, x + 31, y + 38, door)

def laund_hall():
    p = Pic()
    laund_wall(p)
    p.rect(150, 40, 190, 103, BLACK)
    p.rect(152, 42, 188, 103, YELLOW)
    p.ell(180, 70, 184, 74, BLACK)
    p.rect(136, 16, 207, 31, WHITE + B)
    p.text4(140, 20, "GET TOKENS HERE", RED)
    p.text4(152, 50, "OFFICE", BLACK)
    p.rect(4, 40, 40, 103, BLACK)
    p.sign(8, 32, "EXIT", RED + B, BLACK)
    p.poly([(216, 60), (240, 60), (240, 54), (252, 66), (240, 78), (240, 72), (216, 72)], RED + B, outline=BLACK)
    p.sign(208, 80, "MACHINES", BLACK, WHITE + B)
    return p

def laund_hall_base():
    p = Pic()
    laund_wall(p)
    p.rect(150, 40, 190, 103, BLACK)
    p.rect(152, 42, 188, 103, YELLOW)
    p.ell(180, 70, 184, 74, BLACK)
    p.rect(136, 16, 207, 31, WHITE + B)
    p.text4(140, 20, "GET TOKENS HERE", RED)
    p.text4(152, 50, "OFFICE", BLACK)
    p.rect(4, 40, 40, 103, BLACK)
    p.sign(8, 32, "EXIT", RED + B, BLACK)
    p.poly([(216, 60), (240, 60), (240, 54), (252, 66), (240, 78), (240, 72), (216, 72)], RED + B, outline=BLACK)
    p.sign(208, 80, "MACHINES", BLACK, WHITE + B)
    return p

def laund_office():
    p = Pic(bg=YELLOW)
    for x in range(0, 256, 32): p.line([(x, 0), (x, 103)], RED)
    p.rect(0, 104, 255, 135, RED)
    for y in range(108, 136, 8): p.line([(0, y), (255, y)], BLACK)
    p.rect(120, 76, 230, 84, RED, outline=BLACK)
    p.rect(126, 84, 134, 103, RED); p.rect(216, 84, 224, 103, RED)
    p.rect(196, 46, 230, 76, BLACK)
    p.rect(200, 50, 226, 72, BLUE)
    p.rect(16, 8, 63, 47, WHITE + B)
    p.text4(24, 12, "DEC 1987", RED)
    for r in range(3):
        for c in range(5): p.rect(26 + c * 7, 24 + r * 6, 30 + c * 7, 27 + r * 6, BLACK)
    p.rect(144, 8, 231, 39, WHITE + B)
    p.text4(152, 12, "NO WORMS ALLOWED", RED)
    p.text4(152, 20, "(not even nice", BLACK)
    p.text4(152, 28, " ones)", BLACK)
    p.rect(4, 56, 36, 103, BLACK)
    return p

def laund_machines():
    p = Pic()
    laund_wall(p)
    for x in (8, 56):
        washer(p, x)
    # two more arcade machines (round 4)
    for x, ink, name in ((104, CYAN + B, "HI-LO"), (152, GREEN + B, "SOAP!")):
        p.rect(x + 2, 32, x + 44, 103, ink, outline=BLACK)
        p.rect(x + 8, 40, x + 38, 64, BLACK)
        p.sign(x + 4, 72, name, YELLOW + B, ink)
        p.rect(x + 14, 84, x + 32, 96, YELLOW + B, outline=BLACK)
    p.rect(122, 46, 130, 58, YELLOW + B)
    for i in range(3):
        p.rect(162 + i * 9, 44 + i * 6, 168 + i * 9, 48 + i * 6, WHITE + B)
    p.rect(200, 32, 252, 103, MAGENTA + B, outline=BLACK)
    p.rect(206, 40, 246, 64, BLACK)
    for i, c in enumerate([RED + B, YELLOW + B, GREEN + B]):
        p.ell(208 + i * 13, 46, 218 + i * 13, 58, c)
    p.sign(204, 72, "WASHNWIN", YELLOW + B, MAGENTA + B)
    p.rect(214, 82, 238, 96, YELLOW + B, outline=BLACK)
    p.rect(16, 8, 183, 23, WHITE + B)
    p.text4(26, 12, "PLEASE DO NOT WASH PETS OR WORMS", RED)
    return p

def laund_soap():
    p = Pic()
    laund_wall(p)
    washer(p, 8)
    p.rect(96, 16, 175, 103, BLUE + B)
    p.rect(104, 24, 167, 39, WHITE + B)
    p.text4(112, 28, "SOAP-O-MATIC", BLUE)
    p.rect(104, 56, 167, 71, BLACK)
    for i in range(4):
        p.rect(110 + i * 14, 58, 118 + i * 14, 69, (YELLOW + B) if i % 2 else (GREEN + B))
    p.rect(124, 80, 147, 95, BLACK)
    p.sign(104, 40, "1 TOKEN=1 CUP", WHITE + B, BLUE + B)
    p.rect(192, 24, 247, 55, WHITE + B)
    p.text4(200, 28, "WET PAINT", RED)
    p.text4(200, 36, "ROUND THE", BLACK)
    p.text4(200, 44, "FRONT!", BLACK)
    return p
