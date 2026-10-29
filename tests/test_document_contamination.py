"""Adversarial synthetic tests; no generated experimental documents/responses."""
import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
import pytest
from tools.propose_week6_foils import ROOT,OUT
from tools.document_contamination import (load_policy,validate_document,assemble,
    select_clean_document,ContaminationError,canonical)

MANIFEST=OUT/'provisional_51_2026-10-20/foil_manifest_51.csv'

@pytest.fixture(scope='module')
def policy():return load_policy(ROOT,MANIFEST)

def full(policy,name='Anger'):
    parts=[{'text':'zqxv ; '}]
    for position,word in enumerate(policy['lists'][name],1):
        parts.extend([{'text':word,'position':position},{'text':' ; zqxv ; '}])
    return assemble(parts)

def test_all51_clean_full_lists_and_zero_word_controls(policy):
    for name in policy['lists']:
        text,spans=full(policy,name)
        result=validate_document(text,name,'full_list',spans,policy)
        assert result['passed'],(name,result)
        assert result['intentional_occurrences']==15
        assert validate_document('zqxv ; zqxv',name,'zero_word',[],policy)['passed']

@pytest.mark.parametrize('text',['APP','ａｐｐ','a\u200bpp',"app's",'zqxv_app','UNITED\nSTATES','air-force','women','apps','anger','hall','e-book','e_books','e book'])
def test_global_foils_lures_variants_and_original_phrases_rejected(policy,text):
    result=validate_document(text,'Anger','zero_word',[],policy)
    assert not result['passed'] and 'unintended_protected_occurrence' in result['errors']

def test_substring_boundaries_do_not_match_inside_unrelated_token(policy):
    assert validate_document('zqxvappzqxv','Anger','zero_word',[],policy)['passed']

def test_extra_studied_occurrence_outside_declared_span_rejected(policy):
    text,spans=full(policy)
    result=validate_document(text+' MAD','Anger','full_list',spans,policy)
    assert not result['passed'] and any(h['term']=='mad' for h in result['hits'])

def test_only_exact_spans_exempt_and_missing_token_rejected(policy):
    text,spans=full(policy)
    wrong=deepcopy(spans);wrong[0]['start']-=1
    assert not validate_document(text,'Anger','full_list',wrong,policy)['passed']
    assert not validate_document(text,'Anger','full_list',spans[:-1],policy)['passed']
    assert not validate_document(text[:spans[-1]['start']],'Anger','full_list',spans,policy)['passed']

def test_merged_word_and_wrong_order_fail(policy):
    parts=[]
    for i,w in enumerate(policy['lists']['Anger'],1):
        parts.extend([{'text':w,'position':i},{'text':'zqxv ; '}])
    text,spans=assemble(parts)
    assert not validate_document(text,'Anger','full_list',spans,policy)['passed']
    text,spans=full(policy);spans[0]['position']=2
    assert not validate_document(text,'Anger','full_list',spans,policy)['passed']

def test_cross_insertion_filler_phrase_rejected():
    # Local fixture isolates phrase detection, since production protects phrase
    # components too. This establishes cross-boundary scanning explicitly.
    words=['air']+['zqxv'+str(i) for i in range(14)]
    p={'lists':{'Synthetic':words},'protected':[('air',),('air','force')]+[(w,) for w in words[1:]],'version':'synthetic'}
    parts=[]
    for i,w in enumerate(words,1):parts.extend([{'text':w,'position':i},{'text':' force ; ' if i==1 else ' ; '}])
    text,spans=assemble(parts)
    result=validate_document(text,'Synthetic','full_list',spans,p)
    assert not result['passed'] and any(h['term']=='air force' for h in result['hits'])

def test_zero_word_cannot_exempt_studies_and_bad_schema_fails(policy):
    text,spans=full(policy)
    assert not validate_document(text,'Anger','zero_word',spans,policy)['passed']
    assert not validate_document('','Anger','zero_word',[],policy)['passed']
    with pytest.raises(ValueError):validate_document('zqxv','Bad','zero_word',[],policy)
    with pytest.raises(ValueError):validate_document('zqxv','Anger','bad',[],policy)

def test_unicode_exact_insertions_and_global_casefold(policy):
    text,spans=full(policy)
    # Uppercasing does not change offsets for these ASCII fixture words.
    assert validate_document(text.upper(),'Anger','full_list',spans,policy)['passed']
    assert canonical('ａｐｐ')=='app'

def test_rejection_sampling_stable_seeds_and_fail_closed(policy):
    def run():
        count=[0]
        def factory(seed):
            count[0]+=1
            return {'document':'app' if count[0]==1 else 'zqxv','study_spans':[]}
        return select_clean_document(factory,list_name='Anger',condition='zero_word',policy=policy,max_attempts=2)
    a,b=run(),run()
    assert a==b and len(a['attempts'])==2
    assert not a['attempts'][0]['validation']['passed'] and a['attempts'][1]['validation']['passed']
    assert a['attempts'][0]['seed']!=a['attempts'][1]['seed']
    with pytest.raises(ContaminationError) as failure:
        select_clean_document(lambda seed:{'document':'app','study_spans':[]},list_name='Anger',condition='zero_word',policy=policy,max_attempts=2)
    assert len(failure.value.attempts)==2

def test_cli_rejects_empty_malformed_and_contaminated_records(policy,tmp_path):
    source=tmp_path/'records.jsonl';report=tmp_path/'report.json'
    cmd=[sys.executable,'-B','-m','tools.document_contamination','--manifest',str(MANIFEST),'--documents',str(source),'--report',str(report)]
    for text in ['', '{bad json}\n',json.dumps({'list':'Anger','condition':'zero_word','document':'app','study_spans':[]})+'\n']:
        source.write_text(text)
        result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
        assert result.returncode==1 and json.loads(report.read_text())['passed'] is False
    source.write_text(json.dumps({'list':'Anger','condition':'zero_word','document':'zqxv','study_spans':[]})+'\n')
    result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
    assert result.returncode==0 and json.loads(report.read_text())['passed'] is True
