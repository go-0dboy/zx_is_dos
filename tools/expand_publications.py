#!/usr/bin/env python3
"""Expand verified historical publications, preserving bytes and provenance.
Output is separate from build_research_library.py's managed directories.
TR-DOS extraction exposes files, not necessarily readable journal articles.
"""
import collections
import hashlib
import json
import pathlib
import re
import shutil
import stat
import tempfile
import urllib.parse
import zipfile

import extract
import process_documentation as docs

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "library" / "expanded-publications"
MAX = 32 * 1024 * 1024
TEXT = docs.TEXT | {".src", ".mac", ".a80", ".z80", ".equ", ".lst"}
SOURCE = docs.SOURCE
CARRIERS = {".ipc", ".ips", ".pac", ".arx", ".hdd", ".rar", ".zip"}
def sha(b):
    return hashlib.sha256(b).hexdigest()

def write(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    if p.read_bytes() != data:
        raise IOError(str(p))

def md(p, s):
    write(p, s.encode("utf-8"))

def label(s):
    return str(s).replace("|", r"\|").replace("\n", " ").replace("\r", " ").replace("[", r"\[").replace("]", r"\]")

def href(base, p):
    import os
    return urllib.parse.quote(os.path.relpath(p, base.parent).replace(os.sep, "/"), safe="/")

def safe_parts(s):
    # Never use an archive member path as a filesystem path directly.
    parts = s.replace("\\", "/").split("/")
    return [re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", x).strip(" .")[:100] or "_unnamed" for x in parts]

def unique(base, name, used):
    p = base.joinpath(*safe_parts(name))
    candidate = p
    n = 1
    while str(candidate).casefold() in used or any(x.is_file() for x in candidate.parents):
        n += 1
        candidate = p.with_name(p.stem + "~" + str(n) + p.suffix)
        if any(x.is_file() for x in candidate.parents):
            candidate = base / ("conflict-" + str(n)) / p.name
    used.add(str(candidate).casefold())
    return candidate

def tr_name(e):
    return e[:8].rstrip(b" \0").decode("cp866") + "." + e[8:9].decode("cp866")

def scl(data):
    if data[:8] != b"SINCLAIR" or len(data) < 13:
        raise ValueError("invalid SCL header")
    n = data[8]
    if n > 128:
        raise ValueError("too many SCL entries")
    pos = 9 + 14*n
    if pos + 4 > len(data):
        raise ValueError("truncated SCL directory")
    if (sum(data[:-4]) & 0xffffffff) != int.from_bytes(data[-4:], "little"):
        raise ValueError("SCL checksum mismatch")
    rows = []
    for i in range(n):
        e = data[9+14*i:23+14*i]
        size = e[13]*256
        if pos+size > len(data)-4:
            raise ValueError("truncated SCL file")
        rows.append((tr_name(e), data[pos:pos+size], {"directory_entry": e.hex(), "slot": i, "allocated_bytes": size}))
        pos += size
    if pos != len(data)-4:
        raise ValueError("unexpected SCL tail")
    return rows

def trd(data):
    if len(data) < 4096 or len(data) % 4096 or data[0x8e7] != 0x10:
        raise ValueError("invalid or unsupported TRD geometry")
    rows, occupied = [], set()
    for i in range(128):
        e = data[i*16:(i+1)*16]
        if e[0] == 0:
            break
        if e[0] == 1:
            continue
        start = e[15]*16+e[14]
        count = e[13]
        extent = set(range(start, start+count))
        if e[14] >= 16 or start < 16 or (start+count)*256 > len(data) or extent & occupied:
            raise ValueError("invalid or overlapping TRD extent at slot "+str(i))
        occupied |= extent
        rows.append((tr_name(e), data[start*256:(start+count)*256], {"directory_entry": e.hex(), "slot": i, "allocated_bytes": count*256}))
    return rows

def main():
    report = json.loads((ROOT/"documentation/acquisition-report.json").read_text(encoding="utf-8"))
    selected = [a for a in report if a["status"] == "verified"]
    # Stage a complete rebuild; do not delete the previous library on extraction error.
    with tempfile.TemporaryDirectory(dir=ROOT) as td:
        stage = pathlib.Path(td)/"output"
        stage.mkdir()
        rows, issues, packages = [], [], []
        used = set()
        for a in selected:
            rel = pathlib.PurePosixPath(a["path"])
            original = ROOT/"documentation/originals"/rel
            if sha(original.read_bytes()) != a["sha256"]:
                raise ValueError("archive SHA mismatch: "+a["path"])
            folder = stage.joinpath(*safe_parts(str(rel.parent)), *safe_parts(rel.stem))
            package = {"archive": a["path"], "title": a["title"], "source": a["source"], "sha256": a["sha256"], "folder": folder.relative_to(stage).as_posix()}
            packages.append(package)
            local = []
            def add(name, data, origin, kind, meta=None):
                path = unique(folder/("members" if kind=="zip-member" else "disk-files"), name, used)
                write(path, data)
                row = {"name": name, "origin": origin, "kind": kind, "size": len(data), "sha256": sha(data), "path": path.relative_to(stage).as_posix()}
                if meta:
                    row.update(meta)
                rows.append(row)
                local.append(row)
                ext = pathlib.PurePosixPath(name).suffix.lower()
                row["role"] = "source-candidate" if ext in SOURCE else "document-candidate" if ext in TEXT else "container" if ext in CARRIERS | {".fdi", ".td0", ".img", ".dsk", ".trd", ".scl"} else "other"
                if ext in TEXT and kind != "trdos-file":
                    try:
                        s, method = docs.convert(data, name)
                        row["text_method"] = method
                        if s is None:
                            row["text_status"] = "no_text_layer"
                        else:
                            target = unique(folder/"text", path.relative_to(folder).as_posix()+".utf8.txt", used)
                            md(target, s)
                            row.update(text_status="machine_unreviewed", text=target.relative_to(stage).as_posix())
                    except Exception as e:
                        row.update(text_status="failed", text_error=str(e))
                return row
            with zipfile.ZipFile(original) as z:
                for i in z.infolist():
                    if i.is_dir():
                        continue
                    origin = a["path"]+"::"+i.filename
                    if i.file_size > MAX:
                        # CRC-check large member without committing a >100MB file.
                        h = hashlib.sha256()
                        with z.open(i) as f:
                            while chunk := f.read(1024*1024):
                                h.update(chunk)
                        issues.append({"origin":origin, "status":"large_member_kept_in_zip", "size":i.file_size, "sha256":h.hexdigest()})
                        continue
                    if stat.S_ISLNK(i.external_attr >> 16):
                        issues.append({"origin":origin, "status":"symlink_not_extracted"})
                        continue
                    data = z.read(i)
                    name = docs.legacy_name(i)
                    add(name,data,origin,"zip-member",{"zip_crc32":f"{i.CRC:08x}"})
                    ext = pathlib.PurePosixPath(name).suffix.lower()
                    try:
                        if ext in {".fdi",".td0",".img",".dsk"}:
                            decoded, missing = extract.fdi(data) if ext==".fdi" else extract.td0(data) if ext==".td0" else (data,set())
                            errs = []
                            for p,b,e,ex in extract.tree(decoded,errs,missing):
                                add(name+"/"+p,b,origin+"::"+p,"isdos-file",{"disk_path":p,"directory_entry":e,"extents":ex})
                            for e in errs:
                                issues.append({"origin":origin,"status":"isdos_entry_error",**e})
                        elif ext in {".scl",".trd"}:
                            for p,b,m in (scl(data) if ext==".scl" else trd(data)):
                                add(name+"/"+p,b,origin+"::"+p,"trdos-file",m)
                        elif ext in CARRIERS:
                            issues.append({"origin":origin,"status":"inner_format_not_decoded"})
                    except (ValueError, IndexError, OverflowError) as e:
                        issues.append({"origin":origin,"status":"disk_not_decoded","error":str(e)})
            rd = folder/"README.md"
            lines = ["# "+a["title"], "", "Источник: "+a["source"], "", "Исходный ZIP: "+a["path"]+"; SHA-256: "+a["sha256"], "", "Оригинальные извлечённые байты. UTF-8 — машинная копия, не вычитанное издание. Файлы TR-DOS сохранены целыми выделенными секторами; это не отдельные статьи.", "", "| Файл | Тип | Байт | Текст |", "|---|---|---:|---|"]
            for r in local:
                t = "[UTF-8]("+href(rd,stage/r["text"])+")" if r.get("text") else r.get("text_status","—")
                lines.append("| ["+label(r["name"])+"]("+href(rd,stage/r["path"])+") | "+r["kind"]+" | "+str(r["size"])+" | "+t+" |")
            md(rd,"\n".join(lines)+"\n")
        for r in rows:
            if sha((stage/r["path"]).read_bytes()) != r["sha256"]:
                raise ValueError("verification failed: "+r["path"])
        summary = {"archives":len(packages),"files_by_kind":dict(collections.Counter(r["kind"] for r in rows)),"texts_by_status":dict(collections.Counter(r["text_status"] for r in rows if "text_status" in r)),"roles":dict(collections.Counter(r["role"] for r in rows)),"issues_by_status":dict(collections.Counter(r["status"] for r in issues))}
        for name,obj in [("inventory.json",rows),("issues.json",issues),("summary.json",summary),("packages.json",packages)]:
            md(stage/name,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
        rd = stage/"README.md"
        lines = ["# Распакованные публикации и дополнительные комплекты", "", "Первичные материалы по пакетам, с сохранением происхождения. Это не результат ручного прочтения всех материалов.", "", "Подробные показатели: [summary.json](summary.json). Неразобранные контейнеры и ошибки: [issues.json](issues.json).", "", "| Комплект | Извлечённые файлы |", "|---|---:|"]
        for p in packages:
            count = sum(r["origin"].startswith(p["archive"]+"::") for r in rows)
            lines.append("| ["+label(p["title"])+"]("+href(rd,stage/p["folder"]/"README.md")+") | "+str(count)+" |")
        lines += ["", "[Документы](documents.md) · [Исходники](sources.md) · [Файлы журналов TR-DOS](journal-files.md)"]
        md(rd,"\n".join(lines)+"\n")
        for filename,title,predicate in [
            ("documents.md","Кандидаты в документы",lambda r:r["role"]=="document-candidate"),
            ("sources.md","Кандидаты в исходные тексты",lambda r:r["role"]=="source-candidate"),
            ("journal-files.md","Извлечённые файлы TR-DOS (не статьи)",lambda r:r["kind"]=="trdos-file" and r["origin"].startswith("periodicals/"))]:
            rd = stage/filename
            lines = ["# "+title,"","| Имя | Происхождение | Текст |","|---|---|---|"]
            for r in sorted(filter(predicate,rows),key=lambda r:(r["name"].casefold(),r["origin"])):
                t = "[UTF-8]("+href(rd,stage/r["text"])+")" if r.get("text") else "—"
                lines.append("| ["+label(r["name"])+"]("+href(rd,stage/r["path"])+") | "+label(r["origin"])+" | "+t+" |")
            md(rd,"\n".join(lines)+"\n")
        if OUT.exists():
            shutil.rmtree(OUT)
        shutil.move(stage,OUT)
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
