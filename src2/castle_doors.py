# Round 6: the castle doors are redrawn to match the map exactly as it is shown.
# On the map, UP is the back wall of the room picture, LEFT and RIGHT are the side
# walls and DOWN is out of the front of the room. Doors that lead nowhere on the map
# are painted out; doors the map needs are painted in.
#
# Works on the colour picture (castle_art.load_scr_pic_bytes) before furniture.

# side wall geometry, the same in all of Steve's castle pictures
def ltop(x): return 1 + (x - 41) * 6 / 43           # left wall: top edge
def lbot(x): return 63 - (x - 40) * 4 / 44          #            bottom edge
def rtop(x): return 7 - (x - 227) * 7 / 19          # right wall: top edge
def rbot(x): return 60 + (x - 227) * 3 / 19         #             bottom edge

def common(p, x0, x1, y0, y1):
    h = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = p.get(x, y); h[c] = h.get(c, 0) + 1
    return max(h, key=h.get)

def erase_left(p, wall, x0=41, x1=83):
    for x in range(x0, x1 + 1):
        for y in range(int(ltop(x)) + 3, int(lbot(x)) - 1):
            p.px(x, y, wall)

def erase_right(p, wall, x0=228, x1=246):
    for x in range(x0, x1 + 1):
        for y in range(int(rtop(x)) + 3, int(rbot(x)) - 1):
            p.px(x, y, wall)

def _side_door(p, xn, xf, top, bot, wall, door):
    """a door in perspective between near edge xn and far edge xf"""
    def shape(inset):
        pts = []
        lo, hi = min(xn, xf), max(xn, xf)
        for x in range(lo + inset, hi - inset + 1):
            t = (x - xn) / (xf - xn)
            yt = top(t) + inset
            yb = bot(x) - 2
            # rounded top: an arch across the door
            u = (x - lo) / max(1, hi - lo)
            yt += 4 * (2 * u - 1) ** 2
            for y in range(int(round(yt)), int(yb) + 1):
                pts.append((x, y))
        return pts
    for x, y in shape(0): p.px(x, y, door)
    for x, y in shape(1): p.px(x, y, wall)
    for x, y in shape(2): p.px(x, y, door)

def door_left(p, wall, door):
    # near edge x 50 (taller), far edge x 72
    _side_door(p, 50, 72, lambda t: 16 + 5 * t, lbot, wall, door)

def door_right(p, wall, door):
    _side_door(p, 245, 231, lambda t: 15 + 5 * t, rbot, wall, door)

def door_back(p, x0, wall, door, w=32, top=22, bot=63):
    """an arched doorway in the back wall, x0..x0+w-1"""
    r = w // 2
    cx = x0 + r - 0.5
    for inset, c in ((0, door), (1, wall), (2, door)):
        for x in range(x0 + inset, x0 + w - inset):
            dx = abs(x - cx)
            rr = r - inset
            yt = top + inset + r - (max(0, rr * rr - dx * dx)) ** 0.5
            for y in range(int(round(yt)), bot + 1):
                p.px(x, y, c)

def copy_block(p, sx, sy, w, h, dx, dy):
    tmp = [[p.get(sx + i, sy + j) for i in range(w)] for j in range(h)]
    for j in range(h):
        for i in range(w):
            p.px(dx + i, dy + j, tmp[j][i])

# x ranges (Wormwood's centre) for each door, used by the game. In room A the back
# door is the castle gate, out to the island.
LEFT = (40, 72)
RIGHT = (226, 256)
DOORX = {'A': {'B': (142, 174), 'R': RIGHT}, 'B': {'L': LEFT, 'R': RIGHT}, 'C': {'L': LEFT}, 'D': {},
         'E': {'B': (144, 176)}, 'F': {'B': (140, 172), 'R': RIGHT}, 'G': {'L': LEFT},
         'H': {'B': (136, 168)}, 'I': {'R': RIGHT}, 'J': {'L': LEFT}, 'K': {'B': (96, 128)},
         'L': {'B': (196, 224)}, 'M': {'B': (196, 224)}, 'N': {'B': (140, 164), 'R': RIGHT},
         'O': {'L': (36, 64), 'B': (168, 196), 'R': RIGHT}, 'P': {'L': LEFT, 'B': (196, 224)}}

def fix(p, key):
    """paint the doors of castle room key ('CA'..'CP')"""
    k = key[1]
    wl = common(p, 41, 46, 15, 55)            # the left wall colour
    if k == 'B':
        copy_block(p, 104, 8, 40, 52, 144, 8)  # wallpaper over the old back door
        door_left(p, wl, 0)
    elif k == 'C':
        door_left(p, wl, 0)
    elif k == 'D':
        erase_right(p, 6)
    elif k == 'E':
        erase_left(p, wl)
        copy_block(p, 168, 0, 24, 64, 144, 0)  # clear the socks in the middle
        door_back(p, 144, 1, 0)
    elif k == 'F':
        erase_left(p, wl)
        door_right(p, wl, 1)
    elif k == 'G':
        erase_right(p, 2)
        door_left(p, wl, 0)
    elif k == 'H':
        erase_left(p, wl)
        erase_right(p, wl)
        door_back(p, 136, 14, 2)
    elif k == 'I':
        copy_block(p, 96, 8, 44, 56, 144, 8)   # cave wall over the old arch
        copy_block(p, 100, 8, 12, 56, 186, 8)
    elif k == 'J':
        erase_right(p, 2)
        door_left(p, wl, 0)
    elif k == 'K':
        erase_left(p, wl)
        erase_right(p, wl)
        door_back(p, 96, 9, 2)
    elif k == 'L':
        erase_left(p, wl)
        erase_right(p, wl)
        p.rect(190, 8, 223, 60, 0)             # the hook goes: a door in its place
        door_back(p, 192, 0, 2, w=32)
    elif k == 'M':
        erase_left(p, wl)
        door_back(p, 192, 0, 2, w=32)
    elif k == 'N':
        erase_left(p, wl)
        door_right(p, wl, 0)
    elif k == 'O':
        door_right(p, common(p, 232, 244, 20, 50), 0)
    elif k == 'P':
        door_back(p, 192, 2, 1, w=32)
