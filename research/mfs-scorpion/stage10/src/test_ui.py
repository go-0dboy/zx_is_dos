from pathlib import Path
import subprocess,os,re,hashlib,struct,json
from PIL import Image
r=Path(__file__).resolve().parent
rom=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
source=r/'../stage9/nav-write.hdi'
assert source.is_file()
sym=json.loads((r/'symbols.json').read_text())
out=r/'suite';out.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
font=rom.read_bytes()[3*16384+0x3c00:4*16384]
# Independent decode of emulator-rendered bitmap against original ROM glyphs.
glyphs={font[i*8:i*8+8]:chr(i) for i in range(32,127)}
def textscreen(p):
 im=Image.open(p).convert('RGB');lines=[]
 for y in range(24):
  line=''
  for x in range(32):
   b=bytes(sum((128>>j) for j in range(8) if max(im.getpixel((x*8+j,y*8+k)))<100) for k in range(8))
   line+=glyphs.get(b,'?')
  lines.append(line.rstrip())
 return '\n'.join(lines)
def case(name,keys='',status=0x5a,edits=(),src=source,expected=None):
 disk=out/(name+'.hdi');subprocess.run(['cp','--sparse=always',str(src),str(disk)],check=True)
 for lba,offset,payload in edits:
  with disk.open('r+b') as f:f.seek(512+lba*512+offset);f.write(payload)
 before=sha(disk);dest=out/(name+'.ram')
 p=subprocess.run([str(r/'ui-run'),'mfs-pent',str(rom),str(disk),str(r/'probe.bin'),str(dest)],env={**os.environ,'UI_KEYS':keys},capture_output=True,text=True,check=True)
 (out/(name+'.log')).write_text(p.stdout);(out/(name+'.ata')).write_text(p.stderr)
 raw=dest.read_bytes();assert raw[0x1000]==status,(name,p.stdout)
 assert sha(disk)==before
 commands=re.findall(r'LAB4 ATA command=([0-9a-f]{2})',p.stderr)
 assert commands and set(commands)<={'20','ec'} and 'rejected=0' in p.stdout
 for snap in sorted(out.glob(name+'.ram.*.ppm')):
  txt=textscreen(snap);snap.with_suffix('.txt').write_text(txt)
  if expected and snap.name.endswith('.01.ppm'):assert all(s in txt for s in expected),(name,txt)
 if status==0x5a:assert 'halted=1' in p.stdout
 if name in ('coexist','nomount','oldgeometry','last_slot','sixth_slot','eighth_slot'):assert 'level=1 page=0' in p.stdout,(name,p.stdout)
 print(name,'PASS','commands',len(commands),'status',hex(status),flush=True)
 disk.unlink()
case('coexist','3nrq',expected=['TRD COLLECTION','Disk01','00008202','Disk02','00008703'])
case('nomount','3q',src=r/'../stage7/cf.hdi',expected=['Disk01','Disk02'])
case('oldgeometry','1q',src=r/'../stage2/local.hdi',expected=['Disk01','00000043'])
case('page_wrap','p8npq')
case('wrong_type','12q')
case('empty_slot','8q')
case('refresh','rrq')
case('mbr_bad',status=0xe2,edits=[(0,510,b'\0')])
case('mbr_type',status=0xe2,edits=[(0,450,b'\0')])
case('mbr_bounds',status=0xe4,edits=[(0,458,b'\xff'*4)])
case('local_marker',status=0xe5,edits=[(33,510,b'\0')])
case('child_bounds','3',status=0xe4,edits=[(32,33,struct.pack('<I',1))])
case('child_marker','3',status=0xe6,edits=[(33281,508,b'XX')])
with source.open('rb') as f:f.seek(512+32*512+32);desc=f.read(16)
case('last_slot','p7q',edits=[(32,32,bytes(16)),(33,480,desc)])
case('sixth_slot','6q',edits=[(32,32,bytes(16)),(32,80,desc)])
case('eighth_slot','8q',edits=[(32,32,bytes(16)),(32,112,desc)])
print('16 cases PASS')
