"""Repack only the browser from Lab36 into the verified Lab35 TRD."""
from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parent/'stage36/build-image.py').read_text().replace('MFS-Pentagon-Lab-36-diag.trd','MFS-Pentagon-Lab-37-plan.trd')
exec(compile(s,str(r.parent/'stage36/build-image.py'),'exec'))
