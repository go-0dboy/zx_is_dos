"""One original-ROM read-only D access to track 124 sector 0."""
from pathlib import Path
import hashlib,subprocess,os,re
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
s=(r.parent/'stage22/coverage-run.c').read_text()
s=s.replace('static int hook,','static int probe_scope; static unsigned long probe_reads,probe_writes;\nstatic int hook,',1)
s=s.replace('if(pg->type==MEM_ROM){','if(probe_scope&&pg->type==MEM_RAM&&((unsigned char*)pg->data-c->mem->ramData)/16384==8)probe_reads++;\n if(pg->type==MEM_ROM){',1)
s=s.replace('static void watch_write(Computer*c,int addr,int val) {','''static void watch_write(Computer*c,int addr,int val) {
 if(probe_scope){MemPage*pg=mem_get_page(c->mem,addr);if(pg->type==MEM_RAM&&((unsigned char*)pg->data-c->mem->ramData)/16384==8)probe_writes++;}
''',1)
start=s.index('static void disk_suite(Computer*c){')
end=s.index('\n}',start)+2
s=s[:start]+'''static void disk_suite(Computer*c){
 unsigned char before[16384];
 // Host prepares the emulator-only RAM; no write BIOS call.
 for(int j=0;j<16384;j++)c->mem->ramData[8*16384+j]=(unsigned char)(j*73+(j>>8)*41+0xa5);
 memcpy(before,c->mem->ramData+8*16384,16384);
 bios_api(c,3,0,0,0,1);
 assert(!memcmp(before,c->mem->ramData+8*16384,16384));
 probe_scope=1;bios_api(c,3,124,0,1,5);probe_scope=0;
 int diff=0;for(int j=0;j<256;j++)diff+=memRd(c->mem,0xa000+j)!=before[j];
 int disk_diff=0;for(int j=0;j<16384;j++)disk_diff+=c->mem->ramData[8*16384+j]!=before[j];
 printf("RAMDISK bank8 track124 sector0 payload_diff=%d bank8_diff=%d physical_reads=%lu physical_writes=%lu\\n",diff,disk_diff,probe_reads,probe_writes);
 fflush(stdout);assert(!diff&&!disk_diff&&probe_reads>0&&!probe_writes);
}'''+s[end:]
(r/'probe-ramdisk.c').write_text(s)
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage22'),'-c',str(r/'probe-ramdisk.c'),'-o',str(r/'probe-ramdisk.o')],check=True)
subprocess.run(['gcc','-o',str(r/'probe-ramdisk'),str(r/'probe-ramdisk.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
base=r.parent/'stage11/target.rom'
orig=r.parent.parent/'project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
flop=r.parent/'stage10/bin/HDDMGR.trd'
h={p:sha(p) for p in (base,orig,flop)}
assert h[base]=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert h[orig]=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
env=dict(PATH=os.environ['PATH'],LC_ALL='C',BASE_ROM=str(orig),EXPECTED_KERNEL=str(r.parent/'stage8/images/saved-kernel.bin'),MGR_PAYLOAD=str(r/'common.bin'),SCANNER_PAYLOAD=str(r/'scanner.bin'),GUARD='1',RAMDISK_TEST='1',FLOPPY=str(flop))
d=r/'tests/ramdisk-read';d.mkdir(exist_ok=False)
p=subprocess.run([str(r/'probe-ramdisk'),str(base),'15','0','none','de'],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=40)
s=p.stdout.decode(errors='replace');(d/'run.log').write_text(s)
print('\n'.join(l for l in s.splitlines() if l.startswith(('BIOS','RAMDISK','FDC_COMMANDS','STAGE '))),flush=True)
assert p.returncode==0,(p.returncode,s[-2000:])
assert re.search(r'RAMDISK bank8 track124 sector0 payload_diff=0 bank8_diff=0 physical_reads=[1-9]\d* physical_writes=0',s)
assert 'ATA_WRITES=0' in s and re.search(r'FDC_COMMANDS=\d+ READ=\d+ WRITE=0',s)
assert h=={p:sha(p) for p in h}
