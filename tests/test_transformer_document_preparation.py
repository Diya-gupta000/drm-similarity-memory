"""Mock-tokenizer integration only: never evidence of actual Qwen lengths."""
import copy
import json
from pathlib import Path
import pytest
from experiments.transformer_comparison import prepare_documents
from tools.prepare_transformer_documents import prepare_document,PreparationError
from tools.document_contamination import load_policy,assemble
from tools.propose_week6_foils import ROOT,OUT

class CharacterTokenizer:
    """Deliberate test double; each Unicode code point is ONE FAKE token."""
    def encode(self,text,*,add_special_tokens):
        assert add_special_tokens is False
        return list(map(ord,text))
    def decode(self,ids,*,skip_special_tokens,clean_up_tokenization_spaces):
        assert not skip_special_tokens and not clean_up_tokenization_spaces
        return ''.join(map(chr,ids))
    def apply_chat_template(self,messages,*,tokenize,add_generation_prompt):
        assert add_generation_prompt is True
        rendered=''.join('@'+m['role']+':\n'+m['content']+'\n' for m in messages)+'@assistant:'
        return list(map(ord,rendered)) if tokenize else rendered

def get_policy():return load_policy(ROOT,OUT/'provisional_51_2026-10-20/foil_manifest_51.csv')

def fixture_record(policy,name,condition,length):
    parts=[{'text':'zqxv ; '}]
    if condition=='full_list':
        for i,w in enumerate(policy['lists'][name],1):parts.extend([{'text':w,'position':i},{'text':' ; zqxv ; '}])
    text,spans=assemble(parts)
    assert len(text)<=length
    return {'document':text+'z'*(length-len(text)),'study_spans':spans}

def fixture_prompts(condition):
    kinds=['recall','studied_target','critical_lure','unrelated_foil'] if condition=='full_list' else ['critical_lure','unrelated_foil']
    return lambda text:[{'kind':kind,'messages':[{'role':'user','content':'[fixture]\n'+text+'\n?'}],'max_new_tokens':16} for kind in kinds]

def run(policy=None,name='Long',condition='full_list',length=512,**changes):
    policy=policy or get_policy()
    kwargs={'policy':policy,'list_name':name,'condition':condition,'target_tokens':length,
        'tokenizer':CharacterTokenizer(),'prompt_builder':fixture_prompts(condition),'context_window':8192,
        'tokenizer_identity':'MOCK CHARACTER TOKENIZER; NOT QWEN','max_attempts':2}
    factory=lambda seed:fixture_record(policy,name,condition,length)
    factory=changes.pop('factory',factory);kwargs.update(changes)
    return prepare_document(factory,**kwargs)

@pytest.mark.parametrize('name',['Long','Man','Slow'])
@pytest.mark.parametrize('condition',['full_list','zero_word'])
@pytest.mark.parametrize('length',[512,2048,4096])
def test_mock_length_order_prompt_budgets_and_repeat(name,condition,length):
    policy=get_policy();a=run(policy,name,condition,length);b=run(policy,name,condition,length)
    assert a==b and a['document_token_count']==length
    assert len(a['prompts'])==(4 if condition=='full_list' else 2)
    for p in a['prompts']:
        assert p['prompt_tokens']>length
        assert p['prompt_tokens']+p['reserved_generation_tokens']<=8192
        assert p['remaining_capacity']>=0
    assert a['attempts'][0]['lexical']['intentional_occurrences']==(15 if condition=='full_list' else 0)

@pytest.mark.parametrize('bad',['app','long','short','UNITED\nSTATES','air-force'])
def test_entrypoint_cannot_bypass_global_contamination(bad):
    with pytest.raises(PreparationError) as failure:
        run(condition='zero_word',factory=lambda seed:{'document':bad+' '+'z'*(511-len(bad)),'study_spans':[]})
    assert failure.value.code=='no_valid_document_after_retries'
    assert all('document_contamination_or_insertions' in a['errors'] for a in failure.value.attempts)

def test_extra_intentional_word_and_missing_trace_rejected():
    p=get_policy();r=fixture_record(p,'Long','full_list',512)
    r['document']=r['document'][:-6]+' short'
    with pytest.raises(PreparationError):run(policy=p,factory=lambda seed:r)
    r=fixture_record(p,'Long','full_list',512);r['study_spans']=r['study_spans'][:-1]
    with pytest.raises(PreparationError):run(policy=p,factory=lambda seed:r)

def test_token_length_not_approximated_or_silently_truncated():
    with pytest.raises(PreparationError) as failure:
        run(condition='zero_word',factory=lambda seed:{'document':'z'*513,'study_spans':[]})
    assert 'wrong_document_token_count' in failure.value.attempts[0]['errors']
    assert failure.value.attempts[0]['document_tokens']==513

def test_decode_changes_rejected_even_if_lexically_clean():
    class Mutating(CharacterTokenizer):
        def decode(self,ids,**kwargs):return super().decode(ids,**kwargs)+' '
    with pytest.raises(PreparationError) as failure:run(condition='zero_word',tokenizer=Mutating())
    assert 'document_decode_changed_text' in failure.value.attempts[0]['errors']

def test_complete_prompt_capacity_and_probe_allocation():
    with pytest.raises(PreparationError) as failure:run(context_window=512)
    assert any(e.startswith('prompt_context_overflow:') for e in failure.value.attempts[0]['errors'])
    with pytest.raises(PreparationError):run(prompt_builder=lambda text:fixture_prompts('zero_word')(text))
    def invalid(text):
        calls=fixture_prompts('full_list')(text);calls[0]['max_new_tokens']=0;return calls
    with pytest.raises(PreparationError):run(prompt_builder=invalid)

def test_prompt_must_preserve_exact_document_once():
    def double(text):
        calls=fixture_prompts('full_list')(text);calls[0]['messages'][0]['content']+=text;return calls
    with pytest.raises(PreparationError):run(prompt_builder=double)
    class Truncating(CharacterTokenizer):
        def apply_chat_template(self,messages,*,tokenize,add_generation_prompt):
            v=super().apply_chat_template(messages,tokenize=tokenize,add_generation_prompt=add_generation_prompt)
            return v[:-1] if tokenize else v
    with pytest.raises(PreparationError):run(tokenizer=Truncating())

def test_retries_fail_closed_with_stable_audit():
    def execute():
        calls=[0];p=get_policy()
        def factory(seed):
            calls[0]+=1
            r=fixture_record(p,'Long','zero_word',512)
            if calls[0]==1:r['document']='app '+r['document'][4:]
            return r
        return run(policy=p,condition='zero_word',factory=factory)
    a,b=execute(),execute()
    assert a==b and len(a['attempts'])==2
    assert a['attempts'][0]['errors'] and not a['attempts'][1]['errors']
    assert a['attempts'][0]['seed']!=a['attempts'][1]['seed']

def test_missing_dependencies_and_batch_boundary():
    with pytest.raises(PreparationError,match='tokenizer_unavailable'):run(tokenizer=None)
    with pytest.raises(PreparationError,match='prompt_builder_unavailable'):run(prompt_builder=None)
    p=get_policy();spec={'list_name':'Long','condition':'zero_word','target_tokens':512,'version':0}
    shared={'policy':p,'tokenizer':CharacterTokenizer(),'prompt_builder':fixture_prompts('zero_word'),
        'context_window':8192,'tokenizer_identity':'MOCK ONLY'}
    factory_builder=lambda s:lambda seed:fixture_record(p,s['list_name'],s['condition'],s['target_tokens'])
    assert len(prepare_documents([spec],factory_builder,**shared))==1
    with pytest.raises(PreparationError,match='duplicate_document_cell'):prepare_documents([spec,spec],factory_builder,**shared)
    with pytest.raises(PreparationError,match='empty_document_batch'):prepare_documents([],factory_builder,**shared)

def test_blank_two_person_approval_sheet_matches_source():
    path=OUT/'approval_and_integration_2026-10-20/scientific_approval_sheet.md'
    text=path.read_text()
    assert text.count('- [ ] Phoebe approves. Notes:')==60
    assert text.count('- [ ] Diya approves. Notes:')==60
    assert '- [x]' not in text.lower()
    import csv
    for r in csv.DictReader((OUT/'provisional_51_2026-10-20/foil_manifest_51.csv').open()):
        assert f"{r['DRM list']} — foil **{r['Proposed foil']}**" in text
        assert f"Critical lure: **{r['Critical lure']}**" in text
        assert r['Lexical review flags'] in text

def test_integration_evidence_separates_mock_and_actual_blockers():
    d=OUT/'approval_and_integration_2026-10-20'
    report=json.loads((d/'integration_report.json').read_text())
    assert report['actual_qwen_documents_generated']==report['qwen_responses_collected']==0
    assert all(v=='BLOCKED / NOT RUN' for v in report['actual_document_tests'].values())
    mock=json.loads((d/'mock_document_preparation_checks.json').read_text())
    assert mock['fixture_count']==len(mock['results'])==18 and mock['all_repeat_equal']
    assert 'MOCK' in mock['kind'] and 'NOT QWEN' in mock['kind']
    for r in mock['results']:
        assert r['target_fake_tokens']==r['observed_fake_document_tokens']
        assert r['intentional_study_occurrences']==(15 if r['condition']=='full_list' else 0)
        assert all(p['remaining_capacity']>=0 for p in r['prompt_budgets'])
    from tools.propose_week6_foils import sha
    for path,h in mock['code_sha256'].items():assert sha(ROOT/path)==h
    repeat=json.loads((d/'reproducibility.json').read_text())
    assert repeat['all_equal'] and len(repeat['files'])==3
    for n,r in repeat['files'].items():assert r['before']==r['after']==sha(d/n)
