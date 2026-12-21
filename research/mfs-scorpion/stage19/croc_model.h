/* Functional Crocodile mapping from go-0dboy/zx_os_zp_ce commit 27e41679;
 * ordinary 48 BASIC reset selection for this standalone test harness. */
static void croc_map(Computer *c) {
 int p=c->p7FFD;int bank=(p&7)|(c->reg[511]?0:((p&0xe0)>>2));int rom=(c->reg[510]&7)*4+(c->flgDOS?0:2)+!!c->flgROM;
 memSetBank(c->mem,0x00,MEM_ROM,rom,MEM_16K,NULL,NULL,NULL);
 memSetBank(c->mem,0x40,MEM_RAM,5,MEM_16K,NULL,NULL,NULL);
 memSetBank(c->mem,0x80,MEM_RAM,2,MEM_16K,NULL,NULL,NULL);
 memSetBank(c->mem,0xc0,MEM_RAM,bank,MEM_16K,NULL,NULL,NULL);c->vid->vidPage=(p&8)?7:5;
}
static void croc_page(Computer*c,int port,int val){if(c->reg[511]&&(c->p7FFD&0x20))return;c->p7FFD=val&(c->reg[511]?0x3f:0xff);c->flgROM=!!(val&0x10);croc_map(c);}
static xPort croc_ports[]={
 {0x0001,0x00fe,2,2,2,xInFE,xOutFE},{0x8002,0x7ffd,2,2,2,NULL,croc_page},
 {0xc002,0xbffd,2,2,2,NULL,xOutBFFD},{0xc002,0xfffd,2,2,2,xInFFFD,xOutFFFD},
 {0x00ff,0x001f,0,2,2,xIn1F,NULL},{0,0,2,2,2,NULL,NULL}};
static void croc_out(Computer*c,int port,int val){if(difOut(c->dif,port,val,c->flgBDI))return;if(ideOut(c->ide,port,val,c->flgBDI))return;if(gsWrite(c->gs,port,val))return;hwOut(croc_ports,c,port,val,1);}
static int croc_in(Computer*c,int port){int r=0xff;if(difIn(c->dif,port,&r,c->flgBDI))return r;if(ideIn(c->ide,port,&r,c->flgBDI))return r;if(gsRead(c->gs,port,&r))return r;r=hwIn(croc_ports,c,port);return r<0?0xff:r;}

