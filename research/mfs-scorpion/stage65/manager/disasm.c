#include <stdio.h>
#include <stdlib.h>
#include "spectrum.h"
static int rd(int a,void*p){return ((unsigned char*)p)[a&0x3fff];}
int main(int argc,char**argv){if(argc!=5)return 2;FILE*f=fopen(argv[1],"rb");unsigned char buf[16384];if(!f||fseek(f,16384*atoi(argv[2]),SEEK_SET)||fread(buf,1,16384,f)!=16384)return 3;fclose(f);Computer*c=compCreate();for(int a=strtol(argv[3],0,16),e=strtol(argv[4],0,16);a<e;){char b[128];xMnem m=cpuDisasm(c->cpu,a,b,rd,buf);printf("%04x %s\n",a,b);a+=m.len>0?m.len:1;}return 0;}
