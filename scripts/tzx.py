import sys, os, struct
def blocks(d):
    assert d[:7]==b'ZXTape!', d[:8]
    p=10; out=[]
    while p<len(d):
        id=d[p]; p+=1
        if id==0x10:
            L=struct.unpack_from('<H',d,p+2)[0]; out.append(('std',d[p+4:p+4+L])); p+=4+L
        elif id==0x11:
            L=d[p+15]|d[p+16]<<8|d[p+17]<<16; out.append(('turbo',d[p+18:p+18+L])); p+=18+L
        elif id==0x14:
            L=d[p+7]|d[p+8]<<8|d[p+9]<<16; out.append(('pure',d[p+10:p+10+L])); p+=10+L
        elif id==0x12: p+=4
        elif id==0x13: p+=1+2*d[p]
        elif id==0x15:
            L=d[p+5]|d[p+6]<<8|d[p+7]<<16; p+=8+L
        elif id==0x20: p+=2
        elif id==0x21: p+=1+d[p]
        elif id==0x22: pass
        elif id==0x24: p+=2
        elif id==0x25: pass
        elif id==0x30: out.append(('text',d[p+1:p+1+d[p]])); p+=1+d[p]
        elif id==0x31: p+=2+d[p+1]
        elif id==0x32: L=struct.unpack_from('<H',d,p)[0]; out.append(('archive',d[p+2:p+2+L])); p+=2+L
        elif id==0x33: p+=1+3*d[p]
        elif id==0x35: L=struct.unpack_from('<I',d,p+16)[0]; p+=20+L
        elif id==0x5A: p+=9
        else: raise Exception('unknown id %x at %d'%(id,p))
    return out
f=sys.argv[1]; od=sys.argv[2]; os.makedirs(od,exist_ok=True)
d=open(f,'rb').read(); hdr=None; n=0
for kind,b in blocks(d):
    if kind in('text','archive'): print(kind,b); continue
    if len(b)==19 and b[0]==0:
        t=b[1]; name=b[2:12].decode('latin1'); L,p1,p2=struct.unpack_from('<HHH',b,12)
        hdr=(t,name,L,p1,p2); print('HDR type=%d name=%r len=%d p1=%d p2=%d'%hdr); continue
    data=b[1:-1]; n+=1
    nm='%02d_'%n+(hdr[1].strip().replace('/','_') if hdr else 'headerless')+('.t%d_%d'%(hdr[0],hdr[3]) if hdr else '')
    open(os.path.join(od,nm),'wb').write(data); print('  DATA flag=%d len=%d -> %s'%(b[0],len(data),nm)); hdr=None
