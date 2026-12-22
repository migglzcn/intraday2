from core import *
def path(i):return f'xl/worksheets/sheet{i}.bin'
def cells(n,file=z):
 for tag,b in records(file.read(path(n))):
  if tag==0: row=u(b)+1
  elif 1<=tag<=11:
   col=u(b)+1
   if tag==1:v=None
   elif tag==2:v=rk(b)
   elif tag in (5,9):v=struct.unpack_from('<d',b,8)[0]
   elif tag in (6,8):v=s(b,8)
   elif tag==7:v=ss[u(b,8)]
   elif tag in (3,11):v='ERR'+str(b[8])
   else:v=bool(b[8])
   yield row,col,v,tag,b
def fmt(v):return ('%.6g'%v if isinstance(v,float) else str(v)).strip()[:32]
def show(i,rows=range(1,9),cols=(1,40),blanks=False):
 out=defaultdict(list)
 for r,c,v,t,b in cells(i):
  if r>max(rows):break
  if r in rows and cols[0]<=c<=cols[1] and (blanks or v not in ('',None)):
   out[r].append(cl(c)+('=' if t>=8 else ':')+fmt(v))
 print('###',i,names[i-1])
 for j,ar in out.items(): print(j,' '.join(ar))
if __name__=='__main__':
 for i in range(1,28):
  q=Counter();mx=my=0
  for r,c,v,t,b in cells(i):
   if v not in (None,''):
    mx=max(mx,r);my=max(my,c);q[t]+=1
  print(i,mx,cl(my),dict(q))

