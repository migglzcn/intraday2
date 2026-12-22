import getpass
import json
import os
import secrets
import sys
import threading
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from mysql.connector import Error as DBError
from werkzeug.serving import make_server

import base
from importador import Invalido, validar, intraday, conexiones

app=Flask(__name__)
app.config.update(MAX_CONTENT_LENGTH=25*1024*1024,TRUSTED_HOSTS=['localhost','127.0.0.1'])
ROOT=Path(__file__).resolve().parent
TOKEN=secrets.token_hex(24)


def pagina(datos, demo=False):
    detalle = ROOT/'datos/origen_enero.json'
    if detalle.exists():
        origen = json.loads(detalle.read_text())
        if origen['id']==datos['id']:
            datos['origen']=origen
    archivos = {p:(ROOT/'static'/p).read_text() for p in ('estilo.css','simulador.js','escenario.js','clases.js','panel.js')} if demo else {}
    return render_template('inicio.html',datos=datos,token='' if demo else TOKEN,archivos=archivos)


@app.get('/')
def inicio():
    return pagina(base.obtener(request.args.get('corte')))


@app.post('/api/carga')
def cargar():
    if not secrets.compare_digest(request.headers.get('X-WFM',''),TOKEN):
        return jsonify(error='Recarga el tablero antes de importar.'),403
    fichero=request.files.get('archivo')
    validar(fichero and fichero.filename,'Selecciona un archivo.')
    raw=fichero.read()
    tipo=request.form.get('tipo')
    if tipo=='plan':
        try:
            d=intraday(raw,fichero.filename)
        except Invalido:
            raise
        except Exception as exc:
            raise Invalido('No se pudo leer el libro. Verifica el formato XLSX y guarda con las fórmulas calculadas.') from exc
        nuevo=base.guardar(d)
        return jsonify(id=d['id'],mensaje='Corte importado.' if nuevo else 'Ya existe este corte. Se conserva sin duplicar.')
    validar(tipo=='real' and fichero.filename.lower().endswith('.csv'),'Usa el CSV de RealTIME.')
    try:
        pares=conexiones(raw)
    except UnicodeError:
        raise Invalido('Guarda el CSV en UTF-8.')
    corte=request.form.get('corte','')
    base.capturar(corte,fichero.filename,pares)
    return jsonify(id=corte,mensaje=f'{len(pares):,} intervalos actualizados.')


@app.errorhandler(Invalido)
def invalido(e):
    return jsonify(error=str(e)),400


@app.errorhandler(413)
def grande(_):
    return jsonify(error='El límite es de 25 MB por archivo.'),413


@app.errorhandler(DBError)
def falla(_):
    return jsonify(error='No se pudo usar MySQL. Revisa la conexión y los permisos de la base WFM.'),503


def vista_previa():
    d=json.loads((ROOT/'datos/enero_2027.json').read_text())
    with app.test_request_context():
        (ROOT/'Tablero.html').write_text(pagina(d,True),encoding='utf8')


if __name__=='__main__':
    if '--preview' in sys.argv:
        vista_previa()
    else:
        inicio_db = base.revisar if '--revisar' in sys.argv else base.instalar
        try:
            try:
                inicio_db()
            except DBError as err:
                if err.errno!=1045 or not sys.stdin.isatty():
                    raise
                os.environ['MYSQL_PASSWORD']=getpass.getpass('Contraseña de MySQL para '+os.getenv('MYSQL_USER','root')+': ')
                inicio_db()
        except DBError as err:
            print('No se pudo acceder a MySQL.', err)
            print('Consulta README.md. También puedes abrir Tablero.html para revisar enero.')
            sys.exit(1)
        if '--instalar' not in sys.argv and '--revisar' not in sys.argv:
            servidor=make_server('127.0.0.1',int(os.getenv('PORT','5027')),app,threaded=True)
            url=f'http://127.0.0.1:{servidor.server_port}/'
            print(url)
            if '--abrir' in sys.argv:
                threading.Timer(0.5,webbrowser.open,args=(url,)).start()
            servidor.serve_forever()
