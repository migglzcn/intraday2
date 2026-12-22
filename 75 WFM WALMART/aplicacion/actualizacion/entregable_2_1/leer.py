from pathlib import Path
from io import BytesIO
import datetime as dt,json,sys
from collections import Counter,defaultdict
from importador import necesarios
dest=Path('.local/calculo')
carpeta=Path('../../actualizaciones')
def latest(pattern):return max(carpeta.glob(pattern),key=lambda p:p.stat().st_mtime_ns)
def readbuf(p):return p.read_bytes()
import openpyxl

import hashlib,datetime
def readbuf(p):return p.read_bytes()

from collections import Counter,defaultdict
from openpyxl.utils import get_column_letter as cl
import datetime as dt

alpath=max((f for folder in (carpeta,Path('../ACTIVE LIST')) for f in folder.glob('*') if 'active list' in f.name.lower() and f.suffix.lower() in ('.xlsx','.xlsm') and not f.name.startswith('~$')),key=lambda f:f.stat().st_mtime_ns)
print('Active List',alpath,dt.datetime.fromtimestamp(alpath.stat().st_mtime))
albuf=readbuf(alpath)
albook=openpyxl.load_workbook(BytesIO(albuf),read_only=True,data_only=True,keep_links=False)

def val(v):
 if v==None:return ''
 if isinstance(v,(float,)) and v.is_integer():v=int(v)
 return str(v).strip()
assert [next(albook['Agentes'].iter_rows(min_row=4,max_row=4,values_only=True))[j] for j in (4,8)]==['Role','Status']
al={i:{k:val(r[openpyxl.utils.column_index_from_string(k)-1]) for k in ['B','E','F','G','H','I','N','O','AN']} for i,r in enumerate(albook['Agentes'].iter_rows(min_row=5,max_col=45,values_only=True),5) if any(r[j] for j in [1,4,6,8,16])}

roles_admitidos={'Agente','Agente en Capacitacion'}
for t in al.values():
 if t['E']=='Agente en Capacitación':t['E']='Agente en Capacitacion'
active={i:t for i,t in al.items() if t['I']=='Activo' and t['E'] in roles_admitidos}

def parse_date(x):return openpyxl.utils.datetime.from_excel(x) if isinstance(x,(int,float)) else x
tr=defaultdict(list)
for i,r in enumerate(albook['Validacion TRESS'].iter_rows(min_row=2,max_col=27,values_only=True),2):
 if r[2]!=None:tr[val(r[2])].append([i]+[parse_date(r[k-1]) if k in (16,25,26,27) else r[k-1] for k in [2,5,6,8,9,16,18,24,25,26,27]])

cutoff=dt.datetime(2026,12,21,23,59,59)
current={k:max((x for x in v if x[6]<=cutoff),key=lambda x:(x[6],x[9],x[0]),default=None) for k,v in tr.items()}
def stat(t):
 x=current.get(t['B'])
 if not x:return '?'
 if x[10] and x[9] <= x[10] <=cutoff:return 'baja'
 return 'si' if x[8]=='S' else 'N sin baja'
def stage(t):
 x=current.get(t['B'])
 return x[4] if x else '?'


dpath=latest('*Disp*.xlsx')
dbuf=readbuf(dpath)
disp=openpyxl.load_workbook(BytesIO(dbuf),data_only=True,read_only=True)
rows=list(disp.active.values)

agents={};a=None
for i,r in enumerate(rows,1):
 fa=r[0] or ''
 if fa.startswith('Weekly Rule:'): rule=fa.split(':',1)[1].strip().split(' ')[0]
 elif fa.startswith('Agent:'):
  key=fa.split(' ')[1]
  assert key not in agents
  a={'id':key,'rule':rule,'row':i,'slots':{},'status':''}
  agents[key]=a
 elif r[3]:
  k,v=r[3].split(':',1)
  a[k]=v.strip()
 elif r[1]=='Agent Availability':
  a['status']=r[6]
 elif r[1]:a['slots'][r[1].strip(':')]=r[4]
def duration(x):
 if not x:return 0
 t1,t2=[dt.datetime.strptime(t,'%I:%M %p') for t in x.split(' - ')]
 return (t2-t1).total_seconds()/3600

for a in agents.values():a['av']=any(a['slots'].values());a['emp']=a['id'][2:].lstrip('0')
empN={a['emp']:k for k,a in agents.items() if k[:2] in ['20','30']}
def getn(t):
 return agents.get(('20' if t['AN']=='Mxl' else '30')+t['B'].zfill(5))
def sig(t):
 a=getn(t)
 if not a: return '-'
 if not a['av']:return 'sin disp'
 return a['rule']

import math
def gkey(t):return (t['G'],t['AN'])
def isfloor(t):return stage(t).strip() in ('OPERA','TB')
def istrng(t):return stage(t).strip() in ('CG','CG1')
def isp(t):return getn(t) and getn(t)['av'] and getn(t)['status'].strip().lower().endswith('approved')
def islob(t,l):return gkey(t)==l and not t["H"].startswith('Facturaci')
def durs(t):
 return sorted([duration(x) for x in getn(t)['slots'].values()],reverse=True)
def has39(t):return len(durs(t))>=6 and durs(t)[5]>=6.5
def has46(t):return len(durs(t))>=6 and durs(t)[5]>=6 and sum(min(8,math.floor(x*2)/2) for x in durs(t)[:6])>=46

def clock(v):
 return f"{v//60:02}:{v%60:02}"
def window(t,day):
 s=getn(t)['slots'].get(day,'')
 if not s:return ()
 off=120 if t['AN']=='Mxl' else 0
 return tuple(m.hour*60+m.minute+off for m in [dt.datetime.strptime(q,'%I:%M %p') for q in s.split(' - ')])
def wint(t,day):
 w=window(t,day)
 return '-'.join(clock(x) for x in w) if w else 'LIBRE'
def width(t,day,begin=600,end=1140):
 w=window(t,day)
 if not w:return 0
 return max(min(w[1],end)-max(w[0],begin),0)
def poolgroup(t):
 if t['H']=='OpM':return 'Movistar'
 if t['G']=='TET':return 'TET '+t['H'][:4]
 return t['G']+' '+t['AN']

import re
D=json.loads(Path('../.wfm_enero/datos.json').read_text())
D['pool']=[]
groups=['BAIT Mxl','BAIT CDMX','Movistar','SAMS Mxl','SAMS CDMX','BODEGA Mxl','BODEGA CDMX','WALMART Mxl','WALMART CDMX','TET Voz','TET CD','TET Fact']
classpath=latest('Clases*.xlsx')
seen=set()
issues=[]
for t in active.values():
 assert t['B'] and t['B'] not in seen
 seen.add(t['B'])
 g=groups.index(poolgroup(t))
 if stat(t)=='baja' or not isp(t):
  issues.append([t['B'],groups[g],t['E'],'Baja en TRESS' if stat(t)=='baja' else 'Sin disponibilidad aprobada'])
  continue
 assert not t['N'] or t['N'][:10]<'2027-01-01'
 agent=getn(t)
 D['pool'].append(dict(id=agent['id'],emp=t['B'],g=g,role=t['E'],origin='Activo',group=t['F'],
  limit=int(agent['Consecutive days to work'].split()[-1]),win=[window(t,k) for k in ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']]))
def hm(t):
 return int(t[:2])*60+int(t[2:])
def franja(s):
 return tuple(map(hm,s.split('-')))
clases=[]
for r in openpyxl.load_workbook(classpath,data_only=True,read_only=True)['Data'].iter_rows(min_row=3,values_only=True):
 if not r[1]:continue
 g={'BAIT':0,'BAIT CV':1,'SAMS MXL':3,'BODEGA AURRERA MXL':5,'BODEGA AURRERA CV':6,'W2 MXL':7,'W2 CV':8}[r[3]]
 shift=120 if r[1]=='MEXICALI' else 0
 assert (g in D['mxl'])==bool(shift) and r[6]<=r[11]<r[12] and r[14]=='Domingos'
 avail=[(int(n),hm(a)+shift,hm(b)+shift) for n,a,b in re.findall(r'(?<!\d)(\d{1,2})\s*(?:agentes)?\)?\s*(?:de\s*)?(\d{4})-(\d{4})',r[9])]
 assert sum(a[0] for a in avail)==r[8],(r[9],avail)
 amount=r[8] if r[10] is None else r[10]
 key=f"C{g+1:02}-{int(r[4]):02}"
 assert not any(int(re.search(r'(\d+)$',p['group']).group(1))==int(r[4]) for p in D['pool'] if p['g']==g and re.search(r'(\d+)$',p['group']) and p['role']!='Agente')
 tb=[v+shift for v in franja(r[13])]
 entry=dict(key=key,op=D['labels'][g],clase=r[4],g=g,cantidad=amount,contrato=str(r[6].date()),tb=str(r[11].date()),go=str(r[12].date()),ventana=tb,grupos=avail)
 clases.append(entry)
 j=0
 for n,a,b in avail:
  for k in range(n):
   j+=1
   if j>amount or r[11].date()>dt.date(2027,1,31):continue
   D['pool'].append(dict(g=g,id=f'{key}-{j:02}',origin='Clase',group=key,emp='',role='Proyección',limit=9,
    first=(r[11].date()-dt.date(2027,1,1)).days,go=(r[12].date()-dt.date(2027,1,1)).days,tb=tb,win=[[a,b]]*7))
for g in range(11):
 for d in range(31):
  D['req'][g][d]=[necesarios(v,s,g in D['voice']) for v,s in zip(D['vol'][g][d],D['aht'][g][d])]
D['listado']=[[t['B'],t['I'],t['E'],poolgroup(t),getn(t)['id'] if isp(t) else ''] for t in active.values()]
D['clases']=clases
D['issues']=issues
D['roles']=Counter(t['E']for t in active.values())
D['fuentes']=[p.name for p in [alpath,dpath,classpath]]
print(D['roles'],len(issues),Counter(p['origin'] for p in D['pool']),sum(c['cantidad'] for c in clases))
(dest/'datos.json').write_text(json.dumps(D,ensure_ascii=False))
