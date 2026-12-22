import json, numpy as np, statistics, random
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import openpyxl

import hashlib,datetime
def readbuf(p):return p.read_bytes()

from collections import Counter,defaultdict
from openpyxl.utils import get_column_letter as cl
import datetime as dt

alpath=next(Path('ACTIVE LIST').glob('*.xlsm'))
albuf=readbuf(alpath)
albook=openpyxl.load_workbook(BytesIO(albuf),read_only=True,data_only=True,keep_links=False)

def val(v):
 if v==None:return ''
 if isinstance(v,(float,)) and v.is_integer():v=int(v)
 return str(v).strip()
al={i:{k:val(r[openpyxl.utils.column_index_from_string(k)-1]) for k in ['B','E','F','G','H','I','J','N','O','P','Q','T','AJ','AK','AN','AO','AS']} for i,r in enumerate(albook['Agentes'].iter_rows(min_row=5,max_col=45,values_only=True),5) if any(r[j] for j in [1,4,6,8,16])}

active={i:t for i,t in al.items() if t['I']=='Activo' and t['E'] in ('Agente','Agente en Capacitacion')}

tr=defaultdict(list)
for i,r in enumerate(albook['Validacion TRESS'].iter_rows(min_row=2,max_col=27,values_only=True),2):
 if r[2]!=None:tr[val(r[2])].append([i]+[r[k-1] for k in [2,5,6,8,9,16,18,24,25,26,27]])

cutoff=dt.datetime(2026,12,18,23,59,59)
current={k:max((x for x in v if x[6]<=cutoff),key=lambda x:(x[6],x[9],x[0]),default=None) for k,v in tr.items()}
def stat(t):
 x=current.get(t['B'])
 if not x:return '?'
 if x[10] and x[9] <= x[10] <=cutoff:return 'baja'
 return 'si' if x[8]=='S' else 'N sin baja'
def stage(t):
 x=current.get(t['B'])
 return x[4] if x else '?'
net={i:t for i,t in active.items() if stat(t)!='baja'}
ok={i:t for i,t in active.items() if stat(t)=='si'}
dpath=next(Path('DISPONIBILIDAD').glob('*.xlsx'))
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
 return agents.get(empN.get(t['B']))
def sig(t):
 a=getn(t)
 if not a: return '-'
 if not a['av']:return 'sin disp'
 return a['rule']

import math
targets={('BAIT','Mxl'):153,('BAIT','CDMX'):67,('SAMS','Mxl'):35,('SAMS','CDMX'):18,('BODEGA','Mxl'):45,('BODEGA','CDMX'):14,('WALMART','Mxl'):30,('WALMART','CDMX'):30,('TET','CDMX'):20}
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
prime=defaultdict(list)
for i,t in ok.items():
 if isfloor(t) and isp(t):prime[poolgroup(t)].append(t)
wds=['Sat','Sun','Mon','Tue','Wed','Thu','Fri']
import struct,datetime
p0,p=sorted(Path('INTRADAY').glob('*.xlsb'))
z=ZipFile(BytesIO(readbuf(p)))
z0=ZipFile(BytesIO(readbuf(p0)))
def records(b):
 start=0
 while start<len(b):
  tag=b[start]; start+=1
  if tag&128:
   tag=(tag&127)|(b[start]<<7);start+=1
  size=0;shift=0
  while True:
   x=b[start];start+=1;size|=(x&127)<<shift;shift+=7
   if not x&128:break
  yield tag,b[start:start+size]
  start+=size
def u(b,i=0):return struct.unpack_from('<I',b,i)[0]
def s(b,i):return b[i+4:i+4+2*u(b,i)].decode('utf-16le',errors='replace')
def rk(b):
 x=u(b,8)
 v=(struct.unpack('<i',struct.pack('<I',x))[0]>>2) if x&2 else struct.unpack('<d',struct.pack('<II',0,x&0xfffffffc))[0]
 return v/100 if x&1 else v
names=[s(b,12+2*u(b,8)) for t,b in records(z.read('xl/workbook.bin')) if t==156]
ss=[s(b,1) for t,b in records(z.read('xl/sharedStrings.bin')) if t==19]
def getrows(n):
 data=defaultdict(dict)
 for tag,b in records(z.read(f'xl/worksheets/sheet{n}.bin')):
  if tag==0: row=u(b)+1
  elif 2<=tag<=11:
   col=u(b)+1
   if tag==2: v=rk(b)
   elif tag in (5,9): v=struct.unpack_from('<d',b,8)[0]
   elif tag in (6,8): v=s(b,8)
   elif tag==7: v=ss[u(b,8)]
   elif tag in (3,11): v='ERROR'+str(b[8])
   else:v=bool(b[8])
   if v!='':data[row][col]=v
 return data
cat=openpyxl.load_workbook(BytesIO(readbuf(next(Path('LISTADO DE SKILLS').glob('*.xlsx')))),read_only=True,data_only=True)

import csv
p0=list(Path('DATA DE ENTRADA').glob('*.CSV'))
def readit(p):
 try:s=readbuf(p).decode('utf-8-sig')
 except UnicodeDecodeError:s=readbuf(p).decode('cp1252')
 return csv.DictReader(s.splitlines())

from collections import defaultdict, Counter
sk={str(r[0]):tuple(str(v or '').strip() for v in r[1:9]) for r in cat['General'].iter_rows(min_row=2,max_col=9,values_only=True) if str(r[8]).strip().upper()=='TELVISTA' and str(r[4]).strip().upper()=='INBOUND'}
def vf(v):
 try:return float(v.replace(',',''))
 except:return 0
import email,email.policy
e=email.message_from_bytes(readbuf(next(Path('FEEDBACK DEL CLIENTE').glob('*.eml'))),policy=email.policy.default)
m=e.get_body(preferencelist=('plain','html')).get_content()
att=next(f for f in e.iter_attachments() if f.get_filename().endswith('.xlsx'))
fund=att.get_payload(decode=True)
wb=openpyxl.load_workbook(BytesIO(fund),read_only=True,data_only=True,keep_links=False)

W=Path('.wfm_enero')
def save(n,o): (W/n).write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')),encoding='utf8')
groups=['BAIT Mxl','BAIT CDMX','Movistar','SAMS Mxl','SAMS CDMX','BODEGA Mxl','BODEGA CDMX','WALMART Mxl','WALMART CDMX','TET Voz','TET CD','TET Fact']
labels=['BAIT Mexicali','BAIT Valle','BAIT Movistar','Sam’s Mexicali','Sam’s Valle','Bodega Mexicali','Bodega Valle','W2 Mexicali','W2 Valle','TET Voz','TET WhatsApp']
hc=[153,59,8,35,18,45,14,30,30,10,10]
voice=[0,2,3,4,9]
mxl=[0,3,5,7]
# use full composite ID matched to site (never import emails or passwords)
pool=[]
for g,gn in enumerate(groups):
 for t in prime[gn]:
  a=getn(t)
  assert a['id']==('20' if g in mxl else '30')+t['B'].zfill(5)
  pool.append(dict(g=g,id=a['id'],emp=t['B'],origin='Motos' if g==11 else ('TB' if stage(t).strip()=='TB' else 'Piso'),win=[window(t,dd) for dd in ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']],limit=int(a['Consecutive days to work'].split()[-1])))
for g,c in enumerate(hc):
 for i in range(13 if g==1 else math.ceil(c/10)):
  pool.append(dict(g=g,id=f'P{g+1:02}-{i+1:02}',emp='',origin='Prueba',win=[[540,1140]]*7,limit=9))
assert sum(1 for t in pool if t['emp'])==433
# Original intraday, January rows only.
def num(x):return x if isinstance(x,(int,float)) else 0
def idx(i):return (i-1)*28
vol=np.zeros((11,31,28));aht=vol.copy(); before=vol.copy();beforel=vol.copy()
dv=getrows(5)
for g,col in enumerate([5,35,None,18,104,87,57,135,120,229,183]):
 if not col:continue
 for r in dv.values():
  date=int(num(r.get(col-1)))-46388
  t=round(48*num(r.get(col-2)))-16
  if 0<=date<31 and 0<=t<28:
   before[g,date,t]+=num(r.get(col))
   beforel[g,date,t]+=num(r.get(col+1))
assert before.sum()==148627,before.sum()
oldvol=vol.copy()
for g,n in [(0,12),(3,14),(4,15),(9,11),(5,18),(6,16)]:
 for r in getrows(n).values():
  day=int(num(r.get(1)))-46388;slot=round(num(r.get(4))*48)-16
  if 0<=day<31 and 0<=slot<28:
   oldvol[g,day,slot]=num(r.get(5))
   if g in voice:aht[g,day,slot]=num(r.get(11))
for sh in wb.worksheets:
 for date,t,v,fmt,c,ng,site in sh.iter_rows(min_row=2,max_col=7,values_only=True):
  if not date or not v:continue
  day=date.day-1;slot=(t.hour-8)*2+t.minute//30
  assert 0<=slot<26 and date.year==2027 and date.month==1
  if sh.title=='BAIT':g=1 if c=='WhatsApp' else 2 if 'Movistar' in ng else 0
  elif sh.title=='Sams':g=3 if 'MXL' in site else 4
  elif sh.title=='Walmart MH':g=7 if 'MXL' in site else 8
  elif sh.title=='BA MH':g=5
  else:g=9 if c=='Voz' else 10
  vol[g,day,slot]+=v
# Bodega forecast is joint. Allocate whole conversations with original site proportions.
btotal=vol[5].copy()
mix=np.divide(oldvol[5],oldvol[5]+oldvol[6],out=np.full((31,28),45/59),where=(oldvol[5]+oldvol[6])>0)
vol[5]=np.round(mix*btotal);vol[6]=btotal-vol[5]
assert vol[voice].sum()==158017 and vol.sum()==299562
hist=defaultdict(lambda:defaultdict(Counter));seen=set()
for src in p0:
 for r in readit(src):
  k=r['Skill ID']
  if k not in sk:continue
  g=sk[k][6]
  if g not in ("Sam's","BAIT","TeT"):continue
  if sk[k][4]=='Bait Movistar':g='Movistar'
  key=(r['Date'],r['Interval 30 Minutes'],k)
  if key in seen:continue
  seen.add(key)
  q,ans,ab,short,asa,wt,handle,sl=[vf(r[v]) for v in ['Queued','Inbound Handled','Abandons','Short Abandons','Avg Speed Of Answer','Abandon Time','Handle Time','In SLA']]
  if q+ans+ab==0:continue
  x=hist[g][key[0]]
  x.update(dict(q=q,ans=ans,ab=ab,short=short,wait=asa*ans+wt,handle=handle,sl=sl))
hists={}
for g,days in hist.items():
 sums=sum(days.values(),Counter())
 hists[g]={'tot':dict(sums),'days':[[date,dt.datetime.strptime(date,'%Y/%m/%d').weekday(),*[x[key] for key in ['q','ans','ab','wait','handle','short','sl']]]for date,x in sorted(days.items())]}
 print(g,sums)
for g in range(11):
 if g==2:
  h=hists['Movistar']['tot'];aht[g]=h['handle']/h['ans']
 if g in voice:aht[g][aht[g]<=0]=700
 else:aht[g]=2400 if g==1 else 720
 aht[g][vol[g]==0]=0
def req(v,s,voice):
 if v<=0 or s<=0:return 0
 a=v*s/1800; b=1.
 for n in range(1,600):
  b=a*b/(n+a*b)
  if n>a and 1-b/(1-(a/n)*(1-b))*math.exp(-(n-a)*(20 if voice else 120)/s)>=.8:
   return n if voice else math.ceil(n/2)
 raise ValueError(a)
required=np.array([[[req(vol[g,i,j],aht[g,i,j],g in voice) for j in range(28)]for i in range(31)]for g in range(11)])
print(vol.sum(axis=(1,2)),before.sum(axis=(1,2))/2,len(pool))
save('datos.json',dict(labels=labels,hc=hc,voice=voice,mxl=mxl,pool=pool,hist=hists,vol=vol.tolist(),aht=aht.tolist(),old=before.tolist(),oldl=beforel.tolist(),req=required.tolist()))
