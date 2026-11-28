# Round 5: more detailed laundrette machines, office and hi-fi (Steve: "just
# square boxes are not acceptable"). Black line detail on one colour per
# 8x8 cell, so the Spectrum's colour cells don't clash.
from zxpic import *
import scenes

def washer(p, x, y=56, door=CYAN + B):
    w = 40
    p.rect(x, y + 2, x + w, y + 47, WHITE + B, outline=BLACK)          # cabinet
    p.rect(x + 2, y, x + w - 2, y + 4, WHITE + B, outline=BLACK)        # rounded top
    p.rect(x + 1, y + 3, x + w - 1, y + 10, WHITE + B)
    p.line([(x, y + 3), (x, y + 10)], BLACK); p.line([(x + w, y + 3), (x + w, y + 10)], BLACK)
    p.line([(x + 1, y + 11), (x + w - 1, y + 11)], BLACK)               # control panel edge
    p.rect(x + 3, y + 4, x + 13, y + 8, WHITE + B, outline=BLACK)       # soap drawer
    p.line([(x + 6, y + 6), (x + 10, y + 6)], BLACK)
    for i in range(3): p.px(x + 16 + i * 2, y + 6, BLACK)                # buttons
    p.ell(x + 24, y + 3, x + 31, y + 10, WHITE + B, outline=BLACK)      # programme dial
    p.line([(x + 27, y + 6), (x + 29, y + 4)], BLACK)
    for a in range(0, 360, 45):
        import math
        p.px(x + 27.5 + 5 * math.cos(math.radians(a)), y + 6.5 + 5 * math.sin(math.radians(a)), BLACK)
    p.rect(x + 34, y + 5, x + 36, y + 7, RED + B)                       # power light
    # the door: chrome rim, glass, washing going round
    p.ell(x + 5, y + 13, x + 35, y + 43, BLACK)
    p.ell(x + 7, y + 15, x + 33, y + 41, WHITE + B)
    p.ell(x + 9, y + 17, x + 31, y + 39, BLACK)
    p.ell(x + 10, y + 18, x + 30, y + 38, door)
    p.d.arc([x + 7, y + 15, x + 33, y + 41], 120, 160, fill=BLACK)      # rim shading
    p.d.arc([x + 13, y + 21, x + 27, y + 35], 190, 250, fill=WHITE + B) # glass shine
    p.line([(x + 13, y + 32), (x + 16, y + 30), (x + 20, y + 33), (x + 24, y + 31)], BLACK)   # a sock
    p.line([(x + 18, y + 25), (x + 22, y + 24), (x + 26, y + 27), (x + 25, y + 30)], BLACK)  # a shirt
    p.px(x + 21, y + 28, BLACK); p.px(x + 15, y + 26, BLACK)              # bubbles
    p.rect(x + 3, y + 21, x + 5, y + 24, BLACK); p.rect(x + 3, y + 32, x + 5, y + 35, BLACK)   # hinges
    p.rect(x + 34, y + 25, x + 37, y + 31, BLACK)                       # door catch
    for i in range(6): p.line([(x + 6 + i * 5, y + 45), (x + 8 + i * 5, y + 45)], BLACK)     # vents
    p.rect(x + 3, y + 47, x + 7, y + 47, BLACK); p.rect(x + w - 7, y + 47, x + w - 3, y + 47, BLACK)

def joystick(p, x, y):
    p.line([(x, y), (x, y - 5)], BLACK)
    p.ell(x - 2, y - 8, x + 2, y - 4, RED + B, outline=BLACK)

def cabinet(p, x, ink, name, screen):
    """an arcade cabinet, 48 wide, y 24..103: marquee, screen, controls, coin door"""
    # side panels with a sloping control shelf
    p.poly([(x + 2, 24), (x + 45, 24), (x + 45, 103), (x + 2, 103)], ink, outline=BLACK)
    p.line([(x + 5, 26), (x + 5, 101)], BLACK); p.line([(x + 42, 26), (x + 42, 101)], BLACK)
    # marquee (lit up)
    p.rect(x + 6, 26, x + 41, 37, YELLOW + B, outline=BLACK)
    p.text4(x + 24 - len(name) * 2, 29, name, RED)
    # screen bezel and the game on the screen
    p.rect(x + 7, 40, x + 40, 63, BLACK)
    screen(p, x + 10, 43)
    # control panel: joystick and buttons
    p.poly([(x + 3, 66), (x + 44, 66), (x + 46, 72), (x + 1, 72)], ink, outline=BLACK)
    joystick(p, x + 13, 70)
    p.ell(x + 26, 67, x + 30, 70, RED + B, outline=BLACK)
    p.ell(x + 33, 67, x + 37, 70, RED + B, outline=BLACK)
    # coin door
    p.rect(x + 14, 78, x + 33, 96, BLACK)
    p.rect(x + 16, 80, x + 31, 94, ink)
    p.text4(x + 17, 81, "COIN", BLACK)
    p.rect(x + 22, 87, x + 25, 93, YELLOW + B, outline=BLACK)          # coin slot
    p.line([(x + 23, 88), (x + 23, 92)], BLACK)
    p.line([(x + 3, 99), (x + 44, 99)], BLACK)                         # kick plate

def scr_hilo(p, x, y):
    p.text8(x + 2, y + 6, "7", YELLOW + B, bold=True)
    p.text8(x + 13, y + 6, "?", WHITE + B, bold=True)
    p.line([(x + 1, y + 2), (x + 24, y + 2)], BLUE + B)
def scr_soap(p, x, y):
    for (a, b) in ((3, 2), (14, 7), (8, 12)):
        p.rect(x + a, y + b, x + a + 3, y + b + 2, WHITE + B)
    p.rect(x + 6, y + 16, x + 14, y + 18, YELLOW + B)
def scr_reels(p, x, y):
    for i, c in enumerate((RED + B, YELLOW + B, GREEN + B)):
        p.ell(x + i * 9, y + 4, x + i * 9 + 6, y + 10, c)
    p.line([(x, y + 14), (x + 26, y + 14)], WHITE + B)

def laund_machines():
    p = Pic()
    scenes.laund_wall(p)
    for x in (8, 56):
        washer(p, x)
    cabinet(p, 104, CYAN + B, "HI-LO", scr_hilo)
    cabinet(p, 152, GREEN + B, "SOAP!", scr_soap)
    cabinet(p, 200, MAGENTA + B, "WASHNWIN", scr_reels)
    p.rect(16, 8, 183, 23, WHITE + B)
    p.text4(26, 12, "PLEASE DO NOT WASH PETS OR WORMS", RED)
    return p

def soap_o_matic(p):
    x0, x1 = 96, 175
    p.rect(x0, 20, x1, 103, BLUE + B, outline=BLACK)
    p.rect(x0 + 2, 16, x1 - 2, 22, BLUE + B, outline=BLACK)
    p.rect(x0 + 8, 24, x1 - 8, 35, WHITE + B, outline=BLACK)
    p.text4(112, 28, "SOAP-O-MATIC", BLUE)
    # window full of soap boxes on shelves
    p.rect(x0 + 6, 40, x0 + 49, 79, BLACK)
    for r in range(3):
        sy = 43 + r * 12
        p.line([(x0 + 7, sy + 9), (x0 + 48, sy + 9)], WHITE + B)
        for c in range(4):
            sx = x0 + 9 + c * 10
            p.rect(sx, sy, sx + 7, sy + 7, (YELLOW + B) if (r + c) % 2 else (GREEN + B))
            p.line([(sx + 1, sy + 3), (sx + 6, sy + 3)], BLACK)
    # coin slot, price and buttons on the right
    p.rect(x0 + 56, 42, x1 - 6, 49, BLACK)
    p.rect(x0 + 61, 44, x0 + 63, 47, YELLOW + B)
    for i in range(3):
        p.rect(x0 + 58, 54 + i * 7, x0 + 70, 58 + i * 7, WHITE + B, outline=BLACK)
    # cup dispenser
    p.rect(x0 + 22, 84, x0 + 57, 101, BLACK)
    p.poly([(x0 + 33, 89), (x0 + 45, 89), (x0 + 43, 100), (x0 + 35, 100)], WHITE + B)
    p.line([(x0 + 36, 92), (x0 + 42, 92)], BLUE)
    p.sign(104, 40 + 40 + 0, "", WHITE + B, BLUE + B) if False else None

def laund_soap():
    p = Pic()
    scenes.laund_wall(p)
    washer(p, 8)
    soap_o_matic(p)
    p.rect(192, 24, 247, 55, WHITE + B)
    p.text4(200, 28, "WET PAINT", RED)
    p.text4(200, 36, "ROUND THE", BLACK)
    p.text4(200, 44, "FRONT!", BLACK)
    p.rect(184, 64, 223, 79, WHITE + B, outline=BLACK)
    p.text4(188, 65, "1 TOKEN", BLACK)
    p.text4(188, 72, "= 1 CUP", BLACK)
    return p

def laund_hall():
    p = scenes.laund_hall_base()
    washer(p, 56)
    return p

def office():
    p = Pic(bg=YELLOW)
    for x in range(0, 256, 32): p.line([(x, 0), (x, 103)], RED)
    p.rect(0, 104, 255, 135, RED)
    for y in range(108, 136, 8): p.line([(0, y), (255, y)], BLACK)
    # calendar
    p.rect(16, 8, 63, 47, WHITE + B, outline=BLACK)
    p.text4(24, 12, "DEC 1987", RED)
    for r in range(3):
        for c in range(5): p.rect(26 + c * 7, 24 + r * 6, 30 + c * 7, 27 + r * 6, BLACK)
    p.ell(39, 4, 41, 9, BLACK)
    # sign
    p.rect(144, 8, 231, 39, WHITE + B, outline=BLACK)
    p.text4(152, 12, "NO WORMS ALLOWED", RED)
    p.text4(152, 20, "(not even nice", BLACK)
    p.text4(152, 28, " ones)", BLACK)
    # door
    p.rect(4, 56, 36, 103, BLACK)
    # filing cabinet
    p.rect(72, 56, 103, 103, WHITE, outline=BLACK)
    for i in range(3):
        dy = 59 + i * 15
        p.rect(75, dy, 100, dy + 12, WHITE, outline=BLACK)
        p.rect(83, dy + 4, 92, dy + 6, BLACK)
        p.rect(85, dy + 1, 90, dy + 2, BLACK)
    # desk with drawers
    p.rect(120, 74, 232, 79, RED, outline=BLACK)
    p.rect(124, 80, 156, 103, RED, outline=BLACK)
    for i in range(3):
        p.line([(124, 87 + i * 7), (156, 87 + i * 7)], BLACK)
        p.rect(137, 83 + i * 7, 143, 84 + i * 7, BLACK)
    p.rect(222, 80, 228, 103, RED, outline=BLACK)
    # computer: monitor, keyboard
    p.rect(188, 42, 228, 70, WHITE, outline=BLACK)
    p.rect(192, 45, 224, 64, BLACK)
    p.rect(194, 47, 222, 62, BLUE)
    p.text4(200, 49, "READY", WHITE)
    p.line([(196, 56), (199, 56)], WHITE)
    p.rect(203, 70, 213, 73, WHITE, outline=BLACK)
    p.rect(178, 69, 208, 73, BLACK)
    for k in range(180, 207, 3): p.px(k, 71, WHITE)
    # phone and mug
    p.rect(162, 68, 174, 73, BLACK)
    p.ell(161, 64, 175, 69, BLACK)
    p.rect(122, 66, 128, 73, WHITE, outline=BLACK)
    p.line([(129, 68), (130, 70), (129, 72)], BLACK)
    # plant
    p.rect(240, 88, 251, 103, RED, outline=BLACK)
    for dx in (-6, -3, 0, 3, 6):
        p.line([(245, 88), (245 + dx, 76 + abs(dx))], GREEN)
    return p

def mill_inside():
    p = Pic(bg=YELLOW)
    for x in range(0, 256, 16):
        p.line([(x, 0), (x, 103)], RED)
        for y in (20, 61, 88): p.px(x + 8, y, RED)
    p.rect(0, 0, 255, 6, RED)
    p.rect(0, 104, 255, 135, RED)
    for y in range(108, 136, 8): p.line([(0, y), (255, y)], BLACK)
    # hi-fi stack on a stand
    p.rect(96, 32, 160, 99, BLACK)
    p.rect(98, 100, 102, 103, BLACK); p.rect(154, 100, 158, 103, BLACK)
    # record deck: platter, record, tone arm
    p.rect(100, 35, 156, 51, WHITE, outline=BLACK)
    p.ell(104, 37, 134, 49, BLACK)
    p.ell(110, 40, 128, 46, WHITE)
    p.ell(117, 42, 121, 44, RED + B)
    p.line([(150, 38), (150, 46), (132, 47)], BLACK)
    p.rect(147, 37, 153, 40, BLACK)
    # amplifier: knobs and a level meter
    p.rect(100, 54, 156, 67, WHITE, outline=BLACK)
    for i, kx in enumerate((104, 114, 124)):
        p.ell(kx, 57, kx + 7, 64, BLACK)
        p.px(kx + 3, 58, WHITE)
    p.rect(134, 57, 153, 64, BLACK)
    for i in range(5): p.line([(136 + i * 4, 63), (136 + i * 4, 63 - (i * 3) % 6)], GREEN + B)
    # cassette deck
    p.rect(100, 70, 156, 83, WHITE, outline=BLACK)
    p.rect(106, 72, 150, 81, BLACK)
    for cx in (114, 136):
        p.ell(cx, 74, cx + 7, 80, WHITE)
        p.ell(cx + 2, 76, cx + 5, 78, BLACK)
    p.text4(114, 87, "HI-FI", YELLOW + B)
    # speakers: wooden box, grille, cones
    for x in (52, 172):
        p.rect(x, 36, x + 32, 103, RED, outline=BLACK)
        p.rect(x + 3, 39, x + 29, 100, BLACK)
        p.ell(x + 7, 43, x + 25, 61, WHITE); p.ell(x + 10, 46, x + 22, 58, BLACK)
        p.ell(x + 14, 50, x + 18, 54, WHITE)
        p.ell(x + 5, 66, x + 27, 96, WHITE); p.ell(x + 8, 69, x + 24, 93, BLACK)
        p.ell(x + 12, 74, x + 20, 88, WHITE); p.ell(x + 14, 78, x + 18, 84, BLACK)
    for (x, y) in [(20, 20), (40, 12), (210, 16), (232, 26)]:
        p.ell(x, y + 8, x + 6, y + 12, MAGENTA + B); p.line([(x + 6, y), (x + 6, y + 10)], MAGENTA + B)
        p.line([(x + 6, y), (x + 10, y + 3)], MAGENTA + B)
    p.rect(228, 56, 252, 103, BLACK)
    p.rect(230, 58, 250, 103, RED, outline=BLACK)
    p.ell(245, 78, 247, 80, YELLOW + B)
    return p

# ---------------------------------------------------------------- alien base
def rivets(p, x0, y0, x1, y1, c=CYAN + B, step=8):
    for x in range(x0, x1 + 1, step):
        p.px(x, y0, c); p.px(x, y1, c)
    for y in range(y0, y1 + 1, step):
        p.px(x0, y, c); p.px(x1, y, c)

def isp_jacket():
    p = scenes.base(2)
    # a coat stand: base, pole, hooks, a hat, and the smoking jacket
    p.ell(104, 98, 152, 103, WHITE + B, outline=BLACK)
    p.rect(126, 24, 130, 99, WHITE + B, outline=BLACK)
    p.ell(122, 18, 134, 26, WHITE + B, outline=BLACK)
    for (a, b) in (((126, 34), (110, 28)), ((130, 34), (146, 28)), ((126, 44), (112, 40)), ((130, 44), (144, 40))):
        p.line([a, b], WHITE + B, 2)
    p.ell(104, 22, 118, 30, RED + B, outline=BLACK)                      # a hat on a hook
    p.rect(108, 16, 114, 24, RED + B, outline=BLACK)
    p.poly([(142, 38), (156, 40), (160, 72), (152, 74), (150, 58), (146, 76), (138, 76), (138, 44)], MAGENTA + B, outline=BLACK)
    p.line([(142, 40), (146, 60)], BLACK)
    for y in (50, 58, 66): p.px(146, y, YELLOW + B)                      # buttons
    p.sign(168, 40, "CLOAKROOM", YELLOW + B)
    p.rect(168, 52, 207, 59, WHITE + B, outline=BLACK)
    p.text4(170, 53, "NO 42", BLACK)
    return p

def isp_loo():
    p = scenes.base(6)
    # cistern with a chain, the pan, seat and lid, a roll of paper and a plunger
    p.rect(116, 24, 140, 46, WHITE + B, outline=BLACK)
    p.line([(116, 30), (140, 30)], BLACK)
    p.rect(132, 36, 138, 38, BLACK)                                      # flush lever
    p.rect(126, 46, 130, 62, WHITE + B, outline=BLACK)                   # pipe
    p.rect(104, 60, 152, 66, WHITE + B, outline=BLACK)                   # seat
    p.ell(108, 64, 148, 100, WHITE + B, outline=BLACK)                   # pan
    p.ell(114, 66, 142, 80, BLACK)
    p.ell(117, 68, 139, 78, CYAN + B)                                    # water
    p.rect(118, 92, 138, 103, WHITE + B, outline=BLACK)                  # pedestal
    p.line([(112, 86), (116, 94)], BLACK)
    p.rect(164, 56, 176, 66, WHITE + B, outline=BLACK)                   # toilet roll
    p.ell(166, 58, 170, 64, BLACK)
    p.rect(162, 52, 178, 54, BLUE + B)
    p.rect(74, 64, 76, 96, YELLOW + B, outline=BLACK)                    # plunger
    p.ell(66, 94, 84, 103, RED + B, outline=BLACK)
    p.sign(104, 12, "ALIEN LOO", YELLOW + B)
    return p

def isp_store():
    p = scenes.base(7)
    for x in (40, 104, 168):
        p.rect(x, 30, x + 47, 99, CYAN, outline=BLACK)
        for half in (0, 24):
            hx = x + half
            p.rect(hx + 2, 32, hx + 22, 97, CYAN, outline=BLACK)
            for v in range(36, 50, 3): p.line([(hx + 6, v), (hx + 18, v)], BLACK)   # vents
            p.rect(hx + 8, 54, hx + 16, 59, WHITE + B, outline=BLACK)               # number plate
            p.rect(hx + (17 if half == 0 else 4), 64, hx + (19 if half == 0 else 6), 74, BLACK)  # handle
            for v in range(84, 96, 3): p.line([(hx + 6, v), (hx + 18, v)], BLACK)
        p.rect(x + 20, 76, x + 27, 82, YELLOW + B, outline=BLACK)                   # padlock
        p.d.arc([x + 21, 72, x + 26, 79], 180, 360, fill=BLACK)
    # a bench in front
    p.rect(52, 92, 204, 95, YELLOW, outline=BLACK)
    for lx in (58, 196): p.rect(lx, 96, lx + 3, 103, BLACK)
    p.sign(88, 16, "LOCKERS: PARACHUTES", YELLOW + B)
    return p

def isp_control():
    p = scenes.base(8)
    # big window with a frame, rivets and a planet outside
    p.rect(36, 14, 220, 66, CYAN + B, outline=BLACK)
    p.rect(40, 18, 216, 62, BLACK)
    scenes.stars(p, 4, 60, 64)
    p.ell(170, 24, 200, 54, GREEN + B)
    p.d.arc([170, 24, 200, 54], 90, 270, fill=GREEN)
    p.line([(166, 39), (204, 37)], WHITE + B)
    p.line([(128, 18), (128, 62)], CYAN + B)
    rivets(p, 38, 16, 218, 64, BLUE)
    # the console: sloping desk, screens, dials, levers and buttons
    p.poly([(28, 72), (228, 72), (236, 84), (20, 84)], WHITE, outline=BLACK)
    p.rect(20, 84, 236, 103, WHITE, outline=BLACK)
    for sx in (40, 112, 184):
        p.rect(sx, 74, sx + 30, 82, BLACK)
        p.line([(sx + 2, 79), (sx + 8, 76), (sx + 14, 80), (sx + 20, 75), (sx + 28, 78)], GREEN + B)
    for i, bx in enumerate(range(28, 230, 14)):
        p.ell(bx, 87, bx + 7, 93, (RED + B) if i % 2 else (GREEN + B), outline=BLACK)
    for lx in (84, 96, 160, 172):
        p.rect(lx, 94, lx + 2, 101, BLACK)
        p.ell(lx - 2, 92, lx + 4, 96, RED + B)
    p.rect(122, 96, 134, 101, RED + B, outline=BLACK)                     # the big red button
    return p

def isp_hatch():
    p = scenes.base(9)
    # hazard frame around an open hatch, earth far below, a handwheel
    p.rect(128, 16, 239, 103, YELLOW + B)
    for y in range(16, 104):
        for x in range(128, 240):
            if ((x - y // 2) // 5) % 2: p.px(x, y, BLACK)
    p.rect(136, 24, 231, 99, CYAN + B)
    p.rect(136, 72, 231, 99, GREEN + B)
    p.ell(150, 34, 178, 44, WHITE + B); p.ell(190, 40, 222, 50, WHITE + B)
    for x in range(136, 232, 16):
        p.line([(x, 72), (x + 8, 66), (x + 16, 72)], GREEN)
    p.rect(176, 84, 196, 92, RED)                                         # a tiny house below
    p.poly([(174, 84), (186, 78), (198, 84)], RED + B)
    p.rect(136, 24, 231, 99, None, outline=BLACK)
    p.ell(84, 50, 116, 82, None, outline=WHITE + B)                       # handwheel on the wall
    p.line([(100, 50), (100, 82)], WHITE + B, 2); p.line([(84, 66), (116, 66)], WHITE + B, 2)
    p.ell(96, 62, 104, 70, RED + B)
    p.sign(152, 8, "JUMP HATCH", YELLOW + B)
    return p

def station(train=False):
    p = scenes.station(train)
    if not train:
        # a proper bench: slats, arms and cast-iron legs
        p.rect(20, 60, 76, 80, None)
        for y in (62, 66, 70): p.rect(24, y, 72, y + 2, YELLOW, outline=BLACK)
        p.rect(24, 73, 72, 75, YELLOW, outline=BLACK)
        for lx in (26, 66):
            p.rect(lx, 62, lx + 3, 83, BLACK)
            p.line([(lx - 2, 83), (lx + 5, 83)], BLACK)
        # a lamp post
        p.rect(100, 34, 102, 83, BLACK)
        p.poly([(96, 34), (106, 34), (104, 26), (98, 26)], YELLOW + B, outline=BLACK)
        p.rect(99, 22, 103, 25, BLACK)
    return p
