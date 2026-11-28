import subprocess, sys, re, os
SNA='/root/work/src2/wormwood.sna'
def build(actions, start=0):
    spec=[]; f=start; marks={}
    for a in actions:
        if a[0]=='hold': spec.append('%s:%d-%d'%(a[1],f,f+a[2]-1)); f+=a[2]+2
        elif a[0]=='tap': spec.append('%s:%d-%d'%(a[1],f,f+3)); f+=a[2] if len(a)>2 else 30
        elif a[0]=='wait': f+=a[1]
        elif a[0]=='mark': marks[a[1]]=f
    return ','.join(spec), f, marks
INTRO=[('tap','M',150),('tap','1',80),('tap','!',60),('tap','M',60),('tap','M',60)]
def labels():
    d={}
    for l in open('/root/work/src2/wormwood.lst'):
        m=re.match(r'\s*\d+\s+([0-9A-F]{4})\s.*?(flagarr|taken|visited):',l)
        if m: d[m.group(2)]=int(m.group(1),16)
    return d
def run(actions, name, shots=None, extra=0, intro=True):
    spec,f,marks=build((INTRO if intro else [])+actions,40)
    total=f+extra+2
    sh=shots if shots else [total-1]
    sh=[s if isinstance(s,int) else marks[s] for s in sh]
    out=f'/root/work/shots/{name}'; subprocess.run(['mkdir','-p',out])
    L=labels()
    env={'DUMPT':os.environ.get('DT','34000'),'MEMDUMP':'/tmp/claude-0/mem.bin'}
    r=subprocess.run(['/root/tools/h128',SNA,str(total),spec,','.join(map(str,sh)),out+'/s'],capture_output=True,text=True,env=env)
    m=open('/tmp/claude-0/mem.bin','rb').read()
    V=0x5D80
    fl=[i for i in range(64) if m[L['flagarr']+i]]
    print(r.stdout.strip(),'frames',total,'| room',m[V+2],'px',m[V+3],'tokens',m[V+10],'spikes',m[V+11],'inv',list(m[V+36:V+42]),'flags',fl)
    files=[out+'/s_%04d.scr'%s for s in sh]
    subprocess.run(['python3','-I','/root/work/scripts/scr2png.py',f'/root/work/png/{name}.png']+files)
    return marks
