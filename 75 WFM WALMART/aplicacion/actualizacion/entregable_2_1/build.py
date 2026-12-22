from model import *
def daily():
 for j,b in enumerate(daycols):
  i=fore[j];k=dcols[j];t=first(i)
  put(3,4,b+8,hc[j])
  for d in range(31):
   r=6+d;p=t+d*48;h=4+d*48;y=x[j,d].sum(axis=0)
   n,aht,sl,ab,hrs=stats(y);f=lambda c:ref(r,b+c)
   put(3,r,b+2,n,total(p,p+47,5,i))
   put(3,r,b+10,y[24],total(p,p+47,26,i))
   put(3,r,b+3,aht,ratio(f(10),f(2)))
   if j in voice:put(3,r,b+4,sl,ratio(total(p,p+47,28,i),f(2)))
   else:put(3,r,b+4,1)
   put(3,r,b+5,y[17],total(p,p+47,31,i))
   put(3,r,b+6,ab,ratio(f(5),f(2)))
   put(3,r,b+7,hrs,total(h,h+47,k,5)+num(2)+div)
   put(3,r,b+8,sh[j,d]);put(3,r,b+9,hc[j]-sh[j,d],ref(4,b+8)+f(8)+sub)
  y=x[j].sum(axis=(0,1));n,aht,sl,ab,hrs=stats(y)
  for c,v in [(2,n),(5,y[17]),(7,hrs)]:put(3,37,b+c,v,total(6,36,b+c))
  for c,v in [(3,aht),(4,sl),(6,ab)]:put(3,37,b+c,v,weight(6,36,b+2,b+c))
  for c,v in [(8,sh[j].mean()),(9,hc[j]-sh[j].mean())]:put(3,37,b+c,v,total(6,36,b+c)+num(31)+div)
  for w,(a,e) in enumerate(weeks):
   y=x[j,a:e].sum(axis=(0,1));n,aht,sl,ab,hrs=stats(y)
   put(3,w+39,b+2,n,total(6+a,5+e,b+2))
   put(3,w+39,b+4,sl,weight(6+a,5+e,b+2,b+4))
 put(3,4,3,'BAIT Mexicali')
 put(3,39,2,'Semanas')
 for d in range(31):
  r=d+46;put(3,r,8,46388+d,ref(6+d,2))
  put(3,r,9,datetime.date(2027,1,1+d).strftime('%A'),ref(6+d,3))
  put(3,r,10,sh[0,d],ref(6+d,10));put(3,r,20,None)
def weekly():
 put(2,4,2,'BAIT Mexicali');put(2,4,9,None)
 for j,b in enumerate(daycols):
  for w,(a,e) in enumerate(weeks+[(0,31)]):
   r=wrows[j]+w;y=x[j,a:e].sum(axis=(0,1));n,aht,sl,ab,hrs=stats(y);s=sh[j,a:e].sum()
   if w<6:put(2,r,1,46388+a)
   for c,v,l in [(3,n,2),(7,hrs,7),(9,s,8)]:put(2,r,c,v,total(6+a,5+e,b+l,3))
   for c,v,l in [(4,aht,3),(5,sl,4),(6,ab,6)]:put(2,r,c,v,weight(6+a,5+e,b+2,b+l,3))
   put(2,r,8,hc[j],ref(4,b+8,3));put(2,r,10,hrs/s,ratio(ref(r,7),ref(r,9)))
 for r0 in [96,106,116,126,136,156,166,177,187,197,207]:
  for w,(a,e) in enumerate(weeks):
   put(2,r0+w,1,46388+a)
  if r0 in (96,156):
   for r in range(r0,r0+7):
    for c in range(3,11):put(2,r,c,0 if c in (3,7,8,9) else None)
def summary():
 put(1,6,2,'BAIT Mexicali');put(1,6,11,None)
 for c,tx in enumerate(['01 al 03','04 al 10','11 al 17','18 al 24','25 al 31'],12):put(1,5,c,tx)
 labels=['BAIT Mexicali','BAIT Valle WA','SAMS Mxl','SAMS Valle','Bodega Valle','Bodega Mexicali','Walmart W2 Valle','Walmart W2 Mexicali','TET','TET Voz','BAIT Movistar']
 activity=['Bait MBB','Bait MBB','Sams','Sams','Bodega','Bodega','Walmart','Walmart','TET','TET Voz','Movistar']
 for j,r in enumerate(srows):
  put(1,r,2,labels[j]);put(1,r,3,activity[j]);put(1,r,4,'VOZ' if j in voice else 'WA')
  b=daycols[j]
  for c,(v,k) in enumerate(zip(stats(x[j].sum(axis=(0,1))),[2,3,4,6,7]),5):put(1,r,c,v,ref(37,b+k,3))
  put(1,r,10,hc[j],ref(4,b+8,3))
  for c in range(12,17):put(1,r,c,hc[j],ref(r,10))
 for c,v in enumerate(stats(x.sum(axis=(0,1,2)))+[sum(hc)],5):
  put(1,36,c,v,total(6,35,c) if c in [5,9,10] else weight(6,35,5,c))
def intervals():
 put(4,5,2,'BAIT Mexicali')
 for r in range(8,40):
  for c in [9,18,27]:put(4,r,c,46380+r if r<39 else None)
 put(4,7,9,None)
 for b in [2,11,20]+list(range(28,157,8)):
  put(4,2,b,46388)
  if b not in icols:
   for r in range(7,36):
    for c in range(1,7):
     put(4,r,b+c,0 if c==1 or c>=5 else None)
   continue
  j=icols.index(b);i=fore[j];a=first(i);k=dcols[j]
  for h in range(16,44):
   r=h-9;y=x[j,0,h];n,aht,sl,ab,hrs=stats(y)
   def fetch(src,c,a):
    row=ref(2,b)+num(46388)+sub+bytes([21])+num(48)+mul+num(h+1)+add
    return area(a,a+1487,c,src)+row+func(29,2)
   put(4,r,b,h/48)
   for delta,val,field in [(1,n,5),(2,aht,11),(3,sl if j in voice else 1,13),(4,ab,30)]:
    put(4,r,b+delta,val,fetch(i,field,a)+(num(100)+div if delta==3 else b''))
   for delta,val,field in [(5,y[6],k),(6,y[10],k+1)]:put(4,r,b+delta,val,fetch(5,field,4))
   if h==43 and j<4:
    for c in range(b,b+7):style[4,34,c]=(33,c)
  y=x[j,0].sum(axis=0);n,aht,sl,ab,hrs=stats(y)
  put(4,35,b+1,n,total(7,34,b+1))
  for c,v in [(2,aht),(3,sl),(4,ab)]:put(4,35,b+c,v,weight(7,34,b+1,b+c))
  put(4,35,b+5,hrs,total(7,34,b+5)+num(2)+div)
  put(4,35,b+6,y[10],total(7,34,b+6))
def clean():
 for i,r,c in [(2,84,2),(3,2,146),(3,4,146),(4,5,108),(5,2,70)]:put(i,r,c,'BAIT Movistar')
 put(3,2,91,'TET General')
 put(5,1,181,None);put(5,1,227,None)
 for c in [165,211]:
  put(5,2,c,None);put(5,2,c+1,None)
 for r in range(4,1492):
  for c in [44,166,212]:put(5,r,c,46388+(r-4)//48)
 for r,c,v,t,b in cells(13):
  if 2<=r<23 and v!=None:put(13,r,c,None)
 for r in range(7,35):
  for c in range(108,115):style[4,r,c]=(16,c)
 for r in range(6,37):
  for c in range(147,156):style[3,r,c]=(6,c-143)
 for c in range(147,155):style[3,37,c]=(37,c-143)
 for r in range(86,93):
  for c in range(3,11):style[2,r,c]=(r-80,c)
 style[1,14,9]=(13,9)
 style[3,4,153]=(4,10)
 for i in [8,9,10]:
  for c in (39,41):put(i,75,c,None)
if __name__=='__main__':
 forecast();dist();daily();weekly();summary();intervals();clean()
 save('final.xlsb')
