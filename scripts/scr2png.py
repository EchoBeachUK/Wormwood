import sys
from PIL import Image, ImageDraw
P=[(0,0,0),(0,0,0xD7),(0xD7,0,0),(0xD7,0,0xD7),(0,0xD7,0),(0,0xD7,0xD7),(0xD7,0xD7,0),(0xD7,0xD7,0xD7)]
B=[(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)]
def scr(d):
    im=Image.new('RGB',(256,192))
    px=im.load()
    for y in range(192):
        a=((y&0xC0)<<5)|((y&7)<<8)|((y&0x38)<<2)
        for cx in range(32):
            b=d[a+cx]; at=d[6144+(y>>3)*32+cx]; pal=B if at&64 else P
            ink=pal[at&7]; pap=pal[(at>>3)&7]
            for bit in range(8): px[cx*8+bit,y]=ink if b&(0x80>>bit) else pap
    return im
if __name__=='__main__':
    out=sys.argv[1]; files=sys.argv[2:]; cols=3
    rows=(len(files)+cols-1)//cols
    sheet=Image.new('RGB',(cols*264,rows*210),(60,60,60)); dr=ImageDraw.Draw(sheet)
    for i,f in enumerate(files):
        d=open(f,'rb').read()
        if len(d)>6912 and len(d)==65536: d=d[16384:16384+6912]
        x=(i%cols)*264+4;y=(i//cols)*210+14
        sheet.paste(scr(d),(x,y)); dr.text((x,y-12),f.split('/')[-1][:40],fill=(255,255,255))
    sheet=sheet.resize((sheet.width*2,sheet.height*2),Image.NEAREST); sheet.save(out)
