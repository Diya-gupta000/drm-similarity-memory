import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const anchor=path.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json');
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(createRequire(anchor).resolve('@oai/artifact-tool')).href);
const dir=path.resolve('data/qc/week6_2026-10-19/policy_comparison_2026-10-20');
const rows=JSON.parse(await fs.readFile(path.join(dir,'comparison_data.json'),'utf8'));
const focus=JSON.parse(await fs.readFile(path.join(dir,'pair_reviews.json'),'utf8')).map(r=>({
  'DRM list':r.list,'Critical lure':r.critical_lure,'All 15 studied words':r.studied_words,
  'Candidate':r.candidate,'Independent desk recommendation':r.recommendation,
  'Word-length difference':r.length_gap,'Zipf frequency difference':r.zipf_gap,
  'Maximum GloVe cosine':r.max_cosine,'Mean GloVe cosine':r.mean_cosine,
  'Explanation':r.reason,'Final human approval':'','Final human explanation':'','Status':r.status
}));
const existing=await fs.readFile(path.join(dir,'approval_comparison_51.csv'),'utf8').catch(e=>{if(e.code==='ENOENT')return null;throw e;});
if(existing){
 const check=await Workbook.fromCSV(existing,{sheetName:'Existing'});
 const values=check.worksheets.getItemAt(0).getUsedRange().values;
 for(const label of ['Final human approval','Final human explanation']){
   const col=values[0].indexOf(label);
   if(col>=0 && values.slice(1).some(r=>String(r[col]??'').trim()))throw Error('Preserving completed human field: '+label);
 }
}
const wb=Workbook.create();
for(const [name,data] of [['51-list comparison',rows],['Long Man Slow review',focus]]){
 const sheet=wb.worksheets.add(name),fields=Object.keys(data[0]);
 sheet.getRangeByIndexes(0,0,data.length+1,fields.length).values=[fields,...data.map(r=>fields.map(k=>r[k]??''))];
 sheet.getUsedRange().format={font:{name:'Arial',size:10},columnWidth:22,rowHeight:120,wrapText:true};
 sheet.getRangeByIndexes(0,0,1,fields.length).format={fill:'#23354A',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:90};
 sheet.getRange('A:A').format.columnWidth=16;
 for(const label of ['All 15 studied words','Lexical concerns','Explanation']){
   const col=fields.indexOf(label);
   if(col>=0)sheet.getRangeByIndexes(0,col,data.length+1,1).format.columnWidth=65;
 }
 for(const label of ['Final human approval','Final human explanation']){
   const col=fields.indexOf(label);
   if(col>=0)sheet.getRangeByIndexes(1,col,data.length,1).format.fill='#FFF2CC';
 }
 for(let col=0;col<fields.length;col++)if(/cosine/.test(fields[col]))sheet.getRangeByIndexes(1,col,data.length,1).numberFormat='0.000000';
 sheet.freezePanes.freezeRows(1);sheet.showGridLines=false;
}
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'51-list comparison'!A27:G28",include:'values',tableMaxRows:2,tableMaxCols:7,maxChars:1600})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NUM!|#SPILL!',options:{useRegex:true,maxResults:5},summary:'Final comparison error scan'})).ndjson);
await fs.mkdir('/private/tmp/asi-policy-comparison',{recursive:true});
for(const [name,range,file] of [['51-list comparison','D25:G29','comparison'],['Long Man Slow review','D1:I7','focus']]){
 const rendered=await wb.render({sheetName:name,range,scale:1.5,format:'png'});
 await fs.writeFile('/private/tmp/asi-policy-comparison/'+file+'.png',new Uint8Array(await rendered.arrayBuffer()));
}
const quote=v=>/[",\r\n]/.test(String(v??''))?'"'+String(v??'').replace(/"/g,'""')+'"':String(v??'');
await fs.writeFile(path.join(dir,'approval_comparison_51.csv'),wb.worksheets.getItem('51-list comparison').getUsedRange().values.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n');
await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(dir,'approval_comparison_51.xlsx'));
console.log('Exported 51-list workbook and companion CSV; all approval fields blank.');
