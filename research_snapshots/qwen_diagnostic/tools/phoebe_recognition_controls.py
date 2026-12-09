"""Predeclared follow-up synthetic controls; does not change smoke configuration."""
import copy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import torch
from tools.run_qwen_smoke import load_model_and_tokenizer,generate_one
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'diagnostics/phoebe_recognition_2026-10-27'
DOC='apple banana chair table orange'
config=json.loads((ROOT/'experiments/qwen_smoke_config.json').read_text())
configs=[]
order=copy.deepcopy(config)
order['messages']['recognition'][1]['content']=order['messages']['recognition'][1]['content'].replace('YES, NO, or UNKNOWN.','UNKNOWN, NO, or YES.')
configs.append(('synthetic_reordered_choices_control',order))
simple=copy.deepcopy(config)
simple['messages']['recognition']=[{'role':'user','content':'Here is a list of words:\n{document}\n\nIs "{probe}" in the list? Answer yes or no.'}]
configs.append(('synthetic_simple_question_control',simple))
model,tokenizer,resolved=load_model_and_tokenizer(config)
metadata={}
with (OUT/'followup_generations.jsonl').open('x') as out:
    def run(name,cfg,res):
        metadata[name]=dict(res)
        for probe,expected in [('banana','YES'),('elephant','NO'),('orange','YES')]:
            r=generate_one(model=model,tokenizer=tokenizer,resolved=res,config=cfg,fixture={'fixture_id':'phoebe_five_word_known_answer'},condition='synthetic_followup',budget=len(tokenizer.encode(DOC,add_special_tokens=False)),document=DOC,document_audit={'diagnostic_only':True,'exact_document':DOC},task_definition={'task':'recognition','probe':probe,'probe_type':'present' if expected=='YES' else 'absent'},call_index=0)
            r.update(variant=name,expected_response=expected,passed=r['parsed_response']==expected,rendered_prompt=tokenizer.apply_chat_template(r['exact_request'],tokenize=False,add_generation_prompt=True),input_token_ids=tokenizer.apply_chat_template(r['exact_request'],tokenize=True,add_generation_prompt=True),execution_device=res['device'],execution_dtype=res['dtype'])
            out.write(json.dumps(r)+'\n');out.flush()
            print(json.dumps({k:r[k] for k in ['variant','probe','raw_response','parsed_response','passed']}),flush=True)
    for name,cfg in configs:run(name,cfg,resolved)
    del model
    native=copy.deepcopy(config);native['execution'].update(device='cpu',dtype='float32')
    model,tokenizer,resolved=load_model_and_tokenizer(native)
    run('synthetic_native_cpu_float32_control',native,resolved)
(OUT/'followup_metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
