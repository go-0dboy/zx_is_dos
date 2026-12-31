"""Create the private checkpoint; never include ROMs, HDIs, or emulator executables."""
from pathlib import Path
import zipfile,sys,hashlib,json
r=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve()
assert not out.exists()
def is_source(p):return p.is_file() and (p.suffix in {'.py','.c','.h','.cpp','.sh','.asm','.md','.json','.log'} or p.name=='Makefile')
files=[p for p in r.glob('*') if is_source(p) and p.name not in {'harness.log','packing.log','recalc-base80.log','build80.log','test-build80.log','alignment-direct.log'} and not p.name.endswith('79.log')]
files += [p for p in (r/'manager').glob('*') if is_source(p)]
files += [r/'manager/headless/build.py',r/'manager/MFS-Pentagon-Lab-80.trd']
for p in files:assert p.is_file() and not p.is_symlink()
assert len(set(files))==len(files)
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(files):
        rel=p.relative_to(r);info=zipfile.ZipInfo(str(rel),(2026,12,31,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,p.read_bytes())
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None and len(z.namelist())==len(files)
    assert all(z.read(str(p.relative_to(r)))==p.read_bytes() for p in files)
    assert not any(name.lower().endswith(('.rom','.hdi','.bin','.o')) for name in z.namelist())
    assert hashlib.sha256(z.read('manager/MFS-Pentagon-Lab-80.trd')).hexdigest()==json.load(open(r/'manager/image.json'))['sha256']
print(f'{out.name}: {len(files)} files, {out.stat().st_size} bytes SHA256 {hashlib.sha256(out.read_bytes()).hexdigest()}')
