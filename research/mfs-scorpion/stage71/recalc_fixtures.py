"""Identical MFS table bytes for reference and port probes."""
import struct
def rec(t,start,n,name):return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',n)+name.encode().ljust(6,b' ')
def table(records,marker):
 data=b''.join(records)
 assert len(data)<=1024-len(marker)
 return data.ljust(1024-len(marker),b'\0')+marker
pad=rec(4,34,990,'pad');trd=rec(1,1024,2564,'trd');trd2=rec(1,4096,1283,'trd2')
good=table([rec(1,1026,1281,'Disk01'),rec(1,2307,1281,'Disk02')],b'TRT\xaa')
good2=table([rec(1,4098,1281,'Disk03')],b'TRT\xaa')
# Different from old tests: high-bit TRD type, late container after zero slots,
# one-sector declared parent, and arbitrary nonzero child metadata / bad types.
odd=bytearray(table([rec(0x77,1026,0,'odd'),rec(0,2307,1281,'stale')]+[bytes(16)]*60+[rec(1,1026,1281,'last')],b'TRT\xaa'))
odd[5]=0x5a;odd[21]=0xa5;odd[1008:1020]=bytes(range(0xa0,0xac))
cases=[
 ('high-bit-trd',table([pad,rec(0x81,1024,2564,'hidden'),trd2],b'T\xaa'),good,good2),
 ('late-root-trd',table([pad]+[bytes(16)]*61+[trd],b'T\xaa'),good,good2),
 ('short-container',table([pad,rec(1,1024,1,'short'),trd2],b'T\xaa'),good,good2),
 ('odd-child',table([pad,trd,trd2],b'T\xaa'),bytes(odd),good2),
]
