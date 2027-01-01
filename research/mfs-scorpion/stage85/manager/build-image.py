from pathlib import Path
import struct,json,hashlib,subprocess,sys
from packer import pack
import zxpack
from ram_layout import ADDR
if not __debug__:raise SystemExit("Assertions required")
r=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def w(n):return struct.pack('<H',n)
data=(r/'segments.json').read_bytes()
assert sha(data)=='3a2c30723ecfa6ebe811f2c4d2a0131b05735bc93492c9c2016a090ac78974fa'
assets={k:bytes.fromhex(v) for k,v in json.loads(data).items()}
(r/'base-common.bin').unlink(missing_ok=True)
(r/'base-common.bin').write_bytes(assets['9400'])
subprocess.run([sys.executable,str(r/'build-manager.py')],check=True)
assets['9400']=(r/'base-common.bin').read_bytes()
creator=(r/'creator.bin').read_bytes()
ui=bytearray(assets['a800'])
def patch(addr,old,new):
 i=addr-0xa800
 assert ui[i:i+len(old)]==old and len(old)==len(new),(hex(addr),ui[i:i+len(old)].hex())
 ui[i:i+len(old)]=new
labels=json.loads((r/'helper-symbols.json').read_text())
def jump(label):return b'\xc3'+w(labels[label])
# The legacy blank-disk probe used #9600-#97FF, now occupied by common ATA.
# #8A00 is the independent second sector buffer, not live on this blank-MBR path.
browser=bytearray(assets['8c20'])
for addr,old,new in [(0x91e1,'010096','01008a'),(0x91e8,'210096','21008a')]:
 i=addr-0x8c20;assert browser[i:i+3]==bytes.fromhex(old)
 browser[i:i+3]=bytes.fromhex(new)
# Windowed browser replaces only the old diagnostic draw loop.
from assembler import assemble
window,win=assemble((r/'window-browser.asm').read_text(),0x9a20,{'build_map':0xd620})
map_data,map_syms=assemble((r/'window-map.asm').read_text(),0xd620,{k:v for k,v in win.items() if k!='build_map'})
assert len(map_data)<=0x1e0
# First assemble bridge with fixed modal entry, then modal using bridge labels.
glue,glue_syms=assemble((r/'partition-context.asm').read_text(),0x8d11,{**map_syms,'show_context':0xce40})
context,ctx_syms=assemble((r/'context-window.asm').read_text(),0xce40,{k:v for k,v in glue_syms.items() if k!='show_context'})
assert len(glue)<=0x8dea-0x8d11
assert len(context)<=0xd000-0xce40
assets['ce40']=context
creator_symbols=json.loads((r/'symbols.json').read_text())
dialog,dialog_syms=assemble((r/'create-dialog.asm').read_text(),0xea10,{**{k:glue_syms[k] for k in ('context_choice','context_range','draw_entry','pos','puts','decimal','build_map')}, 'geometry_validate':creator_symbols['geometry_validate'], 'geometry_align':creator_symbols['geometry_align']})
assert len(dialog)<=0xf000-0xea10
assets['ea10']=dialog
copyui,copyui_syms=assemble((r/'copy-window.asm').read_text(),0xf400,{k:dialog_syms[k] for k in ('box','red_pos','puts','pos','edit_key','build_map','draw_entry','decimal','confirm_title','yn_text','error_title','error_exit','hex_digit')})
assert len(copyui)<=0xfc00-0xf400
assets['f400']=copyui
(r/'copy-ui-symbols.json').write_text(json.dumps({k:copyui_syms[k] for k in ('copy_poll','copy_confirm','copy_result_wait','copy_state')}))
print('copy UI bytes',len(copyui))
(r/'dialog-symbols.json').write_text(json.dumps({k:v for k,v in dialog_syms.items() if k in ('name_input','size_input','confirm_input','error_input','edit_poll','dialog_state','max_size','input_value','min_size')}))
print('dialog bytes',len(dialog))
# Capture IDENTIFY geometry once during the existing browser entry.
i=0x8c3d-0x8c20
assert browser[i:i+3]==bytes.fromhex('cde794')
browser[i:i+3]=b'\xcd'+w(creator_symbols['ata_identify_geometry'])
(r/'context-symbols.json').write_text(json.dumps({'context_poll':ctx_syms['context_poll']}))
print('context bridge',len(glue),'context window',len(context), 'context poll',hex(ctx_syms['context_poll']))
assets['d620']=map_data
entry=bytearray(assets['d600'])
assert entry[16:19]==bytes.fromhex('c3208c')
entry[16:19]=b'\xc3'+w(win['cold'])
assets['d600']=bytes(entry)
assert len(window)<=0x5e0
assets['9a20']=window
assert browser[0x8d0e-0x8c20:0x8d11-0x8c20]==bytes.fromhex('cd298f')
assert browser[0x8e01-0x8c20:0x8e04-0x8c20]==bytes.fromhex("3ae88f")
browser[0x8d0e-0x8c20:0x8dea-0x8c20]=(b'\xc3'+w(win['entry'])).ljust(0x8dea-0x8d0e,b'\0')
browser[0x8d11-0x8c20:0x8d11-0x8c20+len(glue)]=glue
browser[0x8e01-0x8c20:0x8e04-0x8c20]=b'\xc3'+w(win['keys'])
browser[0x8ff0-0x8c20:0x9059-0x8c20]=bytes(0x9059-0x8ff0)
browser[0x9370-0x8c20:0x9389-0x8c20]=bytes(0x9389-0x9370)
browser[0x920c-0x8c20:0x9246-0x8c20]=bytes(0x9246-0x920c)
assets['8c20']=bytes(browser)
# Legacy empty-MBR path: strict 512-byte sector profile, then post-readback E7.
init=bytearray(assets['9800'])
syms=json.loads((r/'symbols.json').read_text())
for addr,old,new in [(0x9842,bytes.fromhex('cde794'),b'\xcd'+w(syms['init_identify'])),(0x9934,bytes.fromhex('3ea51812'),b'\xc3'+w(syms['init_barrier'])+b'\0')]:
 i=addr-0x9800;assert init[i:i+len(old)]==old
 init[i:i+len(old)]=new
assets['9800']=bytes(init)

patch(0xa800,bytes.fromhex('c3cda8'),jump('return_gap'))
patch(0xa8ee,bytes.fromhex('cd298f'),b'\xc3'+w(0xea19))
# The verified FDD capability signature now lives in retired FATALL handler.
patch(0xab79,bytes.fromhex('cd298f'),b'\xc3'+w(0xf403))
patch(0xac65,bytes.fromhex('cd298f'),b'\xc3'+w(0xf409))
patch(0xabbf,bytes.fromhex('cd298f'),b'\xcd'+w(0xf40c))
patch(0xac3d,bytes.fromhex('cd298f'),b'\xcd'+w(0xf40c))
patch(0xab62,bytes.fromhex('212b21'),bytes.fromhex('214028'))
patch(0xadf2,b'\x01',b'\x02')
patch(0xa8a3,w(1789),w(len(creator)))
patch(0xae01,bytes.fromhex('3a24ae'),jump('invoke_gap'))
patch(0xadf9,bytes.fromhex('fe69ca'),jump('pick_trd'))
patch(0xa926,bytes.fromhex('cd18ae'),b'\xcd'+w(ADDR["active_base"]+9))
patch(0xa829,bytes.fromhex("c3edad"),b"\xc3"+w(ADDR["active_base"]+3))
patch(0xa989,bytes.fromhex("7efe01"),b"\xc3"+w(ADDR["active_base"]+6))
old=b'LOCAL PARTITIONS\rT TRD I ISDOS G GAP\rR REN D DELETE X EXIT\r\0'
new=b'T TRD I ISDOS\rG GAP I H GAP T\rA ACT F FMT R REN D DEL X\r\0'
patch(0xaa58,old,new.ljust(len(old),b'\0'))

from assembler import assemble
shared_labels=json.loads((r/"shared-symbols.json").read_text())
copycode,copylabels=assemble((r/"unified.asm").read_text(),0x4000,shared_labels)
print("copy",len(copycode))
(r/"copy.bin").write_bytes(copycode)
assert len(copycode)<=0x700
low=high=0
for item in copycode:
 low=(low+item)&255;high=(high+low)&255
start=0xabd5;end=0xabef
old=bytes(ui[start-0xa800:end-0xa800])
assert old.hex()=="3ae6acb7200b1100b0010306214c0018091180b601480621386c",old.hex()
new=bytes.fromhex("1100b001")+w(len(copycode))+b"\x21"+w(high*256+low)+b"\xc3"+w(end)
patch(start,old,new.ljust(len(old),b"\0"))
extra,ext=assemble((r/'menu-extra.asm').read_text(),ADDR["extra_base"],ADDR)
active,active_syms=assemble((r/'active.asm').read_text(),ADDR["active_base"],{**json.loads((r/'symbols.json').read_text()),**labels,"creator_bytes":len(creator)})
assert ADDR["active_base"]+len(active)<=ADDR["overlay_limit"]
(r/'active.bin').write_bytes(active)
(r/'active-symbols.json').write_text(json.dumps(active_syms,indent=2))
menu=(r/'menu.asm').read_text()
for key in ('copy_text','verify_prompt'):menu=menu.replace(key,str(ext[key]))
bridge,syms=assemble(menu,ADDR["menu_base"],ADDR)
assert len(bridge)<=ADDR["helper_base"]-ADDR["menu_base"] and len(extra)<=ADDR["overlay_limit"]-ADDR["extra_base"],(len(bridge),len(extra))
for key,offset,old,new in [('cd00',0x46,'b720c21852','c39dcd0000'),('8c20',0x204,'b7caf68dc3668c',(b'\xc3'+w(ADDR['menu_base'])+bytes(4)).hex())]:
 b=bytearray(assets[key]);assert b[offset:offset+len(bytes.fromhex(old))]==bytes.fromhex(old)
 b[offset:offset+len(bytes.fromhex(old))]=bytes.fromhex(new);assets[key]=bytes(b)
chunks=[]
assets['a000']=creator
assets['a800']=bytes(ui)
for addr,packed in [(55296, False), (50688, False), (35872, True), (37888, True), (38912, True), (39456, True), (40960, True), (43008, True), (50944, True), (51280, False), (51456, True), (51712, True), (52064, True), (52480, True), (52800, True), (54272, True), (54528, True), (54784, False), (54816, True), (59552, False), (59907, False), (59920, True), (62464, True)]:
 b=assets[f'{addr:04x}']
 raw=b
 # The decoded font (E000–E7FF) and UI snapshot (F000–F3FF) are runtime-only.
 for lo,hi in ((0xe000,0xe800),(0xf000,0xf400)):
  assert addr+len(b)<=lo or addr>=hi,(hex(addr),hex(lo))
 mode=0
 if packed:
  zx=zxpack.pack(b)
  assert zxpack.unpack(zx,len(b))==b
  if len(zx)<len(raw):raw,mode=zx,2
 assert all(addr+len(b)<=a or addr>=a+len(other) for a,other,_,_ in chunks)
 chunks.append([addr,b,raw,mode])
# Build-only TRD resource container. No BASIC loader or executable program.
# This frees the old 8 KiB staging constraint; native ROM uses manifest offsets.
payload=bytearray()
manifest=[]
for a,b,raw,packed in chunks:
 o=len(payload);payload+=raw
 manifest.append(dict(address=a,length=len(b),offset=o,stored_length=len(raw),packed=packed,sha256=sha(b)))
rec=bytes(payload);n=(len(rec)+255)//256
basic=b''
print('ROM resource payload bytes',len(rec),'UI bytes',len(ui),'window',len(window),'map',len(map_data))
module=assets['module'];assert sha(module)=='76b86f95092e50d5bbea1ee93975098e5f06dd99d9b9fa9c6d744eda18f1c710'
module=bytearray(copycode)
def append_at(address,data,limit):
    offset=address-ADDR['copy_base']
    assert len(module)<=offset and address+len(data)<=limit
    module.extend(bytes(offset-len(module)))
    module.extend(data)
append_at(ADDR['shared_base'],(r/'shared.bin').read_bytes(),ADDR['menu_base'])
append_at(ADDR['menu_base'],bridge,ADDR['helper_base'])
append_at(ADDR['helper_base'],(r/'helper.bin').read_bytes(),ADDR['extra_base'])
append_at(ADDR['extra_base'],extra,ADDR['active_base'])
append_at(ADDR['active_base'],active,ADDR['overlay_limit'])
disk=bytearray(655360);disk[:16]=b'resourceC'+w(0)+w(len(rec))+bytes([n,0,1]);disk[4096:4096+len(rec)]=rec
s=16+n;m=(len(module)+255)//256
disk[16:32]=b'module  C'+w(ADDR["copy_base"])+w(len(module))+bytes([m,s%16,s//16])
disk[s*256:s*256+len(module)]=module
manifest.append(dict(address=ADDR["copy_base"],length=len(module),offset=s*256-4096,stored_length=len(module),packed=False,sha256=sha(module)))
s+=m;off=2048;disk[off:off+256]=assets['catalog'];disk[off+225:off+231]=bytes([s%16,s//16,0x16,2,(2560-s)&255,(2560-s)>>8])
(r/'MFS-Pentagon-Lab-85.trd').write_bytes(disk)
meta=dict(sha256=sha(disk),basic_bytes=len(basic),boot_payload_bytes=len(payload),segments=manifest)
(r/'image.json').write_text(json.dumps(meta,indent=2)+'\n')
print(meta['sha256'])
