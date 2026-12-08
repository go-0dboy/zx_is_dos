#!/usr/bin/env python3
"""Read-only iS-DOS source inventory; supports supplied FDI, uncompressed TD0, ZIP, RAR (libarchive)."""
import argparse, collections, ctypes as C, ctypes.util, hashlib, io, json, pathlib, re, struct, zipfile
B=256
SECTORS=(1,2,3,4,9)
SOURCE_EXT={'asm','as','mac','inc','src','equ','a80','z80','s','pas','c','h','for','fth'}
BUILD_EXT={'bat','lnk','lib','obj','rel','sym','lst','map','def','mak','prj','mnu','a+s'}
DOC_EXT={'txt','doc','inf','hlp','man','me','nfo'}

def sha(b): return hashlib.sha256(b).hexdigest()
def u16(b,o): return int.from_bytes(b[o:o+2],'little')
def require(c,m):
    if not c: raise ValueError(m)
def fdi(b):
    require(b[:3]==b'FDI','not FDI')
    _,_,c,h,_,o,x=struct.unpack_from('<3sB5H',b); pos=14+x; tracks={}
    for t in range(c*h):
        off,_,n=struct.unpack_from('<IHB',b,pos); pos+=7; ss={}
        for _ in range(n):
            cy,hd,s,z,flag,rel=struct.unpack_from('<5BH',b,pos);pos+=7
            if s not in SECTORS or z!=3: continue
            data=b[o+off+rel:o+off+rel+1024];require(len(data)==1024,'truncated FDI sector');require(s not in ss,'duplicate FDI sector');ss[s]=data
        if ss: tracks[t//h,t%h]=ss
    return flatten(tracks)

def flatten(tracks):
    out=bytearray();missing=set()
    # Preserve physical offsets even when a sector is absent. Never return a file that overlaps a hole.
    for t in range(max((t for t,h in tracks),default=-1)+1):
        for h in range(2):
            ss=tracks.get((t,h),{})
            for sec in SECTORS:
                if sec not in ss:missing.update(range(len(out)//B,len(out)//B+4))
                out.extend(ss.get(sec,bytes(1024)))
    return bytes(out),missing

def td0(b):
    require(b[:2]==b'TD','compressed or invalid TD0 unsupported');pos=12
    if b[7]&128: pos+=10+u16(b,pos+2)
    tracks={}
    while pos<len(b):
        n=b[pos];pos+=1
        if n==255: break
        t,h,crc=b[pos:pos+3];pos+=3;ss={}
        for _ in range(n):
            cy,hd,s,z,ctrl,crc=b[pos:pos+6];pos+=6;size=128<<z
            if ctrl&0x30: continue
            l=u16(b,pos);pos+=2;d=b[pos:pos+l];pos+=l;typ=d[0];d=d[1:]
            if typ==0: data=d
            elif typ==1: data=d[2:4]*u16(d,0)
            elif typ==2:
                data=bytearray();j=0
                while j<len(d):
                    a,c=d[j:j+2];j+=2;k=(1<<a) if a else c;data.extend(d[j:j+k]*(c if a else 1));j+=k
                data=bytes(data)
            else: raise ValueError('unknown TD0 encoding')
            require(len(data)==size,'TD0 sector length mismatch')
            if s in SECTORS and z==3:
                require(s not in ss,'duplicate TD0 sector');ss[s]=data
        if ss: tracks[t,h&1]=ss
    return flatten(tracks)

def rar(b):
    name=ctypes.util.find_library('archive');require(name,'libarchive required for RAR')
    a=C.CDLL(name)
    for n,args,rest in [('archive_read_new',[],C.c_void_p),('archive_read_support_filter_all',[C.c_void_p],C.c_int),('archive_read_support_format_all',[C.c_void_p],C.c_int),('archive_read_open_memory',[C.c_void_p,C.c_void_p,C.c_size_t],C.c_int),('archive_read_next_header',[C.c_void_p,C.POINTER(C.c_void_p)],C.c_int),('archive_entry_pathname',[C.c_void_p],C.c_char_p),('archive_read_data',[C.c_void_p,C.c_void_p,C.c_size_t],C.c_ssize_t),('archive_read_free',[C.c_void_p],C.c_int)]:
        f=getattr(a,n);f.argtypes=args;f.restype=rest
    h=a.archive_read_new();buf=C.create_string_buffer(b);a.archive_read_support_filter_all(h);a.archive_read_support_format_all(h)
    try:
        require(a.archive_read_open_memory(h,buf,len(b))==0,'RAR open failed');e=C.c_void_p();chunk=C.create_string_buffer(65536)
        while True:
            rc=a.archive_read_next_header(h,C.byref(e))
            if rc==1:break
            require(rc>=-20,'RAR header failed');n=a.archive_entry_pathname(e).decode('utf-8','replace');d=bytearray()
            while True:
                k=a.archive_read_data(h,chunk,len(chunk));require(k>=0,'RAR data failed')
                if k==0:break
                d.extend(chunk.raw[:k])
            if not n.endswith('/') and d:yield n,bytes(d)
    finally:a.archive_read_free(h)

def component(raw):
    return raw.rstrip(b' \x00').decode('cp866').replace('/','%2F').replace('\\','%5C')

def tree(b,errors,missing=frozenset()):
    require(b[10:13]==b'DSK' or b[13:16]==b'DSK','no iS-DOS signature');root=u16(b,20);limit=min(len(b)//B,u16(b,18));require(0<root<limit,'bad root')
    def blocks(start,count):
        require(start>0 and count>=0 and start+count<=limit,f'out of range {start}+{count}, limit {limit}')
        require(not any(i in missing for i in range(start,start+count)),f'missing physical sector in {start}+{count}')
        return b[start*B:(start+count)*B]
    def get(e,isdirectory):
        attr=e[11];start=u16(e,17);size=u16(e,14) if isdirectory else int.from_bytes(e[14:17],'little');count=(size+B-1)//B
        if not count:return b'',[]
        if attr&0x40: extents=[(start,count)]
        else:
            tab=blocks(start,1);n=tab[0];require(1<=n<=85,'bad segment count');extents=[(u16(tab,1+3*i),tab[3+3*i]) for i in range(n)]
            require(sum(c for _,c in extents)>=count,f'segment size mismatch {sum(c for _,c in extents)} < {count}')
            # Allocated capacity can exceed logical size; only read occupied logical blocks.
            used=[];remaining=count
            for s,c in extents:
                if not remaining:break
                take=min(c,remaining);used.append((s,take));remaining-=take
            extents=used
        require(all(c>0 for _,c in extents),'empty segment');data=b''.join(blocks(s,c) for s,c in extents);return data[:size],extents
    visited=set()
    def walk(e,path):
        first=u16(e,19);own=blocks(first,1)[:32]
        require(own[:11]==e[:11] and own[11]&0x20 and u16(own,17)==u16(e,17),f'directory self entry mismatch at {path}')
        data,ex=get(own,True);key=tuple(ex);require(key not in visited,'directory cycle');visited.add(key)
        require(data[:32]==own and len(data)%32==0,f'invalid directory size at {path}')
        for i in range(32,len(data),32):
            ent=data[i:i+32];attr=ent[11]
            if ent[0] in (0,0xff) or attr==0xff or not attr&1:continue
            name=component(ent[:8]);ext=component(ent[8:11]);name+=('.'+ext if ext else '');p=path+[name]
            try:
                require(name not in ('','.','..') and not any(ord(ch)<32 for ch in name),'invalid name')
                if attr&0x20:yield from walk(ent,p)
                else:
                    payload,extents=get(ent,False);yield '/'.join(p),payload,ent.hex(),extents
            except (ValueError,IndexError) as err:errors.append({'path':'/'.join(p),'error':str(err)})
    e=b[root*B:root*B+32];require(e[:2]==b'\xff.','invalid root self entry');yield from walk(e,[])

def run(input_dir,out):
    records=[];disks=[];archives=[];problems=[];allfiles=[];seen={};out.mkdir(parents=True,exist_ok=True)
    def save(origin,path,data,entry=None,extents=None):
        ext=path.rsplit('.',1)[-1].lower() if '.' in path else '';kind='source' if ext in SOURCE_EXT else 'build' if ext in BUILD_EXT else 'doc' if ext in DOC_EXT else 'candidate' if ext in ('bas','bak') else 'container' if ext in ('zip','rar','ipc','ips','pac','arx','scl') else 'reference' if ext in ('sys','blk') or path.rsplit('/',1)[-1].lower() in ('as.com','link.com','calc.com','make.com','assm.com') else 'other'
        digest=sha(data);r={'origin':origin,'path':path,'size':len(data),'sha256':digest,'kind':kind}
        if entry:r.update(entry=entry,extents=extents)
        allfiles.append(r)
        if kind!='other':
            safe=path.split('/')[-1];safe=re.sub(r'[^\w.+#=@-]','_',safe);key=(kind,digest);dest=seen.get(key)
            if dest is None:
                dest=f'{kind}/{digest[:16]}/{safe}';p=out/dest;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);seen[key]=dest
            r['stored']=dest;records.append(r)
        # Nested real ZIP archives, not historical files merely named .zip.
        if data.startswith(b'PK\x03\x04'):
            try:process(origin+'::'+path,data,depth=1)
            except Exception as e:problems.append({'origin':origin+'::'+path,'error':str(e)})
    def process(origin,data,depth=0):
        ext=origin.rsplit('.',1)[-1].lower()
        if ext in ('fdi','td0','dsk','img'):
            errs=[];info={'origin':origin,'sha256':sha(data)};disks.append(info)
            try:
                b,missing=fdi(data) if ext=='fdi' else td0(data) if ext=='td0' else (data,set());info['decoded_bytes']=len(b);info['declared_blocks']=u16(b,18);info['missing_blocks']=sorted(missing);count=0
                for path,raw,entry,extents in tree(b,errs,missing):save(origin,path,raw,entry,extents);count+=1
                info.update(files=count,errors=errs)
            except Exception as e:info['error']=str(e)
        elif ext in ('zip','rar'):
            require(depth<=5,'archive nesting limit');archives.append({'origin':origin,'sha256':sha(data)})
            if ext=='zip':
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    for n in z.namelist():
                        if not n.endswith('/'):
                            try:process(origin+'::'+n,z.read(n),depth+1)
                            except Exception as e:problems.append({'origin':origin+'::'+n,'error':str(e)})
            else:
                for n,d in rar(data):process(origin+'::'+n,d,depth+1)
        else:save(origin,origin.split('::')[-1],data)
    for p in sorted(input_dir.iterdir()):
        if not p.is_file() or p.name.startswith('Xpeccy') or p.suffix.lower() not in ('.fdi','.td0','.zip','.rar','.dsk','.img','.scl','.ipc'):continue
        try:process(p.name,p.read_bytes())
        except Exception as e:problems.append({'origin':p.name,'error':str(e)})
    meta={'archives':archives,'disks':disks,'problems':problems,'records':records,'all_files':allfiles}
    (out/'manifest.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    print('disks',len(disks),'files',len(allfiles),'records',len(records),'unique',collections.Counter(k[0] for k in seen),'source occurrences',sum(r['kind']=='source' for r in records))
    for d in disks:print(d['origin'],d.get('decoded_bytes'),d.get('files'),d.get('error'),len(d.get('errors',[])))
    print('problems:',problems)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();run(a.input,a.output)
