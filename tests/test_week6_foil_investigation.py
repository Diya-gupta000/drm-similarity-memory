"""Check diagnostics and review outputs without revalidating frozen source tables."""
import csv
import json
from collections import Counter
from tools.propose_week6_foils import OUT, sha


def test_failure_counts_and_unchanged_searches():
    x=json.loads((OUT/'foil_investigation.json').read_text())
    assert x['current_inventory_unchanged_sha256']==sha(OUT/'inventory_and_proposed_foils.csv')
    for d in x['diagnosis']:
        assert d['passes_both']==d['fails_mean_only']==0
        assert d['current_length_frequency_vector_matches']==d['fails_max_only']+d['fails_both']
    for label in ['unchanged_top_50000','unchanged_full_wordfreq','unchanged_glove_first']:
        assert x['scenarios'][label]['assigned']==48
        assert x['scenarios'][label]['changed']==0


def test_all_list_sensitivity_tables_are_explicitly_unapproved():
    rows=list(csv.DictReader((OUT/'alternative_search_all_lists.csv').open()))
    counts=Counter(r['scenario'] for r in rows)
    assert all(n==51 for n in counts.values())
    assert all(r['approval_status']=='NOT APPROVED' for r in rows)
    assert all(r['status']=='PROPOSED SENSITIVITY ONLY' for r in rows)
    for r in rows:
        if r['alternative_foil']:
            assert float(r['zipf_gap'])<=float(r['zipf_tolerance'])
            assert float(r['max_cosine'])<=float(r['max_cosine_threshold'])
            assert float(r['mean_cosine'])<=.1


def test_human_review_preserves_proposals_and_requests_real_decisions():
    inventory={r['list']:r for r in csv.DictReader((OUT/'inventory_and_proposed_foils.csv').open()) if r['proposed_foil']}
    rows=list(csv.DictReader((OUT/'human_review_48.csv').open()))
    assert len(rows)==48 and {r['list'] for r in rows}==set(inventory)
    for r in rows:
        assert r['proposed_foil']==inventory[r['list']]['proposed_foil']
        assert r['approval_status']=='NOT APPROVED' and r['status']=='PROPOSED'
        assert not r['diya_decision'] and not r['phoebe_decision']
        assert r['final_decision']=='PENDING'
        assert float(r['max_cosine'])==float(inventory[r['list']]['max_cosine'])
    flags={r['list']:r['desk_review_flag'] for r in rows}
    for name in ['Pen','Rough','Spider','Wish']:
        assert flags[name]=='DIRECT ASSOCIATION TO REVIEW'
