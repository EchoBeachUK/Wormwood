/* 128K harness: h128 file.sna frames "K:a-b,..." "f1,f2" outprefix [hexaddr...]  (addresses in visible map) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "z80/z80.h"
void set_f_ext(z80* const z, uint8_t val);
static uint8_t rom[16384]; static uint8_t bank[8][16384]; static int b7ffd=0x10;
static int frame=0; static char keyspec[16384]; static int border=0; static int locked=0;
static inline uint8_t* ptr(uint16_t a){int s=a>>14; if(s==0)return rom+a; if(s==1)return bank[5]+(a&0x3fff); if(s==2)return bank[2]+(a&0x3fff); return bank[b7ffd&7]+(a&0x3fff);}
static uint8_t rb(void*u,uint16_t a){(void)u;return *ptr(a);}
static int nbrk=0; static int brk[16]; static unsigned long fstart=0;
static void wb(void*u,uint16_t a,uint8_t v){(void)u;if(a>=0x4000)*ptr(a)=v;}
static int keydown(char k){char*s=keyspec;while(*s){char key=s[0];int a,b;
 if(sscanf(s+2,"%d-%d",&a,&b)==2&&key==k&&frame>=a&&frame<=b)return 1;char*c=strchr(s,',');if(!c)break;s=c+1;}return 0;}
static const char*rows[8]={"^ZXCV","ASDFG","QWERT","12345","09876","POIUY","\nLKJH"," $MNB"};
extern uint8_t z80_port_hi;
static uint8_t pin(z80*z,uint8_t lo){uint8_t hi=z80_port_hi,r=0xff;(void)z;
 if((lo&1)==0){for(int row=0;row<8;row++)if(!(hi&(1<<row)))for(int bit=0;bit<5;bit++){char c=rows[row][bit];if(c=='\n')c='!';if(keydown(c))r&=~(1<<bit);}return r;}
 if(lo==0x1f){uint8_t k=0; if(keydown('r'))k|=1; if(keydown('l'))k|=2; if(keydown('d'))k|=4; if(keydown('u'))k|=8; if(keydown('f'))k|=16; return k;}
 return 0xff;}
static long ayw=0; static int ayreg=0; static uint8_t ayr[16];
static void pout(z80*z,uint8_t lo,uint8_t v){(void)z;uint16_t port=(z80_port_hi<<8)|lo; if(port==0xFFFD)ayreg=v&15; if(port==0xBFFD){ayw++;ayr[ayreg]=v;} if((lo&1)==0)border=v&7;
 if((port&0x8002)==0 && !locked){b7ffd=v; if(v&0x20)locked=1;}}
static void dump(const char*p,int f){char n[512];sprintf(n,"%s_%04d.scr",p,f);FILE*o=fopen(n,"wb");fwrite(bank[(b7ffd&8)?7:5],1,6912,o);fclose(o);}
#define STEP(zp) do{ if(nbrk){for(int _i=0;_i<nbrk;_i++) if((zp)->pc==brk[_i]) printf("frame %d T %lu pc %04x sp %04x ret %04x a %02x bank %d\n",frame,(zp)->cyc-fstart,(zp)->pc,(zp)->sp,rb(0,(zp)->sp)|rb(0,(uint16_t)((zp)->sp+1))<<8,(zp)->a,b7ffd&7);} z80_step(zp);}while(0)
int main(int argc,char**argv){
 if(getenv("BRK")){char*p=getenv("BRK");while(*p&&nbrk<16){brk[nbrk++]=strtol(p,&p,16);if(*p==',')p++;}}
 FILE*rf=fopen(getenv("ROM")?getenv("ROM"):"/root/tools/48.rom","rb");fread(rom,1,16384,rf);fclose(rf);
 FILE*f=fopen(argv[1],"rb");static uint8_t h[27];fread(h,1,27,f);
 static uint8_t m48[49152]; fread(m48,1,49152,f);
 uint8_t ex[4]; int is128 = fread(ex,1,4,f)==4;
 int pc=-1;
 if(is128){ b7ffd=ex[2]; pc=ex[0]|ex[1]<<8; memcpy(bank[5],m48,16384);memcpy(bank[2],m48+16384,16384);memcpy(bank[b7ffd&7],m48+32768,16384);
   int order[6]={0,1,3,4,6,7}; for(int i=0;i<6;i++){int b=order[i]; if(b==(b7ffd&7)) continue; fread(bank[b],1,16384,f);} }
 else { memcpy(bank[5],m48,16384);memcpy(bank[2],m48+16384,16384);memcpy(bank[0],m48+32768,16384); b7ffd=0x10; }
 fclose(f);
 z80 z;z80_init(&z);z.read_byte=rb;z.write_byte=wb;z.port_in=pin;z.port_out=pout;
 z.i=h[0];z.l_=h[1];z.h_=h[2];z.e_=h[3];z.d_=h[4];z.c_=h[5];z.b_=h[6];z.f_=h[7];z.a_=h[8];
 z.l=h[9];z.h=h[10];z.e=h[11];z.d=h[12];z.c=h[13];z.b=h[14];z.iy=h[15]|h[16]<<8;z.ix=h[17]|h[18]<<8;
 z.iff1=z.iff2=(h[19]>>2)&1;z.r=h[20];set_f_ext(&z,h[21]);z.a=h[22];z.sp=h[23]|h[24]<<8;z.interrupt_mode=h[25];border=h[26];
 if(pc<0){ z.pc=rb(0,z.sp)|rb(0,(uint16_t)(z.sp+1))<<8;z.sp+=2;} else z.pc=pc;
 if(getenv("LOADSTATE")){FILE*sf=fopen(getenv("LOADSTATE"),"rb");z80 zz;fread(&zz,sizeof zz,1,sf);fread(bank,1,sizeof bank,sf);fread(&b7ffd,sizeof b7ffd,1,sf);fread(&border,sizeof border,1,sf);fread(&locked,sizeof locked,1,sf);fclose(sf);
   zz.read_byte=rb;zz.write_byte=wb;zz.port_in=pin;zz.port_out=pout;z=zz;}
 int frames=atoi(argv[2]);strncpy(keyspec,argv[3],16383);static char shots[16384];snprintf(shots,16383,",%s,",argv[4]);
 unsigned long T=70908;
 for(frame=0;frame<frames;frame++){unsigned long st=(unsigned long)frame*T; fstart=st;z80_gen_int(&z,0xff);
  while(z.cyc<st+36)STEP(&z);z.int_pending=0;{unsigned long dt=getenv("DUMPT")?atol(getenv("DUMPT")):T; while(z.cyc<st+dt)STEP(&z);}
  char tag[16];sprintf(tag,",%d,",frame);if(strstr(shots,tag))dump(argv[5],frame); while(z.cyc<st+T)STEP(&z);
  }
 if(getenv("SAVESTATE")){FILE*sf=fopen(getenv("SAVESTATE"),"wb");z80 zz=z;zz.cyc-= (unsigned long)frames*T;fwrite(&zz,sizeof zz,1,sf);fwrite(bank,1,sizeof bank,sf);fwrite(&b7ffd,sizeof b7ffd,1,sf);fwrite(&border,sizeof border,1,sf);fwrite(&locked,sizeof locked,1,sf);fclose(sf);}
 {char*md=getenv("MEMDUMP");if(md){FILE*o=fopen(md,"wb");for(int a=0;a<65536;a+=1){uint8_t v=rb(0,a);fwrite(&v,1,1,o);}fclose(o);}}
 printf("pc=%04x sp=%04x border=%d bank=%d ay=%ld vol=%d,%d,%d mix=%02x",z.pc,z.sp,border,b7ffd&7,ayw,ayr[8],ayr[9],ayr[10],ayr[7]);
 for(int i=6;i<argc;i++){int a=strtol(argv[i],0,16);printf(" [%04x]=%02x,%02x",a,rb(0,a),rb(0,(a+1)&0xffff));}
 printf("\n");return 0;}
