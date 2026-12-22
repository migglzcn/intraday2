from medir import *
import math,datetime
S=json.loads((W/'indicadores.json').read_text(encoding='utf8'))
vlist=voice
chat=[g for g in lobs if g not in voice]
budget=np.array([29767.5,10354.5,1404,7560,3159,7897.5,2457,5265,5265,1755,1755])
adj=budget.copy(); adj[0]-=576; adj[3]-=280
rate=156.56
D0=46388
day=lambda d:D0+d
half=lambda t:(16+t)/48
def F(value,formula):return [value,formula]
def div(x,y):return x/y if y else None
def R(x,y,expr,den):return F(div(x,y),f'IF({den}>0,{expr}/{den},"")')
def write(fname,b):
 (W/(fname+'.json')).write_text(json.dumps(b,ensure_ascii=False,allow_nan=False,default=float,separators=(',',':')),encoding='utf8')
def tab(b,name,title,sub,head,fmt,rows,**kwargs):
 heads=[];widths=[]
 for item in head.split('|'):
  label,width=item.rsplit('/',1);heads.append(label);widths.append(int(width))
 assert len(heads)==len(fmt)==len(rows[0]),(name,heads,len(heads),len(fmt),len(rows[0]))
 assert all(len(row)==len(fmt) for row in rows),name
 b.append(dict(name=name,title=title,sub=sub,head=heads,width=widths,fmt=fmt,rows=rows,**kwargs))
def notes(b,name,title,sub,rows):
 tab(b,name,title,sub,'Tema/198|Criterio de cálculo/570|Implicación para la revisión/445','lll',rows,nofilter=True,notes=True,freeze=1)
def ec(v,s,n):
 n=round(2*n);a=v*s/1800
 if n<=a:return 0
 b=1
 for j in range(1,n+1):b=b*a/(j+a*b)
 return 1-b/(1-(a/n)*(1-b))*math.exp(-(n-a)*120/s)
shape=vol.shape
good,ans,aba,short,sw=[np.zeros(shape) for i in range(5)]
for g,d,t in np.ndindex(shape):
 v=vol[g,d,t]
 if not v:continue
 if g in voice:
  s=S[str(g)]['slot'][d][t]
  good[g,d,t]=v*s[0];ans[g,d,t]=v*s[16];aba[g,d,t]=v*s[12];short[g,d,t]=v*s[13];sw[g,d,t]=ans[g,d,t]*(s[14] or 0)
 else:good[g,d,t]=v*ec(v,aht[g,d,t],net[g,d,t])
netab=aba-short
gap=np.maximum(0,req-net)
hours=gross*.5;trial=test*.5;productive=net*.5
workload=vol*aht
assert np.allclose((ans+aba)[voice],vol[voice])
assert np.allclose(short[voice]+netab[voice],aba[voice])
def agg(a,gg,d=0,e=31):return a[list(gg),d:e].sum()
def sums(gg,d=0,e=31):return [agg(z,gg,d,e) for z in [vol,hours,trial,productive,good,ans,aba,short,netab,sw,workload,gap*.5]]
def totalform(col,rows,sh=''):
 return 'SUM('+','.join(sh+col+str(n) for n in rows)+')'
def rng(sheet,col,i,j):return f"'{sheet}'!{col}{i}:{col}{j}"
def dr(g,d,t=0):return 5+(31*g+d)*28+t
def ds(g,d):return g*31+d+5
def period(i,j):return f'{i+1:02}–{j:02} ene' if j>i+1 else f'{j:02} ene'
def region(g):return 'Mexicali' if g in mxl else 'Valle'
def chan(g):return 'Voz' if g in voice else 'WhatsApp'
def long(g):return 72 if g==0 else 35 if g==3 else 0
def rowlob(g):return [labels[g],chan(g)]
intro='Enero 2027   /   Telvista   •   '
I=[];detail=[];distrib=[];real=[];fc={g:[] for g in voice}
for g,d,t in np.ndindex(shape):
 i=dr(g,d,t);v=vol[g,d,t];u=gross[g,d,t];m=u-net[g,d,t];n=u-m;ab=aba[g,d,t];aa=ans[g,d,t];sh=short[g,d,t];b=netab[g,d,t];quick=good[g,d,t];q=req[g,d,t];pr=test[g,d,t]
 base=[labels[g],day(d),half(t)]
 distrib.append(base+[u,round(m*30),F(m,f'E{i}/30'),F(n,f'D{i}-F{i}'),pr,F(u-pr,f'D{i}-H{i}'),F(u*.5,f'D{i}/2'),F(pr*.5,f'H{i}/2'),F(n*.5,f'G{i}/2'),old[g,d,t],F((u-old[g,d,t])/2,f'(D{i}-M{i})/2'),orig[g,d,t]])
 def dl(x,k):return F(x,f"'Distribucion'!{k}{i}")
 vv=g in voice and v>0
 detail.append(base+[v,aht[g,d,t] or None,dl(u,'D'),dl(m,'F'),dl(n,'G'),q,F(max(q-n,0),f'MAX(0,I{i}-H{i})'),dl(u*.5,'J'),quick if v else None,R(quick,v,f'L{i}',f'D{i}'),
 F(aa,f'D{i}-O{i}') if vv else None,ab if vv else None,sh if vv else None,F(b,f'O{i}-P{i}') if vv else None,R(b,v,f'Q{i}',f'D{i}') if vv else None,R(ab,v,f'O{i}',f'D{i}') if vv else None,R(sw[g,d,t],aa,f'Y{i}',f'N{i}') if vv else None,dl(pr*.5,'K'),F(max(q-n,0)*.5,f'J{i}/2'),dl(n*.5,'L'),F(workload[g,d,t],f'D{i}*E{i}'),sw[g,d,t] if vv else None])
 real.append(base+[dl(u,'D'),None,None,F(u,f'IF(ISNUMBER(E{i}),E{i},D{i})')]+[F(None,f'IF(ISNUMBER(F{i}),{a},"")')for a in [f'MIN(G{i},F{i})/2',f'MAX(F{i}-G{i},0)/2',f'MAX(G{i}-F{i},0)/2',f'IF(G{i}>0,F{i}/G{i},"")',f'IF(G{i}>0,--(F{i}>=G{i}),"")']]+[F('Pendiente' if u else 'Sin tope',f'IF(G{i}=0,"Sin tope",IF(ISNUMBER(F{i}),IF(L{i}=1,"Cubre","Faltan"),"Pendiente"))'),F('Propuesta',f'IF(ISNUMBER(E{i}),"Cliente","Propuesta")')])
 if g in voice:
  def link(x,k):return F(x,f"'04. Por Intervalo'!{k}{i}")
  fc[g].append([day(d),half(t)]+[link(x,k) if x is not None else None for k,x in zip('DEFGHIMRSNLPOQTJK',[v,aht[g,d,t] or None,u,m,n,q,div(quick,v),div(b,v),div(ab,v),aa if v else None,quick if v else None,sh if v else None,ab if v else None,b if v else None,div(sw[g,d,t],aa),max(q-n,0),u*.5])])
pday=[];pweek=[]
for g in lobs:
 for dest,periods in [(pday,[(d,d+1)for d in days]),(pweek,weeks)]:
  for d,e in periods:
   i=len(dest)+5;v,h,p,n,gd,an,ab,sh,na,wt,ld,df=sums([g],d,e)
   def sm(x,k):
    ref=rng('04. Por Intervalo',k,dr(g,d),dr(g,e)-1) if dest is pday else rng('03. Por Día',k,ds(g,d),ds(g,e)-1)
    return F(x,'SUM('+ref+')')
   cols='DKUWLNOPQYXV' if dest is pday else 'DFGHMNOPQRST'
   a0,a1,a2,a3,a4,a5,a6,a7,a8,a9,a10,a11=[sm(z,k)for z,k in zip([v,h,p,n,gd,an,ab,sh,na,wt,ld,df],cols)]
   dest.append([labels[g],day(d),day(e-1),a0,R(ld,v,f'S{i}',f'D{i}'),a1,a2,a3,R(gd,v,f'M{i}',f'D{i}')]+([R(na,v,f'Q{i}',f'D{i}'),R(ab,v,f'O{i}',f'D{i}'),R(wt,an,f'R{i}',f'N{i}')] if g in voice else [None]*3)+[a4]+([a5,a6,a7,a8,a9] if g in voice else [None]*5)+[a10,a11])
summ=[]
for gg,name in [([g],labels[g]) for g in lobs]+[(voice,'Total voz'),(chat,'Total WhatsApp'),(list(lobs),'Total cuenta')]:
 i=len(summ)+5;v,h,p,n,gd,an,ab,sh,na,wt,ld,df=sums(gg)
 def sm(x,c,k):
  return F(x,'SUM('+rng('02. Por Semana',c,5+gg[0]*6,10+gg[0]*6)+')' if len(gg)==1 else totalform(k,[g+5 for g in gg]))
 iv=set(gg)<=set(voice);nh=sum(hc[g] for g in gg)
 summ.append([name,chan(gg[0])if len(gg)==1 else 'Consolidado',nh if len(gg)==1 else F(nh,totalform('C',[g+5 for g in gg])),sm(v,'D','D'),sm(h,'F','E'),sm(p,'G','F'),sm(n,'H','G'),R(gd,v,f'L{i}',f'D{i}') if len(gg)<11 else None]+([R(na,v,f'P{i}',f'D{i}'),R(ab,v,f'N{i}',f'D{i}'),R(wt,an,f'Q{i}',f'M{i}')] if iv else [None]*3)+[sm(gd,'M','L') if len(gg)<11 else None]+([sm(x,k,c)for x,k,c in zip([an,ab,sh,na,wt],'NOPQR','MNOPQ')] if iv else [None]*5)+[sm(df,'T','R'),F(h-p,f'E{i}-F{i}')])
tab(I,'01. Resumen','Walmart   /   Propuesta Intraday     •     Enero 2027','Con comidas descontadas solo del servicio. Voz a 20 s y WhatsApp a 120 s. El plan incluye perfiles de prueba. Ver hojas 05 y 07 para los riesgos.',
'Negocio y sede/175|Canal/114|Plantilla/82|Contactos/103|Horas tope/111|H de prueba/103|H netas/103|NS estimado/103|Aband. ≥30 s/108|Aband. bruto/106|ASA (s)/85|En meta/105|Atendidas/106|Aband. total/110|Aband. <30 s/111|Aband. ≥30 s (n)/123|Espera atendidas (s)/139|Brecha neta (h)/116|H con ID/106','llnnhhhppphhhhhhnhh',summ,totals=[16,17,18],freeze=1,nofilter=True,score=[7],risk=[8],footer=[
'La meta de voz es 80% en 20 segundos. BAIT Movistar se cubre con ocho OpM de Valle. Su muestra histórica es pequeña.',
'WhatsApp usa dos conversaciones simultáneas por agente. Su nivel de servicio es una aproximación de capacidad.',
'El porcentaje de intervalos cubiertos se calcula en Control real al registrar el tope autorizado y la conexión en RealTIME.',
'Las horas de prueba requieren sustitución. Las horas netas descuentan comidas y sirven para estimar el servicio.'])
for name,rows in [('02. Por Semana',pweek),('03. Por Día',pday)]:
 tab(I,name,'Facturación por semana' if rows is pweek else 'Operación diaria',intro+('Cortes de sábado a viernes, limitados a enero. ' if rows is pweek else 'Todas las fechas están en hora del centro. ')+'Los porcentajes se calculan con los contactos acumulados.',
 'Negocio y sede/174|Desde/108|Hasta/108|Contactos/104|AHT (s)/92|Horas tope/104|H de prueba/105|H netas/103|NS estimado/105|Aband. ≥30 s/108|Aband. bruto/110|ASA (s)/90|En meta/102|Atendidas/103|Aband. total/110|Aband. <30 s/114|Aband. ≥30 s (n)/123|Espera atendidas (s)/132|Carga (s)/118|Brecha neta (h)/108','lddnhhhhppphhhhhhnnh',rows,freeze=2,score=[8],risk=[9])
baseh='Negocio y sede/174|Fecha/112|Inicio CT/90|'
tab(I,'04. Por Intervalo','Cobertura por media hora',intro+'La brecha mide agentes netos faltantes respecto a la necesidad por tráfico. Las tasas vacías corresponden a periodos sin volumen o métricas que no aplican.',baseh+'Contactos/99|AHT (s)/88|Programados/115|Comidas equiv./99|Agentes netos/94|Necesarios/106|Faltante neto/96|Horas tope/96|En meta/93|NS estimado/98|Atendidas/99|Aband. total/99|Aband. <30 s/106|Aband. ≥30 s/110|% ≥30 s/98|% bruto/94|ASA (s)/85|H de prueba/94|Brecha (h)/92|H netas/89|Carga (s)/104|Espera atendidas (s)/139','ldtnhnhhnhhhphhhhpphhhhnh',detail,freeze=3,score=[12],risk=[17])



def bands(s,ns,ab):
 def ci(j,x):
  if not s or s[j+2]-s[j+1]<1e-8:return [None,None]
  return [max(0,x+s[j+1]-s[j]),min(1,x+s[j+2]-s[j])]
 return [ns,*ci(0,ns),*s[3:6],ab,*ci(6,ab),*s[9:12],s[15]]
rangehead='NS 20 s/96|IC inf. NS/94|IC sup. NS/97|P2.5 NS/95|P97.5 NS/95|Prob. NS ≥80%/105|Aband. ≥30 s/113|IC inf. ab./98|IC sup. ab./98|P2.5 ab./90|P97.5 ab./94|Prob. ab. ≤5%/104|Réplicas útiles/100'
monthly=[];bounds=[];heat=[];critical=[]
for g in [*voice,'total']:
 gg=voice if g=='total' else [g]; name='Total voz' if g=='total' else labels[g]
 dat=S[str(g)]
 v,h,p,n,gd,an,ab,sh,na,wt,ld,df=sums(gg);i=g+5 if g!='total' else 16
 vv=bands(dat['month'],gd/v,na/v)
 vv[0]=F(gd/v,f"'01. Resumen'!H{i}");vv[6]=F(na/v,f"'01. Resumen'!I{i}")
 monthly.append([name,F(v,f"'01. Resumen'!D{i}"),*vv,ab/v,sh/v,wt/an])
 for grain,ranges,k in [('Semana',weeks,'week'),('Día',[(d,d+1) for d in days],'day')]:
  for j,(d,e) in enumerate(ranges):
   v,h,p,n,gd,an,ab,sh,na,wt,ld,df=sums(gg,d,e)
   if v:bounds.append([name,grain,day(d),day(e-1),None,v,*bands(dat[k][j],gd/v,na/v)])
 if g=='total':continue
 for d in days:
  hrow=[name,day(d)];count=under=0
  for t in range(26):
   v=vol[g,d,t];ns=div(good[g,d,t],v);aba0=div(netab[g,d,t],v)
   hrow.append(F(ns,f"'04. Por Intervalo'!M{dr(g,d,t)}")if v else None)
   if not v:continue
   count+=1;under+=int(ns<.8)
   bounds.append([name,'30 min',day(d),day(d),half(t),v,*bands(dat['slot'][d][t],ns,aba0)])
  i=len(heat)+5;heat.append(hrow+[F(count,f'COUNT(C{i}:AB{i})'),F(under,f'COUNTIF(C{i}:AB{i},"<0.8")')])
 for t in range(26):
  v=vol[g,:,t].sum()
  if not v:continue
  mask=vol[g,:,t]>0; gd=good[g,:,t].sum();a=netab[g,:,t].sum()
  critical.append([name,half(t),v,gd/v,a/v,int((good[g,:,t]<.8*vol[g,:,t]).sum()),int(mask.sum()),gap[g,:,t].sum()/2,int(req[g,:,t].max()),net[g,mask,t].mean(),v-gd])
critical.sort(key=lambda r:(r[0],-r[-1]))
tab(I,'05. Confiabilidad estadística','Voz   /   Incertidumbre de la proyección',intro+'2,000 réplicas mensuales por línea. IC del 95% para la media y percentiles 2.5 a 97.5 para un mes simulado. Referencias de 80% para NS y 5% para abandono.',
'Negocio y sede/170|Llamadas/102|'+rangehead+'|Aband. bruto/105|Corto <30 s/110|ASA (s)/86','ln'+'p'*12+'npph',monthly,totals=[10],score=[2],risk=[8],freeze=1,charts=True,nofilter=True,footer=[
'El intervalo predictivo abarca el 95% central de las simulaciones. Las probabilidades dependen del tráfico, turnos y parámetros supuestos.',
'BAIT Movistar tiene 283 llamadas y 10 abandonos históricos. El riesgo de incumplimiento es alto. La precisión de la estimación es limitada.',
'No se dispone de una serie histórica de agentes netos para validar el modelo. Los intervalos no incluyen ausentismo ni error sistemático del forecast.'])
tab(I,'06. Rangos','Variación por semana, día y media hora',intro+'Filtre por línea y escala. Las franjas sin llamadas quedan fuera. Un IC vacío indica que el modelo no separó la incertidumbre de la media del ruido de simulación.',
'Negocio y sede/179|Escala/94|Desde/110|Hasta/110|Inicio CT/88|Ofrecidas/100|'+rangehead,'llddtn'+'p'*12+'n',bounds,freeze=2,score=[6],risk=[12])
tab(I,'07. Mapa de servicio','Voz   /   Servicio por hora de llegada','NS estimado a 20 segundos en hora del centro. Rojo por debajo del 70%, ámbar de 70% a menos de 80%, verde desde 80%. Sin color cuando no hay llamadas.',
'Negocio y sede/170|Fecha/105|'+'|'.join(f'{8+t//2:02}:{t%2*30:02}/68'for t in range(26))+'|Con tráfico/90|Bajo meta/94','ld'+'q'*26+'nn',heat,freeze=2,heat=True)
tab(I,'08. Franjas críticas','Voz   /   Horas con más llamadas fuera de nivel','Se acumulan los 31 días por hora de llegada. Cada línea se ordena por llamadas que no entran en 20 s, incluidos los abandonos. La brecha se mide después de comidas.',
'Negocio y sede/175|Inicio CT/92|Llamadas/110|NS 20 s/102|Aband. ≥30 s/110|Días bajo meta/105|Días con tráfico/103|Brecha (h)/98|Pico necesario/104|Netos medios/101|Fuera de 20 s/115','ltnppnnhnhh',critical,freeze=1,score=[3],risk=[4])
tab(I,'Distribucion','Agentes programados y comidas',intro+'Las comidas equivalen a los minutos de ausencia divididos entre 30. La programación bruta determina el tope propuesto. La V2 agrupa Movistar dentro de BAIT Valle.',
baseh+'Programados/114|Comida (min)/109|Comidas equiv./110|Agentes netos/102|De prueba/96|Con ID/88|Horas tope/104|H de prueba/110|H netas/98|V2 bruta/92|Cambio (h)/102|Antes del recorte/110','ldtnnhhnnhhhnhn',distrib,freeze=3)
for i,row in enumerate(real,5):
 row[7:]=[F(None,f'IF(COUNT(E{i}:F{i})=2,{a},"")') for a in [f'MIN(E{i},F{i})/2',f'MAX(F{i}-E{i},0)/2',f'MAX(E{i}-F{i},0)/2',f'IF(E{i}>0,F{i}/E{i},"")',f'IF(E{i}>0,--(F{i}>=E{i}),"")']]+[F('Sin validar',f'IF(NOT(ISNUMBER(E{i})),"Sin validar",IF(E{i}=0,"Sin tope",IF(ISNUMBER(F{i}),IF(L{i}=1,"Cubre","Faltan"),"Pendiente")))'),F(None,f'IF(COUNT(E{i}:F{i})=2,F{i}-E{i},"")')]
tab(I,'RealTIME','Conexión observada y autorización del cliente','Capture los dos datos azules por intervalo. El tope de referencia usa la propuesta mientras no haya autorización. Solo se liquidan franjas con ambas capturas. Cero es un dato.',
baseh+'Propuesta/100|Solicitados/111|Conectados/115|Referencia/104|Facturable (h)/110|Exceso (h)/102|Faltante (h)/105|Conexión/99|Cubre 100%/108|Estado/120|Diferencia agentes/115','ldtnnnhhhhpnln',real,freeze=3,inputs=[4,5])
controls=[]
for g in lobs:
 i=5+g;l=dr(g,0);u=dr(g,31)-1
 def rt(c):return rng('RealTIME',c,l,u)
 controls.append([labels[g],F(0,'COUNT('+rt('E')+')'),F(0,'COUNT('+rt('L')+')'),F(0,'SUM('+rt('L')+')'),R(0,0,f'D{i}',f'C{i}'),F(0,'COUNTIF('+rt('M')+',"Pendiente")'),*[F(None,f'IF(COUNT({rt(k)})>0,SUM({rt(k)}),"")')for k in 'HIJ'],F('Pendiente',f'IF(C{i}=0,"Pendiente",IF(E{i}>=$K$16,"≥ meta","< meta"))'),None])
controls.append(['Total cuenta',*[F(0,f'SUM({k}5:{k}15)')for k in 'BCD'],R(0,0,'D16','C16'),F(0,'SUM(F5:F15)'),*[F(None,f'IF(COUNT({k}5:{k}15)>0,SUM({k}5:{k}15),"")')for k in 'GHI'],F('Pendiente','IF(C16=0,"Pendiente",IF(E16>=K16,"≥ meta","< meta"))'),.9])
tab(I,'Control real','Seguimiento de la meta del 90%','Indicador interno provisional. Cada intervalo con solicitud positiva y conexión registrada cuenta una vez. Se considera cubierto al conectar al menos lo solicitado.',
'Negocio y sede/177|Topes capturados/116|Evaluables/102|Cubiertos/106|% cubierto/108|Sin conexión registrada/127|Facturable (h)/117|Exceso (h)/103|Faltante (h)/110|Avance parcial/114|Meta global/98','lnnn­pnhhhlp'.replace('\u00ad',''),controls,freeze=1,nofilter=True,totals=[16],footer=[
'La tolerancia contractual está pendiente de confirmación. El avance se basa únicamente en las franjas con datos observados.',
'Con 50 solicitados y 55 conectados, se reconocen 25 horas en la media hora y quedan 2.5 horas de exceso sin compensación.'])
for g,name in zip(voice,['Fcst BAIT Mxl','Fcst BAIT Movistar','Fcst Sams Mxl','Fcst Sams Valle','TET General Voz']):
 tab(I,name,labels[g]+'   /   Pronóstico de voz',intro+('Ocho OpM de Valle. Se conservan las 5,539 llamadas identificadas en el forecast como BAIT Movistar. 'if g==2 else 'Atención en 20 segundos. ')+'Las cantidades esperadas admiten fracciones.',
 'Fecha/110|Inicio CT/91|Ofrecidas/98|AHT (s)/93|Programados/114|Comidas equiv./105|Netos/94|Necesarios/105|NS 20 s/94|Aband. ≥30 s/108|Aband. bruto/110|Atendidas/99|En 20 s/92|Aband. <30 s/110|Aband. total/109|Aband. ≥30 s (n)/113|ASA (s)/88|Faltante neto/100|Horas tope/97','dtnhnhhnppphhhhhhhh',fc[g],freeze=2,score=[8],risk=[9])
histor=[]
for k,h in D['hist'].items():
 i=len(histor)+5;t=h['tot'];dv=h['days']
 histor.append([k,min(dv)[0],max(dv)[0],len(dv),t['q'],t['ans'],t['ab'],t['short'],t['wait'],t['handle'],R(t['handle'],t['ans'],f'J{i}',f'F{i}'),R(t['wait'],t['ab'],f'I{i}',f'G{i}'),F(t['q']-t['ans']-t['ab'],f'E{i}-F{i}-G{i}')])
tab(I,'Histórico','Muestra de calibración de voz','Datos de entrada por Skill ID de Telvista, solo inbound. Se eliminan duplicados de fecha, franja y skill. El residuo reporta la diferencia entre encoladas y salidas registradas.',
'Grupo/146|Desde/114|Hasta/113|Días/74|En cola/104|Atendidas/110|Abandonos/102|Cortos/88|Espera total (s)/131|Manejo (s)/138|AHT (s)/95|Paciencia (s)/104|Residuo/89','lllnnnnnhhhhn',histor,nofilter=True,freeze=1)
notes(I,'Método','Cómo leer la propuesta','Enero 2027   /   Fuentes, supuestos y criterios de control. El archivo describe una simulación de la plantilla propuesta antes de la autorización de Walmart.',[
['Demanda','Adjunto del correo de Walmart. Se usa enero completo, por fecha y media hora en CT. Se integran 158,017 llamadas y 141,545 contactos de WhatsApp.','BAIT Voz del 1 de enero suma 2,701 llamadas. Movistar se separa de BAIT Mexicali y lo atienden los ocho OpM de Valle.'],
['Plantilla','El tope propuesto equivale al número de agentes programados. Comidas de 30 minutos en Mexicali y 40 en Valle reducen solo la capacidad de atención.','Las horas de prueba requieren cobertura efectiva. La simulación supone asistencia completa del personal programado.'],
['Nivel de servicio','En voz se dividen las llamadas atendidas en 20 segundos o menos entre todas las ofrecidas. En WhatsApp el umbral es 120 segundos. La meta es 80%.','Se suman cantidades esperadas antes de dividir. Un intervalo sin demanda no tiene tasa. Una franja al 100% conserva ese resultado.'],
['Abandono','El bruto incluye todas las llamadas sin atención. El neto excluye las que abandonan antes de 30 segundos. Se divide en ambos casos entre las llamadas ofrecidas.','Se usa 5% como referencia de análisis del neto. El ASA es la espera media de las atendidas, expresada en segundos.'],
['Motor de voz','Simulación de cola por orden de llegada con demanda Poisson y tiempos exponenciales de atención y paciencia. Capacidad neta cada cinco minutos.','La cola se conserva entre medias horas. Se atribuye cada resultado a la llegada. Si al cierre no se logra atender, se computa abandono.'],
['Duraciones','Se toma AHT de la V2 por intervalo y 700 s cuando falta en voz. Movistar usa 552.83 s de la muestra propia. La paciencia se estima por espera acumulada entre abandonos.','Se remuestrean días por día de semana. El AHT cambia con la muestra. La paciencia se estabiliza con un abandono de referencia.'],
['Incertidumbre','100 muestras de días históricos con 20 trayectorias mensuales cada una. El IC normal al 95% aproxima la media descontando la varianza de simulación.','El rango predictivo usa percentiles empíricos. Los IC se centran en las tasas ponderadas por el forecast. Se omiten IC sin variación identificable.'],
['Limitaciones','Sam’s comparte histórico entre sedes. Movistar y TET tienen muestras pequeñas. El histórico no permite probar la capacidad neta real por franja.','Los resultados son condicionales. Una probabilidad simulada del 100% no garantiza el resultado. No se modela error estructural en el volumen.'],
['WhatsApp','Erlang C aproxima el servicio con dos sesiones por agente neto, redondeadas a un entero. Se usan 720 segundos, salvo BAIT Valle con 2,400 segundos.','Bodega se reparte por proporción de la V2 en cada intervalo. En franjas sin referencia se usa 45/59 para Mexicali y el resto para Valle.'],
['Necesidad y brecha','Erlang C estima agentes para 80/20 o 80/120 sin abandono. La brecha suma solo faltantes positivos frente a agentes netos de la media hora.','El excedente de otra franja no compensa el déficit. La necesidad técnica no cambia el tope que debe aprobar el cliente.'],
['Seguimiento','Capture el requerimiento autorizado y la conexión en RealTIME. Cada media hora se factura sobre el menor valor de ambos dividido entre dos.','Control real mide la cobertura de intervalos observados. El criterio de conexión completa es interno hasta confirmar la tolerancia.'],
['Actualización','Los conteos esperados y las bandas son resultados de una simulación fija. Los porcentajes y los acumulados se calculan en Excel.','Si cambia la distribución, el tráfico o el AHT, vuelva a ejecutar el modelo para actualizar la simulación y el mapa.']])
write('intraday',I)
print('Intraday',len(I),len(detail),len(bounds))
for r in monthly:print(r[0],*[round(r[k][0],6)for k in (2,8)])
print('mov', [r for r in critical if r[0]==labels[2]][:3])

B=[];cb=[];pbd=[];pbw=[];pbm=[];lim=[];origjan=[];sites=[]
for g in lobs:
 nl=long(g);js=hc[g]-nl
 for d in days:
  i=len(pbd)+5
  v,h,p,n,*_=sums([g],d,d+1)
  pbd.append([labels[g],day(d),h,p,F(h-p,f'C{i}-D{i}'),n,F(h-n,f'C{i}-F{i}'),F(h*rate,f"C{i}*'Parámetros'!$B$5"),old[g,d].sum()/2,F(h-old[g,d].sum()/2,f'C{i}-I{i}'),v])
 for cuts,target in [(weeks,pbw),(plans,pbm)]:
  for j,(d,e) in enumerate(cuts):
   i=len(target)+5;v,h,p,n,*_=sums([g],d,e)
   def sumday(z,c):return F(z,'SUM('+rng('Por día',c,ds(g,d),ds(g,e)-1)+')')
   target.append([labels[g],day(d),day(e-1),sumday(h,'C'),sumday(p,'D'),F(h-p,f'D{i}-E{i}'),sumday(n,'F'),F(h*rate,f"D{i}*'Parámetros'!$B$5"),F((h-p)*rate,f"F{i}*'Parámetros'!$B$5"),sumday(v,'K')])
 i=g+5;v,h,p,n,*_=sums([g]);vv=old[g].sum()/2
 def sumcut(x,c,which='02. Por Semana',u=6):return F(x,'SUM('+rng(which,c,5+g*u,4+(g+1)*u)+')')
 cb.append([labels[g],hc[g],budget[g],F(adj[g],f"C{i}-D{i}*('Parámetros'!$B$6-'Parámetros'!$B$7)*'Parámetros'!$B$8"),nl,sumcut(h,'D'),R(h,adj[g],f'F{i}',f'D{i}'),sumcut(p,'E'),F(h-p,f'F{i}-H{i}'),F(h*rate,f"F{i}*'Parámetros'!$B$5"),F((h-p)*rate,f"I{i}*'Parámetros'!$B$5"),F(budget[g]-h,f'C{i}-F{i}'),R(h,budget[g],f'F{i}',f'C{i}'),sumcut(n,'G'),sumcut(vv,'I','Por día',31),F(h-vv,f'F{i}-O{i}'),F(h-adj[g],f'F{i}-D{i}'),F(p*rate,f"H{i}*'Parámetros'!$B$5")])
 cb[-1][3][1]=cb[-1][3][1].replace(f'-D{i}*',f'-E{i}*')
 origjan.append([labels[g],region(g),F(hc[g],f"'Forecast'!B{i}"),F(js,f'C{i}-E{i}'),F(nl,f"'Forecast'!E{i}"),*[F(agg(hours,[g],d,e),f"'Planeación'!D{5+g*5+w}")for w,(d,e) in enumerate(plans)],F(h,f'SUM(F{i}:J{i})'),F(h*rate,f"K{i}*'Parámetros'!$B$5"),F(h,f"'Forecast'!F{i}"),F(0,f'K{i}-M{i}')])
for i0,gg in enumerate([list(lobs),mxl,[g for g in lobs if g not in mxl]]):
 name=['Total cuenta','Mexicali','Valle'][i0];i=16+i0
 def addrows(src,ss):
  return [F(sum(r[j][0] if type(r[j])==list else r[j] for r in [src[g] for g in gg]),totalform(k,[g+5 for g in gg]))for k,j in ss]
 if i0==0:
  total=addrows(cb,[(c,j)for j,c in enumerate('ABCDEFGHIJKLMNOPQR') if j])
  total[5]=R(adj.sum(),adj.sum(),'F16','D16');total[11]=R(adj.sum(),budget.sum(),'F16','C16')
  cb.append([name,*total])
 origjan.append([name,'Ambas' if i0==0 else name,*addrows(origjan,[(c,j)for j,c in enumerate('ABCDEFGHIJKLMN') if j>1])])
tab(B,'Forecast','Walmart   /   Forecast de facturación     •     Enero 2027','Propuesta de Telvista en MXN sin IVA. Se compara el presupuesto original con el ajuste a 46 h y las horas programadas. La proyección incluye la cobertura de prueba.',
'Negocio y sede/171|Plantilla/78|H originales/99|H ajustadas/105|Agentes 46 h/90|H propuestas/104|% ajustado/95|H de prueba/102|H con ID/102|Importe propuesto/139|Importe con ID/136|H de diferencia/104|% original/102|H netas/107|H V2 corregida/109|Cambio vs. V2 (h)/114|Control (h)/98|Importe de prueba/137','lnhhnhphhmmhphhhhm',cb,nofilter=True,freeze=1,totals=[16],footer=[
'El ajuste de 48 a 46 horas reduce 856 horas en cuatro semanas completas. El primer corte incluye los tres días de enero y mantiene 24 horas en las jornadas largas.',
'Las horas con ID corresponden a personal identificado. Antes de comprometer el total hay que cubrir las horas de prueba y obtener el visto bueno de Walmart.',
'La tarifa y la duración semanal se indican en Parámetros. Los importes son proyecciones condicionadas a la autorización y a la conexión de cada media hora.',
'BAIT Valle incluye 59 personas y BAIT Movistar 8 OpM adicionales dentro de la misma plantilla de 67. La V2 incluía ambas líneas en BAIT Valle.',
'La comprobación en la columna Q compara la programación con el presupuesto ajustado. El saldo esperado es cero por línea.'])
for name,rows in [('02. Por Semana',pbw),('Planeación',pbm)]:
 tab(B,name,'Cortes de facturación' if rows is pbw else 'Semanas de planeación',intro+('De sábado a viernes. ' if rows is pbw else 'De lunes a domingo. ')+'Los cortes parciales incluyen solo días de enero. Las horas programadas incluyen comidas y los importes se expresan en MXN sin IVA.',
 'Negocio y sede/172|Desde/112|Hasta/112|H propuestas/117|H de prueba/112|H con ID/104|H netas/102|Importe propuesto/145|Importe con ID/143|Contactos/108','lddhhhhmmn',rows,freeze=2)
tab(B,'LOBs JAN','Plantilla y horas por sede','Conciliación de los cinco cortes de planeación con los seis cortes de facturación. Se mantiene el total de agentes requerido en cada línea durante toda la semana.',
'Negocio y sede/175|Sede/110|Plantilla/86|A 39 h/86|A 46 h/86|H del 1 al 3/97|H del 4 al 10/99|H del 11 al 17/101|H del 18 al 24/104|H del 25 al 31/101|Horas del mes/110|Importe MXN/141|H en cortes/109|Control (h)/102','llnnnhhhhhhmhh',origjan,freeze=1,nofilter=True,totals=[16,17,18])
tab(B,'Por día','Base diaria de programación',intro+'Agregados por negocio del Intraday. La columna de prueba identifica las horas que aún requieren cobertura con agentes reales.',
'Negocio y sede/171|Fecha/115|H propuestas/108|H de prueba/105|H con ID/104|H netas/96|H en comida/104|Importe MXN/141|H V2 corregida/118|Cambio (h)/105|Contactos/105','ldhhhhhmhhn',pbd,freeze=2)
tab(B,'Parámetros','Criterios económicos y operativos','Corte del 18 de diciembre de 2026. Valores base de la propuesta y comprobaciones del presupuesto. El ajuste de jornada solo afecta a BAIT Mexicali y Sam’s Mexicali.',
'Concepto/264|Valor/148|Unidad/165|Origen y alcance/599','lhll',[
['Tarifa por hora',rate,'MXN sin IVA','Proyección Telvista Facturación Enero 2027, hoja LOBs JAN. Se multiplica por las horas brutas propuestas.'],
['Jornada de origen',48,'h por semana','Presupuesto del cliente para 72 agentes de BAIT Mexicali y 35 de Sam’s Mexicali.'],
['Jornada ajustada',46,'h por semana','Criterio de planeación solicitado para enero. Las otras 305 personas tienen una jornada de 39 horas.'],
['Semanas completas',4,'semanas','Del 4 al 31 de enero. Del día 1 al 3 se conservan 24 horas o 19.5 horas según jornada.'],
['Presupuesto',F(budget.sum()*rate,"'Forecast'!C16*B5"),'MXN sin IVA','Estimación de origen a partir de la plantilla, antes del ajuste de jornada.'],
['Diferencia',F(856*rate,"'Forecast'!L16*B5"),'MXN sin IVA','Importe asociado exclusivamente a la reducción de la jornada semanal.'],
['Horas en el resumen V2',74571.5,'h','El resumen de origen incluye la semana 6 de Mexicali en Sam’s Valle.'],
['Duplicación de Sam’s',258,'h','La fórmula en G41 de la vista semanal de origen se excluye del recálculo.'],
['V2 conciliada',F(74313.5,'B11-B12'),'h','Base para comparar el detalle por media hora antes de optimizar horarios.'],
['Diferencia V2',F(0,"B13-'Forecast'!O16"),'h','La base corregida debe coincidir con la suma del detalle original.']],notes=True,nofilter=True,freeze=1)
write('forecast',B)

from medir import base as basehours_temp
P=[];res=[];weeksum=[];per=[];au=[];bench=[]
def origin(r):return 'Facturación' if r['org']==11 else 'OpM' if r['g']==2 else r['source']
workrows=sorted(sched['out'],key=lambda r:(r['g'],r['w'],r['id'],r['d']))
from itertools import groupby
totals1=[];totals2=[]
def tr(t):return t/1440 if t is not None else None
for g in lobs:
 a0=len(weeksum)+5
 for w,(d,e) in enumerate(plans):
  group=[r for r in workrows if r['g']==g and r['w']==w]
  s0=len(au)+5
  for id,gen in groupby(group,key=lambda x:x['id']):
   rr=list(gen);r=rr[0];exp=r['weekly'] if w else (24 if r['weekly']==46 else 19.5)
   s=len(per)+5
   for x in rr:
    i=5+len(per);op='a' in x;mov=x['avail']!=x['raw']
    ts=[tr(z)for z in (x['raw'] or (None,None))+(x['avail'] or [None,None])] if x['raw'] else [None]*4
    if op:
     aa,bb,ma,mb,a0x,b0x=[x[k] for k in ('a','b','meal','back','a0','b0')]
     ctr=[tr(t)for t in [aa,ma,mb,bb]]
     mh=mb-ma;hour=(bb-aa)/60;prev=(b0x-a0x)/60
     controls=[F(hour,f'ROUND((K{i}-H{i})*24,4)'),F(mh,f'ROUND((J{i}-I{i})*1440,0)'),F(hour-mh/60,f'L{i}-M{i}/60')]
     controls+=[*ts,tr(a0x),tr(b0x),F(prev,f'ROUND((T{i}-S{i})*24,4)'),F(prev-hour,f'U{i}-L{i}'),'Festivo' if mov else 'Habitual',F('OK',f'IF(AND(H{i}>=Q{i}-0.000001,K{i}<=R{i}+0.000001,ROUND((I{i}-H{i})*1440,0)>=120,ROUND((K{i}-J{i})*1440,0)>=120,M{i}={30 if g in mxl else 40},IF(G{i}=39,L{i}=6.5,AND(L{i}>=6,L{i}<=8))),"OK","Revisar")')]
    else:
     ctr=[None]*4;controls=[0,0,0,*ts,None,None,0,0,'Habitual','Descanso']
    per.append([labels[g],day(x['d']),w+1,id,x['emp'] or None,origin(x),x['weekly'],*ctr,*controls])
   u=len(per)+4;i=len(au)+5
   au.append([labels[g],w+1,day(d),day(e-1),id,origin(r),r['weekly'],F(work[id,w],f"COUNT('Turnos'!H{s}:H{u})"),F(basehours_temp[id,w],f"SUM('Turnos'!U{s}:U{u})"),F(H[id,w],f"SUM('Turnos'!L{s}:L{u})"),exp,F(0,f'J{i}-K{i}'),F('OK',f'IF(AND(L{i}=0,H{i}={6 if w else 3},COUNTIF(\'Turnos\'!X{s}:X{u},"Revisar")=0),"OK","Revisar")')])
  s1=len(au)+4;i=len(weeksum)+5
  n=hc[g];t=sum(1 for r in group if r['d']==d and not r['emp']);l=long(g)
  h=agg(hours,[g],d,e);p=agg(trial,[g],d,e)
  weeksum.append([labels[g],w+1,day(d),day(e-1),n,F(n,f"COUNTA('Control semanal'!E{s0}:E{s1})"),F(t,f'COUNTIF(\'Control semanal\'!F{s0}:F{s1},"Prueba")'),F(n-t,f'F{i}-G{i}'),F(l,f"COUNTIF('Control semanal'!G{s0}:G{s1},46)"),F(n-l,f'F{i}-I{i}'),F(h,f"SUM('Control semanal'!J{s0}:J{s1})"),F(p,f'SUMIF(\'Control semanal\'!F{s0}:F{s1},"Prueba",\'Control semanal\'!J{s0}:J{s1})'),F(0,f'F{i}-E{i}'),F('OK',f'IF(AND(M{i}=0,I{i}={l},COUNTIF(\'Control semanal\'!M{s0}:M{s1},"Revisar")=0),"OK","Revisar")')])
 a1=len(weeksum)+4;i=5+len(res)
 h=agg(hours,[g]);p=agg(trial,[g]);v=agg(productive,[g])
 res.append([labels[g],hc[g],hc[g]-long(g),long(g),*[F(weeksum[a0-5+j][6][0],f"'Plantilla semanal'!G{a0+j}")for j in range(5)],F(h,f"SUM('Plantilla semanal'!K{a0}:K{a1})"),F(p,f"SUM('Plantilla semanal'!L{a0}:L{a1})"),F(h-p,f'J{i}-K{i}'),v,F('OK',f'IF(COUNTIF(\'Plantilla semanal\'!N{a0}:N{a1},"Revisar")=0,"OK","Revisar")')])
res.append(['Total cuenta',*[F(sum(r[j][0] if isinstance(r[j],list)else r[j]for r in res),f'SUM({c}5:{c}15)')for j,c in enumerate('ABCDEFGHIJKLM')if j],F('OK','IF(COUNTIF(N5:N15,"Revisar")=0,"OK","Revisar")')])
for person in D['pool']+[dict(g=1,id='P02-14',emp='',origin='Prueba',win=[[540,1140]]*7,limit=9)]:
 id=person['id'];g=person['g'];chosen=[r for r in workrows if r['id']==id];role='Facturación' if g==11 else labels[g]
 def describe(t):
  return 'Libre' if not t else '–'.join(f'{x//60:02}:{x%60:02}' for x in t)
 bench.append([id,role,person['origin'] if g!=11 else 'Facturación',len(set(r['w']for r in chosen)),*[next((labels[r['g']]for r in chosen if r['w']==w),'Sin asignar')for w in range(5)],*[describe(t) for t in person['win']],person['limit']])
tab(P,'Resumen interno','WFM   /   Programación de agentes     •     Enero 2027','Uso interno. P1 a P5 indican perfiles de prueba incluidos en la plantilla, por corte de planeación. Las semanas completas van de lunes a domingo. Horarios en CT.',
'Negocio y sede/175|Plantilla/90|A 39 h/81|A 46 h/81|P1 • 1–3/81|P2 • 4–10/87|P3 • 11–17/89|P4 • 18–24/91|P5 • 25–31/92|Horas tope/108|H de prueba/106|H con ID/106|H netas/105|Control/104','lnnnnnnnnhhhhl',res,nofilter=True,freeze=1,totals=[16],footer=[
'Los códigos que empiezan por P corresponden a perfiles de prueba. Deben sustituirse antes de confirmar la cobertura. BAIT Valle usa 14 en el primer corte y 13 en los demás.',
'BAIT Movistar conserva los ocho OpM. Cada semana se reasigna una persona de Facturación a TET Voz y dos a TET WhatsApp. El resto queda sin asignación.',
'Turnos detalla jornadas, comidas y disponibilidades convertidas a CT. El control semanal verifica días, horas y excepciones por persona.'])
tab(P,'Plantilla semanal','Asignación por semana de planeación','El primer corte incluye solo el 1 al 3 de enero. Cada línea mantiene su plantilla exacta. El control compara la asignación, la jornada larga y las incidencias individuales.',
'Negocio y sede/175|Corte/79|Desde/110|Hasta/110|Objetivo/85|Asignados/99|Prueba/84|Con ID/84|A 46 h/81|A 39 h/81|Horas tope/105|H de prueba/106|Diferencia/95|Control/110','lnddnnnnnnhhnl',weeksum,freeze=2)
tab(P,'Turnos','Turnos individuales en hora del centro','Uso interno. Disponibilidad de Mexicali desplazada dos horas a CT. Las columnas P y Q muestran la disponibilidad efectiva según la posición de los campos indicados en el encabezado.'.replace('Las columnas P y Q muestran la disponibilidad efectiva según la posición de los campos indicados en el encabezado.','Las columnas O y P muestran la ventana original en CT. Solo se reubica la del 1 de enero.'),
'Negocio y sede/173|Fecha/111|Corte/75|ID NICE/103|Empleado/101|Origen/114|H semanales/97|Entrada/90|Comida/90|Regreso/90|Salida/90|H brutas/89|Comida min/98|H netas/88|Disp. inicio/96|Disp. fin/96|Desde CT/93|Hasta CT/94|Base inicio/94|Base fin/94|H base/91|Recorte h/96|Ventana/104|Control/97','ldnlllntttthnhtttttthhll',per,freeze=2)
tab(P,'Control semanal','Conciliación de jornada por persona','Se plantean 46 horas y se recortan a 6.5 diarias cuando corresponde. El primer corte usa tres días de enero y no permite comprobar la parte de diciembre.',
'Negocio y sede/175|Corte/76|Desde/109|Hasta/109|ID NICE/104|Origen/119|Jornada/88|Días/75|H base/94|H finales/98|H objetivo/100|Diferencia/98|Control/104','lnddllnnhhhhl',au,freeze=2)
tab(P,'Disponibilidad','Universo considerado y selección semanal','Origen en Active List y disponibilidad NICE. Las ventanas se muestran en CT antes de la excepción del 1 de enero. P02-14 solo se habilitó para el primer corte.',
'ID NICE/103|Grupo de origen/173|Tipo/115|Cortes/80|1–3 ene/162|4–10 ene/162|11–17 ene/162|18–24 ene/162|25–31 ene/162|Lunes/116|Martes/116|Miércoles/116|Jueves/116|Viernes/116|Sábado/116|Domingo/116|Máx. días seguidos/112','llln'+'l'*12+'n',bench,freeze=1)
write('interno',P)
print('Turnos',len(per),len(au),len(bench))


# Financial reference from the authorized version, with its weekly headcount and hours.
import openpyxl
from pathlib import Path
src=next(Path('PROYECCION AUTORIZADA DEL CLIENTE Y HORAS').glob('Proyeccion*2027.xlsx'))
origbook=openpyxl.load_workbook(src,read_only=True,data_only=True)
refrows=list(origbook['LOBs JAN'].values)
assert np.isclose(refrows[4][15],budget.sum()) and np.isclose(refrows[4][23],budget.sum()*rate)
ref=[]
for i,(n,gg) in enumerate([(7,[8]),(8,[6]),(9,[4]),(10,[9,10]),(11,[1,2]),(12,[7]),(13,[5]),(14,[3]),(15,[0]),(16,[0])],5):
 r=refrows[n-1];hrs=r[15];loss=8*r[2] if n in (14,15) else 0
 name=labels[gg[0]] if len(gg)==1 else ('TET Valle' if n==10 else 'BAIT Valle y OpM')
 if n>=15:name+='  •  '+('48 h' if n==15 else '39 h')
 ref.append([name,n,*r[2:7],*r[9:14],F(hrs,f'SUM(H{i}:L{i})'),F(loss,f"C{i}*('Parámetros'!$B$6-'Parámetros'!$B$7)*'Parámetros'!$B$8")if loss else 0,F(hrs-loss,f'M{i}-N{i}'),F((hrs-loss)*rate,f"O{i}*'Parámetros'!$B$5")])
ref.append(['Total cuenta',None,*[F(sum(r[j][0] if isinstance(r[j],list)else r[j]for r in ref),f'SUM({k}5:{k}14)')for j,k in enumerate('ABCDEFGHIJKLMNOP')if j>=2]])
tab(B,'Presupuesto de origen','Conciliación con la plantilla de Walmart','Mismos grupos del presupuesto de origen. La segunda columna muestra la fila de LOBs JAN en el archivo recibido. El ajuste se concentra en 107 personas.',
'Negocio de origen/205|Fila origen/84|HC 1–3/84|HC 4–10/84|HC 11–17/87|HC 18–24/87|HC 25–31/87|H 1–3/97|H 4–10/97|H 11–17/98|H 18–24/98|H 25–31/98|H originales/107|Ajuste (h)/96|H ajustadas/109|Importe MXN/145','lnnnnnnhhhhhhhhm',ref,totals=[15],freeze=1,nofilter=True)
origbook.close()
for g in lobs:
 row=cb[g];i=g+5
 r=[13,9,9,12,7,11,6,10,5,8,8][g]
 f=f"'Presupuesto de origen'!M{r}"
 if g==0:f="SUM('Presupuesto de origen'!M13:M14)"
 if g in [1,2,9,10]:f+=f"*B{i}/'Presupuesto de origen'!C{r}"
 row[2]=F(budget[g],f)
budgetview=[];fd=[]
for j,g in enumerate([*voice,'total']):
 gg=[g] if g!='total' else voice
 name=labels[g] if g!='total' else 'Total voz'
 if g!='total':
  for d in days:
   i=len(fd)+5
   a0,h,p,n,gd,an,ab,sh,na,wt,ld,df=sums(gg,d,d+1)
   fd.append([name,day(d),F(a0,f"'Por día'!K{ds(g,d)}"),gd,ab,sh,F(na,f'E{i}-F{i}'),R(gd,a0,f'D{i}',f'C{i}'),R(na,a0,f'G{i}',f'C{i}'),R(ab,a0,f'E{i}',f'C{i}'),F(an,f'C{i}-E{i}'),wt,R(wt,an,f'L{i}',f'K{i}')])
 i=5+j
 a0,h,p,n,gd,an,ab,sh,na,wt,ld,df=sums(gg);s=S[str(g)]['month']
 def loc(y,c,h):
  if g=='total':return F(y,f'SUM({h}5:{h}9)')
  return F(y,'SUM('+rng('Voz diaria',c,5+j*31,35+j*31)+')')
 budgetview.append([name,loc(a0,'C','B'),R(gd,a0,f'K{i}',f'B{i}'),s[3],s[4],R(na,a0,f'L{i}',f'B{i}'),s[9],s[10],R(ab,a0,f'M{i}',f'B{i}'),R(wt,an,f'O{i}',f'N{i}'),loc(gd,'D','K'),loc(na,'G','L'),loc(ab,'E','M'),loc(an,'K','N'),loc(wt,'L','O')])
tab(B,'Servicio de voz','Llamadas   /   Desempeño previsto','Rango predictivo central del 95% para enero. Las proyecciones suponen que se cubren todos los puestos, incluidos los de prueba. Ver el Intraday para el análisis estadístico.',
'Negocio y sede/172|Llamadas/106|NS 20 s/98|NS inferior/101|NS superior/102|Aband. ≥30 s/108|Ab. inferior/98|Ab. superior/100|Aband. bruto/110|ASA (s)/94|En 20 s/110|Aband. ≥30 s (n)/121|Aband. total/110|Atendidas/105|Espera (s)/119','lnppppppphhhhhn',budgetview,freeze=1,nofilter=True,totals=[10],score=[2],risk=[5],footer=[
'BAIT Movistar queda por debajo del 80% a 20 segundos. Cinco de sus ocho OpM inician su disponibilidad a las 13:00 CT en una jornada normal.',
'El abandono neto excluye las salidas antes de 30 segundos y se divide entre todas las llamadas ofrecidas. El bruto incluye también los abandonos cortos.',
'Cada proyección pondera por llamadas. Los límites son percentiles de 2,000 simulaciones, sujetos al pronóstico, la paciencia y los horarios utilizados.'])
B.insert(1,B.pop())
tab(B,'Voz diaria','Voz   /   Proyección diaria por línea','Las cantidades de llamadas atendidas y abandonadas son valores esperados y admiten fracciones. El tiempo medio de espera de las atendidas se expresa en segundos.',
'Negocio y sede/173|Fecha/111|Llamadas/100|En 20 s/100|Aband. total/105|Aband. <30 s/106|Aband. ≥30 s/110|NS 20 s/94|% ≥30 s/92|% bruto/92|Atendidas/104|Espera (s)/103|ASA (s)/87','ldnhhhhppphhh',fd,freeze=2,score=[7],risk=[8])
write('forecast',B)
