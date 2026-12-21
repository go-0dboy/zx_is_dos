from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
subprocess.run(['python3',str(r/'build-copy.py')],check=True)
subprocess.run(['python3',str(r/'build-browser.py')],check=True)
s=(r.parent/'stage44/build.py').read_text()
needle=" pack=b''.join(q['pack'](b))+b'\\0';assert decode(pack)==b"
assert s.count(needle)==1
s=s.replace(needle,""" if m['name']=='browser':
  b=(r/'parent.bin').read_bytes()
  # Only the local browser; common code is a separate chunk.
  import re
  n=int(re.search(r'#define P_PARENT_END 0x([0-9a-f]+)',(r/'parent.h').read_text())[1],16)
  b=b[:n-0x8c20]
  assert b.count(bytes.fromhex('c31c28'))==1
  b=b.replace(bytes.fromhex('c31c28'),bytes.fromhex('c30000'))
 elif m['name']=='create-ui':b=(r/'create-ui.bin').read_bytes()
 elif m['name']=='initializer':b=(r/'init-overlay.bin').read_bytes()
 elif m['name']=='creator':b=(r/'creator-overlay.bin').read_bytes()
"""+needle)
s=s.replace('MFS-Pentagon-Lab-44-packed.trd','packed.trd')
s=s.replace("(r/'parent.h').write_bytes((lab/'parent.h').read_bytes())","")
s=s.replace("(lab/'image-layout.h').read_text().split('#define BROWSER_ERROR_WAIT ')[1].join(['#define BROWSER_ERROR_WAIT ',''])","'#define BROWSER_ERROR_WAIT '+__import__('re').search(r'#define P_ERROR_WAIT (0x[0-9a-f]+)',(r/'parent.h').read_text())[1]+'\\n'")
exec(compile(s,str(r.parent/'stage44/build.py'),'exec'))
s=(r.parent/'stage45/build.py').read_text().replace("p=r.parent/'stage44'","p=r").replace('MFS-Pentagon-Lab-44-packed.trd','packed.trd').replace('MFS-Pentagon-Lab-45-overlay.trd','MFS-Pentagon-Lab-48-delete.trd')
s=s.replace("(r.parent/'stage14/probe.bin')","(r/'reader.bin')").replace("(r.parent/'stage15/probe.bin')","(r/'writer.bin')").replace('0x600','0x680').replace('0x9d0','0x950').replace('0xb600','0xb680')
exec(compile(s,str(r.parent/'stage45/build.py'),'exec'))
