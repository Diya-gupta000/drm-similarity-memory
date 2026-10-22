import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const anchor=path.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json');
const {Workbook}=await import(pathToFileURL(createRequire(anchor).resolve('@oai/artifact-tool')).href);
const dir=path.resolve('data/qc/week6_2026-10-19/provisional_51_2026-10-20');
const rows=JSON.parse(await fs.readFile(path.join(dir,'manifest_data.json'),'utf8'));
const target=path.join(dir,'foil_manifest_51.csv');
const existing=await fs.readFile(target,'utf8').catch(e=>{if(e.code==='ENOENT')return null;throw e;});
if(existing){
 const check=await Workbook.fromCSV(existing,{sheetName:'Existing'});
 const values=check.worksheets.getItemAt(0).getUsedRange().values;
 for(const label of ['Final human approval','Final human explanation']){
  const col=values[0].indexOf(label);
  if(col>=0 && values.slice(1).some(r=>String(r[col]??'').trim()))throw Error('Preserving human input: '+label);
 }
}
const wb=Workbook.create(),sheet=wb.worksheets.add('Proposed 51');
const fields=Object.keys(rows[0]);
sheet.getRangeByIndexes(0,0,rows.length+1,fields.length).values=[fields,...rows.map(r=>fields.map(k=>r[k]))];
sheet.getUsedRange().format={font:{name:'Arial',size:10},columnWidth:20,rowHeight:75,wrapText:true};
sheet.getRangeByIndexes(0,0,1,fields.length).format={fill:'#23354A',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:65};
sheet.getRange('B:B').format.columnWidth=70;
sheet.freezePanes.freezeRows(1);
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'Proposed 51'!A27:H28",include:'values',tableMaxRows:2,tableMaxCols:8,maxChars:2000})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NUM!',options:{useRegex:true,maxResults:5},summary:'CSV error scan'})).ndjson);
await fs.mkdir('/private/tmp/asi-provisional-51',{recursive:true});
const rendered=await wb.render({sheetName:'Proposed 51',range:'C25:H29',scale:1.5,format:'png'});
await fs.writeFile('/private/tmp/asi-provisional-51/preview.png',new Uint8Array(await rendered.arrayBuffer()));
const quote=v=>/[",\r\n]/.test(String(v??''))?'"'+String(v??'').replace(/"/g,'""')+'"':String(v??'');
await fs.writeFile(target,sheet.getUsedRange().values.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n');
console.log('Saved complete proposed manifest; approval fields blank.');
