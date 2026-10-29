"""Portable release checks; no external caches, candidate selection or outcomes."""
import json
import unittest
from tools.verify_week6_release import verify, RELEASE, BUNDLE, read, sha

class FrozenReleaseTests(unittest.TestCase):
    def test_portable_screening_and_frozen_hashes(self):
        report=verify()
        self.assertEqual(report['unique_approved_foils'],51)
        self.assertLess(report['maximum_score_difference'],1e-10)
        self.assertGreater(report['protected_human_files_verified'],50)
    def test_only_release_subset_is_bundled(self):
        proof=read(BUNDLE/'screening_evidence.json')
        self.assertEqual(len(proof['rows']),51)
        self.assertEqual(sha(BUNDLE/'release_screening_vectors.npz'),proof['vectors_sha256'])
    def test_original_approvals_remain_frozen(self):
        receipt=read(RELEASE/'freeze_receipt.json')
        self.assertEqual(receipt['status'],'FROZEN')
        self.assertEqual(receipt['manifest_sha256'],'38814fc51ffb2377cf18a63fec9d77f4ae8714dca2b4f8314aea088dcb0a94e1')
    def test_main_provenance_differences_are_explicit(self):
        evidence=read(BUNDLE/'main_human_baseline.json')
        self.assertEqual(len(evidence['preexisting_base_differences']),7)
        item=next(x for x in evidence['preexisting_base_differences'] if x['path']=='results/item_level.csv')
        self.assertIn('all scientific columns are identical',item['classification'])
