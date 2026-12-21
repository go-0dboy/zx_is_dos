#!/usr/bin/env python3
"""Read-only Lab22 split regression. Never use for testing HDD writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from PIL import Image, ImageChops

# keys, medium, extra environment, expected manager invocations
JOBS = {
    'manager': ('ddde3nrqdddeq', 'mfs', {}, 2),
    'after_hdd': ('ddde3nrqdde', 'mfs', {'VERIFY': '1'}, 1),
    'after_basic': ('dddeqdddde', 'mfs', {'BASIC_LINES': 'basic'}, 1),
    'after_ramdisk': ('dddeqde', 'mfs', {'RAMDISK_TEST': '1', 'FLOPPY': 'flop'}, 1),
    'after_fatall': ('dddeqe', 'mfs', {}, 1),
    'after_fat32': ('dddeqe>1', 'fat32', {'FLOPPY': 'flop'}, 1),
    'vectors': ('', 'mfs', {'VECTOR_TEST': '1', 'VECTOR_11E': '1'}, 0),
    'scan_none': ('dddeq', 'none', {}, 1),
    'scan_bad_mbr': ('dddeq', 'bad_mbr', {}, 1),
    'scan_bad_moa': ('dddeq', 'bad_moa', {}, 1),
    'scan_overlap': ('dddeq', 'overlap', {}, 1),
    'no_hdd': ('dde', 'none', {}, 0),
    'menu': ('dduuddduuuu', 'mfs', {}, 0),
    'fatall': ('e', 'mfs', {}, 0),
    'fat32': ('e>1', 'fat32', {'FLOPPY': 'flop'}, 0),
    'hdd': ('dde', 'mfs', {'VERIFY': '1'}, 0),
    'trdos': ('dex', 'mfs', {'FLOPPY': 'flop'}, 0),
    'basic_entry': ('dddde', 'mfs', {}, 0),
    'basic': ('dddde', 'mfs', {'BASIC_LINES': 'basic'}, 0),
    'ramdisk': ('de', 'mfs', {'RAMDISK_TEST': '1', 'FLOPPY': 'flop'}, 0),
    'scan_fat32': ('dddeq', 'fat32', {}, 1),
}
PROFILES = {'smoke': list(JOBS)[:2], 'regression': list(JOBS)[:12],
            'release': list(JOBS)}
FATALL = {'fatall', 'fat32', 'after_fatall', 'after_fat32'}

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(path):
    require(path.is_file() and not path.is_symlink(), f'Not a regular file: {path}')
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def matches(s, pattern):
    return re.findall(pattern, s, re.M)

def pixels(a, b):
    with Image.open(a) as x, Image.open(b) as y:
        return x.size == y.size and ImageChops.difference(x.convert('RGB'), y.convert('RGB')).getbbox() is None

def validate(r, name, d, ref, meta):
    s = (d/'run.log').read_text()
    old = (ref/'run.log').read_text()
    n = JOBS[name][3]
    def eq(pattern, expected):
        require(matches(s, pattern) == expected, f'{name}: {pattern}')
    eq(r'^STAGE .* ATA_WRITES=(\d+)$', ['0'])
    eq(r'^FDC_COMMANDS=\d+ READ=\d+ WRITE=(\d+)$', ['0'])
    eq(r'^HOOK_TRACE hook=(\d+) loader=(\d+) scanner=(\d+) scan_return=(\d+) ram=(\d+) returned=(\d+)$', [tuple([str(n)]*6)])
    eq(r'^SCANNER_BYTES 3517 diff=0 reads=(\d+)$', [str(meta['scanner_stored'])]*n)
    eq(r'^LOADED_BYTES 1530 diff=0 reads=(\d+)$', [str(meta['browser_stored'])]*n)
    eq(r'^SCAN_API ([0-9a-f]{160})$', matches(old, r'^SCAN_API ([0-9a-f]{160})$'))
    require(len(matches(s, r'^SCAN_API [0-9a-f]{160}$')) == n, name+' API count')
    eq(r'^AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=(\d+)(?: .*)?$', ['0']*n)
    eq(r'^WRITE_WATCH outside=(\d+) screen=\d+ min_sp=57[0-9a-f]{2}$', ['0']*n)
    eq(r'^VECTOR ([0-9a-f]{4}) count=(\d+)$', matches(old, r'^VECTOR ([0-9a-f]{4}) count=(\d+)$'))
    eq(r'^LEGACY_READS (\d+) M1 (\d+)$', [('303','199')] if name=='vectors' else [('0','0')])
    if name in FATALL:
        eq(r'^BRIDGE_SIGNATURE ROM2=(\d+),(\d+) OTHER=(\d+),(\d+)$', [('0','0','2236','2156')])
    if name in {'hdd','after_hdd'}:
        eq(r'^STAGE seen=(\d+) diff=(\d+) .*$', [('1','0')])
        eq(r'^([SQT]) maps to (\d+)$', [('S','2'),('Q','2'),('T','2')])
    if name in {'basic','after_basic'}:
        for i in range(1,11):
            p=f'basic{i:02d}.scr'
            require((d/p).read_bytes() == (r/'tests/base/basic'/p).read_bytes(), name+' '+p)
    if name in {'ramdisk','after_ramdisk'}:
        require((d/'ramdisk-evidence.bin').read_bytes() == (r/'tests/base/ramdisk/ramdisk-evidence.bin').read_bytes(), name+' RAM disk')
        for tag in ('RAMDISK D READBACK','RAMDISK D RESTORE','RAMDISK D NEIGHBOR','FDD A TRACK 0','FDD A TRACK 1'):
            require(tag+' diff=0' in s, name+' '+tag)
        require('FDC_COMMANDS=84 READ=32 WRITE=0' in s, name+' FDC read count')
    if name=='vectors':
        for tag in ('VECTOR121 A=41 carry=1 latch=0 steps=13','VECTOR124 A=42 counter=1 char=42 steps=14','VECTOR11E DONE steps=173 ports=11'):
            require(tag in s, name+' '+tag)
        eq(r'^VECTOR11E_PORT (.+)$', matches((r/'tests-split/base/vectors_11e/run.log').read_text(), r'^VECTOR11E_PORT (.+)$'))
    expected = {p.name for p in ref.glob('*.png')}
    require(expected and {p.name for p in d.glob('*.png')} == expected, name+' screens list')
    for p in expected:
        require(pixels(d/p,ref/p), name+' '+p)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--stage22', type=Path, default=Path(__file__).resolve().parent.parent/'stage22')
    ap.add_argument('--profile', choices=PROFILES, default='smoke')
    ap.add_argument('--evidence-only', action='store_true', help='Validate existing Lab22 evidence; no emulator')
    ap.add_argument('--output', type=Path, help='New directory for live run')
    args=ap.parse_args()
    r=args.stage22.resolve()
    meta=json.loads((r/'split-placement.json').read_text())
    refroot=r/'tests-split/split'
    # Archived reference is never overwritten. Final bridge instrumentation
    # logs exist separately for FATALL in Lab22, but are checked in the same
    # live process from now on.
    if not args.evidence_only:
        require(args.output is not None, '--output required for live runs')
        out=args.output.resolve()
        require(not out.exists(), 'Output must not exist')
        planned=PROFILES[args.profile]
        orig=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
        media={'mfs':r/'../stage11/boot.hdi','none':None}
        for k,p in {'fat32':'fat32/fat-slave.hdi','bad_mbr':'bad-mbr.hdi','bad_moa':'bad-moa.hdi','overlap':'overlap.hdi'}.items():
            media[k]=r/'../stage21/fixtures'/p
        flop=r/'../stage10/bin/HDDMGR.trd'
        rom=r/'split.rom'
        base=r/'../stage11/target.rom'
        tracked={orig,base,rom,flop,*[media[JOBS[n][1]] for n in planned]}-{None}
        before={p:sha(p) for p in tracked}
        hashes=json.loads((r/'split-input-hashes.json').read_text())
        for p,h in before.items():
            if p!=rom:
                require(h==hashes[os.path.relpath(p,r)], f'Fixture changed: {p}')
        b=base.read_bytes(); x=rom.read_bytes()
        require(len(x)==len(b)==65536 and x[:32768]==b[:32768] and x[49152:]==b[49152:], 'ROM banks 0,1,3 changed')
        require(before[rom]==meta['rom_sha256'], 'ROM/placement mismatch')
        require(all(a==b or (32768<=i<49152 and any(lo<=i-32768<hi for lo,hi in meta['regions'])) for i,(a,b) in enumerate(zip(x,b))), 'ROM changed outside declared ranges')
        # Deliberately clean environment: no inherited DIS/FULL_ROM/SCAN_REFERENCE etc.
        env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'LC_ALL':'C','BASE_ROM':str(orig.resolve()),
             'EXPECTED_KERNEL':str((r/'../stage8/images/saved-kernel.bin').resolve()),
             'MGR_PAYLOAD':str((r/'../stage21/browser.bin').resolve()),
             'SCANNER_PAYLOAD':str((r/'../stage21/scanner.bin').resolve()),
             'GUARD':'1','CHECK_REGION':'1','SYNC_MENU':'1'}
        auxiliary={Path(env[key]) for key in ('EXPECTED_KERNEL','MGR_PAYLOAD','SCANNER_PAYLOAD')} | {r/'basic-lines.bin',r/'split-run',r/'split-placement.json'}
        before.update({p:sha(p) for p in auxiliary})
        tracked.update(auxiliary)
        out.mkdir(parents=True)
        try:
            for name in planned:
                keys,medium,extra,_=JOBS[name]
                e=dict(env,**{k:str(flop.resolve()) if v=='flop' else str(r/'basic-lines.bin') if v=='basic' else v for k,v in extra.items()})
                d=out/name; d.mkdir()
                with (d/'run.log').open('wb') as log:
                    subprocess.run([str(r/'split-run'),str(rom),'15','0',str(media[medium].resolve()) if media[medium] else 'none',keys],cwd=d,env=e,stdout=log,stderr=subprocess.STDOUT,timeout=240,check=True)
                for p in d.glob('*.ppm'):
                    with Image.open(p) as im: im.save(p.with_suffix('.png'))
                    p.unlink()
                validate(r,name,d,refroot/name,meta)
                print(name,'PASS',flush=True)
        finally:
            require(before=={p:sha(p) for p in tracked}, 'Input changed')
        print(f'{len(planned)} live runs, input hashes unchanged')
    else:
        for name in PROFILES[args.profile]:
            # FATALL signature requires the final instrumented logs, not first matrix.
            # Other references from the original split matrix.
            d=r/'bridge-check/split'/name if name in FATALL else refroot/name
            validate(r,name,d,refroot/name,meta)
            print(name,'PASS existing evidence')
        print(f'{len(PROFILES[args.profile])} archived cases checked; 0 live runs')

if __name__=='__main__':
    main()
