"""Complete proposed set, explicitly unapproved policy, and deterministic outputs."""
import csv
import json
from collections import defaultdict
import numpy as np
from tools.propose_week6_foils import ROOT,OUT,sha,normalize

D=OUT/'provisional_51_2026-10-20'

def read(name):return json.loads((D/name).read_text())

def test_complete_manifest_export_and_policy_labels():
    expected=read('manifest_data.json');rows=list(csv.DictReader((D/'foil_manifest_51.csv').open()))
    assert len(expected)==len(rows)==len({r['DRM list'] for r in rows})==51
    for e,r in zip(expected,rows):
        for k,v in e.items():
            if isinstance(v,(int,float)):assert float(r[k])==v
            else:assert r[k]==v
        assert 'PROPOSED' in r['Policy status'] and 'NOT APPROVED' in r['Policy status']
        assert 'NOT APPROVED' in r['Final approval status'] and 'NOT FROZEN' in r['Final approval status']
        assert r['Final human approval']==r['Final human explanation']==''
    choices={r['DRM list']:r['Proposed foil'] for r in rows}
    assert {n:choices[n] for n in ['Long','Man','Slow']}=={'Long':'app','Man':'cent','Slow':'hall'}
    previous=json.loads((OUT/'policy_comparison_2026-10-20/comparison_data.json').read_text())
    assert choices=={r['DRM list']:r['Preferred ±1.00 proposed foil'] for r in previous}

def test_every_mapping_and_global_source_exclusion():
    rows=read('manifest_data.json');a=defaultdict(list)
    forbidden=set()
    for r in csv.DictReader((ROOT/'data/v1.0/appendix_a.csv').open()):
        a[r['list']].append((int(r['position']),r['word']));forbidden.add(normalize(r['word']))
    lures={normalize(r['critical_item']) for r in csv.DictReader((ROOT/'data/v1.0/appendix_b.csv').open())}
    forbidden.update(lures);forbidden.update(w for p in list(forbidden) for w in p.split())
    variants=set(forbidden)
    for w in forbidden:
        variants.update([w+'s',w+'es'])
        if w.endswith('y'):variants.add(w[:-1]+'ies')
    lexical=json.loads((OUT/'foil_lexical_exclusions.json').read_text())
    for singular,forms in lexical['irregular_variants'].items():
        if singular in forbidden:variants.update(forms)
    variants.update(lexical['excluded']);variants.update(json.loads((OUT/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    assert {r['DRM list'] for r in rows}==set(a)-{'Army','Citizen','City','Rubber'}
    used=[]
    for r in rows:
        words=[w for _,w in sorted(a[r['DRM list']])]
        assert len(words)==15 and words==r['All 15 studied words'].split(' | ')
        assert r['Critical lure']==normalize(r['DRM list']) in lures
        assert normalize(r['Proposed foil']) not in variants
        assert normalize(r['Proposed foil']) not in map(normalize,words)
        used.append(normalize(r['Proposed foil']))
    assert len(used)==len(set(used))==51

def test_numerical_thresholds_and_all16_scores():
    cache=np.load(OUT/'policy_comparison_2026-10-20/vectors.npz',allow_pickle=False)
    v=dict(zip(cache['tokens'],cache['vectors']))
    pool=dict(json.loads((OUT/'foil_candidate_pool.json').read_text()))
    scores=json.loads((OUT/'policy_comparison_2026-10-20/selected_scores.json').read_text())
    for r in read('manifest_data.json'):
        w=r['Proposed foil'];s=scores[r['DRM list']]
        refs=[r['Critical lure']]+[normalize(t) for t in r['All 15 studied words'].split(' | ')]
        values=np.array([v[w]@v[t] for t in refs])
        assert abs(values.max()-r['Maximum GloVe cosine'])<1e-12 and values.max()<=.2
        assert abs(values.mean()-r['Mean GloVe cosine'])<1e-12 and values.mean()<=.1
        assert abs(len(w)-len(r['Critical lure']))==r['Word-length difference']<=1
        assert round(abs(pool[w]-s['lure_zipf']),6)==r['Zipf frequency difference']<=1

def test_priority_lexical_flags_and_sources_remain_preserved():
    rows={r['DRM list']:r for r in read('manifest_data.json')}
    for name in ['Long','Man','Slow','High']:assert 'PRIORITY' in rows[name]['Lexical review flags']
    for name in ['Long','Wish','Stove']:assert any(t in rows[name]['Lexical review flags'] for t in ['shorten','shortened','shortening'])
    summary=read('validation_summary.json')
    for p,h in summary['source_sha256'].items():assert sha(ROOT/p)==h
    assert sha(ROOT/'tools/prepare_week6_provisional_manifest.py')==summary['code_sha256']
    old=list(csv.DictReader((OUT/'proposed_final_51_foils.csv').open()))
    assert sum(bool(r['Proposed final foil']) for r in old)==49

def test_new_artifacts_reproduce_and_synthetic_scope_is_explicit():
    repeat=read('reproducibility.json');assert repeat['all_equal'] and len(repeat['files'])==4
    for n,r in repeat['files'].items():assert r['before']==r['after']==sha(D/n)
    synthetic=read('synthetic_contamination_checks.json')
    assert 'SYNTHETIC' in synthetic['kind'] and 'NOT GENERATED QWEN' in synthetic['kind']
    assert synthetic['clean_fixture_checks']==102 and synthetic['intentionally_contaminated_fixture_checks']==51
    assert all(r['expected_clean']==r['validation']['passed'] for r in synthetic['results'])
    assert synthetic['code_sha256']==sha(ROOT/'tools/document_contamination.py')
