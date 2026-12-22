"""Actualiza el corte local con el libro final sin sustituir la programación de origen."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from importador import intraday


def actualizar():
    libro = root.parent/'outputs/enero_2027/Intraday Telvista Enero 2027.xlsx'
    datos = root/'datos/enero_2027.json'
    origen = root/'datos/origen_enero.json'
    anterior = json.loads(datos.read_text())
    ficha = json.loads(origen.read_text())
    nuevo = intraday(libro.read_bytes(), libro.name)
    # Las clases se conservan únicamente si coinciden horarios, campañas y demanda.
    previo = {tuple(r[:3]):r for r in anterior['filas']}
    if (anterior['id']!=ficha['id'] or nuevo['operaciones']!=anterior['operaciones']
            or len(nuevo['filas'])!=len(previo) or nuevo['cambios']!=anterior['cambios']):
        raise ValueError('Revisa la programación y el origen de las clases antes de actualizar.')
    for r in nuevo['filas']:
        a=previo[tuple(r[:3])]
        if len(r)!=15 or any(abs(a[j]-r[j])>1e-6 for j in [3,4,5,6,9]):
            raise ValueError('Formato incompleto o programación distinta en '+str(r[:3]))
    ficha['id']=nuevo['id']
    for linea in ficha['lineas']:
        if linea[1]=='WhatsApp':
            linea[-1]=1
    for path,obj in [(datos,nuevo),(origen,ficha)]:
        path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print(nuevo['archivo'],nuevo['id'],len(nuevo['filas']))


if __name__=='__main__':
    actualizar()
