import sys,struct,zlib
d=open(sys.argv[1],'rb').read(); p=8; mem=bytearray(65536)
while p<len(d):
    tag=d[p:p+4].decode('latin1'); L=struct.unpack_from('<I',d,p+4)[0]; b=d[p+8:p+8+L]; p+=8+L
    if tag=='RAMP':
        fl,pg=struct.unpack_from('<HB',b); data=b[3:]
        if fl&1: data=zlib.decompress(data)
        a={5:0x4000,2:0x8000,0:0xC000}[pg]; mem[a:a+16384]=data
    if tag=='Z80R': r=struct.unpack_from('<12H5B',b)
    if tag=='SPCR': border=b[0]
af,bc,de,hl,af1,bc1,de1,hl1,ix,iy,sp,pc,i,rr,iff1,iff2,im=r
sp=int(sys.argv[3],16) if len(sys.argv)>3 else (sp or 0x10000)
sp-=2; mem[sp]=pc&255; mem[sp+1]=pc>>8
h=struct.pack('<B4H5HBBHHBB',i,hl1,de1,bc1,af1,hl,de,bc,iy,ix,iff1<<2,rr&255,af,sp,im,border)
open(sys.argv[2],'wb').write(h+mem[16384:])
