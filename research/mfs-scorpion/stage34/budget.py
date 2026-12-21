"""Measure reachable Lab33 binary payloads; do not generate or patch firmware."""
from pathlib import Path
import ast,hashlib,json,re,subprocess,tempfile
r=Path(__file__).resolve().parent
root=r.parent
def sha(x):return hashlib.sha256(x).hexdigest()
raw=(root/'stage11/target.rom').read_bytes()
assert sha(raw)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
rom=raw[32768:49152]
assert rom[0x985:0x989]==bytes.fromhex('f3c5d5e5') or rom[0x985:0x987]==bytes.fromhex('f3c5')
assert rom[0x2333:0x2336]==bytes.fromhex('c38509')
assert rom[0x17ea:0x17f1]==bytes.fromhex('21ac17fea4280f')
q={};p=root/'stage12/patch-rom.py'
exec(compile(ast.Module(body=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='pack'],type_ignores=[]),str(p),'exec'),q)
def pack(x):
 compressed=b''.join(q['pack'](x))+b'\0'
 i=0;o=bytearray()
 while True:
  token=compressed[i];i+=1
  if not token:break
  if token<128:o.extend(compressed[i:i+token]);i+=token
  else:
   d=((token&7)<<8)|compressed[i];i+=1
   assert 0<d<=len(o)
   for _ in range(((token>>3)&15)+3):o.append(o[-d])
 assert bytes(o)==x and i==len(compressed)
 return len(compressed)
def z(p):return (root/p).read_bytes()
def extract(stage,script,link=False):
    with tempfile.TemporaryDirectory(prefix='.lab34-',dir=root) as d:
        path=Path(d)/script;path.write_bytes(z(f'{stage}/{script}'))
        if link:
            (Path(d)/'native').symlink_to(root/'stage31/stock',target_is_directory=True)
            (Path(d)/'private').mkdir()
        subprocess.run(['python3',str(path)],check=True)
        return {p.name:p.read_bytes() for p in (Path(d)/'private').glob('*.bin')}
frame=extract('stage28','extract-frame.py')
menu=extract('stage29','extract-menu.py',True)['menu.bin']
patched=bytearray(menu);assert patched[7:10]==bytes.fromhex('cd3dca');patched[8:10]=bytes.fromhex('50d4')
parent=z('stage33/parent.bin')
n=int(re.search(r'#define P_PARENT_END 0x([0-9a-f]+)',(root/'stage33/parent.h').read_text())[1],16)
branches={
 'scanner':z('stage24/scanner.bin'),'scanner_common':z('stage24/common.bin'),
 'browser_no_padding':parent[:n-0x8c20],'browser_relocated_common':parent[0x9400-0x8c20:],
 'glyph_code':z('stage27/private/glyph-relocated.bin'),'frame':frame['frame-relocated.bin'],
 'bridge':frame['rst10-adapter.bin'],'menu_patched':bytes(patched),'transition':z('stage31/transition.bin'),
 'nav':z('stage33/nav.bin'),'modal_call_shim':z('stage33/modal.bin'),
 'frame_template':z('stage31/stock/frame.bin')[68:84]+z('stage31/stock/frame.bin')[100:164],
 'font':z('stage27/private/font.bin'),
}
prof=z('stage25/private/ProfRomZS256_v4n.rom');assert sha(prof)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
assert len(branches['font'])==2048 and len(branches['frame_template'])==80
blocks={k:{'raw':len(v),'packed':pack(v)} for k,v in branches.items()}
combined=pack(b''.join(branches.values()))
alt=pack(b''.join(v for k,v in branches.items() if k!='font'))+(0x983-0x573)+(0x0b73-0x0b2f)
# Lab24 storage spans include its previous loader. Other 13 bytes are old hook/caption.
m=json.loads((root/'stage24/rom-placement.json').read_text())
cap=sum(b-a for a,b in m['regions'][:2]);assert cap==2624
old_experimental_window=0x1700-0x600
out={'ROM2_lab24_bytes_not_certified_safe':cap,'old_lab21_entire_experimental_window_not_certified_safe':old_experimental_window,
 'blocks':blocks,'total_raw':sum(len(v) for v in branches.values()),'individual_packed':sum(v['packed'] for v in blocks.values()),
 'combined_packed_without_scatter_loader':combined,'combined_using_original_packed_font_and_unverified_Z80_font_decoder':alt,
 'excluded_from_measurement':['real loader and scatter table','save/restore ownership logic','mutable initializers','future operations'],
 'original_ROM2_anchors':{'PLAY_dispatch':'2333 JP 0985','first_two_bytes':'F3 C5'},
 'RAMdisk_D_160_tracks_banks':json.loads((root/'stage26/ramdisk-audit.json').read_text())['banks_for_tracks_0_159']}
(r/'budget.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
