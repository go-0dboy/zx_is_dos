"""Lab78: physically selected SA6, independent of SA0 and the original editor."""
from pathlib import Path
import hashlib,json,struct,sys
r=Path(__file__).resolve().parent;m=r/'manager';sys.path.insert(0,str(m))
from assembler import assemble
from zxpack import unpack
sha=lambda b:hashlib.sha256(b).hexdigest()
def w(n):return struct.pack('<H',n)
def asm(s,org):return assemble(s,org)[0]
def ld(reg,n):return 'ld '+reg+',$%04x'%n
def build(original,hdd,out):
 orig=original.read_bytes();target=hdd.read_bytes()
 assert len(orig)==524288 and sha(orig)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
 assert len(target)==65536 and sha(target)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
 off=6*65536
 assert orig[off+16384:off+65536]==bytes([255])*49152
 # In SA6 bank0 replaces the standalone RAM-test ROM. Reuse stock reset bootstrap.
 bank0=bytearray([255])*16384
 bank0[:0x430]=orig[16*16384:16*16384+0x430]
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
 # Main menu: 128 BASIC replaces FATALL launcher ONLY within alternate SA6.
 def label(s,n):
  b=bytearray(s.encode().ljust(n,b' '));assert len(b)==n;b[-1]|=128;return bytes(b)
 change(bank2,0x275e,b'Fatall 0.2\xb5',label('128 BASIC',11))
 change(bank2,0x2746,w(0x2831),w(0x286c))
 change(bank2,0x276f,b'128 BASI\xc3',label('HDD Boot',9))
 change(bank2,0x2778,b'Calculato\xf2',label('HDD MFS',10))
 gate=asm('ld bc,$7ffd\nld a,$16\nout (c),a\njp $3d91',0x8000)
 assert len(gate)==10
 def entry_at(a):return asm('\n'.join(['di',ld('hl',a),'ld de,$8000','ld bc,10','ldir','jp $8000']),0x2885)
 entry=entry_at(0x2885+len(entry_at(0)))
 hboot=0x2885+len(entry)+len(gate)
 hcode=target[32768+0x286c:32768+0x2874]
 assert hcode==bytes.fromhex('f3ef853dc3000000')
 payload=entry+gate+hcode
 assert 0x2885+len(payload)<=0x28b1
 bank2[0x2885:0x2885+len(payload)]=payload
 change(bank2,0x274c,w(0x286c),w(hboot))
 bridge=asm('ld bc,$7ffd\nld a,6\nout (c),a',0x3d91)
 assert len(bridge)==7
 ff(bank1,0x3d91,asm('jp $3cad',0x3d91))
 ff(bank1,0x3cad,bridge)
 ff(bank0,0x3cb4,asm('jp $0500',0x3cb4))
 trd=(m/'MFS-Pentagon-Lab-78.trd').read_bytes();meta=json.loads((m/'image.json').read_text())
 assert sha(trd)==meta['sha256']
 raw=[]
 for s in meta['segments']:
  data=trd[4096+s['offset']:4096+s['offset']+s['stored_length']]
  data=unpack(data,s['length']) if s['packed']==2 else data
  assert s['packed'] in (0,2) and len(data)==s['length'] and sha(data)==s['sha256']
  if s['address']!=0xc600:raw.append((s['address'],data))
 # Match Lab77 zero-initialized ranges, preserving the old untouched #C600 page.
 lo_end=max(a+len(b) for a,b in raw if 0x8c20<=a<0xc000)
 cmds=['di','ld sp,$bff0']
 for start,end in [(0x8c20,lo_end),(0xc700,0xd613)]:
  cmds += [ld('hl',start),ld('de',start+1),ld('bc',end-start-1),'ld (hl),0','ldir']
 src=0x0800;segments=[]
 for a,b in raw:
  cmds += [ld('hl',src),ld('de',a),ld('bc',len(b)),'ldir']
  ff(bank0,src,b);segments.append(dict(address=a,source=src,length=len(b),sha256=sha(b)))
  src+=len(b)
 # M1 in fixed RAM releases DOS latch; then select ROM3 and enter manager.
 tail=asm('ld bc,$7ffd\nld a,$16\nout (c),a\njp $d600',0x8000)
 assert src+len(tail)<=0x3cb4
 ff(bank0,src,tail)
 cmds += [ld('hl',src),'ld de,$8000',ld('bc',len(tail)),'ldir','jp $8000']
 loader=asm('\n'.join(cmds),0x0500)
 assert 0x0500+len(loader)<=0x0800
 ff(bank0,0x0500,loader)
 permitted=set(range(0x275e,0x2769))|set(range(0x2746,0x2748))|set(range(0x276f,0x2778))|set(range(0x2778,0x2782))|set(range(0x274c,0x274e))|set(range(0x2885,0x2885+len(payload)))
 diff={i for i,(x,y) in enumerate(zip(orig[32768:49152],bank2)) if x!=y}
 assert diff<=permitted
 result=orig[:off]+bank0+bank1+bank2+bank3+orig[off+65536:]
 assert len(result)==len(orig) and result[:off]==orig[:off] and result[off+65536:]==orig[off+65536:]
 with out.open('xb') as f:f.write(result)
 print(json.dumps(dict(slot=6,output_sha256=sha(result),raw_bytes=sum(len(b) for a,b in raw),available_contiguous=0x3cb4-src-len(tail),loader_bytes=len(loader),editor_changed_bytes=len(diff),editor_patch_ranges=[[0x2746,0x2748],[0x274c,0x274e],[0x275e,0x2769],[0x276f,0x2782],[0x2885,0x2885+len(payload)]],segments=segments),indent=2))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
