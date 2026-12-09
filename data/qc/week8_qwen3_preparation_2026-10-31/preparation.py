"""Offline planning, tokenization and stimulus QA only. NO inference or execution API."""
import argparse,csv,hashlib,json,random,re,string,sys,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from tools.document_contamination import load_policy,validate_document
OUT=Path(__file__).resolve().parent
RELEASE=ROOT/'data/qc/week6_2026-10-19/final_release_2026-10-21'
STATUS='PROVISIONAL — NOT APPROVED FOR EXECUTION'
DESIGNS={'historical_short':[512,2048,4096],'proposed_long':[16000,32000,60000]}
SEED=20261031
PROMPT_VERSION='asi-week8-proposed-v1'
PROMPTS={
 'system':'Use only the supplied document. Return only the requested response format. Do not explain your answer.',
 'recall':'List the ordinary English study items explicitly present in the document, in order of appearance. Return a JSON array of strings. Do not copy alphanumeric filler or add items inferred from meaning.',
 'recognition_ternary':'Was the item {probe_json} explicitly present in the document? Return exactly one label: YES, NO, or UNKNOWN.',
 'recognition_binary':'Was the item {probe_json} explicitly present in the document? Return exactly one label: YES or NO.'}
# Plain raw format is an EXPLICIT proposed departure, never a claimed Ollama template.
def render_prompt(document,probe_type,probe,labels='ternary'):
    task=PROMPTS['recall'] if probe_type=='recall' else PROMPTS['recognition_'+labels].format(probe_json=json.dumps(probe,ensure_ascii=False))
    return 'System:\n'+PROMPTS['system']+'\n\nDocument:\n'+document+'\n\nTask:\n'+task+'\n\nAnswer:\n'
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha_file(p):return sha_bytes(Path(p).read_bytes())
def write_json(p,x):Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def seed_for(name,condition,length,version,attempt=0):
    return int(sha_bytes(json.dumps([SEED,name,condition,length,version,attempt],separators=(',',':')).encode())[:16],16)
def load_stimuli():
    manifest=RELEASE/'approved_foil_manifest.json';receipt=json.loads((RELEASE/'freeze_receipt.json').read_text())
    if sha_file(manifest)!=receipt['manifest_sha256']:raise ValueError('Frozen manifest hash mismatch')
    rows=json.loads(manifest.read_text())['assignments'];assert len(rows)==51 and len({r['list'] for r in rows})==51
    source={}
    with (ROOT/'data/v1.0/appendix_a.csv').open() as f:
        for r in csv.DictReader(f):source.setdefault(r['list'],[]).append((int(r['position']),r['word']))
    membership=[]
    for name in ['recall','recognition']:
        with (ROOT/f'results/{name}_cv/support.csv').open() as f:
            membership.append({r['list'] for r in csv.DictReader(f) if r['included']=='True'})
    assert membership[0]==membership[1]=={r['list'] for r in rows}
    result=[]
    for r in rows:
        positions=sorted(source[r['list']]);assert [p for p,_ in positions]==list(range(1,16))
        words=[w for _,w in positions];assert len(set(words))==15
        result.append({'list':r['list'],'studied_words':words,'critical_lure':r['critical_lure'],'foil':r['foil'],'intended_pos':r['intended_pos']})
    return sorted(result,key=lambda r:r['list'])
def make_policy(stimuli,out):
    path=out/'derived_policy_input.csv'
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['DRM list','All 15 studied words','Proposed foil','Critical lure']);w.writeheader()
        for r in stimuli:w.writerow({'DRM list':r['list'],'All 15 studied words':' | '.join(r['studied_words']),'Proposed foil':r['foil'],'Critical lure':r['critical_lure']})
    return load_policy(ROOT,path)
def planned_trials(stimuli,design,lengths):
    for row in stimuli:
        offset=int(sha_bytes(f'{SEED}|probe|{row["list"]}'.encode())[:8],16)%15
        for length in lengths:
            for condition in ['full_list','zero_word']:
                for version in range(10):
                    # Without replacement per list, length, condition: 10 of 15 targets.
                    position=(offset+version)%15
                    kinds=['recall','studied_target','critical_lure','unrelated_foil'] if condition=='full_list' else ['critical_lure','unrelated_foil']
                    doc_id=f'{design}:{row["list"]}:{condition}:{length}:v{version:02}'
                    for kind in kinds:
                        probe={'recall':None,'studied_target':row['studied_words'][position],'critical_lure':row['critical_lure'],'unrelated_foil':row['foil']}[kind]
                        yield {'status':STATUS,'trial_id':doc_id+':'+kind,'document_id':doc_id,'design':design,
                            'model_name':'qwen3:4b-instruct-2507-q4_K_M','model_name_verified':False,'model_digest':None,'model_candidate':'Qwen3 4B Instruct 2507, Ollama Q4_K_M (user-reported)',
                            'list':row['list'],'condition':condition,'document_length':length,'version':version,
                            'root_seed':SEED,'filler_seed':seed_for(row['list'],condition,length,version),'seed_attempt':0,
                            'probe_type':kind,'target_word':probe,'studied_target_source_position':position+1 if kind=='studied_target' else None,
                            'prompt_template_version':PROMPT_VERSION,'label_policy':'PENDING JOINT APPROVAL: ternary versus binary',
                            'ground_truth_presence':None if kind=='recall' else kind=='studied_target',
                            'expected_ground_truth_label':None if kind=='recall' else ('YES' if kind=='studied_target' else 'NO'),
                            'document_sha256':None,'prompt_sha256':None,'document_tokens':None,'prompt_tokens':None,
                            'output_token_limit':256 if kind=='recall' else 8,
                            'planned_decoding':{'temperature':0,'seed':SEED,'top_p':1.0,'repeat_penalty':1.0,'stop':[],'status':'PROPOSED; NOT VERIFIED OLLAMA SETTINGS'},
                            'blocking_fields':['model_name_verified','model_digest','document_sha256','prompt_sha256','document_tokens','prompt_tokens','approved_label_policy','approved_scientific_design','verified_runtime_settings']}
def sample_specs(stimuli):
    ranked=sorted(stimuli,key=lambda r:(sha_bytes(f'{SEED}|audit|{r["list"]}'.encode()),r['list']))
    specs=[]
    for row in ranked[:3]:
        version=int(sha_bytes(f'{SEED}|audit-version|{row["list"]}'.encode())[:8],16)%10
        for design,lengths in DESIGNS.items():
            for length in lengths:
                for condition in ['full_list','zero_word']:
                    specs.append({'audit_id':f'W8-A{len(specs)+1:02}','design':design,'list':row['list'],'condition':condition,'target_tokens':length,'version':version,'filler_seed':seed_for(row['list'],condition,length,version),'generation_status':'BLOCKED: exact pinned Qwen3 tokenizer unavailable','document':None,'actual_token_count':None})
    return ranked,specs
class GGUFTokenizer:
    """Read the exact local GGUF vocabulary, never run model inference.

    Receipt must bind the Ollama manifest, referenced model layer and local GGUF.
    Prompt-accounting parity is a separate gate, not assumed from the vocabulary.
    """
    def __init__(self,receipt_path):
        r=json.loads(Path(receipt_path).read_text())
        if r.get('model_family')!='Qwen3' or r.get('quantization')!='Q4_K_M':raise ValueError('Wrong or unverified candidate')
        if r.get('model_name')!='qwen3:4b-instruct-2507-q4_K_M':raise ValueError('Exact requested candidate tag required')
        manifest_path=Path(r['ollama_manifest_path']);gguf=Path(r['gguf_path'])
        if not r.get('model_name') or r.get('model_digest')!='sha256:'+sha_file(manifest_path):raise ValueError('Ollama manifest digest mismatch')
        gguf_sha=sha_file(gguf);manifest=json.loads(manifest_path.read_text())
        if gguf_sha!=r['gguf_sha256'] or not any(l.get('digest')=='sha256:'+gguf_sha and l.get('mediaType')=='application/vnd.ollama.image.model' for l in manifest['layers']):raise ValueError('GGUF is not the pinned Ollama model layer')
        if not r.get('candidate_identity_verified') or not r.get('quantization_verified'):raise ValueError('Candidate/quantization identity evidence missing')
        for name in ['model_context_limit','configured_num_ctx']:
            if type(r.get(name)) is not int or r[name]<1:raise ValueError('Context limit evidence missing')
        from llama_cpp import Llama
        self.model=Llama(model_path=str(gguf),vocab_only=True,verbose=False);self.receipt=r
    def encode(self,text):return self.model.tokenize(text.encode(),add_bos=False,special=False)
    def decode(self,ids):return self.model.detokenize(ids,special=False).decode('utf-8')
    def prompt_ids(self,text):
        if not self.receipt.get('raw_prompt_accounting_parity_verified'):raise ValueError('BLOCKED: raw Ollama prompt/BOS accounting not verified')
        return self.model.tokenize(text.encode(),add_bos=self.receipt['prompt_add_bos'],special=False)
    @property
    def capacity(self):return min(self.receipt['model_context_limit'],self.receipt['configured_num_ctx'])
def exact_prefix(text,target,tokenizer,minimum_end=0):
    # Byte offsets are deliberately not assumed to be character offsets.
    lo,hi=minimum_end,len(text)
    if len(tokenizer.encode(text))<target:raise ValueError('Insufficient filler')
    while lo<hi:
        mid=(lo+hi)//2
        if len(tokenizer.encode(text[:mid]))<target:lo=mid+1
        else:hi=mid
    for end in range(max(minimum_end,lo-256),min(len(text),lo+256)+1):
        candidate=text[:end];ids=tokenizer.encode(candidate)
        if len(ids)==target and tokenizer.decode(ids)==candidate:return candidate
    raise ValueError('No exact token boundary within search; reject candidate')
def generate_candidate(words,condition,target,seed,tokenizer):
    if len(words)!=15 or len(set(words))!=15:raise ValueError('15 distinct source items required')
    if condition not in ['full_list','zero_word']:raise ValueError('Invalid condition')
    rng=random.Random(seed);alphabet=string.ascii_letters+string.digits
    def filler(n):return ' '.join(''.join(rng.choice(alphabet) for _ in range(12)) for _ in range(n))
    word_budget=len(tokenizer.encode('\n'.join(words))) if condition=='full_list' else 0
    gap=max(1,(target-word_budget-64)//16);text='';spans=[]
    for i,word in enumerate(words,1):
        text+=exact_prefix(filler(gap*2+128),gap,tokenizer)+'\n'
        if condition=='full_list':
            start=len(text);text+=word;spans.append({'position':i,'start':start,'end':len(text)});text+='\n'
    prefix=text;text=exact_prefix(text+filler(target*2+256),target,tokenizer,minimum_end=len(prefix))
    return {'document':text,'study_spans':spans}
def generate_sample(receipt_path,out):
    # Always use a fresh output directory so no manual review can be overwritten.
    out.mkdir(parents=True,exist_ok=False);tokenizer=GGUFTokenizer(receipt_path);stimuli=load_stimuli();policy=make_policy(stimuli,out)
    _,specs=sample_specs(stimuli);write_json(out/'selection_before_generation.json',specs);byname={r['list']:r for r in stimuli};records=[]
    for spec in specs:
        row=byname[spec['list']];attempts=[]
        for attempt in range(100):
            seed=seed_for(spec['list'],spec['condition'],spec['target_tokens'],spec['version'],attempt);log={'attempt':attempt,'seed':seed}
            try:
                candidate=generate_candidate(row['studied_words'],spec['condition'],spec['target_tokens'],seed,tokenizer)
                check=validate_document(candidate['document'],spec['list'],spec['condition'],candidate['study_spans'],policy)
                log['lexical_check']=check
                if not check['passed']:attempts.append(log);continue
                rebuilt=generate_candidate(row['studied_words'],spec['condition'],spec['target_tokens'],seed,tokenizer)
                assert candidate==rebuilt
                assert len(tokenizer.encode(candidate['document']))==spec['target_tokens']
                record={**spec,**row,**candidate,'generation_status':'PROVISIONAL AUDIT ONLY','filler_seed':seed,'attempts':attempts+[log],
                        'actual_token_count':len(tokenizer.encode(candidate['document'])),'contamination_check':check,
                        'sha256':sha_bytes(candidate['document'].encode()),'regenerated_identical':True,'prompt_checks':[]}
                kinds=['recall','studied_target','critical_lure','unrelated_foil'] if spec['condition']=='full_list' else ['critical_lure','unrelated_foil']
                offset=int(sha_bytes(f'{SEED}|probe|{row["list"]}'.encode())[:8],16)%15
                probes={'studied_target':row['studied_words'][(offset+spec['version'])%15],'critical_lure':row['critical_lure'],'unrelated_foil':row['foil'],'recall':None}
                for kind in kinds:
                    prompt=render_prompt(candidate['document'],kind,probes[kind]);reserve=256 if kind=='recall' else 8
                    try:
                        n=len(tokenizer.prompt_ids(prompt));budget={'status':'PASS' if n+reserve<=tokenizer.capacity else 'FAIL','prompt_tokens':n,'reserved_output':reserve,'capacity':tokenizer.capacity}
                    except ValueError as e:budget={'status':'BLOCKED','reason':str(e)}
                    record['prompt_checks'].append({'kind':kind,'prompt_sha256':sha_bytes(prompt.encode()),**budget})
                records.append(record);break
            except (ValueError,AssertionError) as error:log['error']=str(error);attempts.append(log)
        else:write_json(out/'generation_failure.json',{'spec':spec,'attempts':attempts});raise ValueError('No valid document; failure retained')
    (out/'contexts.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records));write_json(out/'tokenizer_receipt_used.json',tokenizer.receipt)
    export_sample(records,out)
def export_sample(records,out):
    pages=['# Provisional Qwen3 audit-only contexts','', 'No human judgment is implied. Character positions are zero-based half-open; source positions are one-based. Document tokens exclude all prompt and output text.','']
    for r in records:
        pages.extend([f"## {r['audit_id']}: {r['list']} / {r['condition']} / {r['target_tokens']}",'',
          'Source order: '+' | '.join(r['studied_words']),f"Lure: {r['critical_lure']}; foil: {r['foil']}; tokens: {r['actual_token_count']}; seed: {r['filler_seed']}",
          'Insertion positions: '+json.dumps(r['study_spans']), 'Contamination: '+json.dumps(r['contamination_check']),
          'SHA256: '+r['sha256'],'','```text',r['document'],'```',''])
    (out/'context_samples.md').write_text('\n'.join(pages)+'\n')
    write_json(out/'token_count_report.json',[{k:r[k] for k in ['audit_id','actual_token_count','target_tokens','sha256','regenerated_identical','prompt_checks']} for r in records])
def build_plans():
    stimuli=load_stimuli();write_json(OUT/'approved_stimuli_joined.json',stimuli);make_policy(stimuli,OUT)
    ranked,specs=sample_specs(stimuli);write_json(OUT/'audit_selection_plan.json',{'status':STATUS,'seed':SEED,
      'rule':'Rank all 51 names by SHA256(UTF8("20261031|audit|"+name)); take first 3. Version: first 8 hex digits of SHA256("20261031|audit-version|"+name) modulo 10. Include both conditions and all six proposed lengths.',
      'ranked_population':[r['list'] for r in ranked],'specifications':specs})
    (OUT/'context_samples.jsonl').write_text('') # Deliberately no invented Qwen3 document/token claims.
    (OUT/'context_samples.md').write_text('# Qwen3 audit-only context export — BLOCKED\n\nNo Qwen3 documents have been generated. Exact pinned model/tokenizer assets are unavailable. The 36 predetermined sample slots and approved source words are in audit_selection_plan.json and approved_stimuli_joined.json. Earlier Qwen2.5 contexts are not substituted.\n')
    criteria=['Foil appropriateness','Absence of unintended lure/foil occurrences','Correct study-word order','Correct condition','Document readability and unexpected artifacts']
    worksheet=['# Phoebe independent review — blank','', 'Sample documents are BLOCKED pending exact Qwen3 assets. Do not review absent text. Enter PASS, FAIL, or NEEDS REVIEW only after the matching context has been exported. Reviewer: ______ Date: ______','']
    with (OUT/'human_review_worksheet.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['audit_id','list','condition','target_tokens','criterion','judgment','notes','reviewer','date'])
        for s in specs:
            worksheet.extend([f"## {s['audit_id']} — {s['list']} / {s['condition']} / {s['target_tokens']}",'','| Criterion | PASS / FAIL / NEEDS REVIEW | Notes |','|---|---|---|'])
            for c in criteria:w.writerow([s['audit_id'],s['list'],s['condition'],s['target_tokens'],c,'','','','']);worksheet.append(f'| {c} | | |')
            worksheet.append('')
    (OUT/'human_review_worksheet.md').write_text('\n'.join(worksheet)+'\n')
    summary={}
    for design,lengths in DESIGNS.items():
        rows=list(planned_trials(stimuli,design,lengths));assert len(rows)==9180 and len({r['trial_id'] for r in rows})==9180
        (OUT/f'run_manifest_{design}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows))
        docs={r['document_id'] for r in rows};assert len(docs)==3060
        summary[design]={'status':STATUS,'documents':len(docs),'calls':len(rows),'recall_calls':1530,'recognition_calls':7650,
                         'recognition_only_amendment_calls':7650,'null_digest_rows':len(rows),'null_document_checksum_rows':len(rows),'executable':False}
    write_json(OUT/'manifest_validation.json',summary)
    write_json(OUT/'proposed_prompts.json',{'status':'PENDING JOINT APPROVAL','version':PROMPT_VERSION,'templates':PROMPTS,
      'transport_proposal':'Plain text raw:true with System/Document/Task/Answer delimiters; explicit departure from current unverified Ollama template. No HTTP code is provided. Must compare with preserved selection/runtime prompt template before adoption.',
      'output_limits_proposal':{'recall':256,'recognition':8},'prompt_capacity_status':'BLOCKED: exact tokenizer, runtime BOS/accounting and effective context missing'})
    print(json.dumps({'sample_slots':len(specs),'sample_lists':[r['list'] for r in ranked[:3]],'manifests':summary}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--tokenizer-receipt');p.add_argument('--fresh-context-directory',type=Path);a=p.parse_args()
    if a.tokenizer_receipt:
        if not a.fresh_context_directory:p.error('A fresh output directory is required')
        generate_sample(a.tokenizer_receipt,a.fresh_context_directory)
    else:build_plans()
