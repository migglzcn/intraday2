from serial import *
import tempfile,math,re
from collections import Counter
tmp=Path(tempfile.gettempdir())/'WFM_Walmart_ene27_751214'
def check(k):
 spec=json.loads((W/(k+'.json')).read_text(encoding='utf8'))
 b=tmp/'qa'/(k+'.xlsx')
 raw=ZipFile(out/files[k])
 z=ZipFile(b)
 errors=[];diff=[];checks=0;refs=[];counts=Counter()
 def readstrings(z):return [''.join(n.itertext()) for n in X.fromstring(z.read('xl/sharedStrings.xml'))]
 ss=readstrings(z)
 for j,a in enumerate(spec,1):
  fn=f'xl/worksheets/sheet{j}.xml'
  d=raw.read(fn)
  assert b'#REF!'not in d and b'#DIV/0!'not in d and b'#VALUE!'not in d
  data=X.fromstring(z.read(fn)).find(tag('sheetData'))
  for r in data:
   i=int(r.get('r'))
   if i<5 or i>=5+len(a['rows']):continue
   rr=a['rows'][i-5]
   for c in r:
    adr=c.get('r')
    al=adr[:-len(str(i))]
    ix=0
    for ch in al:ix=ix*26+ord(ch)-64
    if not 1<=ix<=len(rr):continue
    exp=rr[ix-1];t=c.get('t','n');q=c.findtext(tag('v'));v=(float(q)if t=='n' and q else ss[int(q)] if t=='s' else q or None)
    if t=='e':errors.append((j,adr,q))
    if k=='intraday' and (j==10 and i<=8 or j==11 and i in (5,16)):
     if j==10 and i<=8 and ix>=5 or j==11 and i==5:refs.append((j,adr,v))
     continue
    if not isinstance(exp,list):continue
    x,f=exp
    checks+=1
    if isinstance(v,(int,float)) and isinstance(x,(int,float)) and math.isclose(v,x,rel_tol=1e-7,abs_tol=1e-7):continue
    if x!=v:diff.append((j,adr,x,v,f));counts[j,al]+=1
 print(k,checks,'diferencias',len(diff),'errores',len(errors),errors[:2],diff[:4],counts.most_common(6))
 if refs:print([t[1:]for t in refs if t[0]==11 or t[1][-1]=='5'])
 raw.close();z.close()
for k in sys.argv[1:]:check(k)
