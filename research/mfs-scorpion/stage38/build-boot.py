from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage37/boot.c').read_text()
s=s.replace('#include <assert.h>','#include <assert.h>\n#include <sys/stat.h>\n#include <unistd.h>\n#include <limits.h>')
s=s.replace('static unsigned watch_writes[64];','static unsigned watch_writes[64], ata_write, data_out, allow_write;')
s=s.replace('assert(p!=0x8010&&p!=0x8011);','if(p==0x8010||p==0x8011){assert(allow_write&&ata_write==1&&data_out<512);data_out++;}')
s=s.replace('if(!((!booted||p==0x80f0)', '''if(v==0x30&&p==0x80f0){
   ATADev*d=c->ide->master;
   assert(booted&&allow_write&&!ata_write&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1&&d->reg.sec==0&&d->reg.cyl==0&&(d->reg.head&15)==0);
   ata_write++;
  }else if(!((!booted||p==0x80f0)''')
s=s.replace('c->ide->master->file=fopen(argv[4],"rb");','''int writable=!strcmp(argv[5],"init-confirm");
  if(writable){
   struct stat st; char p[PATH_MAX],cwd[PATH_MAX];
   assert(getenv("LAB38_WRITE")&&!strcmp(getenv("LAB38_WRITE"),"YES"));
   assert(!lstat(argv[4],&st)&&S_ISREG(st.st_mode)&&st.st_nlink==1&&realpath(argv[4],p)&&getcwd(cwd,sizeof cwd)&&!strncmp(p,cwd,strlen(cwd))&&p[strlen(cwd)]=='/');
  }
  c->ide->master->file=fopen(argv[4],writable?"r+b":"rb");''')
s=s.replace('}else if(!strcmp(argv[5],"fresh-mfs")){','''}else if(!strncmp(argv[5],"init-",5)){
  assert(memRd(c->mem,0x8c00)==0xe8);
  unsigned before=ata_read;
  if(!strcmp(argv[5],"init-dirty")){
   assert(memRd(c->mem,P_PLAN_STATUS)==2);
   key(c,2,2,0);tick(c,50000);comp_kbd_release(c);tick(c,50000);
   assert(ata_read==before&&!ata_write);
  }else{
   assert(memRd(c->mem,P_PLAN_STATUS)==1);
   tap(c,2,2,0,P_INIT_PROMPT);until(c,P_INIT_POLL,2000000);shot(c,"confirm.scr");
   assert(!ata_write&&ata_read==before);
   if(!strcmp(argv[5],"init-confirm")){
    tap(c,2,4,0,P_INIT_YES_RELEASE);allow_write=1;until(c,P_KEY_POLL,3000000);
    assert(memRd(c->mem,P_INIT_RESULT)==0xa5&&memRd(c->mem,P_INIT_VERIFIED)==1&&ata_write==1&&data_out==512&&memRd(c->mem,P_ROOT_EMPTY)==1);
    allow_write=0;shot(c,"created.scr");
   }else{
    tap(c,5,0,0,P_RETRY_RELEASE);until(c,BROWSER_ERROR_WAIT,3000000);
    assert(!ata_write&&memRd(c->mem,P_PLAN_STATUS)==1);
   }
  }
 }else if(!strcmp(argv[5],"fresh-mfs")){''')
s=s.replace('ATA_WRITE=0 FDC_WRITE','ATA_WRITE=%u FDC_WRITE').replace('argv[5],fdc_cmds,fdc_reads,ata_read);','argv[5],fdc_cmds,fdc_reads,ata_read,ata_write);')
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
