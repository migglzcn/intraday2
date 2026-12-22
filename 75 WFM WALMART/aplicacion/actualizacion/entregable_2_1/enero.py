import json, numpy as np, csv
from pathlib import Path
from collections import Counter,defaultdict
P=Path('.local/calculo')
D=json.loads((P/'datos.json').read_text()); S=json.loads((P/'horarios.json').read_text())
x=np.zeros((11,31,48,28));sh=np.zeros((11,31));rest=sh.copy()
m=x[:,:,16:44];m[:,:,:,4]=V=np.array(D['vol']);m[:,:,:,5]=A=np.array(D['aht']);m[:,:,:,9]=D['req']
m[:,:,:,8]=np.array(S['net']).reshape(11,31,28,6).mean(axis=3)
ids=defaultdict(set)
for r in S['out']:
 g,d=r['g'],r['d']
 if not r.get('length'):
  rest[g,d]+=1;continue
 assert d not in ids[r['id']]
 ids[r['id']].add(d);sh[g,d]+=1
 x[g,d,r['a']//30:r['b']//30,6]+=1
 for c,t,n in [(10,r['meal'],30),(11,r['br'],10)]:
  for i in range(t,t+n,5): x[g,d,i//30,c]+=1/6
assert np.all(sh+rest==np.array(D['hc'])[:,None])
assert np.allclose(x[:,:,:,6]-x[:,:,:,10]-x[:,:,:,11],x[:,:,:,8])
assert not any(any(set(range(k,k+7))<=dd for k in range(25)) for dd in ids.values())
for g in range(11):
 y=m[g];v=V[g];den=np.maximum(v,1)
 if g in D['voice']:
  records=np.memmap(P/f'cola{g}.bin',dtype='float32',mode='r',shape=(2000,31,28,7)).sum(axis=0,dtype=float)
  scale=v/np.maximum(records[:,:,0],1)
  for col,q in [(12,2),(14,1),(15,3),(16,4),(25,5)]:y[:,:,col]=scale*records[:,:,q]
  y[:,:,17]=y[:,:,15]-y[:,:,16]
  y[:,:,13]=y[:,:,12]/den
  y[:,:,18]=y[:,:,17]/den
  y[:,:,19]=y[:,:,15]/den
  y[:,:,20]=np.divide(y[:,:,25],y[:,:,14],out=np.zeros_like(v,dtype=float),where=y[:,:,14]>0)
 else:y[:,:,12]=v;y[:,:,13]=1;y[:,:,14]=v
 y[:,:,7]=y[:,:,10]+y[:,:,11];y[:,:,23]=y[:,:,8]/2;y[:,:,24]=v*A[g];y[:,:,27]=y[:,:,6]/2
 assert np.allclose(y[:,:,14]+y[:,:,15],v)
 print(D['labels'][g],int(v.sum()),y[:,:,27].sum(),rest[g,:3])
assert V.sum()==299562
print('total',sh.sum(),x[:,:,:,27].sum(),sh.sum(axis=0)[:4],rest.sum(axis=0)[:4])
np.savez('enero.npz',a=x,sh=sh)
