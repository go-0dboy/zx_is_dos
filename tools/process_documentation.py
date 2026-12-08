#!/usr/bin/env python3
"""Build a reproducible, searchable derivative of the historical archive.
Never execute historical binaries. Original archives/catalog are read-only.
"""
import collections
import hashlib
import json
import pathlib
import re
import subprocess
import tempfile
import zipfile
import extract

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "documentation" / "processed"
TEXT = {".txt", ".inf", ".hlp", ".doc", ".man", ".me", ".nfo", ".asm", ".as", ".inc", ".bat", ".ans", ".pdf", ".djvu"}
SOURCE = {"."+x for x in extract.SOURCE_EXT}
MAX_MEMBER = 32 * 1024 * 1024
MAX_DISK_FILES = 10000

def sha(data):
    return hashlib.sha256(data).hexdigest()

def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def safe_name(name):
    name = pathlib.PurePosixPath(name.replace("\\", "/")).name
    return re.sub(r"[^\w.+#=@$-]", "_", name)[:150] or "unnamed"

def legacy_name(info):
    name = info.filename
    if not info.flag_bits & 0x800:
        try:
            candidate = name.encode("cp437").decode("cp866")
            if sum("\u0400" <= c <= "\u04ff" for c in candidate) > sum("\u0400" <= c <= "\u04ff" for c in name):
                return candidate
        except UnicodeError:
            pass
    return name

def decode_legacy(data):
    # Heuristic for Russian legacy text. Retain the original bytes separately.
    for enc in ("utf-8-sig", "utf-8"):
        try:
            s = data.decode(enc)
            if "\x00" not in s:
                return s, enc
        except UnicodeError:
            pass
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16"), "utf-16"
    if data.count(b"\x00") > max(2, len(data)//100):
        raise ValueError("binary or unsupported encoding")
    def score(s):
        low = s.lower()
        good = sum(low.count(x) for x in ("ст", "но", "ен", "то", "на", "ов", "ни", "ра", "ос", "пр", "ро", "по", "ко", "ре", "ер", "ть", "ка", "ог", "ли", "дл", "ия", "не", "те", "ис", "ый", "ол", "го"))
        bad = sum(1 for c in s if "\u2500" <= c <= "\u259f" or c == "\ufffd")
        return good*4-bad
    candidates=[]
    for enc in ("cp866", "cp1251", "koi8-r"):
        s=data.decode(enc,errors="replace")
        candidates.append((score(s),enc,s))
    _,enc,s=max(candidates,key=lambda x:x[0])
    return s,enc

def convert(data,name):
    ext=pathlib.Path(name).suffix.lower()
    method=""
    if ext in {".pdf",".djvu"} or data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/("input"+ext)
            p.write_bytes(data)
            if ext==".pdf":
                cmd=["pdftotext","-layout","-enc","UTF-8",str(p),"-"]
                method="pdftotext embedded text"
            elif ext==".djvu":
                cmd=["djvutxt",str(p)]
                method="djvutxt embedded text"
            else:
                cmd=["antiword","-m","UTF-8.txt","-w","0",str(p)]
                method="antiword"
            r=subprocess.run(cmd,capture_output=True,timeout=60,check=True)
            s=r.stdout.decode("utf-8",errors="strict")
    else:
        s,enc=decode_legacy(data)
        method="legacy text: "+enc
    # Keep line breaks and tabs; strip terminal control characters in the derivative only.
    s=s.replace("\r\n","\n").replace("\r","\n")
    s=re.sub(r"[\x00-\x08\x0b\x0e-\x1f\x7f]","",s)
    if not s.strip():
        return None,method
    return s,method

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    original_manifest=json.loads((ROOT/"catalog/manifest.json").read_text(encoding="utf-8"))
    old={}
    for r in original_manifest["records"]:
        old.setdefault(r["sha256"],"catalog/"+r["stored"])
    entries=[]
    texts={}
    errors=[]
    objects={}
    def add(data,name,origin,kind):
        digest=sha(data)
        ref=old.get(digest) or objects.get(digest)
        if not ref:
            p=OUT/"objects"/digest[:2]/digest/safe_name(name)
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(data)
            ref=p.relative_to(ROOT).as_posix()
            objects[digest]=ref
        else:
            assert sha((ROOT/ref).read_bytes())==digest, ref
        row={"name":name,"origin":origin,"kind":kind,"size":len(data),"sha256":digest,"stored":ref,"previous_catalog":digest in old}
        entries.append(row)
        return row

    def text_for(data,name,origin):
        if pathlib.Path(name).suffix.lower() not in TEXT:
            return
        digest=sha(data)
        if digest in texts:
            texts[digest]["origins"].append(origin)
            return
        row={"sha256":digest,"name":name,"origins":[origin]}
        texts[digest]=row
        try:
            s,method=convert(data,name)
            row["method"]=method
            if s is None:
                row["status"]="no_text_layer"
                return
            p=OUT/"text"/digest[:2]/(digest+".txt")
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(s,encoding="utf-8")
            row.update(status="converted",text=p.relative_to(ROOT).as_posix(),characters=len(s),replacement_characters=s.count("\ufffd"))
        except (ValueError,UnicodeError,OSError,subprocess.SubprocessError) as e:
            row.update(status="failed",error=str(e))

    report=json.loads((ROOT/"documentation/acquisition-report.json").read_text(encoding="utf-8"))
    disks=[]
    for a in report:
        if a["status"]!="verified":
            continue
        p=ROOT/"documentation/originals"/a["path"]
        raw=p.read_bytes()
        assert sha(raw)==a["sha256"],str(p)
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None,str(p)
            for info in z.infolist():
                if info.is_dir(): continue
                name=legacy_name(info)
                origin=a["path"]+"::"+info.filename
                if info.file_size>MAX_MEMBER:
                    errors.append({"origin":origin,"error":"member size limit"})
                    continue
                data=z.read(info)
                add(data,name,origin,"zip-member")
                text_for(data,name,origin)
                ext=pathlib.Path(name).suffix.lower()
                if ext not in (".fdi",".img",".dsk",".td0"): continue
                disk={"origin":origin,"files":0,"errors":[]}
                disks.append(disk)
                try:
                    decoded,missing=extract.fdi(data) if ext==".fdi" else extract.td0(data) if ext==".td0" else (data,set())
                    for i,(path,payload,entry,extents) in enumerate(extract.tree(decoded,disk["errors"],missing)):
                        if i>=MAX_DISK_FILES: raise ValueError("disk entry limit")
                        row=add(payload,path,origin+"::"+path,"disk-file")
                        row.update(directory_entry=entry,extents=extents)
                        text_for(payload,path,origin+"::"+path)
                        disk["files"]+=1
                except (ValueError,IndexError,OverflowError) as e:
                    disk["error"]=str(e)
    # Index the existing disk documents and sources too. Use one conversion per content hash.
    for r in original_manifest["records"]:
        if r["kind"] not in ("doc","source"): continue
        ref=ROOT/"catalog"/r["stored"]
        data=ref.read_bytes()
        assert sha(data)==r["sha256"],str(ref)
        text_for(data,r["path"],r["origin"]+"::"+r["path"])
    for row in entries:
        assert sha((ROOT/row["stored"]).read_bytes())==row["sha256"],row
    dump(OUT/"inventory.json",entries)
    dump(OUT/"text-index.json",list(texts.values()))
    source_rows=[r for r in entries if pathlib.Path(r["name"]).suffix.lower() in SOURCE]
    new_sources={r["sha256"] for r in source_rows if not r["previous_catalog"]}
    lines=["sha256\tprevious_catalog\tname\torigin\tstored"]
    for r in source_rows:
        lines.append("\t".join(str(r[k]).replace("\t"," ").replace("\n"," ") for k in ("sha256","previous_catalog","name","origin","stored")))
    (OUT/"source-index.tsv").write_text("\n".join(lines)+"\n",encoding="utf-8")
    summary={"archives":sum(a["status"]=="verified" for a in report),"zip_members":sum(r["kind"]=="zip-member" for r in entries),"disk_images":disks,"disk_files":sum(d["files"] for d in disks),"new_unique_objects":len(objects),"source_occurrences":len(source_rows),"new_unique_sources":len(new_sources),"text_status":dict(collections.Counter(r["status"] for r in texts.values())),"errors":errors}
    dump(OUT/"summary.json",summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
