from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage40/boot.c').read_text()
s=s.replace('allow_write, zero_mode;','allow_write, zero_mode, manage_mode;')
s=s.replace('lba==plan[ata_write+1-zero_mode]','lba==(manage_mode?32:plan[ata_write+1-zero_mode])')
s=s.replace('ata_write<5+zero_mode','ata_write<(manage_mode?1:5+zero_mode)')
s=s.replace('int writable=(!strcmp(argv[5],"create-flow")','manage_mode=!strncmp(argv[5],"manage-",7);\n  int writable=(manage_mode||!strcmp(argv[5],"create-flow")')
s=s.replace('||(!strncmp(argv[5],"create-",7)&&!zero_mode))?', '||manage_mode||(!strncmp(argv[5],"create-",7)&&!zero_mode))?')
needle=' }else if(!strncmp(argv[5],"create-",7)){'
assert s.count(needle)==1
s=s.replace(needle,''' }else if(manage_mode){
  assert(memRd(c->mem,0x8c00)==0xa5&&!memRd(c->mem,P_ROOT_EMPTY));
  int rename=!strcmp(argv[5],"manage-rename")||!strcmp(argv[5],"manage-cancel")||!strcmp(argv[5],"manage-stale")||!strcmp(argv[5],"manage-duplicate");
  int middle=!strcmp(argv[5],"manage-middle");
  int pad=!strcmp(argv[5],"manage-pad");
  tap(c,7,3,0,P_CREATE_PROMPT);
  until(c,P_CREATE_TYPE,2000000);tick(c,1000);
  if(rename)keyline(c,5,3,0);else keyline(c,6,2,0);
  tick(c,1000);
  keyline(c,4,pad?0:(rename||middle)?1:2,0);
  if(pad){
   until(c,P_KEY_POLL,2000000);assert(!ata_write);
  }else{
   if(rename){
    if(!strcmp(argv[5],"manage-duplicate")){
      keyline(c,2,2,0);keyline(c,6,1,0);keyline(c,6,2,0);keyline(c,2,1,0);keyline(c,6,1,0);
    }else{
      keyline(c,6,4,0);keyline(c,6,0,0);keyline(c,0,2,0);keyline(c,5,2,0);keyline(c,6,1,0); // games
    }
    keyline(c,1,0,0);
   }
   if(middle||!strcmp(argv[5],"manage-duplicate")){
    tick(c,1000);assert(memRd(c->mem,P_UI_RESULT)==0xea&&!ata_write);
    tick(c,1000);keyline(c,5,0,0);
   }else{
    tick(c,1000);assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);shot(c,"preview.scr");
    if(!strcmp(argv[5],"manage-cancel"))keyline(c,5,0,0);
    else if(!strcmp(argv[5],"manage-stale")){
      // Change one byte on the independent clone *after* preview from the host.
      // No other image or device is touched. Guard must stop before any ATA write.
      FILE*f=c->ide->master->file;assert(fseek(f,33*512+16+10,SEEK_SET)==0);assert(fputc('x',f)!=EOF);assert(!fflush(f));
      keyline(c,2,4,0);tick(c,1000);
      assert(memRd(c->mem,P_UI_RESULT)==0xea&&!ata_write);tick(c,1000);keyline(c,5,0,0);
    }else{
      allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,3000000);
      assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==1&&data_out==512);
      allow_write=0;
    }
   }
   until(c,P_KEY_POLL,3000000);
  }
  shot(c,"managed.scr");
'''+needle)
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
