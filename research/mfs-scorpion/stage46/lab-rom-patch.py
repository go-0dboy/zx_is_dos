"""Create a separate experimental ROM for Xpeccy. Never flash this binary."""
from pathlib import Path
import hashlib,sys
if len(sys.argv)!=3:raise SystemExit("Usage: python3 lab-rom-patch.py BASE64.ROM OUTPUT.ROM")
src,dst=map(Path,sys.argv[1:])
raw=src.read_bytes()
if len(raw)!=65536 or hashlib.sha256(raw).hexdigest()!="5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93":
    raise SystemExit("Wrong base ROM version; refusing patch")
if dst.exists():raise SystemExit("Output already exists; refusing overwrite")
b=bytearray(raw)
for address,data in [
    (0x483f, "f3fea0305ef5e6013e3c28023e2cd3fff1f5b720133e0bd31fcde8083842db1fe69dfe0420381813cb3fd37f3e1bd31fcde808382bdb1fe6992023f1e6013e8228023e8a0e01f579d35ff1f5d31fcda608380df10c4779fe117820eaafc93e02c118583e0537c911ffff0600dbffcb77200bcb7f20271b7ab320f11828db7f772310e9dbffcb772018cb7f20071b7ab320f11811db1fe6bfc83e0237c93e0337c93e0437c93e0137c911ffffdbffcb7f20071b7ab320f518ecafc9f53ed0d31f11ffffdb1fcb47280a1b7ab320f5f13e0637c9f137c9f3fea0d2a208f5e6013e3c28023e2cd3fff1f5b720133e0bd31fcde808384ddb1fe69dfe0420431813cb3fd37f3e1bd31fcde8083836db1fe699202edb1fcb772023f1e6013ea228023eaa0e01f579d35ff1f5d31fcd85093812f10c4779fe117820eaafc9c13e0737c93e02c1c3fa0811ffff0600dbffcb77200dcb7fc2dc081b7ab320f0c3e4087ed37f2310e7dbffcb77c2e008cb7f20081b7ab320f0c3e408db1fb7c83e0237c9"),
    (0x7d88, "c33f08c31509"),
    (0xa12b, "4d46533436564739"),
]:
    chunk=bytes.fromhex(data)
    if b[address:address+len(chunk)]!=b"\xff"*len(chunk):raise SystemExit("Unexpected ROM content")
    b[address:address+len(chunk)]=chunk
if hashlib.sha256(b).hexdigest()!="01c978155a0b4b868b14700f1a0524525d1cbe637c727a8027045f697ff08b43":raise SystemExit("Patch checksum mismatch")
with dst.open("xb") as f:f.write(b)
print("Created experimental ROM for emulator only",dst)
