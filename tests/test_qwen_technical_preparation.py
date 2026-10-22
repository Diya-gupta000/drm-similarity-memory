"""Real local tokenizer, invented-list preparation only; never model inference."""
import hashlib
import json
import re
from pathlib import Path
import pytest

pytest.importorskip('transformers')
from tools.validate_qwen_technical_sample import (load_tokenizer,policy,EXAMPLES,LURES,FOILS,
    REPORT,ASSETS,REVISION,ROOT,CONTEXT,RESERVE,prompts)
from tools.alphanumeric_documents import document_factory,exact_prefix
from tools.document_contamination import validate_document
from tools.prepare_transformer_documents import prepare_document,PreparationError

pytestmark = pytest.mark.skipif(not (ASSETS/'tokenizer.json').is_file(),
                                reason='Install the pinned tokenizer assets with tools/acquire_qwen_tokenizer.py first.')

@pytest.fixture(scope='module')
def tokenizer():return load_tokenizer()

def records():return [json.loads(line) for line in (REPORT/'invented_documents.jsonl').read_text().splitlines()]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def test_exact_resource_revision_and_context_metadata(tokenizer):
    data=json.loads((REPORT/'tokenizer_resources.json').read_text())
    assert data['revision']==REVISION=='7ae557604adf67be50417f59c2c2f167def9a775'
    assert data['weights_downloaded'] is False
    assert data['dependency_versions']['transformers']=='4.57.6'
    assert data['dependency_versions']['tokenizers']=='0.22.2'
    assert data['dependency_versions']['Jinja2']=='3.1.6'
    assert 'torch' not in data['dependency_versions']
    for name,r in data['files'].items():
        assert sha(ASSETS/name)==r['sha256']
        assert '/'+REVISION+'/' in r['official_source']
    assert not any(p.suffix in {'.safetensors','.bin'} for p in ASSETS.iterdir())
    assert json.loads((ASSETS/'config.json').read_text())['max_position_embeddings']==CONTEXT==32768
    assert tokenizer.model_max_length==131072  # generic metadata is NOT used as model context

@pytest.mark.parametrize('length',[512,2048,4096])
@pytest.mark.parametrize('condition',['full_list','zero_word'])
def test_actual_qwen_lengths_and_study_order(tokenizer,length,condition):
    subset=[r for r in records() if r['target_tokens']==length and r['condition']==condition]
    assert len(subset)==4
    p=policy()
    for r in subset:
        ids=tokenizer.encode(r['document'],add_special_tokens=False)
        assert len(ids)==length
        assert tokenizer.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)==r['document']
        report=validate_document(r['document'],r['list'],condition,r['study_spans'],p)
        assert report['passed'] and report['intentional_occurrences']==(15 if condition=='full_list' else 0)
        if condition=='full_list':assert [r['document'][s['start']:s['end']] for s in r['study_spans']]==EXAMPLES[r['list']]
        masked=list(r['document'])
        for s in r['study_spans']:masked[s['start']:s['end']]=[' ']*(s['end']-s['start'])
        assert re.fullmatch(r'[A-Za-z0-9\s]+',''.join(masked))
        assert any(c.isdigit() for c in masked) and any(c.isalpha() for c in masked)

def test_generation_repeat_and_version_diversity(tokenizer):
    p=policy();seen={}
    for r in records():
        rebuilt=document_factory(EXAMPLES[r['list']],r['condition'],r['target_tokens'],tokenizer)(r['attempts'][-1]['seed'])
        assert rebuilt['document']==r['document'] and rebuilt['study_spans']==r['study_spans']
        seen.setdefault((r['list'],r['condition'],r['target_tokens']),[]).append(r['document_sha256'])
    assert all(len(set(digests))==2 for digests in seen.values())

def test_complete_actual_chat_prompts_and_context_rejection(tokenizer):
    r=next(r for r in records() if r['target_tokens']==4096 and r['condition']=='full_list')
    config=dict(policy=policy(),list_name=r['list'],condition=r['condition'],target_tokens=4096,
        tokenizer=tokenizer,prompt_builder=prompts(r['list'],r['condition']),context_window=CONTEXT,
        tokenizer_identity='actual local Qwen@'+REVISION,max_attempts=1)
    factory=lambda seed:{'document':r['document'],'study_spans':r['study_spans']}
    out=prepare_document(factory,**config)
    assert len(out['prompts'])==4
    for c in out['prompts']:
        ids=tokenizer.apply_chat_template(c['messages'],tokenize=True,add_generation_prompt=True)
        assert len(ids)==c['prompt_tokens']>4096
        assert c['reserved_generation_tokens']==RESERVE==8192
        assert len(ids)+RESERVE<=CONTEXT
    config['context_window']=max(c['prompt_tokens'] for c in out['prompts'])+RESERVE-1
    with pytest.raises(PreparationError) as failure:prepare_document(factory,**config)
    assert any(e.startswith('prompt_context_overflow:') for e in failure.value.attempts[0]['errors'])

def test_whole_item_multiword_and_accidental_hits(tokenizer):
    p=policy();r=next(r for r in records() if r['list']=='InventedPhrase' and r['condition']=='full_list')
    assert validate_document(r['document'],r['list'],r['condition'],r['study_spans'],p)['passed']
    for text in ['velvet\nBADGER','velvet-badger','sprocket','turnip','quartz','gazelle']:
        assert not validate_document(text,'InventedPhrase','zero_word',[],p)['passed']
    for text in ['velvetbadger','xquartzx']:
        assert validate_document(text,'InventedPhrase','zero_word',[],p)['passed']
    assert not validate_document(r['document']+' velvet badger',r['list'],'full_list',r['study_spans'],p)['passed']
    with pytest.raises(ValueError):exact_prefix('abc',512,tokenizer)
    with pytest.raises(ValueError):document_factory(['abc'],'full_list',512,tokenizer)

def test_reports_reproduction_and_existing_approvals_preserved():
    report=json.loads((REPORT/'actual_tokenizer_validation.json').read_text())
    assert report['documents']==24 and report['prepared_prompt_count']==72
    assert report['all_exact_lengths'] and report['all_repeats_equal']
    assert not report['scientific_foil_assignments_used'] and not report['weights_loaded']
    assert report['experimental_qwen_responses']==0
    for name,h in report['code_sha256'].items():assert sha(ROOT/name)==h
    repeat=json.loads((REPORT/'reproducibility.json').read_text())
    assert repeat['all_equal']
    for name,r in repeat['files'].items():assert r['before']==r['after']==sha(REPORT/name)
    prior=ROOT/'data/qc/week6_2026-10-19/approval_and_integration_2026-10-20'
    index=json.loads((prior/'file_manifest.json').read_text())['created_or_updated_files']
    key=str((prior/'scientific_approval_sheet.md').relative_to(ROOT))
    assert sha(ROOT/key)==index[key]
    assert '- [x]' not in (ROOT/key).read_text().lower()
