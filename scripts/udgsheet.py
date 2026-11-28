import sys
from PIL import Image, ImageDraw
d=open(sys.argv[1],'rb').read(); base=int(sys.argv[2]); out=sys.argv[3]; per=21
n=len(d)//168
im=Image.new('RGB',(per*9*1+60, n*10),(80,80,80)); px=im.load(); dr=ImageDraw.Draw(im)
for s in range(n):
    for u in range(per):
        for r in range(8):
            b=d[s*168+u*8+r]
            for c in range(8):
                px[60+u*9+c, s*10+r]=(255,255,255) if b&(128>>c) else (0,0,0)
im=im.resize((im.width*3,im.height*3),Image.NEAREST); dr=ImageDraw.Draw(im)
for s in range(n): dr.text((2,s*30+8),str(base+s*168),fill=(255,255,0))
im.save(out)
