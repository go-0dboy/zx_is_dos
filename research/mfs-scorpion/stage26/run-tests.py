from pathlib import Path
import subprocess,hashlib,json,os,re
r=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=r.parent/'stage11/boot.hdi';bad=r.parent/'stage21/fixtures/overlap.hdi'
orig=r.parent.parent/'project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
rom=r/'bank-test.rom';base_rom=r.parent/'stage11/target.rom'
inputs={p:sha(p) for p in [base,bad,orig,rom,base_rom]}
assert inputs[base]=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert inputs[bad]=='c13dfbe24c95771549a5cfb6514ac3f71997d689e3cd2bc885c519739a1dd03f'
assert inputs[orig]=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
env=dict(PATH=os.environ['PATH'],LC_ALL='C',BASE_ROM=str(orig),EXPECTED_KERNEL=str(r.parent/'stage8/images/saved-kernel.bin'),MGR_PAYLOAD=str(r/'common.bin'),SCANNER_PAYLOAD=str(r/'scanner.bin'),GUARD='1',SYNC_MENU='1')
out=r/'tests';out.mkdir(exist_ok=False)
results={}
for name,keys,disk,reference in [('valid_hdd','dddedde',base,'manager'),('overlap','ddde',bad,'scan_overlap')]:
    d=out/name;d.mkdir()
    e=env.copy()
    if name=='valid_hdd':e['VERIFY']='1'
    p=subprocess.run([str(r/'bank-run'),str(rom),'15','0',str(disk),keys],cwd=d,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
    s=p.stdout.decode(errors='replace');(d/'run.log').write_text(s)
    lines=[l for l in s.splitlines() if l.startswith(('BANK_','STAGE ','FDC_COMMANDS','MENU_SYNC'))]
    print(name,p.returncode,'\n'+'\n'.join(lines),flush=True)
    assert p.returncode==0
    assert 'BANK_LOADED bank=6 scanner=1540 diff=0 common=476 diff=0' in s
    match=re.findall(r'^BANK_RETURN P7=07 mapped_bank=7 SP=5bff work_diff=(\d+) other_ram_diff=0 work_outside_ranges_diff=0 writes=(\d+)$',s,re.M)
    assert len(match)==1 and 'MENU_SYNC' in s
    assert re.findall(r'^STAGE .* ATA_WRITES=(\d+)$',s,re.M)==['0']
    assert re.findall(r'^FDC_COMMANDS=\d+ READ=\d+ WRITE=(\d+)$',s,re.M)==['0']
    old=(r.parent/'stage24/menu-tests'/reference/'run.log').read_text()
    actual=re.findall(r'^BANK_SCAN_API (\w{160})$',s,re.M)
    expected=re.findall(r'^SCAN_API (\w{160})$',old,re.M)
    assert len(actual)==1 and expected and actual[0]==expected[0]
    if name=='valid_hdd':assert 'STAGE seen=1 diff=0' in s and all(f'{q} maps to 2' in s for q in 'SQT')
    results[name]={'bank6_changed_bytes':int(match[0][0]),'bank6_writes':int(match[0][1]),'other_ram_diff':0,'outside_work_ranges_diff':0,'scan_api':actual[0],'restored_paging':7,'hdd_boot_verified':name=='valid_hdd'}
assert inputs=={p:sha(p) for p in inputs}
(out/'results.json').write_text(json.dumps({'cases':results,'input_hashes_unchanged':True},indent=2)+'\n')
print('2/2 PASS')
