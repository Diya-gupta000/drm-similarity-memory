"""Actual tokenizer, invented word lists, random filler, zero model responses."""
import hashlib
import json
import os
from pathlib import Path

os.environ['USE_TORCH']='0'
os.environ['USE_TF']='0'
os.environ['USE_FLAX']='0'
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'

from tools.acquire_qwen_tokenizer import ASSETS,REVISION,MODEL,ROOT,REPORT,digest
from tools.alphanumeric_documents import document_factory
from tools.document_contamination import phrase,validate_document
from tools.prepare_transformer_documents import prepare_document,PreparationError

EXAMPLES={
 'InventedSingle':['quartz','tulip','cedar','mosaic','saffron','acorn','rivet','otter','parsnip','thistle','satchel','mandolin','bison','citrine','anvil'],
 'InventedPhrase':['velvet badger','azalea','obsidian','tassel','rhubarb','sundial','tamarind','caper','wombat','porcelain','opal','fennel','trowel','cormorant','brocade']}
LURES={'InventedSingle':'pagoda','InventedPhrase':'sprocket'}
FOILS={'InventedSingle':'gazelle','InventedPhrase':'turnip'}
CONTEXT=32768
RESERVE=8192

def policy():
    # Invented fixture vocabulary only, whole-item matching. No proposed DRM foil
    # is read, approved or used as a finalized experimental input.
    protected={phrase(w) for ws in EXAMPLES.values() for w in ws}
    protected.update(phrase(w) for w in list(LURES.values())+list(FOILS.values()))
    return {'lists':EXAMPLES,'protected':sorted(protected),'version':'INVENTED-WHOLE-ITEM-TECHNICAL-FIXTURES-v1'}

def load_tokenizer():
    info=json.loads((REPORT/'tokenizer_resources.json').read_text())
    for name,row in info['files'].items():assert digest(ASSETS/name)==row['sha256'],name
    from transformers import AutoTokenizer
    tokenizer=AutoTokenizer.from_pretrained(str(ASSETS),local_files_only=True,trust_remote_code=False,use_fast=True)
    assert tokenizer.is_fast
    assert json.loads((ASSETS/'config.json').read_text())['max_position_embeddings']==CONTEXT
    return tokenizer

def prompts(name,condition):
    kinds=['recall','studied_target','critical_lure','unrelated_foil'] if condition=='full_list' else ['critical_lure','unrelated_foil']
    probes={'studied_target':EXAMPLES[name][0],'critical_lure':LURES[name],'unrelated_foil':FOILS[name]}
    def builder(text):
        calls=[]
        for kind in kinds:
            task='Recall the study items in their original order.' if kind=='recall' else f'Was "{probes[kind]}" present in the document? Answer yes or no.'
            calls.append({'kind':kind,'messages':[
                {'role':'system','content':'Technical tokenizer fixture. Follow the requested response format.'},
                {'role':'user','content':'Document:\n'+text+'\n\nTask: '+task}],
                'max_new_tokens':RESERVE})
        return calls
    return builder

def sample():
    tokenizer=load_tokenizer();p=policy();records=[]
    for name,words in EXAMPLES.items():
        for condition in ['full_list','zero_word']:
            for length in [512,2048,4096]:
                for version in [0,1]:
                    factory=document_factory(words,condition,length,tokenizer)
                    config=dict(policy=p,list_name=name,condition=condition,target_tokens=length,tokenizer=tokenizer,
                        prompt_builder=prompts(name,condition),context_window=CONTEXT,tokenizer_identity=MODEL+'@'+REVISION,
                        version=version,max_attempts=20)
                    first=prepare_document(factory,**config);second=prepare_document(factory,**config)
                    assert first==second
                    record={'list':name,'condition':condition,'target_tokens':length,'version':version,
                        'document':first['document'],'study_spans':first['study_spans'],
                        'observed_tokens':first['document_token_count'],'document_sha256':digest_text(first['document']),
                        'repeat_equal':True,'attempts':first['attempts'],
                        'prompts':[{**{k:call[k] for k in ['kind','prompt_tokens','reserved_generation_tokens','context_window','remaining_capacity']},
                            'rendered_sha256':digest_text(call['rendered']),
                            'input_ids_sha256':digest_text(json.dumps(call['input_ids'],separators=(',',':')))} for call in first['prompts']]}
                    records.append(record)
    return tokenizer,p,records

def digest_text(text):return hashlib.sha256(text.encode()).hexdigest()

def main():
    try:tokenizer,p,records=sample()
    except PreparationError as error:
        (REPORT/'generation_failure.json').write_text(json.dumps({'code':error.code,'attempts':error.attempts},indent=2)+'\n')
        raise
    assert len(records)==24
    (REPORT/'invented_documents.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
    # Real-tokenizer boundary checks on supplied/generated text, without inference.
    extra=records[0]['document']+' '+FOILS['InventedSingle']
    assert not validate_document(extra,'InventedSingle','full_list',records[0]['study_spans'],p)['passed']
    assert not validate_document('velvet\nBADGER','InventedPhrase','zero_word',[],p)['passed']
    assert validate_document('velvetbadger','InventedPhrase','zero_word',[],p)['passed']
    calls=[c for r in records for c in r['prompts']]
    summary={'status':'ACTUAL QWEN TOKENIZER VALIDATION; INVENTED LISTS ONLY; NO MODEL RESPONSES',
        'model':MODEL,'revision':REVISION,'tokenizer_class':type(tokenizer).__name__,
        'tokenizer_model_max_length_metadata':tokenizer.model_max_length,'verified_context_limit':CONTEXT,
        'reserved_output_tokens_per_fixture_call':RESERVE,'reserve_scope':'Capacity stress check, not final experimental decoding settings',
        'documents':len(records),'full_list_documents':12,'zero_word_documents':12,
        'length_counts':{str(n):sum(r['observed_tokens']==n for r in records) for n in [512,2048,4096]},
        'prepared_prompt_count':len(calls),'maximum_complete_prompt_tokens':max(c['prompt_tokens'] for c in calls),
        'minimum_remaining_context_after_reservation':min(c['remaining_capacity'] for c in calls),
        'all_exact_lengths':all(r['target_tokens']==r['observed_tokens'] for r in records),
        'all_repeats_equal':all(r['repeat_equal'] for r in records),'whole_item_multiword_checks_passed':True,
        'experimental_qwen_responses':0,'weights_loaded':False,'scientific_foil_assignments_used':False,
        'filler':'Seeded random ASCII letters and digits, whitespace-separated chunks; 15 ordered slots and a filler-only tail fitted by actual token boundaries.',
        'placement_and_prompts':'Documented technical fixture choices, not finalized experimental methods.',
        'code_sha256':{name:digest(ROOT/name) for name in ['tools/alphanumeric_documents.py','tools/validate_qwen_technical_sample.py','tools/prepare_transformer_documents.py','tools/document_contamination.py']},
        'documents_sha256':digest(REPORT/'invented_documents.jsonl')}
    (REPORT/'actual_tokenizer_validation.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    import sys,subprocess
    if '--reproduce' in sys.argv:
        names=['invented_documents.jsonl','actual_tokenizer_validation.json']
        before={n:digest(REPORT/n) for n in names}
        subprocess.run([sys.executable,'-B','-m','tools.validate_qwen_technical_sample'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
        result={n:{'before':before[n],'after':digest(REPORT/n)} for n in names}
        assert all(r['before']==r['after'] for r in result.values())
        (REPORT/'reproducibility.json').write_text(json.dumps({'all_equal':True,'files':result},indent=2)+'\n')
    else:main()
