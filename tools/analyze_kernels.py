#!/usr/bin/env python3
"""Read-only static kernel analysis; never executes historical code."""
from pathlib import Path
import collections, hashlib, json, struct, csv
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/kernel'
LEVELS=[('DOS',0x00,32),('DUD',0x20,32),('COM',0x40,21),('WIND',0x60,32),('SHELL',0x80,20)]
TAIL=bytes.fromhex('f5c5d5e508d9f5c5c3')
ANLZ_A=bytes.fromhex('c5d9c1083e1fa147a90707074f78060021')
ANLZ_B=bytes.fromhex('09095e2356eb4f09095e2356d508d9c9')
def u16(b,i): return struct.unpack_from('<H',b,i)[0]
def sha(b): return hashlib.sha256(b).hexdigest()
def hx(n): return f'{n:04X}'
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    old=json.loads((ROOT/'catalog/manifest.json').read_text(encoding='utf-8'))
    new=json.loads((ROOT/'documentation/processed/inventory.json').read_text(encoding='utf-8'))
    objects={}; origins=collections.defaultdict(list); occurrence=[]
    for r in old['records']:
        objects[r['sha256']]='catalog/'+r['stored']
    for r in new:
        objects[r['sha256']]=r['stored']
    restored=OUT/'recovered-roms/manifest.json'
    if restored.exists():
        for r in json.loads(restored.read_text(encoding='utf-8')):
            objects[r['sha256']]=r['stored']
    for r in old['all_files']:
        name=r['path'].rsplit('/',1)[-1].lower()
        if name in ('is_dos.sys','is_dos.rom'):
            occurrence.append((name,r['sha256'],r['origin']+'::'+r['path'],r.get('entry')))
    for r in new:
        name=r['name'].rsplit('/',1)[-1].lower()
        if name in ('is_dos.sys','is_dos.rom'):
            occurrence.append((name,r['sha256'],r['origin'],r.get('directory_entry')))
    rom_by_dir=collections.defaultdict(set)
    for name,h,origin,e in occurrence:
        directory=origin.rsplit('/',1)[0] if '/' in origin.split('::')[-1] else origin.rsplit('::',1)[0]
        if name=='is_dos.rom':rom_by_dir[directory].add(h)
        origins[(name,h)].append({'origin':origin,'entry':e,'directory':directory})
    kernels=[];slots=[]
    for (name,h),os in sorted(origins.items()):
        if name!='is_dos.sys':continue
        row={'sha256':h,'origins':os,'path':objects.get(h)}
        kernels.append(row)
        if h not in objects:
            row['status']='missing';continue
        b=(ROOT/objects[h]).read_bytes()
        assert sha(b)==h
        starts=sorted({u16(bytes.fromhex(x['entry']),12) for x in os if x['entry']})
        row.update(size=len(b),descriptor_load_addresses=starts,rom_hashes=sorted(set().union(*(rom_by_dir[x['directory']] for x in os))))
        if len(starts)!=1 or starts[0]+len(b)!=65536:
            row['status']='load address not established';continue
        base=starts[0];row['load']=hx(base)
        roms=[]
        for rh in row['rom_hashes']:
            if rh in objects:
                rb=(ROOT/objects[rh]).read_bytes()
                assert sha(rb)==rh
                if len(rb)==16384:roms.append((rh,rb))
        row['available_rom_hashes']=[x[0] for x in roms]
        def read(addr,n,rom=None):
            if base<=addr and addr+n<=65536:return b[addr-base:addr-base+n]
            if rom is not None and 0<=addr and addr+n<=len(rom):return rom[addr:addr+n]
            return None
        def matches(addr,code):
            return [rh for rh,rb in roms if read(addr,len(code),rb)==code]
        row['tail_signature']=b[-12:-3]==TAIL
        if row['tail_signature']:row['gateway_jump']=hx(u16(b,len(b)-3))
        candidates=[]
        for i in range(len(b)-66):
            if b[i+55]!=0xcd or b[i+62]!=0xc9 or b[i]>7:continue
            v=struct.unpack_from('<8H',b,i+8)
            if not all(base<=x<=0xffc0 for x in v[:5]) or not all(x>y for x,y in zip(v[:4],v[1:5])):continue
            cnf=base+i; g=u16(b,v[0]-base+32)
            expected=bytes([0x3a])+struct.pack('<H',cnf-1)+bytes([0x21])+struct.pack('<H',cnf)+bytes.fromhex('d9c9')
            direct=read(g,len(expected))==expected
            matching=matches(g,expected) if g<base else []
            # Lower-page unresolved cases: require known Chic g_cnfg address, matching config layout and gateway.
            pending=not direct and not matching and not roms and cnf==0xfe6c and g==0x3172 and row.get('gateway_jump')=='32C8'
            if not (direct or matching or pending):continue
            target=u16(b,i+56)
            sig=ANLZ_A+struct.pack('<H',cnf+8)+ANLZ_B
            # The analyzer starts with EXX/CALL nn before the invariant signature.
            analyzer=read(target+4,len(sig))==sig
            a_rom=matches(target+4,sig) if target<base else []
            candidates.append({'config':cnf,'tables':list(v),'g_cnfg':g,'g_cnfg_verified':direct or bool(matching),'g_cnfg_roms':matching,'anlz_call':target,'anlz_direct_verified':analyzer or bool(a_rom),'anlz_roms':a_rom,'pending_rom':pending,'config_level_max_raw':b[i]})
        row['candidates']=candidates
        if len(candidates)!=1:
            row['status']='ambiguous or missing config';continue
        c=candidates[0];row['status']='config identified; lower ROM unavailable' if c['pending_rom'] else 'config cross-checked by g_cnfg'
        for (level,first,count),table in zip(LEVELS,c['tables']):
            for idx in range(count):
                addr=u16(b,table-base+2*idx)
                area='upper SYS' if base<=addr<65536 else 'lower 16K' if addr<0x4000 else 'outside loaded SYS/ROM'
                data=read(addr,8)
                rb=[{'rom_sha256':rh,'first8':read(addr,8,rom).hex()} for rh,rom in roms if addr<0x4000 and read(addr,8,rom) is not None]
                slots.append({'kernel':h,'level':level,'number':f'{first+idx:02X}','table':hx(table),'slot':hx(table+2*idx),'target':hx(addr),'region':area,'first8':data.hex() if data is not None else '', 'rom_candidates':rb})
    dump(OUT/'inventory.json',kernels)
    dump(OUT/'dispatch-slots.json',slots)
    cols=['kernel','level','number','table','slot','target','region','first8']
    with (OUT/'dispatch-slots.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(slots)
    summary={'sys_variants':len(kernels),'rom_variants_in_manifests':len([k for k in origins if k[0]=='is_dos.rom']),'rom_variants_stored':len([k for k in origins if k[0]=='is_dos.rom' and k[1] in objects]),'statuses':dict(collections.Counter(r['status'] for r in kernels)),'anlz_direct_verified':sum(len(r.get('candidates',[]))==1 and r['candidates'][0]['anlz_direct_verified'] for r in kernels),'slots':len(slots),'regions':dict(collections.Counter(s['region'] for s in slots))}
    dump(OUT/'summary.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
