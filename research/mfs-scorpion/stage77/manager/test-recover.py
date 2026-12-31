from recover import recover
import runpy,tempfile,struct
from pathlib import Path
f=runpy.run_path(str(Path(__file__).with_name('test-gap.py')))
with tempfile.TemporaryDirectory() as d:
 a,b,c=[Path(d)/(n+'.hdi') for n in 'abc']
 rows=[f['pad']]+[f['rec'](3,1024+i*512,512,f'd{i}') for i in range(34)]
 h,m,t=f['image'](rows);struct.pack_into('<I',m,458,20000)
 struct.pack_into("<6I",h,8,512,20480*512,512,32,16,40)
 data=h+m+bytes(31*512)+t+bytes((20481-35)*512)
 a.write_bytes(data);base=33*512
 want=data[:base]+t[:16]+t[32:1008]+bytes(16)+t[1008:]+data[base+1024:]
 mid=want[:base+512]+data[base+512:]
 b.write_bytes(mid);recover(a,b,c,1);assert c.read_bytes()==want and b.read_bytes()==mid and a.read_bytes()==data
 print('PASS exact boundary recovery')
 try:recover(a,b,c,1)
 except FileExistsError:assert c.read_bytes()==want;assert not list(Path(d).glob('*.partial'));print('PASS existing output intact')
 else:raise AssertionError('overwrote output')
 for name,raw,slot in [('extra',mid[:-1]+b'!',1),('protected',mid,0),('unchanged',data,1),('wrong-slot',mid,2),('torn',want[:base+128]+data[base+128:],1)]:
  b.write_bytes(raw);dst=Path(d)/(name+'.hdi')
  try:recover(a,b,dst,slot)
  except ValueError:assert not dst.exists();print('PASS refused',name)
  else:raise AssertionError(name)
