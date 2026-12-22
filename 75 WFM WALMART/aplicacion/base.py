import json
import os
import re
from contextlib import contextmanager
from pathlib import Path

import mysql.connector as mysql
from importador import validar, PREFIJO

ROOT = Path(__file__).resolve().parent
DB = os.getenv("MYSQL_DATABASE","wfm_walmart")
if not re.fullmatch(r'[A-Za-z0-9_]{1,64}',DB):
    raise ValueError("Nombre de base inválido")


def conectar(inicial=False):
    opciones = dict(user=os.getenv("MYSQL_USER","root"),password=os.getenv("MYSQL_PASSWORD",""),
                    connection_timeout=4,charset="utf8mb4",use_pure=True)
    if os.getenv("MYSQL_SOCKET"):
        opciones['unix_socket']=os.environ['MYSQL_SOCKET']
    else:
        opciones.update(host=os.getenv("MYSQL_HOST","127.0.0.1"),port=int(os.getenv("MYSQL_PORT","3306")))
    if not inicial:
        opciones['database']=DB
    return mysql.connect(**opciones)


@contextmanager
def sesion(inicial=False):
    conn=conectar(inicial)
    try:
        with conn.cursor() as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def revisar():
    """Diagnóstico sin escritura, acotado a las tablas del tablero."""
    with sesion(True) as c:
        c.execute("SELECT VERSION()")
        print("MySQL", c.fetchone()[0], "· Base", DB)
        c.execute("SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_NAME IN ('wfm_cortes','wfm_intervalos','wfm_capturas','wfm_detalle')",(DB,))
        tablas={r[0] for r in c.fetchall()}
        if len(tablas)!=4:
            print('No se encuentran las cuatro tablas del tablero. Tablas visibles:', sorted(tablas))
            return
        c.execute(f"USE `{DB}`")
        c.execute("""SELECT c.mes, c.archivo, COUNT(*), COUNT(DISTINCT i.operacion),
                     SUM(i.contactos),SUM(i.programados)/2,SUM(i.netos)/2,
                     SUM(i.solicitados IS NOT NULL AND i.conectados IS NOT NULL)
                     FROM wfm_cortes c JOIN wfm_intervalos i ON i.corte=c.id
                     GROUP BY c.id,c.mes,c.archivo ORDER BY c.mes DESC""")
        print('Mes · archivo · intervalos · operaciones · contactos · horas programadas · netas · capturas completas')
        for fila in c.fetchall():
            print(' · '.join(map(str,fila)))


def instalar():
    with sesion(True) as c:
        c.execute("SELECT VERSION(),DATABASE()")
        print("MySQL", c.fetchone()[0])
        c.execute("SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME=%s",(DB,))
        if not c.fetchone():
            c.execute(f"CREATE DATABASE `{DB}` CHARACTER SET utf8mb4")
        c.execute(f"USE `{DB}`")
        for sql in (ROOT/'schema.sql').read_text().split(';'):
            if sql.strip():
                c.execute(sql)
    guardar(json.loads((ROOT/'datos/enero_2027.json').read_text()))
    revisar()


def guardar(d):
    with sesion() as c:
        c.execute("SELECT id FROM wfm_cortes WHERE id=%s",(d['id'],))
        if c.fetchone():
            return False
        c.execute("INSERT INTO wfm_cortes(id,mes,archivo,operaciones,cambios,agentes) VALUES (%s,%s,%s,%s,%s,%s)",
                  (d['id'],d['mes'],d['archivo'],json.dumps(d['operaciones']),json.dumps(d['cambios']),d['agentes']))
        for i in range(0,len(d['filas']),500):
            c.executemany("""INSERT INTO wfm_intervalos
                (corte,operacion,fecha,hora,contactos,programados,netos,necesarios,en_meta,abandono,prueba_h,solicitados,conectados)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                [(d['id'],*r[:12]) for r in d['filas'][i:i+500]])
            detalle=[(d['id'],*r[:3],*r[12:15]) for r in d['filas'][i:i+500] if len(r)==15]
            if detalle:
                c.executemany("""INSERT INTO wfm_detalle
                    (corte,operacion,fecha,hora,lunch_min,break_min,completo)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)""",detalle)
    return True


def obtener(corte=None):
    with sesion() as c:
        c.execute("SELECT id,mes,archivo FROM wfm_cortes WHERE id LIKE %s ORDER BY creado DESC",(PREFIJO+"%",))
        versiones=c.fetchall()
        validar(versiones,'Primero inicializa la base de datos.')
        corte=corte or versiones[0][0]
        validar(corte.startswith(PREFIJO), 'Vuelve a importar el Intraday para calcular el NS al 90 %.')
        c.execute("SELECT mes,archivo,operaciones,cambios,agentes FROM wfm_cortes WHERE id=%s",(corte,))
        r=c.fetchone()
        validar(r,'No existe el corte seleccionado.')
        c.execute("""SELECT operacion,fecha,hora,contactos,programados,netos,necesarios,en_meta,abandono,
                     prueba_h,solicitados,conectados,lunch_min,break_min,completo FROM wfm_intervalos
                     LEFT JOIN wfm_detalle USING (corte,operacion,fecha,hora)
                     WHERE corte=%s ORDER BY fecha,hora,operacion""",(corte,))
        filas=[[op,str(d),*(rest if rest[-1] is not None else rest[:-3])] for op,d,*rest in c.fetchall()]
        return dict(id=corte,mes=r[0],archivo=r[1],operaciones=json.loads(r[2]),cambios=json.loads(r[3]),
                    agentes=r[4],filas=filas,versiones=versiones)


def capturar(corte, nombre, pares):
    validar(corte.startswith(PREFIJO), 'Selecciona un corte actualizado al 90 %.')
    with sesion() as c:
        c.execute("SELECT operacion,fecha,hora FROM wfm_intervalos WHERE corte=%s FOR UPDATE",(corte,))
        claves={(op,str(d),h) for op,d,h in c.fetchall()}
        validar(pares.keys()<=claves,"Hay operaciones, fechas u horas que no existen en este corte. Descarga su plantilla.")
        c.executemany("""UPDATE wfm_intervalos SET solicitados=%s,conectados=%s
                     WHERE corte=%s AND operacion=%s AND fecha=%s AND hora=%s""",
                     [(*v,corte,*k) for k,v in pares.items()])
        c.execute("INSERT INTO wfm_capturas(corte,archivo,cantidad) VALUES (%s,%s,%s)",
                  (corte,Path(nombre).name[:180],len(pares)))
