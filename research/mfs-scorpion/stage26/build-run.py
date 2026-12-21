from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
s=(r.parent/'stage22/coverage-run.c').read_text()
s=s.replace('#include "croc_model.h"','#include "croc_model.h"\n#include "bank-placement.h"')
s=s.replace('static int hook,','static int bank_active,bank_loaded,bank_scanned,bank_returned;static unsigned char bank_before[1048576];static unsigned long bank_writes;\nstatic int hook,',1)
needle='static void watch_write(Computer*c,int addr,int val) {'
s=s.replace(needle,needle+r'''
 if(bank_active){
  MemPage *pg=mem_get_page(c->mem,addr);
  if(pg->type!=MEM_RAM){fprintf(stderr,"BANK unexpected non-RAM write %04x\n",addr);exit(97);}
  unsigned off=(unsigned)((unsigned char*)pg->data-c->mem->ramData)+(addr&255);
  int permitted=(addr>=0xc000&&addr<0xc000+1540)||(addr>=0xd000&&addr<0xd600)||(addr>=0xd800&&addr<0xd800+476)||(addr>=0xda00&&addr<0xda50)||(addr>=0xff00&&addr<=0xffff);
  if(off/16384!=6||!permitted){fprintf(stderr,"BANK outside write addr=%04x phys=%06x\n",addr,off);exit(97);}
  bank_writes++;
 }
''',1)
needle='static void tick(Computer*c,long n){for(long i=0;i<n;i++){int pc=cpu_get_pc(c->cpu);'
s=s.replace(needle,needle+r'''
if(pc==0x2885&&rom2_pc(c,pc)&&!bank_active&&!bank_returned){
 assert(c->p7FFD==7&&!c->flgROM&&!c->flgDOS);
 // Deliberate test sentinel: emulate nonempty pre-existing contents of work bank.
 for(unsigned j=0;j<16384;j++)c->mem->ramData[6*16384+j]=(unsigned char)(j*73+(j>>8)*41+0xa5);
 memcpy(bank_before,c->mem->ramData,sizeof bank_before);
 bank_active=1;printf("BANK_ENTRY P7=%02x SP=%04x\n",c->p7FFD,cpu_get_sp(c->cpu));
}
if(bank_active&&pc==0xc008&&!bank_loaded){
 xAdr a=mem_get_xadr(c->mem,pc);
 assert(a.type==MEM_RAM&&a.abs/16384==6&&c->p7FFD==6);
 int d=0,e=0;for(int j=0;j<scanner_len;j++)d+=memRd(c->mem,0xc000+j)!=scanner[j];
 for(int j=0;j<payload_len;j++)e+=memRd(c->mem,0xd800+j)!=payload[j];
 assert(scanner_len==1540&&payload_len==476&&!d&&!e);
 bank_loaded=1;printf("BANK_LOADED bank=%d scanner=%zu diff=%d common=%zu diff=%d SP=%04x\n",a.abs/16384,scanner_len,d,payload_len,e,cpu_get_sp(c->cpu));
}
if(bank_active&&bank_loaded&&pc==AFTER_BANK_SCAN&&!bank_scanned){
 assert(rom2_pc(c,pc)&&c->p7FFD==6);
 bank_scanned=1;printf("BANK_SCAN_API ");for(int j=0;j<80;j++)printf("%02x",memRd(c->mem,0xda00+j));puts("");
}
if(bank_active&&bank_scanned&&pc==0x281c&&rom2_pc(c,pc)){
 assert(c->p7FFD==7&&!c->flgROM&&!c->flgDOS&&cpu_get_sp(c->cpu)==0x5bff);
 xAdr a=mem_get_xadr(c->mem,0xc000);assert(a.type==MEM_RAM&&a.abs/16384==7);
 unsigned inside=0,outside=0,untouched=0;
 for(unsigned j=0;j<sizeof bank_before;j++)if(bank_before[j]!=c->mem->ramData[j]){
  if(j/16384!=6)outside++;
  else {inside++;unsigned k=(j&16383)+0xc000;
   if(!((k>=0xc000&&k<0xc000+1540)||(k>=0xd000&&k<0xd600)||(k>=0xd800&&k<0xd800+476)||(k>=0xda00&&k<0xda50)||(k>=0xff00)))untouched++;
  }
 }
 printf("BANK_RETURN P7=%02x mapped_bank=%d SP=%04x work_diff=%u other_ram_diff=%u work_outside_ranges_diff=%u writes=%lu\n",c->p7FFD,a.abs/16384,cpu_get_sp(c->cpu),inside,outside,untouched,bank_writes);
 assert(!outside&&!untouched&&inside>0);
 bank_active=0;bank_returned++;returned++;
}
''',1)
(r/'bank-run.c').write_text(s)
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage22'),'-c',str(r/'bank-run.c'),'-o',str(r/'bank-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/'bank-run'),str(r/'bank-run.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
