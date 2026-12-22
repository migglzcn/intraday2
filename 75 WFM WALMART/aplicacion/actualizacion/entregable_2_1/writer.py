from look import *
from struct import pack,unpack_from,pack_into
def walk(b):
 i=0
 while i<len(b):
  a=i;t=b[i];i+=1
  if t>=128:t=(t&127)|(b[i]<<7);i+=1
  l=k=0
  while 1:
   x=b[i];i+=1;l|=(x&127)<<k;k+=7
   if x<128:break
  yield a,t,b[i:i+l],i+l
  i+=l
def rec(t,b):
 x=bytearray([t] if t<128 else [(t&127)|128,t>>7])
 n=len(b)
 while n>127:x.append((n&127)|128);n>>=7
 x.append(n)
 return x+b
def U(n):return pack('<I',n)
def string(v):
 b=v.encode('utf-16le');return U(len(b)//2)+b
def make(header,v):
 if v is None:return rec(1,header)
 if isinstance(v,str):return rec(6,header+string(v))
 if isinstance(v,tuple):
  val,f=v
  if isinstance(val,str):t=8;b=string(val)
  else:t=9;b=pack('<d',val)
  return rec(t,header+b+b'\0\0'+U(len(f))+f+U(0))
 if int(v)==v and abs(v)<2**29:return rec(2,header+pack('<i',int(v)*4+2))
 return rec(5,header+pack('<d',v))
def cache(t,b,v):
 assert 8<=t<=11
 j=16 if t==9 else 12+2*u(b,8) if t==8 else 9
 return rec(8 if isinstance(v,str) else 9,b[:8]+(string(v) if isinstance(v,str) else pack('<d',v))+b[j:])
def ix(i):return f'xl/worksheets/binaryIndex{i}.bin'
ids=[u(b,4) for t,b in records(z.read('xl/workbook.bin')) if t==156]
def index(i):
 data=bytearray(z.read(ix(i)));wanted=set();loc=[]
 for o,t,b,e in walk(data):
  if t!=40:continue
  a=u(b,4);wanted.add(a)
  j0=e-len(b)
  loc.append((j0+4,a,None))
  for j in range(12+2*u(b).bit_count(),len(b),4):
   w=a+u(b,j);wanted.add(w);loc.append((j0+j,w,a))
 return data,wanted,loc
updates=defaultdict(dict);caches=defaultdict(dict);style={}
def put(i,r,c,v,f=None):
 updates[i][r,c]=v if f==None else (v,f)
def write(i):
 ch=updates[i];ca=caches[i]
 buf=z.read(path(i));data,wanted,loc=index(i)
 new=bytearray();m={};added=set();replaced=set()
 orig={};other=set(ch);meta=False
 for r,c,v,t,b in cells(i):
  if (r,c) in other:other.remove((r,c))
  orig[r,c]=(b[:8],v,t)
 for t,b in records(buf):
  if t!=427:continue
  a,d,l,h=unpack_from('<IIII',b)
  group=[(r,c) for r in range(a+1,d+2) for c in range(l+1,h+2)]
  if any(q in ch for q in group):
   for q in group:
    if q not in ch:
     v=orig.get(q)
     if v is None:
      v=next((('',val,tag) for row,col,val,tag,payload in cells(i) if (row,col)==q),None)
     assert v
     ch[q]=v[1] if v[2]!=11 else None
 extra=defaultdict(list)
 for r,c in sorted(other):
  if ch[r,c]!=None:extra[r].append(c)
 if extra:print(i,'insert',sum(map(len,extra.values())),Counter(cl(c) for ar in extra.values() for c in ar).most_common(16),flush=True)
 def insert(r,col):
  while extra.get(r) and extra[r][0]<col:
   c=extra[r].pop(0);v=ch[r,c]
   src=style.get((i,r,c),(1441,c) if i==17 else (1489,c) if i==13 else (r-1,c))
   new.extend(make(U(c-1)+orig.get(src,[orig.get((r+1,c),[bytes(8)])[0]])[0][4:8],v))
   if isinstance(v,tuple):added.add((ids[i-1],r-1,c-1))
   if not extra[r]:del extra[r]
 r=0;prev=None;seen=set()
 for o,t,b,e in walk(buf):
  if t==0 or t==146:insert(r,20000)
  if o in wanted:m[o]=len(new)
  if t==0:
   r=u(b)+1
   if i==2 and 84<=r<=92:
    new.extend(rec(t,b[:11]+bytes([b[11]&~16])+b[12:]));continue
  if t==137 and i in (1,5,17):
   raw=bytearray(b)
   raw[0]=(raw[0]|64) if i==1 else raw[0]&~64
   if i==17:raw[6:14]=bytes(8)
   new.extend(rec(t,raw));continue
  if t==50 and i==6:continue
  if t==49:meta=buf[o:e];continue
  if 1<=t<=11:
   c=u(b)+1;q=(r,c);prev=q
   insert(r,c)
   if meta:
    if q not in ch:new.extend(meta)
    meta=False
   if q in ch:
    v=ch[q];key=(ids[i-1],r-1,c-1)
    if isinstance(v,tuple):added.add(key)
    elif t>=8:replaced.add(key)
    hdr=b[:8]
    if (i,r,c) in style:hdr=hdr[:4]+orig[style[i,r,c]][0][4:8]
    new.extend(make(hdr,v));continue
   if q in ca:
    new.extend(cache(t,b,ca[q]));seen.add(q);continue
  elif t in (426,427) and prev in ch:
   assert (u(b)+1,u(b,8)+1)==prev
   continue
  elif i==4 and t==64:
   new.extend(rec(t,b.replace(bytes.fromhex('25070000002600000008000800'),bytes.fromhex('25070000002500000008000800'))));continue
  new.extend(buf[o:e])
 assert not extra,(i,len(extra))
 assert len(seen)==len(ca),(i,list(ca.keys()-seen)[:10])
 for j,w,a in loc:pack_into('<I',data,j,m[w]-(m[a] if a!=None else 0))
 return new,data,added,replaced
def save(fn):
 changes={};add=set();delete=set()
 for i in sorted(set(updates)|set(caches)):
  changes[path(i)],changes[ix(i)],a,d=write(i)
  add.update(a);delete.update(d)
 ch='xl/calcChain.bin';chain=bytearray()
 for t,b in records(z.read(ch)):
  if t==63:
   q=unpack_from('<III',b);add.discard(q)
   if q in delete:continue
  if t==529:
   for q in sorted(add):chain.extend(rec(63,pack('<IIIB',*q,0)))
  chain.extend(rec(t,b))
 changes[ch]=chain
 with ZipFile(fn,'w') as out:
  for f in z.infolist():
   out.writestr(f,changes[f.filename] if f.filename in changes else z.read(f.filename))
 print('saved',fn)
