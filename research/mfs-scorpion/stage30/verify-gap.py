#!/usr/bin/env python3
"""Check attribution of the screen delta in a fresh Lab30 trace."""
import collections
import re
import sys
from pathlib import Path

log = Path(sys.argv[1]).read_text()
errs = Path(sys.argv[2]).read_text()
summary = re.findall(r"^GAP_SUMMARY steps=(\d+) changed=(\d+)$", log, re.M)
assert len(summary) == 1
steps, count = map(int, summary[0])
writes = re.findall(
    r"^GAP_WRITE step=(\d+) bank=(-?\d+) pc=([0-9a-f]+) off=(\d+) old=([0-9a-f]{2}) new=([0-9a-f]{2})$",
    log, re.M,
)
diffs = re.findall(r"^GAP_DIFF off=(\d+) old=([0-9a-f]{2}) new=([0-9a-f]{2})$", log, re.M)
assert len(writes) == len(re.findall(r"^GAP_WRITE ", log, re.M))
assert count == len(diffs) == 56
assert {int(off) for off, _, _ in diffs} == {
    6144 + y * 32 + x for y in range(9, 13) for x in range(9, 23)
}
changed = [(off, old, new) for _, _, _, off, old, new in writes if old != new]
assert collections.Counter(changed) == collections.Counter(diffs)
assert all((old, new) == ("39", "32") for _, old, new in diffs)
assert {(bank,pc) for _, bank, pc, _, old, new in writes if old != new} == {("2","36cc")}
ata = re.findall(r"^SC25 ATA WRITE lba=(\d+) count=(\d+) phase=(\d+)$", errs, re.M)
assert ata == [("2","1","0")] * 5
print(f"steps={steps} changed={count} screen_writes={len(writes)}")
print("screen_writes_by_location:", dict(collections.Counter((bank,pc) for _,bank,pc,*_ in writes)))
print("all 56 attribute changes: ROM2 #36CC, #39 -> #32, rows 9..12, cols 9..22 (zero-based)")
print("ATA: 5 one-sector writes at LBA2 during phase 0; none in transition")
