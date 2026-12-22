import fs from 'node:fs'
const W='.local/calculo/',D=JSON.parse(fs.readFileSync(W+'datos.json')), {pool,hc,req,vol,voice,labels}=D
const seq=n=>Array.from({length:n},(_,i)=>i), days=seq(31), all=seq(11)
// Día 0 = 1 de enero. La primera semana se optimiza completa, de lunes a domingo.
const wd=d=>(d+4)%7, weeks=seq(5).map(w=>seq(7).map(j=>7*w+j-4))
const puente=[-4,-3,-2,-1]
for(const serie of [D.vol,D.aht,D.req]){
 for(const canal of serie)for(const d of puente)canal[d]=canal[d+7].slice()
}
const grilla=n=>Object.fromEntries([...puente,...days].map(d=>[d,new Float64Array(n)]))
const limite=p=>Math.min(6,p.limit)
const out=[], net=[], trabajados=new Map()
function racha(id,d,paso){
 const turnos=trabajados.get(id)
 let n=0
 while(turnos?.has(d)){n++;d+=paso}
 return n
}
function window(p,d,g,closing){
 let a=p.win[wd(d)]
 if(p.origin==='Clase'){
  if(d<p.first)return []
  if(d<p.go)a=wd(d)===6?[]:p.tb
 }
 if(!a.length)return []
 if(d===0&&p.origin!=='Clase'){
  const length=Math.min(a[1]-a[0],closing?570:540),start=closing?1170-length:Math.max(600,Math.min(a[0],1140-length))
  a=[start,start+length]
 }
 return [Math.max(d?(g<=2?540:480):600,Math.ceil(a[0]/30)*30),Math.min(d?1260:closing?1170:1140,Math.floor(a[1]/30)*30)]
}
const masks={}
function pauses(duration){
 if(masks[duration])return masks[duration]
 let v=[],edge=duration<=420?30:60,l=duration<=420?90:120
 for(let m=l;m<=duration-l-30;m+=5)for(let br of [m-70,m+90]){
  if(br>=edge&&br+10<=duration-edge)v.push([m/5,br/5])
 }
 return masks[duration]=v
}
const trial=(g,i)=>({id:'P'+String(g+1).padStart(2,'0')+'-'+String(i+1).padStart(3,'0'),g,win:seq(7).map(()=>[540,1140]),origin:'Prueba',limit:9,emp:'',group:'',role:'Prueba'})
for(const g of all){
 const quota=hc[g],ext=g===0?72:g===3?35:0
 const ocup=grilla(168)
 const equipo=pool.filter(p=>p.origin==='Activo'&&(p.g===g||g>=9&&p.g===11))
 const clases=pool.filter(p=>p.origin==='Clase'&&p.g===g)
 const prev=new Set()
 for(const [w,dates] of weeks.entries()){
  const usar=new Set(out.filter(r=>r.w===w).map(r=>r.id))
  const nuevas=clases.filter(c=>c.first<=dates.at(-1))
  const selected=[]
  const carga=grilla(28)
  function sugerir(t,len,pre){
   let valor=-Infinity,inicio
   for(let j=(t.a-480)/30;j+len/30<=(t.b-480)/30;j++){
    const v=pre[t.d][j+len/30]-pre[t.d][j]
    if(v>valor){valor=v;inicio=j}
   }
   return {valor,inicio}
  }
  for(let i=0;i<quota;i++){
   const largo=i<ext,close=!w&&i<2,clase=nuevas[i-Math.min(ext,quota-nuevas.length)]||null
   const opciones=clase&&clase.first<=dates[0]?[clase]:[...equipo.filter(p=>!usar.has(p.id)),trial(g,i)]
   const pre={}
   for(const d of dates){
    const F=[0]
    const total=req[g][d].reduce((a,b)=>a+b,0)
    for(let k=0;k<28;k++){
     const n=req[g][d][k],c=carga[d][k],base=n*quota*10.5/Math.max(total,1)
     const gain=(n>c?1:0)+1.6*(n-c)/(n+1)+1.4*(base-c)/(base+1)
     F.push(F[k]+gain)
    }
    pre[d]=F
   }
   let best=null
   for(const base of opciones){
    if(usar.has(base.id))continue
    const dd=dates.map(d=>{
     const p=clase&&clase.first<=d?clase:base
     const [a,b]=window(p,d,g,close)
     return {d,p,a,b,len:b-a||0}
    })
    const min=largo?420:390
    for(const t of dd){
     t.corto=sugerir(t,largo?420:390,pre)
     if(largo)t.largo=sugerir(t,480,pre)
    }
    // Un apoyo TET puede rotar de voz a WhatsApp. Revisar ambos lados de la semana.
    const maxOff=limite(base)-racha(base.id,dates[0]-1,-1)
    const minOff=6+racha(base.id,dates.at(-1)+1,1)-limite(base)
    const rests=seq(7).filter(j=>j>=minOff && j<=maxOff && !(close && dates[j]===0))
    for(const off of rests){
     const work=dd.filter((t,j)=>j!==off)
     if(work.some(t=>t.len<min||close&&!t.d&&t.b<1170))continue
     if(largo&&work.filter(x=>x.len>=480).length<4)continue
     const ext=work.filter(t=>t.len>=480&&largo).sort((a,b)=>(b.largo.valor-b.corto.valor)-(a.largo.valor-a.corto.valor)).slice(0,4)
     const score=work.reduce((a,b)=>a+(ext.includes(b)?b.largo.valor:b.corto.valor),0)+(base.origin==='Prueba'?-50000:0)+(base.g===11?-10000:0)+(prev.has(base.id)?0.5:0)
       +work.reduce((a,t)=>a+t.len/600,0)+(off===(i+2*w)%7?0.01:0)
       +(clase&&off>=0&&dd[off].d<clase.first?10000:0)
       + (off>=0?Math.max(0,1-Math.abs(off-((i+w*2)%7))/7):0)
     if(!best||score>best.score)best={dd,base,off,score,ext}
    }
   }
   if(!best)throw Error('Sin horario '+[g,w,i])
   let {dd,base,off}=best
   const extended=best.ext
   for(const [j,t] of dd.entries()){
    let {d,p,a,b}=t
    const row={g,d,w,id:p.id,emp:p.emp,org:p.g,role:p.role,group:p.group,source:p.origin,seat:i,weekly:largo?46:39,
     fase:p.origin==='Clase'?(d<p.go?'Training Bay':'Go Live'):p.origin,avail:[a,b],raw:p.origin==='Clase'&&d<p.go?p.tb:p.win[wd(d)]}
    if(j!==off){
     row.length=largo?(extended.includes(t)?480:420):390
     row.close=close&&!d
     const h=(extended.includes(t)?t.largo:t.corto).inicio
     for(let k=h;k<h+row.length/30;k++)carga[d][k]+=1-40/row.length
    }
    selected.push(row)
    usar.add(p.id)
   }
  }
  prev.clear()
  for(const r of selected){
   if(r.length){
    if(!trabajados.has(r.id))trabajados.set(r.id,new Set())
    const turnos=trabajados.get(r.id)
    if(turnos.has(r.d)||racha(r.id,r.d-1,-1)+1+racha(r.id,r.d+1,1)>6)throw Error('Consecutivos o duplicado '+r.g)
    turnos.add(r.d)
   }
   prev.add(r.id)
  }
  out.push(...selected)
  for(const d of dates){
   const rr=selected.filter(r=>r.d===d&&r.length).sort((x,y)=>(x.avail[1]-x.avail[0]-x.length)-(y.avail[1]-y.avail[0]-y.length))
   const v=ocup[d]
   const aplicar=(r,n)=>{
    for(let m=r.a;m<r.b;m+=5)if((m<r.meal||m>=r.meal+30)&&(m<r.br||m>=r.br+10))v[(m-480)/5]+=n
   }
   for(let iter=0;iter<4;iter++)for(const r of rr){
    if(iter)aplicar(r,-1)
    const F=[0]
    for(let k=0;k<168;k++){
     const j=Math.floor(k/6),n=req[g][d][j],c=v[k]
     const gain=(c<n?3:0)+(n-c-.5)/(n+1)+(n&&!c?4:0)
     F.push(F[k]+gain)
    }
    let top=-Infinity
    for(let a=r.avail[0];a+r.length<=r.avail[1];a+=30){
     if(r.close&&a+r.length!==1170)continue
     const i=(a-480)/5,full=F[i+r.length/5]-F[i]
     for(const [m,b] of pauses(r.length)){
      const val=full-(F[i+m+6]-F[i+m])-(F[i+b+2]-F[i+b])
      if(val>top){top=val;Object.assign(r,{a,b:a+r.length,meal:a+m*5,br:a+b*5})}
     }
    }
    if(!r.a)throw Error('Sin opción')
    aplicar(r,1)
   }
  }
 }
 net.push(days.map(d=>Array.from(ocup[d])))
 const rows=out.filter(r=>r.g===g&&r.length)
 console.log(labels[g],seq(5).map(w=>new Set(rows.filter(r=>r.source==='Prueba'&&r.w===w).map(r=>r.id)).size),new Set(rows.filter(r=>r.source==='Clase').map(r=>r.id)).size)
}
// Solo se conservan los minutos previos por plaza para conciliar la jornada semanal.
const minutosPrevios=hc.map((n,g)=>seq(n).map(()=>0))
for(const r of out)if(r.d<0)minutosPrevios[r.g][r.seat]+=r.length||0
fs.writeFileSync(W+'horarios.json',JSON.stringify({out:out.filter(r=>r.d>=0),net,minutosPrevios}))
