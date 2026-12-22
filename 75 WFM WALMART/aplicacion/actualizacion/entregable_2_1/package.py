from writer import *
from lxml import etree as ET
with ZipFile('final.xlsb') as source,ZipFile('Enero.xlsb','w') as out:
 for entry in source.infolist():
  name=entry.filename
  if name=='xl/calcChain.bin':continue
  data=source.read(name)
  if name=='xl/workbook.bin':
   res=bytearray()
   for t,b in records(data):
    if t==156 and u(b,4)==ids[16]:b=U(0)+b[4:12+2*u(b,8)]+string('Fcst BAIT Movistar')
    if t==158:b=b[:20]+U(0)+U(0)+b[28:]
    res.extend(rec(t,b))
   data=bytes(res)
  if name in ('xl/_rels/workbook.bin.rels','[Content_Types].xml'):
   root=ET.fromstring(data)
   for t in list(root):
    if 'calcChain.bin' in str(t.attrib):root.remove(t)
   data=ET.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
  out.writestr(entry,data)

