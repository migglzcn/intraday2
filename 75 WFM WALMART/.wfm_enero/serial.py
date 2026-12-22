from pathlib import Path
import json,sys,copy
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as X
from xml.sax.saxutils import escape
W=Path('.wfm_enero')
out=Path('outputs/enero_2027')
out.mkdir(parents=True,exist_ok=True)
files={'intraday':'Intraday Telvista Enero 2027.xlsx','forecast':'Forecast Telvista Facturación Enero 2027.xlsx','interno':'Programación interna Telvista Enero 2027.xlsx'}
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
tag=lambda k:ns+k
col=lambda j:('' if j<26 else col(j//26-1))+chr(ord('A')+j%26)
def xml(x):return X.tostring(x,encoding='UTF-8',xml_declaration=True,standalone=True)
def elem(x,n,**a):return X.SubElement(x,tag(n),**a)
def create(k):
 spec=json.loads((W/(k+'.json')).read_text(encoding='utf8'))
 zin=ZipFile(W/(k+'.xlsx'))
 dest=out/files[k]
 style=X.fromstring(zin.read('xl/styles.xml'))
 fills=style.find(tag('fills'));xfs=style.find(tag('cellXfs'))
 fillmaps={};maps={}
 def tint(s,c):
  if c not in fillmaps:
   fillmaps[c]=str(len(fills))
   p=elem(elem(fills,'fill'),'patternFill',patternType='solid')
   elem(p,'fgColor',rgb='FF'+c);elem(p,'bgColor',indexed='64');fills.set('count',str(len(fills)))
  if (s,c) not in maps:
   a=copy.deepcopy(xfs[int(s)]);a.set('fillId',fillmaps[c]);a.set('applyFill','1')
   maps[s,c]=str(len(xfs));xfs.append(a);xfs.set('count',str(len(xfs)))
  return maps[s,c]
 nform=0
 with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=5) as zo:
  for j,a in enumerate(spec,1):
   fname=f'xl/worksheets/sheet{j}.xml'
   root=X.fromstring(zin.read(fname))
   data=root.find(tag('sheetData'));n=len(a['rows']);m=len(a['fmt']);end=4+n;last=col(m-1)
   freeze=a.get('freeze',1)
   view=root.find(tag('sheetViews'))[0];view.set('zoomScale','85');view.set('zoomScaleNormal','85')
   for kid in list(view):view.remove(kid)
   anchor=col(freeze)+'5'
   elem(view,'pane',xSplit=str(freeze),ySplit='4',topLeftCell=anchor,activePane='bottomRight',state='frozen')
   elem(view,'selection',pane='bottomRight',activeCell=anchor,sqref=anchor)
   sg=X.Element(tag('sheetPr'));elem(sg,'tabColor',rgb='FF'+('142F4C'if j==1 else 'C46D31' if a.get('inputs') else '067570' if j<=8 else '587796'));elem(sg,'pageSetUpPr',fitToPage='1')
   root.insert(0,sg)
   dim=last+str(max(end,int(data[-1].get('r'))))
   root.insert(1,X.Element(tag('dimension'),ref='A1:'+dim))
   if not a.get('nofilter'):root.insert(root.index(data)+1,X.Element(tag('autoFilter'),ref=f'A4:{last}{end}'))
   if a.get('inputs'):
    dvs=X.Element(tag('dataValidations'),count=str(len(a['inputs'])))
    for ji in a['inputs']:
     dv=elem(dvs,'dataValidation',type='decimal',operator='greaterThanOrEqual',allowBlank='1',showErrorMessage='1',errorTitle='Valor fuera de rango',error='Escriba un valor igual o mayor que cero.',sqref=f'{col(ji)}5:{col(ji)}{end}')
     elem(dv,'formula1').text='0'
    root.insert(root.index(root.find(tag('pageMargins'))),dvs)
   pm=root.find(tag('pageMargins'));pm.set('left','0.26');pm.set('right','0.26')
   root.insert(root.index(pm)+1,X.Element(tag('pageSetup'),paperSize='9' if m<15 else '8',orientation='landscape',fitToWidth='1',fitToHeight='0'))
   ss={};height='19'
   for r in list(data):
    i=int(r.get('r'))
    if i<5 or i>end:continue
    ss[i]={c.get('r')[:-len(str(i))]:c.get('s','0')for c in r};height=r.get('ht',height);data.remove(r)
   marker=X.Comment('EXPAND');data.insert(sum(int(z.get('r'))<5 for z in data),marker)
   x,y=xml(root).split(b'<!--EXPAND-->')
   cols=[col(z) for z in range(m)]
   scores=a.get('score',[]);risk=a.get('risk',[]);uniform=len(ss)==n
   with zo.open(fname,'w') as f:
    f.write(x)
    for i,row in enumerate(a['rows'],5):
     buf=[f'<x:row r="{i}" ht="{height}" customHeight="1">']
     for z,val in enumerate(row):
      co=cols[z];s=ss[i if uniform else 5+(i-5)%2].get(co,'0')
      fx=''
      if isinstance(val,list):
       val,formula=val
       fx='<x:f>'+escape(formula)+'</x:f>';nform+=1
      if a.get('heat') and z in range(2,28) and val!=None:
       s=tint(s,'FBCDC4' if val<.70 else 'FBE6AD' if val<.8 else 'BDE6D6')
      elif not uniform and (z in scores or z in risk):
       s=tint(s,('FFE4D1' if (val!=None and (val<.8 if z in scores else val>.05)) else 'FFFFFF' if i%2 else 'EFF5F9'))
      t=f'<x:c r="{co}{i}" s="{s}"'
      if val is None:buf.append(t+(' t="str">'+fx+'<x:v/></x:c>' if fx else '/>'))
      elif isinstance(val,str):buf.append(t+(' t="str">'+fx+'<x:v>'+escape(val)+'</x:v></x:c>' if fx else ' t="inlineStr"><x:is><x:t>'+escape(val)+'</x:t></x:is></x:c>'))
      else:buf.append(t+'>'+fx+'<x:v>'+format(val,'.15g')+'</x:v></x:c>')
     buf.append('</x:row>');f.write(''.join(buf).encode())
    f.write(y)
  zo.writestr('xl/styles.xml',xml(style))
  bk=X.fromstring(zin.read('xl/workbook.xml'))
  names=elem(bk,'definedNames')
  for j,a in enumerate(spec):
   nm=elem(names,'definedName',name='_xlnm.Print_Titles',localSheetId=str(j));nm.text="'"+a['name']+"'!$1:$4"
  elem(bk,'calcPr',calcId='191029',calcMode='auto',fullCalcOnLoad='1')
  zo.writestr('xl/workbook.xml',xml(bk))
  rest=set(zo.namelist())
  for f in zin.namelist():
   if f not in rest:zo.writestr(f,zin.read(f))
 print(dest,nform,dest.stat().st_size)
if __name__=='__main__':
 for k in sys.argv[1:]:create(k)
