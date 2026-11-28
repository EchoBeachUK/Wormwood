import sys,struct,zlib,os
d=open(sys.argv[1],'rb').read(); od=sys.argv[2]; os.makedirs(od,exist_ok=True)
print(d[:4],d[4],d[5],'machine',d[6],'flags',d[7]); p=8
while p<len(d):
    tag=d[p:p+4].decode('latin1'); L=struct.unpack_from('<I',d,p+4)[0]; b=d[p+8:p+8+L]; p+=8+L
    print(tag,L)
    if tag=='RAMP':
        fl,pg=struct.unpack_from('<HB',b); data=b[3:]
        if fl&1: data=zlib.decompress(data)
        open(f'{od}/page{pg}.bin','wb').write(data); print('  page',pg,len(data))
    elif tag=='Z80R':
        af,bc,de,hl,af1,bc1,de1,hl1,ix,iy,sp,pc,i,r,iff1,iff2,im=struct.unpack_from('<12H5B',b)
        print('  PC=%04x SP=%04x IM=%d I=%02x iff1=%d'%(pc,sp,im,i,iff1),'regs',[hex(x) for x in(af,bc,de,hl,ix,iy)])
    elif tag=='SPCR': print('  border',b[0],'7ffd',b[1])
    else: print('  ',b[:40])
