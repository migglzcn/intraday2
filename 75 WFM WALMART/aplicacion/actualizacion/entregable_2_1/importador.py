"""Importación sin macros ni datos nominales. Horas expresadas en tiempo del centro."""
import calendar
import csv
import datetime as dt
import hashlib
import io
import math
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook


class Invalido(ValueError):
    pass


def validar(ok, msg):
    if not ok:
        raise Invalido(msg)


def numero(x, campo, opcional=False):
    if opcional and x in (None, ''):
        return None
    try:
        n = float(x)
    except (ValueError, TypeError):
        raise Invalido(f'Falta un número en {campo}. Guarda el Excel recalculado.')
    validar(math.isfinite(n) and 0 <= n <= 1e9, f'Valor fuera de rango en {campo}.')
    return n


def clave(op, fecha, hora, fila):
    try:
        if isinstance(fecha, str):
            fecha = dt.date.fromisoformat(fecha.strip())
        if isinstance(hora, str):
            hora = dt.time.fromisoformat(hora.strip())
        validar(isinstance(fecha, dt.date) and isinstance(hora, dt.time)
                and hora.minute in (0, 30) and not hora.second and not hora.microsecond,
                f'Fila {fila}: usa intervalos exactos de 30 min.')
        return str(op).strip(), fecha.strftime('%Y-%m-%d'), hora.strftime('%H:%M')
    except (TypeError, ValueError):
        raise Invalido(f'Fila {fila}: revisa la fecha AAAA-MM-DD y la hora HH:MM de media hora.')


def filas(ws, cab, maxcol):
    validar((ws.max_row or 0) <= 80000, f'Demasiadas filas en {ws.title}.')
    it = ws.iter_rows(min_row=4, max_col=maxcol, values_only=True)
    encabezado = next(it, ())
    for i, nombre in cab.items():
        validar(len(encabezado) > i and encabezado[i] == nombre,
                f'En {ws.title}, fila 4, columna {i+1}, se espera «{nombre}».')
    for i, r in enumerate(it, 5):
        if any(v is not None for v in r):
            yield i, r


META_NS = 0.90
PREFIJO = f"ns{round(META_NS*100)}"


def necesarios(contactos, aht, voz, meta=META_NS):
    """Erlang C por media hora mediante la recurrencia estable de Erlang B."""
    if not contactos:
        return 0
    validar(aht and aht>0, 'Se necesita AHT positivo en cada intervalo con contactos.')
    carga = contactos*aht/1800
    umbral = 20 if voz else 120
    b = 1.0
    for n in range(1, 10001):
        b = carga*b/(n+carga*b)
        if n <= carga:
            continue
        espera = b/(1-(carga/n)*(1-b))
        if 1-espera*math.exp(-(n-carga)*umbral/aht) >= meta:
            return n if voz else (n+1)//2
    raise Invalido('Carga fuera del rango admitido. Revisa los contactos y el AHT en segundos.')


def intraday(raw, nombre):
    validar(nombre.lower().endswith('.xlsx'), 'Selecciona el Intraday final en formato .xlsx.')
    with ZipFile(io.BytesIO(raw)) as z:
        validar(sum(i.file_size for i in z.infolist()) < 180_000_000,
                'El libro supera 180 MB descomprimido.')
    w = load_workbook(io.BytesIO(raw), read_only=True, data_only=True, keep_links=False)
    try:
        for s in ['01. Resumen', '04. Por Intervalo']:
            validar(s in w.sheetnames, f'Falta la hoja «{s}». Usa el Intraday final, no el Forecast.')
        ops = {}
        for _, r in filas(w['01. Resumen'], {0:'Negocio y sede',1:'Canal',2:'Plantilla'}, 6):
            if r[1] not in ('Voz','WhatsApp'):
                continue
            op = str(r[0]).strip()
            validar(0 < len(op) <= 100 and op not in ops, 'Operación repetida o sin nombre.')
            ops[op] = [r[1], numero(r[2],'plantilla'), numero(r[3],'contactos'), numero(r[4],'horas')]
        validar(0 < len(ops) <= 50, 'Revisa las operaciones de 01. Resumen.')
        datos = {}
        cab = {0:'Negocio y sede',1:'Fecha',2:'Inicio CT',3:'Contactos',4:'AHT (s)',5:'Programados',
               7:'Agentes netos',8:'Necesarios',11:'En meta',16:'Aband. ≥30 s',20:'H de prueba'}
        for i,r in filas(w['04. Por Intervalo'],cab,21):
            k = clave(*r[:3],i)
            validar(k[0] in ops, f'Operación desconocida en fila {i}.')
            validar(k not in datos, f'Intervalo duplicado en fila {i}.')
            val = lambda j, opt=False: numero(r[j], f'{cab.get(j,j)} fila {i}', opt)
            c, p, net = val(3), val(5), val(7)
            req = necesarios(c, val(4, not c), ops[k[0]][0]=='Voz')
            meta, ab, prueba = val(11, not c), val(16, not c or ops[k[0]][0]!='Voz'), val(20)
            validar(net <= p+1e-6 and prueba <= p/2+1e-6 and (meta or 0)<=c+.0001
                    and (ab or 0)<=c+.0001, f'Capacidad o contactos inconsistentes en fila {i}.')
            datos[k] = [c,p,net,req,meta,ab,prueba,None,None]
        meses = {k[1][:7] for k in datos}
        validar(len(meses)==1,'Se requiere un solo mes por libro.')
        mes = meses.pop()
        dias = calendar.monthrange(*map(int,mes.split('-')))[1]
        tiempos = sorted({k[2] for k in datos})
        validar(len(datos)==len(ops)*dias*len(tiempos), 'Faltan días o franjas por operación.')
        for op, (_,_,c,h) in ops.items():
            lineas = [v for k,v in datos.items() if k[0]==op]
            validar(abs(sum(v[0] for v in lineas)-c)<.01 and abs(sum(v[1]/2 for v in lineas)-h)<.01,
                    f'Los totales de {op} no concilian con 01. Resumen.')
        if 'RealTIME' in w.sheetnames:
            vistos = set()
            for i,r in filas(w['RealTIME'],{4:'Solicitados',5:'Conectados'},6):
                if r[4] is None and r[5] is None:
                    continue
                k = clave(*r[:3],i)
                validar(k in datos and k not in vistos, f'RealTIME: intervalo inválido o repetido en fila {i}.')
                vistos.add(k)
                datos[k][7:] = [numero(v, f'RealTIME fila {i}', True) for v in r[4:6]]
        # La columna O es la referencia histórica, antes del ajuste de jornada.
        if 'Distribucion' in w.sheetnames:
            hoja = w['Distribucion']
            cabecera = next(hoja.iter_rows(min_row=4,max_row=4,max_col=18,values_only=True),())
            etiquetas = [' '.join(str(v).lower().split()) for v in cabecera]
            if 'lunch (minutos)' in etiquetas or 'break (minutos)' in etiquetas:
                campos = ['lunch (minutos)','break (minutos)','antes del recorte']
                validar(all(etiquetas.count(k)==1 for k in campos),'Revisa Lunch, Break y Antes del recorte en Distribucion.')
                columnas = [etiquetas.index(k) for k in campos]
                vistos = set()
                for i,r in filas(hoja,{0:'Negocio y sede',1:'Fecha',2:'Inicio CT',3:'Programados'},18):
                    k=clave(*r[:3],i)
                    validar(k in datos and k not in vistos,f'Distribucion, fila {i} duplicada o sin intervalo.')
                    vistos.add(k)
                    lunch,descanso,completo = [numero(r[j],f'{etiquetas[j]} fila {i}') for j in columnas]
                    prog,net=datos[k][1:3]
                    validar(abs(prog-numero(r[3],'Programados'))<1e-6 and abs(prog-net-(lunch+descanso)/30)<1e-6,
                            f'Las pausas de Distribucion no concilian con los agentes netos en la fila {i}.')
                    datos[k].extend([lunch,descanso,completo])
                validar(len(vistos)==len(datos),'Faltan intervalos en Distribucion.')
        cambios = []
        personas = set()
        horas_decimales = False
        hoja = '10. Cambios de disponibilidad'
        if hoja in w.sheetnames:
            for i,r in enumerate(w[hoja].iter_rows(max_col=11,values_only=True),1):
                if i==5 and r[5]=='Mejora (h)':
                    horas_decimales=True
                if i>1 and r[7] is not None:
                    personas.add(str(r[7]))
                if i>=6 and isinstance(r[0],(int,float)) and isinstance(r[1],str):
                    mins = r[5].total_seconds()/60 if isinstance(r[5],dt.timedelta) else (
                        r[5].hour*60+r[5].minute if isinstance(r[5],dt.time) else numero(r[5],'duración')*(60 if horas_decimales else 1440))
                    cambios.append([int(r[0]),r[1],str(r[2]),str(r[3]),str(r[4]).strip(),round(mins)])
        return dict(id=PREFIJO+hashlib.sha256(raw).hexdigest()[:64-len(PREFIJO)], archivo=Path(nombre).name[:180], mes=mes,
                    operaciones={k:v[:2] for k,v in ops.items()}, filas=[[*k,*v] for k,v in datos.items()],
                    cambios=cambios, agentes=len(personas) or (sum(c[0] for c in cambios) if horas_decimales else None))
    finally:
        w.close()


COLUMNAS = ['operacion','fecha','hora','solicitados','conectados']


def conexiones(raw):
    lector = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    validar(lector.fieldnames==COLUMNAS, 'Usa la plantilla CSV con los cinco encabezados en orden.')
    salida = {}
    for i,r in enumerate(lector,2):
        validar(i<=80001 and None not in r, 'Revisa el tamaño y número de columnas del CSV.')
        k = clave(r['operacion'],r['fecha'],r['hora'],i)
        validar(k not in salida, f'Fila {i}: intervalo repetido.')
        salida[k] = [numero(r[c],f'{c} fila {i}') for c in COLUMNAS[-2:]]
    validar(salida,'No se recibieron capturas.')
    return salida
