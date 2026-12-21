from pathlib import Path
import inspect,runpy,subprocess
r=Path(__file__).resolve().parent
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
common=(r.parent/'stage24/common.asm').read_text().replace('org $5400','pad $5400',1)
code,syms=ns['assemble']((r/'init.asm').read_text()+'\nlocal_end:\n'+common,0x4000)
assert code[0x1400:]==(r.parent/'stage24/common.bin').read_bytes()
(r/'init.bin').write_bytes(code[:syms['local_end']-0x4000])
s=(r.parent/'stage24/creator-run.c').read_text().replace('st.st_size!=256901632LL','st.st_size<512*1024 || st.st_size%512').replace('LAB24_WRITE','LAB38_WRITE')
(r/'init-run.c').write_text(s)
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage16'),'-c',str(r/'init-run.c'),'-o',str(r/'init-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/'init-run'),str(r/'init-run.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
print('init bytes',len((r/'init.bin').read_bytes()))
