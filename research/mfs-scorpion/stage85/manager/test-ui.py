from pathlib import Path
import runpy,subprocess,os,sys
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));create=f['create'];pad=f['pad'];ref=f['ref'];rec=f['rec']
base=Path(os.environ['LAB49_ROM512']).resolve() if 'LAB49_ROM512' in os.environ else next(r.parents[1].glob('project_sources/01-*'))
rom=Path(os.environ['MFS_ROM512']).resolve()
for mode in (sys.argv[1:] or ('gap-confirm','gap-cancel','gap-stale','gap-then-append','page-cancel','list-cancel','list-empty','H-ui','menu-0','menu-1','menu-2','menu-3','menu-3-overlap','menu-3-trd','menu-3-trd-bad','menu-3-trd-bounds','menu-1-delete','gap-cross','menu-1-delete-cross','H-cross')):
 d=Path(os.environ.get('MFS_UI_RESULTS',r/'ui-results'))/mode;d.mkdir(parents=True)
 p=d/'work.hdi';original=d/'original.hdi';cross_rows=[pad]+[rec(3,1024+(i-1)*512+(1536 if mode=='H-cross' else 512 if mode=='gap-cross' else 0),512,f'd{i:02}') for i in range(1,35)];create(original, cross_rows if mode in ('gap-cross','menu-1-delete-cross','H-cross','window-scroll') else [pad,rec(1,1024,1283,'trd'),ref] if mode.startswith('menu-3-trd') or mode=='window-navigation' else [pad,ref,rec(3,2400,512,"over")] if mode=="menu-3-overlap" else [pad]+[rec(3,2048+i*1024,512,f"d{i}") for i in range(6)] if mode=="page-cancel" else [pad,rec(3,1024,512,"isdos")] if mode=="list-empty" else [pad,ref,rec(3,4000,512,"later")],dirty=mode!="H-cross")
 if mode.startswith('menu-3-repair-'):
  with original.open('r+b') as f:f.seek(512+446);f.write(bytes([0x80]))
 if mode=='active-deactivate':
  with original.open('r+b') as f:f.seek(512+446);f.write(bytes([0x80]));f.seek(33*512+16);f.write(bytes([0x83]))
 if mode.startswith('menu-3-trd') or mode=='window-navigation':
  child=rec(1,1026,1280 if mode=='menu-3-trd-bounds' else 1281,'Disk01').ljust(1020,b'\0')+(bytes(4) if mode=='menu-3-trd-bad' else b'TRT\xaa')
  with original.open('r+b') as f:f.seek(1025*512);f.write(child)
 subprocess.run(['cp','--sparse=always',str(original),str(p)],check=True)
 q=subprocess.run([str(r/'ui-run'),str(base),str(rom),str(r/'MFS-Pentagon-Lab-85.trd'),str(p),mode],cwd=d,env={**os.environ,'LAB38_WRITE':'YES'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
 log=q.stdout.decode();(d/'run.log').write_text(log)
 assert q.returncode==0,(mode,log[-2000:])
 with original.open('rb') as a,p.open('rb') as b:
  off=0
  while data:=a.read(1024*1024):
   x=bytearray(data)
   if off==0 and mode=='menu-3-repair-confirm':x[512+446]=0
   if mode=='format-confirm' and off<=2308*512<off+len(x):
    h,c,lba=runpy.run_path(str(r/'test-format80.py'))['meta'](1024);pos=2308*512-off;x[pos:pos+512]=h;pos=(lba+1)*512-off;x[pos:pos+512]=c
   if off==0 and mode in ('active-activate','active-deactivate','active-context'):
    x[512+446]^=0x80;x[33*512+16]^=0x80
   if off==0 and mode in ('gap-confirm','context-isdos-confirm'):x[33*512:35*512]=(pad+ref+rec(3,3072,666 if mode=='context-isdos-confirm' else 512,'new')+rec(3,4000,512,"later")).ljust(1022,b'\0')+b'T\xaa'
   if off==0 and mode=="gap-stale":x[33*512+22:33*512+24]=bytes.fromhex("0102")
   if off==0 and mode=='H-cross':
    x[33*512:35*512]=b''.join(cross_rows[:1]+[rec(1,1024,1283,'new')]+cross_rows[1:]).ljust(1022,b'\0')+b'T\xaa'
    x[1025*512:1027*512]=rec(1,1026,1281,'Disk01').ljust(1020,b'\0')+b'TRT\xaa'
   if off==0 and mode=='gap-cross':x[33*512:35*512]=b''.join(cross_rows[:1]+[rec(3,1024,512,'new')]+cross_rows[1:]).ljust(1022,b'\0')+b'T\xaa'
   if off==0 and mode=='menu-1-delete-cross':x[33*512:35*512]=b''.join(cross_rows[:1]+cross_rows[2:]).ljust(1022,b'\0')+b'T\xaa'
   if off==0 and mode=='menu-1-delete':x[33*512:35*512]=(pad+rec(3,4000,512,'later')).ljust(1022,b'\0')+b'T\xaa'
   assert x==b.read(len(x)),(mode,off)
   off+=len(x)
 print(mode,log.splitlines()[-1],flush=True)
 p.unlink();original.unlink()
