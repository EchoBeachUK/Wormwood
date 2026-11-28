def cabinet():
    d = bytearray(6912)
    def setattr_(r, c, v):
        d[6144 + r * 32 + c] = v
    def pix(x, y):
        a = ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2)
        d[a + (x >> 3)] |= 0x80 >> (x & 7)
    for r in range(18):
        for c in range(32):
            setattr_(r, c, 0)
    # cabinet body: magenta paper rows 1..16, cols 3..28
    for r in range(0, 17):
        for c in range(3, 29):
            setattr_(r, c, (3 << 3) | 7 | 64)
    # chasing light bulbs round the edge (circles)
    import math
    def bulb(cx, cy):
        for y in range(-3, 4):
            for x in range(-3, 4):
                if x * x + y * y <= 9:
                    pix(cx + x, cy + y)
    for c in range(4, 28, 2):
        bulb(c * 8 + 4, 4)
        bulb(c * 8 + 4, 132)
        setattr_(0, c, (3 << 3) | 6 | 64)
        setattr_(16, c, (3 << 3) | 6 | 64)
    for r in range(2, 17, 2):
        bulb(3 * 8 + 4, r * 8 + 4)
        bulb(28 * 8 + 4, r * 8 + 4)
        setattr_(r, 3, (3 << 3) | 6 | 64)
        setattr_(r, 28, (3 << 3) | 6 | 64)
    # reel windows: black paper rows 4..12, cols 7..9 / 14..16 / 21..23 with white frame
    for rc in (7, 14, 21):
        for r in range(4, 13):
            for c in range(rc, rc + 3):
                setattr_(r, c, 7 | 64)
        # frame around (1px lines) on the magenta cells
        x0, x1 = rc * 8 - 3, (rc + 3) * 8 + 2
        y0, y1 = 4 * 8 - 3, 13 * 8 + 2
        for x in range(x0, x1 + 1):
            pix(x, y0); pix(x, y1)
        for y in range(y0, y1 + 1):
            pix(x0, y); pix(x1, y)
    # win line arrows at row 8 (middle symbol rows 7..9)
    for i in range(7):
        for y in range(68 - i, 69 + i):
            pix(5 * 8 + 2 + i, y)
            pix(26 * 8 + 5 - i, y)
    for c in (5, 26):
        for r in (8,):
            setattr_(r, c, (3 << 3) | 6 | 64)
    # coin slot / handle
    for y in range(110, 126):
        for x in range(232, 236):
            pix(x, y)
    return d
