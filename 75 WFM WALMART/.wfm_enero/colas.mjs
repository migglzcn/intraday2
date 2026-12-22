import {Worker,isMainThread,workerData} from 'node:worker_threads'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
const W='.wfm_enero/', D=JSON.parse(fs.readFileSync(W+'datos.json')), {net}=JSON.parse(fs.readFileSync(W+'horarios.json'))
const N=2000, T=28, out=path.join(os.tmpdir(),'WFM_Walmart_ene27_751214')
if(isMainThread){
 await Promise.all(D.voice.map(g=>new Promise((done,fail)=>{
  const worker=new Worker(new URL(import.meta.url),{workerData:g});
  worker.on('error',fail);worker.on('exit',c=>c?fail(c):done())
 })))
}else{
 const g=workerData,group=['BAIT','','Movistar',"Sam's","Sam's",'','','','','TeT'][g],h=D.hist[group],base=h.tot
 let seed=707430+779*g
 function u(){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return ((seed>>>0)+.5)/4294967296}
 const exp=()=>-Math.log(u())
 const stats=new Float32Array(N*31*T*7), heaps=new Float64Array(400),stop=new Int32Array(168)
 let size=0
 function add(t){
  let i=size++;while(i>0){let j=(i-1)>>1;if(heaps[j]<=t)break;heaps[i]=heaps[j];i=j}
  heaps[i]=t
 }
 function pop(){
  const v=heaps[--size];let i=0
  while(i*2+1<size){let j=i*2+1;if(j+1<size&&heaps[j+1]<heaps[j])j++;
   if(v<=heaps[j])break;heaps[i]=heaps[j];i=j}
  heaps[i]=v
 }
 let pat=0,svc=0
 for(let trial=0;trial<N;trial++){
  if(trial%20===0){
   let ans=0,handle=0,wait=0,ab=0
   // Resample whole days within weekday. Common parameters for each block of 20 runs.
   for(let wd=0;wd<7;wd++){
    const dd=h.days.filter(row=>row[1]===wd)
    for(let i=0;i<dd.length;i++){
     let row=dd[Math.floor(u()*dd.length)]
     ans+=row[3];ab+=row[4];wait+=row[5];handle+=row[6]
    }
   }
   pat=(wait+base.wait/base.ab)/(ab+1)
   svc=handle/ans/(base.handle/base.ans)
  }
  for(let d=0;d<31;d++){
   const staff=net[g][d];size=0
   let now=0
   for(let j=0;j<T;j++){
    let a=D.vol[g][d][j]; if(a<=0)continue
    let arr=j*1800,dt=1800/a,tau=D.aht[g][d][j]*svc,off=((trial*31+d)*T+j)*7
    while((arr+=exp()*dt)<(j+1)*1800){
     stats[off]++
     const limit=arr+pat*exp()
     if(arr>now)now=arr
     let served=false
     while(now<=limit && now<50400){
      while(size>0&&heaps[0]<=now)pop()
      const ti=Math.floor(now/300)
      if(size<staff[ti]){
       const wait=now-arr
       stats[off+1]++;if(wait<=20)stats[off+2]++
       stats[off+5]+=wait;stats[off+6]+=Math.min(1,wait/20)
       add(now+tau*exp());served=true;break
      }
      let next=Math.min(size?heaps[0]:1e12,(ti+1)*300)
      if(next>limit){now=limit;break}
      now=next
     }
     if(!served){stats[off+3]++; if(limit-arr<30)stats[off+4]++}
    }
   }
  }
 }
 fs.writeFileSync(path.join(out,'cola'+g+'.bin'),Buffer.from(stats.buffer))
 console.log(D.labels[g],N,base.wait/base.ab)
}
