from pathlib import Path
r=Path(__file__).resolve().parent
s=(r/'reference-base.c').read_text()
insert=r'''
/* Menu observation: physical ROM/RAM fetches, text reads, explicit disk guard. */
static cbHwMrd orig_mrd;
static unsigned char visited[16][16384],ram_exec[16][16384],text_read[16384];
static int phase,ata_write_ct;
static int menu_mrd(Computer*c,int adr,int m1){
 int v=orig_mrd(c,adr,m1);
 xAdr a=mem_get_xadr(c->mem,adr);
 int bank=a.abs/16384,off=a.abs&16383;
 if(bank>=0&&bank<16){
  if(a.type==MEM_ROM){if(m1)visited[bank][off]=1;else if(bank==6)text_read[off]=1;}
  if(a.type==MEM_RAM&&m1)ram_exec[bank][off]=1;
 }
 return v;
}
static void menu_checkpoint(Computer*c,int step,int key){
 char p[64];snprintf(p,sizeof p,"coverage-%02d.bin",step);
 FILE*f=fopen(p,"wb");if(!f)exit(85);
 fwrite(visited,1,sizeof visited,f);fwrite(ram_exec,1,sizeof ram_exec,f);fwrite(text_read,1,sizeof text_read,f);fclose(f);
 memset(visited,0,sizeof visited);memset(ram_exec,0,sizeof ram_exec);memset(text_read,0,sizeof text_read);
 printf("MENU_PHASE %d key=%c P1=%02x P7=%02x SP=%04x writes=%d\n",step,key,c->p1FFD,c->p7FFD,cpu_get_sp(c->cpu),ata_write_ct);
 phase=step;
}
'''
# Insert before scorp routine (with declarations available before trace_out).
s=s.replace('static void trace_out(Computer *c,int port,int val){',insert+r'''
static void trace_out(Computer *c,int port,int val){
 if(getenv("SC25_MENU")&&(port&255)==0xf0&&(val==0x30||val==0x31)){
  ATADev*d=c->ide->master;
  unsigned lba=(d->reg.head&HDF_LBA)?d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24):((unsigned)d->reg.cyl*16+(d->reg.head&15))*32+d->reg.sec-1;
  fprintf(stderr,"SC25 ATA WRITE lba=%u count=%d phase=%d\n",lba,d->reg.count,phase);
  if(lba!=2||d->reg.count!=1||(d->reg.head&HDF_DRV)||val!=0x30)exit(86);
  ata_write_ct++;
 }
''',1)
s=s.replace('saved_out=c->hw->out;saved_in=c->hw->in;c->hw->out=trace_out;c->hw->in=trace_in;', 'saved_out=c->hw->out;saved_in=c->hw->in;c->hw->out=trace_out;c->hw->in=trace_in;if(getenv("SC25_MENU")){orig_mrd=c->hw->mrd;c->hw->mrd=menu_mrd;}',1)
lead,s=s.split('static int scorp_run',1)
s=s.replace('printf("end PC=%04x instructions=', 'if(getenv("SC25_MENU"))menu_checkpoint(c,0,\'0\');\n    printf("end PC=%04x instructions=',1)
needle='screen(c,path);\n            printf("step=%d key='
assert needle in s
s=s.replace(needle,'screen(c,path);\n            if(getenv("SC25_MENU"))menu_checkpoint(c,step,*k);\n            printf("step=%d key=',1)
(r/'reference.c').write_text((lead+'static int scorp_run'+s).replace('if(lba!=2||d->reg.count!=1','if((lba!=0&&lba!=2&&lba!=32&&lba!=33&&lba!=58)||d->reg.count!=1'))

