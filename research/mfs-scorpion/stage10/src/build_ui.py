from pathlib import Path
import subprocess,json
r=Path(__file__).resolve().parent
s=(r/'../stage4/headless/run.c').read_text()
pos=s.index('    long n=0;long long ticks=0;for(;n<10000000;n++){',s.index('static int mfs_pent_run'))
end=s.index('    c->hw->out=lab4_out_base',pos)
s=s[:pos]+'''    long n=0;long long ticks=0;
    for(;n<2000000;n++){compExec(c);ticks+=c->cpu->t;if(c->cpu->flgHALT)break;}
    char path[2048];snprintf(path,sizeof path,"%s.00.ppm",argv[5]);screen(c,path);
    printf("initial status=%02x DOS=%d BDI=%d PC=%04x\\n",memRd(c->mem,0x9000),c->flgDOS,c->flgBDI,cpu_get_pc(c->cpu));
    const char*keys=getenv("UI_KEYS");if(!keys)keys="";
    const char*rows[]={" Smnb", "Elkjh", "poiuy", "09876", "12345", "qwert", "asdfg", "Czxcv"};
    for(int k=0;keys[k] && !c->cpu->flgHALT;k++){
        int row=-1,mask=0;
        for(int i=0;i<8;i++){const char*p=strchr(rows[i],keys[k]);if(p){row=i;mask=1<<(p-rows[i]);break;}}
        if(row<0)return 9;c->keyb->map[row]&=~mask;
        for(int j=0;j<600000 && !c->cpu->flgHALT;j++)compExec(c);
        comp_kbd_release(c);for(int j=0;j<600000 && !c->cpu->flgHALT;j++)compExec(c);
        snprintf(path,sizeof path,"%s.%02d.ppm",argv[5],k+1);screen(c,path);
        printf("key=%c level=%d page=%d status=%02x PC=%04x halted=%d\\n",keys[k],memRd(c->mem,SYM_LEVEL),memRd(c->mem,SYM_PAGE),memRd(c->mem,0x9000),cpu_get_pc(c->cpu),c->cpu->flgHALT);
    }
    printf("reads=%u identify=%u rejected=%u\\n",lab4_reads,lab4_identifies,lab4_rejected);
    f=fopen(argv[5],"wb");if(!f)return 6;for(int q=0x8000;q<0xc000;q++)fputc(memRd(c->mem,q),f);fclose(f);
'''+s[end:]
s='#include "ui-symbols.h"\n'+s
(r/'ui-run.c').write_text(s)
sym=json.loads((r/'symbols.json').read_text())
(r/'ui-symbols.h').write_text('\n'.join(f'#define SYM_{k.upper()} 0x{sym[k]:04x}' for k in ('level','page'))+'\n')
src=r/'../stage4/Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(r/'ui-run.c'),'-o',str(r/'ui-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/'ui-run'),str(r/'ui-run.o'),*[str(p) for p in (r/'../stage4/headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
