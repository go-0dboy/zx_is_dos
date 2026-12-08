#!/usr/bin/env python3
"""Archive selected public downloads; do not execute or unpack foreign programs."""
import hashlib, json, pathlib, tempfile, subprocess, zipfile, time

ROOT=pathlib.Path(__file__).resolve().parent.parent
DOC=ROOT/'documentation'
MAX_SIZE=90*1024*1024
items=json.loads((DOC/'acquisition.json').read_text(encoding='utf-8'))
report=[]
for item in items:
    dest=DOC/'originals'/item['path']
    dest.parent.mkdir(parents=True,exist_ok=True)
    entry=dict(item)
    try:
        if not dest.exists():
            with tempfile.TemporaryDirectory() as td:
                p=pathlib.Path(td)/'download'
                subprocess.run(['curl','--fail','--silent','--show-error','--location',
                                '--max-redirs','5','--connect-timeout','10','--max-time','60',
                                '--retry','1','--max-filesize',str(MAX_SIZE),
                                '--proto','=http,https','--proto-redir','=http,https',
                                '--output',str(p),item['url']],check=True,capture_output=True)
                if p.stat().st_size>MAX_SIZE: raise ValueError('archive exceeds size limit')
                with zipfile.ZipFile(p) as z:
                    if not z.namelist(): raise ValueError('empty ZIP')
                    if sum(x.file_size for x in z.infolist())>256*1024*1024: raise ValueError('unpacked size exceeds limit')
                    if z.testzip() is not None: raise ValueError('ZIP CRC error')
                dest.write_bytes(p.read_bytes())
        raw=dest.read_bytes()
        with zipfile.ZipFile(dest) as z:
            if z.testzip() is not None: raise ValueError('stored ZIP CRC error')
            members=[{'name':i.filename,'size':i.file_size,'crc32':f'{i.CRC:08x}'} for i in z.infolist() if not i.is_dir()]
        entry.update(status='verified',size=len(raw),sha256=hashlib.sha256(raw).hexdigest(),members=members)
        print('OK',item['path'],len(raw),flush=True)
    except Exception as e:
        entry.update(status='failed',error=str(e))
        print('FAILED',item['path'],str(e),flush=True)
    report.append(entry)
(DOC/'acquisition-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Index the existing original disk documentation by all known origins.
manifest=json.loads((ROOT/'catalog'/'manifest.json').read_text(encoding='utf-8'))
rows=['stored\torigin\tpath\tsize\tsha256']
for r in manifest['records']:
    if r['kind']=='doc':
        rows.append('\t'.join(str(r[k]).replace('\t',' ').replace('\n',' ') for k in ('stored','origin','path','size','sha256')))
(DOC/'disk-documentation.tsv').write_text('\n'.join(rows)+'\n',encoding='utf-8')
print('Downloaded or verified:',sum(x['status']=='verified' for x in report),'/',len(report))
