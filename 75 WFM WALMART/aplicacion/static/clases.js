'use strict';
let verOrigen=0;
function incorporaciones(){
 const t=data.origen;
 const n=Object.values(t.roles).reduce((s,v)=>s+v,0);
 const counts=m=>t.clases.filter(c=>c.tb.startsWith(m)).reduce((s,c)=>s+c.cantidad,0);
 const hc=t.lineas.reduce((a,r)=>a+r[2],0);
 const cards=stats([
  ['Active List',fmt(n),t.roles.Agente+' agentes · '+t.roles['Agente en Capacitacion']+' en capacitación','team'],
  ['Disponibilidad aprobada',fmt(t.aprobados),(n-t.aprobados)+' sin ventana confirmada','clock'],
  ['Inicios en enero',fmt(counts(data.mes)),counts('2027-02')+' adicionales en febrero','calendar',[],3],
  ['Perfiles de prueba',fmt(t.personas.Prueba||0),fmt(t.horas.Prueba||0,2)+' h para completar el plan','layers',[],0]
 ]);
 const labels=['Clases previstas','Horas por operación'];
 const clases=t.clases.slice().sort((a,b)=>a.tb.localeCompare(b.tb));
 const plantilla=[['Operación','Plazas','Active List (h)','Clases (h)','Prueba (h)','Total (h)'],...t.lineas.map(r=>[r[0],r[2],r[9],r[10],r[11],r[4]])];
 const inicio=[['Operación','Clase','Personas','Contratación','Training Bay','Horario TB · CT','Go Live','Disponibilidad desde Go Live · CT'],...clases.map(c=>[c.op,c.clase,c.cantidad,c.contrato,c.tb,c.ventana.map(reloj).join('–'),c.go,c.grupos.map(([n,a,b])=>n+' de '+reloj(a)+'–'+reloj(b)).join(' · ')])];
 files=verOrigen?plantilla:inicio;
 const body=files.slice(1).map(row=>row.map((v,i)=>{
  if(verOrigen)return i>1?fmt(v,2):esc(v);
  if([3,4,6].includes(i))return '<span class="'+(i===4&&v.startsWith(data.mes)?'flag':'')+'">'+date(v,true)+'</span>';
  return esc(v)
 }));
 const total=verOrigen?['Total',hc,...[2,3,4,5].map(j=>fmt(files.slice(1).reduce((s,r)=>s+r[j],0),2))]:[];
 pane.innerHTML=cards+'<div class="note"><b>'+hc+' plazas presupuestadas por semana.</b> Se programaron '+fmt(t.horas.Activo,2)+' h de Active List, '+fmt(t.horas.Clase,2)+' h de clases previstas y '+fmt(t.horas.Prueba||0,2)+' h de prueba. Se incluyen agentes y agentes en capacitación con estatus activo. El plan supone cinco apoyos de Facturación de Motos por semana en TET, dos en Voz y tres en WhatsApp. Las clases relevan plazas existentes.</div>'+
 '<div class="section split">'+tab(labels,verOrigen,'origen')+'<span class="muted">Hora del centro · Enero 2027</span></div>'+
 '<article class="panel tablebox"><div class="panelhead"><div><h2>'+labels[verOrigen]+'</h2><p class="sub">'+(verOrigen?'Horas brutas programadas. Las '+t.personas.Activo+' personas distintas del listado pueden relevarse en una misma plaza a lo largo del mes.':'La conexión se proyecta desde Training Bay, con descanso dominical en esa etapa. El horario operativo rige desde el día de Go Live.')+'</p></div></div>'+table(files[0],body,total)+'</article>'+
 '<p class="sub">Las cantidades provienen de Requeridos. Contratados está vacío. Las ventanas de Mexicali se convirtieron a hora del centro (+2 h) y los turnos se limitaron al horario de la operación.</p>'+
 '<p class="sub">'+t.fuentes.map(esc).join(' · ')+'</p>';
}
