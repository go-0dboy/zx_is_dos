#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
static void load(const char *p, unsigned char *dst, size_t n) {FILE *f=fopen(p,"rb"); if(!f){perror(p);exit(2);} if(fread(dst,1,n,f)!=n){fprintf(stderr,"short %s\n",p);exit(2);}fclose(f);}
static void screen(Computer*c,const char*path){FILE*f=fopen(path,"wb"); fprintf(f,"P6\n256 192\n255\n"); unsigned char *s=c->mem->ramData+c->vid->vidPage*16384; for(int y=0;y<192;y++)for(int x=0;x<256;x++){int b=s[((y&0xc0)<<5)|((y&7)<<8)|((y&0x38)<<2)|(x>>3)];int a=s[6144+(y>>3)*32+(x>>3)];int col=(b&(128>>(x&7)))?a&7:(a>>3)&7;int v=(a&64)?255:205;unsigned char rgb[3]={(col&2)?v:0,(col&4)?v:0,(col&1)?v:0};fwrite(rgb,1,3,f);}fclose(f);}
static int umt_last_full,umt_passes,umt_errors,umt_max;
static void sample_umt(Computer *c,const char *path) {
    unsigned char *s=c->mem->ramData+c->vid->vidPage*16384;
    int green=0,yellow=0,err=0;
    for(int row=4;row<12;row++)for(int col=0;col<8;col++){
        int pix=0;for(int yy=row*8;yy<row*8+8;yy++)pix|=s[((yy&0xc0)<<5)|((yy&7)<<8)|((yy&0x38)<<2)|col];
        if(!pix)continue;
        int ink=s[6144+32*row+col]&7;
        green+=(ink==4);yellow+=(ink==6);err+=(ink==2||ink==3);
    }
    if(err>umt_errors)umt_errors=err;
    if(green>umt_max){umt_max=green;if(green>=60){char p[1024];snprintf(p,sizeof(p),"%s.max.ppm",path);screen(c,p);printf("UMT max green=%d yellow=%d error=%d\n",green,yellow,err);}}
    int full=green==63 && yellow==1 && !err;
    if(full&&!umt_last_full){umt_passes++;char p[1024];snprintf(p,sizeof(p),"%s.full%d.ppm",path,umt_passes);screen(c,p);printf("UMT full grid: green=%d skipped=%d errors=%d pass=%d\n",green,yellow,err,umt_passes);}
    umt_last_full=full;
}
static int disasm_read(int adr,void *ptr){return ((unsigned char*)ptr)[adr & 0x3fff];}
static cbirq original_video_irq;
static int int_edges;
static void trace_video_irq(int id, void *ptr) {
    Computer *c=(Computer*)ptr;
    if ((id==IRQ_VID_INT || id==IRQ_VID_IEND) && int_edges++<16)
        printf("INT %s ticks=%.2f ray=%d,%d\n",id==IRQ_VID_INT?"start":"end",c->tickCount+(double)c->vid->time/c->nsPerTick,c->vid->ray.xb,c->vid->ray.yb);
    original_video_irq(id,ptr);
}
/* Observe the original LW ROM's manual FDD/side selection loop, without changing I/O. */
static cbHwIwr original_hw_out;
static unsigned fdd_select_count[4][2], fdd_select_errors;
static void trace_fdd_out(Computer *c,int port,int value) {
    int pc=cpu_get_pc(c->cpu);
    original_hw_out(c,port,value);
    if(c->flgBDI && (port&255)==255 && pc>=0x0597 && pc<=0x05a3) {
        int d=value&3, side=(value&0x10)?0:1;
        fdd_select_count[d][side]++;
        if(c->dif->fdc->flp!=c->dif->fdc->flop[d] || c->dif->fdc->side!=side) fdd_select_errors++;
    }
}
static int croc_run(int argc,char**argv) {
    // croc ROM512 slot instructions screen.ppm [disk.img] [compat=0/1]
    if(argc<6) return 2;
    Computer*c=compCreate(); if(!compSetHardware(c,"CrocodileV3"))return 3;
    memSetSize(c->mem,MEM_1M,MEM_512K);
    int slot=atoi(argv[3]); if(slot<0||slot>7)return 2;
    c->reg[510]=slot; c->reg[511]=(argc>7 && atoi(argv[7]))?1:0;
    vLayout lay={{448,320},{72,48},{64,32},{256,192},{0,0},64}; comp_set_layout(c,&lay);
    c->ts->type=TS_NEDOPC; chip_set_type(c->ts->chipA,SND_YM); chip_set_type(c->ts->chipB,SND_YM);
    difSetHW(c->dif,DIF_BDI);
    ide_set_type(c->ide,IDE_NEMO);
    if(argc>6 && strcmp(argv[6],"unused")){
       c->ide->master->type=IDE_ATA; c->ide->master->hasLBA=1;
       ideSetImage(c->ide,IDE_MASTER,argv[6]); if(!c->ide->master->file)return 5;
    }
    for (int d=0; d<4; d++) {
        char var[16]; snprintf(var,sizeof(var),"CROC_TRD%d",d);
        const char *file=getenv(var);
        if(file && loadTRD(c,file,d)!=ERR_OK) {fprintf(stderr,"Cannot load floppy %d: %s\n",d,file);return 6;}
    }
    load(argv[2],c->mem->romData,MEM_512K);
    if(getenv("CROC_DISASM")){
        unsigned char *r=c->mem->romData+slot*65536;
        for(int adr=0;adr<0x700;){char buf[128]; xMnem m=cpuDisasm(c->cpu,adr,buf,disasm_read,r); printf("%04x %s\n",adr,buf);adr+=m.len>0?m.len:1;}
        compDestroy(c);return 0;
    }
    compReset(c,RES_DEFAULT);
    comp_kbd_release(c);
    if(getenv("CROC_FDD_TRACE")){original_hw_out=c->hw->out;c->hw->out=trace_fdd_out;}
    if(getenv("CROC_INT_TRACE")){original_video_irq=c->vid->xirq;c->vid->xirq=trace_video_irq;}
    printf("start ROMslot=%d ROMpage=%d byte0=%02x dos=%d page=%02x clock=%.1f\n",slot,slot*4,memRd(c->mem,0),c->flgDOS,c->p7FFD,c->cpuFrq);
    long max=strtol(argv[4],NULL,10); long long ticks=0;
    int trace=getenv("ROM_TRACE")!=NULL;
    long interval=getenv("ROM_INTERVAL")?atol(getenv("ROM_INTERVAL")):1000000;
    unsigned long *visits=trace?calloc(65536,sizeof(long)):NULL;
    for(long n=0;n<max;n++){
        if(trace)visits[cpu_get_pc(c->cpu)]++;
        compExec(c);ticks+=c->cpu->t;
        if(trace && interval>0 && (n+1)%interval==0){char path[1024];snprintf(path,sizeof(path),"%s.%03ld.ppm",argv[5],(n+1)/interval);screen(c,path);printf("checkpoint %ld PC=%04x ticks=%lld page=%02x\n",n+1,cpu_get_pc(c->cpu),ticks,c->p7FFD);}
    }
    if(trace){char path[1024];snprintf(path,sizeof(path),"%s.visits",argv[5]);FILE*f=fopen(path,"w");for(int i=0;i<65536;i++)if(visits[i])fprintf(f,"%04x %lu\n",i,visits[i]);fclose(f);free(visits);}

    printf("end PC=%04x instructions=%ld ticks=%lld RAM=%d result=%02x p7FFD=%02x DOS=%d ROM=%d screen=%d\n",cpu_get_pc(c->cpu),max,ticks,c->mem->ramSize,memRd(c->mem,0x8000),c->p7FFD,c->flgDOS,c->flgROM,c->vid->vidPage);
    if(!strcmp(argv[1],"croc-keys") && argc>8) {
        // Each digit/letter is a matrix key; . runs 5 million instructions, + runs 50 million.
        const char *rows[]={" Smnb", "Elkjh", "poiuy", "09876", "12345", "qwert", "asdfg", "Czxcv"};
        int step=0;
        for(const char *k=argv[8];*k;k++) {
            int row=0, mask=0;
            for(int r=0;r<8;r++){const char *p=strchr(rows[r],*k);if(p){row=r;mask=1<<(p-rows[r]);break;}}
            if(*k=='!' || *k=='?'){
                if(*k=='!'){c->flgNMIRQ=1;compExec(c);ticks+=c->cpu->t;c->flgNMIRQ=0;}
                else c->cpu->intrq|=Z80_NMI;
                for(long n=0;n<100000;n++){compExec(c);ticks+=c->cpu->t;}
            }
            else if(*k=='@'){compReset(c,RES_DEFAULT);comp_kbd_release(c);for(long n=0;n<1000000;n++){compExec(c);ticks+=c->cpu->t;}}
            else if(*k=='.'||*k=='+'||*k==','||*k=='-'){long count=*k=='.'?5000000:*k=='+'?50000000:*k==','?500000:100000;for(long n=0;n<count;n++){compExec(c);ticks+=c->cpu->t;if(getenv("CROC_UMT") && (n&63)==0)sample_umt(c,argv[5]);}}
            else if(mask){
                c->keyb->map[row]&=~mask;
                long elapsed=0; while(elapsed<350000){compExec(c);elapsed+=c->cpu->t;ticks+=c->cpu->t;}
                comp_kbd_release(c);
                elapsed=0;while(elapsed<350000){compExec(c);elapsed+=c->cpu->t;ticks+=c->cpu->t;}
            }else continue;
            char path[1024];snprintf(path,sizeof(path),"%s.%02d.ppm",argv[5],++step);screen(c,path);
            printf("step=%d key=%c PC=%04x ticks=%lld page=%02x ATAcmd=%02x sec=%02x cyl=%04x head=%02x state=%02x\n",step,*k,cpu_get_pc(c->cpu),ticks,c->p7FFD,c->ide->master->reg.com,c->ide->master->reg.sec,c->ide->master->reg.cyl,c->ide->master->reg.head,c->ide->master->reg.state);
        }
        if(getenv("CROC_UMT"))printf("UMT completed grids=%d max green=%d max error cells=%d\n",umt_passes,umt_max,umt_errors);
        printf("post_keys PC=%04x mark=%02x\n",cpu_get_pc(c->cpu),memRd(c->mem,0x8000));
    }
    screen(c,argv[5]);
    if(getenv("CROC_OS_REPORT"))printf("OS report: boot_mark=%02x kernel_mark=%02x halted=%d PC=%04x\n",memRd(c->mem,0x8000),memRd(c->mem,0xbffe),c->cpu->flgHALT,cpu_get_pc(c->cpu));
    int status=0;
    if(!strcmp(argv[1],"croc-fail")) {
        status=!(memRd(c->mem,0x8000)==0xe1 && c->cpu->flgHALT);
        printf("invalid_boot=%s\n",status?"FAIL":"PASS");
    }
    if(!strcmp(argv[1],"croc-check")) {
        int pass=(memRd(c->mem,0x8000)==0xa5 && c->cpu->flgHALT && c->p7FFD==0 && c->frqMul==1.0);
        int errors=0;
        for(int i=0;i<64;i++) if(c->mem->ramData[i*16384+16383]!=(i^0xa5)) errors++;
        compReset(c,RES_DEFAULT);
        int reset_errors=0;
        for(int i=0;i<64;i++) if(c->mem->ramData[i*16384+16383]!=(i^0xa5)) reset_errors++;
        printf("boot=%s physical_banks_errors=%d after_reset_errors=%d reset_p7ffd=%02x reset_dos=%d\n",pass?"PASS":"FAIL",errors,reset_errors,c->p7FFD,c->flgDOS);
        status=(!pass||errors||reset_errors||c->p7FFD||!c->flgDOS);
    }
    if(getenv("CROC_SAVE_TRD")) {
        if(saveTRD(c,getenv("CROC_SAVE_TRD"),0)!=ERR_OK)status=7;
    }
    if(getenv("CROC_FDD_TRACE")) {
        for(int d=0;d<4;d++)for(int side=0;side<2;side++)printf("LW FDD %c side=%d selections=%u\n",'A'+d,side,fdd_select_count[d][side]);
        printf("LW FDD selection mismatches=%u\n",fdd_select_errors);
        c->hw->out=original_hw_out;
    }
    ideCloseFiles(c->ide); compDestroy(c);return status;
}
/* Optional experiment: expose the Xpeccy CMOS through the observed exact
 * ports. Not an assertion of physical hardware compatibility. */
static cbHwIwr saved_out;
static cbHwIrd saved_in;
static int rtc_enable;
static void trace_out(Computer *c,int port,int val){
    if(port==0xeff7||port==0xdff7||port==0xbff7) {
        fprintf(stderr,"RTC OUT %04x %02x PC=%04x layer=%d DOS=%d\n",port,val,cpu_get_pc(c->cpu),c->prt2,c->flgDOS);
        if(getenv("MFS_CMOS")){
            if(port==0xeff7){rtc_enable=val&0x80;return;}
            if(rtc_enable&&port==0xdff7){cmos_wr(&c->cmos,CMOS_ADR,val);return;}
            if(rtc_enable&&port==0xbff7){cmos_wr(&c->cmos,CMOS_DATA,val);return;}
        }
    }
    saved_out(c,port,val);
}
static int trace_in(Computer *c,int port){
    int val=(getenv("MFS_CMOS")&&rtc_enable&&port==0xbff7)?cmos_rd(&c->cmos,CMOS_DATA):saved_in(c,port);
    if(port==0xbff7)fprintf(stderr,"RTC IN %04x %02x adr=%02x PC=%04x layer=%d DOS=%d\n",port,val,c->cmos.adr,cpu_get_pc(c->cpu),c->prt2,c->flgDOS);
    return val;
}
static int scorp_run(int argc,char**argv) {
    // croc ROM512 slot instructions screen.ppm [disk.img] [compat=0/1]
    if(argc<6) return 2;
    Computer*c=compCreate(); if(!compSetHardware(c,"Scorpion"))return 3;
    memSetSize(c->mem,MEM_256K,MEM_256K);
    int slot=atoi(argv[3]); if(slot<0||slot>7)return 2;
    c->reg[510]=slot; c->reg[511]=(argc>7 && atoi(argv[7]))?1:0;
    vLayout lay={{448,320},{72,48},{64,32},{256,192},{0,0},64}; comp_set_layout(c,&lay);
    c->ts->type=TS_NEDOPC; chip_set_type(c->ts->chipA,SND_YM); chip_set_type(c->ts->chipB,SND_YM);
    difSetHW(c->dif,DIF_BDI);
    ide_set_type(c->ide,getenv("SCORP_NEMO")?IDE_NEMO:IDE_SMUC);
    if(argc>6 && strcmp(argv[6],"unused")){
       c->ide->master->type=IDE_ATA; c->ide->master->hasLBA=1;
       ideSetImage(c->ide,IDE_MASTER,argv[6]); if(!c->ide->master->file)return 5;
    }
    for (int d=0; d<4; d++) {
        char var[16]; snprintf(var,sizeof(var),"CROC_TRD%d",d);
        const char *file=getenv(var);
        if(file && loadTRD(c,file,d)!=ERR_OK) {fprintf(stderr,"Cannot load floppy %d: %s\n",d,file);return 6;}
    }
    load(argv[2],c->mem->romData,MEM_256K);
    if(getenv("SCORP_DISASM")){int bk=atoi(getenv("SCORP_DISASM"));int start=strtol(argv[4],NULL,16),end=strtol(argv[5],NULL,16);unsigned char *r=c->mem->romData+bk*16384;for(int adr=start;adr<end;){char buf[128];xMnem m=cpuDisasm(c->cpu,adr,buf,disasm_read,r);printf("%02d:%04x %s\n",bk,adr,buf);adr+=m.len>0?m.len:1;}return 0;}
    if(getenv("CROC_DISASM")){
        unsigned char *r=c->mem->romData+slot*65536;
        for(int adr=0;adr<0x700;){char buf[128]; xMnem m=cpuDisasm(c->cpu,adr,buf,disasm_read,r); printf("%04x %s\n",adr,buf);adr+=m.len>0?m.len:1;}
        compDestroy(c);return 0;
    }
    saved_out=c->hw->out;saved_in=c->hw->in;c->hw->out=trace_out;c->hw->in=trace_in;
    compReset(c,getenv("SCORP_RESET")?atoi(getenv("SCORP_RESET")):RES_128);
    comp_kbd_release(c);
    if(getenv("CROC_FDD_TRACE")){original_hw_out=c->hw->out;c->hw->out=trace_fdd_out;}
    if(getenv("CROC_INT_TRACE")){original_video_irq=c->vid->xirq;c->vid->xirq=trace_video_irq;}
    if(getenv("SCORP_SMUC_PROBE")) {
       int val=-1,ok=ideIn(c->ide,0x5fba,&val,1);printf("Host SMUC version port: handled=%d value=%02x\n",ok,val);
       ideOut(c->ide,0xfebe,0xe0,1);ideOut(c->ide,0xffbe,0xec,1);
       ideIn(c->ide,0xffbe,&val,1);printf("Host ATA IDENTIFY status=%02x\n",val);
       for(int n=0;n<256;n++){int lo=0,hi=0;ideIn(c->ide,0xf8be,&lo,1);ideIn(c->ide,0xd8be,&hi,1);if(n==1||n==3||n==6||n==49)printf("Host ATA IDENTIFY word%d=%04x\n",n,lo|(hi<<8));}
       ideIn(c->ide,0xffbe,&val,1);printf("Host ATA status after read=%02x\n",val);
       if(getenv("SCORP_SMUC_WRITE_TEST")){
           // Explicit synthetic marker on a separate disposable HDI; not MFS.
           ideOut(c->ide,0xfabe,1,1);ideOut(c->ide,0xfbbe,17,1);ideOut(c->ide,0xfcbe,0,1);ideOut(c->ide,0xfdbe,0,1);ideOut(c->ide,0xfebe,0xe0,1);ideOut(c->ide,0xffbe,0x30,1);
           for(int n=0;n<256;n++){ideOut(c->ide,0xd8be,n^0xa5,1);ideOut(c->ide,0xf8be,n,1);}
           ideOut(c->ide,0xfabe,1,1);ideOut(c->ide,0xfbbe,17,1);ideOut(c->ide,0xffbe,0x20,1);
           int mismatch=0;for(int n=0;n<256;n++){int lo=0,hi=0;ideIn(c->ide,0xf8be,&lo,1);ideIn(c->ide,0xd8be,&hi,1);mismatch+=(lo!=n)+(hi!=(n^0xa5));}
           printf("Host SMUC LBA17 write/read mismatched bytes=%d\n",mismatch);
       }
       ideCloseFiles(c->ide);compDestroy(c);return 0;
    }
    printf("start ROMslot=%d ROMpage=%d byte0=%02x dos=%d page=%02x clock=%.1f\n",slot,slot*4,memRd(c->mem,0),c->flgDOS,c->p7FFD,c->cpuFrq);
    long max=strtol(argv[4],NULL,10); long long ticks=0;
    int trace=getenv("ROM_TRACE")!=NULL;
    long interval=getenv("ROM_INTERVAL")?atol(getenv("ROM_INTERVAL")):1000000;
    unsigned long *visits=trace?calloc(65536,sizeof(long)):NULL;
    for(long n=0;n<max;n++){
        if(trace)visits[cpu_get_pc(c->cpu)]++;
        compExec(c);ticks+=c->cpu->t;
        if(trace && interval>0 && (n+1)%interval==0){char path[1024];snprintf(path,sizeof(path),"%s.%03ld.ppm",argv[5],(n+1)/interval);screen(c,path);printf("checkpoint %ld PC=%04x ticks=%lld page=%02x\n",n+1,cpu_get_pc(c->cpu),ticks,c->p7FFD);}
    }
    if(trace){char path[1024];snprintf(path,sizeof(path),"%s.visits",argv[5]);FILE*f=fopen(path,"w");for(int i=0;i<65536;i++)if(visits[i])fprintf(f,"%04x %lu\n",i,visits[i]);fclose(f);free(visits);}

    printf("end PC=%04x instructions=%ld ticks=%lld RAM=%d result=%02x p7FFD=%02x DOS=%d ROM=%d screen=%d\n",cpu_get_pc(c->cpu),max,ticks,c->mem->ramSize,memRd(c->mem,0x8000),c->p7FFD,c->flgDOS,c->flgROM,c->vid->vidPage);
    if(!strcmp(argv[1],"scorp-keys") && argc>8) {
        // Each digit/letter is a matrix key; . runs 5 million instructions, + runs 50 million.
        const char *rows[]={" Smnb", "Elkjh", "poiuy", "09876", "12345", "qwert", "asdfg", "Czxcv"};
        int step=0;
        const char *q=argv[8]; char keybuf[2]={0};
        for(;;) {int next=*q?*q++:(getenv("SCORP_INTERACTIVE")?getchar():EOF);if(next==EOF||next=='#')break; keybuf[0]=next;const char *k=keybuf;
            int row=0, mask=0;
            for(int r=0;r<8;r++){const char *p=strchr(rows[r],*k);if(p){row=r;mask=1<<(p-rows[r]);break;}}
            if(*k=='v' || *k=='^' || *k=='B'){row=3;mask=(*k=='B')?1:((*k=='v')?16:8);c->keyb->map[7]&=~1;}
            if(*k=='X'){
                const char *prog=getenv("MFS_TEST_CODE"); if(!prog)return 8;
                FILE *f=fopen(prog,"rb");if(!f)return 8;
                int a=0x9000,b;while((b=fgetc(f))!=EOF)memWr(c->mem,a++,b);fclose(f);
                for(int i=0;i<0x1000;i++)memWr(c->mem,0xa000+i,0xcc);
                for(int i=0;i<512;i++)memWr(c->mem,0xa200+i,(i*73+19+(i>>8)*41)&255);
                for(int i=0;i<16;i++)memWr(c->mem,0x8f00+i,0);
                printf("TEST begin PC=%04x ROM=%d DOS=%d P1=%02x P7=%02x layer=%d SP=%04x\n",cpu_get_pc(c->cpu),c->flgROM,c->flgDOS,c->p1FFD,c->p7FFD,c->prt2,c->cpu->regSP);
                c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x9000);
                int old=-1,phase=-1;unsigned long steps=0;
                for(;steps<10000000;steps++){
                    int pc=cpu_get_pc(c->cpu);
                    int ph=memRd(c->mem,0x8f00);
                    if(ph!=phase){printf("TEST phase=%02x PC=%04x step=%lu\n",ph,pc,steps);phase=ph;}
                    if(pc==0x3d13)printf("TEST call #3d13 BC=%04x DE=%04x HL=%04x A=%02x\n",c->cpu->regBC,c->cpu->regDE,c->cpu->regHL,c->cpu->regA);
                    int bank=(c->p1FFD&2)?2:((c->flgDOS?2:0)|(c->flgROM?1:0));bank|=(c->prt2&3)<<2;
                    if(bank!=old){printf("TEST bank=%d PC=%04x step=%lu\n",bank,pc,steps);old=bank;}
                    if(ph==0xa5)break;
                    compExec(c);ticks+=c->cpu->t;
                }
                printf("TEST end PC=%04x steps=%lu phase=%02x ROM=%d DOS=%d P1=%02x P7=%02x layer=%d\n",cpu_get_pc(c->cpu),steps,memRd(c->mem,0x8f00),c->flgROM,c->flgDOS,c->p1FFD,c->p7FFD,c->prt2);
                char fn[1024];snprintf(fn,sizeof(fn),"%s.ram",argv[5]);f=fopen(fn,"wb");for(int i=0x8000;i<0xc000;i++)fputc(memRd(c->mem,i),f);fclose(f);
            }else if(*k=='~'){
                memWr(c->mem,0x8000,0xc3);memWr(c->mem,0x8001,0);memWr(c->mem,0x8002,0x80);cpu_set_pc(c->cpu,0x8000);c->flgNMIRQ=1;compExec(c);c->flgNMIRQ=0;
                for(long n=0;n<1000000;n++){compExec(c);ticks+=c->cpu->t;}
            }else if(*k=='!' || *k=='?'){
                if(*k=='!'){c->flgNMIRQ=1;compExec(c);ticks+=c->cpu->t;c->flgNMIRQ=0;}
                else {c->flgDOS=1;c->flgROM=1;c->p7FFD|=16;c->hw->mapMem(c);c->cpu->intrq|=Z80_NMI;}
                for(long n=0;n<100000;n++){compExec(c);ticks+=c->cpu->t;}
            }
            else if(*k=='@'){compReset(c,RES_128);comp_kbd_release(c);for(long n=0;n<1000000;n++){compExec(c);ticks+=c->cpu->t;}}
            else if(*k=='.'||*k=='+'||*k==','||*k=='-'){long count=*k=='.'?5000000:*k=='+'?50000000:*k==','?500000:100000;for(long n=0;n<count;n++){compExec(c);ticks+=c->cpu->t;if(getenv("CROC_UMT") && (n&63)==0)sample_umt(c,argv[5]);}}
            else if(mask){
                c->keyb->map[row]&=~mask;
                long elapsed=0; while(elapsed<350000){compExec(c);elapsed+=c->cpu->t;ticks+=c->cpu->t;}
                comp_kbd_release(c);
                elapsed=0;while(elapsed<350000){compExec(c);elapsed+=c->cpu->t;ticks+=c->cpu->t;}
            }else continue;
            char path[1024];snprintf(path,sizeof(path),"%s.%02d.ppm",argv[5],++step);screen(c,path);
            printf("step=%d key=%c PC=%04x ticks=%lld page=%02x ATAcmd=%02x sec=%02x cyl=%04x head=%02x state=%02x\n",step,*k,cpu_get_pc(c->cpu),ticks,c->p7FFD,c->ide->master->reg.com,c->ide->master->reg.sec,c->ide->master->reg.cyl,c->ide->master->reg.head,c->ide->master->reg.state);fflush(stdout);
        }
        if(getenv("CROC_UMT"))printf("UMT completed grids=%d max green=%d max error cells=%d\n",umt_passes,umt_max,umt_errors);
        printf("post_keys PC=%04x mark=%02x\n",cpu_get_pc(c->cpu),memRd(c->mem,0x8000));
    }
    screen(c,argv[5]);
    if(getenv("CROC_OS_REPORT"))printf("OS report: boot_mark=%02x kernel_mark=%02x halted=%d PC=%04x\n",memRd(c->mem,0x8000),memRd(c->mem,0xbffe),c->cpu->flgHALT,cpu_get_pc(c->cpu));
    int status=0;
    if(!strcmp(argv[1],"croc-fail")) {
        status=!(memRd(c->mem,0x8000)==0xe1 && c->cpu->flgHALT);
        printf("invalid_boot=%s\n",status?"FAIL":"PASS");
    }
    if(!strcmp(argv[1],"croc-check")) {
        int pass=(memRd(c->mem,0x8000)==0xa5 && c->cpu->flgHALT && c->p7FFD==0 && c->frqMul==1.0);
        int errors=0;
        for(int i=0;i<64;i++) if(c->mem->ramData[i*16384+16383]!=(i^0xa5)) errors++;
        compReset(c,RES_128);
        int reset_errors=0;
        for(int i=0;i<64;i++) if(c->mem->ramData[i*16384+16383]!=(i^0xa5)) reset_errors++;
        printf("boot=%s physical_banks_errors=%d after_reset_errors=%d reset_p7ffd=%02x reset_dos=%d\n",pass?"PASS":"FAIL",errors,reset_errors,c->p7FFD,c->flgDOS);
        status=(!pass||errors||reset_errors||c->p7FFD||!c->flgDOS);
    }
    if(getenv("CROC_SAVE_TRD")) {
        if(saveTRD(c,getenv("CROC_SAVE_TRD"),0)!=ERR_OK)status=7;
    }
    if(getenv("CROC_FDD_TRACE")) {
        for(int d=0;d<4;d++)for(int side=0;side<2;side++)printf("LW FDD %c side=%d selections=%u\n",'A'+d,side,fdd_select_count[d][side]);
        printf("LW FDD selection mismatches=%u\n",fdd_select_errors);
        c->hw->out=original_hw_out;
    }
    ideCloseFiles(c->ide); compDestroy(c);return status;
}
static cbHwIwr lab4_out_base;
static unsigned lab4_reads,lab4_identifies,lab4_rejected;
static void lab4_out(Computer *c,int port,int val){
    if (!c->flgBDI && (port&255)==0xf0){
        if(val==0x20)lab4_reads++;
        else if(val==0xec)lab4_identifies++;
        else {lab4_rejected++;fprintf(stderr,"LAB4 blocked ATA command %02x\n",val);return;}
        fprintf(stderr,"LAB4 ATA command=%02x head=%02x cyl=%04x sec=%02x count=%02x PC=%04x DOS=%d\n",val,c->ide->master->reg.head,c->ide->master->reg.cyl,c->ide->master->reg.sec,c->ide->master->reg.count,cpu_get_pc(c->cpu),c->flgDOS);
    }
    lab4_out_base(c,port,val);
}
static int mfs_pent_run(int argc,char**argv){
    // mfs-pent ROM512 image.hdi probe.bin dump.ram
    if(argc!=6)return 2;
    Computer *c=compCreate(); if(!compSetHardware(c,"CrocodileV3"))return 3;
    memSetSize(c->mem,MEM_1M,MEM_512K);
    c->reg[510]=0;c->reg[511]=0;
    vLayout lay={{448,320},{72,48},{64,32},{256,192},{0,0},64};comp_set_layout(c,&lay);
    difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);
    c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
    ideSetImage(c->ide,IDE_MASTER,argv[3]);if(!c->ide->master->file)return 5;
    // Reopen the named host image read-only; no ATA command may modify it.
    fclose(c->ide->master->file);c->ide->master->file=fopen(argv[3],"rb");if(!c->ide->master->file)return 5;
    load(argv[2],c->mem->romData,MEM_512K);compReset(c,RES_DEFAULT);comp_kbd_release(c);
    // Standalone RAM test, not a boot or SYS integration test.
    FILE*f=fopen(argv[4],"rb");if(!f)return 6;int b,a=0x8000;
    while((b=fgetc(f))!=EOF){if(a>=0x9000)return 6;memWr(c->mem,a++,b);}fclose(f);
    for(int q=0x9000;q<0xbff0;q++)memWr(c->mem,q,0xcc);
    memWr(c->mem,0x9002,getenv("MFS_DRIVE")?atoi(getenv("MFS_DRIVE")):0);
    memWr(c->mem,0x9003,getenv("MFS_TRACK")?atoi(getenv("MFS_TRACK")):0);
    memWr(c->mem,0x9004,getenv("MFS_SECTOR")?atoi(getenv("MFS_SECTOR")):8);
    cpu_set_pc(c->cpu,0x8000);lab4_out_base=c->hw->out;c->hw->out=lab4_out;
    printf("start hardware=%s DOS=%d BDI=%d PC=%04x RAM=%d\n",c->hw->name,c->flgDOS,c->flgBDI,cpu_get_pc(c->cpu),c->mem->ramSize);
    long n=0;long long ticks=0;for(;n<10000000;n++){
        compExec(c);ticks+=c->cpu->t;if(c->cpu->flgHALT)break;
    }
    printf("end PC=%04x DOS=%d BDI=%d status=%02x stage=%02x halted=%d steps=%ld ticks=%lld reads=%u identify=%u rejected=%u\n",cpu_get_pc(c->cpu),c->flgDOS,c->flgBDI,memRd(c->mem,0x9000),memRd(c->mem,0x9001),c->cpu->flgHALT,n+1,ticks,lab4_reads,lab4_identifies,lab4_rejected);
    f=fopen(argv[5],"wb");if(!f)return 6;for(int q=0x8000;q<0xc000;q++)fputc(memRd(c->mem,q),f);fclose(f);
    c->hw->out=lab4_out_base;ideCloseFiles(c->ide);compDestroy(c);
    return lab4_rejected?7:0;
}

static unsigned l5_fdc_reads,l5_fdc_writes,l5_fdc_cmds;
static cbHwIrd l5_in_base;
static void l5_out(Computer *c,int port,int val){
    if(c->flgDOS && (port&255)==0x1f){
        fprintf(stderr,"FDC command=%02x PC=%04x\n",val,cpu_get_pc(c->cpu));
        l5_fdc_cmds++;
        if((val&0xe0)==0xa0 || (val&0xf0)==0xf0){l5_fdc_writes++;return;}
    }
    lab4_out(c,port,val);
}
static int l5_in(Computer *c,int port){
    if(c->flgDOS && (port&255)==0x7f)l5_fdc_reads++;
    return l5_in_base(c,port);
}
static int envint(const char *n,int def){const char *v=getenv(n);return v?strtol(v,NULL,0):def;}
static int l5_run(int argc,char **argv){
    // l5 ROM512 image.hdi probe.bin dump.ram [floppy.trd]
    if(argc!=6 && argc!=7)return 2;
    Computer *c=compCreate();if(!compSetHardware(c,"CrocodileV3"))return 3;
    memSetSize(c->mem,MEM_1M,MEM_512K);c->reg[510]=0;c->reg[511]=0;
    vLayout lay={{448,320},{72,48},{64,32},{256,192},{0,0},64};comp_set_layout(c,&lay);
    difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);
    c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;ideSetImage(c->ide,IDE_MASTER,argv[3]);
    if(!c->ide->master->file)return 5;
    fclose(c->ide->master->file);c->ide->master->file=fopen(argv[3],"rb");if(!c->ide->master->file)return 5;
    if(argc==7 && loadTRD(c,argv[6],2)!=ERR_OK)return 6;
    load(argv[2],c->mem->romData,MEM_512K);compReset(c,RES_DEFAULT);comp_kbd_release(c);
    // Deterministic API fixture, not BASIC boot or TR-DOS menu init.
    for(int bank=0;bank<64;bank++)for(int off=0;off<16384;off++)c->mem->ramData[bank*16384+off]=(bank*17+(off&255)*5+(off>>8)*3)&255;
    for(int q=0x5c00;q<0x6000;q++)memWr(c->mem,q,0);
    for(int q=0x6000;q<0x8000;q++)memWr(c->mem,q,0xcc);
    for(int q=0x9000;q<0xbff0;q++)memWr(c->mem,q,0xcc);
    memWr(c->mem,0x5cb6,0xf4);memWr(c->mem,0x5d0c,0xff);
    memWr(c->mem,0x5c3a,0xff);memWr(c->mem,0x5c3d,0x00);memWr(c->mem,0x5c3e,0x7f);
    memWr(c->mem,0x5cf6,envint("DRIVE",0));memWr(c->mem,0x5ccd,0x80);
    // TR-DOS RST #20 RAM return stub installed by stock #2F90.
    memWr(c->mem,0x5cc2,0xc9);
    memWr(c->mem,0x5d16,0x3c|envint("DRIVE",0));
    for(int q=0;q<4;q++){memWr(c->mem,0x5cc8+q,0x83);memWr(c->mem,0x5cfa+q,0x08);}

    int d=envint("TRACK",0),e=envint("SECTOR",8),b=envint("COUNT",1),cmd=envint("CMD",5),dst=envint("DEST",0x6000);
    FILE*f=fopen(argv[4],"rb");if(!f)return 6;int by,a=0x8000;
    while((by=fgetc(f))!=EOF){if(a>=0x8800)return 6;memWr(c->mem,a++,by);}fclose(f);
    unsigned char caller[]={0xf3,0x31,0xf0,0xbf,0xfd,0x21,0x3a,0x5c,0x01,0xfd,0x7f,0x3e,0x10,0xed,0x79,0x01,cmd,b,0x11,e,d,0x21,dst&255,dst>>8,0xcd,0x13,0x3d,
        0xed,0x43,0x02,0x91,0xed,0x53,0x04,0x91,0x22,0x06,0x91,0xed,0x73,0x08,0x91,0x3e,0xa5,0x32,0x01,0x91,0xf3,0x76};
    for(int i=0;i<sizeof(caller);i++)memWr(c->mem,0x8800+i,caller[i]);
    cpu_set_pc(c->cpu,0x8800);lab4_out_base=c->hw->out;c->hw->out=l5_out;l5_in_base=c->hw->in;c->hw->in=l5_in;
    int lastdos=-1,lastpage=-1;unsigned bridge=0,dispatch=0,exit=0,old=0,api=0;long n=0;long long ticks=0;
    for(;n<3000000;n++){
        int pc=cpu_get_pc(c->cpu);
        if(c->flgDOS!=lastdos || c->p7FFD!=lastpage){printf("MAP PC=%04x DOS=%d BDI=%d page=%02x SP=%04x\n",pc,c->flgDOS,c->flgBDI,c->p7FFD,c->cpu->regSP);lastdos=c->flgDOS;lastpage=c->p7FFD;}
        if(pc==0x3d13)api++;
        if(pc==0x3cad && c->flgDOS)dispatch++;
        if(pc==0x8700)bridge++;
        if(pc==0x34b2 && c->flgDOS)old++;
        if(pc==0x01d3 && c->flgDOS)exit++;
        if(getenv("FULLTRACE") && n<1000)printf("TRACE %ld PC=%04x SP=%04x BC=%04x DE=%04x HL=%04x DOS=%d\n",n,pc,c->cpu->regSP,c->cpu->regBC,c->cpu->regDE,c->cpu->regHL,c->flgDOS);
        compExec(c);ticks+=c->cpu->t;if(c->cpu->flgHALT)break;
    }
    printf("END PC=%04x SP=%04x page=%02x DOS=%d halted=%d steps=%ld ticks=%lld api=%u dispatch=%u bridge=%u old=%u exit=%u status=%02x mark=%02x BC=%04x DE=%04x HL=%04x reads=%u identify=%u rejected=%u fdc_cmds=%u fdc_reads=%u fdc_writes=%u\n",cpu_get_pc(c->cpu),c->cpu->regSP,c->p7FFD,c->flgDOS,c->cpu->flgHALT,n+1,ticks,api,dispatch,bridge,old,exit,memRd(c->mem,0x9100),memRd(c->mem,0x9101),memRd(c->mem,0x9102)|(memRd(c->mem,0x9103)<<8),memRd(c->mem,0x9104)|(memRd(c->mem,0x9105)<<8),memRd(c->mem,0x9106)|(memRd(c->mem,0x9107)<<8),lab4_reads,lab4_identifies,lab4_rejected,l5_fdc_cmds,l5_fdc_reads,l5_fdc_writes);
    f=fopen(argv[5],"wb");if(!f)return 6;for(int q=0x4000;q<0x10000;q++)fputc(memRd(c->mem,q),f);fclose(f);
    c->hw->out=lab4_out_base;c->hw->in=l5_in_base;ideCloseFiles(c->ide);compDestroy(c);
    return lab4_rejected||l5_fdc_writes?7:0;
}

int main(int argc,char**argv){if(argc>1 && !strcmp(argv[1],"l5"))return l5_run(argc,argv);if(argc>1 && !strcmp(argv[1],"mfs-pent"))return mfs_pent_run(argc,argv);if(argc>1 && !strcmp(argv[1],"scorp-keys"))return scorp_run(argc,argv);if(argc>1 && (!strcmp(argv[1],"croc")||!strcmp(argv[1],"croc-check")||!strcmp(argv[1],"croc-fail")||!strcmp(argv[1],"croc-keys"))) return croc_run(argc,argv);if(argc<4)return 2;Computer*c=compCreate(); if(!compSetHardware(c,"Pentagon1024SL"))return 3;memSetSize(c->mem,MEM_1M,MEM_64K);vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);if(!strcmp(argv[1],"rom") && strcmp(argv[3],"unused")){ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;ideSetImage(c->ide,IDE_MASTER,argv[3]);if(!c->ide->master->file)return 5;}compReset(c,RES_48);if(!strcmp(argv[1],"rom")){load(argv[2],c->mem->romData+16384,16384);}else {load(argv[2],c->mem->romData+16384,16384);FILE*f=fopen(argv[3],"rb");if(!f)return 4;int a=0x8000,b;while((b=fgetc(f))!=EOF)memWr(c->mem,a++,b);fclose(f);cpu_set_pc(c->cpu,0x8000);} long n=0;long long ticks=0;int max=!strcmp(argv[1],"rom")?100000:1500000;for(;n<max;n++){compExec(c);ticks+=c->cpu->t;if(!strcmp(argv[1],"rom")&&c->cpu->flgHALT)break;}printf("hardware=%s PC=%04x instructions=%ld ticks=%lld RAM=%d result=%02x bank=%02x halted=%d\n",c->hw->name,cpu_get_pc(c->cpu),n,ticks,c->mem->ramSize,memRd(c->mem,0x8000),c->p7FFD,c->cpu->flgHALT);if(!strcmp(argv[1],"rom")){int pass=memRd(c->mem,0x8000)==0xa5;compReset(c,RES_48);printf("after_reset RAM[8000]=%02x\n",memRd(c->mem,0x8000));ideCloseFiles(c->ide);return !pass;} screen(c,argc>4?argv[4]:"screen.ppm");compDestroy(c);return 0;}

