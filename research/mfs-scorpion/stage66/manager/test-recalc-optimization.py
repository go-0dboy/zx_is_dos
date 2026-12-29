"""Compare Lab65 and Lab66 on identical disposable HDIs, including stale UI state."""
from pathlib import Path
import os,re,runpy,subprocess,tempfile,sys
r=Path(__file__).resolve().parent
old=Path(sys.argv[1]).resolve()
f=runpy.run_path(str(r/'test-gap.py'));create,rec,pad,sha=[f[x] for x in ('create','rec','pad','sha')]
def table(records):return b''.join(records).ljust(1020,b'\0')+b'TRT\xaa'
root=[pad,rec(1,1024,1283,'trd'),rec(1,4096,1283,'trd2'),rec(3,8192,512,'isdos')]
children={1024:table([rec(1,1026,1281,'d1')]),4096:table([rec(1,4098,1281,'d2')])}
full=[pad]+[rec(1,1024+i*2,2,f't{i:02}') for i in range(62)]
cases=[('no-child',[pad],{},0),('two-child',root,children,0),('max-root',full,{1024+i*2:table([]) for i in range(62)},0)]
cases += [(f'stale-gap-{mode}',root,children,mode) for mode in (1,2,3,255)]
with tempfile.TemporaryDirectory(prefix='mfs-recalc66-') as tmp:
 for name,entries,tables,mode in cases:
    d=Path(tmp)/name;d.mkdir();p=d/'drive.hdi';create(p,entries,False)
    with p.open('r+b') as fp:
        for lba,data in tables.items():fp.seek((lba+1)*512);fp.write(data)
    before=sha(p);results=[]
    for version in (old,r):
        cmd=[str(r/'gap-run'),str(version/'creator.bin'),str(version/'base-common.bin'),str(p),str(mode),'1','65535','stale','1','17','29','0',str(version/'helper.bin'),'1024','4096',str(version/'shared.bin')]
        q=subprocess.run(cmd,cwd=d,env={**os.environ,'MFS_TEST_RECALC':'1','MFS_TRACE_READS':'1'},capture_output=True,text=True,timeout=30)
        assert q.returncode==0 and 'STATUS=a6' in q.stdout and 'writes=0 verified=0' in q.stdout,(name,q.stdout,q.stderr)
        assert sha(p)==before
        reads=[int(x) for x in re.findall(r'READ LBA=(\d+)',q.stdout)]
        assert reads==[0,32,33]+[x for l in tables for x in (l,l+1)]
        assert 'identify=1' in q.stdout
        results.append((int(re.search(r'steps=(\d+)',q.stdout)[1]),int(re.search(r'GAPS=(\d+)',q.stdout)[1])))
    assert results[1][0]<results[0][0] and results[1][1]==0,(name,results)
    print(f'{name}: steps {results[0][0]} -> {results[1][0]} (-{results[0][0]-results[1][0]}), gap records {results[0][1]} -> {results[1][1]}, {len(reads)} read / 0 write, HDI identical',flush=True)
