"""Test plan arithmetic in the actual bootable Z80 browser using Lab36's write guard."""
from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parent/'stage36/build-harness.py').read_text()
needle="  else if(!strcmp(argv[5],\"blank\"))status=0xe8;"
replacement='''  else if(!strncmp(argv[5],"plan-",5))status=0xe8;
'''+needle
assert s.count(needle)==1
s=s.replace(needle,replacement)
needle='  unsigned before=ata_read;\n  printf("DIAG mode='
assert s.count(needle)==1
s=s.replace(needle,r'''  if(!strncmp(argv[5],"plan-",5)){
   const char*m=argv[5]+5;
   unsigned spt=memRd(c->mem,P_PLAN_SPT)+256*memRd(c->mem,P_PLAN_SPT+1);
   unsigned start=0,len=0;
   for(unsigned i=0;i<4;i++){start|=(unsigned)memRd(c->mem,P_PLAN_START+i)<<(i*8);len|=(unsigned)memRd(c->mem,P_PLAN_LEN+i)<<(i*8);}
   unsigned ps=memRd(c->mem,P_PLAN_STATUS);
   if(!strcmp(m,"unsupported"))assert(ps==0&&spt==17);
   else if(!strcmp(m,"tiny"))assert(ps==0&&spt==32);
   else{
    unsigned cap=!strcmp(m,"63")?987840:501760;
    assert(spt==(!strcmp(m,"63")?63:32)&&start==spt&&len==((cap-start)&~2047u));
    unsigned dirty=!strncmp(m,"dirty-",6)&&strcmp(m,"dirty-later")!=0;
    assert(ps==(dirty?2:1));
    unsigned want[]={2,58,spt,spt+1};
    unsigned n= !strcmp(m,"dirty-2")?1:!strcmp(m,"dirty-58")?2:!strcmp(m,"dirty-root")?3:!strcmp(m,"dirty-root2")?4:4;
    assert(ata_read>=n&&last_lba[ata_read-n-1]==0);
    for(unsigned i=0;i<n;i++)assert(last_lba[ata_read-n+i]==want[i]);
   }
   printf("PLAN mode=%s status=%u spt=%u start=%u length=%u\n",m,ps,spt,start,len);
  }
  unsigned before=ata_read;
  printf("DIAG mode=''' )
exec(compile(s,str(r.parent/'stage36/build-harness.py'),'exec'))
