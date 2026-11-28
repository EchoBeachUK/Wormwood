import math, os
from zxpic import *
import font4
HERE = os.path.dirname(os.path.abspath(__file__))
A = '/root/work/assets'
exec(open(os.path.join(HERE, 'cab_part.py')).read())

def scraddr(y):
    return ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2)

def setpix(d, x, y, on=True):
    a = scraddr(y) + (x >> 3)
    if on: d[a] |= 0x80 >> (x & 7)
    else: d[a] &= ~(0x80 >> (x & 7)) & 255

def text4(d, x, y, s):
    font4.render(s, x, y, lambda a, b: setpix(d, a, b))

DIG = {
 '1': ["..##...", ".###...", "..##...", "..##...", "..##...", "..##...", ".####.."],
 '9': [".####..", "##..##.", "##..##.", ".#####.", "....##.", "#...##.", ".####.."],
 '8': [".####..", "##..##.", "##..##.", ".####..", "##..##.", "##..##.", ".####.."],
 '7': ["######.", "....##.", "...##..", "..##...", ".##....", ".##....", ".##...."],
}
def title_closed():
    d = bytearray(open(A + '/title2023.scr', 'rb').read())
    # replace "2023" (cols 9..12 of row 23, digits at x 75,82,89,96) with "1987"
    for y in range(184, 191):
        for x in range(72, 104):
            setpix(d, x, y, False)
    for i, ch in enumerate('1987'):
        for r, row in enumerate(DIG[ch]):
            for c, v in enumerate(row):
                if v == '#': setpix(d, 75 + i * 7 + c, 184 + r)
    return d

GATE_C0, GATE_C1, GATE_R0, GATE_R1 = 10, 21, 5, 15
MENU = [(5, "SELECT CONTROLS", 0x46), (6, "1 KEYBOARD", 0x47), (7, "2 KEMPSTON", 0x45),
        (8, "3 PROTEK/CURSOR", 0x44), (9, "4 SINCLAIR IF2", 0x43), (10, "5 REDEFINE KEYS", 0x42),
        (12, "Written by", 0x46), (13, "Steve Broad for", 0x46), (14, "Mycat Software", 0x46)]
def gate_open_region():
    """bitmap rows 5..15 x 8 lines x 12 cols, then attrs 11 x 12"""
    d = bytearray(6912)
    attrs = {}
    for r, s, at in MENU:
        x = GATE_C0 * 8 + (96 - len(s) * 4) // 2
        text4(d, x, r * 8, s)
        attrs[r] = at
    out = bytearray()
    for r in range(GATE_R0, GATE_R1 + 1):
        for l in range(8):
            a = scraddr(r * 8 + l)
            out += d[a + GATE_C0:a + GATE_C1 + 1]
    for r in range(GATE_R0, GATE_R1 + 1):
        out += bytes([attrs.get(r, 0x47)] * 12)
    return out

def arm_frames(story):
    """pendulum arm frames: region cols 12..19, lines 72..103 -> 256 bytes each"""
    base = bytearray(story)
    for y in range(78, 104):
        for x in list(range(100, 116)) + list(range(140, 156)):
            setpix(base, x, y, False)
    frames = []
    N = 12
    for k in range(N):
        ang = math.radians(22) * math.sin(2 * math.pi * k / N)
        d = bytearray(base)
        ux, uy = math.sin(ang), math.cos(ang)        # down the arm
        vx, vy = math.cos(ang), -math.sin(ang)       # across the arm
        def P(px0, t, w, on=True):
            setpix(d, int(px0 + t * ux + w * vx + 0.5), int(77 + t * uy + w * vy + 0.5), on)
        for px0 in (108, 148):
            for t in range(0, 15):
                for w in (-2, -1, 0, 1):
                    setpix(d, int(px0 + t * ux + w * vx + 0.5), int(77 + t * uy + w * vy + 0.5))
            # a gloved hand: cuff, palm outline, four fingers and a thumb
            for w in (-3, -2, -1, 0, 1, 2, 3):
                P(px0, 15, w)
            for t in (16, 17, 18, 19):
                P(px0, t, -3); P(px0, t, 3)
                for w in (-2, -1, 0, 1, 2):
                    P(px0, t, w, False)
            for w in (-3, -2, -1, 0, 1, 2, 3):
                P(px0, 19.5, w)
            for w in (-3, -1, 1, 3):
                for t in (20, 21, 22):
                    P(px0, t, w)
            side = 1 if px0 > 128 else -1           # thumbs point outwards
            P(px0, 17, 4 * side); P(px0, 16, 4.5 * side); P(px0, 15.5, 5 * side)
        fr = bytearray()
        for y in range(72, 104):
            a = scraddr(y)
            fr += d[a + 12:a + 20]
        frames.append(bytes(fr))
    return frames

def map_overview(PIC):
    """screen 0: overall view of the whole map, as thumbnails"""
    names = ['front', 'back', 'station', 'tunnel', 'mill', 'hills', 'pond', 'falls', 'beach', 'island', 'ca', None]
    labels = ['1 LAUNDRETTE', '2 ROUND BACK', '3 STATION', '4 TUNNEL', '5 MILL', '6 HILLS', '7 POND',
              '8 WATERFALL', '9 BEACH', '10 ISLAND', '11 CASTLE', '12 ???']
    p = Pic(256, 136, BLUE)
    for i, n in enumerate(names):
        gx, gy = (i % 4) * 64, (i // 4) * 45
        if n is None:
            p.rect(gx + 4, gy + 2, gx + 59, gy + 33, BLACK)
            p.text8(gx + 20, gy + 14, '???', YELLOW + B)
        else:
            src = load_scr_pic_bytes(PIC[n])
            for y in range(32):
                for x in range(56):
                    hist = {}
                    for yy in range(4):
                        for xx in range(4):
                            sx, sy = (x * 256) // 56 + xx, (y * 136) // 32 + yy
                            c = src.getpixel((min(sx, 255), min(sy, 135)))
                            hist[c] = hist.get(c, 0) + 1
                    c = max(hist.items(), key=lambda kv: kv[1])[0]
                    p.px(gx + 4 + x, gy + 2 + y, c)
        p.text4(gx + 4, gy + 35, labels[i], WHITE + B)
    # snow
    import random
    rnd = random.Random(25)
    for i in range(200):
        x, y = rnd.randrange(256), rnd.randrange(136)
        if p.get(x, y) in (BLUE, CYAN + B): p.px(x, y, WHITE + B)
    return p.to_scr()

def load_scr_pic_bytes(d):
    P = Pic(256, 136)
    for y in range(136):
        a = scraddr(y)
        for x in range(256):
            at = d[6144 + (y // 8) * 32 + x // 8]
            br = 8 if at & 64 else 0
            on = d[a + x // 8] & (0x80 >> (x & 7))
            P.im.putpixel((x, y), ((at & 7) if on else ((at >> 3) & 7)) + br)
    return P.im

def home_pic():
    return bytearray(open(A + '/StartScreen.scr', 'rb').read())

def loader_screen():
    d = bytearray(open(A + '/StartScreen.scr', 'rb').read())
    s1, s2 = "MYCAT SOFTWARE", "www.stevebroad.co.uk"
    text4(d, (120 - len(s1) * 4) // 2, 160, s1)
    text4(d, (120 - len(s2) * 4) // 2, 167, s2)
    for r in (20, 21):
        for c in range(0, 15):
            d[6144 + r * 32 + c] = 0x72
    return d

def balloon_data(story):
    """asm for the balloon game: figure body (no arms) at shifts 0 and 4,
    balloon and pop sprites, sine table, pendulum swing table"""
    def pix(x, y):
        return story[scraddr(y) + x // 8] & (0x80 >> (x & 7))
    X0, Y0 = 104, 56
    body = []
    for y in range(Y0, 128):
        row = []
        for x in range(X0, X0 + 48):
            on = bool(pix(x, y))
            if y >= 78 and (x < 120 or x >= 136):
                on = False                       # the arms are drawn by the game
            row.append(on)
        body.append(row)
    # round 4: he rides a little trolley on two wheels instead of walking
    def wheels(spin):
        b = [r[:] for r in body]
        for y in range(117, 128):
            b[y - Y0] = [False] * 48
        for y in (116, 117):                     # the board
            for x in range(112, 146):
                b[y - Y0][x - X0] = True
        for cx in (118, 140):
            cy, r = 123, 4.6
            for y in range(118, 128):
                for x in range(cx - 5, cx + 6):
                    dx, dy = x - cx, y - cy
                    dd = (dx * dx + dy * dy) ** 0.5
                    on = r - 1.2 <= dd <= r or dd < 1
                    if dd < r - 1.2:              # spokes: + or x
                        on = on or (dx == 0 or dy == 0 if spin == 0 else abs(dx) == abs(dy))
                    if on: b[y - Y0][x - X0] = True
        return b
    body0, body4 = wheels(0), wheels(1)
    def pack(rows, w, sh):
        out = []
        for r in rows:
            bits = [False] * sh + r + [False] * (w * 8 - len(r) - sh)
            for i in range(w):
                v = 0
                for b in range(8):
                    if bits[i * 8 + b]: v |= 0x80 >> b
                out.append(v)
        return out
    L = ['; generated by prep_title.balloon_data', 'fig_spr0:']
    def emit(lab, data):
        L.append(lab + ':')
        for i in range(0, len(data), 21):
            L.append('    db ' + ','.join(str(v) for v in data[i:i + 21]))
    L.pop()
    emit('fig_spr0', pack(body0, 7, 0))
    emit('fig_spr4', pack(body4, 7, 4))
    BAL = ['...######...', '.##########.', '############', '############', '############',
           '###########.', '############', '.##########.', '..########..', '...######...',
           '....####....', '.....##.....', '.....#......', '......#.....', '.....#......', '......#.....']
    # a white highlight is left as a hole
    BAL[2] = '###..#######'; BAL[3] = '##..########'
    POP = ['....#...#...', '.#...#.#..#.', '..#.......#.', '...........#', '#..........#',
           '.#.........#', '...........#', '#.........#.', '.#..#...#...', '..#..#.#..#.',
           '.....#......', '............', '............', '............', '............', '............']
    rows = lambda art: [[c == '#' for c in line] for line in art]
    emit('bal_spr0', pack(rows(BAL), 3, 0))
    emit('bal_spr4', pack(rows(BAL), 3, 4))
    emit('pop_spr0', pack(rows(POP), 3, 0))
    emit('pop_spr4', pack(rows(POP), 3, 4))
    L.append('sinw:     ; 64 x round(256*sin(a*2pi/64)), 0 = down')
    for i in range(0, 64, 8):
        L.append('    dw ' + ','.join(str(round(256 * math.sin(2 * math.pi * (i + k) / 64)) & 0xFFFF) for k in range(8)))
    L.append('swing:    ; pendulum, 16 steps')
    L.append('    db ' + ','.join(str(round(4 * math.sin(2 * math.pi * k / 16)) & 63) for k in range(16)))
    L.append('hand_spr: db 0x38,0x7C,0xFE,0xFE,0xFE,0x7C,0x38')
    return '\n'.join(L) + '\n'
