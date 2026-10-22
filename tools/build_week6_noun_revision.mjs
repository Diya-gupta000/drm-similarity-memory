import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const anchor=path.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json');
const {Workbook}=await import(pathToFileURL(createRequire(anchor).resolve('@oai/artifact-tool')).href);
const dir=path.resolve('data/qc/week6_2026-10-19/noun_only_2026-10-21');
const wb=Workbook.create();
const exports=[['POS audit','pos_audit_data.json','foil_pos_audit_51.csv'],['Noun proposals','noun_manifest_data.json','proposed_noun_only_51.csv']];
for(const [sheetName,input,output] of exports){
  const rows=JSON.parse(await fs.readFile(path.join(dir,input),'utf8'));
  const sheet=wb.worksheets.add(sheetName),fields=Object.keys(rows[0]);
  const existing=await fs.readFile(path.join(dir,output),'utf8').catch(e=>{if(e.code==='ENOENT')return null;throw e;});
  if(existing && sheetName==='Noun proposals'){
    const old=await Workbook.fromCSV(existing,{sheetName:'Existing'});
    const values=old.worksheets.getItemAt(0).getUsedRange().values;
    for(const label of ['New Phoebe approval','New Phoebe notes','New Diya approval','New Diya notes']){
      const col=values[0].indexOf(label);
      if(col>=0 && values.slice(1).some(r=>String(r[col]??'').trim()))throw Error('Preserving human input: '+label);
    }
  }
  sheet.getRangeByIndexes(0,0,52,fields.length).values=[fields,...rows.map(r=>fields.map(k=>r[k]))];
  sheet.getUsedRange().format={font:{name:'Arial',size:10},columnWidth:22,rowHeight:80,wrapText:true};
  sheet.getRangeByIndexes(0,0,1,fields.length).format={fill:'#23354A',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:65};
  sheet.getRange('C:C').format.columnWidth=70;
  sheet.freezePanes.freezeRows(1);
}
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'Noun proposals'!D25:N28",include:'values',tableMaxRows:4,tableMaxCols:11,maxChars:2500})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NUM!',options:{useRegex:true,maxResults:5},summary:'Noun CSV error scan'})).ndjson);
for(const [sheetName,,output] of exports){
  const quote=v=>/[",\r\n]/.test(String(v??''))?'"'+String(v??'').replace(/"/g,'""')+'"':String(v??'');
  await fs.writeFile(path.join(dir,output),wb.worksheets.getItem(sheetName).getUsedRange().values.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n');
}
await fs.mkdir('/private/tmp/asi-noun-review',{recursive:true});
const rendered=await wb.render({sheetName:'Noun proposals',range:'A25:B28',scale:1.5,format:'png'});
await fs.writeFile('/private/tmp/asi-noun-review/preview.png',new Uint8Array(await rendered.arrayBuffer()));
console.log('Saved two 51-row CSVs; new reviewer fields remain blank.');
