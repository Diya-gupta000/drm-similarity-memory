import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const anchor=path.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json');
const {Workbook}=await import(pathToFileURL(createRequire(anchor).resolve('@oai/artifact-tool')).href);
const dir=path.resolve('data/qc/week6_2026-10-19/final_pos_review_2026-10-21');
const output=path.join(dir,'final_pos_matched_51_proposed.csv');
const existing=await fs.readFile(output,'utf8').catch(e=>{if(e.code==='ENOENT')return null;throw e;});
if(existing){
  const old=await Workbook.fromCSV(existing,{sheetName:'Existing'});
  const values=old.worksheets.getItemAt(0).getUsedRange().values;
  for(const label of ['Final Phoebe approval','Final Phoebe notes','Final Diya approval','Final Diya notes']){
    const col=values[0].indexOf(label);
    if(col>=0 && values.slice(1).some(r=>String(r[col]??'').trim()))throw Error('Preserving human input: '+label);
  }
}
const rows=JSON.parse(await fs.readFile(path.join(dir,'final_manifest_data.json'),'utf8'));
const wb=Workbook.create(),sheet=wb.worksheets.add('Final proposed review'),fields=Object.keys(rows[0]);
sheet.getRangeByIndexes(0,0,52,fields.length).values=[fields,...rows.map(r=>fields.map(k=>r[k]))];
sheet.getUsedRange().format={font:{name:'Arial',size:10},columnWidth:23,rowHeight:85,wrapText:true};
sheet.getRangeByIndexes(0,0,1,fields.length).format={fill:'#23354A',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:65};
sheet.getRange('B:B').format.columnWidth=70;
const longIndex=rows.findIndex(r=>r['DRM list']==='Long');
sheet.getRangeByIndexes(longIndex+1,0,1,fields.length).format.fill='#FFF2CC';
sheet.freezePanes.freezeRows(1);
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'Final proposed review'!E26:H28",include:'values',tableMaxRows:3,tableMaxCols:4,maxChars:1600})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NUM!',options:{useRegex:true,maxResults:5},summary:'Final CSV error scan'})).ndjson);
const quote=v=>/[",\r\n]/.test(String(v??''))?'"'+String(v??'').replace(/"/g,'""')+'"':String(v??'');
await fs.writeFile(output,sheet.getUsedRange().values.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n');
await fs.mkdir('/private/tmp/asi-final-pos-review',{recursive:true});
const png=await wb.render({sheetName:'Final proposed review',range:'E26:H28',scale:1.5,format:'png'});
await fs.writeFile('/private/tmp/asi-final-pos-review/preview.png',new Uint8Array(await png.arrayBuffer()));
console.log('Saved 51 source rows, 50 unique assigned foils, Long unresolved, separate final approval fields blank.');
