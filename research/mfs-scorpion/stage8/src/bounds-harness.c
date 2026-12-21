#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "bounds-symbols.h"
static unsigned long long ticks, read_ticks,write_ticks; static unsigned commands, ata_out; static int guarded;
static int nw,inject;
static void hwout(Computer*c,int p,int v){if((p&255)==0xf0)commands++; if((p&255)==0x10||(p&255)==0x11||(p&255)==0x30||(p&255)==0x50||(p&255)==0x70||(p&255)==0x90||(p&255)==0xb0||(p&255)==0xd0||(p&255)==0xf0||(p&255)==0xc8)ata_out++;croc_out(c,p,v);if((p&255)==0xf0&&(v==0x30||v==0x31)){nw++;if(inject){c->ide->master->reg.state=0x51;c->ide->master->reg.err=4;c->ide->master->buf.mode=HDB_IDLE;inject=0;}}}
static void put(Computer*c,int a,int v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,(v>>8)&255);}
static int get(Computer*c,int a){return memRd(c->mem,a)+256*memRd(c->mem,a+1);}
static int call(Computer*c,int pc,int hl,int de,int bc,int a){cpu_set_reg(c->cpu,"HL",hl);cpu_set_reg(c->cpu,"DE",de);cpu_set_reg(c->cpu,"BC",bc);cpu_set_reg(c->cpu,"A",a);cpu_set_flag(c->cpu,0);cpu_set_reg(c->cpu,"SP",0x7ef0);put(c,0x7ef0,0x7f00);cpu_set_pc(c->cpu,pc);long i=0;ticks=0;while(cpu_get_pc(c->cpu)!=0x7f00 && i<6000000){compExec(c);ticks+=c->cpu->t;i++;}if(i==6000000){fprintf(stderr,"timeout pc=%04x start=%04x status=%02x\n",cpu_get_pc(c->cpu),pc,c->ide->master->reg.state);abort();}assert(cpu_get_sp(c->cpu)==0x7ef2);return cpu_get_flag(c->cpu)&1;}
static void disk(Computer*c,int lba,int n,unsigned char*p){FILE*f=c->ide->master->file;assert(!fflush(f));assert(!fseek(f,512L+lba*512L,SEEK_SET));assert(fread(p,512,n,f)==n);}
static void load(Computer*c,char*path,int base){unsigned char raw[4096];FILE*f=fopen(path,"rb");assert(f);int n=fread(raw,1,sizeof raw,f);fclose(f);int e=0;while(e+3<n&&memcmp(raw+e,"\xff\xff\xff\x0f",4))e++;assert(e+4<n);for(int i=0;i<e;i++)memWr(c->mem,base+i,raw[i]);put(c,base,get(c,base)+base-0x1000);for(int i=e+4;i<n;i+=2){int off=raw[i]+256*raw[i+1]-0x1000+1;assert(off>0&&off+1<e);int a=base+off;put(c,a,get(c,a)+base-0x1000);}assert(get(c,base)==base+0x29&&get(c,base+2)==base+0x87&&get(c,base+4)==base+0xc6);printf("base=%04x body=%d relocated=%d\n",base,e,(n-e-4)/2);}

static void reject(Computer*c,int entry,int de,int bc,int a,int checkbuf){
    unsigned before=commands, io=ata_out;
    if(checkbuf)for(int i=-1;i<257;i++)memWr(c->mem,0x8000+i,0xa5);
    assert(call(c,entry,0x8000,de,bc,a));
    assert(cpu_get_reg(c->cpu,"A",NULL)==7);
    assert(commands==before && ata_out==io);
    if(checkbuf)for(int i=-1;i<257;i++)assert(memRd(c->mem,0x8000+i)==0xa5);
}
static void configure(Computer*c,int b){
    put(c,b+OFF_PROFILE_HS,0x2010);put(c,b+OFF_PROFILE_BPC,1024);
    put(c,b+OFF_PROFILE_DEVICES+8,2);put(c,b+OFF_PROFILE_DEVICES+10,64512);
}
static void verify_policy(Computer*c,int b){
    int init=get(c,b),rd=get(c,b+2),wr=get(c,b+4);
    // End equal to limit is legal; exactly one block at 64511.
    unsigned char orig[512],want[512],got[512];
    disk(c,33279,1,orig);memcpy(want,orig,512);
    assert(!call(c,rd,0x8000,64511,1<<8,0));
    for(int i=0;i<256;i++){assert(memRd(c->mem,0x8000+i)==orig[256+i]);memWr(c->mem,0x8000+i,i^0x9b);want[256+i]=i^0x9b;}
    assert(!call(c,wr,0x8000,64511,1<<8,0));disk(c,33279,1,got);assert(!memcmp(want,got,512));
    for(int i=0;i<256;i++)memWr(c->mem,0x8000+i,orig[256+i]);
    assert(!call(c,wr,0x8000,64511,1<<8,0));disk(c,33279,1,got);assert(!memcmp(orig,got,512));
    int bad[][2]={{64512,1},{64511,2},{64510,3},{64400,255},{65535,1},{65535,2},{65500,255},{0,0},{64511,0}};
    for(int i=0;i<sizeof bad/sizeof *bad;i++){
        reject(c,rd,bad[i][0],bad[i][1]<<8,0,1);
        reject(c,wr,bad[i][0],bad[i][1]<<8,0,1);
    }
    // Runtime checks on changed configuration and stale physical latch.
    int offsets[]={0x10,0x11,0x22,0x16,0x26,0x27,0x28};
    for(int i=0;i<sizeof offsets/sizeof *offsets;i++){
        int adr=b+offsets[i],old=memRd(c->mem,adr);memWr(c->mem,adr,old^1);
        reject(c,rd,0,1<<8,0,1);reject(c,wr,0,1<<8,0,1);
        memWr(c->mem,adr,old);
        assert(!call(c,rd,0x8000,0,1<<8,0));
    }
    // A failed initialization invalidates preceding selection, no stale access.
    assert(!call(c,init,0,0,0,254));assert(!call(c,rd,0x8000,0,1<<8,0));
    int baddev[]={0,1,3,7,8,255};
    for(int i=0;i<sizeof baddev/sizeof *baddev;i++){
        reject(c,init,0,0,baddev[i],0);reject(c,init,0,0,254,0);
        reject(c,rd,0,1<<8,0,1);reject(c,wr,0,1<<8,0,1);
        assert(!call(c,init,0,0,0,2));
    }
    // Device config mutated before INIT.
    put(c,b+0x16,3);reject(c,init,0,0,2,0);
    reject(c,rd,0,1<<8,0,1);put(c,b+0x16,2);assert(!call(c,init,0,0,0,2));
    puts("boundary: last block R/W/restore, 18 invalid R/W, 14 stale config R/W, 26 failed-init/stale calls, FE keep PASS");
}
int main(int argc,char**argv){assert(argc==5);guarded=atoi(argv[4]);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=hwout;hw.in=croc_in;c->hw=&hw;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;ideSetImage(c->ide,IDE_MASTER,argv[2]);assert(c->ide->master->file);FILE*f=fopen(argv[3],"rb");assert(f&&fread(c->mem->romData,1,512*1024,f)==512*1024);fclose(f);compReset(c,RES_48);comp_kbd_release(c);for(long n=0;n<1500000;n++)compExec(c);
// Minimal RST #10 configuration service, NOT actual iS-DOS.
unsigned char shim[]={0xd9,0x21,0x00,0x70,0xd9,0xc9};for(int p=0;p<32;p++)memcpy(c->mem->romData+p*16384+0x10,shim,sizeof shim);for(int i=0;i<67;i++)memWr(c->mem,0x7000+i,0);memWr(c->mem,0x7042,0xc9);
int bases[]={0x9800,0xb000,0xe000},cases[]={0,1,62,63,1022,1023,64504,64505};unsigned char orig[4096],want[4096],got[4096];for(int bi=0;bi<3;bi++){int b=bases[bi];load(c,argv[1],b);memWr(c->mem,b+0x10,16);memWr(c->mem,b+0x11,32);put(c,b+0x22,1024);for(int dev=2;dev<3;dev++){int cyl=2;put(c,b+0x12+2*dev,cyl);if(guarded){reject(c,get(c,b+2),0,1<<8,0,1);reject(c,get(c,b+4),0,1<<8,0,1);reject(c,get(c,b),0,0,254,0);if(guarded==1){reject(c,get(c,b),0,0,2,0);configure(c,b);}else{assert(get(c,b+OFF_PROFILE_HS)==0x2010&&get(c,b+OFF_PROFILE_BPC)==1024&&get(c,b+OFF_PROFILE_DEVICES+8)==2&&get(c,b+OFF_PROFILE_DEVICES+10)==64512);}}assert(!call(c,get(c,b),0,0,0,dev));int r=0;for(int j=0;j<8;j++)for(int k=1;k<=7;k++){int blk=cases[j],off=(blk&1)*256,n=k*256,lba=cyl*512+blk/2,s=(off+n+511)/512;assert(lba>=1024 && lba+s<=33280);disk(c,lba,s,orig);for(int i=-1;i<=n;i++)memWr(c->mem,0x8000+i,0xa5);assert(!call(c,get(c,b+2),0x8000,blk,k<<8,0));read_ticks+=ticks;for(int i=0;i<n;i++)assert(memRd(c->mem,0x8000+i)==orig[off+i]);assert(memRd(c->mem,0x7fff)==0xa5&&memRd(c->mem,0x8000+n)==0xa5);memcpy(want,orig,s*512);for(int i=0;i<n;i++){want[off+i]=(i*37+blk*13+k+cyl)&255;memWr(c->mem,0x8000+i,want[off+i]);}if(call(c,get(c,b+4),0x8000,blk,k<<8,0)){fprintf(stderr,"write fail base=%x blk=%x count=%d A=%02x ST=%02x\n",b,blk,k,cpu_get_reg(c->cpu,"A",NULL),c->ide->master->reg.state);abort();}write_ticks+=ticks;disk(c,lba,s,got);assert(!memcmp(want,got,s*512));for(int i=0;i<n;i++)memWr(c->mem,0x8000+i,orig[off+i]);assert(!call(c,get(c,b+4),0x8000,blk,k<<8,0));disk(c,lba,s,got);assert(!memcmp(orig,got,s*512));r++;}printf("base=%04x device=%d cylinder=%d read=%d write_restore=%d\n",b,dev,cyl,r,r); if(guarded)verify_policy(c,b);fflush(stdout);}int before=nw;assert(call(c,get(c,b+4),0x8000,65535,2<<8,0));assert(cpu_get_reg(c->cpu,"A",NULL)==7&&nw==before);assert(call(c,get(c,b+4),0x8000,0,0,0));assert(cpu_get_reg(c->cpu,"A",NULL)==7&&nw==before);printf("base=%04x invalid count/wrap PASS\n",b);}printf("TOTAL valid matrix READ=%llu WRITE=%llu ticks guarded=%d\n",read_ticks,write_ticks,guarded);ideCloseFiles(c->ide);return 0;}
