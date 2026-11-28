# Steve's case: in the gallery with the RADIO TIMES, walk to the right-hand door and press UP.
import sys, json, os
sys.path.insert(0, '/root/work/bot'); sys.path.insert(0, '/root/work/src2')
from route4 import Player, castle_plan, addr
plan = castle_plan([tuple(p) for p in json.load(open('/root/work/bot/plan.json'))])
P = Player('/root/work/src2/wormwood.sna', verbose=False)
P.b.tmp = '/tmp/claude-0/bot_h'; os.makedirs(P.b.tmp, exist_ok=True)
P.play(plan, 'podual')
b = P.b
P.cgo(29)
print('in O', b.room, b.px, b.prow)
P.cwalk(220)
f = b.frame
while b.room == 29 and b.frame - f < 150:
    if P.state() in ('say', 'ask'):
        b.run(1, shot='/tmp/claude-0/hoot_msg'); P.settle(); break
    b.run(1, 'Q')
b.run(1, shot='/tmp/claude-0/hoot_after'); print('after UP at the door: room', b.room, b.px, b.prow, 'state', P.state())
f = b.frame
while b.room == 29 and b.frame - f < 300:
    if P.state() in ('say', 'ask'): P.settle()
    b.run(1, 'Q')
print('second UP: room', b.room, '(P is 30)')
