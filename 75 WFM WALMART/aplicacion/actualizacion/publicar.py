from pathlib import Path
import json
from importador import intraday
p=Path("corte_21_dic/Intraday Enero 2027 actualizado.xlsx")
d=intraday(p.read_bytes(),p.name)
r=json.loads(Path('.local/calculo/reporte.json').read_text())
t=r['info']
assert len(d['filas'])==9548 and d['cambios']==r['cambios']
for a,b in zip(d['filas'],r['intervalos']):
 assert a[:4]==b[:4]
 for i,j in [(4,5),(5,7),(6,8),(7,11),(8,16),(9,20)]:assert abs((a[i]or 0)-(b[j]or 0))<1e-6
t['id']=d['id']
for nombre,obj in [('enero_2027',d),('origen_enero',t)]:
 Path('datos/'+nombre+'.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
print('Corte validado',d['archivo'],d['agentes'],len(d['cambios']))
