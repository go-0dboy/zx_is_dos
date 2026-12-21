from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage46/boot.c').read_text()
s=s.replace('static int copy_mode,','static int manage_cross,manage_second,manage_last,manage_stale_delete;\nstatic int copy_mode,')
s=s.replace('manage_mode?1:5+zero_mode','manage_mode?(manage_cross?2:1):5+zero_mode').replace('manage_mode?32:plan','manage_mode?(manage_second||manage_last?33:32+ata_write):plan')
s=s.replace('manage_mode=!strncmp(argv[5],"manage-",7);','''manage_mode=!strncmp(argv[5],"manage-",7);
  manage_cross=!strcmp(argv[5],"manage-cross");manage_second=!strcmp(argv[5],"manage-second");manage_last=!strcmp(argv[5],"manage-last63");manage_stale_delete=!strcmp(argv[5],"manage-stale-delete");''')
s=s.replace('int middle=!strcmp(argv[5],"manage-middle");','int middle=!strcmp(argv[5],"manage-middle")||manage_stale_delete;')
s=s.replace('  tap(c,7,3,0,P_CREATE_PROMPT);\n  until(c,P_CREATE_TYPE', '''  if(manage_cross||manage_second||manage_last){
   int pages=manage_cross?7:manage_second?8:15;
   for(int i=0;i<pages;i++){tap(c,0,3,0,P_KEYWAIT);step(c);until(c,P_KEY_POLL,2000000);}
   assert(memRd(c->mem,P_PAGE)==pages);
  }
  tap(c,7,3,0,P_CREATE_PROMPT);
  until(c,P_CREATE_TYPE''',1)
s=s.replace('keyline(c,4,pad?0:(rename||middle)?1:2,0);','keyline(c,4,manage_cross?3:manage_second?0:manage_last?2:pad?0:(rename||middle)?1:2,0);')
s=s.replace('if(middle||!strcmp(argv[5],"manage-duplicate"))','if(!strcmp(argv[5],"manage-duplicate"))')
s=s.replace('else if(!strcmp(argv[5],"manage-stale"))','else if(!strcmp(argv[5],"manage-stale")||manage_stale_delete)')
s=s.replace('assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==1&&data_out==512);','assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==(manage_cross?2:1)&&data_out==512*ata_write);',1)
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
