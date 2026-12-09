"""Check continued audit artifacts without rerunning completed source validation."""
import csv
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'data/qc/week6_2026-10-19'


def test_inventory_preserves_verified_view_and_proposal_state():
    with (OUT / 'inventory_and_proposed_foils.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({row['list'] for row in rows}) == 51
    for row in rows:
        assert row['status'] == 'PROPOSED'
        assert row['review_status'] == 'NEEDS REVIEW'
        assert row['approval_status']=='NOT APPROVED'
        if row['proposed_foil']:
            assert row['screening_status']=='NUMERICAL PASS'
        else:
            assert row['screening_status']=='NO ELIGIBLE ASSIGNMENT'
        assert len(row['studied_words_in_order'].split(' | ')) == 15


def test_resource_blockers_and_call_arithmetic_are_explicit():
    findings = json.loads((OUT / 'continuation_findings.json').read_text())
    assert findings['seed'] == 20261019
    assert findings['generated_candidates'] == 48
    assert findings['unresolved_assignments'] == 3
    assert findings['vocabulary']['installed']
    assert findings['embeddings']['full_vectors_present']
    assert not findings['schedule']['available']
    assert findings['recognition_only_calls'] == 51 * 3 * 10 * 5
    assert findings['full_list_only_recall_plus_recognition_calls'] == 51 * 3 * 10 * 6
    assert findings['both_conditions_recall_plus_recognition_calls'] == 51 * 3 * 10 * 7
