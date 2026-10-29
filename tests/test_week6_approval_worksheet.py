"""Check approval exports, evidence, pending decisions and numerical alternatives."""
import csv
import json

import numpy as np

from tools.propose_week6_foils import OUT, sha

DEST=OUT/'final_human_review/approval_worksheet'


def read(name):
    with (DEST/name).open() as f:
        return list(csv.DictReader(f))


def test_approval_sheet_is_complete_and_decisions_are_blank():
    rows=read('approval_51_zipf080.csv')
    assert len(rows)==len({r['DRM list'] for r in rows})==51
    assert len({r['Proposed foil'] for r in rows})==51
    assert all(len(r['All 15 studied words (published order)'].split(' | '))==15 for r in rows)
    byname={r['DRM list']:r for r in rows}
    for r in rows:
        assert r['My decision']==r['My explanation']==''
        assert r['Status']=='PROPOSED' and r['Approval status']=='NOT APPROVED'
        assert float(r['Length difference (letters)'])<=1
        assert float(r['Frequency difference (Zipf, absolute)'])<=.8
        assert float(r['Maximum cosine similarity'])<=.2
        assert float(r['Mean cosine similarity'])<=.1
    assert byname['Wish']['Proposed foil']=='blog'
    assert 'HISTORICAL ONLY' in byname['Wish']['Rejection flag']
    for name in ['Pen','Rough','Spider','Soft','Sweet','High']:
        assert byname[name]['Automatic recommendation']=='REJECT'
        assert 'RECOMMENDED REJECTION' in byname[name]['Rejection flag']
    for name in ['Long','Man']:
        assert byname[name]['Review priority']=='PRIORITY'
        assert byname[name]['Priority concern']
    assert len(read('seven_rejection_flags.csv'))==7


def test_alternative_scores_recompute_and_do_not_override_constraints():
    data=json.loads((DEST/'approval_data.json').read_text())
    vectors_file=np.load(DEST/'alternative_review_vectors.npz',allow_pickle=False)
    vectors=dict(zip(vectors_file['tokens'],vectors_file['vectors']))
    worksheet={r['DRM list']:r for r in data['worksheet']}
    reserved={r['Proposed foil'] for r in data['worksheet']}
    rows=read('alternatives_zipf080.csv')
    candidates=[r for r in rows if r['Alternative candidate']]
    assert len(candidates)==304
    assert {r['DRM list'] for r in rows if not r['Alternative candidate']}=={'Long','Man'}
    for r in candidates:
        name=r['DRM list'];word=r['Alternative candidate']
        assert word not in reserved
        assert r['My decision']==r['My explanation']==''
        assert r['Approval status']=='NOT APPROVED'
        assert 1<=int(r['Alternative rank'])<=10
        assert float(r['Length difference (letters)'])<=1
        assert float(r['Frequency difference (Zipf, absolute)'])<=.8
        words=[worksheet[name]['Critical lure']]+worksheet[name]['All 15 studied words (published order)'].casefold().split(' | ')
        cosines=np.array([vectors[w]@vectors[word] for w in words])
        assert cosines.max()<=.2 and cosines.mean()<=.1
        assert np.isclose(cosines.max(),float(r['Maximum cosine similarity']),atol=1e-12)
        assert np.isclose(cosines.mean(),float(r['Mean cosine similarity']),atol=1e-12)
        pair_scores=json.loads(r['All 16 cosine comparisons (JSON)'])
        assert [x['reference'] for x in pair_scores]==words
        assert np.allclose([x['cosine'] for x in pair_scores],cosines,atol=1e-12)
        assert r['Lexical concerns']!='PENDING DESK REVIEW'
        assert 'NOT JOINTLY ASSIGNED' in r['Global assignment']
    # Numerical success must not hide lexical problems or historical exclusions.
    lookup={(r['DRM list'],r['Alternative candidate']):r for r in candidates}
    assert 'bug' in lookup[('Spider','errors')]['Lexical concerns']
    assert 'gray' in lookup[('Wish','grey')]['Lexical concerns']


def test_original_inputs_and_both_lexical_policies_remain_unchanged():
    summary=json.loads((DEST/'approval_data.json').read_text())['summary']
    assert sha(OUT/'inventory_and_proposed_foils.csv')==summary['inventory_sha256']
    assert sha(OUT/'alternative_search_all_lists.csv')==summary['scenario_source_sha256']
    for path,digest in summary['lexical_policy_sha256'].items():
        assert sha(OUT/path)==digest
    assert summary['no_eligible_alternatives']==['Long','Man']
    assert summary['length_tolerance']==1 and summary['zipf_tolerance']==.8
    assert summary['max_cosine_threshold']==.2 and summary['mean_cosine_threshold']==.1
