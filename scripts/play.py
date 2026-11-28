import subprocess, sys
def build(actions, start=0):
    spec=[]; f=start; marks={}
    for a in actions:
        if a[0]=='hold': spec.append('%s:%d-%d'%(a[1],f,f+a[2]-1)); f+=a[2]+2
        elif a[0]=='tap': spec.append('%s:%d-%d'%(a[1],f,f+3)); f+=a[2] if len(a)>2 else 30
        elif a[0]=='wait': f+=a[1]
        elif a[0]=='mark': marks[a[1]]=f
    return ','.join(spec), f, marks
INTRO=[('tap','M',60),('tap','1',60),('tap','M',80),('tap','M',80),('tap','M',80),('tap','M',60)]
def run(actions, name, shots=None, extra=0):
    spec,f,marks=build(INTRO+actions,40)
    total=f+extra+2
    sh=shots if shots else [total-1]
    sh=[s if isinstance(s,int) else marks[s] for s in sh]
    out=f'/root/work/shots/{name}'; subprocess.run(['mkdir','-p',out])
    env={'DUMPT':'34000'}
    r=subprocess.run(['/root/tools/h48','/root/work/src/wormwood.sna',str(total),spec,','.join(map(str,sh)),out+'/s',
        '5d82','5d83','5d8a','5d8b','5da4','5da6','5dc0','5dc2','5dc4','5dc6'],capture_output=True,text=True,env=env)
    print(r.stdout.strip(), 'frames',total)
    import glob
    files=sorted(glob.glob(out+'/s_*.scr'))
    files=[out+'/s_%04d.scr'%s for s in sh]
    subprocess.run(['python3','-I','/root/work/scripts/scr2png.py',f'/root/work/png/{name}.png']+files)
def probe(actions):
    spec,f,marks=build(INTRO+actions,40)
    r=subprocess.run(['/root/tools/h48','/root/work/src/wormwood.sna',str(f+2),spec,'','/tmp/x','5d82','5d83','5d8a','5da4','5da6','5dc0','5dc2','5dc4','5dc6'],capture_output=True,text=True)
    o=r.stdout.split()
    vals={k.split('=')[0]:k.split('=')[1] for k in o if '=' in k}
    print('room',int(vals['[5d82]'].split(',')[0],16),'px',int(vals['[5d83]'].split(',')[0],16),'coins',int(vals['[5d8a]'].split(',')[0],16),'inv',vals['[5da4]'],vals['[5da6]'],'flags',vals['[5dc0]'],vals['[5dc2]'],vals['[5dc4]'],vals['[5dc6]'],'pc',vals['pc'],'frame',f)
