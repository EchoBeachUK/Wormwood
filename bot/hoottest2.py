# Steve's case 2: on the minstrels' gallery balcony with the RADIO TIMES, press FIRE.
import sys, json, os
sys.path.insert(0, '/root/work/bot'); sys.path.insert(0, '/root/work/src2')
from route4 import Player, castle_plan
plan = castle_plan([tuple(p) for p in json.load(open('/root/work/bot/plan.json'))])
P = Player('/root/work/src2/wormwood.sna', verbose=False)
P.b.tmp = '/tmp/claude-0/bot_h2'; os.makedirs(P.b.tmp, exist_ok=True)
P.play(plan, 'podual')
b = P.b
P.cgo(29); P.settle(); b.run(40); b.run(1, shot='/tmp/claude-0/h0')
P.cwalk(60)
for i in range(12): b.run(5, 'Q')
print('on the gallery:', b.room, b.px, b.prow, 'hoot flag byte?')
b.run(4, 'M'); b.run(30, shot='/tmp/claude-0/h2')
print('state', P.state()); P.settle()
P.cwalk(220)
f = b.frame
while b.room == 29 and b.frame - f < 300:
    if P.state() in ('say', 'ask'): P.settle()
    b.run(1, 'Q')
    b.run(1)
print('then UP at the right door: room', b.room, '(P is 30)')
