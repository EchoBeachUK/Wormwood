import sys,re; sys.path.insert(0,'/root/work/scripts')
import play2
src=open('/root/work/scripts/route3.py').read()
ns={}; exec(src.split('\nif __name__')[0],ns)
R=ns['R']
upto=sys.argv[1] if len(sys.argv)>1 else None
names=sys.argv[2].split(',') if len(sys.argv)>2 else []
acts=[]
for a in R:
    acts.append(a)
    if a[0]=='mark' and a[1]==upto: break
marks=play2.run(acts,'rt',shots=names or None,extra=60)
print({k:v for k,v in marks.items()})
