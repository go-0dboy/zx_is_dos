#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ref=$(realpath "${1:?path to Lab53}")
mkdir -p private
python3 - "$ref" <<'PY'
from pathlib import Path
import sys
src=(Path(sys.argv[1])/'reference.c').read_text()
old='(lba!=0&&lba!=2&&lba!=32&&lba!=33&&lba!=58)'
assert src.count(old)==1
# Only the four synthetic TRD-child sectors are added to the old whitelist.
src=src.replace(old,'(lba!=0&&lba!=2&&lba!=32&&lba!=33&&lba!=58&&lba!=1024&&lba!=1025&&lba!=4096&&lba!=4097)')
needle='static void trace_out(Computer *c,int port,int val){'
assert src.count(needle)==1
src=src.replace(needle,needle+r'''
 if(getenv("SC25_MENU")&&(port&255)==0xf0&&(val==0x20||val==0x21)){
  ATADev*d=c->ide->master;
  unsigned lba=(d->reg.head&HDF_LBA)?d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24):((unsigned)d->reg.cyl*16+(d->reg.head&15))*32+d->reg.sec-1;
  fprintf(stderr,"SC25 ATA READ lba=%u count=%d phase=%d\n",lba,d->reg.count,phase);
 }
''')
# Keep phase-26 observations, omit intermediate coverage dumps to limit I/O.
src=src.replace('FILE*f=fopen(p,"wb");if(!f)exit(85);\n fwrite(visited','FILE*f=step==27?fopen(p,"wb"):NULL;if(step==27&&!f)exit(85);\n if(f){fwrite(visited')
src=src.replace('fwrite(text_read,1,sizeof text_read,f);fclose(f);','fwrite(text_read,1,sizeof text_read,f);fclose(f);}')
assert 'FILE*f=step==27?fopen' in src
src=src.replace('count=%d phase=%d\\n",lba,d->reg.count,phase);','count=%d phase=%d PC=%04x\\n",lba,d->reg.count,phase,cpu_get_pc(c->cpu));')
assert src.count('phase=%d PC=%04x')==2
Path('private/reference-recalc.c').write_text(src)
PY
x=manager/Xpeccy-0.6.20260820/src/libxpeccy
obj=(); for f in manager/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." private/reference-recalc.c "${obj[@]}" -lm -ldl -lz -o private/reference-recalc
