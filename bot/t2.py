S='/root/work/shots/t2_'
# castle CA, px 24 row 8. walk right to the item (spike at 72) and pick up: Headcase fetch
while b.px<60: b.run(1,'P')
b.run(4,'M')
for i,n in enumerate([10,10,10,10,10,10]): b.run(n); b.run(1,shot=S+'hc%d'%i)
P.settle()
b.run(1,shot=S+'hcdone')
# walk up behind the right plant (col 26 row 9): go to px 200, then up to row 4
while b.px<204: b.run(1,'P')
while b.prow>5: b.run(1,'Q')
b.run(3); b.run(1,shot=S+'behind')
# walk left to the door (132..180) at the back and go through, shooting the scroll
while b.px>150: b.run(1,'O')
while b.prow>3: b.run(1,'Q')
for i in range(8):
    b.run(5,'Q'); b.run(1,shot=S+'up%d'%i)
P.settle()
b.run(1,shot=S+'ce')
# down: walk to front then down to go back south
for i in range(40): b.run(1,'A')
for i in range(6): b.run(5,'A'); b.run(1,shot=S+'dn%d'%i)
P.settle()
# right exit: scroll sideways
while b.room==15: b.run(1,'P')
for i in range(6): b.run(4); b.run(1,shot=S+'rt%d'%i)
print('done', b.room, b.px, b.prow)
