'use strict';
// Cobertura por operación y media hora. Los tiempos internos son minutos CT.
const minutos=t=>Number(t.slice(0,2))*60+Number(t.slice(3,5));
const reloj=m=>m==null?'—':String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');
function lunes(d){
 const f=new Date(d+'T00:00Z');
 f.setUTCDate(f.getUTCDate()-(f.getUTCDay()+6)%7);
 return f.toISOString().slice(0,10);
}
function patrones(inicio,fin,duracion){
 const lista=[],margen=duracion<=420?30:60,comida=duracion<=420?90:120;
 function incluir(entrada,lunch,pausa){
  const salida=entrada+duracion;
  if(pausa<entrada+margen||pausa+10>salida-margen)return;
  const neto=[];
  for(let t=entrada;t<salida;t+=30){
   if(t!==lunch)neto.push([t,t<=pausa&&pausa<t+30?2/3:1]);
  }
  const aporte=Array(48).fill(0);
  for(const [m,v] of neto)aporte[m/30]=v;
  lista.push({entrada,salida,lunch,pausa,neto,aporte});
 }
 for(let e=inicio;e+duracion<=fin;e+=30){
  if(duracion<=300){
   for(let t=e+margen;t+10<=e+duracion-margen;t+=30)incluir(e,null,t);
  }else for(let l=e+comida;l+30<=e+duracion-comida;l+=30){
   incluir(e,l,l-70);
   incluir(e,l,l+90);
  }
 }
 return lista;
}
const epsilon=1e-7;
function cubrir(demanda,alternativas,invertir){
 const falta=new Map(demanda),turnos=[];
 const tramo=(alternativas[0].salida-alternativas[0].entrada)/30;
 const inicio=Math.min(...falta.keys())/30,fin=Math.max(...falta.keys())/30;
 const cotas=Array(48).fill(0);
 const tiempos=[...falta.keys()].sort((a,b)=>invertir?b-a:a-b);
 // Cada turno cubre por completo al menos una unidad pendiente en el extremo elegido.
 for(const t of tiempos){
  if(!(falta.get(t)>epsilon))continue;
  const opciones=alternativas.filter(p=>p.neto.some(([m,v])=>m===t&&v===1));
  if(!opciones.length)return null;
  while(falta.get(t)>epsilon){
   let mejor,ganancia=-Infinity;
   for(const p of opciones){
    let suma=0;
    for(const [m,v] of p.neto)suma+=Math.min(v,Math.max(0,falta.get(m)||0));
    // Las franjas separadas por una jornada entera requieren personas diferentes.
    // Priorizar el turno que más reduce ese mínimo pendiente.
    for(let i=inicio;i<=fin;i++){
     const n=Math.max(0,Math.ceil((falta.get(i*30)||0)-p.aporte[i]-epsilon));
     cotas[i]=Math.max(i>inicio?cotas[i-1]:0,n+(i-inicio>=tramo?cotas[i-tramo]:0));
    }
    suma-=cotas[fin]*30;
    if(suma>ganancia+epsilon){ganancia=suma;mejor=p}
   }
   for(const [m,v] of mejor.neto)falta.set(m,(falta.get(m)||0)-v);
   turnos.push(mejor);
  }
 }
 // Quitar redundancias solo cuando todas las medias horas sigan cubiertas.
 return turnos.filter(p=>{
  if(p.neto.some(([m,v])=>falta.get(m)+v>epsilon))return true;
  for(const [m,v] of p.neto)falta.set(m,falta.get(m)+v);
  return false;
 });
}
function simular(registros,duracion=390,factor=1,desdeCero=false,plantillas={}){
 const limite=Math.min(6,Math.floor(2760/duracion)),ops=new Map(),global=new Map(),cache=new Map();
 let plantilla=0,personas=0,horas=0,resto=0,basePrueba=0,exceso=0,horasReq=0;
 const turnos=[],detalle=[],intervalos=[];
 function pico(m,k){
  let max={valor:0,hora:'',fecha:''};
  for(const v of m.values())if(v[k]>max.valor)max={valor:v[k],fecha:v.fecha,hora:v.hora};
  return max;
 }
 for(const r of registros){
  if(!ops.has(r.op))ops.set(r.op,new Map());
  const dias=ops.get(r.op);
  if(!dias.has(r.day))dias.set(r.day,[]);
  dias.get(r.day).push(r);
 }
 for(const [op,dias] of ops){
  const semanas=new Map(),plan=[],actual=desdeCero?0:Number(plantillas[op]?.[1]||0);
  let necesarias=0,punta=0,faltantes=0,def=0,prueba=0;
  for(const fecha of [...dias.keys()].sort()){
   const rr=dias.get(fecha),ventana=rr.filter(r=>r.q>0||r.p>0).map(r=>minutos(r.time));
   const demanda=new Map(),local=[];
   for(const r of rr){
    const m=minutos(r.time),req=Math.ceil(r.q*factor-epsilon),neto=desdeCero?0:r.n;
    const falta=Math.max(0,req-neto),extra=Math.ceil(falta-epsilon);
    if(req>5000)throw Error('El requerimiento supera el límite de la simulación.');
    punta=Math.max(punta,req);faltantes=Math.max(faltantes,extra);def+=falta/2;
    if(!desdeCero)prueba+=r.test;
    demanda.set(m,falta);
    const k=fecha+r.time;
    if(!global.has(k))global.set(k,{fecha,hora:r.time,req:0,extra:0});
    const s=global.get(k);s.req+=req;s.extra+=extra;
    local.push({op,fecha,hora:r.time,req,neto,falta,m,actual:r.n});
   }
   let elegidos=[];
   if(local.some(v=>v.falta>epsilon)){
    const ini=Math.min(...ventana),fin=Math.max(...ventana)+30,k=ini+'-'+fin;
    if(!cache.has(k))cache.set(k,patrones(ini,fin,duracion));
    const candidatos=cache.get(k);
    if(!candidatos.length)throw Error('Elige una jornada más corta para '+op+' del '+fecha+'.');
    const a=cubrir(demanda,candidatos,false),b=cubrir(demanda,candidatos,true);
    if(!a||!b)throw Error('No cabe el turno en la ventana de '+op+' del '+fecha+'. Elige una jornada más corta.');
    elegidos=a.length<=b.length?a:b;
   }
   const refuerzo=new Map();
   for(const p of elegidos)for(const [m,v] of p.neto)refuerzo.set(m,(refuerzo.get(m)||0)+v);
   for(const v of local){
    v.aporte=refuerzo.get(v.m)||0;
    v.saldo=v.neto+v.aporte-v.req;
    resto+=Math.max(0,-v.saldo)/2;exceso+=Math.max(0,v.saldo)/2;horasReq+=v.req/2;
    intervalos.push(v);
   }
   const semana=lunes(fecha);
   semanas.set(semana,(semanas.get(semana)||0)+elegidos.length);
   necesarias=Math.max(necesarias,elegidos.length,Math.ceil(semanas.get(semana)/limite));
   plan.push({fecha,semana,elegidos});
  }
  // Reparto circular. Nunca se asignan dos turnos al mismo ID en un día.
  let contador=0;
  for(const {fecha,elegidos} of plan){
   for(const p of elegidos.sort((a,b)=>a.entrada-b.entrada)){
    const id='R'+String((contador++%necesarias)+1).padStart(3,'0');
    turnos.push({op,fecha,id,...p});
   }
  }
  detalle.push({op,actual,punta,faltantes,def,necesarias,total:actual+necesarias,prueba});
  personas+=necesarias;plantilla+=actual;horas+=def;basePrueba+=prueba;
 }
 return {detalle,turnos,intervalos,personas,plantilla,total:plantilla+personas,horas,basePrueba,
  punta:pico(global,'req'),faltan:pico(global,'extra'),horasReq,resto,exceso,limite,duracion,desdeCero};
}

// Resúmenes de horarios. Los máximos se calculan después de sumar en la misma fecha.
function franjas(intervalos){
 const fechas=new Set(),porHora=new Map();
 for(const r of intervalos){
  fechas.add(r.fecha);
  if(!porHora.has(r.hora))porHora.set(r.hora,new Map());
  const dia=porHora.get(r.hora);
  if(!dia.has(r.fecha))dia.set(r.fecha,{fecha:r.fecha,req:0,extra:0,neto:0});
  const v=dia.get(r.fecha);
  v.req+=r.req;v.extra+=Math.max(0,Math.ceil(r.req-r.actual-epsilon));v.neto+=r.actual;
 }
 const resultado=[];
 for(const [hora,dias] of [...porHora].sort(([a],[b])=>a.localeCompare(b))){
  const arr=[...dias.values()];
  const max=k=>arr.reduce((a,b)=>b[k]>a[k]?b:a);
  const media=k=>Math.round(10*arr.reduce((s,v)=>s+v[k],0)/fechas.size)/10;
  const pico=max('req'),faltan=max('extra');
  if(!pico.req&&!media('neto'))continue;
  resultado.push([hora+'–'+reloj(minutos(hora)+30),media('req'),pico.req,pico.fecha,media('neto'),media('extra'),faltan.extra,faltan.extra?faltan.fecha:'—']);
 }
 return resultado;
}
function resumenTurnos(turnos,dias){
 const mapa=new Map();
 for(const r of turnos){
  const h=reloj(r.entrada)+'–'+reloj(r.salida);
  if(!mapa.has(h))mapa.set(h,new Map());
  const m=mapa.get(h);m.set(r.fecha,(m.get(r.fecha)||0)+1);
 }
 return [...mapa].sort(([a],[b])=>a.localeCompare(b)).map(([h,fechas])=>{
  const pico=[...fechas].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0]))[0];
  const total=[...fechas.values()].reduce((a,b)=>a+b,0);
  return [h,Math.round(10*total/dias)/10,pico[1],pico[0],fechas.size,total];
 });
}
