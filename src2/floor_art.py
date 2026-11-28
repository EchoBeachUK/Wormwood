# Round 7: the castle floor, drawn once and shared by every castle room.
# Flagstones in perspective (lines 64..119) and a stone front edge (120..135).
# The game unpacks it into the bottom third of the screen and copies it into
# the cells each room marks as floor.
import math

FLOOR_MARK = 0x09      # blue on blue: a floor cell to fill (rows 8..14)
FRONT_MARK = 0x12      # red on red: the front edge (rows 15..16)
# final colours per row 8..16: grey stone, brighter nearer the front; a red-brown front edge
ROW_ATTR = [0x38, 0x38, 0x38, 0x78, 0x78, 0x78, 0x78, 0x10, 0x10]

VY = 18                # vanishing line
Y0, Y1 = 64, 119       # floor lines

def floor_pixels():
    """72 lines x 256: 1 = ink (black)"""
    g = [[0] * 256 for _ in range(72)]
    # depth bands: equal steps of 1/(y-VY)
    za, zb = 1 / (Y0 - VY), 1 / (Y1 + 1 - VY)
    joints = [round(VY + 1 / (za + (zb - za) * i / 6)) for i in range(7)]
    def col_of(x, y):
        # which column band (in front-line units of 32 px) x is at, on line y
        f = (y - VY) / (Y1 + 1 - VY)
        return math.floor(((x - 128) / f + 128 + 16) / 32)
    for y in range(Y0, Y1 + 1):
        band = sum(1 for j in joints if y >= j)
        for x in range(256):
            c = col_of(x, y); c2 = col_of(x + 1, y)
            on = 0
            if c != c2 or y in joints:
                on = 1                                  # mortar
            elif (c + band) & 1:                        # darker stones: light dither
                on = 1 if ((x + y) & 1) == 0 and (y & 1) == 0 else 0
            else:                                       # pale stones: a few grains
                on = 1 if ((x * 7 + y * 13) % 29) == 0 else 0
            # a soft highlight under each joint
            g[y - 64][x] = on
    # the front edge: big stone blocks
    for y in range(120, 136):
        for x in range(256):
            yy = y - 120
            on = 0
            if yy in (0, 8): on = 1
            elif (x + (4 if yy < 8 else 20)) % 32 == 0: on = 1
            elif yy in (1, 9): on = 0
            else: on = 1 if ((x + y) & 1) == 0 and (yy % 8) >= 5 else 0   # shadowed lower half
            g[y - 64][x] = on
    return g

def blob():
    """2048 bytes in screen-third layout: lines 64..127 (rows 8..15)"""
    g = floor_pixels()
    d = bytearray(2048)
    for l in range(64):
        r, k = l // 8, l % 8
        for c in range(32):
            v = 0
            for b in range(8):
                v |= g[l][c * 8 + b] << (7 - b)
            d[k * 256 + r * 32 + c] = v
    return d

def front_row16():
    """8 bytes per pixel line of row 16 (lines 128..135) - the pattern repeats every 32 px"""
    g = floor_pixels()
    return [[sum(g[64 + k][c * 8 + b] << (7 - b) for b in range(8)) for c in range(4)] for k in range(8)]
