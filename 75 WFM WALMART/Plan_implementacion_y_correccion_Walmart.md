# Walmart y Telvista · Plan de implementación y corrección WFM

**Corte del diagnóstico** · 18 de diciembre de 2026  
**Periodo de planeación** · Enero de 2027  
**Uso interno** · Client Care, Workforce Management (WFM), Operaciones y Facturación

El objetivo es **cumplir la meta de Walmart del 90% de los intervalos y maximizar las horas facturables**, reduciendo el tiempo conectado por encima del tope autorizado. El tráfico real puede concentrarse en franjas distintas a las previstas. El pronóstico ayuda a decidir cuándo mover turnos, pausas y comidas y cuándo sustentar una solicitud de capacidad adicional.

La prioridad es corregir el Intraday de enero y conciliarlo con la plantilla y el pronóstico de Walmart. El análisis estadístico propio comenzará con **BAIT y Sam’s de Telvista**, con resultados por negocio y un consolidado. Los controles del Intraday abarcan la cuenta completa.

## Regla de decisión por intervalo

### Meta del 90% de los intervalos

Walmart evalúa **agentes conectados frente a agentes solicitados** en cada franja de 30 minutos. La meta es que al menos el 90% de las franjas evaluables cumpla la regla del cliente. Cada franja cuenta una vez, independientemente del tamaño de la plantilla solicitada.

1. Cruzar el requerimiento autorizado de Walmart con la conexión real de W Track u Horas Intervalos por fecha, media hora y servicio. Registrar el desglose por sede y canal establecido en el requerimiento.
2. Mostrar la diferencia en agentes como `conectados − solicitados` y el porcentaje de conexión como `100 × conectados / solicitados`. Si faltan datos, marcar el intervalo pendiente. Con cero solicitados, el porcentaje queda sin definir.
3. Aplicar la tolerancia que acepte Walmart para clasificar cada franja. Queda por confirmar el mínimo de conexión, el tratamiento de los excedentes, qué franjas se evalúan y el periodo de corte. Hasta entonces, mostrar las cifras observadas y dejar pendiente la clasificación.

**Ejemplo.** Si Walmart solicita 50 agentes y se conectan 48, faltan 2 y la conexión es del 96%. El 90% es la meta del conjunto de intervalos. La condición para que esta media hora cuente como cumplida depende de la tolerancia acordada.

- Calcular el porcentaje como `100 × intervalos cumplidos / intervalos evaluables`. Aplicar el criterio a cada franja antes de sumar. Con cero intervalos evaluables, mostrar «no aplica».
- El mínimo de franjas cumplidas es `0.90 × intervalos evaluables` redondeado hacia arriba al entero siguiente cuando exista una fracción. Por ejemplo, con 26 intervalos evaluables hacen falta 24. Con 23 se alcanza solo el 88.46%.
- En cada corte mostrar cumplidos, incumplidos, pendientes y oportunidades restantes. Si el periodo contiene 26 franjas evaluables, el tercer incumplimiento deja el máximo posible en 23 de 26.
- Cruzar en la misma franja el forecast de Walmart, las llamadas recibidas, los agentes necesarios según tráfico, el tope autorizado y la conexión real. Si la demanda supera la capacidad autorizada, cuantificar la diferencia y registrar la solicitud de ajuste y su respuesta.

### Tope facturable

Walmart determina el tope facturable en el Intraday autorizado. La plantilla mensual limita los recursos disponibles. La necesidad estimada por tráfico sirve para anticipar riesgos de servicio. Si el modelo estima que hacen falta 55 agentes y Walmart autorizó 50, WFM debe mostrar los cinco adicionales como necesidad pendiente de autorización.

**Ejemplo con dos medias horas del mismo servicio.** Se supone que todos permanecen conectados durante el intervalo completo, dentro de jornada y sin excepciones.

| Intervalo | Agentes autorizados | Conectados | Horas facturables | Horas excedentes sin pago | Horas descubiertas |
|---|---:|---:|---:|---:|---:|
| 10:00–10:30 | 50 | 55 | 25 | 2.5 | 0 |
| 10:30–11:00 | 50 | 45 | 22.5 | 0 | 2.5 |
| **Total** | — | — | **47.5** | **2.5** | **2.5** |

En la primera franja la conexión alcanza el **110%** de lo solicitado. Walmart paga hasta el **100%** de las horas autorizadas, equivalente al 90.9% del tiempo conectado. En la segunda franja la conexión alcanza el **90%** de lo solicitado y se paga el 100% del tiempo conectado.

En conjunto se cubre el 95% de las horas autorizadas. Si los turnos permiten trasladar cinco conexiones de la primera franja a la segunda antes de operar, se facturan **50 horas con las mismas 50 horas de conexión**. Una vez transcurridos los intervalos, el excedente de uno no compensa el déficit del otro.

### Cálculo y control

1. Cargar el tope vigente de Walmart para cada fecha, franja y servicio, respetando el desglose autorizado por canal y sede. Si falta la autorización de una franja, marcarla como pendiente. Con tope explícito de cero, toda conexión ordinaria queda fuera del pago.
2. Calcular las horas autorizadas como `agentes autorizados × 0.5`. Para las conexiones reales, sumar los minutos elegibles dentro de la jornada de cada agente y dividir entre 60. Evitar contar el mismo minuto en dos skills.
3. Calcular por franja las horas facturables ordinarias como `mínimo(autorizadas, elegibles)`, las excedentes como `máximo(elegibles − autorizadas, 0)` y las descubiertas como `máximo(autorizadas − elegibles, 0)`. Aplicar después las recuperaciones validadas, limitadas al déficit y la jornada disponible. Registrar las ampliaciones autorizadas con su vigencia.
4. Sumar los resultados de las franjas para obtener el día y el mes. Medir **cobertura** con horas acreditadas dentro del tope entre horas autorizadas y **aprovechamiento de la conexión** con horas de conexión pagadas entre horas conectadas. Si el denominador es cero, marcar el indicador como no aplicable.

## 1. Calendario de trabajo

La revisión del 21 de diciembre y el arranque del 1 de enero figuran en la [base de conocimiento](Conocimiento_Walmart.md). Las fechas intermedias y la asignación de tareas son propuestas para organizar la ejecución.

| Fecha | Responsable propuesto | Trabajo y criterio de cierre |
|---|---|---|
| 18 dic | Juan Carlos Ruvalcaba y Alfredo García | Confirmar qué versión se envió para el plazo del 15 dic y cuál validó Walmart. Registrar versiones, fechas y pendientes. |
| 18–21 dic | Alfredo García y Diana Campos | Corregir la fórmula en una copia del Intraday y conciliar horas por sede y negocio. Presentar a Omar León el diagnóstico, la copia de trabajo y las decisiones abiertas el 21 dic. |
| 21–23 dic | Client Care y WFM | Validar canales, volúmenes y excepciones con Walmart. Entregar la comparación por intervalo y documentar cada ajuste. |
| 21–24 dic | Reportería WFM y Daniel Tapia | Integrar CSV y catálogo. Reproducir el histórico de control y entregar el listado de excepciones por Skill ID. |
| 26–29 dic | Planeación WFM, Damaris Becerra e Iván Soto | Probar el pronóstico interno, simular la cobertura de Mexicali y Valle y revisar turnos, descansos y comidas. |
| 30–31 dic | Operaciones, WFM y Facturación | Probar el ciclo completo con un día histórico y simular el 1 de enero. Registrar la versión apta para operar y los casos pendientes. |
| 1–8 ene | WFM en tiempo real y Client Care | Vigilar cobertura, demanda y horas. Revisar el cierre de la primera semana completa del 2 al 8 de enero. |

## 2. Corregir el Intraday de enero

### 2.1 Horas de Sam’s Valle · prioridad inmediata

En el [Intraday 2.0](<INTRADAY/Walmart Intraday Telvista Enero 2027 2.0.xlsb>), la celda `G41` de `02. Por Semana` suma las horas de Sam’s Mexicali para la semana 6. Esta referencia agrega **258 horas** al resumen.

1. Conservar la versión recibida y trabajar en una copia identificada como revisión. Registrar valor y fórmula antes y después.
2. Usar el patrón de `G40` en `G41`. Verificar que sume los agentes de `Distribucion!CZ:CZ` con la semana de `CV:CV` y el criterio de `B41`. Dividir entre dos para convertir los intervalos de media hora en horas. La fórmula actual consulta `R` y `N`, correspondientes a Mexicali.
3. Recalcular, guardar y reabrir en Excel. Verificar el 30 de enero con 110.5 h y el 31 con 58.5 h. La semana 6 de Valle debe sumar **169 h** y la de Mexicali **427 h**.
4. Comprobar que `02. Por Semana!G42`, `03. Por Día!AP37` y `01. Resumen!I9` coincidan en **3,074.5 h**. Revisar también la jornada media de la semana 6, que debe ser 6.5 h para 26 turnos.

**Control previo a redistribuir turnos** · La suma diaria y la distribución por intervalo ya coinciden en 74,313.5 h. Tras corregir la referencia, el resumen debe pasar de 74,571.5 a **74,313.5 h**.

| Operación | Agentes autorizados | Horas proyectadas | Horas del detalle | Déficit frente a proyección |
|---|---:|---:|---:|---:|
| BAIT Mexicali | 153 | 29,767.5 | 28,844 | 923.5 |
| BAIT Valle | 67 | 11,758.5 | 11,570 | 188.5 |
| Sam’s Mexicali | 35 | 7,560 | 7,113 | 447 |
| Sam’s Valle | 18 | 3,159 | 3,074.5 | 84.5 |
| **BAIT y Sam’s** | **273** | **52,245** | **50,601.5** | **1,643.5** |
| Otros negocios | 139 | 24,394.5 | 23,712 | 682.5 |
| **Cuenta completa** | **412** | **76,639.5** | **74,313.5** | **2,326** |

Las 2,326 h representan una diferencia entre dos planes. WFM debe explicar cuánto corresponde a jornadas, descansos, ventanas de servicio y distribución de turnos. La medición de horas facturables exige las conexiones reales por intervalo.

### 2.2 Conciliar el forecast del cliente

Tomar el adjunto del [correo de Walmart](<FEEDBACK DEL CLIENTE/Forecast Telvista enero 2027 _ Solicitud de Propuesta Intraday.eml>) como referencia inicial. Registrar cualquier versión posterior validada. Comparar por fecha, media hora, negocio, canal y sede. La diferencia de la tabla equivale al forecast de Walmart menos el Intraday.

| Servicio | Walmart | Intraday 2.0 | Diferencia | Acción |
|---|---:|---:|---:|---|
| BAIT Voz Mexicali | 116,229 | 118,631 | −2,402 | Revisar los 18 intervalos del 1 de enero. Walmart suma 2,701 llamadas ese día y el Intraday 5,103. |
| BAIT WhatsApp Valle | 25,689 | 3,697 | +21,992 | Rastrear Prepago en LivePerson y en la planeación digital. El volumen cargado coincide con Pospago. Incorporar Prepago una sola vez o documentar su asignación a otra operación. |
| Sam’s Mexicali | 26,459 | 26,459 | 0 | Mantener el cruce de voz como prueba de control. |
| Sam’s Valle | 11,064 | 11,064 | 0 | El correo indica voz y el Intraday indica WhatsApp. Confirmar el canal y aplicar sus parámetros de atención antes de dimensionar. |
| TET y Nuestras Marcas | 9,620 | 9,394.90 | +225.10 | Revisar la agrupación de voz y WhatsApp, las fechas de las hojas auxiliares y el redondeo. |
| Bodega | 68,845 | 68,845.08 | −0.08 | Revisar la distribución entre sedes y los 66 intervalos con diferencias. |
| Walmart W2 | 41,656 | 41,656 | 0 | Revisar desplazamientos de horario del 6 de enero en Mexicali y del 26 en Valle. |
| **Total de contactos** | **299,562** | **279,746.98** | **+19,815.02** | **Explicar cada diferencia por intervalo.** |

Registrar por excepción el valor de origen, el valor propuesto, el motivo, el responsable y la evidencia de validación. La conciliación cierra cuando el forecast de referencia más los ajustes documentados reproduce el plan por intervalo. Revisar las fechas del detalle antes de sumar hojas auxiliares que contienen registros de meses anteriores.

## 3. Implementar el estadístico de tráfico

### Diseño propuesto en Excel y Power Query

Crear un libro de control independiente del Intraday. Usar Power Query para leer los CSV de la carpeta, combinar el catálogo por ID y cargar el forecast del mes desde una copia del adjunto de Walmart. Registrar la fecha de vigencia y el nombre de cada fuente. Publicar cuatro vistas para la revisión de WFM.

- **Tráfico histórico** muestra fecha, media hora, ID, negocio, canal, dirección y métricas. Cada registro conserva la referencia al archivo de origen.
- **Comparativo** reúne el real, el forecast del cliente y el pronóstico interno por negocio, canal, fecha y media hora. Agregar primero los skills a ese nivel para evitar repetir el forecast por cada ID. Abrir el detalle por sede solo con una asignación validada.
- **Cobertura y facturación** muestra el tope autorizado, la necesidad por tráfico, los programados y los conectados. Antes de operar, señalar dónde se prevén excedentes y déficit. Al cierre, mostrar horas acreditadas, excedentes sin pago y horas descubiertas con su fuente y corte.
- **Excepciones** identifica duplicados contradictorios, IDs desconocidos, intervalos faltantes y diferencias de clasificación. Mostrar el volumen afectado, la decisión y el responsable de resolverla.

Antes de publicar cada actualización, comprobar encabezados, fechas cubiertas y unicidad del catálogo. Si el cruce multiplica filas o falta una columna indispensable, conservar el último corte válido e indicar qué archivo requiere revisión. Diferenciar un intervalo sin reporte de uno con cero llamadas.

### Datos y reglas de clasificación

1. Importar los tres reportes `zSkill Summary` de [DATA DE ENTRADA](<DATA DE ENTRADA/>). Conservar archivo, fecha, intervalo original y Skill ID como texto limpio. Validar la zona horaria de la exportación con un intervalo conocido antes de convertir a hora del centro. Usar semanas WFM de sábado a viernes y fechas diarias para conciliar con la proyección financiera.
2. Cruzar por `Skill ID` con la hoja `General` del [catálogo](<LISTADO DE SKILLS/Listado de skills actualizado.xlsx>). Normalizar espacios y mayúsculas en `SITE` y `Agrupación`. Seleccionar Telvista y las agrupaciones BAIT o Sam’s. Conservar el histórico de skills inactivos y los nombres anteriores asignados a Telvista. Validar la sede con el mapa operativo.
3. Exigir una fila por fecha, intervalo y Skill ID en la misma zona de origen. Al recargar, omitir duplicados idénticos y revisar versiones con cifras distintas. Los 1,988 registros del [Excel rotulado noviembre](<LLAMADAS RECIBIDAS NOVIEMBRE/dATA LLAMADAS POR INTERVALO.xlsx>) ya están en el CSV del 1 al 15 de diciembre. Usarlo para cotejo.
4. Mantener en revisión el ID `35728725` y sus 73 llamadas hasta confirmar su asignación. Los cinco skills de salida de ambas agrupaciones figuran como `General`. Para atribuir llamadas salientes a Telvista se necesita una equivalencia validada o detalle por agente y proveedor.

### Prueba de reproducción del histórico

El corte abarca octubre, noviembre y del 1 al 17 de diciembre de 2026. De 167,541 filas de producción, el filtro devuelve **20,110 registros**. Hay 27 IDs seleccionados en el catálogo, 20 con tráfico en este periodo.

| Agrupación | IDs de catálogo / con tráfico | Recibidas en cola | Atendidas | Abandonadas brutas |
|---|---:|---:|---:|---:|
| BAIT | 20 / 14 | 338,820 | 238,404 | 100,415 |
| Sam’s | 7 / 6 | 116,841 | 91,914 | 24,926 |
| **Consolidado** | **27 / 20** | **455,661** | **330,318** | **125,341** |

Conservar las dos diferencias de una llamada entre recibidas y la suma de atendidas y abandonadas. Revisar el ID `35568362` del 27 de octubre a las 14:00 y el `11389254` del 8 de diciembre a las 09:00, en la hora original del CSV.

### Indicadores y pronóstico

| Indicador | Regla de implementación |
|---|---|
| Entrantes | Sumar `Queued`, `Inbound Handled` y `Abandons` de forma independiente. Mostrar abandonos brutos y ajustados por separado. |
| Salientes | `Outbound` son llamadas de salida y `Outbound Handled` son salientes atendidas. Ambos campos están vacíos en la selección de Telvista. Mostrar «sin dato atribuible» hasta validar la fuente. |
| Tiempo medio de atención (AHT) | Dividir la suma de `Handle Time` entre la suma de `Inbound Handled` para voz entrante. Confirmar las unidades y marcar como no calculable cuando falte el tiempo de llamadas atendidas o el denominador sea cero. |
| Nivel de servicio y abandono | La base de conocimiento documenta una meta de voz de 80% en 20 s y cálculos operativos a 30 s. Confirmar qué mide `In SLA` y el umbral de `Short Abandons`. Publicar cada indicador con su umbral y calcular las tasas desde los conteos agregados. |

**Pronóstico piloto.** Para voz de cada negocio y media hora, comparar el mismo día de la semana anterior con la mediana de las últimas cuatro semanas comparables. Evaluar ambos métodos sobre los mismos intervalos usando únicamente datos disponibles al inicio de cada semana de prueba desde noviembre. Marcar eventos, festivos y faltantes. Usar el forecast del cliente como referencia en intervalos sin historial suficiente, en canales digitales pendientes de fuente real y en la ventana especial del 1 de enero.

Medir el error absoluto ponderado como `Σ |pronóstico − real| / Σ real` y el sesgo como `Σ (pronóstico − real) / Σ real`. Con volumen real cero, reportar el error en contactos. Elegir por negocio el método con menor error en periodos comparables y, en empate, menor sesgo absoluto. Mantener visibles el pronóstico interno, el de Walmart y el real.

## 4. Probar la cobertura y liberar la versión operativa

**Plantilla y horarios.** Tomar como referencia [LOBs JAN y los acuerdos de enero](<PROYECCION AUTORIZADA DEL CLIENTE Y HORAS/Proyeccion Telvista Facturación Enero 2027.xlsx>). Respetar 263 agentes en Mexicali y 149 en Valle. En BAIT Mexicali hay 72 jornadas de 8 h y 81 de 6.5 h. Sam’s Mexicali tiene 35 jornadas de 8 h. En Valle se proyectan 6.5 h.

- **Voz.** Simular requeridos por media hora con Erlang C, volumen y AHT en segundos. Contrastar el escenario de 80/20 con la referencia operativa 80/30. Para WhatsApp y chat, validar la concurrencia efectiva y la meta de 80/120 con el equipo digital.
- **Turnos.** Estimar las conexiones efectivas después de ausentismo, comidas y pausas. Probar ajustes de entrada y salida entre las 13 y 17 h y las 19 y 21 h, donde el diagnóstico de diciembre registró excedentes y déficit. Entre alternativas viables para el servicio, elegir la que maximice horas facturables por intervalo. A igualdad de horas facturables, elegir la de menor excedente sin pago.
- **1 de enero.** Validar servicio de 10:00 a 19:00 y salidas de WhatsApp y chat hasta las 19:30. Revisar los tres agentes de BAIT Mexicali programados desde las 09:00 y documentar el motivo o mover la entrada.
- **Conexión y facturación.** Integrar W Track u Horas Intervalos, horarios por agente, incidencias VDI y autorizaciones de tiempo adicional. Aplicar el límite de jornada por agente y día. En cada intervalo acreditar hasta el requerido, con recuperación VDI limitada al déficit y a la jornada disponible. Registrar y validar aparte las excepciones autorizadas.

### Pruebas de aceptación

| Prueba | Resultado esperado |
|---|---|
| Recargar dos veces el mismo corte | 20,110 filas y 455,661 llamadas en cola. Cada excepción queda identificada. |
| Recalcular la copia antes de cambiar turnos | 169 h en Sam’s Valle W6 y 74,313.5 h en el resumen de la cuenta. Coincidencia diaria por sede y negocio. |
| Validar el plan definitivo | Cada diferencia de volumen, canal u horario tiene resolución o evidencia de aceptación. El total de horas se reconstruye desde los intervalos y se explica la variación frente a la proyección. |
| Comparar 48, 50 y 55 conectados contra 50 solicitados en tres medias horas completas | La conexión es 96%, 100% y 110%, respectivamente. Dentro de jornada y sin excepciones se facturan 24, 25 y 25 horas-agente. |
| Evaluar el límite del 90% con 26 franjas ya clasificadas | 23 de 26 equivalen a 88.46% y 24 de 26 a 92.31%. Solo el segundo caso alcanza la meta. |
| Autorizar 50 agentes por media hora y conectar 55 en la primera y 45 en la segunda | Se acreditan 47.5 de 50 h. Mostrar 2.5 h excedentes y 2.5 h descubiertas. Con 50 y 50, se acreditan 50 h. |
| Conectar a 49 agentes durante 30 minutos y a uno durante 15 minutos, con tope de 50 | Se acreditan 24.75 de 25 h y quedan 0.25 h descubiertas. |
| Probar una fuente de conexión ausente | El tablero muestra el periodo pendiente de conexión real. El cumplimiento facturable se habilita al recibir evidencia suficiente. |

**Salida a operación.** WFM entrega la copia recalculada, el comparativo por intervalo y la bitácora de cambios. Client Care registra la versión validada y su vigencia. Si falla un control crítico, se conserva la última versión aprobada para el servicio afectado y se documenta la discrepancia para revisión.

**Seguimiento.** Revisar cada dos horas los desvíos de tráfico y cobertura. Una vez validada la regla, alertar cuando se agote el margen de intervalos que pueden incumplirse. A las 08:00 del día siguiente, conciliar el día vencido por negocio, canal y sede. Reportar el avance hacia el 90% de intervalos y la cobertura de horas frente al 95%. El primer cierre semanal debe identificar qué cambios de turno redujeron el déficit y qué casos requieren ajuste del forecast.
