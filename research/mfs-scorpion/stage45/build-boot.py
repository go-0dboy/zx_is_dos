from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage44/boot.c').read_text()
old=' // Quit via the real browser Q to native firmware cold entry.'
assert s.count(old)==1
s=s.replace(old,''' // Verify both loaded copy modules remained intact through all UI operations.
 const Chunk*overlay=&chunks[sizeof chunks/sizeof *chunks-1];
 assert(overlay->address==0xb000&&!overlay->packed);
 for(unsigned i=0;i<overlay->size;i++)assert(memRd(c->mem,overlay->address+i)==trd[4096+overlay->offset+i]);
 puts("OVERLAY bytes intact before exit");
'''+old)
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
