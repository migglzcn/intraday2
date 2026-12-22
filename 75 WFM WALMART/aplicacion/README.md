# Intraday · Walmart y Telvista

Consulta la [memoria del proyecto y el entregable 2.1](MEMORIA_PROYECTO_WFM.md) para retomar la programación de enero. Los datos locales del tablero descritos abajo corresponden al corte anterior.

## Actualización del 21 de diciembre de 2026

Abre la pestaña **Clases** para consultar las fechas de incorporación y las horas por operación. El detalle interno está en corte_21_dic. Los CSV con IDs son de uso restringido a WFM. El Excel de ese directorio es un corte de carga resumido para el tablero. El corte vigente se importó de outputs/enero_2027/Intraday Telvista Enero 2027.xlsx.

En **Mapa de personal → Pausas** se muestran Lunch y Break en minutos y agentes equivalentes. Cada 30 minutos acumulados equivalen a un agente. En **Horario completo** se resta la columna Antes del recorte a Programados para cada intervalo, antes de pausas. La referencia de 46 horas también refleja cambios de plantilla y de horario. Ambas vistas admiten filtros y exportación CSV. Los cortes sin el desglose de Distribucion conservan las vistas anteriores.

Para sincronizar una revisión del mismo plan, ejecuta desde la carpeta aplicacion `.venv/bin/python actualizacion/desde_intraday.py` y luego `.venv/bin/python app.py --preview`. El siguiente arranque de Flask registra el corte en MySQL. Si cambian las operaciones, la demanda o los turnos, revisa el origen de las clases antes de actualizar.

- El Active List del 21 de diciembre a las 16:47 contiene 429 agentes y 74 agentes en capacitación con estatus Activo. Solo se admiten esos dos roles, sin roles mixtos. Hay cinco personas sin disponibilidad aprobada y 498 con disponibilidad aprobada. El detalle de las 503 está en Active_List_agentes_y_capacitacion.csv.
- Se programan 447 personas distintas del listado durante el mes, 386 agentes y 61 agentes en capacitación. Las 412 plazas semanales permiten relevos. La propuesta considera dos apoyos semanales de Facturación de Motos en TET Voz y tres en TET WhatsApp. Las clases futuras se presentan por separado. No se requieren perfiles de prueba bajo estos supuestos.
- El archivo de clases contiene ocho grupos. Se usa la cantidad requerida por estar vacía la columna Contratados. En enero se proyectan 15 altas en BAIT Valle, 25 en BAIT Mexicali, ocho en Sam’s Mexicali y ocho en W2 Mexicali. En febrero empiezan otras 45. No se cuentan días anteriores al inicio de Training Bay. Hasta el día previo a Go Live se usa su ventana de Training Bay, con descanso dominical. Desde Go Live se usa la columna J con los horarios explícitos de cada grupo. La columna H solo especifica turnos generales.
- El reloj de Mexicali se convirtió a CT (+2 h en enero). La disponibilidad es una ventana para programar dentro del horario de operación. Se mantiene la excepción de Año Nuevo del plan previo, con reubicación de ventanas para el horario especial. Para verificar la programación usa las columnas de entrada, salida, lunch y break en Programacion_interna.csv.
- Se programaron 72,163.5 h brutas de Active List y 3,620 h brutas proyectadas de clases para 75,783.5 h. La suma de faltantes es 6,444.92 h y la de excesos es 10,785.42 h. El aporte de las clases asume asistencia y capacidad completas desde Training Bay. La propuesta no acredita horas efectivamente conectadas o facturables.
- La hoja de cambios incluye las propuestas que reducirían al menos 30 minutos de déficit mensual por persona con movimientos de hasta dos horas. Son escenarios de mejora independientes del plan programado. El archivo Cambios_internos.csv identifica los casos.
- El tablero reconoce el corte actualizado por el contenido del XLSX. Los tres archivos de personal son insumos del cálculo de enero. El formulario de Flask admite el Intraday resultante y las capturas RealTIME.

## Consulta y simulación

Abre **Tablero.html** en el navegador. Contiene el corte de enero de 2027 y funciona sin red. Para consultar las horas críticas abre **Simulador → Por hora**. Elige un día para ver las cifras de esa fecha. Con todo el mes se muestran promedios y picos con sus fechas. Cada franja dura 30 minutos en hora del centro de México.

1. Filtra operación o canal. La plantilla se calcula sobre el mes completo. El día dentro de la simulación solo filtra el detalle.
2. Elige **Conservar y reforzar** para mantener la programación neta del Intraday, incluidas las incorporaciones previstas. Elige **Diseñar desde cero** para reconstruir todos los turnos con disponibilidad flexible.
3. Selecciona duración y porcentaje del requerimiento. Pulsa **Simular mes**. El porcentaje multiplica los agentes necesarios por operación y franja, con redondeo hacia arriba. Para cubrir la demanda de referencia usa 100 %. El simulador parte del requerimiento de la hoja 04. Un cambio de tráfico o AHT requiere recalcular el Intraday.
4. **Plantilla** resume las plazas por operación. **Por hora** compara la demanda con el plan original. **Turnos** muestra personas por horario de entrada y salida. **Horarios individuales** incluye pausas e identifica cada persona por operación e ID simulado. **Cobertura** comprueba el resultado final por operación, día y hora. **Exportar** incluye todas las páginas del detalle seleccionado.

## Meta de nivel de servicio del 90 %

Se usa Erlang C con la columna Contactos y el AHT (s) de la hoja 04 para cada operación y media hora. Para voz se busca el 90 % en 20 segundos. Para WhatsApp se busca el 90 % en 120 segundos y se consideran dos conversaciones simultáneas por agente, redondeando hacia arriba. En el último corte, WhatsApp muestra 100 % de servicio y 0 % de abandono como valores de referencia porque no hay mediciones reales. El cálculo de personal conserva la meta del 90 %. El factor de dotación al 100 % cubre todo el nuevo requerimiento. Las métricas de RealTIME se calculan con los datos capturados y son independientes de esta meta.

Los cortes de MySQL con este cálculo llevan el prefijo ns90. Las versiones anteriores permanecen en la base y se excluyen del selector de esta versión. Si utilizabas otros cortes, vuelve a importar sus XLSX y las capturas asociadas para verlos al 90 %. Las propuestas de la hoja 10 corresponden al libro de origen.

## Resultados de enero de 2027

| Escenario | Personas | Refuerzos | Déficit final | Exceso final |
|---|---:|---:|---:|---:|
| Mantener 412 plazas y reforzar con 6.5 h | 568 | 156 | 0 h | 20,393.83 h |
| Mantener 412 plazas y reforzar con 7.5 h | 563 | 151 | 0 h | 22,749.50 h |
| Rediseñar con 6.5 h | 516 | — | 0 h | 8,895.50 h |
| Rediseñar con 7.5 h | 486 | — | 0 h | 16,189.50 h |

El 5 de enero se necesitan 252 personas netas de 12:30 a 13:00. El plan original tiene su mayor faltante de 09:00 a 09:30 el 21 de enero, con 63 refuerzos simultáneos. Los faltantes se redondean por operación y los excesos de otra línea o franja se conservan por separado. Los promedios incluyen todos los días del mes.

En **simulaciones** se encuentran el comparativo de 14 escenarios, la demanda por horario y por fecha, los resúmenes de turnos y los horarios individuales. Los sufijos 390min y 450min equivalen a 6.5 y 7.5 horas.

### Supuestos

- Se busca cubrir la capacidad por media hora. El resultado es una propuesta factible bajo los supuestos, sin garantía de mínimo global ni de atención de todos los contactos. No constituye una instrucción de contratación. El corte del 21 de diciembre incluye 3,620 horas de clases previstas y cero horas de prueba.
- Cada escenario usa una duración fija para los turnos generados, dentro de la ventana con requerimiento o programación de cada operación y fecha. Una persona simulada queda en una operación, con un turno diario como máximo, hasta seis días y hasta 46 horas por semana de lunes a domingo. Las semanas parciales incluyen solo el mes de análisis. No se imponen mínimos de horas, vacaciones, ausencias, disponibilidad individual ni límites específicos por contrato. Valida esos puntos antes de asignar personas reales. En especial, el rediseño a 7.5 horas puede superar las 39 horas de algunas líneas.
- En ambas sedes, con más de 5 horas se asignan 30 minutos de lunch, con márgenes de 90 minutos en jornadas de hasta 7 horas y de 120 minutos en jornadas mayores. El break de 10 minutos termina una hora antes del lunch o comienza una hora después del regreso. Deja 30 minutos al inicio y al final hasta 7 horas inclusive y 60 minutos en jornadas mayores. Con 5 horas se toma solo el break.
- Se prueban asignaciones desde la primera y la última franja pendiente, se eliminan turnos redundantes y se distribuyen las jornadas entre IDs simulados. El cálculo se ejecuta en el navegador. Los cambios de disponibilidad de la hoja 10 son propuestas independientes. Ningún escenario modifica el Excel o los horarios de la base.

## Cargar datos con Flask y MySQL

En Mac, con MySQL en ejecución, abre **Iniciar.command**. La aplicación usa la dirección local http://127.0.0.1:5027/ y requiere mantener la ventana de Terminal abierta. El primer inicio crea la base configurada si falta, aplica schema.sql y registra datos/enero_2027.json una vez por versión. La vista HTML independiente conserva siempre la versión de enero. Para detener Flask usa Control+C.

La conexión predeterminada usa la base **wfm_walmart** en el MySQL local. El lanzador prefiere el socket /tmp/mysql.sock si está disponible. Puedes elegir una base existente mediante MYSQL_DATABASE y definir MYSQL_USER, MYSQL_HOST, MYSQL_PORT, MYSQL_SOCKET y MYSQL_PASSWORD en el entorno. Si se rechaza el acceso por contraseña, Terminal permite ingresarla de forma oculta. Usa una cuenta con permisos sobre la base elegida. El arranque necesita permisos de creación para preparar las tablas. El servidor está pensado para consulta local en un equipo de confianza.

Desde esta carpeta, con el entorno Python instalado, ejecuta `.venv/bin/python app.py --revisar` para comprobar en modo de lectura la versión del servidor, las cuatro tablas WFM y los totales por corte. Para inicializar sin abrir el servidor usa `.venv/bin/python app.py --instalar`. Si la base ya tiene información, verifica el nombre y el esquema antes de inicializar. Las tablas del tablero son wfm_cortes, wfm_intervalos, wfm_detalle y wfm_capturas. La tabla wfm_detalle almacena los minutos de Lunch y Break y la referencia de horario completo por intervalo.

### Archivos de carga

- **Intraday final en XLSX** para registrar un mes. Usa el formato de Intraday Telvista Enero 2027.xlsx con fórmulas recalculadas en Excel, encabezados en la fila 4 y las hojas 01. Resumen y 04. Por Intervalo. El importador comprueba claves, días, franjas, contactos y horas. La hoja 10. Cambios de disponibilidad aporta los grupos de cambio y RealTIME aporta las columnas E y F si están capturadas. Se guarda cada libro distinto como un corte. Repetir el mismo archivo conserva el corte existente.
- **RealTIME en CSV UTF-8** opcional. Descarga la plantilla en Cargar datos → RealTIME. Conserva las filas a actualizar y llena solicitados y conectados, incluidos ceros explícitos. Los campos son operacion, fecha AAAA-MM-DD, hora HH:MM, solicitados y conectados. Se reemplazan ambos datos solo en las claves incluidas del corte activo. Se rechazan duplicados, filas incompletas y claves desconocidas. El límite es de 25 MB por archivo.
- El tablero consume el Intraday calculado. No necesita Active List, credenciales de agentes, el Forecast ni la programación interna para estas vistas. Las conexiones de enero están pendientes. RealTIME considera provisionalmente cubierto cada intervalo con solicitud positiva y conexión de al menos 100 % de esa solicitud. La meta global es 90 %. Se cuentan como horas facturables el menor valor entre solicitados y conectados dividido entre dos.

## Verificación técnica

- `.venv/bin/python -m unittest discover -s tests -v` valida Flask, la importación y las consultas mediante una base de prueba en memoria. La comparación con el Excel de referencia se omite cuando no está disponible.
- `node tests/simulacion.cjs` reconstruye cada intervalo a partir de los turnos en bloques de diez minutos y valida descansos, jornadas y cobertura. Agrega `--exportar` para regenerar los CSV de enero.
- `.venv/bin/python app.py --preview` actualiza Tablero.html con los archivos de static, templates y la copia de enero.
