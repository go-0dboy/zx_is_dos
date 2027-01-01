"""Execute the actual polynomial Z80 helper for every possible input index."""
from pathlib import Path
import runpy,tempfile,subprocess,os
r=Path(__file__).resolve().parent
prev=runpy.run_path(str(r.parent/'stage86/build-lab86.py'))
src="""    ld d,b
    ld e,c
    xor a
probe_loop:
    push af
    call crc_pair
    ld a,l
    ld (de),a
    inc de
    ld a,h
    ld (de),a
    inc de
    pop af
    inc a
    jr nz,probe_loop
    xor a
    ret
"""+(r/'compact.asm').read_text()
code,_=prev['assemble'](src,0xa000)
table=prev['crc_table']()
expected=b''.join(table[i:i+2] for i in range(256))
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp);guest=d/'crc.local';guest.write_bytes(code)
    q=subprocess.run([str(r/'validate-run'),str(r/'lab91-test.local'),'-','0',str(guest)],env={**os.environ,'DEST':'36864','IFF':'0'},cwd=d,text=True,capture_output=True,timeout=120)
    assert q.returncode==0,(q.stdout,q.stderr)
    actual=(d/'output.bin').read_bytes()
    assert actual[:512]==expected and actual[512:]==bytes([0xcc])*64,(actual.hex(),expected.hex())
    assert 'UNEXPECTED=0 STUB=37927a' in q.stdout and 'ATA_READ=0 ATA_IDENTIFY=0' in q.stdout,q.stdout
    print(q.stdout,end='')
    print('256/256 MOA indexed byte pairs: actual Z80 PASS')
