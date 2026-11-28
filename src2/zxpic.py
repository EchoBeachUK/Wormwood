# Simple Spectrum picture maker: draw with colour indices 0..7 (+8 = bright), convert to .scr
import random, math
from PIL import Image, ImageDraw
ROM = open('/root/tools/48.rom', 'rb').read()
BLACK, BLUE, RED, MAGENTA, GREEN, CYAN, YELLOW, WHITE = range(8)
B = 8  # add for bright
PAL = [(0,0,0),(0,0,205),(205,0,0),(205,0,205),(0,205,0),(0,205,205),(205,205,0),(205,205,205)]
PALB = [(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)]

class Pic:
    def __init__(s, w=256, h=136, bg=0):
        s.im = Image.new('P', (w, h), bg)
        s.d = ImageDraw.Draw(s.im)
        s.w, s.h = w, h
    def rect(s, x0, y0, x1, y1, c, outline=None):
        s.d.rectangle([x0, y0, x1, y1], fill=c, outline=outline)
    def poly(s, pts, c, outline=None):
        s.d.polygon(pts, fill=c, outline=outline)
    def line(s, pts, c, w=1):
        s.d.line(pts, fill=c, width=w)
    def ell(s, x0, y0, x1, y1, c, outline=None):
        s.d.ellipse([x0, y0, x1, y1], fill=c, outline=outline)
    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((int(x), int(y)), c)
    def get(s, x, y):
        return s.im.getpixel((x, y))
    def text8(s, x, y, txt, c, bold=False):
        for i, ch in enumerate(txt):
            o = 0x3D00 + (ord(ch) - 32) * 8
            for r in range(8):
                v = ROM[o + r]
                if bold: v |= v >> 1
                for b in range(8):
                    if v & (0x80 >> b): s.px(x + i * 8 + b, y + r, c)
    def text4(s, x, y, txt, c):
        import font4
        font4.render(txt, x, y, lambda a, b: s.px(a, b, c))
    def sign(s, x, y, txt, c, paper=BLACK):
        w = len(txt) * 4
        x0, y0 = (x // 8) * 8, (y // 8) * 8
        x1 = ((x + w + 7) // 8) * 8 - 1
        s.rect(x0, y0, x1, y0 + 7, paper)
        s.text4(x0 + (x1 - x0 + 1 - w) // 2 + 1, y0, txt, c)
    def hills(s, y0, amp, c, seed, outline=None, step=8):
        rnd = random.Random(seed)
        pts = [(0, s.h)]
        ph = rnd.random() * 6
        for x in range(0, s.w + step, step):
            y = y0 + amp * math.sin(x / 40.0 + ph) + amp * 0.5 * math.sin(x / 17.0 + ph * 2)
            pts.append((x, y))
        pts.append((s.w, s.h))
        s.poly(pts, c)
        if outline is not None:
            s.line(pts[1:-1], outline)
    def dither(s, x0, y0, x1, y1, c1, c2, pat=1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if pat == 1: on = (x + y) & 1
                elif pat == 2: on = (x & 1) and (y & 1)
                else: on = ((x * 7 + y * 13) % 5) == 0
                s.px(x, y, c1 if on else c2)
    def to_scr(s, rows=17):
        """convert to 6912 bytes; picture occupies the top rows; the rest black"""
        d = bytearray(6912)
        W, H = s.w, min(s.h, rows * 8)
        pix = s.im.load()
        for cy in range(H // 8):
            for cx in range(32):
                hist = {}
                for y in range(8):
                    for x in range(8):
                        c = pix[cx * 8 + x, cy * 8 + y]
                        hist[c] = hist.get(c, 0) + 1
                order = sorted(hist.items(), key=lambda kv: -kv[1])
                paper = order[0][0]
                ink = order[1][0] if len(order) > 1 else paper
                # prefer a dark paper when ink is black?  keep simple
                bright = 1 if ((paper & 8) or (ink & 8)) else 0
                pp, ii = paper & 7, ink & 7
                if pp == ii and len(order) > 2:
                    ink = order[2][0]; ii = ink & 7
                for y in range(8):
                    yy = cy * 8 + y
                    a = ((yy & 0xC0) << 5) | ((yy & 7) << 8) | ((yy & 0x38) << 2)
                    v = 0
                    for x in range(8):
                        c = pix[cx * 8 + x, yy]
                        if c != paper and ((c & 7) != pp):
                            # closest of ink/paper -> ink if not paper colour
                            v |= 0x80 >> x
                    d[a + cx] = v
                d[6144 + cy * 32 + cx] = (bright << 6) | (pp << 3) | ii
        return d

def scr_to_png(d, path, scale=2):
    im = Image.new('RGB', (256, 192))
    p = im.load()
    for y in range(192):
        a = ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2)
        for x in range(256):
            at = d[6144 + (y // 8) * 32 + x // 8]
            pal = PALB if at & 64 else PAL
            on = d[a + x // 8] & (0x80 >> (x & 7))
            p[x, y] = pal[at & 7] if on else pal[(at >> 3) & 7]
    im.resize((256 * scale, 192 * scale), Image.NEAREST).save(path)

def load_scr_pic(path):
    """load a .scr into a Pic of colour indices (for editing)"""
    d = open(path, 'rb').read()
    P = Pic(256, 192)
    for y in range(192):
        a = ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2)
        for x in range(256):
            at = d[6144 + (y // 8) * 32 + x // 8]
            br = 8 if at & 64 else 0
            on = d[a + x // 8] & (0x80 >> (x & 7))
            P.im.putpixel((x, y), ((at & 7) if on else ((at >> 3) & 7)) + br)
    return P
