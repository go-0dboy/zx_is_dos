#!/usr/bin/env python3
"""Build a browseable copy of a known disk from verified archival files."""
from pathlib import Path, PurePosixPath
import json, hashlib, collections, re, shutil
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'library/distributions/Classic-Disk03'
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def hash(b):return hashlib.sha256(b).hexdigest()
def main():
    m=load('catalog/manifest.json')
    objects={x['sha256']:'catalog/'+x['stored'] for x in m['records']}
    objects.update({x['sha256']:x['stored'] for x in load('documentation/processed/inventory.json')})
    for x in load('research/kernel/recovered-roms/manifest.json'):objects[x['sha256']]=x['stored']
    p=ROOT/'archive/recovered/manifest.json'
    if p.exists():
        objects.update({x['sha256']:x['stored'] for x in json.loads(p.read_text())['objects']})
    rows=[r for r in m['all_files'] if r['origin']=='isdos_Ilyasov_old.zip::3.TD0']
    assert len(rows)==261
    # Retain exact original paths in manifest; disambiguate case collisions for macOS/Windows.
    if (OUT/'files').exists():shutil.rmtree(OUT/'files')
    used=set();counts=collections.Counter();result=[]
    for r in rows:
        rel=PurePosixPath(r['path'])
        assert not rel.is_absolute() and '..' not in rel.parts
        path=str(rel);j=2
        while path.casefold() in used:
            path=str(rel.parent/(rel.stem+'~variant-'+str(j)+rel.suffix));j+=1
        used.add(path.casefold())
        entry={k:r[k] for k in ('path','size','sha256','entry','extents')}
        entry['stored']=None
        if r['sha256'] in objects:
            b=(ROOT/objects[r['sha256']]).read_bytes()
            assert len(b)==r['size'] and hash(b)==r['sha256']
            dest=OUT/'files'/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
            entry['stored']='files/'+path;counts['available']+=1
        else:counts['missing']+=1
        result.append(entry)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    from urllib.parse import quote
    lines=['# Файлы исходного Disk03','','Всего записей: '+str(len(rows))+'. Доступны байты: '+str(counts['available'])+'. Не сохранены в Git: '+str(counts['missing'])+'.','','| Исходный путь | Байт | Оригинал |','|---|---:|---|']
    for e in result:
        link='[файл]('+quote(e['stored'],safe='/.-_')+')' if e['stored'] else 'не загружен'
        lines.append('| '+e['path'].replace('|','\\|')+' | '+str(e['size'])+' | '+link+' |')
    (OUT/'contents.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (OUT/'summary.json').write_text(json.dumps({'entries':len(rows),'available':counts['available'],'missing':counts['missing']},indent=2)+'\n')
    print(counts)
if __name__=='__main__':main()
