"""Pruebas aisladas de Flask y de las consultas. El servidor real usa MySQL."""
import io
import json
import re
import sqlite3
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import app
import base
from importador import intraday, necesarios, Invalido

ROOT = Path(__file__).resolve().parents[1]
EJEMPLO = json.loads((ROOT/'datos/enero_2027.json').read_text())


class Consultas:
    def __init__(self, conn):
        self.cursor=conn.cursor()

    def execute(self, sql, params=()):
        self.cursor.execute(sql.replace('%s','?').replace(' FOR UPDATE',''), params)

    def executemany(self, sql, params):
        self.cursor.executemany(sql.replace('%s','?'),params)

    def __getattr__(self, key):
        return getattr(self.cursor,key)


class Prueba(unittest.TestCase):
    def setUp(self):
        conn=sqlite3.connect(':memory:')
        self.addCleanup(conn.close)
        sql=(ROOT/'schema.sql').read_text()
        sql=re.sub(r' ENGINE=InnoDB[^;]*|,\s*INDEX por_mes \(mes, creado\)','',sql)
        sql=sql.replace('BIGINT AUTO_INCREMENT','INTEGER').replace('(6)','')
        conn.executescript('PRAGMA foreign_keys=ON;'+sql)

        @contextmanager
        def sesion():
            with conn:
                yield Consultas(conn)

        self.enterContext(patch.object(base,'sesion',sesion))
        self.assertTrue(base.guardar(EJEMPLO))
        self.client=app.app.test_client()

    def cargar(self,text,nombre='conexiones.csv',tipo='real'):
        return self.client.post('/api/carga',headers={'X-WFM':app.TOKEN},
                                data={'tipo':tipo,'archivo':(io.BytesIO(text),nombre),'corte':EJEMPLO['id']})

    def test_enero(self):
        self.assertFalse(base.guardar(EJEMPLO))
        datos=base.obtener()
        self.assertEqual(len(datos['filas']),9548)
        self.assertEqual(sum(r[3] for r in datos['filas']),299562)
        self.assertAlmostEqual(sum(r[5] for r in datos['filas'])/2,68367.5)
        self.assertEqual(datos['agentes'],96)
        self.assertEqual(len(datos['cambios']),24)
        self.assertIn(b'simulador.js',self.client.get('/').data)

    def test_meta_90(self):
        self.assertEqual(necesarios(43,2400,False,.80),33)
        self.assertEqual(necesarios(43,2400,False),34)
        self.assertEqual(necesarios(0,None,True),0)
        self.assertRaises(Invalido,necesarios,10,0,True)
        filas=EJEMPLO['filas']
        self.assertEqual(sum(r[6] for r in filas)/2,64027)
        self.assertAlmostEqual(sum(max(0,r[6]-r[5])/2 for r in filas),6444.916666666667)
        self.assertAlmostEqual(sum(max(0,r[5]-r[6])/2 for r in filas),10785.416666666666)
        self.assertTrue(EJEMPLO['id'].startswith('ns90'))

    def test_agentes_y_capacitacion(self):
        import csv
        carpeta=ROOT/'corte_21_dic'
        with (carpeta/'Active_List_agentes_y_capacitacion.csv').open(encoding='utf-8-sig') as f:
            agentes=list(csv.DictReader(f))
        self.assertEqual(len(agentes),503)
        self.assertEqual(sum(a['Role']=='Agente en Capacitacion' for a in agentes),74)
        self.assertEqual(sum(a['Role']=='Agente' for a in agentes),429)
        self.assertEqual({(a['Status'],a['Role']) for a in agentes},{('Activo','Agente'),('Activo','Agente en Capacitacion')})
        confirmados={a['ID interno'] for a in agentes if a['Disponibilidad aprobada']=='Sí'}
        self.assertEqual(len(confirmados),498)
        with (carpeta/'Programacion_interna.csv').open(encoding='utf-8-sig') as f:
            turnos=list(csv.DictReader(f))
        activos=[r for r in turnos if r['Origen']=='Activo']
        self.assertEqual({r['Rol'] for r in activos},{'Agente','Agente en Capacitacion'})
        self.assertTrue(all(r['ID interno'] in confirmados for r in activos))
        self.assertEqual(sum(float(r['Horas brutas']) for r in activos),72163.5)
        self.assertEqual(sum(r[9] for r in EJEMPLO['filas']),0)

    def test_captura(self):
        header=b'operacion,fecha,hora,solicitados,conectados\n'
        fila=b'BAIT Mexicali,2027-01-05,09:00,15,0\n'
        self.assertEqual(self.cargar(header+fila+fila).status_code,400)
        self.assertEqual(self.cargar(header+fila+fila.replace(b'2027',b'2026')).status_code,400)
        self.assertEqual(self.cargar(header+fila.replace(b',0\n',b',\n')).status_code,400)
        self.assertFalse(any(r[11] is not None for r in base.obtener()['filas']))
        self.assertEqual(self.cargar(header+fila).status_code,200)
        self.assertEqual([r[10:12] for r in base.obtener()['filas'] if r[11] is not None],[[15,0]])

    def test_horarios_y_pausas(self):
        filas=base.obtener()['filas']
        self.assertEqual(sum(r[12] for r in filas)/60,5562)
        self.assertEqual(sum(r[13] for r in filas)/60,1854)
        self.assertEqual(sum(r[14] for r in filas)/2,85696)
        self.assertEqual(sum(r[4]-r[14] for r in filas)/2,-9912.5)
        for r in filas:
            self.assertAlmostEqual(r[4]-(r[12]+r[13])/30,r[5])
            self.assertLessEqual(r[4],r[14],r[:3])
            if EJEMPLO['operaciones'][r[0]][0]=='WhatsApp':
                self.assertEqual(r[7:9],[r[3],0])

    def test_sin_desglose(self):
        antiguo=dict(EJEMPLO,id='ns90anterior',filas=[r[:12] for r in EJEMPLO['filas']])
        self.assertTrue(base.guardar(antiguo))
        self.assertEqual(len(base.obtener(antiguo['id'])['filas'][0]),12)

    def test_errores(self):
        self.assertEqual(self.client.post('/api/carga').status_code,403)
        self.assertEqual(self.cargar(b'invalido','libro.xlsx','plan').status_code,400)
        self.assertEqual(self.client.get('/?corte=no_existe').status_code,400)

    def test_libro_original(self):
        libro=ROOT.parent/'outputs/enero_2027'/EJEMPLO['archivo']
        if not libro.exists():
            self.skipTest('Sin archivo externo de referencia')
        self.assertEqual(intraday(libro.read_bytes(),libro.name),EJEMPLO)
