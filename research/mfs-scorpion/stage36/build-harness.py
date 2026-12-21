"""Add device/MBR scenarios to Lab35 cold-boot harness."""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage35/boot.c').read_text()
s=s.replace('#include "../stage33/parent.h"','#include "parent.h"')
s=s.replace('strcmp(argv[5],"valid")==0?P_KEY_POLL:BROWSER_ERROR_WAIT',
            '(!strcmp(argv[5],"valid")||!strcmp(argv[5],"fresh-mfs"))?P_KEY_POLL:BROWSER_ERROR_WAIT')
a=s.index(' }else{\n  assert(strcmp(argv[5],"absent")')
b=s.index(' // Quit via',a)
s=s[:a]+r''' }else if(!strcmp(argv[5],"fresh-mfs")){
  assert(memRd(c->mem,0x8c00)==0xa5&&memRd(c->mem,P_ROOT_EMPTY)==1);
  unsigned before=ata_read;
  tap(c,0,2,0,P_KEYWAIT);step(c);until(c,P_KEY_POLL,2000000);
  assert(!modal&&ata_read==before);
  puts("FRESH_MFS valid container, empty local table accepted");
 }else{
  int status=0;
  if(!strcmp(argv[5],"absent"))status=0xe1;
  else if(!strcmp(argv[5],"blank"))status=0xe8;
  else if(!strcmp(argv[5],"foreign"))status=0xe7;
  else if(!strcmp(argv[5],"bad-signature"))status=0xe2;
  else if(!strcmp(argv[5],"bad-root"))status=0xe5;
  assert(status&&memRd(c->mem,0x8c00)==status);
  unsigned before=ata_read;
  printf("DIAG mode=%s status=%02x retry_before_reads=%u\n",argv[5],status,before);
  tap(c,5,3,0,P_RETRY_RELEASE);until(c,BROWSER_ERROR_WAIT,2000000);
  assert(memRd(c->mem,0x8c00)==status);
  if(status==0xe1)assert(ata_read==before);
  else assert(ata_read>before);
  printf("DIAG_RETRY same_status=%02x extra_reads=%u\n",status,ata_read-before);
 }
'''+s[b:]
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
