from model import *
import hashlib,shutil
fn='Enero.xlsb'
new=ZipFile(fn)
assert new.testzip() is None
assert len(names)==27
assert set(z.namelist())-set(new.namelist())=={'xl/calcChain.bin'}
for part in ['xl/styles.bin','xl/sharedStrings.bin']:
 assert new.read(part)==z.read(part)
def read(i):
 return {(r,c):v for r,c,v,t,b in cells(i,new) if v!=None}
def eq(a,b):
 assert abs(a-b)<1e-6,(a,b)
for i in range(1,28):
 assert [b for t,b in records(new.read(path(i))) if t in (148,176,177,60,147,153,154,155)]==[b for t,b in records(z.read(path(i))) if t in (148,176,177,60,147,153,154,155)]
 assert not any(t in (3,11) for r,c,v,t,b in cells(i,new)),i
s,w,d,interval,dist,rt=[read(i) for i in range(1,7)]
assert [interval[r,9] for r in range(8,39)]==list(range(46388,46419))
assert any(t==64 and bytes.fromhex('25070000002500000008000800') in b for t,b in records(new.read(path(4))))
for c,v in enumerate(stats(x.sum(axis=(0,1,2)))+[sum(hc)],5):eq(s[36,c],v)
for j,i in enumerate(fore):
 fc=read(i);c=icols[j];k=dcols[j];b=daycols[j];block=[0,2,1,4,10,5,3,6,7,8,9].index(j)
 for f,v in enumerate(stats(x[j].sum(axis=(0,1))),5):eq(s[srows[j],f],v)
 for day in range(31):
  y=x[j,day].sum(axis=0)
  for f,v in zip((2,3,4,6,7),stats(y)):eq(d[6+day,b+f],v)
  eq(d[day+6,b+8],sh[j,day])
  for half in range(48):
   t=day*48+half;r=first(i)+t;rd=4+t;rr=rd+1489*block;z0=x[j,day,half];n,aht,sl,ab,hrs=stats(z0)
   if j not in voice:sl=1
   for f,v in [(1,46388+day),(4,half/48),(5,n),(11,aht),(13,100*sl),(30,ab),(26,z0[24]),(22,z0[8]),(23,z0[6]),(28,z0[12]),(31,z0[17])]:eq(fc[r,f],v)
   for p,v in enumerate([half/48,46388+day,z0[6],z0[10],z0[8]]):
    eq(dist[rd,k-2+p],v);eq(rt[rr,2+p],v)
   if day==0 and 16<=half<=43:
    for f,v in enumerate([half/48,n,aht,sl,ab,z0[6],z0[10]]):eq(interval[half-9,c+f],v)
 for wi,(a,e) in enumerate(weeks+[(0,31)]):
  for f,v in enumerate(stats(x[j,a:e].sum(axis=(0,1))),3):eq(w[wrows[j]+wi,f],v)
  eq(w[wrows[j]+wi,9],sh[j,a:e].sum())
print('Verified', [s[36,c] for c in range(5,11)], 'shifts', sh.sum(), 'cells',11*31*48)
base=Path(os.environ['BASE'])
src=base.parent/'actualizaciones/Walmart Intraday Telvista Enero 2027 2.0.xlsb'
assert src.read_bytes()==Path('base.xlsb').read_bytes()
assert [sum(d[6+k,b+9]for b in daycols)for k in range(3)]==[150,64,92]
for j in range(11):
 for day in range(31):eq(d[day+6,daycols[j]+9],hc[j]-sh[j,day])
assert [s[r,2]for r in (6,7,8)]==['BAIT Mexicali','BAIT Movistar','BAIT Valle WA']
for i in range(1,28):assert [u(b)for t,b in records(new.read(path(i))) if t==0]==[u(b)for t,b in records(z.read(path(i)))if t==0]
out=Path('validado.xlsb')
if not out.exists():
 with out.open('xb') as f:f.write(Path(fn).read_bytes())
assert out.read_bytes()==Path(fn).read_bytes()
print(out,out.stat().st_size)
