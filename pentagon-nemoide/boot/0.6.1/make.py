from pathlib import Path
import hashlib, struct
base=Path('/mnt/data/Pentagon1024zp_CE_27C020_KAYBOOT_SA3_060.BIN').read_bytes()
orig=Path('/mnt/data/Pentagon1024zp_CE_MX29F004T.BIN').read_bytes()
boot=Path('/mnt/data/kay_boot_060/Pentagon_GLUK663_KAY2002-bootfix.rom').read_bytes()
assert base[:0x30000]==orig[:0x30000] and base[0x30000:]==boot
r=bytearray(base[:65536]); t=memoryview(r)[0x4000:0x8000]; m=memoryview(r)[0x8000:0xc000]
length=int.from_bytes(boot[0x4e04:0x4e06],'little')+14
assert length==505 and bytes(t[0xe00:0xe00+length])==b'\xff'*length
# keep same origin and runtime addresses as the hardware-tested KAY bootloader.
t[0xe00:0xe00+length]=boot[0x4e00:0x4e00+length]
# RST 28 invokes ROM48 through existing paging stub. M1 at 3D85 pages TR-DOS.
assert bytes(t[0x3d85:0x3d88])==b'\xff'*3
t[0x3d85:0x3d88]=bytes.fromhex('c3000e')
assert bytes(m[0x276f:0x2778])==b'128 BASI\xc3'
m[0x276f:0x2778]=b'HDD boot'+bytes([0xa0])
# Handler of the main menu's BASIC128 item (not subsequent BASIC options handler).
assert bytes(m[0x286c:0x2874])==bytes.fromhex('213c5ccb86cd4838')
m[0x286c:0x2874]=bytes.fromhex('f3ef853dc3000000')
assert r[:0x4000]==base[:0x4000] and r[0xc000:]==base[0xc000:0x10000]
Path('FATALL-HDD-test.rom').write_bytes(r)
Path('FATALL-HDD-test.BIN').write_bytes(r+base[0x10000:])
print('changed',sum(x!=y for x,y in zip(r,base)), 'loader',length)
