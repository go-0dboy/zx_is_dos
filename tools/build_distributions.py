#!/usr/bin/env python3
"""Publish original distribution trees, source-checked configuration and comparisons."""
from pathlib import Path, PurePosixPath
from collections import Counter
import hashlib, json, os, shutil, tempfile
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'library/distributions'
SETS=[
 ('Classic-demo-utils','iS-DOS Classic: демонстрационный диск утилит','isdos-classic-demo-util.fdi',373,'old'),
 ('Classic-demo-sources','iS-DOS Classic: демонстрационный диск исходников','isdos-classisc-demo-src.fdi',218,'old'),
 ('Chic-5.01','iS-DOS Chic 5.01, дистрибутив 1.01','distributions/ch51_101.zip::ch51_101.fdi',456,'new'),
 ('TASiS-5.40-ATM','TASiS 5.40 ATM, архив D1.04','TASiS.ver.5.40 D1.04.Russian.rar::tasis540.fdi',483,'old'),
 ('TASiS-5.41-ATM/disk-1','TASiS 5.41 ATM, 2.00.01, диск 1','tas_541_200atm.zip::tasis541_v200_01_atm_disk1.fdi',542,'old'),
 ('TASiS-5.41-ATM/disk-2','TASiS 5.41 ATM, 2.00.01, диск 2','tas_541_200atm.zip::tasis541_v200_01_atm_disk2.fdi',373,'old'),
 ('TASiS-5.41-Evo/disk-1','TASiS 5.41 ZX-Evolution, 0.90.01, диск 1','distributions/tas_541_090evo.zip::tasis541_v090_01_evo_disk1.fdi',539,'new'),
 ('TASiS-5.41-Evo/disk-2','TASiS 5.41 ZX-Evolution, 0.90.01, диск 2','distributions/tas_541_090evo.zip::tasis541_v090_01_evo_disk2.fdi',372,'new'),
]
PURPOSE={'BOOT':'Загрузчики и системные образы','SHELL':'Оболочка и её настройки','UTIL':'Утилиты','SERVICE':'Обслуживание системы и устройств','RES':'Резиденты и системные компоненты','EDIT':'Редактор','PRINT':'Печать','HELP':'Справочные материалы','INSTALL':'Сценарии установки','LIBRARY':'Библиотека дополнительной документации и файлов','MY_PROGS':'Дополнительные приложения','MY_DOCS':'Документы','MY_SOFT':'Дополнительное ПО','MY_GAMES':'Игры','AS':'Инструменты ассемблера','SOURCES':'Исходные тексты','(корень)':'Общие файлы и настройки'}
CONFIG={'autoexec.bat':'Начальная последовательность команд','extent.txt':'Ассоциации расширений с командами','SHELL/extkey.txt':'Назначения клавиш оболочки','SHELL/extview.txt':'Ассоциации просмотра','SHELL/extprint.txt':'Ассоциации печати','start.mnu':'Стартовое меню','INSTALL/ROOT/autoexec.bat':'Начальная последовательность установленной системы','INSTALL/copysys.bat':'Копирование системной части','INSTALL/copylib.bat':'Копирование справочной библиотеки','INSTALL/start.bat':'Вход в установщик'}
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def digest(b):return hashlib.sha256(b).hexdigest()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def dump(p,v):write(p,json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def mdlink(p,q,label):return '['+label.replace('[','(').replace(']',')')+']('+quote(os.path.relpath(q,p.parent).replace(os.sep,'/'),safe='/.-_')+')'
def verify(p,h,size=None):
    b=p.read_bytes()
    if digest(b)!=h or (size is not None and len(b)!=size):raise ValueError('bad original '+str(p))
    return b
def copy(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.read_bytes()==b
def clean(s):return str(s).replace('|','\\|').replace('\n',' ').replace('\r',' ')
def main():
    m=load('catalog/manifest.json');new=load('documentation/processed/inventory.json');t=load('documentation/processed/text-index.json')
    objects={r['sha256']:'catalog/'+r['stored'] for r in m['records']}
    objects.update({r['sha256']:r['stored'] for r in new})
    objects.update({r['sha256']:r['stored'] for r in load('archive/recovered/manifest.json')['objects']})
    texts={r['sha256']:r for r in t if r.get('status')=='converted'}
    summaries=[];maps={}
    for folder,title,origin,count,kind in SETS:
        if kind=='old':
            rows=[dict(path=r['path'],size=r['size'],sha256=r['sha256'],descriptor=r.get('entry'),extents=r.get('extents')) for r in m['all_files'] if r['origin']==origin]
            disk=next(r for r in m['disks'] if r['origin']==origin)
            media_hash=disk['sha256'];errors=disk.get('errors',[])
        else:
            rows=[dict(path=r['name'],size=r['size'],sha256=r['sha256'],descriptor=r.get('directory_entry'),extents=r.get('extents')) for r in new if r['kind']=='disk-file' and r['origin'].startswith(origin+'::')]
            media=[r for r in new if r['origin']==origin and r['kind']=='zip-member']
            assert len(media)==1,origin
            media_hash=media[0]['sha256']
            disk=next(r for r in load('documentation/processed/summary.json')['disk_images'] if r['origin']==origin)
            errors=disk['errors']
        assert len(rows)==count,(origin,len(rows),count)
        assert not errors,(origin,errors)
        target=OUT/folder
        with tempfile.TemporaryDirectory(dir=ROOT) as td:
            stage=Path(td)/'disk';stage.mkdir()
            seen=set();counts=Counter();conf=[];entries=[]
            for r in rows:
                rel=PurePosixPath(r['path'])
                assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in str(rel)
                path=str(rel);i=2
                while path.casefold() in seen:
                    path=str(rel.parent/(rel.stem+'~variant-'+str(i)+rel.suffix));i+=1
                seen.add(path.casefold())
                if path!=r['path']:conf.append({'original':r['path'],'stored':path})
                p=stage/'files'/path
                b=verify(ROOT/objects[r['sha256']],r['sha256'],r['size'])
                copy(p,b)
                counts[rel.parts[0] if len(rel.parts)>1 else '(корень)']+=1
                entries.append(dict(r,stored='files/'+path))
            rd=stage/'README.md'
            lines=['# '+title,'','Источник: '+origin,'','SHA-256 образа: '+media_hash,'',f'Восстановлено {len(entries)} из {count} прочитанных файлов. Каждый проверен по SHA-256 и размеру. Это дерево файлов, не загрузочный образ; пустые каталоги и физические секторы здесь не представлены.','', '## Состав','','| Каталог | Файлов | Назначение |','|---|---:|---|']
            for cat,n in sorted(counts.items()):
                lines.append('| '+clean(cat)+' | '+str(n)+' | '+PURPOSE.get(cat,'Назначение уточняется')+' |')
            lines+=['','[Полная опись](contents.md) · [Инвентарь с дескрипторами](inventory.json)','','## Настройки и сценарии','', 'Оригиналы — точные байты. Машинные тексты приведены для autoexec; прочие BAT/MNU могут содержать смешанные кодировки.']
            for e in entries:
                if e['path'] not in CONFIG:continue
                raw=stage/e['stored'];label=e['path']
                lines+=['','- '+mdlink(rd,raw,label)+' — '+CONFIG[label]+'.']
                if label in ('autoexec.bat','INSTALL/ROOT/autoexec.bat') and e['sha256'] in texts:
                    tr=texts[e['sha256']]
                    b=(ROOT/tr['text']).read_bytes()
                    p=stage/'reading'/label.replace('/','-')
                    copy(p.with_suffix(p.suffix+'.utf8.txt'),b)
                    lines[-1]+=' '+mdlink(rd,p.with_suffix(p.suffix+'.utf8.txt'),'UTF-8 (не вычитан полностью)')
            lines+=['','## Ограничения','','Проверка CRC всех физических секторов не выполнялась. Не запускать BOOT/INSTALL/BAT на рабочем HDD: они рассчитаны на конкретную машину и могут изменять разметку и данные.']
            write(rd,'\n'.join(lines)+'\n')
            contents=stage/'contents.md'
            rowsmd=['# Опись диска','','| Исходный путь | Байт | Оригинал |','|---|---:|---|']
            for e in entries:rowsmd.append('| '+clean(e['path'])+' | '+str(e['size'])+' | '+mdlink(contents,stage/e['stored'],'файл')+' |')
            write(contents,'\n'.join(rowsmd)+'\n')
            dump(stage/'inventory.json',entries)
            result={'folder':folder,'title':title,'origin':origin,'media_sha256':media_hash,'entries':count,'available':len(entries),'directories':dict(counts),'renamed_paths':conf}
            dump(stage/'summary.json',result)
            for e in entries:verify(stage/e['stored'],e['sha256'],e['size'])
            if target.exists():shutil.rmtree(target)
            target.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(stage),str(target))
        maps[folder]={e['path']:e['sha256'] for e in entries}
        summaries.append(result)
    docs=[
      ('Classic-demo-utils','readme.txt','isdos-classic-demo-util.fdi::readme.txt'),
      ('TASiS-5.40-ATM','tasis540.inf','TASiS.ver.5.40 D1.04.Russian.rar::tasis540.inf'),
      ('TASiS-5.41-ATM','readme.txt','distributions/tas_541_090evo.zip::readme.txt'),
      ('TASiS-5.41-ATM','history.txt','distributions/tas_541_090evo.zip::history.txt'),
      ('TASiS-5.41-Evo','readme.txt','distributions/tas_541_090evo.zip::readme.txt'),
      ('TASiS-5.41-Evo','history.txt','distributions/tas_541_090evo.zip::history.txt'),
    ]
    doc_index={}
    for folder,n,origin in docs:
        candidates=[r for r in t if any(o==origin or o.startswith(origin+'::') for o in r['origins'])]
        assert len(candidates)==1,(origin,len(candidates))
        tr=candidates[0];p=OUT/folder/'author-documents'/n
        copy(p,verify(ROOT/objects[tr['sha256']],tr['sha256']))
        copy(p.with_suffix(p.suffix+'.utf8.txt'),(ROOT/tr['text']).read_bytes())
        doc_index.setdefault(folder,[]).append((p,origin))
    for folder,items in doc_index.items():
        p=OUT/folder/'README.md'
        if folder in ('TASiS-5.41-ATM','TASiS-5.41-Evo'):
            platform='ATM-turbo 2+' if folder.endswith('ATM') else 'ZX-Evolution/BaseConf'
            lines=['# TASiS 5.41 — '+platform,'','[Диск 1 — системная часть](disk-1/README.md) · [Диск 2 — дополнительная библиотека](disk-2/README.md)']
        else:lines=[p.read_text(encoding='utf-8').rstrip()]
        lines+=['','## Оригинальная документация автора','','Ниже — полные файлы и их машинные текстовые представления, не пересказ.']
        for original,origin in items:
            lines+=['','- '+mdlink(p,original,original.name)+' · '+mdlink(p,original.with_suffix(original.suffix+'.utf8.txt'),'UTF-8')+' — '+origin]
        write(p,'\n'.join(lines)+'\n')
    pairs=[]
    for i in (1,2):
        a=maps[f'TASiS-5.41-ATM/disk-{i}'];b=maps[f'TASiS-5.41-Evo/disk-{i}']
        common=set(a)&set(b)
        pair={'disk':i,'atm_paths':len(a),'evo_paths':len(b),'same_path_same_hash':sorted(p for p in common if a[p]==b[p]),'same_path_changed_hash':sorted(p for p in common if a[p]!=b[p]),'only_atm':sorted(set(a)-set(b)),'only_evo':sorted(set(b)-set(a))}
        pairs.append(pair)
    dump(OUT/'ATM-Evo-comparison.json',pairs)
    lines=['# TASiS 5.41 ATM и Evo — сравнение комплектов','','Сравнение по точному исходному пути и SHA-256; перенос или переименование не считается изменением алгоритма.','', '| Диск | Совпадают путь и байты | Путь тот же, байты различны | Только ATM | Только Evo |','|---|---:|---:|---:|---:|']
    for p in pairs:lines.append('| '+str(p['disk'])+' | '+' | '.join(str(len(p[k])) for k in ('same_path_same_hash','same_path_changed_hash','only_atm','only_evo'))+' |')
    for p in pairs:
        lines+=['','## Диск '+str(p['disk'])]
        for k,title in [('same_path_changed_hash','Различающиеся файлы'),('only_atm','Только ATM'),('only_evo','Только Evo')]:
            lines+=['','### '+title,'']+['- '+n for n in p[k]]
    write(OUT/'ATM-Evo-comparison.md','\n'.join(lines)+'\n')
    dump(OUT/'summary.json',{'additional_disks':len(summaries),'entries':sum(s['entries'] for s in summaries),'available':sum(s['available'] for s in summaries),'disks':summaries})
    print(json.dumps({'disks':len(summaries),'entries':sum(s['entries'] for s in summaries),'comparison':[{k:len(v) if isinstance(v,list) else v for k,v in p.items()} for p in pairs]},ensure_ascii=False))
if __name__=='__main__':main()
