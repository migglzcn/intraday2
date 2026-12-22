# Walmart y Telvista · Enero de 2027

**Datos del 18 de diciembre de 2026. Simulación actualizada el 21 de diciembre.** Propuesta de horarios y topes por media hora, pendiente de autorización de Walmart. La conexión real de enero todavía no está disponible.

## Qué presentar y qué reservar

- [Forecast de facturación](<Forecast Telvista Facturación Enero 2027.xlsx>) reúne la propuesta económica, el nivel de servicio de voz y las bandas de abandono. La hoja **Presupuesto de origen** permite rastrear la plantilla hasta las filas del archivo recibido.
- [Intraday](<Intraday Telvista Enero 2027.xlsx>) contiene la propuesta de topes. Las hojas **01 a 04** agrupan el mes, los cortes de facturación, los días y los intervalos. Las hojas **05 a 08** explican la incertidumbre y muestran cuándo se concentra el riesgo. **RealTIME** queda preparado para la captura futura.
- [Programación interna](<Programación interna Telvista Enero 2027.xlsx>) incluye los identificadores de personal y la disponibilidad. **Uso exclusivo de WFM**. Los perfiles con prefijo P son de prueba. Los dos libros de presentación omiten los identificadores.

Los libros se entregan en formato XLSX. El Intraday se reconstruyó a partir de los datos de la versión binaria V2. Se conservan los archivos de origen sin cambios. Los nuevos libros contienen las vistas de trabajo de enero y prescinden de hojas auxiliares obsoletas, acuerdos de meses previos, correos y automatizaciones del formato original.

## Conciliación de horas y capacidad

| Concepto | Horas | MXN sin IVA |
|---|---:|---:|
| Presupuesto solicitado | 76,639.5 | 11,998,680.12 |
| Reducción de 48 a 46 horas semanales | 856.0 | 134,015.36 |
| Propuesta ajustada | 75,783.5 | 11,864,664.76 |
| Asignación a personal identificado | 68,357.0 | 10,701,971.92 |
| Pendiente de sustituir perfiles de prueba | 7,426.5 | 1,162,692.84 |

La tarifa es $156.56 por hora. La propuesta cubre el 100% del presupuesto ajustado y el 98.88% del original. El 90.20% de las horas propuestas tiene un ID real. **Este porcentaje de horas es independiente de la meta de cubrir el 90% de los intervalos**. Los importes quedan sujetos a autorización, asistencia y evidencia de conexión. El descuento de 5,562 horas de lunch y 1,854 de break deja 68,367.5 horas netas para atender contactos.

| Línea | Plantilla | A 46 h | Horas propuestas | Horas con perfiles de prueba | Contactos |
|---|---:|---:|---:|---:|---:|
| BAIT Mexicali | 153 | 72 | 29,191.5 | 3,069.5 | 110,690 |
| BAIT Valle | 59 | 0 | 10,354.5 | 2,301 | 25,689 |
| BAIT Movistar | 8 | 0 | 1,404 | 0 | 5,539 |
| Sam’s Mexicali | 35 | 35 | 7,280 | 808 | 26,459 |
| Sam’s Valle | 18 | 0 | 3,159 | 351 | 11,064 |
| Bodega Mexicali | 45 | 0 | 7,897.5 | 721.5 | 41,727 |
| Bodega Valle | 14 | 0 | 2,457 | 0 | 27,118 |
| W2 Mexicali | 30 | 0 | 5,265 | 175.5 | 20,828 |
| W2 Valle | 30 | 0 | 5,265 | 0 | 20,828 |
| TET Voz | 10 | 0 | 1,755 | 0 | 4,265 |
| TET WhatsApp | 10 | 0 | 1,755 | 0 | 5,355 |
| **Total** | **412** | **107** | **75,783.5** | **7,426.5** | **299,562** |

## Reglas de programación

1. La selección considera 433 candidatos con identificación, estatus vigente en TRESS, etapa OPERA o TB y disponibilidad aprobada en NICE. Se respeta la plantilla semanal por negocio. Los tres libros de enero omiten nombres y correos. El listado nominal se conserva en Active List. El algoritmo compara perfiles disponibles e intercambia turnos y comidas para cubrir el tráfico. Es una optimización heurística sin garantía de óptimo global.
2. Se habilita una bolsa de prueba de 10% redondeada hacia arriba, con disponibilidad de 09:00 a 19:00 CT. BAIT Valle cuenta con 46 personas identificadas para 59 puestos después de separar a los ocho OpM. Requiere 13 perfiles de prueba y un decimocuarto solo del 1 al 3 de enero porque una persona carece de disponibilidad el domingo. Se asignan 39 perfiles de prueba en el primer corte y 40 en cada semana completa.
3. Los ocho OpM de Valle atienden exclusivamente las 5,539 llamadas de BAIT Movistar que el pronóstico identifica con MXL. Cada semana se reasigna una persona de Facturación a TET Voz y dos a TET WhatsApp. El resto de Facturación queda fuera de la operación.
4. Toda la planeación se expresa en CT. Se suman dos horas a la disponibilidad de Mexicali en enero. BAIT opera de 09:00 a 21:00 y las demás líneas de 08:00 a 21:00. El 1 de enero se reubica la disponibilidad para operar de 10:00 a 19:00 y se dejan dos personas por línea hasta las 19:30.
5. La semana de planeación va de lunes a domingo. Se arma una base de 46 horas en seis días y se recortan a 6.5 horas diarias las jornadas de 39. Los 72 puestos largos de BAIT Mexicali y los 35 de Sam’s Mexicali conservan 46 horas. Del 1 al 3 se consideran tres días de trabajo de 8 o de 6.5 horas. Las jornadas de diciembre quedan fuera del control de enero y requieren conciliación en el cambio de mes.
6. En ambas sedes el lunch dura 30 minutos en turnos de más de 5 horas. Para 5 horas o menos se omite. El margen mínimo entre entrada e inicio del lunch y entre regreso y salida es de 90 minutos para jornadas de hasta 7 horas y 120 minutos para jornadas mayores. El break de 10 minutos termina 60 minutos antes del lunch o inicia 60 minutos después del regreso. Respeta 30 minutos a cada extremo del turno hasta 7 horas inclusive y 60 minutos en turnos más largos. Ambas pausas reducen la capacidad en los intervalos donde coinciden. La programación bruta se mantiene.
7. La facturación se corta de sábado a viernes. Solo se suman días de enero. Los cortes del 1, 2–8, 9–15, 16–22, 23–29 y 30–31 aportan respectivamente 2,838.5, 18,037.5, 16,774, 16,815.5, 16,743 y 4,575 horas.

## Disponibilidad y cobertura

La hoja **09. Mapas de personal** muestra 4,026.83 horas de déficit estimado y 12,224.83 horas de exceso respecto a la necesidad por tráfico. Cada operación se mide por separado. La vista RealTIME requiere solicitudes y conexiones capturadas.

**10. Cambios de disponibilidad** reúne 21 combinaciones de horario actual y solicitado en hora del centro. Cada fila cuenta una vez a cada agente que requiere ese cambio. Hay 43 agentes distintos y 13 aparecen en más de una combinación. En **Active List → Cambios enero 2027** se pueden filtrar las columnas J y K por esos mismos horarios para consultar las fechas y los nombres. F y G muestran las ventanas actual y solicitada en hora local. En Mexicali se restan dos horas a CT. Q permite registrar la respuesta.

Se evaluaron cambios de entrada por media hora del 2 al 31 de enero con la misma duración de turno y de disponibilidad. Se excluyeron descansos, el festivo del 1 de enero y perfiles de prueba. Cada cambio seleccionado evita al menos 30 minutos de déficit y supera la mejor alternativa evaluada dentro de la ventana actual. Se recalcula la necesidad pendiente tras cada propuesta para evitar doble conteo.

La selección de 43 personas y 178 turnos podría reducir el déficit en 121 h 40 min, hasta 3,905.17 h, sin aumentarlo en otra franja. El escenario base conserva la disponibilidad original. Registrar una respuesta no modifica los turnos. Si se autorizan cambios, se requiere actualizar la programación y repetir la simulación.

## Servicio y abandono

Se usa el pronóstico del archivo adjunto al correo del cliente, con 158,017 llamadas y 141,545 contactos digitales. La demanda conjunta de Bodega se reparte por media hora con la mezcla de la V2. Cuando falta esa referencia se usa la proporción 45/59 para Mexicali. Valle recibe el remanente. Se preserva el volumen de cada franja.

| Voz | NS en 20 s | Rango predictivo del 95% | Abandono desde 30 s | Rango predictivo del 95% |
|---|---:|---:|---:|---:|
| BAIT Mexicali | 87.61% | 84.55–90.77% | 0.75% | 0.50–1.02% |
| BAIT Movistar | 62.73% | 54.08–69.52% | 10.85% | 7.16–15.10% |
| Sam’s Mexicali | 90.77% | 88.59–92.72% | 1.03% | 0.72–1.41% |
| Sam’s Valle | 84.38% | 81.76–86.82% | 2.58% | 1.98–3.26% |
| TET Voz | 85.72% | 82.89–88.39% | 2.69% | 1.45–4.16% |
| **Total voz** | 86.99% | 84.82–89.17% | 1.33% | 1.09–1.57% |

**BAIT Movistar requiere atención antes de comprometer el nivel de servicio.** Solo tres de los ocho OpM tienen disponibilidad habitual anterior a las 13:00. La franja de 12:00 a 12:30 queda por debajo de la meta los 31 días y la de 12:30 a 13:00, en 30 días. Conviene revisar la posibilidad de adelantar disponibilidades con los OpM y repetir la simulación antes de cambiar los turnos. La propuesta actual respeta las ventanas recibidas.

**WhatsApp requiere revisar BAIT Valle y Bodega Valle.** Los resultados orientativos son 45.11% y 6.58% a 120 segundos. Influyen el AHT de 40 minutos en BAIT Valle y la distribución de Bodega entre sedes. Confirmar los tiempos reales y la mezcla por sede antes de comprometer estas tasas.

### Método y límites

- Se cruza el Skill ID con el catálogo de Telvista y se restringe a inbound. Se quitan duplicados por fecha, media hora y skill. Las llamadas de salida quedan fuera. Las fuentes históricas cubren del 1 de octubre al 17 de diciembre de 2026 con cobertura desigual. Sam’s comparte muestra entre sedes, Movistar tiene 283 encoladas y 10 abandonos y TET aporta 33 días.
- Para voz se simulan 2,000 meses por línea en una cola por orden de llegada. La entrada es Poisson por franja y la atención y la paciencia son exponenciales. Se conserva la cola entre intervalos del día. La disponibilidad neta cambia cada cinco minutos. Una llamada que no logra atención al cierre se considera abandonada. El AHT usa la V2 por intervalo, 552.83 segundos para Movistar o 700 segundos cuando falta una referencia de voz. La paciencia se estima con la suma de la espera de atendidas y abandonadas dividida entre abandonos.
- Se dividen las atendidas en hasta 20 segundos entre las ofrecidas. El abandono bruto incluye todas las salidas sin atención. El neto resta los abandonos menores de 30 segundos y conserva como denominador las ofrecidas. Las tasas de cada corte se ponderan por volumen. No se impone un abandono mínimo ni se sustituye el 100% de servicio por cero.
- Los intervalos de confianza aproximados de la media se calculan remuestreando días del mismo día de la semana en 100 bloques con 20 trayectorias cada uno. Se descuenta la variación interna de simulación y se limita el resultado al intervalo de 0 a 100%. Un IC en blanco indica varianza no identificable o falta de datos. El rango predictivo presenta los percentiles 2.5 y 97.5 de escenarios con demanda. Las probabilidades son frecuencias condicionadas a los supuestos.
- Falta una serie de conexión neta histórica por franja para contrastar la precisión. El escenario supone asistencia completa y cobertura efectiva de los puestos de prueba. Las bandas no incluyen ausentismo, cambios de operación ni errores sistemáticos de tráfico.
- Erlang C aproxima la necesidad de agentes y el nivel de servicio digital, con dos conversaciones simultáneas por persona, objetivo de 80% a 120 segundos y AHT de 720 segundos, salvo BAIT Valle. No se proyecta abandono de WhatsApp sin una base específica.

## Correcciones y comprobaciones

- La semana 6 de Sam’s Valle usaba 427 horas de Mexicali en la antigua celda G41. Su detalle de origen suma 169. Al quitar 258 horas, el resumen pasa de 74,571.5 a 74,313.5. La nueva asignación aporta 195 horas en ese corte y 3,159 en el mes. El cambio de programación agrega 1,470 horas al total corregido.
- Se toma el 1 de enero del forecast de Walmart con 2,701 llamadas BAIT de voz entre ambos grupos. Se incluye el 31 de enero. Sam’s Valle se calcula como voz. Se retiran los factores manuales de servicio y abandono y los supuestos de 95% de atención fija.
- Se comprobaron 12,772 registros de agente y día, incluidos los descansos, y 2,060 controles de persona y semana. La plantilla, duración, jornada, comida y pertenencia a una sola línea por día conciliaron. Se contrastaron los 11,124 turnos trabajados con las 9,548 filas de cobertura. No se dejan conexiones simuladas en RealTIME.
- **RealTIME** recibe en las columnas E y F los solicitados autorizados y conectados equivalentes de media hora. Solo se computan horas con ambas cifras. Se reconoce el menor de los dos valores multiplicado por 0.5. Si se solicitan 50 y se conectan 55, se cuentan 25 horas y se reportan 2.5 de excedente. El excedente de otra franja no compensa un faltante. Se deben registrar los conectados elegibles conforme a la jornada y conciliar por separado las excepciones autorizadas.
- **Control real** usa provisionalmente conexión de al menos 100% del requerimiento positivo para clasificar cada intervalo con ambas capturas. El objetivo agregado es 90%. La tolerancia contractual está pendiente. Una conexión sin informar queda pendiente y una solicitud de cero queda fuera del denominador.
- Los valores de simulación, las bandas y los horarios corresponden al corte documentado. Las fórmulas actualizan los agregados dentro de cada libro. Si se cambia el tráfico, la disponibilidad, la dotación o el AHT, se deben regenerar los tres libros juntos para conservar la conciliación.
