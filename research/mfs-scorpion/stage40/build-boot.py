from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage38/boot.c').read_text()
s=s.replace('static unsigned watch_writes[64], ata_write, data_out, allow_write;','static unsigned watch_writes[64], ata_write, data_out, allow_write, zero_mode;')
s=s.replace('last_lba[64]','last_lba[20000]').replace('ata_read<64','ata_read<20000')
s=s.replace('booted=1;','booted=1;scanner=1;').replace('memRd(c->mem,0x5600)==0xa5&&','')
s=s.replace('pc_prev=pc;compExec(c);','if(pc==P_CREATE_FOUND)printf("KEY %02x BC=%04x HL=%04x\\n",memRd(c->mem,cpu_get_reg(c->cpu,"HL",NULL)),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"HL",NULL));pc_prev=pc;compExec(c);')
s=s.replace('ata_write==1&&data_out<512','ata_write>=1&&data_out<ata_write*512')
s=s.replace('assert(booted&&allow_write&&!ata_write&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1&&d->reg.sec==0&&d->reg.cyl==0&&(d->reg.head&15)==0);','''unsigned plan[]={0,1024,1025,33,32,32};
   unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   assert(booted&&allow_write&&ata_write<5+zero_mode&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1&&lba==plan[ata_write+1-zero_mode]&&data_out==ata_write*512);
   printf("WRITE LBA=%u\\n",lba);''')
s=s.replace('!strcmp(argv[5],"init-confirm");','(!strcmp(argv[5],"create-flow")||!strcmp(argv[5],"create-zero")); zero_mode=!strcmp(argv[5],"create-zero");')
s=s.replace('||!strcmp(argv[5],"fresh-mfs"))?','||!strcmp(argv[5],"fresh-mfs")||(!strncmp(argv[5],"create-",7)&&!zero_mode))?')
s=s.replace('}else if(!strncmp(argv[5],"init-",5)){','''}else if(!strncmp(argv[5],"create-",7)){
  if(zero_mode){
   assert(memRd(c->mem,0x8c00)==0xe8&&memRd(c->mem,P_PLAN_STATUS)==1);
   tap(c,2,2,0,P_INIT_PROMPT);until(c,P_INIT_POLL,2000000);shot(c,"init-confirm.scr");
   tap(c,2,4,0,P_INIT_YES_RELEASE);allow_write=1;until(c,P_KEY_POLL,3000000);
   assert(ata_write==1&&data_out==512&&memRd(c->mem,P_INIT_RESULT)==0xa5);
   allow_write=0;
  }
  assert(memRd(c->mem,P_ROOT_EMPTY)==1);
  tap(c,7,3,0,P_CREATE_PROMPT);
  until(c,P_CREATE_TYPE,2000000);tick(c,1000);shot(c,"create.scr");
  keyline(c,5,4,0); // T
  keyline(c,4,0,0); // 1
  keyline(c,5,4,0);keyline(c,5,3,0);keyline(c,6,2,0); // trd
  keyline(c,1,0,0); // ENTER
  until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);shot(c,"preflight.scr");
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&ata_write==zero_mode);
  if(!strcmp(argv[5],"create-cancel")){
    keyline(c,5,0,0);until(c,P_KEY_POLL,2000000);
    assert(memRd(c->mem,P_ROOT_EMPTY)==1&&!ata_write);
  }else{
    allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
    assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==4+zero_mode&&data_out==2048+512*zero_mode&&!memRd(c->mem,P_ROOT_EMPTY));
    shot(c,"collection.scr");
    tap(c,7,3,0,P_CREATE_PROMPT);
    until(c,P_CREATE_TYPE,2000000);tick(c,1000);
    keyline(c,2,2,0); // I
    keyline(c,4,0,0); // 1 -> 256 KiB
    keyline(c,2,2,0);keyline(c,6,1,0);keyline(c,6,2,0);keyline(c,2,1,0);keyline(c,6,1,0); // isdos
    keyline(c,1,0,0);
    until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);assert(memRd(c->mem,P_UI_RESULT)==0xa6&&ata_write==4+zero_mode);
    keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
    assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==5+zero_mode&&data_out==2560+512*zero_mode);
    allow_write=0;shot(c,"isdos.scr");
  }
 }else if(!strncmp(argv[5],"init-",5)){''')
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
