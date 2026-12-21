/* Experimental functional model, Pentagon1024zpMicroATX rev 3.0.
 * No cycle-accurate gate/BDI/NMI modelling yet. See crocodile/NOTES.md.
 * reg[510]: external ROM switch (0..7); reg[511]: XP9 compatibility mode.
 */
#include "../spectrum.h"

static void croc_map(Computer *c) {
    int p = c->p7FFD;
    int bank = (p & 7) | (c->reg[511] ? 0 : ((p & 0xe0) >> 2));
    int rom = (c->reg[510] & 7)*4 + (c->flgDOS ? 0 : 2) + !!c->flgROM;
    memSetBank(c->mem,0x00,MEM_ROM,rom,MEM_16K,NULL,NULL,NULL);
    memSetBank(c->mem,0x40,MEM_RAM,5,MEM_16K,NULL,NULL,NULL);
    memSetBank(c->mem,0x80,MEM_RAM,2,MEM_16K,NULL,NULL,NULL);
    memSetBank(c->mem,0xc0,MEM_RAM,bank,MEM_16K,NULL,NULL,NULL);
    c->vid->vidPage = (p & 8) ? 7 : 5;
}
static void croc_reset(Computer *c) {
    zx_reset(c);
    /* Physical YM2149 has register reads, not the NedoPC FM status mode. */
    c->ts->r_stat=0;
    c->p7FFD=0; c->flgROM=0; c->flgDOS=1; c->flgBDI=1;
}
static void croc_page(Computer *c,int port,int val) {
    if(c->reg[511] && (c->p7FFD & 0x20)) return;
    c->p7FFD=val & (c->reg[511] ? 0x3f : 0xff);
    c->flgROM=!!(val & 0x10);
    croc_map(c);
}
static xPort croc_ports[]={
    {0x0001,0x00fe,2,2,2,xInFE,xOutFE},
    {0x8002,0x7ffd,2,2,2,NULL,croc_page},
    {0xc002,0xbffd,2,2,2,NULL,xOutBFFD},
    {0xc002,0xfffd,2,2,2,xInFFFD,xOutFFFD},
    {0x00ff,0x001f,0,2,2,xIn1F,NULL},
    {0x0000,0x0000,2,2,2,NULL,NULL}
};
static void croc_out(Computer *c,int port,int val) {
    /* Internal IORQ_OUT is downstream of expansion bus and NemoIDE.
       Only modeled peripherals can claim a port in this implementation. */
    if(difOut(c->dif,port,val,c->flgBDI)) return;
    if(ideOut(c->ide,port,val,c->flgBDI)) return;
    if(gsWrite(c->gs,port,val)) return;
    hwOut(croc_ports,c,port,val,1);
}
static int croc_in(Computer *c,int port) {
    int r=0xff;
    if(difIn(c->dif,port,&r,c->flgBDI)) return r;
    if(ideIn(c->ide,port,&r,c->flgBDI)) return r;
    if(gsRead(c->gs,port,&r)) return r;
    r=hwIn(croc_ports,c,port);
    return r<0 ? 0xff : r;
}
static xPortDsc croc_desc[]={{0x7ffd,REG_BYTE,offsetof(Computer,p7FFD)},{-1,0,0}};
HardWare croc_hw_core={HW_CROCODILE,HWG_ZX,"CrocodileV3","Crocodile v3 (experimental)",16,MEM_1M|MEM_128K,1.0,NULL,16,croc_desc,
    zx_init,croc_map,croc_out,croc_in,stdMRd,stdMWr,zx_irq,zx_ack,croc_reset,zx_sync,zx_keyp,zx_keyr,zx_vol};

