from serial import *
import re,tempfile
tmp=Path(tempfile.gettempdir())/'WFM_Walmart_ene27_751214'
(tmp/'test').mkdir(exist_ok=True)
for k in sys.argv[1:]:
 with ZipFile(out/files[k])as z,ZipFile(tmp/'test'/(k+'.xlsx'),'w',ZIP_DEFLATED)as u:
  for fn in z.namelist():
   b=z.read(fn)
   if fn.startswith('xl/worksheets/sheet') and fn.endswith('.xml'):
    b=re.sub(rb'</x:f><x:v(?:/>|>[^<]*</x:v>)',b'</x:f>',b)
    if fn=='xl/worksheets/sheet10.xml' and k=='intraday':
     for addr,num in [('E5',50),('F5',55),('E6',50),('F6',48),('E7',0),('F7',3),('E8',8)]:
      b,numsubs=re.subn(rb'(<x:c r="'+addr.encode()+rb'" s="[0-9]+")/>',rb'\1><x:v>'+str(num).encode()+b'</x:v></x:c>',b)
      assert numsubs==1
   u.writestr(fn,b)
 print(k)
