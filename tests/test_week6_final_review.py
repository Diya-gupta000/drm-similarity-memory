"""Validate review coverage and safeguards without repeating source validation."""
import csv
import json
from collections import Counter

from tools.build_week6_final_review import PACKAGE, build
from tools.propose_week6_foils import OUT, sha


def read(name):
    with (PACKAGE/name).open() as f:
        return list(csv.DictReader(f))


def test_comparison_covers_51_and_correct_change_flags():
    rows=read('comparison_all_51.csv')
    assert len(rows)==len({r['list'] for r in rows})==51
    assert Counter(r['effect'] for r in rows)=={'UNCHANGED':45,'NEWLY FILLED':3,'CHANGED ASSIGNMENT':3}
    assert {r['list'] for r in rows if r['effect']=='NEWLY FILLED'}=={'Health','Long','Man'}
    assert {r['list'] for r in rows if r['effect']=='CHANGED ASSIGNMENT'}=={'High','Slow','Wish'}
    for r in rows:
        assert r['status']=='PROPOSED' and r['approval_status']=='NOT APPROVED'
        assert r['final_approval']=='PENDING' and not r['diya_choice'] and not r['phoebe_choice']


def test_pair_reviews_include_both_scenarios_and_priorities():
    rows=read('pair_review_all_54.csv')
    assert len(rows)==len({(r['list'],r['proposed_foil']) for r in rows})==54
    assert Counter(r['recommendation'] for r in rows)=={'ACCEPT':20,'REJECT':7,'MANUAL REVIEW':27}
    pairs={(r['list'],r['proposed_foil']):r for r in rows}
    for p in [('Pen','jay'),('Rough','filed'),('Spider','jumped'),('Wish','cent'),('High','lord')]:
        assert pairs[p]['priority']=='HIGH' and pairs[p]['recommendation']=='REJECT'
    for p in [('Long','hey'),('Man','okay')]:
        assert pairs[p]['priority']=='HIGH' and pairs[p]['recommendation']=='MANUAL REVIEW'
    for r in rows:
        for field in ['spelling_review','grammatical_form','proper_name_review','ambiguity_and_association_review','contamination_review','document_template_review','recommendation_reason']:
            assert r[field]
        assert len(r['studied_words_in_order'].split(' | '))==15
        assert r['contamination_review'].startswith('PASS:')
        assert 'NOT TESTED' in r['contamination_review']
        assert r['status']=='PROPOSED' and r['approval_status']=='NOT APPROVED'
        assert not r['diya_decision'] and not r['phoebe_decision'] and r['final_approval']=='PENDING'


def test_scores_and_inventory_preserved_and_build_is_reproducible():
    manifest=json.loads((PACKAGE/'manifest.json').read_text())
    for name,digest in manifest['input_sha256'].items():assert sha(OUT/name)==digest
    comparison,pairs,before=build()
    assert comparison==read('comparison_all_51.csv') or [dict((k,str(v)) for k,v in r.items()) for r in comparison]==read('comparison_all_51.csv')
    assert [dict((k,str(v)) for k,v in r.items()) for r in pairs]==read('pair_review_all_54.csv')
    assert manifest['max_cosine_threshold']==.20 and manifest['mean_cosine_threshold']==.10
    assert manifest['length_tolerance']==1
    for r in pairs:
        band=.5 if r['assignment_scope'].startswith('ORIGINAL') else .8
        assert float(r['absolute_zipf_difference'])<=band
        assert abs(int(r['foil_length'])-int(r['lure_length']))<=1
        assert float(r['max_cosine'])<=.20 and float(r['mean_cosine'])<=.10
