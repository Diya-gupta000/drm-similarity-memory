import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
const anchor=process.env.ASI_ARTIFACT_MODULE_ANCHOR || path.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json');
const { Workbook }=await import(pathToFileURL(createRequire(anchor).resolve('@oai/artifact-tool')).href);

const directory=path.resolve(process.argv[2] || 'data/qc/week6_2026-10-19/final_human_review/approval_worksheet');
const data=JSON.parse(await fs.readFile(path.join(directory,'approval_data.json'),'utf8'));
const notes=JSON.parse(await fs.readFile(path.join(directory,'alternative_lexical_notes.json'),'utf8'));
for (const row of data.alternatives) {
  const word=row['Alternative candidate'];
  const targeted=notes.pair_notes[row['DRM list']]?.[word];
  row['Lexical concerns']=[notes.word_notes[word],targeted].filter(Boolean).join(' ') || 'Surface spelling appears ordinary. No targeted name or association concern identified; review all senses, grammar, original words and filler before approval.';
}
for (const name of data.summary.no_eligible_alternatives) {
  const current=data.worksheet.find(r=>r['DRM list']===name);
  const row=Object.fromEntries(Object.keys(data.alternatives[0]).map(k=>[k,'']));
  Object.assign(row,{'DRM list':name,'Critical lure':current['Critical lure'],'Current proposed foil':current['Proposed foil'],'Current recommendation':current['Automatic recommendation'],'Eligible alternative count':0,'Lexical concerns':'No eligible replacement after reserving all 51 currently proposed foil words. Rules unchanged.','Global assignment':'NO ELIGIBLE REPLACEMENT','Status':'PROPOSED SEARCH; NO ELIGIBLE REPLACEMENT','Approval status':'NOT APPROVED'});
  data.alternatives.push(row);
}
data.alternatives.sort((a,b)=>a['DRM list'].localeCompare(b['DRM list'],'en') || Number(a['Alternative rank'])-Number(b['Alternative rank']));
const wb=Workbook.create();
const outputs=[['Approval','approval_51_zipf080.csv',data.worksheet],['Alternatives','alternatives_zipf080.csv',data.alternatives],['Rejections','seven_rejection_flags.csv',data.rejections]];
for (const [,file] of outputs) {
  const existing=await fs.readFile(path.join(directory,file),'utf8').catch(error=>{if(error.code==='ENOENT')return null;throw error;});
  if (!existing) continue;
  const check=await Workbook.fromCSV(existing,{sheetName:'Existing'});
  const values=check.worksheets.getItemAt(0).getUsedRange().values;
  for(const label of ['My decision','My explanation']) {
    const col=values[0].indexOf(label);
    if(col>=0 && values.slice(1).some(row=>row[col]!=null && String(row[col]).trim()!=='')) {
      throw new Error('Preserving human input: '+file+' contains '+label+'. Save reviewed work separately before regeneration.');
    }
  }
}
for (const [name,file,rows] of outputs) {
  const sheet=wb.worksheets.add(name);
  const fields=Object.keys(rows[0]);
  const values=[fields,...rows.map(row=>fields.map(k=>row[k]??''))];
  const range=sheet.getRangeByIndexes(0,0,values.length,fields.length);
  range.values=values;
  range.format.font={name:'Arial',size:10};
  range.format.columnWidth=18;
  sheet.getRangeByIndexes(0,0,1,fields.length).format={fill:'#23354A',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:45};
  sheet.showGridLines=false;
  sheet.freezePanes.freezeRows(1);
  sheet.getRange('A1:D1').format.columnWidth=22;
  sheet.getRangeByIndexes(1,0,rows.length,fields.length).format.rowHeight=26;
  // CSV has no styles or native workbook features. Serialize only the documented
  // typed cell values after Artifact Tool authoring/inspection, preserving blanks.
}
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Approval!A1:G5',include:'values',tableMaxRows:5,tableMaxCols:7,maxChars:1800})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:5},summary:'CSV authoring error scan'})).ndjson);
const preview=await wb.render({sheetName:'Approval',range:'A1:D10',scale:1.5,format:'png'});
await fs.writeFile('/private/tmp/asi-approval-authoring/approval_preview.png',new Uint8Array(await preview.arrayBuffer()));
for(const [sheetName,range] of [['Alternatives','A1:F7'],['Rejections','A1:B8']]) {
  const rendered=await wb.render({sheetName,range,scale:1,format:'png'});
  await fs.writeFile('/private/tmp/asi-approval-authoring/'+sheetName.toLowerCase()+'_preview.png',new Uint8Array(await rendered.arrayBuffer()));
}
const quote=value=>{
  const text=value==null?'':String(value);
  return /[",\r\n]/.test(text)?'"'+text.replace(/"/g,'""')+'"':text;
};
for (const [name,file] of outputs) {
  const matrix=wb.worksheets.getItem(name).getUsedRange().values;
  const text=matrix.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
  await fs.writeFile(path.join(directory,file),text);
  console.log(file+': '+(matrix.length-1)+' records');
}
