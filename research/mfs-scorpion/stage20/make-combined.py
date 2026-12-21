from pathlib import Path
import hashlib
r=Path(__file__).resolve().parent
a=(r/'restore.rom').read_bytes()
b=(r/'../stage19/experimental-storage.rom').read_bytes()
assert len(a)==len(b)==65536
out=a[:16384]+b[16384:]
assert hashlib.sha256(out).hexdigest()=='ff4f141205882ffada076007c06cd1b018a25047e511e0ca0f249d5eddaf9297'
with (r/'combined.rom').open('xb') as f:f.write(out)
