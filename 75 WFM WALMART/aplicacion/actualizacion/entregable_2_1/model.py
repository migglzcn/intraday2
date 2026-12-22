from writer import *
import numpy as np
data=np.load('enero.npz')
groups=[[0],[1],[3],[4],[6],[5],[8],[7],[10],[9],[2]]
x=np.array([data['a'][g].sum(axis=0) for g in groups])
sh=np.array([data['sh'][g].sum(axis=0) for g in groups])
hc=[153,59,35,18,14,45,30,30,10,10,8]
voice=[0,2,3,9,10]
fore=[12,13,14,15,16,18,19,20,22,11,17]
daycols=[2+11*k for k in (0,1,2,3,4,5,6,7,8,19,13)]
dcols=[5,35,18,104,57,87,120,135,183,229,72]
icols=[2,11,20,28,36,44,52,60,68,124,108]
srows=[6,8,9,10,11,12,13,14,15,20,7]
wrows=[6,16,26,36,46,56,66,76,146,217,86]
weeks=[(0,1),(1,8),(8,15),(15,22),(22,29),(29,31)]
xti={n:i for i,n in enumerate([2,12,4,5,3,27,14,13,15,16,19,21,26,22,23,24,25,17,18,20,11,6])}
def ref(r,c,i=None):
 return (b'\x44' if not i else b'\x5a'+pack('<H',xti[i]))+pack('<IH',r-1,c-1)
def area(a,b,c,i=None,arr=False):
 return (bytes([0x65 if arr else 0x25]) if not i else bytes([0x7b if arr else 0x3b])+pack('<H',xti[i]))+pack('<IIHH',a-1,b-1,c-1,c-1)
def num(v):return b'\x1e'+pack('<H',v) if isinstance(v,int) and 0<=v<65536 else b'\x1f'+pack('<d',v)
def func(id,n):return b'\x42'+bytes([n])+pack('<H',id)
def total(*args):return area(*args)+bytes.fromhex('19100000')
add,sub,mul,div=(bytes([j]) for j in [3,4,5,6])
def ratio(f,den):return f+den+num(1)+func(7,2)+div
def weight(a,b,c,k,i=None):
 return ratio(area(a,b,c,i,True)+area(a,b,k,i,True)+func(228,2),total(a,b,c,i))
def stats(y):
 n=y[4];return [n,y[24]/max(1,n),y[12]/max(1,n),y[17]/max(1,n),y[6]/2]
def first(i):return 23 if i==13 else 2
def forecast():
 for j,i in enumerate(fore):
  a=first(i)
  for h,y in enumerate(x[j].reshape(-1,28)):
   r=a+h;n,aht,sl,ab,hrs=stats(y)
   if j not in voice:sl=1.
   handled=y[14];hr=handled/max(1,n);gross=y[15]/max(1,n)
   occ=min(1.,handled*aht/(1800*y[8])) if y[8]>0 else 0.
   asa=y[25]/handled if handled>0 else 0
   if i==17:
    put(i,r,2,None)
    put(i,r,3,'BAIT Movistar')
    for col in (6,9,10,12,14,16,18,20,21):put(i,r,col,None)
   f=lambda c:ref(r,c)
   for c,v in {1:46388+h//48,4:h%48/48,5:n,7:handled,8:hr*100,11:aht,13:sl*100,15:occ*100,17:asa,19:y[9],22:y[8],23:y[6],29:gross,30:ab}.items():
    put(i,r,c,v)
   for c,v,expr in [(24,y[6]-y[9],f(23)+f(19)+sub),(26,y[24],f(5)+f(11)+mul),(27,hr,f(8)+num(100)+div),(28,y[12],f(5)+f(13)+mul+num(100)+div),(31,y[17],f(5)+f(30)+mul),(32,occ,f(15)+num(100)+div)]:
    put(i,r,c,v,expr)
   if i==12:
    put(i,r,33,sl,f(13)+num(100)+div)
    put(i,r,36,y[8]-y[9],f(22)+f(19)+sub)
   else:put(i,r,34,sl,f(13)+num(100)+div)
   sc=34 if i==12 else 35
   put(i,r,sc,sl,f(13)+num(100)+div)
   put(i,r,sc+1,y[12],f(5)+f(sc)+mul)
 # Exclude a legacy copy of the consolidated voice forecast in an unassigned detail sheet.
 for r,c,v,t,b in cells(7):
  if 2<=r<=1489 and 5<=c<=36 and v!=None:put(7,r,c,0)
def dist():
 orig=getrows(5)
 for j,k in enumerate(dcols):
  for h,y in enumerate(x[j].reshape(-1,28)):
   r=4+h;d=h//48
   wk=next('W'+str(w+1) for w,(a,b) in enumerate(weeks) if a<=d<b)
   if orig[r].get(k-4)!=wk or k==87:put(5,r,k-4,wk)
   if j==10:put(5,r,k-3,'BAIT Movistar')
   elif not orig[r].get(k-3):put(5,r,k-3,orig[4][k-3])
   put(5,r,k-2,h%48/48);put(5,r,k-1,46388+d)
   put(5,r,k,y[6]);put(5,r,k+1,y[10])
   put(5,r,k+2,y[8],ref(first(fore[j])+h,22,fore[j]))
  put(5,2,k-1,x[j,:,:,6].sum()/2,total(4,1491,k)+num(2)+div)
  put(5,4,[10,39,22,108,61,91,124,139,187,233,76][j],x[j,:,:,6].sum()/2,total(4,1491,k)+num(2)+div)
 for c in [85,86]:put(5,1492,c,None)
 for r in range(4,1492):
  for c in [42,164,210]:
   if orig[r].get(c)=='ERROR42':put(5,r,c,None)
 for j in range(31):
  put(5,6+j,12,next('W'+str(w+1) for w,(a,b) in enumerate(weeks) if a<=j<b))
 for block,j in enumerate([0,2,1,4,10,5,3,6,7,8,9]):
  if j is None:continue
  for h,y in enumerate(x[j].reshape(-1,28)):
   r=4+block*1489+h
   if j==10:caches[6][r,1]='BAIT Movistar'
   for c,v in enumerate([h%48/48,46388+h//48,y[6],y[10],y[8]],2):caches[6][r,c]=v
 put(6,2,11,46388)
 caches[6][4,9]='Bait Mexicali'
 for r in range(4,16):
  if r>=6:put(6,r,16,None)
  if r<15:put(6,r,17,0,ref(r,16)+ref(r,12)+sub+bytes([21])+ref(r,16)+func(0,1)+mul)

