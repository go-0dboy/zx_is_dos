#!/usr/bin/env python3
"""Trace statically reachable Z80 code from DOS restart slots; preserve all bytes."""
import argparse, collections, csv, hashlib, json, re
from pathlib import Path
from types import SimpleNamespace
from skoolkit.disassembler import Disassembler
from skoolkit.z80 import Assembler
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/kernel/disassembly'
K=ROOT/'research/kernel'
SELECT={'classic-pentagon-disk03':'b8501c840d68561c','classic-demo':'96b62c992ab07867','chic-501':'a18e5c4760ff0dad','tasis-541-atm':'8a129c5571c10656','tasis-541-evo':'06b955b3821556b5'}
def digest(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def h(n):return f'{n:04X}'
def imaker(address,operation,raw):return SimpleNamespace(address=address,operation=operation,bytes=bytes(raw))
def disasm(memory):return Disassembler(memory,SimpleNamespace(asm_hex=True,asm_lower=False,defb_size=16,defm_size=16,defw_size=8,handle_rst=False,imaker=imaker,opcodes='',wrap=False))
def successors(addr,raw,op):
    """Direct edges only; RST call continuations are speculative, not runtime proof."""
    end=addr+len(raw); parts=op.split(None,1); m=parts[0]; arg=parts[1] if len(parts)>1 else ''
    if m in ('DEFB','DEFW','DEFM','DEFS'):return [],'undecoded'
    if m in ('RETI','RETN'):return [],'return'
    if m=='RET':return ([(end,'conditional-fallthrough')] if arg else []),'return'
    if m=='HALT':return [(end,'post-interrupt-halt')],'halt'
    if m in ('JP','JR','DJNZ','CALL','RST'):
        target=arg.split(',')[-1].strip()
        if target.startswith('$'):dest=int(target[1:],16)
        elif target.isdecimal():dest=int(target)
        else:return [],'indirect'
        edges=[(dest,m.lower())]
        if m in ('CALL','RST','DJNZ') or ',' in arg:edges.append((end,'fallthrough'))
        return edges,None
    return [(end,'fallthrough')],None
def build_variant(name,k,slots,rom_paths,api,levels=('DOS',),output=OUT):
    folder=output/name;folder.mkdir(parents=True,exist_ok=True)
    b=(ROOT/k['path']).read_bytes();assert digest(b)==k['sha256']
    base=int(k['load'],16);assert base+len(b)==65536
    mem=bytearray(65536);mem[base:]=b
    regions=[('sys',base,65536,b)]
    roms=k['available_rom_hashes'];assert len(roms)<=1,(name,roms)
    if roms:
        rh=roms[0];rb=(ROOT/rom_paths[rh]).read_bytes();assert len(rb)==16384 and digest(rb)==rh
        mem[:16384]=rb;regions.insert(0,('rom',0,16384,rb))
    c=k['candidates'][0]
    def loaded(a):return any(lo<=a<hi for _,lo,hi,_ in regions)
    protected=set()
    for table,n in zip(c['tables'],[32,32,21,32,20]):protected.update(range(table,table+2*n))
    # Do not mark the entire configuration vector as data: +55 is a CALL.
    protected.update(range(c['config']-8,c['config']+55))
    roots=collections.defaultdict(list);outside=set()
    for s in slots:
        a=int(s['target'],16);n=int(s['number'],16)
        if s['level'] in levels:roots[a].append(n)
        else:outside.add(a)
    d=disasm(list(mem));assembler=Assembler()
    decoded={};owners={};edges=[];issues=[];stops=collections.Counter()
    queue=collections.deque(sorted(roots))
    root_bytes=set(roots)
    def stop(a,why,origin=None):
        stops[why]+=1
        if why in ('overlap','protected','unmapped','undecoded','roundtrip-mismatch','cross-region'):issues.append({'address':h(a),'reason':why,'from':h(origin) if origin is not None else None})
    while queue:
        a=queue.popleft()
        if a in decoded:continue
        if not loaded(a):stop(a,'unmapped');continue
        if a in protected:stop(a,'protected');continue
        if a in owners:stop(a,'overlap',owners[a]);continue
        ins=d.disassemble(a,a+1,'h')[0];raw=ins.bytes;op=ins.operation
        if not raw or any(not loaded(x) for x in range(a,a+len(raw))):stop(a,'cross-region');continue
        if any(x in protected for x in range(a,a+len(raw))):stop(a,'protected');continue
        if any(x in owners for x in range(a,a+len(raw))) or any(x in root_bytes for x in range(a+1,a+len(raw))):stop(a,'overlap');continue
        if op.split()[0]=='DEFB':stop(a,'undecoded');continue
        if bytes(assembler.assemble(op,a))!=raw:stop(a,'roundtrip-mismatch');continue
        assert bytes(mem[a:a+len(raw)])==raw
        decoded[a]=(op,raw)
        for x in range(a,a+len(raw)):owners[x]=a
        nexts,terminal=successors(a,raw,op)
        if terminal:stops[terminal]+=1
        for dest,kind in nexts:
            status='follow'
            if kind=='rst':status='dynamic-rst'
            elif kind=='post-interrupt-halt':status='unresolved-halt-resume'
            elif not loaded(dest):status='external'
            elif dest in protected:status='protected'
            elif dest in outside and dest not in roots:status='other-api-entry'
            # RST vectors dispatch dynamically; do not treat ROM vector bodies as ordinary direct callees.
            edges.append({'from':h(a),'to':h(dest),'kind':kind,'status':status})
            if status=='follow':queue.append(dest)
    # Listing with exact bytes for all regions, including unclassified data.
    # Replay every generated source line independently through assembler.
    def rawop(raw):return 'DEFB '+','.join('$%02X'%x for x in raw)
    coverage={}
    for tag,lo,hi,original in regions:
        lines=['; Static '+','.join(levels)+' reachability. Unclassified bytes kept as DEFB.','; Addresses and bytes preserved; not an original source.','ORG $'+h(lo)]
        a=lo;codebytes=0;data_bytes=0
        while a<hi:
            if a in roots:lines.append('; API entries '+','.join('$%02X'%x for x in roots[a]))
            if a in decoded:
                op,raw=decoded[a];codebytes+=len(raw)
            else:
                end=a+1
                while end<hi and end-a<16 and end not in decoded and end not in roots:end+=1
                raw=bytes(mem[a:end]);op=rawop(raw);data_bytes+=len(raw)
            lines.append(f'    {op:<40} ; {h(a)} {raw.hex().upper()}')
            a+=len(raw)
        output='\n'.join(lines)+'\n'
        rebuilt=bytearray();pc=lo
        for line in output.splitlines():
            op=line.split(';',1)[0].strip()
            if not op or op.startswith('ORG'):continue
            chunk=bytes(assembler.assemble(op,pc));assert chunk,(name,h(pc),op)
            rebuilt.extend(chunk);pc+=len(chunk)
        assert bytes(rebuilt)==original,(name,tag)
        (folder/(tag+'.asm')).write_text(output,encoding='utf-8')
        coverage[tag]={'bytes':len(original),'instruction_bytes':codebytes,'unclassified_bytes':data_bytes,'sha256':digest(rebuilt),'byte_exact':True}
    root_rows=[]
    for a,nums in sorted(roots.items()):
        for n in nums:
            root_rows.append({'number':f'{n:02X}','address':h(a),'names_from_all_versions':api.get(n,[]),'decoded':a in decoded,'first_instruction':decoded[a][0] if a in decoded else None})
    save(folder/'entries.json',root_rows);save(folder/'edges.json',edges);save(folder/'issues.json',issues)
    summary={'kernel_sha256':k['sha256'],'rom_sha256':roms[0] if roms else None,'levels':list(levels),'entry_slots':sum(map(len,roots.values())), 'dos_slots':sum(map(len,roots.values())) if levels==('DOS',) else None,'distinct_entry_addresses':len(roots),'decoded_entry_slots':sum(len(v) for a,v in roots.items() if a in decoded),'instructions':len(decoded),'edges':len(edges),'edge_status':dict(collections.Counter(e['status'] for e in edges)),'stops':dict(stops),'regions':coverage}
    save(folder/'summary.json',summary)
    return summary
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--level',choices=['DOS','DUD','COM','WIND','SHELL'],default='DOS');args=parser.parse_args()
    levels=(args.level,);output=OUT if args.level=='DOS' else K/('disassembly-'+args.level.lower())
    output.mkdir(parents=True,exist_ok=True)
    inv=load(K/'inventory.json');slots=load(K/'dispatch-slots.json')
    rom_paths={}
    for row in load(ROOT/'documentation/processed/inventory.json'):
        if row['name'].rsplit('/',1)[-1].lower()=='is_dos.rom':rom_paths[row['sha256']]=row['stored']
    for row in load(K/'recovered-roms/manifest.json'):rom_paths[row['sha256']]=row['stored']
    api={x['number']:x['names'] for x in load(ROOT/'research/api/restart-evidence.json')}
    results={}
    for name,prefix in SELECT.items():
        matches=[k for k in inv if k['sha256'].startswith(prefix)];assert len(matches)==1
        k=matches[0];assert len(k['candidates'])==1 and k['candidates'][0]['g_cnfg_verified']
        results[name]=build_variant(name,k,[s for s in slots if s['kernel']==k['sha256']],rom_paths,api,levels,output)
    save(output/'summary.json',results)
    print(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
