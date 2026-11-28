print('start', b.room, b.px, b.prow, P.state())
while b.px>140:
    b.run(1,'O')
print('at', b.room, b.px, b.prow, P.state(), b.frame)
for i in range(30):
    b.run(1,'Q')
    if 'frame' in b.out: print(b.out[:300])
print(b.room,b.px,b.prow,P.state(), hex(b.pc))
b.run(1, shot='/root/work/shots/dbg')
