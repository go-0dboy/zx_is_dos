"""Regression of the old Lab88 half-sector ABI in the extended transport."""
from pathlib import Path
import runpy,concurrent.futures
r=Path(__file__).resolve().parent
p=runpy.run_path(str(r.parent/'stage88/test-transport.py'))
run=p['run'];run.__globals__['rom']=r/'lab89-raw.local'
cases=[(n,kw) for n,kw in p['cases'] if n in (
    'even','odd','former-stack-failure','iff-enabled','bad-half','4kn-profile','no-hdd','read-end-error')]
for n,kw in cases:
    if n=='bad-half':kw['half']=3
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for f in [pool.submit(run,n,**kw) for n,kw in cases]:f.result()
