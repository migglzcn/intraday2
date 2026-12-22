'use strict';
const $=s=>document.querySelector(s);
const data=JSON.parse($('#data').textContent);
const token=$('meta[name=wfm]').content;
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const icons={
 home:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 heat:'M3 3h18v18H3z M3 9h18M3 15h18M9 3v18M15 3v18',
 team:'M15 21v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2M12.5 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M16 3a4 4 0 0 1 0 8M17 14a5 5 0 0 1 5 5v2',
 pulse:'M2 12h5l3-9 4 18 3-9h5', upload:'M12 16V3M6 9l6-6 6 6M3 15v5h18v-5',
 download:'M12 3v12M6 9l6 6 6-6M3 16v5h18v-5',calendar:'M4 5h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1M7 3v5M17 3v5M3 11h18',
 layers:'M12 2l10 5-10 5L2 7zM2 12l10 5 10-5M2 17l10 5 10-5',
 chat:'M21 11a9 9 0 0 1-13 8L3 21l1-5a9 9 0 1 1 17-5M8 10h8m-8 4h5',
 rotate:'M3 4v6h6M3 10a9 9 0 1 1 1 7',clock:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 6v6l4 2',
 arrow:'M4 12h16M14 6l6 6-6 6',close:'M5 5l14 14M19 5L5 19',
 down:'M3 6l7 7 4-4 7 8M15 17h6v-6',up:'M3 18l7-7 4 4 7-8M15 7h6v6',
 phone:'M4 3h4l2 5-3 2q2 5 7 7l2-3 5 2v4q0 2-4 1A18 18 0 0 1 3 7q0-4 1-4z',
 target:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 12h.1',
 time:'M3 6h18M3 12h18M3 18h18M8 3v18'
};
const icon=(k,s=17)=>'<i><svg width="'+s+'" height="'+s+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.75" aria-hidden="true"><path d="'+icons[k]+'"/></svg></i>';
document.querySelectorAll('[data-icon]').forEach(i=>i.outerHTML=icon(i.dataset.icon));
const fmt=(n,d=0)=>n==null?'—':n.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=(a,b)=>a!=null&&b?fmt(100*a/b,2)+'%':'—';
const duration=m=>Math.floor(m/60)+' h '+String(m%60).padStart(2,'0')+' min';
const unique=a=>[...new Set(a)];
const month=m=>new Date(m+'-01T12:00').toLocaleDateString('es-MX',{month:'long',year:'numeric'}).replace(' de ',' ').replace(/^./,s=>s.toUpperCase());
const date=(d,full=false)=>new Date(d+'T12:00').toLocaleDateString('es-MX',{weekday:'short',day:'2-digit',...(full?{month:'short'}:{})}).replace('.','');
const options=(s,values)=>$(s).innerHTML=values.map(([v,t])=>'<option value="'+esc(v)+'">'+esc(t)+'</option>').join('');
const ops=data.operaciones;
const rows=data.filas.map(([op,day,time,c,p,n,q,met,ab,test,asked,online,lunch,br,full])=>({op,day,time,c,p,n,q,met,ab,test,asked,online,lunch,br,full,channel:ops[op][0]}));
const hasDetail=rows.every(r=>r.lunch!=null&&r.br!=null&&r.full!=null);
const chats=rows.filter(r=>r.channel==='WhatsApp');
const refWA=chats.length>0&&chats.every(r=>r.met===r.c&&r.ab===0);
const days=unique(rows.map(r=>r.day)).sort(),slots=unique(rows.map(r=>r.time)).sort();
const versions=data.versiones||[[data.id,data.mes,data.archivo]];
options('#corte',versions.map(([id,m],i)=>[id,month(m)+(versions.filter(v=>v[1]===m).length>1?' · '+id.slice(4,10):'')]));
$('#corte').value=data.id;
$('#corte').onchange=e=>location.href='/?corte='+e.target.value;
options('#op',[['','Todas las operaciones'],...Object.keys(ops).sort().map(k=>[k,k])]);
options('#canal',[['','Todos los canales'],...unique(rows.map(r=>r.channel)).map(k=>[k,k])]);
options('#dia',[['','Todo el mes'],...days.map(d=>[d,date(d,true)])]);
const views=[
 ['Resumen','home','Resumen operativo',(data.origen?'Agentes activos y en capacitación · ':'')+'Meta de servicio del 90 % en 20 s para voz y en 120 s para WhatsApp.'],
 ['Mapa de personal','heat','Mapa de personal','Déficit y exceso por operación en intervalos de 30 minutos.'],
 ['Disponibilidad','team','Cambios de disponibilidad','Propuestas mensuales por horario de origen y destino, en hora del centro.'],
 ['RealTIME','pulse','Control RealTIME','Conexiones observadas frente al personal solicitado por Walmart.'],
 ['Simulador','rotate','Simulador de personal','Meta de servicio del 90 % · Voz en 20 s y WhatsApp en 120 s.']];
if(data.origen)views.push(['Clases','calendar','Plantilla y clases','Corte del 21 de diciembre de 2026 · Agentes activos y en capacitación · Clases futuras por separado.']);
const pane=$('#vista');
let view=0, daily=false, realMap=false, mapMode=0, rankPlus=false, page=0, sortKey=2, ascending=false, files=[], resize;
let filtered=rows;
const tone=[['#057e75','#e3f5ef'],['#516bb6','#edf0fc'],['#cb5140','#fff0ea'],['#276eb8','#e8f2ff']];
const active=r=>r.asked!=null&&r.online!=null;
const round=n=>Math.round(n*1e8)/1e8;
function aggregate(a,real=false){
 let t={c:0,h:0,n:0,q:0,def:0,exc:0,met:0,ab:0,test:0,observed:0,eval:0,ok:0,pay:0,voice:0,lunch:0,br:0,full:0};
 for(const r of a){
  if(real&&!active(r))continue;
  const n=real?r.online:r.n,q=real?r.asked:r.q;
  t.c+=r.c;t.h+=r.p/2;t.n+=n/2;t.q+=q/2;t.test+=r.test;
  if(hasDetail){t.lunch+=r.lunch/60;t.br+=r.br/60;t.full+=r.full/2}
  t.met+=r.met||0;t.ab+=r.ab||0;
  if(r.channel==='Voz')t.voice+=r.c;
  t.def+=Math.max(0,round(q-n))/2;t.exc+=Math.max(0,round(n-q))/2;
  t.pay+=Math.min(q,n)/2;t.observed++;
  if(q>0){t.eval++;if(n>=q)t.ok++}
 }
 return t;
}
function group(a,key){
 const result=new Map();
 for(const r of a){const k=r[key];if(!result.has(k))result.set(k,[]);result.get(k).push(r)}
 return [...result].sort(([x],[y])=>x.localeCompare(y));
}
function spark(arr,color,id){
 if(arr.length<2)return '';
 const hi=Math.max(...arr),lo=Math.min(...arr),path=arr.map((y,i)=>(i?'L':'M')+(i*100/(arr.length-1)).toFixed(2)+' '+(34-29*(y-lo)/(hi-lo||1)).toFixed(2)).join(' ');
 return '<svg aria-hidden="true" class="spark" viewBox="0 0 100 42" preserveAspectRatio="none"><defs><linearGradient id="g'+id+'" x2="0" y2="1"><stop stop-color="'+color+'" stop-opacity=".22"/><stop offset="100%" stop-color="'+color+'" stop-opacity="0"/></linearGradient></defs><path d="'+path+' L100 42H0Z" fill="url(#g'+id+')"/><path d="'+path+'" stroke="'+color+'" fill="none" stroke-linejoin="round" stroke-width="1.8"/></svg>';
}
function stats(list){
 return '<div class="stats">'+list.map(([label,val,sub,ic,series=[],ci],i)=>{
  const [c,b]=tone[ci??i];
  return '<article class="metric" style="--color:'+c+';--tint:'+b+'"><div class="metrichead"><span class="round">'+icon(ic,18)+'</span>'+label+'</div><div class="big">'+val+'</div><small>'+sub+'</small>'+spark(series,c,i)+'</article>';
 }).join('')+'</div>';
}
const h=n=>fmt(n,2)+' <span>h</span>';
const tab=(labels,i,key)=>'<div class="tabs">'+labels.map((t,j)=>'<button class="'+(j===i?'active':'')+'" aria-pressed="'+(j===i)+'" data-'+key+'="'+j+'">'+t+'</button>').join('')+'</div>';
function table(head,body,total=[],sortable=false){
 const row=t=>'<tr>'+t.map(v=>'<td>'+v+'</td>').join('')+'</tr>';
 return '<div class="scroll"><table><thead><tr>'+head.map((v,i)=>'<th>'+(sortable?'<button data-sort="'+i+'">'+v+(sortKey===i?(ascending?' ↑':' ↓'):'')+'</button>':v)+'</th>').join('')+'</tr></thead><tbody>'+body.map(row).join('')+'</tbody>'+(total.length?'<tfoot>'+row(total)+'</tfoot>':'')+'</table></div>';
}
function chart(){
 const el=$('#plot');if(!el)return;
 const points=group(filtered,daily?'day':'time').map(([key,a])=>{
  const t=aggregate(a),d=daily?1:unique(a.map(r=>r.day)).length;
  return [key,t.n*(daily?1:2)/d,t.q*(daily?1:2)/d];
 });
 const width=Math.max(255,el.clientWidth),height=el.clientHeight,left=43,right=14,top=13,bottom=height-27;
 const max=Math.max(1,...points.flatMap(p=>p.slice(1)));
 const pow=Math.pow(10,Math.floor(Math.log10(max/4))),step=Math.ceil(max/4/pow*2)*pow/2;
 const X=i=>left+(width-left-right)*(points.length===1?.5:i/(points.length-1));
 const Y=v=>bottom-(bottom-top)*v/(4*step);
 const path=k=>points.map((v,i)=>(i?'L':'M')+X(i)+' '+Y(v[k])).join(' ');
 let html='<defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#17aa9b" stop-opacity=".26"/><stop offset="1" stop-color="#17aa9b" stop-opacity=".015"/></linearGradient></defs>';
 for(let i=0;i<=4;i++){
  const v=i*step,y=Y(v);
  html+='<path stroke="#dde7ed" stroke-dasharray="4 4" d="M'+left+' '+y+'H'+(width-right)+'"/><text x="'+(left-9)+'" y="'+(y+4)+'" text-anchor="end">'+fmt(v,v%1?1:0)+'</text>'
 }
 const every=Math.max(1,Math.ceil(points.length/Math.max(2,Math.floor((width-left)/49))));
 points.forEach(([k],i)=>{if(i%every===0)html+='<text x="'+X(i)+'" y="'+(height-5)+'" text-anchor="middle">'+(daily?k.slice(-2):k)+'</text>'});
 html+='<path d="'+path(1)+' L'+X(points.length-1)+' '+bottom+'H'+X(0)+'Z" fill="url(#fill)"/>';
 for(const k of [2,1]){
  const color=k===1?'#00887e':'#3b5782';
  html+='<path d="'+path(k)+'" stroke="'+color+'" stroke-width="2.5" stroke-linejoin="round" fill="none" '+(k===2?'stroke-dasharray="6 5"':'')+'/>';
  if(points.length===1)html+='<circle cx="'+X(0)+'" cy="'+Y(points[0][k])+'" fill="'+color+'" r="4"/>';
 }
 el.innerHTML='<svg viewBox="0 0 '+width+' '+height+'" fill="#6a8091" font-size="11">'+html+'<g id="focusline"></g></svg><div class="tip" hidden></div>';
 const tip=el.querySelector('.tip');
 function show(i){
  const [key,a,b]=points[i],xx=X(i);
  $('#focusline').innerHTML='<path d="M'+xx+' '+top+'V'+bottom+'" stroke="#96afbd"/>'+[a,b].map((v,k)=>'<circle cx="'+xx+'" cy="'+Y(v)+'" r="4.5" stroke="white" stroke-width="2" fill="'+(k?'#3b5782':'#00887e')+'"/>').join('');
  tip.innerHTML='<b>'+(daily?date(key,true):key+' CT')+'</b><br>Disponibles: '+fmt(a,1)+'<br>Necesarios: '+fmt(b,1);
  tip.hidden=false;tip.style.left=Math.max(0,xx>width-180?xx-173:xx+10)+'px';
 }
 let idx=0;
 el.onpointermove=e=>{idx=Math.min(points.length-1,Math.max(0,Math.round((e.clientX-el.getBoundingClientRect().left-left)/(width-left-right)*(points.length-1))));show(idx)};
 el.onpointerleave=el.onblur=()=>{tip.hidden=true;$('#focusline').innerHTML=''};
 el.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();idx=Math.min(points.length-1,Math.max(0,idx+(e.key==='ArrowLeft'?-1:1)));show(idx)}};
}
function summary(){
 const t=aggregate(filtered),serie=group(filtered,$('#dia').value?'time':'day').map(([,a])=>aggregate(a));
 const per=group(filtered,'op').map(([name,a])=>[name,ops[name][0],aggregate(a)]);
 const simultaneos=group(filtered.map(r=>({...r,k:r.day+r.time})),'k').map(([,arr])=>arr.reduce((v,r)=>[v[0]+Math.ceil(r.q),v[1]+Math.max(0,Math.ceil(r.q-r.n-1e-7))],[0,0]));
 const aviso='<div class="resumenhc split"><span>'+icon('team')+'<b>'+fmt(Math.max(...simultaneos.map(r=>r[0])))+' personas en el pico</b> · Faltante máximo de '+fmt(Math.max(...simultaneos.map(r=>r[1])))+' en una franja</span><button class="link" data-view="4">Simular plantilla y horarios '+icon('arrow',15)+'</button></div>';
 const key=rankPlus?'exc':'def';
 const top=[...per].sort((a,b)=>b[2][key]-a[2][key]).slice(0,5);
 const cards=stats([
  ['Contactos previstos',fmt(t.c),per.length+(per.length===1?' operación':' operaciones')+' · '+fmt(per.reduce((s,p)=>s+ops[p[0]][1],0))+' plazas','phone',serie.map(x=>x.c)],
  ['Horas netas',h(t.n),fmt(t.h,2)+' h programadas','clock',serie.map(x=>x.n)],
  ['Déficit de personal',h(t.def),pct(t.def,t.q)+' de la necesidad','down',serie.map(x=>x.def)],
  ['Exceso de personal',h(t.exc),pct(t.exc,t.n)+' de las horas netas','up',serie.map(x=>x.exc)]]);
 const head=['Operación','Canal','Contactos','H. programadas','H. netas','NS estimado','Aband. ≥30 s','Déficit (h)','Exceso (h)',...(hasDetail?['Lunch (h)','Break (h)']:[])];
 const record=([name,ch,v])=>{
  const wa=refWA&&(ch==='WhatsApp'||(!ch&&per.every(p=>p[1]==='WhatsApp')));
  return [name,ch,v.c,v.h,v.n,wa?1:v.c?v.met/v.c:null,wa?0:v.voice?v.ab/v.voice:null,v.def,v.exc,...(hasDetail?[v.lunch,v.br]:[])];
 };
 const vals=per.map(record).sort((a,b)=>{let x=a[sortKey],y=b[sortKey];return x==null?1:y==null?-1:(ascending?1:-1)*(typeof x==='string'?x.localeCompare(y):x-y)});
 const total=record(['Total','',t]);
 if(per.some(p=>p[1]==='WhatsApp')&&per.some(p=>p[1]==='Voz'))total[5]=null;
 const display=([name,ch,c,h,n,s,a,d,e,...pausas])=>[ch?'<button class="link" data-line="'+esc(name)+'">'+esc(name)+'</button>':name,ch?'<span class="flag '+(ch==='Voz'?'':'wa')+'">'+esc(ch)+'</span>':'',fmt(c),fmt(h,2),fmt(n,2),s==null?'—':'<b class="'+(s>=.9?'good':'red')+'">'+pct(s,1)+'</b>',pct(a,1),'<span class="red">'+fmt(d,2)+'</span>','<span class="blue">'+fmt(e,2)+'</span>',...pausas.map(v=>fmt(v,2))];
 files=[head,...vals.map(a=>a.map((x,i)=>i===5||i===6?pct(x,1):typeof x==='number'?round(x):x))];
 pane.innerHTML=cards+aviso+'<div class="charts"><article class="panel"><div class="panelhead"><div><h2>Capacidad y demanda</h2><p class="sub">'+(daily?'Horas por día':'Agentes equivalentes · promedio por media hora')+'</p></div>'+tab(['Por hora','Por día'],+daily,'period')+'</div><div class="legend"><span><i class="linekey"></i>Personal neto</span><span><i class="linekey alt"></i>Requerimiento</span></div><div class="plot" id="plot" tabindex="0" aria-label="Curva de cobertura. Usa las flechas para explorar."></div></article>'+
 '<article class="panel ranking"><div class="panelhead"><h2>Por operación</h2>'+tab(['Déficit','Exceso'],+rankPlus,'rank')+'</div><p class="sub">Mayores diferencias en horas</p><div class="ranks">'+top.map(([name,,v])=>'<button class="rank" data-line="'+esc(name)+'"><span class="ranktext"><span>'+esc(name)+'</span><b>'+fmt(v[key],2)+' h</b></span><span class="track" style="display:block"><i style="background:'+(rankPlus?'#528ac9':'#ea806a')+';width:'+100*v[key]/(top[0][2][key]||1)+'%"></i></span></button>').join('')+'</div><button class="link" data-view="1">Ver mapa de personal '+icon('arrow',15)+'</button></article></div>'+
 '<article class="panel tablebox"><div class="panelhead"><div><h2>Detalle por operación</h2><p class="sub">Selecciona una operación para ver sus intervalos. '+(refWA&&per.some(p=>p[1]==='WhatsApp')?'WhatsApp muestra 100 % de servicio y 0 % de abandono como referencia, sin medición real.':'La meta de servicio es 90 %.')+'</p></div><span class="flag">'+per.length+(per.length===1?' operación':' operaciones')+'</span></div>'+table(head,vals.map(display),display(total),true)+'</article><p class="sub">La capacidad neta descuenta lunch y break. Incluye '+fmt(t.test,2)+' h brutas con perfiles de prueba. El abandono agregado se calcula sobre voz cuando se combinan canales.</p>';
 chart();
}

const ramps=[['#ffe6df','#ffb7a6','#f18470','#c54436','#8b2331'],['#e0efff','#a6d4f6','#62ace5','#2975b8','#164877']];
function coverage(){
 const labels=['Planeación','RealTIME',...(hasDetail?['Pausas','Horario completo']:[])];
 const hints=['Personal neto frente al requerimiento para un NS del 90 %','Conectados frente a solicitados','Minutos y agentes equivalentes por media hora','Programados menos horario completo, antes de pausas'];
 pane.innerHTML='<div class="split section mapmodes">'+tab(labels,mapMode,'map')+'<span class="muted">'+hints[mapMode]+'</span></div>';
 if(mapMode===2)return pausas();
 if(mapMode===3)return horarios();
 const eligible=filtered.filter(r=>realMap?active(r):r.n||r.q);
 const byTime=group(eligible,'time').map(([k,a])=>[k,aggregate(a,realMap)]);
 const peak=key=>{const first=[...byTime].sort((a,b)=>b[1][key]-a[1][key])[0];return first?.[1][key]?first[0]:'—'};
 const t=aggregate(eligible,realMap);
 const plotDays=group(filtered,'day');
 const indexed=new Map(group(eligible.map(r=>({...r,slot:r.day+r.time})),'slot').map(([k,a])=>[k,aggregate(a,realMap)]));
 const timeHead=['Fecha','Balance','Horas',...slots];
 files=[timeHead];
 let body='';
 for(const [day,a] of plotDays){
  const v=aggregate(realMap?a.filter(active):a,realMap);
  for(const [i,key] of ['def','exc'].entries()){
   const type=i?'Exceso':'Déficit',vals=slots.map(time=>{
    const slot=indexed.get(day+time);return slot?2*slot[key]:null
   });
   files.push([day,type,v.observed?round(v[key]):null,...vals.map(x=>x==null?'':round(x))]);
   body+='<tr><td>'+date(day)+'</td><td style="background:'+ramps[i][3]+';color:white">'+type+'</td><td style="font-weight:650;background:'+ramps[i][0]+'">'+(v.observed?fmt(v[key],2):'—')+'</td>'+vals.map((n,j)=>{
    const step=n>=50?4:n>=20?3:n>=10?2:n>=3?1:0;
    return n==null?'<td style="background:#f4f7fa"></td>':'<td tabindex="0" role="button" data-slot="'+day+' '+slots[j]+'" title="'+day+' · '+slots[j]+' · '+type+' '+fmt(n,2)+'" style="background:'+(n?ramps[i][step]:'#f3f7fa')+';color:'+(step>=3?'white':'#203e56')+'">'+(n?fmt(n,1):'–')+'</td>'
   }).join('')+'</tr>'
  }
 }

 if(!eligible.length){pane.innerHTML+=empty(realMap);return}
 pane.innerHTML+=stats([['Déficit',h(t.def),t.def?'Mayor déficit a las '+peak('def'):'Sin déficit','down',[],2],['Exceso',h(t.exc),t.exc?'Mayor exceso a las '+peak('exc'):'Sin exceso','up',[],3],['Horas requeridas',h(t.q),realMap?'Autorizadas':'Necesidad por tráfico','target',[],1],[realMap?'Conectadas':'Horas netas',h(t.n),fmt(t.observed)+' registros incluidos','clock',[],0]])+
 '<div class="panel tablebox map"><div class="panelhead"><div><h2>Agentes por media hora</h2><p class="sub">Selecciona una celda para ver las operaciones. Las diferencias no se compensan entre líneas.</p></div></div><div class="tags">'+ramps.map((a,i)=>'<span>'+(i?'Exceso':'Déficit')+'<b class="ramp">'+a.map(c=>'<i style="background:'+c+'"></i>').join('')+'</b></span>').join('')+'<span>Escala de agentes: &gt;0 · 3 · 10 · 20 · 50 o más</span><span>– Cero · En blanco: '+(realMap?'sin captura':'sin actividad')+'</span></div>'+
 '<div class="scroll heat"><table><thead><tr>'+timeHead.map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+body+'</tbody></table></div></div>';
}
function cortesPorHora(){
 return group(filtered.map(r=>({...r,k:r.day+' '+r.time})),'k').map(([k,a])=>{
  const t=aggregate(a);
  return {day:a[0].day,time:a[0].time,k,...t,diff:round(2*(t.h-t.full))};
 });
}
function pausas(){
 const t=aggregate(filtered),a=cortesPorHora(),n=28;
 const head=['Fecha','Inicio CT','Programados','Lunch (min)','Break (min)','Lunch (ag. equiv.)','Break (ag. equiv.)','Pausas (ag. equiv.)','Agentes netos'];
 files=[head,...a.map(v=>[v.day,v.time,...[2*v.h,60*v.lunch,60*v.br,2*v.lunch,2*v.br,2*(v.lunch+v.br),2*v.n].map(round)])];
 const body=files.slice(1+page*n,1+(page+1)*n).map(([day,time,...nums])=>[
  date(day,true),'<button class="link" data-slot="'+day+' '+time+'">'+time+'</button>',
  ...nums.map((v,j)=>fmt(v,j<3?0:2))]);
 pane.innerHTML+=stats([['Horas programadas',h(t.h),'Antes de descontar pausas','team'],
  ['Lunch',h(t.lunch),'Tiempo de comida','clock'],['Break',h(t.br),'Descansos cortos','time'],
  ['Horas netas',h(t.n),'Después de ambas pausas','target',[],0]])+
  '<article class="panel tablebox"><div class="panelhead"><div><h2>Pausas por intervalo</h2><p class="sub">Cada 30 minutos acumulados equivalen a un agente. Selecciona una hora para consultar el desglose por operación.</p></div></div>'+
  table(head,body)+'<div class="split pager"><button data-page="-1" '+(!page?'disabled':'')+'>Anterior</button>Página '+(page+1)+' de '+Math.ceil(a.length/n)+'<button data-page="1" '+((page+1)*n>=a.length?'disabled':'')+'>Siguiente</button></div></article>';
}
const firmado=n=>(n>0?'+':'')+fmt(n);
function horarios(){
 const t=aggregate(filtered),a=cortesPorHora(),minimo=a.reduce((x,y)=>x.diff<=y.diff?x:y);
 const head=['Fecha','Dif. (h)',...slots];
 files=[head];
 const body=group(a,'day').map(([day,list])=>{
  const porHora=new Map(list.map(v=>[v.time,v])),horas=list.reduce((s,r)=>s+r.diff/2,0);
  files.push([day,horas,...slots.map(time=>porHora.get(time)?.diff??'')]);
  return '<tr><td>'+date(day)+'</td><td style="background:#edf3f8">'+fmt(horas,1)+'</td>'+slots.map(time=>{
   const v=porHora.get(time);
   if(!v)return '<td></td>';
   const x=v.diff,b=Math.abs(x),step=b>=50?4:b>=20?3:b>=10?2:b>=3?1:0;
   const label=v.k+' CT · '+fmt(2*v.h)+' programados · '+fmt(2*v.full)+' con horario completo';
   return '<td tabindex="0" role="button" data-slot="'+v.k+'" title="'+label+'" aria-label="'+label+' · diferencia '+firmado(x)+'" style="background:'+(b?ramps[+(x>0)][step]:'#f2f6f9')+';color:'+(step>=3?'white':'#203e56')+'">'+firmado(x)+'</td>';
  }).join('')+'</tr>';
 }).join('');
 pane.innerHTML+=stats([['Programadas',h(t.h),'Jornada ajustada','team'],['Horario completo',h(t.full),'Antes del recorte','clock'],
  ['Diferencia',h(t.h-t.full),'Programadas menos completas','time',[],t.h<t.full?2:3],
  ['Mínimo por intervalo',firmado(minimo.diff),date(minimo.day,true)+' · '+minimo.time+' CT','down',[],minimo.diff<0?2:3]])+
  '<article class="panel tablebox map"><div class="panelhead"><div><h2>Diferencia de agentes por media hora</h2><p class="sub">'+(data.origen&&rows.every(r=>r.p<=r.full)?'Se comparan los mismos agentes, fechas y operaciones. Las horas después de las 21:00 CT solo forman parte del horario completo.':'La referencia anterior al recorte puede incluir cambios de turno y de plantilla.')+' Selecciona una celda para comparar por operación.</p></div></div>'+
  '<div class="tags">'+ramps.map((a,i)=>'<span>'+(i?'Más agentes':'Menos agentes')+'<b class="ramp">'+a.map(c=>'<i style="background:'+c+'"></i>').join('')+'</b></span>').join('')+'<span>0 sin cambio · Intensidad desde 1, 3, 10, 20 y 50 agentes</span></div>'+
  '<div class="scroll heat"><table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+body+'</tbody></table></div></article>';
}
function detalle(s){
 const [d,t]=s.split(' ');
 const a=filtered.filter(r=>r.day===d&&r.time===t&&(!realMap||active(r)));
 if(mapMode===3)return openModal(date(d,true)+' · '+t+' CT',table(
  ['Operación','Programados','Horario completo','Diferencia'],
  a.map(r=>[esc(r.op),fmt(r.p),fmt(r.full),firmado(r.p-r.full)])));
 if(mapMode===2)return openModal(date(d,true)+' · '+t+' CT',table(
  ['Operación','Programados','Lunch (min)','Break (min)','Lunch (ag. equiv.)','Break (ag. equiv.)','Netos'],
  a.map(r=>[esc(r.op),fmt(r.p),fmt(r.lunch),fmt(r.br),fmt(r.lunch/30,2),fmt(r.br/30,2),fmt(r.n,2)])));
 openModal(date(d,true)+' · '+t+' CT',table(['Operación',realMap?'Solicitados':'Necesarios',realMap?'Conectados':'Netos','Déficit','Exceso'],a.map(r=>{
  const m=aggregate([r],realMap);
  return [esc(r.op),fmt(2*m.q,1),fmt(2*m.n,1),'<span class="red">'+fmt(2*m.def,1)+'</span>','<span class="blue">'+fmt(2*m.exc,1)+'</span>']
 })))
}
function disponibilidad(){
 const a=data.cambios,head=['Agentes','Disponibilidad actual','Disponibilidad solicitada','Ajuste','Distribución por operación','Mejora'];
 files=[head,...a.map(r=>[...r.slice(0,5),duration(r[5])])];
 if(!a.length){pane.innerHTML=empty(false,'Este archivo no incluye el resumen de cambios de la hoja 10.');return}
 const total=a.reduce((s,r)=>s+r[5],0);
 pane.innerHTML=stats([['Agentes distintos',fmt(data.agentes),'Con cambios propuestos','team'],['Cambios de horario',a.length,'Combinaciones de A a B','rotate'],['Cobertura posible',duration(total),'Si se aprueban las propuestas','clock',[],3],['Mayor grupo',fmt(Math.max(...a.map(r=>r[0])))+' <span>agentes</span>','En un mismo cambio','layers',[],0]])+
 '<div class="panel tablebox"><div class="panelhead"><div><h2>Propuestas de disponibilidad</h2><p class="sub">'+(data.origen?'Cada persona cuenta una vez. Mejora potencial para la meta del 90 %. Las propuestas aún no están aplicadas.':'Propuestas del archivo de origen. Una persona puede aparecer en varios grupos.')+'</p></div></div>'+
 table(head,a.map(([n,x,y,m,l,h])=>['<b class="good">'+fmt(n)+'</b>',esc(x),'<b class="good">'+esc(y)+'</b>',esc(m),esc(l),duration(h)]))+'</div>';
}
function empty(real,text){return '<article class="panel empty"><h2>'+(real?'Sin conexiones registradas':'Sin datos')+'</h2><p>'+(text||(real?'Carga las columnas Solicitados y Conectados de RealTIME o usa la plantilla CSV.':'Revisa los filtros de operación y canal.'))+'</p>'+(real?'<button class="primary" data-load="real">Cargar RealTIME</button>':'')+'</article>'}
function realtime(){
 const a=filtered.filter(active).sort((a,b)=>(a.day+a.time+a.op).localeCompare(b.day+b.time+b.op));
 const t=aggregate(a,true),head=['Operación','Fecha','Inicio CT','Solicitados','Conectados','Facturables (h)','Exceso (h)','Déficit (h)','Estado'];
 files=[head,...a.map(r=>[r.op,r.day,r.time,r.asked,r.online,round(Math.min(r.online,r.asked)/2),round(Math.max(0,r.online-r.asked)/2),round(Math.max(0,r.asked-r.online)/2),!r.asked?'Sin solicitud':r.online>=r.asked?'Cubre':'Faltan'])];
 const pages=Math.ceil(a.length/50);
 pane.innerHTML=stats([['Intervalos cubiertos',pct(t.ok,t.eval),'Meta global del 90%','target'],['Horas facturables',a.length?h(t.pay):'—','Mínimo por media hora','clock'],['Déficit',a.length?h(t.def):'—','Horas sin cubrir','down'],['Exceso',a.length?h(t.exc):'—','Sobre el tope autorizado','up']])+
 '<div class="note">Se evalúan los intervalos con ambos datos y solicitud positiva. Se considera cubierto al alcanzar el 100% solicitado, criterio provisional. '+fmt(filtered.length-a.length)+' franjas sin captura completa.</div>'+
 (!a.length?empty(true):'<div class="panel tablebox"><div class="panelhead"><h2>Conexión real · '+fmt(a.length)+' registros</h2><button class="link" data-load="real">Actualizar CSV</button></div>'+table(head,files.slice(1+page*50,51+page*50).map(row=>row.map(esc)))+'<div class="split pager"><button data-page="-1" '+(!page?'disabled':'')+'>Anterior</button>Página '+(page+1)+' de '+pages+'<button data-page="1" '+(page+1>=pages?'disabled':'')+'>Siguiente</button></div></div>')
}
function render(){
 $('#nav').innerHTML=views.map(([s,ic],i)=>'<button data-view="'+i+'" class="'+(view===i?'active':'')+'" aria-pressed="'+(view===i)+'">'+icon(ic)+s+'</button>').join('');
 $('#title').textContent=views[view][2];$('#subtitle').textContent=views[view][3];
 $('#origen').textContent=(token?'MySQL · ':'Vista local · ')+data.archivo+' · '+fmt(rows.length)+' intervalos';
 $('#filtros').hidden=view===2||view===5;
 $('#dia').parentElement.hidden=view===4;
 if(view===4)$('#dia').value='';
 filtered=rows.filter(r=>(!$('#op').value||r.op===$('#op').value)&&(!$('#canal').value||r.channel===$('#canal').value)&&(!$('#dia').value||r.day===$('#dia').value));
 files=[];
 if(!filtered.length&&view!==2&&view!==5)pane.innerHTML=empty(false);
 else [summary,coverage,disponibilidad,realtime,simulacion,incorporaciones][view]();
 $('#exportar').disabled=files.length<2;
}
function download(lines,name){
 const text=lines.map(row=>row.map(v=>{
  let str=String(v??'');
  if(typeof v==='string'&&/^\s*[=+@-]/.test(str))str="'"+str;
  return /[",\r\n]/.test(str)?'"'+str.replaceAll('"','""')+'"':str
 }).join(',')).join('\r\n');
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob(['\uFEFF',text],{type:'text/csv;charset=utf-8;'}));a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function openModal(title,html){
 $('#dtitulo').textContent=title;$('#contenido').innerHTML=html;
 if(!$('#modal').open)$('#modal').showModal();
}
function guia(kind='plan'){
 const real=kind==='real';
 const info=real?'<h3>Conexiones reales · opcional</h3><p>Usa un CSV UTF-8 separado por comas. Encabezados: operacion, fecha, hora, solicitados, conectados. La hora es el inicio de la franja en CT. Escribe ambas cifras, incluso si son cero.</p><button class="link" id="plantilla">'+icon('download')+' Descargar plantilla del mes</button><p>Conserva solo las filas a actualizar. Las claves deben coincidir con la operación, fecha y hora del corte activo. Una carga válida reemplaza las dos cifras de esas filas.</p>':
 '<h3>Intraday final · obligatorio para un nuevo corte</h3><p>Ejemplo: <b>Intraday Telvista Enero 2027.xlsx</b>. Guarda en Excel con las fórmulas calculadas y un solo mes completo.</p><p><b>01. Resumen</b> aporta plantilla y canal. <b>04. Por Intervalo</b> debe incluir Contactos y AHT (s). El tablero recalcula los agentes necesarios con Erlang C al 90 % para voz y WhatsApp. Los encabezados van en la fila 4.</p><p><b>Distribucion</b> aporta los minutos de Lunch y Break y la columna Antes del recorte para comparar horarios.</p><p><b>10. Cambios de disponibilidad</b> es opcional para las propuestas ejecutivas. <b>RealTIME</b> permite incluir los solicitados y conectados en E y F. Cada versión del libro conserva su propio historial.</p>';
 openModal('Carga de datos',tab(['Intraday · XLSX','RealTIME · CSV'],+real,'kind')+info+
 (token?'<form id="ingreso"><input required aria-label="Seleccionar archivo" type="file" name="archivo" accept="'+(real?'.csv':'.xlsx')+'"><div class="split"><small>Hasta 25 MB · Validación previa al guardado</small><button class="primary" type="submit">Validar e importar</button></div><p id="err" role="status"></p></form>':'<div class="note"><b>Vista local de enero</b><br>Para importar y guardar en MySQL, abre Iniciar.command en la carpeta aplicacion. Esta vista solo permite consultar y exportar.</div>')+
 '<details><summary>¿Qué otros archivos necesito?</summary><p>El tablero consulta el Intraday ya calculado. No requiere cargar el Forecast de facturación, Active List, la programación interna ni los archivos XLSB. Conserva los datos de agentes fuera del tablero.</p><p>Para recalcular turnos y servicio, primero actualiza el modelo de planeación con el forecast del cliente, plantilla, disponibilidad NICE, catálogo de skills e histórico. Luego importa el Intraday regenerado.</p></details>');
 if(real)$('#plantilla').onclick=()=>download([['operacion','fecha','hora','solicitados','conectados'],...rows.map(r=>[r.op,r.day,r.time,'',''])],'RealTIME_'+data.mes);
 if(token)$('#ingreso').onsubmit=async e=>{
  e.preventDefault();const form=e.target,btn=form.querySelector('button'),msg=form.querySelector('#err'),body=new FormData(form);
  body.set('tipo',kind);body.set('corte',data.id);btn.disabled=true;msg.textContent='Validando datos…';
  try{
   const res=await fetch('/api/carga',{method:'POST',headers:{'X-WFM':token},body});
   const reply=await res.json();if(!res.ok)throw Error(reply.error||'Revisa el archivo.');
   sessionStorage.setItem('aviso',reply.mensaje);location.href='/?corte='+reply.id+(real?'#real':'');
  }catch(err){msg.style.color='#b63d30';msg.textContent=err.message;btn.disabled=false}
 }
}
document.addEventListener('click',e=>{
 const el=e.target.closest('button,[data-slot]');if(!el)return;
 const d=el.dataset;
 if(d.origen!=null){verOrigen=+d.origen;return render()}
 if(d.simtab!=null){seccion=+d.simtab;paginaTurno=0;filtroTurno='';return render()}
 if(d.simpage){paginaTurno+=+d.simpage;return render()}
 if(d.simcsv)return $('#exportar').click();
 if(d.kind!=null)return guia(+d.kind?'real':'plan');
 if(d.load)return guia(d.load);
 if(d.slot)return detalle(d.slot);
 if(d.view!=null){view=+d.view;page=0;if(view===1){mapMode=0;realMap=false}if(view===4){seccion=0;paginaTurno=0;filtroTurno=''}}
 else if(d.period!=null)daily=!!+d.period;
 else if(d.rank!=null)rankPlus=!!+d.rank;
 else if(d.line){$('#op').value=d.line;view=1;mapMode=0;realMap=false;window.scrollTo(0,0)}
 else if(d.map!=null){mapMode=+d.map;realMap=mapMode===1;page=0}
 else if(d.page)page+=+d.page;
 else if(d.sort!=null){ascending=sortKey===+d.sort?!ascending:+d.sort<2;sortKey=+d.sort}
 else return;
 render();
});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.dataset.slot)detalle(e.target.dataset.slot)});
$('#cerrar').onclick=()=>$('#modal').close();
$('#cargar').onclick=$('#guia').onclick=()=>guia(view===3||view===1&&realMap?'real':'plan');
$('#exportar').onclick=()=>download(files,'WFM_NS90_'+views[view][0]+'_'+data.mes+(view===1?'_'+['Plan','RealTIME','Pausas','Horario_completo'][mapMode]:'')+(view===5?(verOrigen?'_horas':'_incorporaciones'):'')+(view===4?'_'+['Plantilla','Horarios','Cobertura','Franjas','Turnos'][seccion]+'_'+jornada+'min_'+porcentaje+'pct_'+(modo?'nuevo':'refuerzo'):''));
$('#limpiar').onclick=()=>{for(const id of ['#op','#canal','#dia'])$(id).value='';page=0;render()};
$('#filtros').onchange=e=>{
 const op=$('#op'),ch=$('#canal');
 if(op.value&&ch.value&&ops[op.value][0]!==ch.value)(e.target===op?ch:op).value='';
 if($('#dia').value)daily=false;
 page=0;render()
};
window.addEventListener('resize',()=>{clearTimeout(resize);resize=setTimeout(chart,100)});
if(data.origen&&location.hash==='#clases')view=5;
if(location.hash==='#real')view=3;
if(hasDetail&&['#pausas','#completo'].includes(location.hash)){view=1;mapMode=location.hash==='#pausas'?2:3}
if(location.hash==='#horarios'){view=4;modo=1;jornada=450;seccion=3}
render();
if(token&&sessionStorage.getItem('aviso')){
 $('#mensaje').textContent=sessionStorage.getItem('aviso');sessionStorage.removeItem('aviso');$('#mensaje').hidden=false;setTimeout(()=>$('#mensaje').hidden=true,4500)
}
