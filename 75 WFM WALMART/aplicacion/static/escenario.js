'use strict';
let escenario, modo=0, jornada=390, porcentaje=100, seccion=0, paginaTurno=0, filtroTurno='';
function simulacion(){
 const base=rows.filter(r=>(!$('#op').value||r.op===$('#op').value)&&(!$('#canal').value||r.channel===$('#canal').value));
 const key=[modo,jornada,porcentaje,$('#op').value,$('#canal').value].join('|');
 const seleccion=(valores,v)=>valores.map(([n,s])=>'<option value="'+n+'" '+(n===v?'selected':'')+'>'+s+'</option>').join('');
 pane.innerHTML=`<div class="panel escenarios">
 <label>Escenario<select id="modo">${seleccion([[0,'Conservar y reforzar'],[1,'Diseñar desde cero']],modo)}</select></label>
 <label>Duración del turno<select id="turno">${seleccion([300,330,360,390,420,450,480].map(n=>[n,n/60+' horas']),jornada)}</select></label>
 <label>Factor de dotación<select id="factor">${seleccion([80,90,95,100,105,110,115,120,125,150].map(n=>[n,n+' %']),porcentaje)}</select></label>
 <button id="calcular" class="primary">${icon('rotate')} Simular mes</button></div><div id="resultados"></div>`;
 const panel=$('#resultados');
 function cambios(){
  modo=+$('#modo').value;jornada=+$('#turno').value;porcentaje=+$('#factor').value;
  seccion=0;paginaTurno=0;filtroTurno='';
  panel.innerHTML='<div class="note">Calculando horarios y verificando la cobertura del mes…</div>';
  $('#exportar').disabled=true;
  setTimeout(()=>{if(view===4)render()},30);
 }
 for(const selector of ['#modo','#turno','#factor'])$(selector).onchange=()=>{
  panel.innerHTML='<div class="note">Selecciona <b>Simular mes</b> para aplicar los cambios.</div>';
  $('#exportar').disabled=true;
 };
 $('#calcular').onclick=cambios;
 if(escenario?.key!==key){
  try{
   escenario={key,...simular(base,jornada,porcentaje/100,!!modo,ops)};
   paginaTurno=0;filtroTurno='';
  }catch(err){panel.innerHTML='<div class="note">'+esc(err.message)+'</div>';return}
 }
 const s=escenario,cuando=v=>v.valor?date(v.fecha,true)+' · '+v.hora+' CT':'Sin faltantes';
 const original=s.detalle.reduce((a,r)=>a+ops[r.op][1],0);
 const tarjetas=stats([
  ['Personas en el mes',fmt(s.total),modo?'Plantilla rediseñada':fmt(s.plantilla)+' base + '+fmt(s.personas)+' de refuerzo','team'],
  ['Pico simultáneo',fmt(s.punta.valor),cuando(s.punta),'pulse'],
  [modo?'Diferencia vs. plan':'Faltante máximo',modo?(s.total>original?'+':'')+fmt(s.total-original):fmt(s.faltan.valor),modo?'Frente a '+fmt(original)+' plazas':cuando(s.faltan),'layers'],
  ['Déficit restante',h(s.resto),fmt(s.intervalos.length)+' intervalos evaluados','target']
 ]);

 const selector='<select aria-label="Día de consulta" id="verDia"><option value="">Todo el mes</option>'+days.map(d=>'<option value="'+d+'" '+(filtroTurno===d?'selected':'')+'>'+date(d,true)+'</option>').join('')+'</select>';
 let cuerpo='',titulo='',pie='';
 if(!seccion){
  titulo='Personas por operación';
  files=[['Operación','Plantilla actual','Pico requerido',modo?'Horas requeridas':'Déficit inicial (h)',modo?'Cambio vs. plan':'Refuerzos','Total simulado'],
   ...s.detalle.map(r=>[r.op,ops[r.op][1],r.punta,round(r.def),modo?r.total-ops[r.op][1]:r.necesarias,r.total])];
  cuerpo=table(files[0],files.slice(1).map(([o,a,p,h,n,t])=>[esc(o),a,p,fmt(h,2),n>0?'+'+n:n,'<b class="good">'+t+'</b>']),['Total',original,s.punta.valor,fmt(s.horas,2),s.total-original,s.total]);
  pie='El pico total se calcula en una misma media hora. Cada operación conserva a su equipo.';
 }else if(seccion===3||seccion===4){
  const porHora=seccion===3;
  const lista=(porHora?s.intervalos:s.turnos).filter(r=>!filtroTurno||r.fecha===filtroTurno);
  titulo=porHora?'Personal requerido por media hora':modo?'Entradas y salidas por turno':'Turnos de refuerzo sugeridos';
  const head=porHora?['Franja CT','Requeridos prom.','Pico requerido','Día del pico','Netos actuales prom.','Faltan prom.','Máx. faltante','Día del faltante']:['Horario CT','Personas por día','Máx. personas','Día del máximo','Días con turno','Turnos totales'];
  const datos=porHora?franjas(lista):resumenTurnos(lista,filtroTurno?1:days.length);
  files=[head,...datos];
  const maximo=Math.max(0,...datos.map(r=>r[porHora?6:2]));
  cuerpo=datos.length?table(head,datos.map(r=>r.map((v,i)=>{
   if(i===0)return '<b>'+esc(v)+'</b>';
   if(i===(porHora?6:2))return '<b class="'+(porHora?'red':'good')+'">'+v+'</b><span class="medidor" style="width:'+Math.round(70*v/(maximo||1))+'px;background:'+(porHora?'#ea806a':'#12998b')+'"></span>';
   if(typeof v==='string'&&v!=='—')return date(v,true);
   return i===2?'<b>'+v+'</b>':v;
  }))):'<div class="note">No se necesitan turnos en esta selección.</div>';
  pie=porHora?'Faltantes frente al plan original, redondeados por operación. Los dos máximos pueden ocurrir en fechas distintas.':'Personas asignadas a cada horario. El promedio incluye días sin turno. Selecciona un día para obtener cantidades exactas.';
 }else{
  const turno=seccion===1;
  titulo=turno?(modo?'Horarios simulados':'Horarios de refuerzo'):'Validación por media hora';
  const lista=(turno?s.turnos:s.intervalos).filter(r=>!filtroTurno||r.fecha===filtroTurno);
  files=turno?[['Operación','Fecha','ID simulado','Entrada','Lunch','Regreso','Break','Fin break','Salida'],...lista.map(r=>[r.op,r.fecha,r.id,reloj(r.entrada),reloj(r.lunch),reloj(r.lunch==null?null:r.lunch+30),reloj(r.pausa),reloj(r.pausa+10),reloj(r.salida)])]:
   [['Operación','Fecha','Hora','Requeridos','Base neta','Aporte neto','Total neto','Déficit','Exceso'],...lista.map(r=>[r.op,r.fecha,r.hora,r.req,round(r.neto),round(r.aporte),round(r.neto+r.aporte),round(Math.max(0,-r.saldo)),round(Math.max(0,r.saldo))])];
  const paginas=Math.ceil(lista.length/50);
  cuerpo=lista.length?table(files[0],files.slice(1+50*paginaTurno,51+50*paginaTurno).map(row=>row.map(v=>typeof v==='number'?fmt(v,v%1?2:0):esc(v))))+
   `<div class="split pager"><button data-simpage="-1" ${!paginaTurno?'disabled':''}>Anterior</button>${fmt(lista.length)} filas · Página ${paginaTurno+1} de ${paginas}<button data-simpage="1" ${paginaTurno+1>=paginas?'disabled':''}>Siguiente</button></div>`:'<p class="note">No se necesitan turnos adicionales en esta selección.</p>';
  pie=turno?'Hora del centro. Cada ID corresponde a una persona simulada dentro de su operación.':'Cifras en agentes equivalentes, con las pausas descontadas.';
 }
 panel.innerHTML=tarjetas+`<div class="note"><b>${fmt(s.total)} personas para cubrir el ${porcentaje} % del requerimiento calculado para un NS del 90 %.</b>
 ${modo?'Se reconstruye toda la plantilla con disponibilidad flexible.':'Se conservan los turnos del Intraday, incluidas '+fmt(s.basePrueba,2)+' h programadas con perfiles de prueba.'}
 Se proponen ${fmt(s.turnos.length)} turnos ${modo?'':'adicionales '}de ${jornada/60} h. Quedan ${fmt(s.exceso,2)} h de exceso.
 <details><summary>Supuestos y límites de la simulación</summary>
 El 100 % de dotación cubre el requerimiento de Erlang C con meta de servicio del 90 %. El factor ajusta el número de agentes requeridos por franja y se redondea hacia arriba por operación. Se asume asistencia completa y disponibilidad dentro del horario de operación. La simulación permite jornadas de hasta 46 h por semana en todas las líneas. Valida la jornada contratada y la disponibilidad individual antes de aplicar los cambios. Cada persona simulada toma un turno al día como máximo y hasta ${s.limite} días de lunes a domingo, sin exceder 46 h. Solo se evalúan días del mes seleccionado. ${jornada>300?'Lunch de 30 min y break de 10 min separado una hora del lunch.':'Solo un break de 10 min.'} La propuesta busca cubrir cada media hora. El resultado puede admitir una plantilla menor con otras combinaciones. La simulación no cambia los horarios originales ni garantiza que se atienda cada contacto.</details></div>
 <div class="split section"><div class="tabs simtabs">${[[0,'Plantilla'],[3,'Por hora'],[4,'Turnos'],[1,'Horarios individuales'],[2,'Cobertura']].map(([i,v])=>'<button class="'+(i===seccion?'active':'')+'" data-simtab="'+i+'">'+v+'</button>').join('')}</div>${seccion?selector:''}</div>
 <article class="panel tablebox"><div class="panelhead"><div><h2>${titulo}</h2><p class="sub">${pie}</p></div><button class="link" data-simcsv="1" ${files.length<2?'disabled':''}>${icon('download')} CSV</button></div>${cuerpo}</article>`;
 if(seccion)$('#verDia').onchange=e=>{filtroTurno=e.target.value;paginaTurno=0;render()};
}
