"""Targeted read-only menu tests: repeat entry, HDD boot and malformed index."""
from pathlib import Path
from PIL import Image,ImageChops
import os,subprocess,json,re,hashlib
r=Path(__file__).resolve().parent
prev=r.parent/'stage22/tests-split/split'
meta=json.loads((r/'rom-placement.json').read_text())['defines']
base=r.parent/'stage11/boot.hdi';bad=r.parent/'stage21/fixtures/overlap.hdi'
orig=r.parent.parent/'project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
tracked=[base,bad,orig,r/'shared.rom',r.parent/'stage11/target.rom']
before={str(p):sha(p) for p in tracked}
env=dict(PATH=os.environ['PATH'],LC_ALL='C',BASE_ROM=str(orig),EXPECTED_KERNEL=str(r.parent/'stage8/images/saved-kernel.bin'),MGR_PAYLOAD=str(r/'browser.bin'),SCANNER_PAYLOAD=str(r/'scanner.bin'),COMMON_PAYLOAD=str(r/'common.bin'),GUARD='1',CHECK_REGION='1',SYNC_MENU='1')
out=r/'menu-tests';out.mkdir(exist_ok=False)
res={}
for name,keys,disk,n in [('manager','ddde3nrqdddeq',base,2),('after_hdd','ddde3nrqdde',base,1),('scan_overlap','dddeq',bad,1)]:
    d=out/name;d.mkdir()
    e=env.copy()
    if name=='after_hdd':e['VERIFY']='1'
    p=subprocess.run([str(r/'shared-run'),str(r/'shared.rom'),'15','0',str(disk),keys],cwd=d,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
    s=p.stdout.decode(errors='replace');(d/'run.log').write_text(s)
    print(name,p.returncode,s[-550:],flush=True)
    assert p.returncode==0
    for label,sz,reads in [('COMMON_BYTES',meta['COMMON_RAM_LEN'],meta['COMMON_LEN']),('SCANNER_BYTES',meta['SCANNER_RAM_LEN'],meta['SCANNER_LEN']),('LOADED_BYTES',meta['BROWSER_RAM_LEN'],meta['BROWSER_LEN'])]:
        assert s.count(f'{label} {sz} diff=0 reads={reads}')==n
    assert f'HOOK_TRACE hook={n} loader={n} scanner={n} scan_return={n} ram={n} returned={n}' in s
    assert len(re.findall(r'^AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=0',s,re.M))==n
    assert re.findall(r'^STAGE .* ATA_WRITES=(\d+)$',s,re.M)==['0']
    assert re.findall(r'^FDC_COMMANDS=\d+ READ=\d+ WRITE=(\d+)$',s,re.M)==['0']
    old=(prev/name/'run.log').read_text()
    assert re.findall(r'^SCAN_API (\w+)$',s,re.M)==re.findall(r'^SCAN_API (\w+)$',old,re.M)
    if name=='after_hdd':assert 'STAGE seen=1 diff=0' in s and all(f'{q} maps to 2' in s for q in 'SQT')
    count=0
    for f in d.glob('*.ppm'):
        with Image.open(f) as image:
            png=f.with_suffix('.png');image.save(png)
            with Image.open(prev/name/png.name) as ref:assert ImageChops.difference(image.convert('RGB'),ref.convert('RGB')).getbbox() is None,(name,png.name)
        f.unlink();count+=1
    assert count==len(list((prev/name).glob('*.png')))
    res[name]={'screen_matches':count,'manager_entries':n,'ata_writes':0,'fdc_writes':0}
assert before=={str(p):sha(p) for p in tracked}
(out/'results.json').write_text(json.dumps({'cases':res,'inputs_unchanged':True},indent=2)+'\n')
print('PASS',len(res),'cases')
