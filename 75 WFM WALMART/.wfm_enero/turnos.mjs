import fs from 'node:fs';
const W='.wfm_enero/',D=JSON.parse(fs.readFileSync(W+'datos.json')), {pool,hc,req,vol,mxl,voice,labels}=D;
const seq=n=>Array.from({length:n},(_,i)=>i), days=seq(31), all=seq(11), slots=seq(28), sum=x=>x.reduce((a,b)=>a+b,0);
const wd=i=>(i+4)%7, mex=g=>mxl.includes(g), has=(a,k)=>a.includes(k);
const out=[], net=[], people=new Map(), weeks=[[0,1,2],...seq(4).map(w=>seq(7).map(j=>3+7*w+j))],hist=[];
let order=4321;const rand=()=>((order=Math.imul(order,1664525)+1013904223>>>0)/4294967296);
function win(p,d,close){
 const a=p.win[wd(d)]; if(!a.length)return [];
 if(d)return a;
 // Holiday shift by the minimum offset that fits the service window.
 let len=Math.min(a[1]-a[0],close?570:540),s=close?1170-len:Math.max(600,Math.min(a[0],1140-len));
 return [s,s+len]
}
function option(g,p,d,base,final,close){
 let [a,b]=win(p,d,close);if(!b)return [];
 const open=d?(g<=2?540:480):600,end=d?1260:(close?1170:1140);
 const l=Math.ceil(a/30),r=Math.floor(b/30),rr=Math.min(end/30,r);
 if(r-l<base)return [];
 let res=[];
 for(let h=Math.max(l,open/30);h<=rr-final;h++){
  if(close&&h+final!==39)continue;
  let init=Math.min(r-base,Math.max(l,h-Math.floor((base-final)/2)));
  if(init+base<h+final)init=h+final-base;
  if(init<l||init+base>r)continue;
  res.push([h-16,h-16+final,init-16,init-16+base])
 }
 return res
}
let moves=0;
for(let g of all){
 const ext=g===0?72:g===3?35:0,quota=hc[g];
 const dayRows=days.map(d=>[]),L=mex(g)?6:8;
 const targ=days.map(d=>{
  let v=req[g][d],tot=sum(v),n=(ext*46/6+(quota-ext)*6.5-quota*L/12)*(d<3?2:12/7);
  let base=v.map((x,j)=>x>0?Math.max(.15,x):0);
  return base.map((x,j)=>x*(.28+.72*n/Math.max(1,tot)))
 });
 const occ=days.map(()=>new Float64Array(28));
 const elig=pool.filter(p=>p.g===g||(g>=9&&p.g===11)).filter(p=>!((g===2||g>=9)&&p.origin==='Prueba'))
 for(let w=0;w<5;w++){
  let dates=weeks[w], chosen=[],used=new Set(), count46=0, nf=0;
  const forbid=new Set(out.filter(r=>r.w===w&&r.g!==g).map(r=>r.id));
  let choices=elig.filter(p=>!forbid.has(p.id));
  if(g===1&&!w)choices.push({...elig.find(p=>p.origin==='Prueba'),id:'P02-14'});
  const cost=(d,t)=>{
    let raw=occ[d][t], a=targ[d][t], r=req[g][d][t],q=raw*(1-L/(mex(g)?84:78));
    if(!r)return -0.5-.5*raw;
    return 2*(a-q)/(1+a)+Math.min(1,Math.max(0,r-q))*1.55+(q==0?.55:0)
  }
  const cache=new Map();
  function opts(p,d,bas,len,close){
    const k=[p.key,d,bas,len,+close].join(':');
    if(!cache.has(k))cache.set(k,option(g,p,d,bas,len,close));
    return cache.get(k)
  }
  const update=(entry,sign)=>{
    for(const [d,x]of entry.work)if(x)for(let t=x[0];t<x[1];t++)occ[d][t]+=sign
  };
  for(let p of choices){
    let earlier=people.get(p.id)||-1;
    let consecutive=0;
    if(w&&earlier===dates[0]-1)consecutive=hist[p.id]||0;
    p.lastrest=w?Math.min(6,p.limit-consecutive):9;
    p.key=[p.origin,p.g,p.lastrest,...p.win.map(a=>a.join('-'))].join('|');
  }
  function price(){
   return dates.map(d=>{let v=[0];for(let t of slots)v.push(v[t]+cost(d,t));return v})
  }
  function propose(p,long,close,pr){
   let shifts=[],acc=0;
   for(let i=0;i<dates.length;i++){
    const d=dates[i],group={};
    for(const bas of (w?[14,16]:[16])){
     let best=null,score=-1e7;
     for(let x of opts(p,d,bas,long?bas:13,close&&d===0)){
      let s=pr[i][x[1]]-pr[i][x[0]];
      if(s>score){best=x;score=s}
     }
     group[bas]={best,score}
    }
    shifts.push(group)
   }
   if(!w){let work=shifts.map((v,i)=>[dates[i],v[16].best]);if(work.some(x=>!x[1]))return null;
     return {p,long,close,work,score:sum(shifts.map(x=>x[16].score))/(long?48:39)}
   }
   let best=null
   for(let off=0;off<=p.lastrest;off++){
    const cand=seq(7).filter(i=>i!==off);
    if(cand.some(i=>!shifts[i][14].best))continue;
    cand.sort((i,j)=>(shifts[j][16].score-shifts[j][14].score)-(shifts[i][16].score-shifts[i][14].score));
    if(!shifts[cand[3]][16].best)continue;
    const work=[[dates[off],null]];let score=0;
    for(let k=0;k<6;k++){
     const i=cand[k],spec=shifts[i][k<4?16:14];
     work.push([dates[i],spec.best]);score+=spec.score;
    }
    score/=long?92:78;
    if(!best||score>best.score)best={p,long,close:false,score,work}
   }
   return best
  }
  function pick(long,close,origin=null,keep=null){
   let pr=price(),best=null;const keys=new Set()
   for(const p of choices){
    if(used.has(p.id)||keys.has(p.key)||(origin!=null&&p.g!==origin))continue;
    if(g>=9&&p.g===11&&origin==null)continue;
    if(keep&&p!==keep&&w===0&&p.origin==='Prueba'&&close)continue
    keys.add(p.key)
    let plan=propose(p,long,close,pr)
    if(!plan)continue;
    plan.score-=(p.origin==='Prueba'?.065:0);
    if(keep===p)plan.score+=.0001;
    if(!best||plan.score>best.score+1e-8)best=plan
   }
   return best
  }
  // Greedy selection across all distinct availability profiles. Reserve the required TET transfers.
  for(let i=0;i<quota;i++){
   const long=Math.round((i+1)*ext/quota)>count46;
   let close=!w&&i<2;
   let transfer=g>=9&&i>=quota-(g===9?1:2);
   let q=pick(long,close,transfer?11:g)
   if(!q)throw new Error('No factible '+[g,w,i,long,close].join(' '));
   update(q,1);used.add(q.p.id);chosen.push(q);count46+=+long
  }
  for(let iter=0;iter<5;iter++){
   const ids=seq(quota).map(i=>[rand(),i]).sort((a,b)=>a[0]-b[0]);
   for(let [,i] of ids){
    const old=chosen[i];update(old,-1);used.delete(old.p.id);
    const q=pick(old.long,old.close,old.p.g,old.p)
    if(!q)throw new Error('swap');
    chosen[i]=q;update(q,1);used.add(q.p.id);moves+=+(q.p.id!==old.p.id)
   }
  }
  if(used.size!==quota||count46!==ext)throw Error('HC')
  for(let z of chosen){
   const p=z.p;z.work.sort((a,b)=>a[0]-b[0]);
   let seqDays=w&&people.get(p.id)===dates[0]-1?hist[p.id]:0;
   for(let [d,x] of z.work){
    let row={id:p.id,g,d,w,org:p.g,source:p.origin,emp:p.emp,weekly:z.long?46:39,raw:p.win[wd(d)],avail:win(p,d,z.close&&d===0)};
    if(x){
     [row.a,row.b,row.a0,row.b0]=x.map(k=>480+30*k);dayRows[d].push(row);
     if(++seqDays>p.limit)throw Error('consecutive')
    }else seqDays=0;
    out.push(row)
   }
   people.set(p.id,dates.at(-1));hist[p.id]=seqDays
  }
  console.log(labels[g],w,chosen.length,'trial',chosen.filter(e=>e.p.origin==='Prueba').length)
 }
 let staff=[];
 for(let d of days){
  let avail=Float64Array.from(seq(168).map(k=>occ[d][Math.floor(k/6)]));
  let m=dayRows[d];
  for(let iter=0;iter<5;iter++){
   for(let row of m){
    if(iter)for(let k=row.m;k<row.m+L;k++)avail[k]++;
    let best=1e20,slot=null
    for(let h=(row.a+120-480)/5;h<=(row.b-120-480)/5-L;h++){
     let cost=0;
     for(let t=h;t<h+L;t++){
      const idx=Math.floor(t/6),tar=targ[d][idx];
      cost+=((tar-avail[t]+.5)/(1+tar))*2+Math.max(0,Math.min(1,req[g][d][idx]-avail[t]+1))*1.5+(avail[t]<=1?6:0)
     }
     if(cost<best){slot=h;best=cost}
    }
    row.m=slot;for(let k=slot;k<slot+L;k++)avail[k]--;
   }
  }
  // Coordinate descent on final coverage at five-minute resolution, with joint meal and start optimization.
  for(let pass=0;pass<4;pass++){
   for(let row of m){
    let s=(row.a-480)/5,e=(row.b-480)/5,length=e-s,wide=(row.b0-row.a0)/30;
    for(let k=s;k<e;k++)if(k<row.m||k>=row.m+L)avail[k]--;
    const F=[0];
    for(let k=0;k<168;k++){
     let j=Math.floor(k/6),t=req[g][d][j],v=avail[k],load=vol[g][d][j]*D.aht[g][d][j]/(voice.includes(g)?1800:3600)
     let gain=t>0?(v<t?1.6:0)+1.5*(t-v-.5)/(1+t)+Math.max(-.2,Math.min(.9,load-v+.5))+(v==0?5:0):-.3-v*.15;
     F.push(F[k]+gain)
    }
    let top=-Infinity,best;
    for(let x of option(g,{win:seq(7).map(()=>row.raw)},d,wide,length/6,d===0&&row.b===1170)){
     let i=x[0]*6,j=x[1]*6;
     for(let k=i+24;k<=j-24-L;k++){
      let gain=F[j]-F[i]-(F[k+L]-F[k])-.00005*Math.abs(k+(L/2)-(i+j)/2)
      if(gain>top){top=gain;best=[...x,k]}
     }
    }
    if(!best)throw Error('No final shift');
    [row.a,row.b,row.a0,row.b0]=best.slice(0,4).map(k=>480+30*k);row.m=best[4]
    for(let k=best[0]*6;k<best[1]*6;k++)if(k<row.m||k>=row.m+L)avail[k]++
   }
  }
  for(let row of m){row.meal=480+5*row.m;row.back=row.meal+5*L;delete row.m}
  staff.push([...avail])
 }
 net.push(staff)
}
fs.writeFileSync(W+'horarios.json',JSON.stringify({out,net}))
console.log('Filas',out.length,'cambios',moves,'horas',sum(out.map(o=>o.a?(o.b-o.a)/60:0)))
