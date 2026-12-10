"""Modify original HFE MFM sector payload and CRC only; check all 830 sectors."""
from pathlib import Path
import sys,re,binascii,struct
oldh,oldd,newd,out=map(Path,sys.argv[1:]);h=bytearray(oldh.read_bytes());old=oldd.read_bytes();new=newd.read_bytes();assert h[:8]==b'HXCPICFE' and h[9:11]==bytes([83,2]);assert len(old)==len(new)==892672
lut=struct.unpack_from('<H',h,18)[0]*512
# HFE byte bit order is LSB first. A1 sync words have missing clocks.
rev=[f'{i:08b}'[::-1] for i in range(256)];sync='0100010010001001'*3
def dec(bits,p,n):return bytes(int(bits[i+1:i+16:2],2) for i in range(p,p+16*n,16))
def crc(p):return binascii.crc_hqx(b'\xa1'*3+p,0xffff).to_bytes(2,'big')
def enc(p,prev):
 out=[]
 for b in p:
  for i in range(7,-1,-1):
   v=(b>>i)&1;out.append(str(int(not(prev or v))));out.append(str(v));prev=v
 return ''.join(out)
def process(buf,change):
 count=changed=0
 for c in range(83):
  off,length=struct.unpack_from('<HH',buf,lut+c*4);off*=512
  for side in range(2):
   # DSK side ordering matches track table. Validate sector IDs and content.
   t=256+(2*c+side)*5376;header=old[t:t+256];assert header[:10]==b'Track-Info' and header[16:18]==bytes([c,side]) and header[21]==5
   records={};
   for j in range(5):
    chs=header[24+8*j:28+8*j];assert chs[:2]==bytes([c,side]) and chs[3]==3
    p=t+256+j*1024;records[chs[2]]=(old[p:p+1024],new[p:p+1024])
   locs=list(range(off+side*256,off+length,512));data=b''.join(buf[p:p+256] for p in locs);bits=''.join(rev[v] for v in data);matches=list(re.finditer(sync,bits));assert len(matches)==10,(c,side,len(matches));edits=[]
   for j in range(0,len(matches),2):
    p=matches[j].end();idrec=dec(bits,p,7);assert idrec[0]==0xfe and idrec[1:3]==bytes([c,side]) and idrec[4]==3 and idrec[5:]==crc(idrec[:5]);s=idrec[3];before,after=records.pop(s);p=matches[j+1].end();rec=dec(bits,p,1027);assert rec[0]==0xfb and rec[1025:]==crc(rec[:1025]);assert rec[1:1025]==(before if change else after),(c,side,s);count+=1
    if change and before!=after:
     # Re-encode data field and CRC; preserve the mark and decoded first gap byte, including its clock.
     packet=b'\xfb'+after;packet+=crc(packet);packet+=dec(bits,p+16*1027,1);edits.append((p,p+len(packet)*16,enc(packet,int(bits[p-1]))));changed+=1
   assert not records
   if edits:
    for a,z,x in reversed(edits):bits=bits[:a]+x+bits[z:]
    result=bytes(int(bits[i:i+8][::-1],2) for i in range(0,len(bits),8));assert len(result)==len(data)
    for j,p in enumerate(locs):buf[p:p+256]=result[j*256:(j+1)*256]
 return count,changed
n,m=process(h,True);assert n==830;out.write_bytes(h);assert process(bytearray(out.read_bytes()),False)==(830,0);print(f'PASS: original HFE/DSK all {n} sectors match; patched {m}; all {n} output data and ID CRCs verified against new DSK')
