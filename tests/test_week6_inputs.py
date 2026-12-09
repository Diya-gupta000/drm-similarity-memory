"""Regression checks for the dated audit, not new scientific inclusion rules."""
from tools.audit_week6_inputs import build_audit


def test_frozen_week6_audit():
    matched, inventory, support, evidence = build_audit()
    assert (evidence['original_lists'], len(inventory), len(matched)) == (55, 51, 765)
    assert set(support.loc[~support.included, 'list']) == {'Army', 'Citizen', 'City', 'Rubber'}
    assert all(evidence['source_copy_byte_matches'].values())
    assert not evidence['matched_multiword_rows']
    assert inventory.proposed_foil.eq('').all()
    assert inventory.status.eq('PROPOSED').all()
    assert evidence['recognition_only_calls'] == 7650
    assert evidence['full_list_recall_plus_recognition_calls'] == 9180
    assert evidence['both_conditions_recall_plus_recognition_calls'] == 10710
