import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs'
const root='.local/calculo/'
const {info:t,intervalos,cambios}=JSON.parse(fs.readFileSync(root+'reporte.json'))
const wb=Workbook.create(), ink='#12324C',green='#087B73',light='#E5F4F1'
const col=n=>String.fromCharCode(n+65)
function hoja(name,title,note,head,widths,rows,start=5){
 const sh=wb.worksheets.add(name)
 sh.showGridLines=false
 const r=x=>sh.getRange(x),last=col(widths.length-1),end=start+rows.length-1
 const top=col(widths.findIndex((v,i)=>widths.slice(0,i+1).reduce((a,b)=>a+b,0)>=960)<0?widths.length-1:widths.findIndex((v,i)=>widths.slice(0,i+1).reduce((a,b)=>a+b,0)>=960))
 for(const [k,s,bg,c,size,h] of [[1,title,ink,'#FFFFFF',16,32],[2,note,light,ink,10,42]]){
  const a=r('A'+k+':'+top+k);a.merge();r('A'+k).values=[[s]]
  a.format={fill:bg,font:{name:'Calibri',size,bold:k===1,color:c},verticalAlignment:'center',wrapText:true,rowHeight:h}
 }
 const header=r('A'+(start-1)+':'+last+(start-1))
 header.values=[head];header.format={fill:green,font:{name:'Calibri',color:'#FFFFFF',bold:true,size:10},rowHeight:32,verticalAlignment:'center',wrapText:true}
 const data=r('A'+start+':'+last+end)
 data.values=rows
 data.format={font:{name:'Calibri',size:10,color:ink},verticalAlignment:'center',rowHeight:19}
 if(rows.length<100)for(let i=start;i<=end;i+=2)r('A'+i+':'+last+i).format.fill='#F0F6FA'
 for(const [j,v] of widths.entries())r(col(j)+'1').format.columnWidthPx=v
 sh.freezePanes.freezeRows(start-1)
 return sh
}
const sh=hoja('01. Resumen','Walmart · Cobertura de enero de 2027','Corte del 21 de diciembre · Meta del 90 % a 20 s en voz y 120 s en WhatsApp. Las clases son proyecciones. El plan contempla cinco apoyos semanales de Facturación de Motos en TET.',
['Negocio y sede','Canal','Plantilla','Contactos','H programadas','H netas','H requeridas','Déficit (h)','Exceso (h)','H Active List','H clases','H prueba','NS estimado'],
[166,108,83,96,108,100,100,92,90,100,85,82,87],t.lineas)
sh.getRange('A16').values=[['Total']]
sh.getRange('C16:L16').formulas=[Array.from('CDEFGHIJKL',c=>'=SUM('+c+'5:'+c+'15)')]
sh.getRange('A16:M16').format={fill:ink,font:{color:'#FFFFFF',bold:true},rowHeight:23}
sh.getRange('C5:D16').setNumberFormat('#,##0');sh.getRange('E5:L16').setNumberFormat('#,##0.00')
sh.getRange('M5:M15').setNumberFormat('0.00%')
sh.getRange('H5:H15').format.font.color='#B14132'
sh.getRange('I5:I15').format.font.color='#1969A7'
const tm=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0')
const clases=t.clases.map(c=>[c.op,c.clase,c.cantidad,c.contrato,c.tb,c.go,c.ventana.map(tm).join('–'),c.grupos.map(([n,a,b])=>n+' de '+tm(a)+'–'+tm(b)).join('   /   '),c.tb<'2027-02'?'Enero':'Febrero'])
hoja('02. Clases','Incorporaciones previstas · Enero y febrero','La disponibilidad está en hora del centro. Mexicali suma dos horas. El descanso dominical solo aplica en Training Bay. La columna Contratados está vacía en el archivo de clases.',
['Operación','Clase','Proyección','Contratación','Training Bay','Go Live','Ventana TB','Disponibilidad desde Go Live','Conexión inicial'],[165,75,94,110,115,115,130,330,98],clases.sort((a,b)=>a[4].localeCompare(b[4])))
hoja('03. Fuentes','Origen de la capacidad','La plantilla se mide en plazas semanales. Las personas distintas se cuentan en el mes completo y pueden relevarse en una misma plaza.',
['Fuente','Indicador','Cantidad','Aplicación en el plan'],[335,246,84,480],[
[t.fuentes[0],'Activos con rol Agente',t.roles.Agente,'Solo Status Activo. Se excluyen los roles mixtos.'],
[t.fuentes[0],'Activos en capacitación',t.roles['Agente en Capacitacion'],'Se incluyen con disponibilidad aprobada desde Training Bay.'],
[t.fuentes[1],'Con disponibilidad aprobada',t.aprobados,'Se cruzan ciudad y número de empleado. Se omiten los registros sin disponibilidad aprobada.'],
[t.fuentes[1],'Personas programadas del listado',t.personas.Activo,'Se conserva el límite semanal de la plaza.'],
[t.fuentes[2],'Clases previstas en enero',t.personas.Clase,'Solo desde Training Bay. El horario cambia en Go Live.'],
['Presupuesto ajustado','Perfiles de prueba',t.personas.Prueba||0,'Se reservan para faltantes de plantilla.'],
['Intraday de enero','Nivel de servicio objetivo','90 %','Se conserva la demanda original y se actualiza la capacidad.']])
for(const r of intervalos){
 r[13]=r[9]/2;r[14]=r[21]/2;r[15]=r[7]/2;r[17]=r[16]==null?null:r[16]/r[3];r[18]=r[8]/2;r[19]=r[10]-r[20]
}
const det=hoja('04. Por Intervalo','Cobertura por operación y media hora','Hora del centro · La capacidad neta descuenta lunch y break. El déficit y el exceso se contabilizan por separado. Las horas de prueba son brutas.',
['Negocio y sede','Fecha','Inicio CT','Contactos','AHT (s)','Programados','Pausas equiv.','Agentes netos','Necesarios','Faltante neto','H brutas','En meta','NS estimado','Déficit (h)','Exceso (h)','H netas','Aband. ≥30 s','% abandono','H necesarias','H sin prueba','H de prueba','Exceso neto'],
[164,108,80,83,78,98,91,92,85,77,74,74,78,74,74,74,86,84,84,82,84,80],intervalos)
det.getRange('E5:V9552').setNumberFormat('#,##0.00')
for(const c of ['M','R'])det.getRange(c+'5:'+c+'9552').setNumberFormat('0.00%')
const sug=hoja('10. Cambios de disponibilidad','Disponibilidad · Cambios sugeridos','Propuestas en hora del centro para el personal activo. Cada persona se cuenta una sola vez. La mejora depende de autorización y de una nueva programación.',
['Agentes','Disponibilidad actual','Solicitada','Ajuste','Distribución','Mejora (h)'],[80,154,145,154,490,90],cambios.map(r=>[...r.slice(0,5),r[5]/60]),6)
sug.getRange('F6:F'+(5+cambios.length)).setNumberFormat('0.00')
sug.getRange('E6:E'+(5+cambios.length)).format.wrapText=true
sug.getRange('A6:F'+(5+cambios.length)).format.rowHeight=39
const preview=await wb.render({sheetName:'01. Resumen',range:'A1:M16',scale:0.8,format:'png'})
fs.writeFileSync(root+'resumen.png',new Uint8Array(await preview.arrayBuffer()))
await(await SpreadsheetFile.exportXlsx(wb)).save('corte_21_dic/Intraday Enero 2027 actualizado.xlsx')
