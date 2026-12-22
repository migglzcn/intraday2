import fs from 'node:fs/promises'
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
const root='.wfm_enero/'
const col=i=>i>=26?col(Math.floor(i/26)-1)+String.fromCharCode(65+i%26):String.fromCharCode(65+i)
const blue='#132F4C',teal='#076C70',ink='#183752',tint='#E3F3F1',accent='#A35311'
const nf={n:'#,##0;[Red](#,##0);0',h:'#,##0.00;[Red](#,##0.00);0.00',p:'0.00%;[Red](0.00%);0.00%',q:'0%;[Red](0%);0%',d:'dd-mmm-yy',t:'hh:mm',m:'"$"#,##0.00;[Red]("$"#,##0.00);"$"0.00'}
const font=(color,size=10,bold=false)=>({name:'Calibri',size,bold,color})
for(const file of process.argv.slice(2)){
 let spec=JSON.parse(await fs.readFile(root+file+'.json','utf8'))
 let w=Workbook.create()
 for(const a of spec)w.worksheets.add(a.name)
 for(let [idx,a] of spec.entries()){
   const sh=w.worksheets.getItem(a.name)
   sh.showGridLines=false
   const n=a.head.length, last=col(n-1), nr=Math.min(a.rows.length,a.nofilter||a.footer?60:12),end=nr+4
   const range=addr=>sh.getRange(addr), row=i=>range('A'+i+':'+last+i)
   const block=range('A5:'+last+end)
   block.values=a.rows.slice(0,nr).map(r=>r.map(v=>Array.isArray(v)?v[0]:v))
   block.format={font:font(ink,10),verticalAlignment:'center',horizontalAlignment:'right',rowHeight:a.notes?52:19,wrapText:!!a.notes}
   for(let r=5;r<=end;r++)row(r).format.fill=r%2?'#FFFFFF':'#EFF5F9'
   for(let j=0;j<n;j++){
     const v=col(j),r=range(v+'5:'+v+end),fmt=a.fmt[j]
     r.format.columnWidthPx=a.width[j]
     if(nf[fmt])r.setNumberFormat(nf[fmt])
     if(fmt==='l')r.format.horizontalAlignment='left'
     if('td'.includes(fmt))r.format.horizontalAlignment='center'
     if(j===0)r.format.font=font(blue,10,true)
     if(a.inputs?.includes(j)){r.format.fill='#E2F0FF';r.format.font=font('#105CC5',10,true)}
     if(a.score?.includes(j)||a.risk?.includes(j)){
       r.format.font=font(teal,10,true)
       for(let b=0;b<nr;b++){
        let x=a.rows[b][j]; if(Array.isArray(x))x=x[0]
        if(x!=null&&(a.score?.includes(j)?x<.8:x>.05)){
         let cell=range(v+(b+5));cell.format.fill='#FCE8D7';cell.format.font=font('#953B0A',10,true)
        }
       }
     }
   }
   for(const i of a.totals??[]){
     if(i<=end){row(i).format.fill=i===end?blue:'#C9EAE7';row(i).format.font=font(i===end?'#FFFFFF':blue,10,true)}
   }
   const merge=(i,s,bg,c,sz,height,bold,width=last)=>{
     const r=range('A'+i+':'+width+i)
     r.merge();range('A'+i).values=[[s]]
     r.format={fill:bg,font:font(c,sz,bold),horizontalAlignment:'left',verticalAlignment:'center',rowHeight:height,wrapText:true}
   }
   let upto=0,sz=0
   while(upto<n&&sz<1140){sz+=a.width[upto++]}
   const finish=col(upto-1)
   merge(1,'  '+a.title,blue,'#FFFFFF',17,33,true,finish)
   merge(2,'  '+a.sub,tint,blue,10,34,false,finish)
   row(3).format.rowHeight=6
   row(4).values=[a.head]
   row(4).format={fill:teal,font:font('#FFFFFF',10,true),horizontalAlignment:'center',verticalAlignment:'center',rowHeight:34,wrapText:true}
   for(let [j,s]of (a.footer??[]).entries()){
    merge(end+2+j,'  '+s,j%2?'#F0F5F9':'#E7F2F2',j===0?accent:ink,10,23,j===0,finish)
   }
   if(a.charts){
    for(let [k,start,stop,off,title] of [[0,'A16','F30',2,'Nivel de servicio a 20 s'],[1,'G16','L30',8,'Abandono desde 30 s']]){
     const chart=sh.charts.add('bar')
     chart.title=title+'   •   Rango predictivo del 95%'
     chart.setPosition(start,stop)
     chart.barOptions.direction='column';chart.barOptions.grouping='clustered'
     chart.hasLegend=true;chart.legend.position='bottom'
     for(const [j,label,color] of [[3,'P2.5','#9EB7CD'],[0,'Proyección',k?'#B55D25':'#037B76'],[4,'P97.5','#285579']]){
      let s=chart.series.add(label)
      s.categoryFormula="'"+a.name+"'!$A$5:$A$9"
      const c=col(off+j)
      s.formula="'"+a.name+"'!$"+c+"$5:$"+c+"$9"
      s.fill=color
     }
     chart.yAxis={numberFormatCode:'0%',min:0,max:k?.2:1}
    }
   }
   if(a.freeze)sh.freezePanes.freezeRows(4)
 }
 const ans=await w.inspect({kind:'sheet',include:'id,name',maxChars:260})
 console.log(file,ans.ndjson?.slice(0,130))
 for(let k of (file==='intraday'?[0,4]:[0])){
  const a=spec[k]
  try{
   const p=await w.render({sheetName:a.name,range:k===4?'A1:M31':file==='intraday'?'A1:K23':file==='forecast'?'A1:K22':'A1:N20',scale:.88,format:'png'})
   await fs.writeFile(root+file+k+'.png',new Uint8Array(await p.arrayBuffer()))
  }catch(e){console.log('render',String(e).slice(-250))}
 }
 await(await SpreadsheetFile.exportXlsx(w)).save(root+file+'.xlsx')
 console.log('styled',file)
}
