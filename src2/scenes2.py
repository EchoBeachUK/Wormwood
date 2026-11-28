# Round 7: better outdoor scenery. Replaces the shared sky / hills / ground /
# cloud helpers in scenes.py with shaded, textured versions (ordered dither, so
# the pictures still pack well), and adds detail to individual scenes.
import random, math
from zxpic import *
import scenes

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def on(x, y, t):
    return BAYER[y & 3][x & 3] < t * 16

def haze(p, y0, y1, sky=CYAN + B, mist=WHITE + B):
    """sky fading to white towards the horizon (y1)"""
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0) * 0.6
        for x in range(256):
            if p.get(x, y) == sky and on(x, y, t): p.px(x, y, mist)

def hill_line(seed, y0, amp, w=256):
    rnd = random.Random(seed)
    ph = rnd.random() * 6
    return [y0 + amp * math.sin(x / 40.0 + ph) + amp * 0.5 * math.sin(x / 17.0 + ph * 2) for x in range(w)]

def sky_hills(sky=CYAN + B, far=GREEN, near=GREEN + B, seed=1, y_far=50, y_near=70):
    p = Pic(bg=sky)
    haze(p, max(0, y_far - 34), y_far + 10)
    hf = hill_line(seed, y_far, 8); hn = hill_line(seed + 7, y_near, 6)
    for x in range(256):                                    # far hills: dark green, grey snow caps
        top = int(hf[x])
        for y in range(top, 136):
            d = y - top
            c = far
            p.px(x, y, c)
        p.px(x, top, BLACK)
    for x in range(256):                                    # near hills: snowy crest, dark grass texture
        top = int(hn[x])
        for y in range(top, 136):
            d = y - top
            c = near
            if near == GREEN + B:
                if d < 2 or (d < 6 and on(x, y, 0.6 - d / 10)): c = WHITE + B
                elif d > 8 and (x % 8, y % 6) in ((1, 2), (5, 5)): c = BLACK
            p.px(x, y, c)
        p.px(x, top, BLACK)
    return p

def ground(p, y0=104, c1=BLACK, c2=GREEN + B, path=None):
    rnd = random.Random(y0)
    for y in range(y0, 136):
        d = y - y0
        for x in range(256):
            c = c2
            if d < 4 and on(x, y, 0.75 - d * 0.18): c = WHITE + B      # frost at the far edge
            elif d > 4 and (x % 6, y % 4) in ((0, 1), (3, 3)): c = c1
            p.px(x, y, c)
    for i in range(45):                                               # grass tufts
        x, y = rnd.randrange(2, 254), rnd.randrange(y0 + 8, 134)
        p.px(x - 1, y - 1, c1); p.px(x + 1, y - 1, c1); p.px(x, y - 2, c1); p.px(x, y, c1)
    p.line([(0, y0), (255, y0)], BLACK)
    if path:
        p.rect(0, y0 + 10, 255, y0 + 22, path)

def clouds(p, seed, n=3, c=WHITE + B, shade=CYAN + B):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.randrange(10, 200), rnd.randrange(4, 28)
        blobs = [(x + k * 9, y + (k % 2) * 3 - (3 if k in (1, 2) else 0), 16, 11) for k in range(4)]
        for bx, by, w, h in blobs:
            p.ell(bx, by, bx + w, by + h, c)
        bottom = y + 13
        for yy in range(bottom - 5, bottom + 1):                     # a shaded underside
            for xx in range(x - 1, x + 45):
                if p.get(xx, yy) == c and on(xx, yy, (yy - bottom + 5) / 8): p.px(xx, yy, shade)

def install():
    scenes.sky_hills = sky_hills
    scenes.ground = ground
    scenes.clouds = clouds
