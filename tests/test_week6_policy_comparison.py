"""Check the unadopted all51 sensitivity and explicitly confirmed call design."""
import csv
import gzip
import importlib.util
import json
from collections import Counter,defaultdict
import numpy as np
from tools.propose_week6_foils import ROOT,OUT,normalize,sha,select

D=OUT/'policy_comparison_2026-10-20'

def read(name):
    data=(D/name).read_bytes()
    return json.loads(gzip.decompress(data) if name.endswith('.gz') else data)

def test_all51_mapping_changes_and_approval_blanks():
    rows=read('comparison_data.json');assert len(rows)==len({r['DRM list'] for r in rows})==51
    a=defaultdict(list)
    for r in csv.DictReader((ROOT/'data/v1.0/appendix_a.csv').open()):a[r['list']].append((int(r['position']),r['word']))
    assert {r['DRM list'] for r in rows}==set(a)-{'Army','Citizen','City','Rubber'}
    current={r['DRM list']:r for r in csv.DictReader((OUT/'proposed_final_51_foils.csv').open())}
    advice={r['DRM list']:r for r in json.loads((OUT/'independent_review/source_rows.json').read_text())}
    assert Counter(r['Assignment change'] for r in rows)=={'UNCHANGED':48,'NEWLY FILLED':2,'REASSIGNED':1}
    for r in rows:
        assert r['All 15 studied words'].split(' | ')==[w for _,w in sorted(a[r['DRM list']])]
        assert r['Critical lure']==normalize(r['DRM list'])
        assert r['Current ±0.80 proposed foil']==current[r['DRM list']]['Proposed final foil']
        assert r['Original independent recommendation (original foil only)']==advice[r['DRM list']]['Independent review recommendation']
        assert r['Original independent foil']==advice[r['DRM list']]['Proposed foil']
        assert r['Final human approval']==r['Final human explanation']==''
        assert 'NOT ADOPTED' in r['Status'] and 'NOT APPROVED' in r['Status']

def test_fresh_scores_thresholds_exclusions_and_uniqueness():
    rows=read('comparison_data.json');scores=read('selected_scores.json')
    z=np.load(D/'vectors.npz',allow_pickle=False);vectors=dict(zip(z['tokens'],z['vectors']))
    forbidden=set()
    for file,key in [('appendix_a.csv','word'),('appendix_b.csv','critical_item')]:
        forbidden.update(normalize(r[key]) for r in csv.DictReader((ROOT/'data/v1.0'/file).open()))
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    variants=set(forbidden)
    for w in forbidden:
        variants.update([w+'s',w+'es'])
        if w.endswith('y'):variants.add(w[:-1]+'ies')
    base=json.loads((OUT/'foil_lexical_exclusions.json').read_text())
    for singular,forms in base['irregular_variants'].items():
        if singular in forbidden:variants.update(forms)
    variants.update(base['excluded']);variants.update(json.loads((OUT/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    pool=dict(json.loads((OUT/'foil_candidate_pool.json').read_text()))
    used=[]
    for r in rows:
        w=r['Preferred ±1.00 proposed foil'];used.append(w);s=scores[r['DRM list']]
        assert w not in variants and w in pool
        refs=[r['Critical lure']]+[normalize(w) for w in r['All 15 studied words'].split(' | ')]
        cos=np.array([vectors[w]@vectors[t] for t in refs])
        assert cos.max()<=.2 and cos.mean()<=.1
        assert abs(cos.max()-r['±1.00 maximum GloVe cosine'])<1e-12
        assert abs(cos.mean()-r['±1.00 mean GloVe cosine'])<1e-12
        assert r['±1.00 word-length difference']==abs(len(w)-len(r['Critical lure']))<=1
        assert r['±1.00 Zipf frequency difference']==round(abs(pool[w]-s['lure_zipf']),6)<=1
        assert np.allclose(cos,[v['cosine'] for v in s['all_16_cosines']],atol=1e-12,rtol=0)
    assert len(used)==len(set(used))==51

def test_saved_csv_and_workbook_preserve_complete_table():
    rows=read('comparison_data.json')
    exported=list(csv.DictReader((D/'approval_comparison_51.csv').open()))
    assert len(exported)==51
    for expected,actual in zip(rows,exported):
        for k,v in expected.items():
            assert float(actual[k])==v if isinstance(v,(int,float)) else actual[k]==v
    spec=importlib.util.spec_from_file_location('week6_xlsx_reader',ROOT/'tests/test_week6_independent_review.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    matrix=module.xlsx_rows(D/'approval_comparison_51.xlsx','51-list comparison')
    assert len(matrix)==52
    for expected,actual in zip(rows,matrix[1:]):
        d=dict(zip(matrix[0],actual))
        for k,v in expected.items():
            if v=='':assert d.get(k) in {'',None}
            else:assert d[k]==v
    focused=module.xlsx_rows(D/'approval_comparison_51.xlsx','Long Man Slow review')
    assert len(focused)==len(read('pair_reviews.json'))+1==12

def test_reassessment_and_global_matching():
    reviews={(r['list'],r['candidate']):r for r in read('pair_reviews.json')}
    assert reviews['Long','click']['recommendation']=='REJECT'
    for n,w in [('Long','app'),('Man','cent'),('Slow','hall')]:assert reviews[n,w]['recommendation']=='ACCEPT'
    assert 'conditional' in reviews['Long','app']['reason'].lower()
    candidates=read('numerical_candidates_100.json.gz')
    assert {r['candidate'] for r in candidates['Long']}=={'hey','okay','wow','dude','click','app'}
    assert {r['candidate'] for r in candidates['Man']}=={'okay','wow','mid','cent'}
    assert len(select(read('matching_options.json')))==51
    assert select(read('matching_options.json'))==select(dict(reversed(list(read('matching_options.json').items()))))
    assert len(set(read('click_scenario_assignment.json').values()))==51
    assert all(d['numerical_100']>d['numerical_080'] for d in read('candidate_counts_all51.json').values())

def test_reproduction_and_policies_not_adopted():
    summary=read('summary.json');repeat=read('reproducibility.json')
    assert repeat['all_equal'] and len(repeat['files'])==9
    for n,r in repeat['files'].items():assert r['before']==r['after']==sha(D/n)
    for p,h in summary['input_sha256'].items():assert sha(ROOT/p)==h
    assert summary['code_sha256']==sha(ROOT/'tools/compare_week6_foil_policies.py')
    assert summary['glove_sha256']=='91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed'
    assert summary['changed_rows']==['Long','Man','Slow']
    assert summary['frequency_gap_summary']['paired_49_before']==summary['frequency_gap_summary']['paired_49_after']
    prior=list(csv.DictReader((OUT/'proposed_final_51_foils.csv').open()))
    assert len([r for r in prior if r['Proposed final foil']])==49

def test_confirmed_protocol_and_documentation():
    p=read('summary.json')['protocol']
    n=p['lists']*len(p['document_tokens'])*p['filler_versions']
    assert n==p['documents_per_condition']==1530
    full=p['conditions']['full_list'];zero=p['conditions']['zero_word']
    assert full=={'studied_words':15,'recall_calls_per_document':1,'recognition_calls_per_document':3}
    assert zero=={'studied_words':0,'recall_calls_per_document':0,'recognition_calls_per_document':2}
    assert n*(1+3)==p['full_list_calls']==6120
    assert n*2==p['zero_word_calls']==3060
    assert p['full_list_calls']+p['zero_word_calls']==p['total_calls']==9180
    for file in ['docs/project_plan.md','docs/transformer_protocol_review.md']:
        text=(ROOT/file).read_text()
        assert all(t in text for t in ['51','15','512','2,048','4,096','10','9,180'])
        assert 'zero-word' in text and 'one recall' in text and 'three recognition' in text and 'two recognition' in text
    assert 'unimplemented' in (ROOT/'experiments/transformer_comparison.py').read_text()
