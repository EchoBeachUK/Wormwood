# Castle Wormwood decorations: a true map with "you are here", a proper compass,
# furniture and wall candles (the flames are animated by the game).
from zxpic import *
import font4

# The castle as Steve drew it in his plans: A..D across the top, M..P along the
# bottom. Each room picture matches the map as shown: the back wall is "up" the
# map, the side walls are left and right, and the front of the picture is "down".
PLAN = ['ABCD', 'EFGH', 'IJKL', 'MNOP']
GRID = {}
for r, row in enumerate(PLAN):
    for c, k in enumerate(row):
        GRID['C' + k] = (c, r)
# doorways marked on the plan
PLINKS = ['AB', 'BC', 'FG', 'IJ', 'NO', 'OP', 'AE', 'BF', 'DH', 'GK', 'HL', 'IM', 'JN', 'KO', 'LP']
from castle_doors import DOORX
import castle_doors
def linked(a, b):
    return a + b in PLINKS or b + a in PLINKS
def neighbours(k):
    """k = 'A'..'P' -> {'B': back, 'F': front, 'L': left wall, 'R': right wall} (letters)"""
    for r, row in enumerate(PLAN):
        if k in row: c = row.index(k); break
    out = {}
    for kind, (dr, dc) in (('B', (-1, 0)), ('F', (1, 0)), ('L', (0, -1)), ('R', (0, 1))):
        rr, cc = r + dr, c + dc
        if 0 <= rr < 4 and 0 <= cc < 4 and linked(k, PLAN[rr][cc]):
            out[kind] = PLAN[rr][cc]
    return out
for k in 'ABCDEFGHIJKLMNOP':           # every drawn door is a real way through, and back
    n = neighbours(k)
    assert set(DOORX[k]) == set(n) - {'F'} | ({'B'} if k == 'A' else set()), (k, DOORX[k], n)

def scraddr(y):
    return ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2)

class Bits:
    """direct bitmap access to a 6912-byte screen"""
    def __init__(s, d):
        s.d = d
    def set(s, x, y, on=1):
        a = scraddr(y) + (x >> 3)
        m = 0x80 >> (x & 7)
        if on: s.d[a] |= m
        else: s.d[a] &= ~m & 255
    def hline(s, x0, x1, y, on=1):
        for x in range(x0, x1 + 1): s.set(x, y, on)
    def vline(s, x, y0, y1, on=1):
        for y in range(y0, y1 + 1): s.set(x, y, on)
    def clear(s, c0, r0, c1, r1):
        for y in range(r0 * 8, r1 * 8 + 8):
            for c in range(c0, c1 + 1):
                s.d[scraddr(y) + c] = 0
    def attr(s, c, r, v):
        s.d[6144 + r * 32 + c] = v
    def text(s, x, y, t):
        font4.render(t, x, y, lambda a, b: s.set(a, b))

def draw_map(d, here):
    b = Bits(d)
    b.clear(0, 0, 4, 7)
    for r in range(8):
        for c in range(5):
            b.attr(c, r, 0x78)            # bright white paper, black ink
    # scroll: frame with rolled top and bottom
    b.hline(2, 37, 1); b.hline(1, 38, 2); b.hline(2, 37, 3)
    b.vline(2, 3, 60); b.vline(37, 3, 60)
    b.hline(2, 37, 60); b.hline(1, 38, 61); b.hline(2, 37, 62)
    b.set(1, 1); b.set(38, 1); b.set(1, 62); b.set(38, 62)
    b.text(14, 2, 'MAP')
    # the plan: A..D along the top, 7 pixel cells
    X0, Y0, S = 6, 10, 7
    def cell(col, row):
        return X0 + col * S, Y0 + row * S
    for key, (col, row) in GRID.items():
        x, y = cell(col, row)
        k = key[1]
        def open_to(dc, dr):
            c2, r2 = col + dc, row + dr
            return 0 <= c2 < 4 and 0 <= r2 < 4 and linked(k, PLAN[r2][c2])
        o = {'N': open_to(0, -1) or k == 'A', 'S': open_to(0, 1), 'W': open_to(-1, 0), 'E': open_to(1, 0)}
        for i in range(S + 1):
            mid = 2 <= i <= 4
            if not (o['N'] and mid): b.set(x + i, y)
            if not (o['S'] and mid): b.set(x + i, y + S)
            if not (o['W'] and mid): b.set(x, y + i)
            if not (o['E'] and mid): b.set(x + S, y + i)
    # you are here
    x, y = cell(*GRID[here])
    for yy in range(y + 2, y + S - 1):
        b.hline(x + 2, x + S - 2, yy)
    # compass as on Steve's own map scroll: E up, W down, N left, S right
    cx, cy = 20, 50
    BIG = {'N': ['#...#', '##..#', '#.#.#', '#..##', '#...#'],
           'S': ['.####', '#....', '.###.', '....#', '####.'],
           'E': ['#####', '#....', '####.', '#....', '#####'],
           'W': ['#...#', '#...#', '#.#.#', '##.##', '#...#']}
    def big(x, y, ch):
        for r, line in enumerate(BIG[ch]):
            for c, v in enumerate(line):
                if v == '#': b.set(x + c, y + r)
    big(cx - 2, cy - 11, 'E')
    big(cx - 2, cy + 6, 'W')
    big(cx - 15, cy - 2, 'N')
    big(cx + 11, cy - 2, 'S')
    b.vline(cx, cy - 4, cy + 4)
    b.hline(cx - 8, cx + 8, cy)
    b.set(cx - 7, cy - 1); b.set(cx - 7, cy + 1)      # arrow head on north (left)
    b.set(cx - 6, cy - 2); b.set(cx - 6, cy + 2)

# ---------------------------------------------------------------- furniture
# drawn into a Pic of colour indices; y is the floor line the piece stands on
def table(p, x, y, c=YELLOW):
    p.rect(x, y - 14, x + 31, y - 12, c)
    p.rect(x, y - 14, x + 31, y - 14, BLACK)
    for lx in (x + 2, x + 28):
        p.rect(lx, y - 11, lx + 1, y, c)
    p.rect(x + 6, y - 20, x + 9, y - 15, WHITE)     # a candlestick on the table
    p.rect(x + 7, y - 23, x + 8, y - 21, YELLOW + B)
    p.ell(x + 18, y - 19, x + 25, y - 15, RED)       # a Christmas pudding

def chair(p, x, y, c=RED, face=1):
    bx = x if face > 0 else x + 9
    p.rect(bx, y - 22, bx + 2, y, c)                 # back
    p.rect(x, y - 10, x + 11, y - 8, c)              # seat
    p.rect(x + (9 if face > 0 else 0), y - 7, x + (11 if face > 0 else 2), y, c)

def armour(p, x, y):
    c = WHITE + B
    p.ell(x + 3, y - 40, x + 12, y - 31, c)          # helmet
    p.rect(x + 5, y - 37, x + 10, y - 36, BLACK)     # visor
    p.rect(x + 2, y - 30, x + 13, y - 17, c)         # body
    p.line([(x + 7, y - 30), (x + 7, y - 17)], BLACK)
    p.rect(x - 1, y - 30, x + 1, y - 18, c)          # arms
    p.rect(x + 14, y - 30, x + 16, y - 18, c)
    p.line([(x + 18, y - 44), (x + 18, y)], WHITE)   # halberd
    p.poly([(x + 18, y - 46), (x + 22, y - 41), (x + 18, y - 40)], WHITE)
    p.rect(x + 3, y - 16, x + 6, y, c)               # legs
    p.rect(x + 9, y - 16, x + 12, y, c)

def clock(p, x, y):
    c = YELLOW
    p.rect(x, y - 44, x + 13, y, c)
    p.rect(x + 1, y - 44, x + 12, y - 44, BLACK)
    p.ell(x + 2, y - 42, x + 11, y - 33, WHITE + B)  # face
    p.line([(x + 6, y - 38), (x + 6, y - 41)], BLACK)
    p.line([(x + 6, y - 38), (x + 9, y - 38)], BLACK)
    p.rect(x + 4, y - 28, x + 9, y - 8, BLACK)       # pendulum window
    p.ell(x + 5, y - 14, x + 8, y - 11, YELLOW + B)

def bookcase(p, x, y):
    c = RED
    p.rect(x, y - 40, x + 23, y, c)
    for sy in (y - 38, y - 27, y - 16):
        for bx in range(x + 2, x + 22, 2):
            h = 8 + ((bx * 7) % 3)
            p.rect(bx, sy + 10 - h, bx, sy + 9, YELLOW + B if (bx // 2) % 3 else WHITE + B)
    p.rect(x + 2, y - 5, x + 21, y - 2, BLACK)

def chest(p, x, y):
    c = YELLOW
    p.rect(x, y - 12, x + 19, y, c)
    p.ell(x, y - 18, x + 19, y - 7, c)
    p.rect(x, y - 12, x + 19, y - 12, BLACK)
    p.rect(x + 8, y - 10, x + 11, y - 7, BLACK)

def sofa(p, x, y, c=MAGENTA):
    p.rect(x, y - 18, x + 39, y - 4, c)
    p.rect(x + 4, y - 10, x + 35, y - 10, BLACK)
    p.ell(x - 3, y - 14, x + 5, y - 3, c)
    p.ell(x + 34, y - 14, x + 42, y - 3, c)
    p.rect(x + 2, y - 3, x + 4, y, BLACK)
    p.rect(x + 35, y - 3, x + 37, y, BLACK)

def barrel(p, x, y):
    p.ell(x, y - 18, x + 13, y, YELLOW)
    p.rect(x + 1, y - 13, x + 12, y - 13, BLACK)
    p.rect(x + 1, y - 5, x + 12, y - 5, BLACK)

def throne(p, x, y):
    c = RED + B
    p.rect(x, y - 34, x + 17, y - 10, c)
    p.rect(x + 3, y - 31, x + 14, y - 12, YELLOW + B)
    p.rect(x - 2, y - 14, x + 19, y - 10, c)
    p.rect(x, y - 9, x + 2, y, c)
    p.rect(x + 15, y - 9, x + 17, y, c)
    for i in range(3):
        p.rect(x + 2 + i * 6, y - 38, x + 4 + i * 6, y - 35, YELLOW + B)

def piano(p, x, y):
    p.rect(x, y - 26, x + 31, y - 6, BLACK)
    p.rect(x + 2, y - 12, x + 29, y - 9, WHITE + B)
    for k in range(x + 3, x + 29, 3):
        p.rect(k, y - 12, k, y - 11, BLACK)
    p.rect(x + 2, y - 5, x + 3, y, BLACK)
    p.rect(x + 28, y - 5, x + 29, y, BLACK)

PIECES = {'table': table, 'chair': chair, 'chairL': lambda p, x, y: chair(p, x, y, face=-1), 'armour': armour,
          'clock': clock, 'bookcase': bookcase, 'chest': chest, 'sofa': sofa, 'barrel': barrel,
          'throne': throne, 'piano': piano}

# furniture per room: (piece, x); every piece stands on the back of the floor
FLOOR = 63                 # round 7: pieces stand at the foot of the back wall
FURN = {
    'CA': [('armour', 48), ('armour', 196), ('table', 84)],
    'CB': [('chair', 104), ('table', 118), ('chairL', 152), ('clock', 212)],
    'CC': [('sofa', 96), ('barrel', 200), ('chest', 222)],
    'CD': [('sofa', 96), ('chair', 60), ('chest', 160)],
    'CE': [('barrel', 96), ('barrel', 112), ('chest', 200)],
    'CF': [('bookcase', 60), ('clock', 196), ('chair', 112)],
    'CG': [('table', 104), ('chair', 90), ('chairL', 138), ('armour', 196)],
    'CH': [('throne', 192), ('armour', 96), ('armour', 176)],
    'CI': [('barrel', 50), ('chest', 96), ('barrel', 200)],
    'CJ': [('sofa', 96), ('clock', 170), ('chair', 196)],
    'CK': [('chest', 60), ('armour', 136)],
    'CL': [('chair', 100), ('table', 116)],
    'CM': [('armour', 96), ('chest', 60)],
    'CN': [('bookcase', 48), ('piano', 180)],
    'CO': [],
    'CP': [('armour', 80), ('armour', 230)],
}
# wall candles per room: (col, row) of the flame; the candle is in the cell below
CANDLES = {
    'CA': [(10, 3), (24, 3)], 'CB': [(13, 2), (24, 2)], 'CC': [(10, 3)], 'CD': [(6, 2), (26, 2)],
    'CE': [(10, 2), (28, 3)], 'CF': [(13, 2), (22, 2)], 'CG': [(10, 3)], 'CH': [(10, 2), (24, 2)],
    'CI': [(20, 4)], 'CJ': [(10, 3)], 'CK': [(9, 2)], 'CL': [(9, 2), (28, 2)], 'CM': [(9, 2), (28, 2)],
    'CN': [(20, 3)], 'CO': [(18, 1)], 'CP': [(10, 2), (29, 2)],
}

FLAME = [  # three flicker frames, 8x8
    [0x10, 0x10, 0x38, 0x38, 0x7C, 0x7C, 0x38, 0x10],
    [0x08, 0x18, 0x18, 0x3C, 0x7C, 0x7C, 0x38, 0x10],
    [0x20, 0x30, 0x30, 0x78, 0x7C, 0x7C, 0x38, 0x10],
]
CANDLE = [0x10, 0x38, 0x38, 0x38, 0x38, 0x38, 0xFE, 0x7C]


# ---------------------------------------------------------------- foreground pieces
# Mid-floor pieces Wormwood can walk behind. Each fills whole character cells
# (two colours per cell), so the game can put them back over him by copying
# the saved background. (piece, col, row) -> top-left cell.
def fg_crate(p, x, y):
    p.rect(x, y, x + 23, y + 23, BLACK)
    p.rect(x + 1, y + 1, x + 22, y + 22, YELLOW)
    for yy in (y + 7, y + 15):
        p.rect(x + 1, yy, x + 22, yy, BLACK)
    p.line([(x + 3, y + 21), (x + 21, y + 2)], BLACK)

def fg_barrel(p, x, y):
    p.rect(x, y, x + 15, y + 23, BLACK)
    p.ell(x, y, x + 15, y + 23, YELLOW)
    for yy in (y + 5, y + 11, y + 18):
        p.rect(x + 1, yy, x + 14, yy, BLACK)
    p.rect(x + 7, y + 1, x + 8, y + 22, BLACK)

def fg_chest(p, x, y):
    p.rect(x, y, x + 23, y + 15, BLACK)
    p.ell(x + 1, y, x + 22, y + 9, RED)
    p.rect(x + 1, y + 5, x + 22, y + 14, RED)
    p.rect(x + 1, y + 6, x + 22, y + 6, BLACK)
    p.rect(x + 10, y + 8, x + 13, y + 11, BLACK)

def fg_plant(p, x, y):
    p.rect(x, y, x + 15, y + 23, BLACK)
    for (a, b, c, d) in ((2, 0, 9, 10), (6, 2, 14, 12), (1, 5, 8, 14), (5, 7, 12, 15)):
        p.ell(x + a, y + b, x + c, y + d, GREEN + B)
    p.rect(x + 7, y + 10, x + 8, y + 15, BLACK)
    p.poly([(x + 2, y + 16), (x + 13, y + 16), (x + 11, y + 23), (x + 4, y + 23)], RED)

def fg_drum(p, x, y):
    p.rect(x, y, x + 23, y + 15, BLACK)
    p.ell(x + 1, y, x + 22, y + 5, CYAN + B)
    p.rect(x + 1, y + 3, x + 22, y + 13, CYAN + B)
    p.ell(x + 1, y + 10, x + 22, y + 15, CYAN + B)
    for i in range(0, 20, 5):
        p.line([(x + 2 + i, y + 5), (x + 6 + i, y + 12)], BLACK)

import furniture2 as _f2                 # round 7: shaded furniture
PIECES = _f2.PIECES
fg_crate, fg_barrel, fg_chest, fg_plant, fg_drum = _f2.fg_crate, _f2.fg_barrel, _f2.fg_chest, _f2.fg_plant, _f2.fg_drum
FG_PIECES = {'crate': (fg_crate, 3, 3), 'barrel': (fg_barrel, 2, 3), 'chest': (fg_chest, 3, 2),
             'plant': (fg_plant, 2, 3), 'drum': (fg_drum, 3, 2)}
FG = {
    'CA': [('plant', 6, 9), ('plant', 26, 9)],
    'CB': [('crate', 13, 9)],
    'CC': [('barrel', 11, 9), ('chest', 22, 10)],
    'CD': [('plant', 8, 9), ('crate', 23, 9)],
    'CE': [('crate', 13, 9)],
    'CF': [('barrel', 18, 9)],
    'CG': [('chest', 14, 10), ('plant', 27, 9)],
    'CH': [('plant', 6, 9), ('plant', 22, 9)],
    'CI': [('crate', 15, 9)],
    'CJ': [('drum', 7, 10), ('barrel', 23, 9)],
    'CK': [('barrel', 6, 9)],
    'CL': [('crate', 16, 9)],
    'CM': [('barrel', 12, 9)],
    'CN': [('drum', 14, 10)],
    'CO': [('chest', 22, 10)],
    'CP': [('plant', 8, 9), ('plant', 22, 9)],
}
# the minstrels' gallery banisters: Wormwood can walk along the gallery behind them
BANISTER = (5, 3, 14, 6)
def fg_rects(key):
    """[(col, row, w, h)] for the game"""
    if key == 'CO':
        return [BANISTER] + [(c, r, FG_PIECES[n][1], FG_PIECES[n][2]) for n, c, r in FG[key]]
    return [(c, r, FG_PIECES[n][1], FG_PIECES[n][2]) for n, c, r in FG.get(key, [])]

def lay_floor(p, scr):
    """round 7: flagstones (and the stone front edge) in every cell that was plain floor"""
    import floor_art
    g = floor_art.floor_pixels()
    paper = {0x38: WHITE, 0x78: WHITE + B, 0x10: RED}
    cells = []
    for r in range(8, 17):
        want = 0x0C if r < 15 else 0x10
        for c in range(32):
            if scr[6144 + r * 32 + c] != want: continue
            cells.append((r, c))
            pp = paper[floor_art.ROW_ATTR[r - 8]]
            for y in range(r * 8, r * 8 + 8):
                for x in range(c * 8, c * 8 + 8):
                    p.px(x, y, BLACK if g[y - 64][x] else pp)
    return cells

def mark_floor(d, cells):
    """cells that are still exactly the shared floor become markers (the game fills them in)"""
    import floor_art
    g = floor_art.floor_pixels()
    n = 0
    for r, c in cells:
        want = floor_art.ROW_ATTR[r - 8]
        if d[6144 + r * 32 + c] != want: continue
        same = all(d[scraddr(y) + c] == sum(g[y - 64][c * 8 + b] << (7 - b) for b in range(8))
                   for y in range(r * 8, r * 8 + 8))
        if not same: continue
        for y in range(r * 8, r * 8 + 8): d[scraddr(y) + c] = 0
        d[6144 + r * 32 + c] = floor_art.FLOOR_MARK if r < 15 else floor_art.FRONT_MARK
        n += 1
    return n

def decorate(scr, key):
    p = load_scr_pic_bytes(scr)
    cells = lay_floor(p, scr) if key != 'CK' else []
    castle_doors.fix(p, key)
    for name, x in FURN.get(key, []):
        PIECES[name](p, x, FLOOR)
    import floor_art
    for name, c, r in FG.get(key, []):
        f, w, h = FG_PIECES[name]
        # round 7: the piece sits on plain floor colour (no black box); its own
        # dark pixels become floor colour too, so each cell is piece + floor
        tmp = Pic(256, 192, bg=255)
        f(tmp, c * 8, r * 8)
        for y in range(r * 8, r * 8 + h * 8):
            pp = {0x38: WHITE, 0x78: WHITE + B}.get(floor_art.ROW_ATTR[y // 8 - 8], WHITE)
            for x in range(c * 8, c * 8 + w * 8):
                v = tmp.get(x, y)
                p.px(x, y, pp if v in (255, BLACK) else v)
    if key == 'CO':                     # the doorway to the Wall of Time, where a painting was
        p.rect(152, 16, 203, 47, RED)
        p.ell(168, 22, 199, 46, MAGENTA)
        p.rect(168, 34, 199, 69, MAGENTA)
        p.ell(171, 25, 196, 46, BLACK)
        p.rect(171, 36, 196, 69, BLACK)
    d = p.to_scr(17)
    # keep the original panel/bottom rows exactly
    for y in range(136, 192):
        a = scraddr(y)
        d[a:a + 32] = scr[a:a + 32]
    d[6144 + 17 * 32:6912] = scr[6144 + 17 * 32:6912]
    if cells:
        mark_floor(d, cells)
        row16 = [d[6144 + 16 * 32 + c] for c in range(32)]
        import floor_art
        assert all(a == floor_art.FRONT_MARK for a in row16), (key, row16)
    draw_map(d, key)
    flames = []
    for (c, r) in CANDLES.get(key, []):
        paper = (d[6144 + r * 32 + c] >> 3) & 7
        fl_ink = 2 if paper == 6 else 6
        st_ink = 7 if paper != 7 else 0
        if paper == fl_ink: paper = 0
        for i in range(8):
            d[scraddr(r * 8 + i) + c] = FLAME[0][i]
            d[scraddr(r * 8 + 8 + i) + c] = CANDLE[i]
        d[6144 + r * 32 + c] = 0x40 | (paper << 3) | fl_ink
        d[6144 + (r + 1) * 32 + c] = 0x40 | (paper << 3) | st_ink
        flames.append(scraddr(r * 8) + c + 0x4000)
    return d, flames

def load_scr_pic_bytes(d):
    P = Pic(256, 192)
    for y in range(192):
        a = scraddr(y)
        for x in range(256):
            at = d[6144 + (y // 8) * 32 + x // 8]
            br = 8 if at & 64 else 0
            on = d[a + x // 8] & (0x80 >> (x & 7))
            c = ((at & 7) if on else ((at >> 3) & 7))
            P.im.putpixel((x, y), c + (br if c else 0))
    return P
