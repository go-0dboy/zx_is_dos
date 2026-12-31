"""Lab76: cross H with durable publication; shared FDD positioning and sector dispatch; externally referenced ZX0 dictionary; no decoder changes. Do not flash.
Exact user original + known HDD Boot target; ROM0/ROM3 and other slots unchanged.
Input TRD is a build dependency, NOT required by runtime.
"""
from pathlib import Path
import sys,hashlib,json,struct,tempfile,runpy
r=Path(__file__).resolve().parent;m=r/'manager';sys.path.insert(0,str(m))
from assembler import assemble
from zxpack import pack,unpack
from pack_dp import build_encoder
from pack_dict import pack_dict,unpack_dict
if not __debug__:raise SystemExit("Assertions required; do not use -O")
sha=lambda b:hashlib.sha256(b).hexdigest()
def w(x):return struct.pack('<H',x)
def assembled(src,a):return assemble(src,a)[0]
def build(original,hdd,out):
    if out.exists():raise FileExistsError(out)
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)/'base.bin'
        runpy.run_path(str(r/'build-rom.py'))['patch'](original,base,hdd)
        rom=base.read_bytes()
    assert len(rom)==524288 and sha(rom)=='c1274bec5612bdca6deeb1c0a9f14cba778551947e78052b4fa7b055d784f0d3'
    t=(m/'MFS-Pentagon-Lab-76.trd').read_bytes()
    d=json.loads((m/'image.json').read_text())
    assert sha(t)==d['sha256']=='3aaaff1828e94e9566d24e828835595e5e2f6bf76b93f7b856be361ddd580d8d'
    encoder_dir=tempfile.TemporaryDirectory()
    encoder=build_encoder(encoder_dir.name,"pack-dict.cpp")
    # Group only the fixed-RAM2 program image, including deliberately zeroed inter-segment gaps.
    # This changes initial contents of 3255 RAM2 bytes; tested by regression.
    # No new RAM bank used.
    payload=bytearray();cmd=["ld hl,$5d00"];segments=[];raw_segments=[]
    staging=0x5d00
    for s in d['segments']:
        b=t[4096+s['offset']:4096+s['offset']+s['stored_length']]
        mode=s['packed'];raw=unpack(b,s['length']) if mode==2 else b
        assert mode in (0,2) and len(raw)==s['length'] and sha(raw)==s['sha256']
        raw_segments.append((s,raw,b,mode))
    grouped=[(s,raw) for s,raw,_,_ in raw_segments if 0x8c20<=s['address']<0xc000]
    start=0x8c20;end=max(s['address']+len(raw) for s,raw in grouped)
    assert end==0xb81c and len(grouped)==6
    merged=bytearray(end-start);used=set()
    for s,raw in grouped:
        a=s['address']-start
        assert not used.intersection(range(a,a+len(raw)))
        used.update(range(a,a+len(raw)));merged[a:a+len(raw)]=raw
    merged=bytes(merged)
    # After M1 #800A, ROM3 is mapped; read-only prefix lies within ZX0's
    # 32640-byte backward distance. Never match the intervening RAM gap.
    origin=start-32640
    rom_prefix=rom[0xc000+origin:0x10000]
    packed,lo_refs=pack_dict(merged,rom_prefix,start-0x4000,encoder)
    assert len(packed)==5225 and lo_refs==56
    # The old #C600 RLE unpacker is not invoked by native ZX0 loading.
    # All TRD chunks are raw / ZX0; no change to the decoder.
    # Do not read, write, or zero bank6 #C600..#C6FF in native boot.
    legacy=[(s,raw) for s,raw,_,_ in raw_segments if s['address']==0xc600]
    assert len(legacy)==1 and len(legacy[0][1])==45
    assert all(x['packed'] in (0,2) for x,_,_,_ in raw_segments)
    hi_start=0xc700;hi_end=0xd613
    hi=bytearray(hi_end-hi_start);hi_used=set()
    for x,raw,_,_ in raw_segments:
        if hi_start<=x['address']<hi_end:
            a=x['address']-hi_start
            assert a+len(raw)<=len(hi) and not hi_used.intersection(range(a,a+len(raw)))
            hi_used.update(range(a,a+len(raw)));hi[a:a+len(raw)]=raw
    hi=bytes(hi)
    # RAM2 has already been decoded, including its known zero gaps.
    # #B81C..#C6FF is NOT a dictionary: contains stack and untouched bank6.
    hi_packed,hi_refs=pack_dict(hi,merged,hi_start-end,encoder)
    assert len(hi_packed)==1366 and hi_refs==684
    units=[]
    for x,raw,b,mode in raw_segments:
        if x['address']==0xc600 or start<=x['address']<0xc000 or hi_start<=x['address']<hi_end:continue
        units.append((x['address'],raw,b,mode))
    assert units[0][0]==0xd800 and units[0][3]==0
    units[1:1]=[(start,merged,packed,2),(hi_start,hi,hi_packed,2)]
    bc_known_zero=False
    for address,raw,b,mode in units:
        loc=staging+len(payload)
        # LDIR and the original ZX decoder both return HL at the next
        # input byte; the stream is contiguous, so no redundant reloads.
        cmd += [f'ld de,${address:04x}']
        cmd += ['call $dc10'] if mode==2 else [f'ld c,{len(b)}' if bc_known_zero and len(b)<256 else f'ld bc,{len(b)}','ldir']
        bc_known_zero=(mode==0)
        payload+=b;segments.append(dict(address=address,source=loc,length=len(raw),stored=len(b),mode=mode,sha256=sha(raw)))
    assert len(payload)==7719 and staging+len(payload)<=0x8000
    # Validate that the merged stream still contains every original segment.
    for s,raw,_,_ in raw_segments:
        if start<=s['address']<0xc000:
            a=s['address']-start;assert merged[a:a+len(raw)]==raw
    # Stage code in RAM2; never overlaps destinations >= #8C20. M1 into
    # #3D91 selects ROM1; M1 into #800A switches back to ROM48.
    ram=assembled('org $8000\nld bc,$7ffd\nld a,$16\nout (c),a\njp $3d91',0x8000)
    assert len(ram)==10
    ram+=assembled('org $800a\n'+'\n'.join(cmd)+'\njp $d600',0x800a)
    # Copy both stages together; no redundant HL/DE/BC/LDIR.
    assert len(ram)<256
    a2=0x2900
    reserved=0x100
    # Calculator is intentionally replaced at #2885. Its exclusive body
    # #2888..#28B0 is retired, BUT #28B1..#28BD is a shared tail reached
    # from #2883. Only the 40-byte ROM copy table is moved to #2888.
    # RAM schedule follows the 53-byte first phase at #2935.
    # Free that table's old 40 bytes for payload, remove 7-byte piece
    # #2A00..#2A06 (which broke #29F8), and restore two live helpers.
    # Lab69: retire one ROM2 payload fragment and restore #322B..#3269.
    # Lab75: FDD shrinks 383->318 in its existing ROM1 window.
    # No new ROM addresses; capacity increases by precisely 65 bytes.
    cuts=[(2,0x0600,0x08a3),(2,0x0985,0x11a3),(2,0x11eb,0x1385),(2,0x13be,0x1630),(2,0x1639,0x1700),
          (2,0x2961,0x2990),(2,0x2a25,0x2e00),
          (2,0x2e81,0x30b4),(2,0x30df,0x321e),
          (1,0x0b20,0x0e00),(1,0x38b9,0x3c30),(1,0x3cad,0x3cf7),(1,0x097d,0x0a00),(1,0x1f00,0x1f16)]
    assert sum(hi-lo for _,lo,hi in cuts)==7754 and len(payload)<=7754
    pieces=[];p=0
    for bank,lo,hi in cuts:
        n=min(hi-lo,len(payload)-p)
        if n<=0:break
        pieces.append((bank,lo,bytes(payload[p:p+n])));p+=n
    assert p==len(payload) and {b for b,_,_ in pieces}=={1,2}
    assert sum(len(b) for _,_,b in pieces)==len(payload)
    def transfer(pieces,prev_hl=None):
        # BC is zero after a completed LDIR. HL points just past the
        # previous source. Only load the changed half when possible.
        lines=[]
        for _,address,data in pieces:
            length=len(data)
            if prev_hl is not None and (prev_hl>>8)==(address>>8):
                if prev_hl!=address:lines.append(f'ld l,${address&255:02x}')
            elif prev_hl is not None and (prev_hl&255)==(address&255):lines.append(f'ld h,${address>>8:02x}')
            else:lines.append(f'ld hl,${address:04x}')
            if length<256:lines.append(f'ld c,{length}')
            elif not length&255:lines.append(f'ld b,{length>>8}')
            else:lines.append(f'ld bc,{length}')
            lines.append('ldir')
            prev_hl=address+length
        return '\n'.join(lines)
    # Stage code source starts immediately after first ROM loader.
    # Before #8000 execution only fixed RAM2/RAM5 and ROM2 are accessed.
    # The sole necessary page switch remains in the RAM trampoline (#7FFD=16).
    first='org $2900\ndi\nld sp,$bff0\n' 
    first += 'ld hl,$0000\nld de,$8000\n'+f'ld bc,{len(ram)}\nldir\n'
    # Keep the real stack in RAM throughout. Alternate HL walks the ROM
    # table; the main DE accumulates the staging destination across LDIR.
    chunks=[x for x in pieces if x[0]==2]
    first+=f'ld hl,$2888\nexx\nld de,${staging:04x}\nld a,{len(chunks)}\ncopy_loop:\n'
    first+='exx\nld e,(hl)\ninc hl\nld d,(hl)\ninc hl\npush de\nld c,(hl)\ninc hl\nld b,(hl)\ninc hl\npush bc\nexx\npop bc\npop hl\nldir\ndec a\njr nz,copy_loop\njp $8000\n'
    table=b''.join(w(v) for _,a,b in chunks for v in (a,len(b)))
    assert len(table)==36 and 0x2888+len(table)<=0x28b1
    size=len(assembled(first,a2))
    first=first.replace('$0000',f'${a2+size:04x}',1)
    code2=assembled(first,a2)+ram
    assert a2+len(code2)==0x2961,(len(code2),reserved)
    assert len(next(b for bank,_,b in pieces if bank==1))>=256 and len(next(b for bank,_,b in pieces if bank==1))&255
    code1=assembled('org $0af7\n'+transfer([x for x in pieces if x[0]==1])+'\njp $800a',0xaf7)
    assert len(code1)<=0x0b20-0xaf7
    result=bytearray(rom);ranges=[]
    def put(bank,addr,data,kind):
        off=bank*16384+addr;end=off+len(data)
        assert all(end<=e['offset'] or off>=e['offset']+e['length'] for e in ranges)
        assert end<=(bank+1)*16384
        if bank==1:assert rom[off:end]==b'\xff'*len(data)
        result[off:end]=data
        ranges.append(dict(bank=bank,address=addr,offset=off,length=len(data),kind=kind,original_sha256=sha(rom[off:end]),sha256=sha(data)))
    assert rom[0xa778:0xa782]==b'Calculato\xf2'
    put(2,0x2778,b'HDD MFS  '+bytes([32|128]),'menu label')
    # Label dispatch uses fixed pointers, final high bit terminates.
    put(2,0x2885,b'\xc3'+w(a2),'menu hook')
    put(2,0x2888,table,'retired Calculator ROM copy table')
    put(2,a2,code2,'entry and RAM decoder schedule')
    put(1,0xaf7,code1,'ROM1 copy')
    put(1,0x3d91,b'\xc3'+w(0xaf7),'DOS entry')
    for bank,lo,b in pieces:put(bank,lo,b,'payload')
    assert result[:0x4000]==rom[:0x4000] and result[0xc000:]==rom[0xc000:]
    assert result[0x91a3:0x91eb]==rom[0x91a3:0x91eb]
    assert result[0x88a3:0x88f0]==rom[0x88a3:0x88f0]
    assert result[0xaa07:0xaa11]==rom[0xaa07:0xaa11]
    assert result[0xb21e:0xb26a]==rom[0xb21e:0xb26a]
    assert result[0x88f0:0x8985]==rom[0x88f0:0x8985]
    assert result[0xa8b1:0xa8be]==rom[0xa8b1:0xa8be]
    assert result[0xa9f8:0xaa25]==rom[0xa9f8:0xaa25]
    assert result[0xae3e:0xae81]==rom[0xae3e:0xae81]
    assert result[0xb0d0:0xb0df]==rom[0xb0d0:0xb0df]
    assert result[0x9385:0x93be]==rom[0x9385:0x93be]
    assert result[0x9630:0x9639]==rom[0x9630:0x9639]
    assert result[0xb0b4:0xb0d0]==rom[0xb0b4:0xb0d0]
    assert result[0x5f15:0x5f16]==rom[0x5f15:0x5f16]
    assert len(code1)<=38
    encoder_dir.cleanup()
    with out.open("xb") as f:f.write(result)
    dictionaries=[dict(target=start,prefix_start=origin,prefix_end=0x4000,prefix_sha256=sha(rom_prefix),references=lo_refs),
                  dict(target=hi_start,prefix_start=start,prefix_end=end,prefix_sha256=sha(merged),references=hi_refs)]
    manifest=dict(dictionaries=dictionaries,base_sha256=sha(rom),candidate_sha256=sha(result),payload_bytes=len(payload),staging=[staging,staging+len(payload)],loader_rom2_bytes=len(code2)+len(table),loader_rom1_bytes=len(code1),segments=segments,omitted_segments=[legacy[0][0]],original_segments=d["segments"],grouped_zero_bytes=len(merged)-len(used),bank6_grouped_zero_bytes=hi_end-hi_start-len(hi_used),patches=ranges,changed_bytes=sum(a!=b for a,b in zip(result,rom)))
    print(json.dumps(manifest,indent=2))
if __name__=='__main__':
    assert len(sys.argv)==4
    build(*map(Path,sys.argv[1:]))
