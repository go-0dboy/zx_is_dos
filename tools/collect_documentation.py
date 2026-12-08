#!/usr/bin/env python3
"""Archive selected public downloads; do not execute or unpack foreign programs."""
import hashlib, json, pathlib, tempfile, subprocess, zipfile, time

ROOT=pathlib.Path(__file__).resolve().parent.parent
DOC=ROOT/'documentation'
MAX_SIZE=90*1024*1024
items=json.loads((DOC/'acquisition.json').read_text(encoding='utf-8'))
report=[]
previous_path=DOC/'acquisition-report.json'
previous={r['path']:r for r in json.loads(previous_path.read_text(encoding='utf-8')) if r.get('status')=='verified'} if previous_path.exists() else {}
assert len({x['path'] for x in items})==len(items), 'duplicate destination'
for item in items:
    dest=DOC/'originals'/item['path']
    assert dest.resolve().is_relative_to((DOC/'originals').resolve()), 'unsafe destination'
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
        if dest.stat().st_size>MAX_SIZE: raise ValueError('stored archive exceeds size limit')
        raw=dest.read_bytes()
        if item['path'] in previous and hashlib.sha256(raw).hexdigest()!=previous[item['path']]['sha256']:
            raise ValueError('stored archive differs from previously verified SHA-256')
        with zipfile.ZipFile(dest) as z:
            if sum(x.file_size for x in z.infolist())>256*1024*1024: raise ValueError('stored unpacked size exceeds limit')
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
