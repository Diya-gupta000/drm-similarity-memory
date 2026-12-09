"""Validate partial final manifest without converting proposals into approval."""
import csv
import json
from collections import Counter, defaultdict
import numpy as np
from tools.propose_week6_foils import ROOT,OUT,normalize,sha,select

D=OUT/'final_resolution_2026-10-20'

def read(name):return json.loads((D/name).read_text())

def test_exact_frozen_mappings_and_51_statuses():
    rows=list(csv.DictReader((OUT/'proposed_final_51_foils.csv').open()))
    assert len(rows)==len({r['DRM list'] for r in rows})==51
    a=defaultdict(list)
    for r in csv.DictReader((ROOT/'data/v1.0/appendix_a.csv').open()):a[r['list']].append((int(r['position']),r['word']))
    b={r['critical_item'] for r in csv.DictReader((ROOT/'data/v1.0/appendix_b.csv').open())}
    assert {r['DRM list'] for r in rows}==set(a)-{'Army','Citizen','City','Rubber'}
    for r in rows:
        words=r['All 15 studied words (published order)'].split(' | ')
        assert words==[w for _,w in sorted(a[r['DRM list']])]
        assert len(words)==15 and r['Critical lure']==normalize(r['DRM list']) in b
        if r['DRM list'] in {'Long','Man'}:
            assert r['Final approval status']=='UNRESOLVED — REQUIRES SCIENTIFIC DECISION'
            assert all(r[k]=='' for k in ['Proposed final foil','Word-length difference','Zipf frequency difference','Maximum GloVe cosine','Mean GloVe cosine'])
        else:assert r['Final approval status']=='PROPOSED — READY FOR HUMAN APPROVAL'

def test_every_selected_score_and_global_exclusions():
    rows=read('manifest_data.json'); cache=np.load(D/'vectors.npz',allow_pickle=False)
    vectors=dict(zip(cache['tokens'],cache['vectors']))
    forbidden=set()
    for file,key in [('appendix_a.csv','word'),('appendix_b.csv','critical_item')]:
        forbidden.update(normalize(r[key]) for r in csv.DictReader((ROOT/'data/v1.0'/file).open()))
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    variants=set(forbidden)
    for w in forbidden:
        variants.update([w+'s',w+'es'])
        if w.endswith('y'):variants.add(w[:-1]+'ies')
    policy=json.loads((OUT/'foil_lexical_exclusions.json').read_text())
    for singular,forms in policy['irregular_variants'].items():
        if singular in forbidden:variants.update(forms)
    variants.update(policy['excluded']);variants.update(json.loads((OUT/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    pool=dict(json.loads((OUT/'foil_candidate_pool.json').read_text()))
    chosen=[]
    for r in rows:
        w=r['Proposed final foil']
        if not w:continue
        chosen.append(w);assert w not in variants and w in pool
        refs=[r['Critical lure']]+[normalize(w) for w in r['All 15 studied words (published order)'].split(' | ')]
        s=np.array([vectors[w]@vectors[t] for t in refs])
        assert s.max()<=.2 and s.mean()<=.1
        assert abs(s.max()-r['Maximum GloVe cosine'])<1e-12
        assert abs(s.mean()-r['Mean GloVe cosine'])<1e-12
        assert r['Word-length difference']==abs(len(w)-len(r['Critical lure']))<=1
        st=read('selected_screening.json')[r['DRM list']]
        assert round(abs(pool[w]-st['lure_zipf']),6)==r['Zipf frequency difference']<=.8
    assert len(chosen)==len(set(chosen))==49
    exported=list(csv.DictReader((OUT/'proposed_final_51_foils.csv').open()))
    for expected,actual in zip(rows,exported):
        for k,v in expected.items():
            if isinstance(v,(int,float)):assert float(actual[k])==v
            else:assert actual[k]==v

def test_all_advice_and_all46_options_resolved_without_approval():
    rows=read('adjudications_all51.json')
    assert Counter(r['Resolution recommendation'] for r in rows)=={'ACCEPT':26,'REJECT':25}
    assert sum(r['Disagreement case'] for r in rows)==16
    assert sum(r['Independent uncertain case'] for r in rows)==12
    assert all(r['Resolution reason'] and r['Earlier Codex explanation'] and r['Approval']=='NOT APPROVED' for r in rows)
    old=json.loads((OUT/'independent_review/review_payload.json').read_text())['replacement_options']
    reviewed=read('replacement_reviews_all46.json');assert len(old)==len(reviewed)==46
    for before,after in zip(old,reviewed):
        assert all(before[k]==after[k] for k in before)
        assert after['Resolution recommendation'] in {'ACCEPT','REJECT'} and after['Resolution explanation']

def test_no_reassignment_can_repair_empty_lexical_sets():
    numerical=read('numerical_candidates_all51.json')
    assert {r['candidate'] for r in numerical['Long']}=={'hey','okay'}
    assert {r['candidate'] for r in numerical['Man']}=={'okay'}
    counts=read('long_man_constraint_counts.json')
    for n in ['Long','Man']:
        d=counts[n]
        assert d['vector_covered']==d['fails_max_only']+d['fails_mean_only']+d['fails_both']+d['numerical_pass']
        assert d['acceptable_after_lexical_review']==0
        assert {r['candidate'] for r in read('long_man_sensitivity.json')[n]['length_only_to_2']}=={r['candidate'] for r in numerical[n]}

def test_deterministic_matching_and_separate_sensitivity():
    options=read('matching_options.json'); chosen=select(options)
    assert chosen==select(dict(reversed(list(options.items()))))
    assert len(chosen)==49
    sensitivity=read('global_reassignment_sensitivity.json')
    full=next(r for r in sensitivity if r['zipf_tolerance']==1.0)
    assert full['assigned']==len(set(full['assignment'].values()))==51
    assert full['changed_from_current']=={'Long':'click','Man':'cent','Slow':'hall'}
    assert all('NOT ADOPTED' in r['status'] for r in sensitivity)
    s=read('long_man_sensitivity.json');num=read('numerical_candidates_all51.json')
    for n,w in [('Long','click'),('Man','cent')]:
        r=next(r for r in s[n]['frequency_only_to_1_50'] if r['candidate']==w)
        assert r['zipf_gap']==.99 and r['length_gap']<=1 and r['max_cosine']<=.2 and r['mean_cosine']<=.1
    assert any(r['candidate']=='hall' for r in num['Slow'])

def test_inputs_unchanged_and_reproduction_evidence():
    summary=read('summary.json')
    for p,h in summary['input_sha256'].items():assert sha(ROOT/p)==h
    assert sha(ROOT/'tools/resolve_week6_foils.py')==summary['code_sha256']
    repeat=read('reproducibility.json')
    assert repeat['all_equal'] and len(repeat['files'])>=8
    for name,r in repeat['files'].items():assert r['before']==r['after']==sha(D/name)
