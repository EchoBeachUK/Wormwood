import subprocess, os, re, tempfile
H='/root/tools/h128'
V=0x5D80
class Bot:
    def __init__(s, sna, tmp='/tmp/claude-0/bot'):
        os.makedirs(tmp, exist_ok=True)
        s.sna=sna; s.tmp=tmp; s.state=None; s.frame=0; s.spec=[]; s.n=0; s.pc=0
        s.mem=b''
    def run(s, n, keys='', shot=None):
        if n<=0: return
        spec=','.join('%s:0-%d'%(k,n-1) for k in keys)
        new='%s/st%d'%(s.tmp, s.n%2); s.n+=1
        env=dict(os.environ, SAVESTATE=new, MEMDUMP=s.tmp+'/mem')
        if s.state: env['LOADSTATE']=s.state
        sh=str(n-1) if shot else ''
        r=subprocess.run([H,s.sna,str(n),spec,sh,(shot or s.tmp+'/x')],capture_output=True,text=True,env=env)
        m=re.search(r'pc=([0-9a-f]+)',r.stdout); s.pc=int(m.group(1),16)
        s.state=new
        s.mem=open(s.tmp+'/mem','rb').read()
        for k in keys: s.spec.append('%s:%d-%d'%(k,s.frame,s.frame+n-1))
        s.frame+=n
        if shot: os.rename('%s_%04d.scr'%(shot,n-1), shot+'.scr')
        s.out=r.stdout
    def v(s,o): return s.mem[V+o]
    room=property(lambda s: s.mem[V+2]); px=property(lambda s: s.mem[V+3])
    prow=property(lambda s: s.mem[V+82])
