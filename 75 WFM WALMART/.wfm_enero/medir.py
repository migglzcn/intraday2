import os,json,tempfile
from pathlib import Path
import numpy as np
from collections import Counter
W=Path('.wfm_enero')
tmp=Path(tempfile.gettempdir())/'WFM_Walmart_ene27_751214'
D=json.loads((W/'datos.json').read_text(encoding='utf8'))
sched=json.loads((W/'horarios.json').read_text(encoding='utf8'))
labels=D['labels'];hc=D['hc'];voice=D['voice'];mxl=D['mxl']
slots=range(28);days=range(31);lobs=range(11)
vol,aht,req,old=[np.array(D[k])for k in ('vol','aht','req','old')]
weeks=[(0,1),(1,8),(8,15),(15,22),(22,29),(29,31)]
plans=[(0,3),(3,10),(10,17),(17,24),(24,31)]
gross=np.zeros_like(vol,dtype=float);test=gross.copy();orig=gross.copy()
net=np.array(sched['net']).reshape(11,31,28,6).mean(axis=3)
food=np.zeros((11,31,168))
seen=set();work=Counter();H=Counter();base=Counter();groups=Counter();nums=Counter();teststaff=Counter()
for r in sched['out']:
 g,d,w,id=r['g'],r['d'],r['w'],r['id']
 assert (id,d) not in seen
 seen.add((id,d))
 if d==plans[w][0]:
  groups[g,w]+=1;nums[w,r['weekly']]+=1
  if not r['emp']:teststaff[w]+=1
 key=id,w
 if 'a' not in r:continue
 a,b,ap,bp=r['a'],r['b'],r['a0'],r['b0']
 m,n=r['meal'],r['back'];assert n-m==(30 if g in mxl else 40)
 assert a+120<=m<n<=b-120
 assert r['avail'][0]<=ap<=a<b<=bp<=r['avail'][1],r
 assert d==0 or r['avail']==r['raw']
 assert a>=(600 if not d else 540 if g<=2 else 480) and b<=(1170 if not d else 1260)
 assert (b-a==390 if r['weekly']==39 else 360<=b-a<=480)
 assert (r['weekly']==39 or g in (0,3))
 assert r['org']==g or (r['org']==11 and g>=9)
 food[g,d,(m-480)//5:(n-480)//5]+=1
 sl=slice((a-480)//30,(b-480)//30)
 gross[g,d,sl]+=1
 if not r['emp']:test[g,d,sl]+=1
 orig[g,d,(ap-480)//30:(bp-480)//30]+=1
 H[key]+=(b-a)/60;base[key]+=(bp-ap)/60;work[key]+=1
assert len(seen)==412*31
assert np.min(net)>=0 and np.array_equal(gross[:,:, :,None]-food.reshape(11,31,28,6),np.array(sched['net']).reshape(11,31,28,6))
assert np.all(gross[:,0,22]==2)
for r in sched['out']:
 k=r['id'],r['w'];g,w=r['g'],r['w']
 assert groups[g,w]==hc[g] and nums[w,46]==107
 assert base[k]==(46 if w else 24) and H[k]==(r['weekly'] if w else 3*(8 if r['weekly']==46 else 6.5)) and work[k]==(6 if w else 3)
assert np.all(gross.sum(axis=(1,2))/2==np.array([29191.5,10354.5,1404,7280,3159,7897.5,2457,5265,5265,1755,1755]))
print('validado',gross.sum()/2,net.sum()/2,test.sum()/2,'test',teststaff,'base',orig.sum()/2)
def stats(x):
 # Rates per scenario from unrounded counts. Confidence on mean with within-block MC noise removed.
 y=x[...,0]; mask=y>0
 calc=lambda a,b:np.divide(a,b,out=np.full(a.shape,np.nan),where=b>0)
 def measure(z,sign):
  q=calc(z,y);valid=q[mask]; m=z.sum()/y.sum()
  zb=z.reshape(100,20).sum(axis=1);yb=y.reshape(100,20).sum(axis=1)
  mb=calc(zb,yb)
  err=(z-m*y)/y.mean()
  var=max(0,np.nanvar(mb,ddof=1)-np.var(err.reshape(100,20),axis=1,ddof=1).mean()/20)
  ci=np.clip([m-1.96*np.sqrt(var),m+1.96*np.sqrt(var)],0,1)
  return [m,*ci,*np.quantile(valid,[.025,.975]),np.mean(valid>=.8) if sign else np.mean(valid<=.05)]
 if not y.sum():return None
 ans=x[:,1].sum();total=y.sum()
 return [*measure(x[:,2],True),*measure(x[:,3]-x[:,4],False),float(x[:,3].sum()/total),float(x[:,4].sum()/total),float(x[:,5].sum()/ans) if ans else None,int(mask.sum()),float(ans/total)]
def summarize(x):
 return dict(month=stats(x.sum(axis=(1,2))),week=[stats(x[:,l:r].sum(axis=(1,2))) for l,r in weeks],day=[stats(x[:,d].sum(axis=1)) for d in days],slot=[[stats(x[:,d,j]) if x[:,d,j,0].sum()>0 else None for j in slots]for d in days])
if __name__=='__main__':
 results={};total=0
 for g in voice:
  x=np.fromfile(tmp/f'cola{g}.bin',dtype=np.float32).reshape(2000,31,28,7).astype(float)
  assert np.all(x[...,0]==x[...,1]+x[...,3])
  assert np.all(x[...,2]<=x[...,1]) and np.all(x[...,4]<=x[...,3])
  total=total+x.sum(axis=2)
  results[g]=summarize(x)
  print(labels[g],np.round(results[g]['month'],5))
 results['total']={'month':stats(total.sum(axis=1)),'day':[stats(total[:,i])for i in days],'week':[stats(total[:,a:b].sum(axis=1)) for a,b in weeks]}
 print('total',results['total']['month'])
 (W/'indicadores.json').write_text(json.dumps(results,allow_nan=False,default=float),encoding='utf8')
