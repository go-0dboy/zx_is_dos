from pathlib import Path
import sys,inspect
sys.path.insert(0,str(Path(__file__).parent))
# Imported only the previous project's two-pass assembler, not its build entrypoint.
from build import assemble
import re
root=Path(__file__).parent
def asm(path,origin):
 s=inspect.getsource(assemble).replace('origin=0x8000',f'origin={origin}')
 s=s.replace("elif op=='pad':b(*([0]*(n(x)-origin-len(out))))", "elif op=='pad':\n    assert n(x)>=origin+len(out),(line,hex(origin+len(out)));b(*([0]*(n(x)-origin-len(out))))")
 s=s.replace("elif op=='djnz':", "elif op=='jr':\n    disp=n(y)-(origin+len(out)+2); assert not phase or -128<=disp<=127,(line,disp); b(0x18 if len(a)==1 else 0x20+8*CC[x],disp)\n   elif op=='djnz':")
 s=s.replace("elif op=='in':assert x=='a' and y=='(c)';b(0xed,0x78)","elif op=='in':assert x=='a';b(0xed,0x78) if y=='(c)' else b(0xdb,n(y[1:-1]))")
 s=s.replace("elif op=='out':assert x=='(c)' and y=='a';b(0xed,0x79)","elif op=='out':assert y=='a';b(0xed,0x79) if x=='(c)' else b(0xd3,n(x[1:-1]))")
 ns=dict(assemble.__globals__);exec(s,ns)
 return ns['assemble'](path.read_text())
b=bytearray((root/'Pentagon_GLUK663_KAY2002-test.rom').read_bytes());r=memoryview(b)[16384:32768];assert bytes(r[0xe00:0xe0e])==bytes.fromhex('210e0e01b60111005eedb0c3005e')
a,syms=asm(root/'boot_read_patch.asm',0x5f06);assert len(a)==0x50;r[0xf14:0xf64]=a
w,_=asm(root/'wait_patch.asm',0x5fb6);assert len(w)<=60;assert all(i==0xff for i in r[0xfc4:0xfc4+len(w)]);r[0xfc4:0xfc4+len(w)]=w
# Replace even single-half transfer with exactly 128 words read + 128 discarded.
# Runtime half() sets B=0, so no dependence on stale count or status during data.
h=syms['half'];single=bytes([0xcd,h&255,h>>8,0x06,0x80,0xdb,0x10,0x10,0xfc,0xc3,0xb6,0x5f]);r[0xe74:0xe89]=single.ljust(0x15,b'\0')
length=0x1b6+len(w);r[0xe04:0xe06]=length.to_bytes(2,'little');assert length<=512
out=root/'Pentagon_GLUK663_KAY2002-bootfix.rom';out.write_bytes(b);print('read patch bytes',len(a),'wait bytes',len(w),'copy length',length,'half',hex(h))
