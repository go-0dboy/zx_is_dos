#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#include <limits.h>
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
/* lab07 observation only. */
static cbHwIwr saved_sc_out;
static cbHwIrd saved_sc_in;
static unsigned long count_in[256],count_out[256];
static int relevant(int p) {int v=p&255;return v==0x10||v==0x11||v==0x30||v==0x50||v==0x70||v==0x90||v==0xb0||v==0xd0||v==0xf0;}
static int ref_writes;
static void ref_gate(const char *p){
 struct stat st; char real[PATH_MAX],cwd[PATH_MAX]; const char* opt=getenv("LAB16_REFERENCE");
 if(!opt||strcmp(opt,"YES")||lstat(p,&st)||!S_ISREG(st.st_mode)||st.st_nlink!=1||st.st_size!=256901632
   ||!realpath(p,real)||!getcwd(cwd,sizeof cwd)||strncmp(real,cwd,strlen(cwd))||real[strlen(cwd)]!='/'||strlen(real)<4||strcmp(real+strlen(real)-4,".hdi")){
  fprintf(stderr,"REFERENCE IMAGE GATE: regular independent Lab16 HDI clone required\n");exit(96);
 }
}
static void sc_io_out(Computer *c,int port,int val){
    if((port&255)==0xf0){
      ATADev*d=c->ide->master;
      if(val==0x30||val==0x31){
        unsigned lba=(d->reg.head&HDF_LBA)?d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24):
         ((unsigned)d->reg.cyl*16+(d->reg.head&15))*32+d->reg.sec-1;
        if(val!=0x30||d->reg.head&HDF_DRV||d->reg.count!=1||ref_writes++>=30||
           !(lba==2||lba==32||lba==33||lba==35844||lba==35845||lba==35846||lba==37127)){
          fprintf(stderr,"BLOCKED ORIGINAL WRITE LBA=%u\n",lba);exit(95);
        }
        printf("REF WRITE LBA=%u\n",lba);fflush(stdout);
      }else if(val!=0x20&&val!=0x21&&val!=0xec){fprintf(stderr,"BLOCKED ATA command %02x\n",val);exit(95);}
    }
    int pc=cpu_get_pc(c->cpu);xAdr a=mem_get_xadr(c->mem,pc);
    if(relevant(port))count_out[port&255]++;
    if((port&255)==0xf0 || port==0x1ffd || port==0x7ffd)
      fprintf(stderr,"IO OUT %04x=%02x PC=%04x MEM=%d BANK=%d SP=%04x P1=%02x P7=%02x DOS=%d BDI=%d\n",port,val,pc,a.type,a.abs/16384,cpu_get_sp(c->cpu),c->p1FFD,c->p7FFD,c->flgDOS,c->flgBDI);
    saved_sc_out(c,port,val);
}
static int sc_io_in(Computer *c,int port){if(relevant(port))count_in[port&255]++;return saved_sc_in(c,port);}
static void sc_io_summary(void){for(int i=0;i<256;i++)if(count_in[i]||count_out[i])fprintf(stderr,"IO count low=%02x IN=%lu OUT=%lu\n",i,count_in[i],count_out[i]);}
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
       ref_gate(argv[6]);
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
       ref_gate(argv[6]);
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
    compReset(c,getenv("SCORP_RESET")?atoi(getenv("SCORP_RESET")):RES_128);
    HardWare sc_saved=*c->hw;
    if(1){saved_sc_out=sc_saved.out;saved_sc_in=sc_saved.in;sc_saved.out=sc_io_out;sc_saved.in=sc_io_in;c->hw=&sc_saved;atexit(sc_io_summary);}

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
            if(*k=='~'){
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
/* Lab16 supports only the traced original-ROM Nemo UI on a disposable image. */
int main(int argc,char**argv){
    if(argc!=9 || strcmp(argv[1],"scorp-keys") || !getenv("SCORP_NEMO") || !strcmp(argv[6],"unused")) return 2;
    const char *deny[]={"SCORP_SMUC_PROBE","SCORP_SMUC_WRITE_TEST","SCORP_DISASM","CROC_DISASM","CROC_FDD_TRACE","CROC_INT_TRACE","CROC_UMT","CROC_TRD0","CROC_TRD1","CROC_TRD2","CROC_TRD3"};
    for(unsigned i=0;i<sizeof(deny)/sizeof(deny[0]);i++) if(getenv(deny[i])) return 2;
    return scorp_run(argc,argv);
}
