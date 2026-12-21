from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parent/'stage36/build-image.py').read_text()
s=s.replace('MFS-Pentagon-Lab-36-diag.trd','MFS-Pentagon-Lab-38-init.trd')
s=s.replace("s=(lab/'build-image.py')","chunks.append((0x9800,(r/'init-overlay.bin').read_bytes(),'initializer'))\ns=(lab/'build-image.py')")
exec(compile(s,str(r.parent/'stage36/build-image.py'),'exec'))
