# Memoria del proyecto WFM Walmart · Telvista

Actualizada el 22 de diciembre de 2026. Periodo de trabajo enero de 2027. Uso interno de WFM.

## Cómo retomar el proyecto

**El entregable de referencia es [Walmart Intraday Telvista Enero 2027 2.1 - Entregable.xlsb](entregables/Walmart%20Intraday%20Telvista%20Enero%202027%202.1%20-%20Entregable.xlsb).** Abre en Excel en **01. Resumen**. Mantener intactos el original del cliente, los entregables anteriores y el XLSX de trabajo. Para una revisión, crear una versión nueva y verificarla antes de compartirla.

La carpeta del proyecto es `/Users/migglzcn/Documents/51 ARCHIVOS/75 WFM WALMART`. Todas las rutas siguientes parten de `aplicacion/`, donde se encuentra este documento.

| Recurso | Para qué sirve |
|---|---|
| `entregables/` | Versiones 2.0 y 2.1 en XLSB. La 2.0 agrupaba BAIT Voz y daba cero descansos del 1 al 3. |
| `corte_21_dic/enero_2_1/` | Turnos individuales, lista de agentes, cambios de disponibilidad y pendientes. Los cuatro CSV con datos de personal son de uso restringido. |
| `actualizacion/entregable_2_1/` | Copia del código del corte, dependencias, huellas SHA-256 de los insumos y CSV, reproducción y validaciones. |
| `../outputs/enero_2027/Intraday Telvista Enero 2027.xlsx` | Libro analítico anterior. Incluye mapas, comparación de horarios y simulación. Es la fuente del corte local del tablero. |
| `../Conocimiento_Walmart.md` y `../Plan_implementacion_y_correccion_Walmart.md` | Contexto general de la cuenta y antecedentes operativos. |

## Resultado de enero y diferencias con la web

| Indicador | Entregable 2.1 | Datos locales del tablero |
|---|---:|---:|
| Plazas semanales | 412 | 412 |
| Contactos previstos | 299,562 | 299,562 |
| Horas programadas | 73,594 | 75,783.5 |
| Horas netas | 66,382 | 68,367.5 |
| Personas distintas de Active List programadas | 451 | 447 |
| Incorporaciones proyectadas en enero | 56 | 56 |
| Agentes con cambios sugeridos | 111 | 96 |
| Grupos de cambio de disponibilidad | 27 | 24 |

La diferencia de 2,189.5 horas programadas se debe a la nueva distribución de jornadas y descansos con la semana inicial completa. En la versión 2.1 hay **10,818 turnos**, 69,974 horas de personal activo, 3,620 de clases y cero de prueba. Las 412 plazas permiten relevos. Entre los 451 activos programados hay 391 agentes y 60 agentes en capacitación.

El NS global ponderado de 90.05 % y el abandono de 1.21 % incorporan los supuestos de WhatsApp. **En voz se estiman 81.13 % de servicio y 2.30 % de abandono de 30 segundos o más.** No presentar el resultado combinado como cumplimiento real en voz. La demanda consta de 158,017 contactos de voz y 141,545 de WhatsApp.

| Operación | Canal | Plazas | Contactos | Horas programadas |
|---|---|---:|---:|---:|
| BAIT Mexicali | Voz | 153 | 110,690 | 28,359.5 |
| BAIT Movistar | Voz | 8 | 5,539 | 1,378 |
| BAIT Valle | WhatsApp | 59 | 25,689 | 10,107.5 |
| Sam’s Mexicali | Voz | 35 | 26,459 | 7,008 |
| Sam’s Valle | Voz | 18 | 11,064 | 3,061.5 |
| Bodega Mexicali | WhatsApp | 45 | 41,727 | 7,702.5 |
| Bodega Valle | WhatsApp | 14 | 27,118 | 2,398.5 |
| W2 Mexicali | WhatsApp | 30 | 20,828 | 5,083 |
| W2 Valle | WhatsApp | 30 | 20,828 | 5,076.5 |
| TET Voz | Voz | 10 | 4,265 | 1,703 |
| TET WhatsApp | WhatsApp | 10 | 5,355 | 1,716 |

## Fuentes y decisiones de programación

Los insumos del corte del 21 de diciembre se encuentran en `../../actualizaciones/`. Conservar estos archivos en su ubicación para reproducir el corte. Para un corte nuevo, verificar primero cuáles son los más recientes y adaptar las fechas de referencia.

- **12. Active List Walmart Diciembre 2026.xlsm**. Hoja Agentes, estatus Activo y exclusivamente los roles Agente y Agente en Capacitación. Se encontraron 429 y 74 respectivamente. Cruzar con Validacion TRESS al cierre del 21 de diciembre y excluir bajas.
- **Disponibilidades 21 Diciembre.xlsx**. Cruzar empleado y sede con disponibilidad aprobada. Quedaron 498 personas elegibles y cinco pendientes. Si faltan plazas, marcar los perfiles de prueba y separarlos de los reales.
- **Clases futuras a contratar.xlsx**. La primera conexión se cuenta desde Training Bay con su ventana y descanso dominical durante esa etapa. Desde Go Live se usa la disponibilidad de capacitación. Son proyecciones. Evitar contar dos veces a una persona que ya figure en la lista.
- **Walmart Intraday Telvista Enero 2027 2.0.xlsb**. Plantilla del cliente. Distinguirla de la copia entregable 2.0. La 2.1 conserva 27 hojas y aprovecha el espacio de Facturación de Motos sin demanda propia de enero para el pronóstico de BAIT Movistar. Los apoyos de esa operación a TET se cuentan en su canal de destino.
- **`../.wfm_enero/datos.json`**. Base de demanda por operación, AHT, histórico y cupos del mes. Para una revisión del pronóstico actualizar esta fuente de cálculo y conciliarla con lo autorizado.

### Jornadas, descansos y pausas

- Trabajar en hora del centro. En enero se suman dos horas a las disponibilidades de Mexicali. Los 28 intervalos diarios de servicio comienzan entre 08:00 y 21:30. La plantilla incluye las 48 medias horas del día.
- Para programar del lunes 28 de diciembre al domingo 3 de enero, copiar al 28–31 el volumen, AHT y requerimiento del 4–7 de enero en el mismo orden. Es una aproximación para la simulación. Reportar solo enero. La vista semanal del cliente conserva sus seis cortes, del 1, 2–8, 9–15, 16–22, 23–29 y 30–31. La planeación se hace de lunes a domingo.
- Una plaza trabaja seis días y descansa uno por semana completa. La versión 2.1 limita las rachas a seis días incluso entre canales TET. Las 107 plazas largas, 72 en BAIT Mexicali y 35 en Sam’s Mexicali, trabajan cuatro jornadas de ocho horas y dos de siete. Las demás trabajan seis de 6.5 horas. El 1 de enero se aplica la ventana especial de 10:00 a 19:00, con cierres hasta 19:30.
- **Control del arranque**. El 1 de enero trabajan 262 y descansan 150. El día 2 trabajan 348 y descansan 64. El día 3 trabajan 320 y descansan 92. Cada semana completa posterior suma 412 descansos.
- Lunch de 30 minutos en ambos sitios para turnos de más de cinco horas, incluidos 5.5, 6 y 6.5. Con cinco horas o menos no aplica. La programación 2.1 solo generó jornadas de 6.5, 7 y 8 horas. Para habilitar jornadas más cortas, adaptar el generador y sus comprobaciones antes de usarlo.
- En turnos de hasta siete horas inclusive, dejar al menos 90 minutos antes y después del lunch y 30 minutos entre el break y los extremos del turno. En jornadas mayores, el modelo usa 120 y 60 minutos respectivamente. El break dura diez minutos y hay una hora libre entre el final de una pausa y el inicio de la otra. Los inicios de pausas se optimizan en pasos de cinco minutos.

## Cálculo y presentación

- **Demanda**. La carga en Erlangs equivale a contactos por AHT en segundos dividido entre 1,800. Con Erlang C se busca la menor dotación que alcanza 90 % de atención en 20 segundos para voz y 120 para WhatsApp. En WhatsApp se divide la dotación entre dos y se redondea hacia arriba por concurrencia.
- **Servicio estimado**. En voz se simulan 2,000 corridas por operación con parámetros de servicio y paciencia basados en el histórico. El NS mide contactos atendidos dentro de meta sobre contactos ofrecidos. El abandono reportado excluye esperas inferiores a 30 segundos. Ponderar tasas y AHT por contactos. Para WhatsApp usar 100 % de NS y 0 % de abandono como referencia ante la falta de mediciones reales.
- **Capacidad**. Programados son los agentes con el turno asignado tras los recortes, antes de pausas. Agentes netos equivalen a programados menos los minutos de lunch y break del intervalo divididos entre 30. Las horas se obtienen sumando agentes por media hora y dividiendo entre dos. En enero se descuentan 5,409 horas de lunch y 1,803 de break.
- **Cobertura**. Calcular déficit como el máximo entre cero y requeridos menos netos. Para exceso invertir la resta. Calcular primero por operación e intervalo para evitar compensar faltantes con sobrantes de otros horarios. La 2.1 suma 6,869.5 horas de déficit y 9,224.5 de exceso. Las 412 plazas son presupuesto, no garantía de cobertura.
- **Libro analítico**. Mantener separados Lunch y Break, mostrar déficit y exceso, y comparar programados menos horario completo con los mismos agentes, incluidos los de prueba. Presentar cambios de disponibilidad agrupados de A a B por número de personas y sin fechas. En el resumen del XLSX se pidió retirar horas netas y de prueba y renombrar H con ID como Facturable. La plantilla XLSB conserva Horas programadas. En RealTIME las horas facturables requieren capturas y se calculan con el menor entre solicitados y conectados por intervalo, dividido entre dos.

## Reproducir y validar la versión 2.1

Desde `aplicacion/`, con Node.js en PATH y Python con los paquetes de [requirements.txt del generador](actualizacion/entregable_2_1/requirements.txt). Se probó con Node.js 25.6.1 y Python 3.12.14 del entorno de Codex en esta Mac. El entorno del tablero tiene dependencias distintas.

```sh
PY="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python"
"$PY" actualizacion/entregable_2_1/reproducir.py
```

El comando valida en una carpeta temporal y la elimina al terminar. Para conservar una copia añadir `--salida "entregables/Comprobacion enero 2027.xlsb"` con un nombre nuevo. El generador rechaza destinos existentes. No publica en MySQL ni cambia el tablero.

1. El archivo `corte.json` fija las huellas de cinco insumos. La lectura del personal, programación, simulación y consolidación producen cuatro CSV internos que se cotejan con las huellas del corte. Las fuentes nominales permanecen en sus rutas originales.
2. Los scripts de enero producen los datos por intervalo. El generador binario actualiza las celdas, índices y fórmulas de la plantilla y permite que Excel reconstruya la cadena de cálculo al abrir.
3. Se comprueban las hojas, la estructura, descansos, horas y 16,368 combinaciones de operación, fecha y media hora. El tablero utiliza 9,548 combinaciones de servicio. Verificar en Excel que abre sin reparación y revisar los selectores del 1 y 31 de enero.
4. El 22 de diciembre se reprodujo el mismo binario inicial y coincidieron los cuatro CSV. El archivo 2.1 guardado posteriormente en Excel tiene una huella distinta. Coincidieron los 218,455 valores numéricos contrastados del resumen, semanas, días, intervalos, distribución y pronósticos.

Este generador es una copia histórica específica de enero de 2027. Para otro corte trabajar en una copia separada y revisar insumos, fechas, plantilla, cupos, identificadores, reglas, rangos y totales de validación. Mantener el histórico reproducible.

## Tablero y trabajo pendiente

El tablero usa Flask, HTML, CSS, JavaScript y MySQL. [README.md](README.md) detalla la instalación y las cargas. `Iniciar.command` abre el servicio local en `http://127.0.0.1:5027/` con el puerto predeterminado. La base predeterminada es `wfm_walmart` y utiliza las tablas `wfm_cortes`, `wfm_intervalos`, `wfm_detalle` y `wfm_capturas`. `Tablero.html` sirve como consulta sin conexión.

**Queda pendiente sincronizar la web con la 2.1.** Los valores de la comparación proceden de `datos/enero_2027.json` y `datos/origen_enero.json`. No se confirmó el corte activo de MySQL porque este entorno denegó la conexión local por TCP y por socket. No se realizaron cambios a la base.

- Para revisar MySQL en modo de lectura, usar `MYSQL_SOCKET=/tmp/mysql.sock .venv/bin/python app.py --revisar` cuando esté disponible ese socket.
- El importador web recibe el XLSX analítico y, opcionalmente, RealTIME en CSV. El XLSB del cliente tiene otro formato. Para sincronizar, construir el XLSX con la programación 2.1 y actualizar en conjunto turnos, clases, pausas, comparativo de horario completo y cambios sugeridos. El script `actualizacion/desde_intraday.py` comprueba que se mantenga el mismo plan y rechazará el cambio de turnos.
- Antes de publicar un nuevo corte, comprobar los totales de la tabla anterior y preservar las capturas históricas. Actualizar la vista estática con `.venv/bin/python app.py --preview` después de conciliar los datos locales. Verificar el corte registrado en MySQL y el mostrado por Flask.
