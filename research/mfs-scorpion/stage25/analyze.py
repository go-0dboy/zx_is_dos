"""Extract facts from the two observed runs. Does not boot either ROM."""
from pathlib import Path
import hashlib,json,re
r=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=r/'private/ProfRomZS256_v4n.rom'
raw=p.read_bytes()
assert sha(p)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
b=raw[6*16384:7*16384]
# Demonstrated original text convention; keep address/length/meaning only.
items={'select':(0x24ea,' Select '),'partition':(0x24f9,'Partition '),'create_with_type':(0x2525,'Create <'),'local_partitions':(0x2594,'Local partitions'),'create':(0x25a6,'Create '),'copy':(0x25c5,'Copy')}
for name,(a,value) in items.items():
    s=bytes(x&127 for x in b[a:a+len(value)]).decode()
    assert s==value,(name,s)
assert b[0x20:0x23]==bytes.fromhex('c3aa06')
assert b[0x6aa:0x6af]==bytes.fromhex('e3cdb006e3')
assert b[0x6b2:0x6b5]==bytes.fromhex('116bdc')
sc=r/'scorp-test';fat=r/'fat-test'
phases={}
for path in sorted(sc.glob('coverage-*.bin')):
    phase=int(path.stem[-2:]);d=path.read_bytes();assert len(d)==33*16384
    v=d[:16*16384];ram=d[16*16384:32*16384];t=d[32*16384:]
    ctx={k:sum(t[a:a+len(s)]) for k,(a,s) in items.items()}
    rr=[j for j,x in enumerate(ram[8*16384:9*16384]) if x]
    screen=sc/f'menu.ppm.{phase:02d}.ppm'
    phases[str(phase)]={'rom_banks':{str(i):sum(v[i*16384:(i+1)*16384]) for i in range(16) if any(v[i*16384:(i+1)*16384])},'ram8_distinct_opcode_bytes':len(rr),'ram8_cpu_range':[hex(min(rr)+0xc000),hex(max(rr)+0xc000)] if rr else [],'text_bytes_read':ctx,'renderer_rst20':bool(v[6*16384+0x20]),'renderer_06aa':bool(v[6*16384+0x6aa]),'screen_sha256':sha(screen) if screen.exists() else None}
assert phases['9']['text_bytes_read']['partition']==len(items['partition'][1])
assert phases['13']['text_bytes_read']['local_partitions']==len(items['local_partitions'][1])
assert phases['13']['text_bytes_read']['copy']==len(items['copy'][1])
assert phases['13']['renderer_rst20'] and phases['13']['renderer_06aa']
assert phases['13']['ram8_cpu_range']==['0xe3c3','0xe519']
s=(fat/'run.log').read_text()
assert 'FAT_COPY_ENTRY PC=5d87 SP=5fe6 bank=5 RAM_COPY_1=15009 DIFF_1=0 RAM_COPY_2=577 DIFF_2=0' in s
assert 'ATA_WRITES=0' in s and 'FDC_COMMANDS=6 READ=1 WRITE=0' in s
base=r.parent/'stage11/boot.hdi';clone=sc/'temp.hdi'
assert sha(base)==sha(clone)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
writes=re.findall(r'^SC25 ATA WRITE lba=(\d+) count=(\d+) phase=(\d+)$',(sc/'err.log').read_text(),re.M)
assert writes==[('2','1','0')]*5
result={'prof_rom_sha256':sha(p),'fat_rom_sha256':sha(r.parent/'stage11/target.rom'),'rom6_menu_text':{k:{'address':hex(a),'length':len(v)} for k,(a,v) in items.items()},
 'scorpion_phases':phases,'scorpion_ata_writes':[list(map(int,v)) for v in writes],'scorpion_clone_changed_sectors':0,'fatall_copy':[{'src':'#0200','dst':'#5D41','bytes':15009,'diff':0},{'src':'#3CBF','dst':'#5B00','bytes':577,'diff':0}],'fatall_entry':'#5D87','fatall_stack':'#5FE6','fatall_ata_writes':0,'fatall_fdc_writes':0}
(r/'results.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS original menu and FATALL copy evidence, 2 observed runs; no new emulator run')
