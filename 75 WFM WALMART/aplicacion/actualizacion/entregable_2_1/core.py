import os,struct,datetime,json,math,re,sys
from pathlib import Path
from collections import Counter,defaultdict
from zipfile import ZipFile
from openpyxl.utils import get_column_letter as cl,column_index_from_string as ci
W=Path(os.environ["W"]);p=W/"base.xlsb";z=ZipFile(p)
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
