"""Measured footprint, not a claim that unused ROM bytes can safely be replaced."""
import hashlib,json,re,sys
from pathlib import Path
r=Path(__file__).resolve().parent
m=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else (r/'manager').resolve()
sys.path.insert(0,str(m))
from packer import pack
from zxpack import pack as zxpack, unpack as zxunpack
rom=Path(sys.argv[1]).read_bytes()
assert len(rom)==524288
d=json.loads((m/'image.json').read_text());trd=next(m.glob('MFS-Pentagon-Lab-*.trd')).read_bytes()
assert hashlib.sha256(trd).hexdigest()==d['sha256']
seg=next(x for x in d['segments'] if x['address']==0xb000)
b=trd[4096+seg['offset']:4096+seg['offset']+seg['length']]
legacy=len(b''.join(pack(b)))+1
zx=zxpack(b)
assert zxunpack(zx,len(b))==b
packed=min(len(b),legacy,len(zx))
runs={}
for i in range(4):
 a=rom[i*16384:(i+1)*16384]
 runs[str(i)]=[{'address':x.start(),'length':len(x.group())} for x in re.finditer(b'\xff{32,}',a)]
rom1=sum(x['length'] for x in runs['1'])
rom2=4352 # Lab19: tested no CPU read in scenarios, but static crossrefs unresolved.
need=d['boot_payload_bytes']+packed
out={'rom_sha256':hashlib.sha256(rom).hexdigest(),'trd_sha256':d['sha256'],'boot_payload_bytes':d['boot_payload_bytes'],'code_overlay_bytes':len(b),'code_overlay_packed_bytes':packed,'code_overlay_legacy_packed_bytes':legacy,'code_overlay_zx_packed_bytes':len(zx),'total_payload_without_loader':need,'ff_runs_32_or_more':runs,'rom1_ff_candidate_bytes':rom1,'rom2_lab19_candidate_bytes':rom2,'optimistic_capacity_excluding_fatall':rom1+rom2,'shortfall_without_loader':need-rom1-rom2}
print(json.dumps(out,indent=2))
