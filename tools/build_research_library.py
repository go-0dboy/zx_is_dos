#!/usr/bin/env python3
"""Build a human-readable library from existing verified archival objects.
Never change original files or infer version/meaning from a filename alone.
"""
from pathlib import Path
from collections import defaultdict, Counter
import csv, hashlib, json, os, re, shutil, tempfile, zipfile
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'library'
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def name(s):return re.sub(r'[\\/:*?"<>|\x00-\x1f]','_',s).strip(' .')[:120] or '_unnamed'
def basename(s):return s.replace('\\','/').rsplit('/',1)[-1]
def link(p,q,label):
    rel=os.path.relpath(q,p.parent).replace(os.sep,'/')
    return '['+label.replace('[','(').replace(']',')')+']('+quote(rel,safe='/.-_')+')'
def verify(p,digest):
    b=p.read_bytes()
    if sha(b)!=digest:raise ValueError('SHA mismatch '+str(p))
    return b
def copy(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.read_bytes()==b
def clean(s):return str(s).replace('|','\\|').replace('\r',' ').replace('\n',' ')
def origin_label(s):
    if '::3.TD0::' in s:return 'Disk03-Classic'
    if 'isdos-classisc-demo-src' in s:return 'Classic-demo-sources'
    if 'isdos-classic-demo-util' in s:return 'Classic-demo-utils'
    if 'tas_541_090evo' in s:return 'TASiS-541-Evo'
    if 'tas_541_200atm' in s:return 'TASiS-541-ATM'
    if 'tasis540' in s.lower() or 't540_104' in s:return 'TASiS-540'
    if 'ch51_101' in s:return 'Chic-501'
    m=re.search(r'::(\d+B?\.TD0)::',s,re.I)
    if m:return 'Ilyasov-'+m.group(1).replace('.TD0','')
    m=re.search(r'Stuff Collection (\d+)',s)
    if m:return 'Stuff-'+m.group(1)
    m=re.search(r'Part (\d) of 3',s)
    if m:return 'Info-'+m.group(1)
    if 'ISDBASE1' in s:return 'ISDBASE1'
    if s.startswith(('books/','api/','zxbyte/','nedopc/','drivers/','tools/')):return name(s.split('::')[0].split('/')[-1].rsplit('.',1)[0])
    return 'archive'
# Only source-checked descriptions; unknown file names are not assigned invented functionality.
PROGRAMS={
 'mkdir':('Создание подкаталогов','Утилита создаёт каталоги в интерактивном режиме или из командных файлов. Справка Classic описывает ключи /p, /h, /c, /s и /f; последний отключает flush. Исходник резидента вызывает #23 crfil, затем #06 и #28 для работы с дескриптором; #22 в изученном ядре — RET.','03c639d1','mkdir.hlp',['mkdir.asm','mkdir.com','mkdir.res']),
 'filecopy':('Копирование файлов и каталогов','Копирует отдельные или отмеченные файлы, а также каталог с подкаталогами. В справке Classic описано окно пути назначения и опции смены диска, перезаписи и буфера. Есть исходники отдельных процедур чтения и записи.','1a059d3a','filecopy.hlp',['filecopy.com','filecopy.asm','fc_recd.asm','fc_wecd.asm','fc_subr.asm','fc_vars.asm','fc_intro.asm']),
 'delete':('Удаление файлов и каталогов','Работает интерактивно и из командной строки/BAT. В оригинальной справке указан типичный вызов по клавише 8 через extkey.txt. Операция разрушительная: для исследования использовать копии образов.','6a282a55','delete.hlp',['delete.com','delete.asm','delete1.asm']),
 'rename':('Переименование файлов и каталогов','Открывает окно редактирования имени текущего файла или каталога; в описанной конфигурации вызывается клавишей 6.','f381e382','rename.hlp',['rename.com','rename.asm']),
 'flush':('Управление дисковым кэшем','Управляет сбросом изменённых блоков на текущем устройстве. Справка Classic различает режимы Auto Flush. Не считать ускорение с отключённым сбросом безопасным при выключении питания.','89960c4c','flush.hlp',['flush.com','flush.asm']),
 'ide_tune':('Настройка IDE-драйвера','Руководство Disk03 описывает геометрию CHS и размещение восьми логических устройств. Для ide+3sby также описана настройка Standby. Это историческая утилита: не переносить параметры CHS на новый LBA-драйвер без проверки.','4b009082','ide_tune.hlp',['ide_tune.com','ide_tune.asm']),
 'as':('Ассемблер iS-DOS','Оригинальная справка описывает ключи трансляции и формирования листинга, в том числе для версии 1.00. Версии и условия использования устанавливаются отдельно.','8c96f4ad','as.hlp',['as.com','assm.com','rst.asm','rst.as']),
 'link':('Компоновщик iS-DOS','Справка link.com описывает компоновку объектных модулей, адрес загрузки через /a и формирование листинга; расширение выходного файла следует выбирать по типу модуля.','982cc5a5','link.hlp',['link.com','rst.asm','rst.as']),
 'unispack':('Распаковщик IPC','Извлекает файлы архиватора ispack. Руководство Chic описывает путь к архиву и каталог назначения, использование текущего файла под курсором и альтернативной панели. Совместимость с конкретной редакцией проверять отдельно.','15926875','unispack.hlp',['unispack.com','ispack.com','ispack.hlp']),
 'hdd_boot':('Загрузчик HDD','В ZXByte hddboot.zip имеются исходный ASM, COD, PDF и HLP. Совместимость с ROM Pentagon и побайтовая контрольная сборка ещё не проверены.',None,None,['HDD_BOOT.ASM','HDD_BOOT.COD','HDD_BOOT.HLP']),
 'is_dos':('Ядро операционной системы','SYS содержит сохранённое верхнее системное состояние; Chic/TASiS дополнительно используют нижнюю системную страницу ROM. Disk03 — основной эталон Classic. Полные авторские исходники ядра не найдены.',None,None,['is_dos.sys','is_dos.rom','rst.asm','rst.as']),
 "con":("Подключение системного образа","Транзитная программа подключает копию is_dos.sys к указанному устройству; файл предварительно должен находиться на этом устройстве. Не путать с установкой загрузчика HDD.","4a2cd6a2","con.hlp",["con.com","is_dos.sys"]),
 "uni_con":("Подготовка HDD к загрузке","По справке Леонтьева 1998 года, находит SYS, ROM, uni_boot.sys и драйвер HDD, записывает сведения в нулевой блок устройства. Требует совместимого загрузчика в ПЗУ. Исторический сценарий KAY, не проверен на Pentagon.","f37f11fe","uni_con.hlp",["uni_con.com","uni_Clas.sys","uni_Chic.sys","hdd_boot.asm"]),
 "format":("Форматирование и проверка дискет","FORMAT.COM создаёт файловую структуру iS-DOS на дискете и проверяет читаемость. Разрушительная операция; только на копии образа или пустом носителе.","d599bde2","format.hlp",["format.com"]),
 "set":("Установка системных модулей","SET.COM устанавливает уровни ОС, драйверы и резидентные задачи, а также удаляет установленные модули. Вызывается из монитора или BAT; смысл имени зависит от ключа.","15d78c66","set.hlp",["set.com","set.res"]),
 "menu":("Вертикальное пользовательское меню","Позволяет организовать пользовательские меню оболочки, быстрые переходы и запуск редко используемых программ. Не путать с ошибочно склеенной справкой из Disk03.","558e1be9","menu.hlp",["menu.com","menu.txt","gmen.com"]),
 "mon":("Монитор командной строки","MON.COM принимает строку с именем программы, путём и параметрами. MON.RES — отдельная резидентная версия; в Disk03 m вызывает @mon, M — UTIL\\\\mon.","d0af3eff","mon.hlp",["mon.com","mon.res","mon+.res"]),
 "tree":("Переход по дереву каталогов","TREE.COM читает treecat.txt из корня текущего устройства и отображает структуру на панели. Файл формируется TREECAT.COM; это отдельный индекс, а не само дерево файловой системы.","1a036b72","tree.hlp",["tree.com","treecat.com","treecat.txt"]),
 "date":("Установка текущей даты","Интерактивная утилита показывает дату и день недели в окне. Не следует считать работу с RTC подтверждённой для всех вариантов.","e5f062d2","date.hlp",["date.com","date+3.res"]),
 "fileshow":("Карта размещения файлов","Отображает занятые и свободные области устройства, а также расположение файла или группы отмеченных файлов; полезно при изучении сегментации.","ae8bf181","fileshow.hlp",["fileshow.com"]),
 "cache":("Изменение размера кэша","Справка из каталога исходников описывает изменение размера кэш-диска и использование cache.as как примера командной строки. Оригинальные версии справки могут описывать разные сценарии.","6230f68c","cache.hlp",["cache.com","cache.asm","cache.as","rcache.asm"]),
 "copy":("Командное копирование и перенос","Транзитная программа принимает источник и назначение, поддерживает ключ переноса /M. Следует отличать от интерактивной FILECOPY.","bf79a9be","copy.hlp",["copy.com","copy25.com"]),
 "move":("Перемещение внутри устройства","Переносит файл или отмеченные файлы в другой каталог того же устройства; для двух устройств справка рекомендует FILECOPY.","83f54741","move.hlp",["move.com"]),
 "editor":("Запуск текстового редактора","EDITOR.COM запускает редактор из оболочки, выбирая режим по типу файла. В исходной конфигурации Disk03 привязан к клавише 4.","e28d106d","editor.hlp",["editor.com"]),
 "image":("Запись образа на устройство","IMAGE.COM переносит содержимое файла-образа на блочное устройство. Не запускать на рабочем накопителе без проверки назначения.","cc7fb978","image.hlp",["image.com","sv_image.com"]),
 "ispack":("Упаковка файлов IPC","В TASiS архиватор поддерживает упаковку отдельного файла и отмеченной группы. Расширение IPC; формат ещё не восстановлен.","24b51a04","ispack.hlp",["ispack.com","unispack.com"]),
 "dev":("Связывание устройств с драйвером","DEV.COM подключает логические устройства к установленному блочному драйверу или отсоединяет их. Полезно при установке HDD-драйвера; аппаратная совместимость отдельно.","ea1334f4","dev.hlp",["dev.com"]),
 "sort":("Сортировка каталога","Упорядочивает дескрипторы по именам, расширениям, датам, перемещает описатели подкаталогов к началу; /c включает сортировку подкаталогов.","d9ca29e0","sort.hlp",["sort.com"]),
 "mark":("Отметка файлов по маске","MARK.COM отмечает файлы по маске, может вызываться из extkey.txt; в Disk03 назначена точка.","ba7bc6a2","mark.hlp",["mark.com"]),
 "ren":("Изменение атрибутов","REN.RES выполняет изменение имени и атрибутов защиты/видимости файлов и каталогов, вызывается универсальной обслуживающей программой. Отличать от RENAME.COM.","71c93375","ren.hlp",["ren.res","ren.bat","univ.res","scan.res"]),
}
SUSPECT={'11d893ec61fac1b93ea6c835aba3900bc6db4a036894381de20c6ec7107ff05d':'MKDIR.HLP начинается с описания меню; не использовать как основное руководство.',
'32/326188cf575b4c7489beef8f7cc80166c731e7ef01bb87f5a8ea791114d1b8bb':'FLUSH.HLP начинается с EXTView; возможны склеенные тексты.',
'5c15a408bc7a8b3254b9244fb4eae5bf8721648b85067aa14eda4e14e53d437f':'MENU.HLP начинается с фрагмента справки об оболочке.'}
SUSPECT={k.split('/')[-1]:v for k,v in SUSPECT.items()}
MANUALS=[
 ('users','01-iS-DOS-1.0','books/ISDOS_RP_1.ZIP','Руководство пользователя iS-DOS 1.0'),
 ('users','02-user-manual','books/ISDOSPOL.ZIP','Руководство пользователя'),
 ('users','03-first-acquaintance','books/ISDOS1.ZIP','В. А. Елисеев — iS-DOS: первое знакомство (1995)'),
 ('programming','01-programmers-manual','books/ISDOSPRG.ZIP','Программирование в среде iS-DOS'),
 ('system-api','01-classic-restarts','api/ISD_REST.ZIP','Рестарты iS-DOS, приложения, процедуры и листинги'),
 ('system-api','02-tasis-restarts','api/is-dos-tasis_docs.zip','Рестарты, графика, TASiS, Vega и EX'),
 ('system-api','03-zxbyte-restarts','zxbyte/restarts.zip','Справочные PDF по рестартам и приложениям'),
 ('hardware','01-hdd-boot','zxbyte/hddboot.zip','HDD BOOT: документация, исходник и бинарник'),
]
def main():
    old=load('catalog/manifest.json')
    processed=load('documentation/processed/inventory.json')
    texts=load('documentation/processed/text-index.json')
    acquisitions=load('documentation/acquisition-report.json')
    tmap={r['sha256']:r for r in texts}
    objects={r['sha256']:'catalog/'+r['stored'] for r in old['records']}
    objects.update({r['sha256']:r['stored'] for r in processed})
    for r in load('research/kernel/recovered-roms/manifest.json'):objects[r['sha256']]=r['stored']
    recovery=ROOT/'archive/recovered/manifest.json'
    if recovery.exists():
        for r in json.loads(recovery.read_text(encoding='utf-8'))['objects']:
            objects[r['sha256']]=r['stored']
    # Preserve all observed names, even when original bytes were never archived.
    groups=defaultdict(lambda:defaultdict(set))
    display=defaultdict(set)
    def record(n,d,origin):
        n=basename(n);k=n.casefold()
        if not n:return
        groups[k][d].add(origin);display[k].add(n)
    for r in old['all_files']:record(r['path'],r['sha256'],r['origin']+'::'+r['path'])
    for r in processed:record(r['name'],r['sha256'],r['origin'])
    pub=[]
    # Construct only managed directories; existing guides outside these are not removed.
    for d in ('files','programs','manuals','publications'):
        if (OUT/d).exists():shutil.rmtree(OUT/d)
    # Copy original ZIPs by meaningful source/filename, and extract standalone manual members.
    manual_map={p:(cat,folder,title) for cat,folder,p,title in MANUALS}
    proc_by_origin={r['origin']:r for r in processed}
    for a in acquisitions:
        if a['status']!='verified':continue
        rel=Path(a['path']);src=ROOT/'documentation/originals'/rel
        raw=verify(src,a['sha256'])
        folder=OUT/'publications'/rel.parent/name(rel.stem)
        dest=folder/rel.name;copy(dest,raw)
        rd=folder/'README.md'
        lines=['# '+a['title'],'','Оригинальный архив: '+link(rd,dest,rel.name),'','Источник: '+a['source'],'','SHA-256: '+a['sha256'],'','## Состав архива','','| Имя в ZIP | Байт |','|---|---:|']
        with zipfile.ZipFile(src) as z:
            assert z.testzip() is None
            for i in z.infolist():
                if i.is_dir():continue
                lines.append('| '+clean(i.filename)+' | '+str(i.file_size)+' |')
                if a['path'] not in manual_map:continue
                cat,mfolder,title=manual_map[a['path']]
                mf=OUT/'manuals'/cat/mfolder; mf.mkdir(parents=True,exist_ok=True)
                payload=z.read(i);d=sha(payload)
                row=proc_by_origin.get(a['path']+'::'+i.filename)
                original_name=basename(row['name']) if row else basename(i.filename)
                if a['path']=='zxbyte/restarts.zip':
                    original_name=('Приложения.pdf' if i.filename.startswith('Å') else 'Рестарты.pdf')
                dest2=mf/name(original_name)
                if dest2.exists() and dest2.read_bytes()!=payload:raise ValueError('manual filename collision '+str(dest2))
                copy(dest2,payload)
                record(original_name,d,a['path']+'::'+i.filename)
                # Additional original objects are now stored under their readable names.
                objects.setdefault(d,dest2.relative_to(ROOT).as_posix())
                t=tmap.get(d)
                if t and t.get('status')=='converted':
                    tp=mf/(dest2.name+'.utf8.txt')
                    copy(tp,(ROOT/t['text']).read_bytes())
            write(rd,'\n'.join(lines)+'\n')
        pub.append((a,rd))
    manual_index=['# Полные руководства и технические документы','','Здесь находятся сами оригинальные документы (DOC, PDF, DjVu, TXT, ASM), а не фрагменты или внешние ссылки. UTF-8 — машинная производная, форматирование и полнота требуют сверки с оригиналом.','','| Раздел | Документ |','|---|---|']
    for cat,folder,package,title in MANUALS:
        mf=OUT/'manuals'/cat/folder;rd=mf/'README.md'
        if not mf.exists():continue
        a=next(x for x in acquisitions if x['path']==package)
        files=sorted(p for p in mf.iterdir() if p.is_file())
        lines=['# '+title,'','Оригинальный комплект: '+link(rd,OUT/'publications'/Path(package).parent/name(Path(package).stem)/Path(package).name,'ZIP'),'','## Файлы','','| Файл | Статус |','|---|---|']
        for f in files:
            status='машинная UTF-8 копия, сверять с оригиналом' if f.name.endswith('.utf8.txt') else 'оригинальные байты'
            if f.suffix.lower()=='.djvu':status+='; текстовый слой не найден ранее'
            lines.append('| '+link(rd,f,f.name)+' | '+status+' |')
        write(rd,'\n'.join(lines)+'\n')
        manual_index.append('| '+cat+' | '+link(OUT/'manuals/README.md',rd,title)+' |')
    write(OUT/'manuals/README.md','\n'.join(manual_index)+'\n')
    pidx=['# Оригинальные публикации и пакеты','','Все перечисленные ZIP лежат в репозитории. Выпуски журналов могут содержать материалы не только про iS-DOS; SCL/TRD ещё не преобразованы в статьи.','','| Раздел | Пакет | Байт |','|---|---|---:|']
    for a,rd in pub:pidx.append('| '+clean(str(Path(a['path']).parent))+' | '+link(OUT/'publications/README.md',rd,a['title'])+' | '+str(a['size'])+' |')
    write(OUT/'publications/README.md','\n'.join(pidx)+'\n')
    # One folder per actual filename, case-insensitive; variants not falsely called releases.
    buckets=defaultdict(list); paths={};stats=Counter(); bad=[]
    for k,variants in sorted(groups.items()):
        bucket=k[0].upper() if k[0].isascii() and k[0].isalnum() else 'other'
        folder=OUT/'files'/bucket/name(k)
        if folder in paths.values():raise ValueError('sanitized name collision '+k)
        paths[k]=folder
        rd=folder/'README.md'
        ext=Path(k).suffix.lower()
        typ={'.com':'транзитная программа (по расширению)','.res':'резидент/модуль (по расширению)','.sys':'системный файл (по расширению)','.rom':'образ системной страницы/ROM (по расширению)','.blk':'блочный драйвер (по расширению)','.asm':'ассемблерный текст (по расширению)','.as':'ассемблерный текст (по расширению)','.hlp':'справка (по расширению)','.txt':'текстовый файл (по расширению)','.doc':'документ (по расширению)','.bat':'командный файл (по расширению)','.obj':'объектный модуль (по расширению)','.ipc':'упакованный файл (по расширению)'}.get(ext,'назначение не установлено')
        lines=['# '+k,'','Тип: '+typ+'.','Имена в источниках: '+', '.join(sorted(display[k]))+'.','', 'Одинаковое имя не доказывает одинаковое назначение или совместимость. Варианты сгруппированы по SHA-256, не по предполагаемым версиям.','']
        if Path(k).stem in PROGRAMS:lines+=[PROGRAMS[Path(k).stem][0]+'. '+PROGRAMS[Path(k).stem][1],'','Карточка программы: '+link(rd,OUT/'programs'/Path(k).stem/'README.md',Path(k).stem),'']
        lines+=['## Варианты','','| № | Оригинал | Размер | Текст / состояние |','|---|---|---:|---|']
        details=[];available=0
        order=sorted(variants,key=lambda d:(not any('::3.TD0::' in o for o in variants[d]),sorted(variants[d])[0],d))
        for index,d in enumerate(order,1):
            origins=sorted(variants[d]);tag=origin_label(next((o for o in origins if '::3.TD0::' in o),origins[0]));f=folder/('variant-%02d-%s'%(index,tag))/name(k)
            if d in objects:
                payload=verify(ROOT/objects[d],d);copy(f,payload);available+=1;stats['stored_file_variants']+=1
                orig=link(rd,f,f.name);size=str(len(payload))
            else:
                orig='нет сохранённых байтов';size='—';stats['missing_file_variants']+=1
            tr=tmap.get(d)
            if d in SUSPECT:status='сомнительный текст; см. замечание ниже';bad.append((k,d,SUSPECT[d]))
            elif tr and tr.get('status')=='converted':status=link(rd,ROOT/tr['text'],'машинный текст, не вычитан')
            elif tr:status=tr['status']
            else:status='не исследовано'
            lines.append(f'| {index} | {orig} | {size} | {status} |')
            details+=['','### Вариант '+str(index)+' — '+tag,'','SHA-256: '+d,'']
            if d in SUSPECT:details+=['**Замечание:** '+SUSPECT[d],'']
            details+=['Происхождение:']+['- '+o.replace('\n',' ') for o in origins]
        write(rd,'\n'.join(lines+details)+'\n')
        buckets[bucket].append((k,rd,len(variants),available))
        stats['filenames']+=1
        stats['names_with_bytes']+=bool(available)
    fi=['# Указатель файлов по имени','','Не каталог хешей. В каждой папке — сведения о файле, доступные оригинальные варианты и происхождение. Одинаковые имена из разных дистрибутивов не смешиваются. Отсутствие байтов помечено явно.','','| Буква | Имен |','|---|---:|']
    for bucket,rows in sorted(buckets.items()):
        rd=OUT/'files'/bucket/'README.md'
        lines=['# '+bucket,'','| Имя | Вариантов | Сохранено |','|---|---:|---:|']
        for k,r,n,a in rows:lines.append('| '+link(rd,r,k)+' | '+str(n)+' | '+str(a)+' |')
        write(rd,'\n'.join(lines)+'\n');fi.append('| '+link(OUT/'files/README.md',rd,bucket)+' | '+str(len(rows))+' |')
    write(OUT/'files/README.md','\n'.join(fi)+'\n')
    # Human-selected program cards; complete help copy only from identified relevant variant.
    pi=['# Карточки программ и компонентов','','Это первый вручную отобранный набор. Прочие файлы доступны по имени, но их назначение ещё не исследовано.','','| Компонент | Назначение |','|---|---|']
    for stem,(title,desc,prefix,helpname,related) in PROGRAMS.items():
        folder=OUT/'programs'/stem;rd=folder/'README.md'
        lines=['# '+stem+' — '+title,'',desc,'','## Руководство']
        if prefix:
            matches=[t for d,t in tmap.items() if d.startswith(prefix)]
            assert len(matches)==1 and matches[0]['status']=='converted'
            t=matches[0];d=t['sha256'];assert d not in SUSPECT
            dest=folder/(helpname+'.utf8.txt');copy(dest,(ROOT/t['text']).read_bytes())
            orig=folder/helpname;copy(orig,verify(ROOT/objects[d],d))
            lines+=['',link(rd,dest,'Полный извлечённый текст справки')+' · '+link(rd,orig,'оригинальный файл'),'','Источник: '+t['origins'][0],'','Вступление справки сверено с назначением; весь текст не вычитан.']
        else:
            lines+=['','См. полные материалы в библиотеке и перечисленные файлы.']
        lines+=['','## Файлы и исходники','']
        keys=sorted(set([x.casefold() for x in related]+[k for k in paths if Path(k).stem==stem]))
        for k in keys:
            if k in paths:lines.append('- '+link(rd,paths[k]/'README.md',k))
        if stem=='hdd_boot':lines+=['','Полный комплект: '+link(rd,OUT/'manuals/hardware/01-hdd-boot/README.md','HDD BOOT')]
        if stem=='is_dos':lines+=['','Исследование: '+link(rd,ROOT/'research/kernel/README.md','конфигурация и таблицы ядра')]
        write(rd,'\n'.join(lines)+'\n');pi.append('| '+link(OUT/'programs/README.md',rd,stem)+' | '+title+' |')
    write(OUT/'programs/README.md','\n'.join(pi)+'\n')
    write(OUT/'quality-notes.md','# Качество и пробелы\n\nНеоднозначные документы не рекомендуются в карточках программ. Сами оригиналы сохранены.\n\n'+'\n'.join('- '+k+': '+v+' (SHA-256 '+d+')' for k,d,v in bad)+'\n\nДругие машинные тексты не вычитаны. Отсутствующие варианты — известные записи из первоначального manifest, для которых байты не включены в старый архив. Новые 42 пакета полностью сохранены ZIP; только выбранные самостоятельные руководства дополнительно извлечены. Журнальные SCL/TRD, IPC, HDD требуют отдельной обработки.\n')
    stats['publications']=len(pub);stats['manual_collections']=len(MANUALS);stats['program_cards']=len(PROGRAMS)
    write(OUT/'summary.json',json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
    # Verify all generated relative links without relying on GitHub redirects.
    for p in OUT.rglob('README.md'):
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if target.startswith(('http://','https://')):continue
            from urllib.parse import unquote
            assert (p.parent/unquote(target)).exists(),(str(p),target)
    print(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
