# Walk through every castle door both ways, and out of the castle gate and back.
import sys, json, shutil
sys.path.insert(0, '/root/work/bot'); sys.path.insert(0, '/root/work/src2')
from route4 import Player, castle_plan
import castle_art as CA
plan = castle_plan([tuple(p) for p in json.load(open('/root/work/bot/plan.json'))])
P = Player('/root/work/src2/wormwood.sna', verbose=False)
P.b.tmp = '/tmp/claude-0/bot_dt'; import os; os.makedirs(P.b.tmp, exist_ok=True)
LATE = len(sys.argv) > 1
P.play(plan, 'won' if LATE else 'castle')
b = P.b
L = lambda r: 'ABCDEFGHIJKLMNOP'[r - 15]
R = lambda k: 15 + 'ABCDEFGHIJKLMNOP'.index(k)
print('at', b.room, b.px, b.prow)
if b.room == 14: P.door(14); P.settle()
print('island UP ->', b.room, b.px, b.prow)
fails = []
def through(kind):
    r0 = b.room
    if kind == 'F':
        key = 'A'
    else:
        lo, hi = CA.DOORX[L(r0)][kind]
        x = max(4, min(224, ((lo + hi) // 2 - 12) // 4 * 4))
        P.cwalk(x); key = 'Q'
    f1 = b.frame
    while b.room == r0 and b.frame - f1 < 200:
        if P.state() in ('say', 'ask'): P.settle()
        b.run(1, key)
    b.run(4); P.settle()
    return b.room
# the castle gate in room A: UP at the arch goes out to the island, and back in
P.cgo(R('A'))
r = through('B'); print('A gate ->', r, '(island is 14)'); 
if r != 14: fails.append('A gate')
while P.state() != 'main': P.settle()
if b.room == 14: P.door(14); P.settle(); print('island UP ->', b.room, b.px, b.prow)
if b.room != R('A'): fails.append('island gate')
for k in 'ABCDEFGHIJKLMNOP':
    for kind, n in CA.neighbours(k).items():
        if bool(set('PDHL') & {k, n}) != LATE: continue  # behind Hoot's door until later
        P.cgo(R(k))
        r = through(kind)
        ok = r == R(n)
        print(k, kind, '->', L(r) if 15 <= r <= 30 else r, 'ok' if ok else 'WRONG (want %s)' % n, b.px, b.prow, flush=True)
        if not ok: fails.append((k, kind))
print('FAILS', fails)
