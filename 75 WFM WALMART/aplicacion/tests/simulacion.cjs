const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const ctx=vm.runInThisContext(fs.readFileSync('static/simulador.js','utf8')+';({lunesDe:lunes,hora:reloj,simular,franjas,resumenTurnos})');
const d=JSON.parse(fs.readFileSync('datos/enero_2027.json'));
const rows=d.filas.map(([op,day,time,c,p,n,q,met,ab,test])=>({op,day,time,p,n,q,test}));
const write=(name,lines)=>{
 if(!process.argv.includes('--exportar'))return;
 fs.mkdirSync('simulaciones',{recursive:true});
 fs.writeFileSync('simulaciones/'+name+'.csv','\uFEFF'+lines.map(a=>a.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n'));
};
let comparativo=[['Jornada (horas)','Escenario','Plantilla base','Personas simuladas','Total','Turnos simulados','Horas de déficit final','Horas de exceso final']];
for(const minutos of [390,450,300,330,360,420,480])for(const nuevo of [false,true]){
 const s=ctx.simular(rows,minutos,1,nuevo,d.operaciones);
 assert.equal(s.punta.valor,252);
 assert.equal(s.faltan.valor,nuevo?252:63);
 assert.equal(s.plantilla,nuevo?0:412);
 assert.ok(s.resto<1e-7);
 assert.equal(s.intervalos.length,9548);
 const dias=new Set(),personas=new Set(),semanas=new Map(),conectados=new Map();
 for(const {op,id,fecha,entrada:e,salida:f,lunch:l,pausa:b} of s.turnos){
  const persona=op+id,sem=persona+ctx.lunesDe(fecha);
  assert(!dias.has(persona+fecha));
  personas.add(persona);dias.add(persona+fecha);
  semanas.set(sem,1+(semanas.get(sem)||0));
  assert(semanas.get(sem)<=6&&semanas.get(sem)*minutos<=46*60);
  assert.equal(f-e,minutos);
  assert(e>=(fecha==='2027-01-01'?600:op.startsWith('BAIT')?540:480));
  assert(f<=(fecha==='2027-01-01'?1170:1260));
  assert(Math.min(b-e,f-b-10)>=(minutos<=420?30:60));
  if(minutos<=300)assert.equal(l,null);
  else{
   assert(Math.min(l-e,f-l-30)>=(minutos<=420?90:120));
   assert(b+70===l||b===l+90);
  }
  for(let t=e;t<f;t+=10){
   if(t===b||l!=null&&t>=l&&t<l+30)continue;
   const clave=op+fecha+ctx.hora(Math.floor(t/30)*30);
   conectados.set(clave,(conectados.get(clave)||0)+1);
  }
 }
 assert.equal(personas.size,s.personas);
 for(const r of rows){
  const simulados=(conectados.get(r.op+r.day+r.time)||0)/3;
  assert((nuevo?0:r.n)+simulados+1e-6>=r.q);
 }
 const tipo=nuevo?'Desde cero':'Refuerzos',etiqueta=(nuevo?'Plantilla':'Refuerzos')+'_'+minutos+'min';
 console.log(tipo,minutos,'min',s.total,'personas',s.turnos.length,'turnos verificados');
 comparativo.push([minutos/60,tipo,s.plantilla,s.personas,s.total,s.turnos.length,0,s.exceso.toFixed(2)]);
 if([390,450].includes(minutos)){
  const h=ctx.hora;
  write('Campañas_'+etiqueta,[['Operación','Plantilla original','Plantilla simulada NS 90%','Diferencia','Pico de agentes requeridos'],...s.detalle.map(r=>[r.op,d.operaciones[r.op][1],r.total,r.total-d.operaciones[r.op][1],r.punta])]);
  write('Turnos_'+etiqueta,[['Horario CT','Personas promedio al día','Máx. personas','Fecha de máximo','Días con turno','Turnos del mes'],...ctx.resumenTurnos(s.turnos,31)]);
  if(minutos===390&&!nuevo){
   const f=ctx.franjas(s.intervalos);
   assert.equal(f.find(r=>r[0].startsWith('17:00'))[6],41);
   write('Demanda_por_horario',[['Franja CT','Prom. requerido','Pico requerido','Día del pico','Netos actuales prom.','Prom. faltante','Máx. faltante','Día del faltante'],...f]);
   write('Demanda_por_dia',[['Fecha','Franja CT','Personas requeridas','Netos actuales','Faltan por operación'],...Array.from(new Set(s.intervalos.map(r=>r.fecha))).sort().flatMap(d=>ctx.franjas(s.intervalos.filter(r=>r.fecha===d)).map(r=>[d,r[0],r[2],r[4],r[6]]))]);
  }
  write(etiqueta,[['Operación','Fecha','ID simulado por operación','Entrada CT','Lunch','Regreso','Break','Fin break','Salida CT'],...s.turnos.map(r=>[r.op,r.fecha,r.id,h(r.entrada),h(r.lunch),h(r.lunch+30),h(r.pausa),h(r.pausa+10),h(r.salida)])]);
 }
}
write('Comparativo_enero_2027',comparativo);
