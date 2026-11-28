import sys
from PIL import Image, ImageDraw
d=open('/root/work/ext/8ae26e6c-wormcode/01_wormcode.t3_44000','rb').read()
def udg(base,ch):
    o=base-44000+(ord(ch)-65)*8; return d[o:o+8]
figs=[(55814,["ABCD","EFGH"]),(55814,["IJKL","MNOP"]),(55990,[" AB"," CD"]),(55990,[" EF"," GH"]),(55990,[" IJ"," KL"," OP"]),(55990,["QR"]),
(56518,["ABCDE","FGHIJ","KLMNO"]),(56694,["ABCDE","FGHIJ","KLMNO"]),(57046,["ABCDEFGHI","JKLMNOPQR"]),(57222,["ABCDEFGHI","JKLMNOPQR"]),(57398,["ABCDEFGHI","JKLMNOPQR"]),
(57574,[" AB"," CD","KEFK","LGHL"," IJ"]),(57574,[" AR"," CD","OEFO","PGHP"," SJ"]),(57750,["AB","CD"]),(57750,["MN","OP"]),(57750,["EF","GH"]),(57750,["IJ","KL"]),(57750,["QR","ST"]),
(56166,["ABEFIJMNQR","CDGHKLOPST"])]
im=Image.new('RGB',(900,700),(90,90,90)); px=im.load(); x=y=4; rowh=0
for base,rows in figs:
    w=max(len(r) for r in rows)*8; h=len(rows)*8
    if x+w>890: x=4; y+=rowh+8; rowh=0
    for ry,r in enumerate(rows):
        for cx,ch in enumerate(r):
            if ch==' ': continue
            b=udg(base,ch)
            for yy in range(8):
                for xx in range(8):
                    px[x+cx*8+xx,y+ry*8+yy]=(0,0,0) if b[yy]&(128>>xx) else (255,255,255)
    x+=w+8; rowh=max(rowh,h)
im=im.crop((0,0,900,y+rowh+8)).resize((1800,(y+rowh+8)*2),Image.NEAREST); im.save('/root/work/png/udgfigs.png')
