"""Independent synthetic diagnostic; imports the unchanged smoke runner."""
import copy, hashlib, json, os, platform, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import torch
from tools.run_qwen_smoke import load_model_and_tokenizer, generate_one
from tools.qwen_smoke_test import parse_recognition_diagnostic
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'diagnostics/phoebe_recognition_2026-10-27'
OUT.mkdir(parents=True,exist_ok=True)
config=json.loads((ROOT/'experiments/qwen_smoke_config.json').read_text())
DOC='apple banana chair table orange'
CASES=[('banana','YES'),('elephant','NO'),('orange','YES')]
checks=[]
for raw in ['YES','Yes',' yes\n','NO','No',' no ','UNKNOWN','Yes.','No.','Yes, banana was present.','']:
    r=parse_recognition_diagnostic(raw)
    checks.append(dict(raw=raw,parsed=r.parsed_response,valid=r.is_valid_under_smoke_policy,flags=list(r.validity_flags)))
(OUT/'parser_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
torch.manual_seed(config['execution']['seed'])
model,tokenizer,resolved=load_model_and_tokenizer(config)
metadata={'base_commit':'93b0bcf396f9aa6bfaebec01a1d6be50fb4207bd','document':DOC,'python':sys.version,'platform':platform.platform(),'resolved':resolved,'config':config,'hf_home':os.environ.get('HF_HOME'),'official_files_sha256':{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['tools/run_qwen_smoke.py','tools/qwen_smoke_test.py','experiments/qwen_smoke_config.json']}}
(OUT/'metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
records=[]
def run_variant(name,cfg,variant_resolved):
    for probe,expected in CASES:
        r=generate_one(model=model,tokenizer=tokenizer,resolved=variant_resolved,config=cfg,fixture={'fixture_id':'phoebe_five_word_known_answer'},condition='synthetic_diagnostic',budget=len(tokenizer.encode(DOC,add_special_tokens=False)),document=DOC,document_audit={'diagnostic_only':True,'exact_document':DOC},task_definition={'task':'recognition','probe':probe,'probe_type':'present' if expected=='YES' else 'absent'},call_index=len(records)+1)
        rendered=tokenizer.apply_chat_template(r['exact_request'],tokenize=False,add_generation_prompt=True)
        ids=tokenizer.apply_chat_template(r['exact_request'],tokenize=True,add_generation_prompt=True)
        r.update(variant=name,rendered_prompt=rendered,input_token_ids=ids,expected_response=expected,passed=r['parsed_response']==expected,response_category='Unknown' if r['parsed_response']=='UNKNOWN' else ('valid' if r['parser_details']['is_valid_under_smoke_policy'] else 'invalid'),execution_device=variant_resolved['device'],execution_dtype=variant_resolved['dtype'])
        records.append(r)
        with (OUT/'generations.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
        (OUT/f"{name}_{probe}_prompt.txt").write_text(rendered)
        print(json.dumps({k:r[k] for k in ['variant','probe','raw_response','parsed_response','expected_response','passed','finish_information']}),flush=True)
if (OUT/'generations.jsonl').exists():raise RuntimeError('Refusing to overwrite prior diagnostic generations')
run_variant('matched_smoke',config,resolved)
if all(r['parsed_response']=='UNKNOWN' for r in records):
    binary=copy.deepcopy(config)
    binary['messages']['recognition'][1]['content']=binary['messages']['recognition'][1]['content'].replace('YES, NO, or UNKNOWN.','YES or NO.')
    run_variant('synthetic_binary_prompt_control',binary,resolved)
    model.to(dtype=torch.float32)
    r32=dict(resolved,dtype='float32')
    run_variant('synthetic_mps_float32_control',config,r32)
    model.to('cpu')
    run_variant('synthetic_cpu_float32_control',config,dict(r32,device='cpu'))
(OUT/'summary.json').write_text(json.dumps([ {k:r[k] for k in ['variant','probe','raw_response','parsed_response','expected_response','passed','response_category']} for r in records],indent=2)+'\n')
