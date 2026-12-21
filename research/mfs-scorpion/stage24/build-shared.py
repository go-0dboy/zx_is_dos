"""One common screen-RAM module, use unchanged verified code from Labs 21/23."""
import ast,hashlib,inspect,json,re,runpy
from pathlib import Path
r=Path(__file__).resolve().parent
srcs={n:(r.parent/p).read_text() for n,p in {'scanner':'stage21/scanner.asm','browser':'stage21/browser.asm','creator':'stage23/overlay.asm'}.items()}
def pos(s,label):return s.index('\n'+label+':')+1
def normalize(s):return [l.split(';')[0].strip().lower() for l in s.splitlines() if l.split(';')[0].strip()]
def between(s,a,b):return s[pos(s,a):pos(s,b)]
# Strict compare all generic validation routines and state definitions.
common_bounds=between(srcs['creator'],'load_span','ata_read')
for n in ('scanner','browser'):assert normalize(between(srcs[n],'load_span','ata_read'))==normalize(common_bounds)
common=srcs['creator'][pos(srcs['creator'],'load_span'):]
# Shared code includes formerly tested writer, not invoked by read-only overlays.
scanner=srcs['scanner'][:pos(srcs['scanner'],'load_span')]+between(srcs['scanner'],'check_mount_crc','root_buf')
# Scan buffers are disposable and may occupy the upper bitmap before the browser renders it.
scanner=re.sub(r'\broot_buf\b','$4000',scanner)
scanner=re.sub(r'\bsector_buf\b','$4400',scanner)
parts={'scanner':(0x4800,scanner),'browser':(0x4c20,srcs['browser'][:pos(srcs['browser'],'load_span')]),'creator':(0x4000,srcs['creator'][:pos(srcs['creator'],'load_span')])}
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns);asm=ns['assemble']
p=r.parent/'stage12/patch-rom.py';q={}
exec(compile(ast.Module(body=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='pack'],type_ignores=[]),str(p),'exec'),q)
def pack(buf):
    b=b''.join(q['pack'](buf))+b'\0'
    out=bytearray();i=0
    while i<len(b):
        t=b[i];i+=1
        if not t:break
        if t<128:out.extend(b[i:i+t]);i+=t
        else:
            d=((t&7)<<8)|b[i];i+=1
            assert 0<d<=len(out)
            for _ in range(((t>>3)&15)+3):out.append(out[-d])
    assert bytes(out)==buf and i==len(b);return b
def sha(b):return hashlib.sha256(b).hexdigest()
shared_addr=0x5400
shared,syms=asm('org $5400\n'+common,origin=shared_addr)
assert shared_addr+len(shared)<=0x5600,(len(shared),hex(shared_addr+len(shared)))
old={'scanner':1538,'browser':1278,'creator':1416}
meta={'common':{'start':shared_addr,'size':len(shared),'packed':len(pack(shared)),'sha256':sha(shared),'symbols':syms}}
(r/'common.asm').write_text('org $5400\n'+common)
(r/'common.bin').write_bytes(shared);(r/'common.lz').write_bytes(pack(shared))
for n,(origin,s) in parts.items():
    full=s+'\nlocal_end:\n pad $5400\n'+common
    linked,labs=asm(full,origin)
    code=linked[:labs['local_end']-origin]
    assert linked[shared_addr-origin:]==shared
    assert all(labs[k]==v for k,v in syms.items())
    if n=='creator':assert labs['local_end']<=0x4700
    if n=='scanner':assert labs['api_scan']==0x4808
    if n in ('scanner','browser'):assert 'ata_write' not in '\n'.join(normalize(s))
    compressed=pack(code)
    (r/(n+'.asm')).write_text(full)
    (r/(n+'.bin')).write_bytes(code);(r/(n+'.lz')).write_bytes(compressed)
    meta[n]={'start':origin,'size':len(code),'end':origin+len(code),'packed':len(compressed),'sha256':sha(code),'symbols':{k:v for k,v in labs.items() if k not in syms}}
meta['old_packed_modules']=old
meta['old_total_without_loader']=sum(old.values())
meta['new_total_without_loader']=sum(meta[n]['packed'] for n in ['common',*parts])
meta['saved_without_loader']=meta['old_total_without_loader']-meta['new_total_without_loader']
(r/'placement.json').write_text(json.dumps(meta,indent=2)+'\n')
print({k:{a:v[a] for a in ('start','size','packed')} for k,v in meta.items() if isinstance(v,dict) and 'size' in v})
print('old',meta['old_total_without_loader'],'new',meta['new_total_without_loader'],'saved',meta['saved_without_loader'])
