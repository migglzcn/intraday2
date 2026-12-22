import numpy as np,datetime as dt,math,json,csv,hashlib
from collections import Counter,defaultdict
from pathlib import Path
P=Path('.local/calculo')
O=Path('corte_21_dic')
O.mkdir(exist_ok=True)
D=json.loads((P/'datos.json').read_text()); S=json.loads((P/'horarios.json').read_text())
L=D['labels'];hc=D['hc']
def day(i):return f"2027-01-{i+1:02}"
def tm(i):return '%02d:%02d'%divmod(i,60)
def rango(a):return '–'.join(map(tm,a))
def save(nombre,datos):
 with (O/(nombre+'.csv')).open('w',encoding='utf-8-sig',newline='') as file:csv.writer(file).writerows(datos)
def dump(f,datos):f.write_text(json.dumps(datos,ensure_ascii=False,allow_nan=False,separators=(',',':'),default=float))
roles=D['roles']
net=np.array(S['net'],dtype=int)
prog=np.zeros_like(net)
pause=np.zeros_like(net)
trial=np.zeros_like(net)
q=np.array(D['req'])
V=np.array(D['vol'])
A=np.array(D['aht'])
horas=Counter(); horasg=Counter();wk=Counter();person=Counter();asig=set();staff=defaultdict(set)
slots=Counter();seat=set();fase=defaultdict(list)
turnos=[['Fecha','Operación','ID interno','Origen','Rol','Clase','Etapa','Disponibilidad CT','Entrada CT','Inicio lunch','Regreso','Inicio break','Fin break','Salida CT','Horas brutas','Horas netas','Origen TET']]
agents={p['id']:p for p in D['pool']}
for r in sorted(S['out'],key=lambda x:(x['d'],x['g'],x['id'])):
 g,d,w,i=r['g'],r['d'],r['w'],r['id']
 assert (i,d) not in asig and (g,r['seat'],d) not in seat
 asig.add((i,d));seat.add((g,r['seat'],d));slots[g,d]+=1
 p=agents.get(i);src=r['source']
 if src=='Activo':
  assert p['role']==r['role'] in ('Agente','Agente en Capacitacion') and r['emp']==p['emp']
  if d:assert r['raw']==p['win'][(d+4)%7]
 elif src=='Clase':
  assert d>=p['first'] and r['raw']==(p['tb'] if d<p['go'] else p['win'][0])
  assert r['fase']==('Training Bay' if d<p['go'] else 'Go Live')
 else:assert i.startswith('P')
 if not r.get('length'):continue
 a,b,m,k=r['a'],r['b'],r['meal'],r['br']
 if d:assert r['raw'][0]<=a<b<=r['raw'][1]
 assert r['avail'][0]<=a<b<=r['avail'][1]
 assert b-a==r['length'] and (m-k==70 or k-m==90)
 assert min(m-a,b-m-30)>=(90 if b-a<=420 else 120)
 assert min(k-a,b-k-10)>=(30 if b-a<=420 else 60)
 assert not (src=='Clase' and r['fase']=='Training Bay' and (d+4)%7==6)
 wk[g,w,r['seat']]+=b-a;person[i,w]+=b-a
 if src=='Clase':fase[i,r['fase']].append(d)
 staff[src].add(i);horas[src]+=b-a;horasg[g,src]+=b-a
 ii=slice((a-480)//5,(b-480)//5)
 prog[g,d,ii]+=1
 if src=='Prueba':trial[g,d,ii]+=1
 for tick,dur in ((m,30),(k,10)):pause[g,d,(tick-480)//5:(tick+dur-480)//5]+=1
 turnos.append([day(d),L[g],i,src,r['role'],r['group'],r['fase'],rango(r['raw']),tm(a),tm(m),tm(m+30),tm(k),tm(k+10),tm(b),(b-a)/60,round((b-a-40)/60,6),'Facturación de Motos' if r['org']==11 else ''])
for p in agents.values():
 if p['origin']=='Clase':
  assert min(fase[p['id'],'Training Bay'])==p['first']
  assert min(fase[p['id'],'Go Live'])==p['go']
for g in range(11):
 for d in range(31):assert slots[g,d]==hc[g]
 for w in range(5):
  for i in range(hc[g]):
   long=i<(72 if g==0 else 35 if g==3 else 0)
   previos=S['minutosPrevios'][g][i] if w==0 else 0
   assert wk[g,w,i]+previos==(46 if long else 39)*60
assert max(person.values())<=2760
assert np.array_equal(prog-pause,net)
assert sum(horas.values())==int(prog.sum())*5==sum(wk.values())
assert len(turnos)-1==sum(bool(r.get('length')) for r in S['out'])
assert all(0<=r['d']<31 for r in S['out'])
assert len(staff['Clase'])==56
print('Fuentes',[(k,len(staff[k]),v/60) for k,v in horas.items()])
listado=[['Núm. empleado','Status','Role','Origen','ID interno','Disponibilidad aprobada','Horas programadas en enero']]
minutos=Counter()
for t in S['out']:
 if t['source']=='Activo' and t.get('length'):minutos[t['id']]+=t['length']
for emp,status,rol,grupo,ident in D['listado']:
 assert status=='Activo' and rol in ('Agente','Agente en Capacitacion')
 listado.append([emp,status,rol,grupo,ident,'Sí' if ident else 'No',minutos[ident]/60])
assert sum(r[-1] for r in listado[1:])==horas['Activo']/60
assert set(minutos)<={r[4] for r in listado[1:]}
save('Active_List_agentes_y_capacitacion',listado)
save('Programacion_interna',turnos)
save('Pendientes_disponibilidad',[['Num. empleado','Origen','Rol','Motivo'],*D['issues']])
def half(a):return a.reshape((11,31,28,6)).mean(axis=3)
N=half(net);G=half(prog);T=half(trial)
met=np.zeros_like(N);ab=np.zeros_like(N)
for g in range(11):
 if g in D['voice']:
  raw=np.memmap(P/f'cola{g}.bin',dtype='float32',mode='r',shape=(2000,31,28,7))
  x=raw.sum(axis=0,dtype=float)
  assert np.all(x[:,:,0]==x[:,:,1]+x[:,:,3])
  met[g]=V[g]*x[:,:,2]/np.maximum(x[:,:,0],1)
  ab[g]=V[g]*(x[:,:,3]-x[:,:,4])/np.maximum(x[:,:,0],1)
 else:
  # WhatsApp carece de medición real. El entregable usa NS 100 % y abandono 0 %.
  met[g]=V[g]
# Solicitudes agrupadas por jornada. Un único ajuste por ID y ventana, sin contabilizar dos veces las mejoras.
deltas=defaultdict(list)
for r in S['out']:
 if r['source']!='Activo' or not r['d'] or not r.get('length'):continue
 g,d,i=r['g'],r['d'],r['id']
 a,b=r['raw']
 for move in [-120,-90,-60,-30,30,60,90,120]:
  if a+move<0 or b+move>1440 or r['a']+move<(540 if g<=2 else 480) or r['b']+move>1260:continue
  if a<=r['a']+move and r['b']+move<=b:continue
  fr=np.arange(480,1320,5)
  z=((fr>=r['a'])&(fr<r['b'])&((fr<r['meal'])|(fr>=r['meal']+30))&((fr<r['br'])|(fr>=r['br']+10))).astype(int)
  cambio=(np.roll(z,move//5)-z).reshape(28,6).sum(axis=1)
  deltas[i,g,a,b,move].append((d,cambio))
resto=np.rint((q-N)*6).astype(int)
def ganancia(g,d,j):return int((np.maximum(0,resto[g,d])-np.maximum(0,resto[g,d]-j)).sum())
ranking=sorted(deltas,key=lambda key:-sum(max(0,ganancia(key[1],d,j)) for d,j in deltas[key]))
usados=set();propuestas=defaultdict(list)
for key in ranking:
 i,g,a,b,m=key
 if i in usados:continue
 cambios=[(d,j,ganancia(g,d,j))for d,j in deltas[key] if ganancia(g,d,j)>0]
 beneficio=sum(v*5 for d,j,v in cambios)
 if beneficio<30:continue
 for d,j,v in cambios:resto[g,d]-=j
 usados.add(i);propuestas[a,b,m].append([i,L[g],beneficio])
res=[];internal=[['ID interno','Operación','Actual CT','Solicitada CT','Mejora en minutos']]
for (a,b,m),values in propuestas.items():
 x,y=rango([a,b]),rango([a+m,b+m])
 res.append([len(values),x,y,('Adelantar' if m<0 else 'Recorrer')+f' {abs(m)} min',' · '.join(f'{k} ({v})' for k,v in Counter(o for _,o,_ in values).items()),sum(t for _,_,t in values)])
 internal.extend([[i,o,x,y,t] for i,o,t in values])
res.sort(key=lambda x:-x[0])
save('Cambios_internos',internal)
print('cambios',len(usados),len(res),sum(r[-1]for r in res))
ops={o:['Voz' if g in D['voice'] else 'WhatsApp',hc[g]]for g,o in enumerate(L)}
filas=[];libro=[];lineas=[]
for g,o in enumerate(L):
 lineas.append([o,*ops[o],V[g].sum(),G[g].sum()/2,N[g].sum()/2,q[g].sum()/2,np.maximum(0,q[g]-N[g]).sum()/2,np.maximum(0,N[g]-q[g]).sum()/2,horasg[g,'Activo']/60,horasg[g,'Clase']/60,horasg[g,'Prueba']/60,met[g].sum()/V[g].sum()])
 for d,j in np.ndindex(31,28):
  v=int(V[g,d,j]);t=tm(480+j*30)
  r=[o,day(d),t,v,G[g,d,j],N[g,d,j],int(q[g,d,j]),met[g,d,j] if v else None,ab[g,d,j] if v and g in D['voice'] else None,T[g,d,j]/2,None,None]
  filas.append(r)
  libro.append([*r[:4],float(A[g,d,j]) if v else None,r[4],r[4]-r[5],r[5],r[6],max(0,r[6]-r[5]),r[4]/2,r[7],r[7]/v if v else None,None,None,None,r[8],None,None,None,r[9],max(0,r[5]-r[6])])
metadatos=dict(roles=roles,aprobados=sum(p['origin']=='Activo'for p in agents.values()),clases=D['clases'],fuentes=D['fuentes'],personas={k:len(v) for k,v in staff.items()},horas={k:v/60 for k,v in horas.items()},lineas=lineas)
dump(P/'reporte.json',dict(info=metadatos,intervalos=libro,cambios=res))
print('totales',np.array([r[2:12]for r in lineas]).sum(axis=0))
print('pico',np.ceil(np.maximum(q-N,0)-1e-7).sum(axis=0).max(),'17:00',np.ceil(np.maximum(q-N,0)-1e-7).sum(axis=0)[:,18].max())
