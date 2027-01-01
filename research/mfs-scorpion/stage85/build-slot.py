"""Lab80: user-approved SA0, four-item menu, FATALL temporarily retired."""
from pathlib import Path
import hashlib,json,struct,sys
r=Path(__file__).resolve().parent;m=r/'manager';sys.path.insert(0,str(m))
from assembler import assemble
from zxpack import pack,unpack
sha=lambda b:hashlib.sha256(b).hexdigest()
def w(n):return struct.pack('<H',n)
def asm(s,org):return assemble(s,org)[0]
def ld(reg,n):return 'ld '+reg+',$%04x'%n
def build(original,hdd,out):
 orig=original.read_bytes();target=hdd.read_bytes()
 assert len(orig)==524288 and sha(orig)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
 assert len(target)==65536 and sha(target)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
 off=0
 # In SA0 bank0 replaces FATALL. Reuse original stock reset bootstrap from ROM16.
 bank0=bytearray([255])*16384
 bank0[:0x13b]=orig[16*16384:16*16384+0x13b]
 # FATALL entry #0103 is retired, including direct external callers.
 assert bank0[0x103:0x106]==bytes.fromhex("c33b01")
 bank0[0x103:0x106]=bytes.fromhex("c30c01")
 bank1=bytearray(target[16384:32768]);bank2=bytearray(orig[32768:49152]);bank3=orig[49152:65536]
 assert target[49152:65536]==bank3
 def change(bank,a,expected,new):
  assert bank[a:a+len(expected)]==expected and len(expected)==len(new),(hex(a),len(expected),len(new))
  bank[a:a+len(new)]=new
 def ff(bank,a,new):change(bank,a,bytes([255])*len(new),new)
 fdd,labels=assemble((r/'fdd-rom.asm').read_text(),0x083f)
 assert len(fdd)==318
 ff(bank1,0x083f,fdd)
 ff(bank1,0x3d88,b''.join(b'\xc3'+w(labels[k]) for k in ('fdd_read_track','fdd_write_track')))
 # The stock renderer and dispatcher use independent counts. Keep both at four.
 # Entries are (index, little-endian address); the fifth entry becomes unreachable.
 def label(s):
  b=bytearray(s.encode());b[-1]|=128;return bytes(b)
 gate=asm('ld bc,$7ffd\nld a,$16\nout (c),a\njp $3d91',0x8000)
 assert len(gate)==10
 # MFS and HDD Boot share the same hardware entry and RAM loader.
 # Use one byte of conventional RAM to choose the post-loader entry.
 prefix=asm('di\nxor a\nld ($7fff),a',0x2885)
 common_entry=0x2885+len(prefix)
 def entry_at(a):return asm('\n'.join([ld('hl',a),'ld de,$8000','ld bc,10','ldir','jp $8000']),common_entry)
 entry=entry_at(common_entry+len(entry_at(0)))
 payload=prefix+entry+gate
 assert 0x2885+len(payload)<=0x28b1
 bank2[0x2885:0x2885+len(payload)]=payload
 hboot=0x2831
 hcode=asm('di\nld a,1\nld ($7fff),a\njp $%04x'%common_entry,hboot)
 assert hboot+len(hcode)<=0x284f
 bank2[hboot:hboot+len(hcode)]=hcode
 assert hboot+len(hcode)<=0x2840
 bank2[0x2840:0x2848]=b"MFS46VG9"
 table=bytes([4])+b''.join(bytes([i])+w(a) for i,a in enumerate((hboot,0x2816,0x2885,0x1b47)))
 assert len(table)==13
 change(bank2,0x2744,bytes.fromhex('05003128011628026c28038528'),table)
 new=bytes([5])+b'Pentagon'+bytes([255])+b''.join(label(t) for t in ('HDD Boot','TR-DOS','HDD MFS','48 BASIC','     '))
 old=bytes(bank2[0x2754:0x2790])
 assert old.startswith(bytes.fromhex('063132382020202020ff')) and old[10:21]==b'Fatall 0.2\xb5'
 change(bank2,0x2754,old,new.ljust(len(old),b'\xff'))
 bridge=asm('ld bc,$7ffd\nld a,6\nout (c),a',0x3d91)
 assert len(bridge)==7
 ff(bank1,0x3d91,asm('jp $3cad',0x3d91))
 ff(bank1,0x3cad,bridge)
 ff(bank0,0x3cb4,asm('jp $0200',0x3cb4))
 trd=(m/'MFS-Pentagon-Lab-85.trd').read_bytes();meta=json.loads((m/'image.json').read_text())
 assert sha(trd)==meta['sha256']
 raw=[]
 for s in meta['segments']:
  data=trd[4096+s['offset']:4096+s['offset']+s['stored_length']]
  data=unpack(data,s['length']) if s['packed']==2 else data
  assert s['packed'] in (0,2) and len(data)==s['length'] and sha(data)==s['sha256']
  if s['address']!=0xc600:raw.append((s['address'],data))
 # Reuse the already verified 68-byte decoder from the native font resource.
 # Four absolute internal calls are relocated; all relative branches unchanged.
 decoder_origin=0x0360
 font_segment=next(b for a,b in raw if a==0xd800)
 decoder=bytearray(font_segment[0x410:0x454])
 assert len(decoder)==68
 for pos,dest,op in [(7,0xdc45,0xcd),(15,0xdc45,0xcd),(31,0xdc46,0xcd),(47,0xdc4d,0xd4)]:
  assert decoder[pos:pos+3]==bytes([op])+w(dest),(pos,decoder[pos:pos+3].hex())
  decoder[pos+1:pos+3]=w(decoder_origin+dest-0xdc10)
 ff(bank0,decoder_origin,decoder)
 # Match Lab77 zero-initialized ranges, preserving the old untouched #C600 page.
 lo_end=max(a+len(b) for a,b in raw if 0x8c20<=a<0xc000)
 cmds=['di','ld sp,$bff0']
 for start,end in [(0x8c20,lo_end),(0xc700,0xd613)]:
  cmds += [ld('hl',start),ld('de',start+1),ld('bc',end-start-1),'ld (hl),0','ldir']
 src=0x0400;segments=[]
 for a,b in raw:
  packed=pack(b)
  use=len(packed)+4<len(b)
  if use:
   assert unpack(packed,len(b))==b
   stored=packed
   cmds += [ld('hl',src),ld('de',a),'call $0360']
  else:
   stored=b
   cmds += [ld('hl',src),ld('de',a),ld('bc',len(b)),'ldir']
  ff(bank0,src,stored);segments.append(dict(address=a,source=src,length=len(b),stored_length=len(stored),packed=use,sha256=sha(b)))
  src+=len(stored)
 # Preserve known KAY runtime byte-for-byte. Its original TR-DOS copy
 # remains as well; HDD Boot now uses this copy after strict MFS selection.
 kay=target[16384+0x0e0e:16384+0x0ff9]
 assert len(kay)==491 and kay[:6]==bytes.fromhex("c3565fc33b5e")
 ff(bank0,src,kay);kay_src=src;src+=len(kay)
 cmds += ['ld a,($7fff)','or a','jr z,skip_kay',ld('hl',kay_src),'ld de,$5e00',ld('bc',len(kay)),'ldir','skip_kay:']
 # M1 in fixed RAM releases DOS latch; then select ROM3 and enter manager.
 tail=asm('ld bc,$7ffd\nld a,$16\nout (c),a\nld a,($7fff)\nor a\njp nz,$b90c\njp $d600',0x8000)
 assert src+len(tail)<=0x3cb4
 ff(bank0,src,tail)
 cmds += [ld('hl',src),'ld de,$8000',ld('bc',len(tail)),'ldir','jp $8000']
 loader=asm('\n'.join(cmds),0x0200)
 assert 0x0200+len(loader)<=decoder_origin and decoder_origin+len(decoder)<=0x0400
 ff(bank0,0x0200,loader)
 permitted=set(range(0x2840,0x2848))|set(range(hboot,hboot+len(hcode)))|set(range(0x2744,0x2751))|set(range(0x2754,0x2790))|set(range(0x2885,0x2885+len(payload)))
 diff={i for i,(x,y) in enumerate(zip(orig[32768:49152],bank2)) if x!=y}
 assert diff<=permitted
 result=orig[:off]+bank0+bank1+bank2+bank3+orig[off+65536:]
 assert len(result)==len(orig) and result[:off]==orig[:off] and result[off+65536:]==orig[off+65536:]
 with out.open('xb') as f:f.write(result)
 print(json.dumps(dict(slot=0,output_sha256=sha(result),raw_bytes=sum(len(b) for a,b in raw),kay_bytes=len(kay),available_contiguous=0x3cb4-src-len(tail),loader_bytes=len(loader),editor_changed_bytes=len(diff),editor_patch_ranges=[[0x2840,0x2848],[hboot,hboot+len(hcode)],[0x2744,0x2751],[0x2754,0x2790],[0x2885,0x2885+len(payload)]],segments=segments),indent=2))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
