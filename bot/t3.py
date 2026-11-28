import os
while b.px<150: b.run(1,'P')
while b.prow>3: b.run(1,'Q')
os.environ['BRK']=''
n=0
for i in range(14):
    b.run(5,'Q')
    if i in (3,5,7): b.run(1,shot='/root/work/shots/t3_v%d'%i)
    n+=sum(1 for l in b.out.splitlines() if l.startswith('frame'))
    for l in b.out.splitlines():
        if l.startswith('frame') and ('6f' not in l[18:24] or i<3): pass
print('events',n)
os.environ['BRK']=''
P.settle()
while b.room==19: b.run(1,'P')
os.environ['BRK']=''
f0=b.frame; ev=[]
for i in range(12):
    b.run(4)
    if i in (2,4,6,8): b.run(1,shot='/root/work/shots/t3_h%d'%i)
    ev+=[(b.frame,l[:36]) for l in b.out.splitlines() if l.startswith('frame')]
print(ev[0], ev[-1], len(ev))
