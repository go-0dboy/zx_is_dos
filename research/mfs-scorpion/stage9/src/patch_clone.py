from pathlib import Path
src=Path('../stage3/run.c').read_text()
src=src.replace('#include <stdio.h>','#include <stdio.h>\n#include <assert.h>')
src=src.replace('static int rtc_enable;', '''static int rtc_enable, copy_active;
static unsigned copy_writes;
static void check_write(Computer*c,int port,int val){
    if(!copy_active || (port&255)!=0xf0 || (val!=0x30 && val!=0x31))return;
    ATADev*d=c->ide->master;
    unsigned lba=(d->reg.head&HDF_LBA)?d->reg.sec+(d->reg.cyl<<8)+((d->reg.head&15)<<24):
        ((d->reg.cyl*16+(d->reg.head&15))*32)+d->reg.sec-1;
    if(lba<33283 || lba>=34563 || d->reg.count!=1 || (d->reg.head&16)){
        fprintf(stderr,"Blocked ATA write LBA=%u n=%d head=%02x\\n",lba,d->reg.count,d->reg.head);abort();}
    copy_writes++;
}'''.replace('ATADev*','ATADev*'))
src=src.replace('    saved_out(c,port,val);','    check_write(c,port,val);\n    saved_out(c,port,val);',1)
p=src.index('            if(*k==\'X\'){',src.index('static int scorp_run'))
q=src.index('            }else if(*k==\'~\'){',p)
src=src[:p]+'''            if(*k=='X'){
                const char *path=getenv("CROC_TRD0"); assert(path);
                FILE *f=fopen(path,"rb"); assert(f);
                unsigned char expected[4096];
                unsigned char code[]={0xf3,0x31,0xf0,0xbf,0x3e,0,0x01,0,0,0x11,0,0,0x21,0,0xa0,0xcd,0x13,0x3d,0x76};
                c->dif->fdc->flop[0]->protect=1;
                int tracks=getenv("COPY_TRACKS")?atoi(getenv("COPY_TRACKS")):160;
                assert(tracks>=1 && tracks<=160);
                int start=getenv("COPY_START")?atoi(getenv("COPY_START")):0;
                assert(start>=0 && start+tracks<=160);
                assert(!fseek(f,start*4096L,SEEK_SET));
                copy_active=1;
                for(int t=start;t<start+tracks;t++){
                    assert(fread(expected,1,4096,f)==4096);
                    for(int i=0;i<4096;i++)memWr(c->mem,0xa000+i,0xcc);
                    for(int op=0;op<5;op++){
                        // SELECT A, READ track, SELECT B, WRITE track, READ track.
                        code[5]=(op>=2)?1:0;code[7]=(op==0||op==2)?1:(op==3?6:5);
                        code[8]=(op==0||op==2)?0:16;code[11]=t;
                        if(op==4)for(int i=0;i<4096;i++)memWr(c->mem,0xa000+i,0xcc);
                        for(int j=0;j<sizeof(code);j++)memWr(c->mem,0x9000+j,code[j]);
                        c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x9000);
                        long steps=0;while(cpu_get_pc(c->cpu)!=0x9012 && steps<30000000){compExec(c);ticks+=c->cpu->t;steps++;}
                        if(steps>=30000000){fprintf(stderr,"Timeout tr=%d op=%d pc=%04x\\n",t,op,cpu_get_pc(c->cpu));return 9;}
                        if(op==1||op==4){
                            int diff=0;for(int i=0;i<4096;i++)diff+=memRd(c->mem,0xa000+i)!=expected[i];
                            printf("track=%d op=%d diff=%d steps=%ld drive=%d A=%02x F=%02x error=%02x\\n",t,op,diff,steps,memRd(c->mem,0x5cf6),c->cpu->regA,cpu_get_flag(c->cpu),memRd(c->mem,0x5d0f));fflush(stdout);
                            if(diff)return 10;
                        }else {printf("track=%d op=%d steps=%ld drive=%d A=%02x F=%02x error=%02x\\n",t,op,steps,memRd(c->mem,0x5cf6),c->cpu->regA,cpu_get_flag(c->cpu),memRd(c->mem,0x5d0f));fflush(stdout);}
                    }
                }
                printf("Copy finished tracks=%d ATA WRITE commands=%u\\n",tracks,copy_writes);
                copy_active=0;fclose(f);
'''+src[q:]
Path('clone-run.c').write_text(src)
