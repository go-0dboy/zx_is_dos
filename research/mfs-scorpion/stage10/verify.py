from pathlib import Path
import hashlib,struct,re,functools,operator
r=Path(__file__).parent
p=(r/'bin/probe.bin').read_bytes()
assert len(p)==2158 and hashlib.sha256(p).hexdigest()=='f50e251b3f1fea7306814ed8c35f5d336820ac576a3eaad7b894e29d5a9f7e2c'
s=(r/'logs/suite.log').read_text();assert s.count('PASS commands')==16 and s.endswith('16 cases PASS\n')
for log in (r/'logs').glob('*.ata'):
 cmds=re.findall('LAB4 ATA command=([0-9a-f]{2})',log.read_text());assert cmds and set(cmds)<={'ec','20'},log
for case in ('last_slot','sixth_slot','eighth_slot'):
 assert 'level=1 page=0' in (r/f'logs/{case}.log').read_text()
s=(r/'logs/target-final.log').read_text();assert 'key=3 level=1 page=0' in s and 'status=5a' in s and 'reads=8 identify=1 rejected=0' in s
b=(r/'bin/HDDMGR.tap').read_bytes();off=0;blocks=[]
while off<len(b):
 n=struct.unpack_from('<H',b,off)[0];off+=2;q=b[off:off+n];off+=n
 assert len(q)==n and functools.reduce(operator.xor,q,0)==0
 blocks.append(q)
assert off==len(b) and len(blocks)==2 and blocks[1][1:-1]==p
assert struct.unpack_from('<HH',blocks[0],12)==(len(p),0x8000)
b=(r/'bin/HDDMGR.trd').read_bytes();assert len(b)==655360 and b[4096:4096+len(p)]==p
assert b[:9]==b'HDDMGR  C' and struct.unpack_from('<HH',b,9)==(0x8000,len(p))
assert b[13]==9 and b[14:16]==b'\0\1'
print('Final code, 16 emulator cases, ROM0.6.1 case, readonly commands, TAP and TRD verified.')
