from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage45/boot.c').read_text()
s=s.replace('static int rom2(','''static int copy_mode,copy_import,copy_export,copy_active,fdc_write,fdc_at_start;
static int rom2(''')
s=s.replace('assert(b==2||b==5||b==6);','assert(b==2||b==5||b==6||(copy_active&&b==0&&a>=0xc000&&a<0xe400));')
s=s.replace('  assert((v&0xe0)!=0xa0&&(v&0xf0)!=0xf0);','''  if((v&0xe0)==0xa0||(v&0xf0)==0xf0){
    FDC*d=c->dif->fdc;
    assert(copy_active&&copy_export&&fdc_write<2560&&v==(d->side?0xaa:0xa2)&&d->flp==d->flop[0]&&!d->flp->protect&&d->trk*2+d->side==fdc_write/16&&d->sec==fdc_write%16+1);
    fdc_write++;
  }''')
s=s.replace('ata_write<(manage_mode?1:5+zero_mode)','ata_write<(copy_import?1280:manage_mode?1:5+zero_mode)').replace('lba==(manage_mode?32:plan[ata_write+1-zero_mode])','lba==(copy_import?1027+ata_write:manage_mode?32:plan[ata_write+1-zero_mode])')
s=s.replace('assert(v==0x16||v==7);','assert(v==0x16||v==7||(copy_mode&&(v==6||v==0x10)));')
s=s.replace(' assert(argc==6);',' assert(argc==6||argc==7); copy_mode=!strncmp(argv[5],"copy-",5);copy_import=!strcmp(argv[5],"copy-import");copy_export=!strcmp(argv[5],"copy-export")||!strcmp(argv[5],"copy-protected")||!strcmp(argv[5],"copy-bootdisk");assert((argc==7)==copy_mode);')
s=s.replace('int writable=(manage_mode||','int writable=(copy_import||!strcmp(argv[5],"copy-stale")||manage_mode||')
s=s.replace('||manage_mode||(!strncmp','||copy_mode||manage_mode||(!strncmp')
old=' }else if(manage_mode){'
assert s.count(old)==1
s=s.replace(old,''' }else if(copy_mode){
  assert(memRd(c->mem,0x8c00)==0xa5);
  // Open actual collection slot 1, then choose virtual disk slot 0 using keyboard.
  keyline(c,4,1,0);until(c,P_KEY_POLL,2000000);assert(memRd(c->mem,P_LEVEL)==1);
  tap(c,4,0,0,P_COPY_SELECT);
  if(!strcmp(argv[5],"copy-stock")){
   until(c,P_COPY_WAIT,2000000);assert(!ata_write&&!fdc_write);
   shot(c,"guard.scr");tick(c,1000);keyline(c,5,0,0);until(c,P_KEY_POLL,2000000);
  }else{
   until(c,P_COPY_DIRECTION,2000000);shot(c,"direction.scr");tick(c,1000);
   copy_active=1;fdc_at_start=fdc_reads;
   tap(c,copy_export?0:6,copy_export?4:3,0,P_COPY_RETURN);
   until(c,P_COPY_CONFIRM_POLL,3000000);
   assert(memRd(c->mem,P_COPY_STATUS)==0xa6&&!ata_write&&!fdc_write&&fdc_reads==fdc_at_start);
   shot(c,"confirm.scr");tick(c,1000);
   if(!strcmp(argv[5],"copy-cancel"))keyline(c,5,0,0);
   else{
    if(!strcmp(argv[5],"copy-stale")){
      FILE*f=c->ide->master->file;assert(fseek(f,(1024+1)*512+10,SEEK_SET)==0&&fputc('x',f)!=EOF&&!fflush(f));
    }
    else if(strcmp(argv[5],"copy-bootdisk")){
      // Physical media swap happens only at confirmation; no RAM injection.
      if(strcmp(argv[6],"none")){
       struct stat st;char p[PATH_MAX],cwd[PATH_MAX];
       assert(!lstat(argv[6],&st)&&S_ISREG(st.st_mode)&&st.st_nlink==1&&st.st_size==655360&&realpath(argv[6],p)&&getcwd(cwd,sizeof cwd)&&!strncmp(p,cwd,strlen(cwd))&&p[strlen(cwd)]=='/');
       assert(loadTRD(c,argv[6],0)==ERR_OK);
       c->dif->fdc->flop[0]->protect=!copy_export||!strcmp(argv[5],"copy-protected");
      }else flp_eject(c->dif->fdc->flop[0]);
    }else c->dif->fdc->flop[0]->protect=0;
    if(strcmp(argv[5],"copy-stale"))tick(c,1000000);allow_write=copy_import;tap(c,2,4,0,P_COPY_INVOKE);
    until(c,P_COPY_WAIT,1500000000U);
    unsigned status=memRd(c->mem,P_COPY_STATUS),tracks=memRd(c->mem,P_COPY_TRACKS),verified=memRd(c->mem,P_COPY_VERIFIED)+256*memRd(c->mem,P_COPY_VERIFIED+1);
    printf("COPY status=%02x tracks=%u verified=%u fdc_write=%u fdc_read=%u ata_write=%u\\n",status,tracks,verified,fdc_write,fdc_reads-fdc_at_start,ata_write);
    if(copy_import||!strcmp(argv[5],"copy-export")){
     assert(status==0xa5&&tracks==160&&verified==1280);
     assert(copy_import?(ata_write==1280&&data_out==655360&&fdc_write==0&&fdc_reads-fdc_at_start==2560):(ata_write==0&&fdc_write==2560&&fdc_reads-fdc_at_start==5120));
     if(copy_export)assert(saveTRD(c,argv[6],0)==ERR_OK);
    }else assert(status>=0xe0&&!ata_write&&!fdc_write);
    shot(c,"result.scr");tick(c,1000);allow_write=0;keyline(c,5,0,0);
   }
   until(c,P_KEY_POLL,3000000);copy_active=0;assert(memRd(c->mem,P_LEVEL)==0);
  }
  shot(c,"copy-back.scr");
'''+old)
s=s.replace(' int pc=cpu_get_pc(c->cpu);',' int pc=cpu_get_pc(c->cpu);\n if(copy_mode&&pc==P_COPY_RETURN)printf("COPY_RETURN status=%02x slot=%u/%u range=%02x%02x left=%u\\n",memRd(c->mem,0x4700),memRd(c->mem,0x4702),memRd(c->mem,0x4703),memRd(c->mem,0x4709),memRd(c->mem,0x4708),memRd(c->mem,0x4701));',1)
s=s.replace('left=%u\\n",memRd(c->mem,0x4700)','left=%u reason=%02x\\n",memRd(c->mem,0x4700)').replace('memRd(c->mem,0x4701));','memRd(c->mem,0x4701),memRd(c->mem,0x4710));')
s=s.replace('  fdc_cmds++;','  fdc_cmds++;if(copy_active&&fdc_reads-fdc_at_start<2)printf("FDC cmd=%02x trk=%d side=%d\\n",v,c->dif->fdc->trk,c->dif->fdc->side);')
s=s.replace('static int in(Computer*c,int p){return croc_in(c,p);}','static int in(Computer*c,int p){int v=croc_in(c,p);if(copy_active&&c->flgBDI&&(p&255)==0x1f&&fdc_reads-fdc_at_start<2)printf("FDC status=%02x\\n",v);return v;}')
s=s.replace('FDC_WRITE=0 ROM_DIFF','FDC_WRITE=%u ROM_DIFF').replace('ata_read,ata_write);','ata_read,ata_write,fdc_write);')
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
