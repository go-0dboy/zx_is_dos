#include <stdio.h>
#include <stdlib.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
static unsigned char b[65536];
static int rd(int a,void*p){return b[a&65535];}
int main(int argc,char**argv){int start=strtol(argv[2],NULL,16),end=strtol(argv[3],NULL,16);FILE*f=fopen(argv[1],"rb");int org=argc>4?strtol(argv[4],NULL,16):start;fread(b+org,1,65536-org,f);fclose(f);Computer*c=compCreate();for(int adr=start;adr<end;){char buf[128];xMnem m=cpuDisasm(c->cpu,adr,buf,rd,b);printf("%04x ",adr);for(int i=0;i<m.len;i++)printf("%02x",b[adr+i]);printf(" %s\n",buf);adr+=m.len>0?m.len:1;}return 0;}
