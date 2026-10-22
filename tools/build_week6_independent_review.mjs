import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const anchor=process.env.ASI_ARTIFACT_MODULE_ANCHOR || path.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json');
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(createRequire(anchor).resolve('@oai/artifact-tool')).href);
const dir=path.resolve('data/qc/week6_2026-10-19/independent_review');
const data=JSON.parse(await fs.readFile(path.join(dir,'review_payload.json'),'utf8'));
const source=JSON.parse(await fs.readFile(path.join(dir,'source_rows.json'),'utf8'));
const wb=Workbook.create();
const mainFields=['DRM list','Critical lure','Original proposed foil','Independent recommendation','Suggested replacement','Proposed next foil','Proposal type','Final approval status','My decision','My explanation','Independent reason','Previous Codex recommendation','Disagreement','Original length difference','Original Zipf difference','Original maximum cosine','Original mean cosine','Original lure Zipf','Original foil Zipf','Replacement length difference','Replacement Zipf difference','Replacement maximum cosine','Replacement mean cosine','Replacement Zipf','Replacement reason','Remaining concern','All 15 studied words (published order)'];
const alternatives=data.replacement_options.map(r=>({
  'DRM list':r.list,'Alternative':r.candidate,'Status':r.status,'Approval status':r.approval_status,
  'Numerical rank':r.numerical_rank,'Lure length':r.lure_length,'Alternative length':r.candidate_length,
  'Length difference':r.length_gap,'Lure Zipf':r.lure_zipf,'Alternative Zipf':r.candidate_zipf,
  'Zipf difference':r.zipf_gap,'Maximum cosine':r.max_cosine,'Mean cosine':r.mean_cosine,
  'Closest reference':r.closest_reference,'Explanation':r.desk_reason,'Concerns to review':r.desk_concerns,
  'All 16 cosines (JSON)':JSON.stringify(r.all_16_cosines),'My decision':'','My explanation':''
}));
const sheets=[['51-list review',data.updated_inventory,mainFields],['Replacement options',alternatives,Object.keys(alternatives[0])],['Disagreements',data.disagreements,Object.keys(data.disagreements[0])],['Independent source',source,Object.keys(source[0])]];
const headers={};
for(const [name,rows,fields] of sheets) {
  const sh=wb.worksheets.add(name);headers[name]=fields;
  const values=[fields,...rows.map(r=>fields.map(k=>r[k]??''))];
  const range=sh.getRangeByIndexes(0,0,values.length,fields.length);
  range.values=values;
  range.format.font={name:'Arial',size:10};
  range.format.columnWidth=19;
  range.format.wrapText=true;
  range.format.verticalAlignment='center';
  sh.getRangeByIndexes(0,0,1,fields.length).format={fill:'#21364C',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:55};
  sh.getRangeByIndexes(1,0,rows.length,fields.length).format.rowHeight=90;
  sh.getRange('A:A').format.columnWidth=16;
  sh.getRange('B:C').format.columnWidth=18;
  sh.freezePanes.freezeRows(1);sh.freezePanes.freezeColumns(name==='51-list review'?3:1);
  sh.showGridLines=false;
  for(let col=0;col<fields.length;col++) {
    const label=fields[col];
    const body=sh.getRangeByIndexes(1,col,rows.length,1);
    if(/reason|explanation|concern|studied|cosines \(JSON\)/i.test(label))body.format.columnWidth=52;
    if(/Zipf|cosine/i.test(label)&&!/JSON/.test(label))body.setNumberFormat('0.000000');
    if(label==='My decision'||label==='My explanation')body.format.fill='#FFF1C6';
    if(label==='Independent recommendation') {
      for(const [text,fill] of [['REJECT','#FBE1DD'],['NEEDS REVIEW','#FFF1C6']])
        body.conditionalFormats.add('containsText',{text,format:{fill}});
    }
  }
}
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'51-list review'!A1:I5",include:'values',tableMaxRows:5,tableMaxCols:9,maxChars:2500})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:5},summary:'Final data export error scan'})).ndjson);
for(const [sheetName,range] of [['51-list review','A1:H5'],['Replacement options','A1:G5'],['Disagreements','A1:E5'],['Independent source','A1:E5']]) {
  const image=await wb.render({sheetName,range,scale:1,format:'png'});
  await fs.writeFile('/private/tmp/asi-independent-authoring/'+sheetName.replaceAll(' ','_')+'.png',new Uint8Array(await image.arrayBuffer()));
}
const xlsx=await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(path.join(dir,'updated_51_foil_review.xlsx'));
const quote=v=>{const t=v==null?'':String(v);return /[",\r\n]/.test(t)?'"'+t.replace(/"/g,'""')+'"':t;};
const matrix=wb.worksheets.getItem('51-list review').getUsedRange().values;
await fs.writeFile(path.join(dir,'updated_51_foil_review.csv'),matrix.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n');
console.log(JSON.stringify({updated_rows:data.updated_inventory.length,replacement_options:alternatives.length,disagreements:data.disagreements.length,source_rows:source.length}));
