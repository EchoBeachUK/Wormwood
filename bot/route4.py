# Plays the whole game on the current build, goal by goal, using the
# round-2 route (route3) as the plan: walk to the same places, press the
# same action keys, and dismiss whatever speech comes up.
import sys, re, json, os
sys.path.insert(0, '/root/work/bot'); sys.path.insert(0, '/root/work/src2')
from bot import Bot
LST = '/root/work/src2/wormwood.lst'

def addr(name):
    for l in open(LST):
        m = re.match(r'\s*\d+\+?\s+([0-9A-F]{4})\s+(?:[0-9A-F]{2} )*\s*%s:' % re.escape(name), l)
        if m: return int(m.group(1), 16)
    raise KeyError(name)

def local(parent, lab):
    """address of a local label .lab after parent:"""
    seen = False
    for l in open(LST):
        if re.match(r'\s*\d+\+?\s+[0-9A-F]{4}\s+(?:[0-9A-F]{2} )*\s*%s:' % parent, l): seen = True
        elif seen:
            m = re.match(r'\s*\d+\+?\s+([0-9A-F]{4})\s+(?:[0-9A-F]{2} )*\s*\.%s:' % lab, l)
            if m: return int(m.group(1), 16)
    raise KeyError(parent + '.' + lab)

def old_plan():
    """trace route3 on the round-2 build -> list of steps"""
    src = open('/root/work/scripts/route3.py').read(); ns = {}
    exec(src.split('\nif __name__')[0], ns)
    b = Bot('/mnt/project-files/wormwood/128k/wormwood128.sna', '/tmp/claude-0/botold')
    INTRO = [('tap', 'M', 150), ('tap', '1', 80), ('tap', 'M', 60), ('tap', 'M', 60), ('tap', 'M', 60)]
    b.run(40)
    for a in INTRO: b.run(4, a[1]); b.run(a[2] - 4)
    MAIN = 0x6b82
    plan = []
    for a in ns['R']:
        pc0 = b.pc; r0 = b.room
        if a[0] == 'hold': b.run(a[2], a[1]); b.run(2); plan.append(('walk', a[1], b.room, b.px))
        elif a[0] == 'tap':
            b.run(4, a[1]); b.run((a[2] if len(a) > 2 else 30) - 4)
            if a[1] == 'Q' or (a[1] == 'M' and pc0 == MAIN):
                plan.append(('key', a[1], r0))
        elif a[0] == 'wait': b.run(a[1])
        elif a[0] == 'mark': plan.append(('mark', a[1]))
    return plan

class Player:
    def __init__(s, sna, verbose=True):
        s.b = Bot(sna)
        s.MAIN = {addr('main_loop'), addr('main_loop') + 1}
        w = local('wait_or_key', 'w'); s.SAY = {w, w + 1, w + 2}
        w = local('wait_key', 'w'); s.SAY |= {w, w + 1}
        a = local('ask_i', 'w'); s.ASK = {a, a + 1}
        t = local('title', 'sel'); s.TITLE = set(range(t, t + 0x80))
        s.marks = {}; s.v = verbose
    def state(s):
        pc = s.b.pc
        return 'main' if pc in s.MAIN else 'title' if pc in s.TITLE else 'say' if pc in s.SAY else 'ask' if pc in s.ASK else 'busy'
    def settle(s, quiet=12, limit=3000):
        """dismiss speech until the main loop has been idle for a while"""
        n = 0; f0 = s.b.frame
        while n < quiet:
            st = s.state()
            if st == 'title': return
            if st in ('say', 'ask'):
                s.b.run(4, 'M'); s.b.run(8); n = 0
            else:
                s.b.run(2); n = n + 2 if st == 'main' else 0
            if s.b.frame - f0 > limit: raise RuntimeError('stuck at frame %d pc %04x' % (s.b.frame, s.b.pc))
    def walk(s, key, room, px, limit=900):
        f0 = s.b.frame
        while not (s.b.room == room and s.b.px == px):
            st = s.state()
            if st in ('say', 'ask'): s.b.run(4, 'M'); s.b.run(8)
            else: s.b.run(1, key)
            if s.b.frame - f0 > limit:
                raise RuntimeError('walk %s to %d,%d: at %d,%d frame %d' % (key, room, px, s.b.room, s.b.px, s.b.frame))
        s.b.run(2)
    def castle(s):
        return 15 <= s.b.room <= 30
    def door(s, room0):
        """UP: outside, tap it; in the castle walk up to the back wall and through"""
        if not s.castle():
            s.b.run(4, 'Q'); s.b.run(10); return
        f0 = s.b.frame
        while s.b.room == room0 and s.state() not in ('say', 'ask') and s.b.frame - f0 < 120:
            s.b.run(1, 'Q')
        s.b.run(4)
    def cgo(s, target, limit=4000):
        """walk through the castle to room target (by the plan's doors)"""
        import castle_art as CA
        f0 = s.b.frame
        L = lambda r: 'ABCDEFGHIJKLMNOP'[r - 15]
        while s.b.room != target:
            if s.b.frame - f0 > limit: raise RuntimeError('cgo %d stuck in %d' % (target, s.b.room))
            # breadth-first path
            prev = {L(s.b.room): None}; q = [L(s.b.room)]
            while q:
                k = q.pop(0)
                for kind, n in CA.neighbours(k).items():
                    if n not in prev: prev[n] = (k, kind); q.append(n)
            k = L(target)
            while prev[k][0] != L(s.b.room): k = prev[k][0]
            kind = prev[k][1]
            r0 = s.b.room
            if kind == 'F':
                key = 'A'
            else:
                lo, hi = CA.DOORX[L(r0)][kind]
                x = max(4, min(224, ((lo + hi) // 2 - 12) // 4 * 4))
                s.cwalk(x); key = 'Q'
            f1 = s.b.frame
            while s.b.room == r0 and s.b.frame - f1 < 200:
                if s.state() in ('say', 'ask'): raise RuntimeError('door %s in %d says something' % (kind, r0))
                s.b.run(1, key)
            s.b.run(4); s.settle()
    def cwalk(s, x):
        """castle: walk to x (down off the gallery first)"""
        while s.b.prow < 3: s.b.run(1, 'A')
        while s.b.px != x:
            s.b.run(1, 'P' if s.b.px < x else 'O')
        s.b.run(2)
    def play(s, plan, upto=None, shots=()):
        b = s.b
        b.run(40)
        for k, n in (('M', 150), ('1', 80), ('!', 60), ('M', 60), ('M', 60)):
            b.run(4, k); b.run(n - 4)
        s.settle()
        i = 0
        while i < len(plan):
            p = plan[i]
            if p[0] == 'mark':
                s.marks[p[1]] = b.frame
                if s.v: print('%-10s frame %5d room %2d px %3d row %d' % (p[1], b.frame, b.room, b.px, b.prow), flush=True)
                if p[1] in shots: b.run(1, shot='/root/work/shots/r4_' + p[1])
                if p[1] == upto: return
                if p[1] == 'mach':      # the fruit machine: same presses as before
                    for _ in range(6): b.run(4, 'M'); b.run(136)
                    s.settle()
            elif p[0] == 'cgo':
                s.cgo(p[1]); s.cwalk(p[2]); s.settle()
            elif p[0] == 'walk':
                s.walk(p[1], p[2], p[3])
                s.settle()
            elif p[0] == 'key':
                if s.state() != 'main': s.settle()
                if p[1] == 'Q': s.door(b.room)
                else: b.run(4, 'M'); b.run(6)
                if not (i + 1 < len(plan) and plan[i + 1] == ('mark', 'mach')): s.settle()
            i += 1

def castle_plan(plan):
    """round 4: the castle doors follow the maps, so the castle part is re-planned"""
    a = plan.index(('mark', 'castle')); b = plan.index(('mark', 'space'))
    C = [('mark', 'castle'), ('cgo', 15, 68), ('key', 'M', 15), ('mark', 'spB'),
         ('cgo', 16, 196), ('key', 'M', 16), ('mark', 'spC'),
         ('cgo', 19, 164), ('key', 'M', 19), ('mark', 'spR'),
         ('cgo', 24, 116), ('key', 'M', 24), ('mark', 'tongs'),
         ('cgo', 23, 68), ('key', 'M', 23), ('mark', 'spG'),
         ('cgo', 27, 112), ('key', 'Q', 27), ('key', 'Q', 27), ('mark', 'podual'),
         ('cgo', 29, 160), ('key', 'M', 29), ('mark', 'hoot'),
         ('cgo', 25, 160), ('key', 'Q', 25), ('mark', 'mach'), ('key', 'M', 25), ('mark', 'won'), ('key', 'M', 25),
         ('cgo', 30, 112), ('mark', 'cp'), ('key', 'Q', 30)]
    return plan[:a] + C + plan[b:]

if __name__ == '__main__':
    PF = '/root/work/bot/plan.json'
    if not os.path.exists(PF): json.dump(old_plan(), open(PF, 'w'))
    plan = castle_plan([tuple(p) for p in json.load(open(PF))])
    upto = sys.argv[1] if len(sys.argv) > 1 else None
    shots = sys.argv[2].split(',') if len(sys.argv) > 2 else ()
    os.makedirs('/root/work/shots', exist_ok=True)
    P = Player('/root/work/src2/wormwood.sna')
    try:
        P.play(plan, upto, shots)
    finally:
        b = P.b
        print('END frame', b.frame, 'room', b.room, 'px', b.px, 'state', P.state(), b.out.strip()[:80])
        open('/root/work/bot/keyspec.txt', 'w').write(','.join(b.spec) + '\n%d\n' % b.frame)
