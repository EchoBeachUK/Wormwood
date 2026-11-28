while not (b.room==42 and b.px==140): b.run(1,'P')
b.run(4,'Q'); 
i=0
while P.state()!='title' and i<12:
    b.run(30)
    if P.state() in ('say','ask'):
        b.run(1,shot='/root/work/shots/t5_%d'%i); i+=1
        b.run(4,'M'); b.run(8)
print(i, P.state())
