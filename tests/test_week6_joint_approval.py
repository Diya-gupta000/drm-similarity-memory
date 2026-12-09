"""Read-only checks of the explicitly authorized scientific-approval receipt."""
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import week6_approval as gate
D=gate.Q/'joint_approval_2026-10-21'

class JointApprovalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records=json.loads((D/'approval_records.json').read_text())
        cls.receipt=json.loads((D/'scientifically_approved_51_NOT_FROZEN.json').read_text())
        cls.context=gate.source_context()
    def test_explicit_decisions_and_original_recommendations(self):
        r=self.records
        self.assertEqual(r['assignments']['Long']['selected_foil'],'okay')
        for src in self.context['rows']:
            row=r['assignments'][src['DRM list']]
            self.assertEqual(row['original_proposed_foil'],src['Proposed foil'])
            self.assertEqual(row['original_recommendation'],src['Review recommendation'])
            for who in gate.REVIEWERS:
                self.assertEqual(row[who]['decision'],'approve')
                self.assertTrue(row[who]['reason'])
        self.assertEqual(len(r['history']),137)
    def test_policies_and_schedule_not_fabricated(self):
        for key,row in self.records['policies'].items():
            for who in gate.REVIEWERS:self.assertEqual(row[who]['decision'],'' if key=='schedule_verified' else 'approve')
        self.assertIsNone(self.records['schedule_evidence'])
        self.assertFalse(self.receipt['final_export_ready'])
        self.assertEqual(self.receipt['freeze_status'],'NOT FROZEN')
        self.assertFalse((D/'approved_foil_manifest.json').exists())
    def assert_screening_matches(self, actual, expected):
        self.assertEqual(actual.keys(), expected.keys())
        for key, value in expected.items():
            if key in {"max_cosine", "mean_cosine"}:
                # Equivalent dot products differ in their last bits across BLAS builds.
                self.assertAlmostEqual(actual[key], value, delta=1e-14)
            else:
                self.assertEqual(actual[key], value)

    def test_all_51_revalidate_identically(self):
        actual=gate.validate(self.records,self.context)
        expected=json.loads((D/'validation.json').read_text())
        self.assertEqual({k:v for k,v in actual.items() if k != "scores"},
                         {k:v for k,v in expected.items() if k != "scores"})
        self.assertEqual(actual["scores"].keys(), expected["scores"].keys())
        for name, score in actual["scores"].items():
            self.assert_screening_matches(score, expected["scores"][name])
        self.assertEqual(actual['assigned_foils'],51)
        self.assertEqual(len(actual['scores']),51)
        self.assertEqual(len(actual['issues']),3)
        foils=[r['foil'] for r in self.receipt['assignments']]
        self.assertEqual(len(set(foils)),51)
        self.assertEqual(self.receipt['approval_records_sha256'],gate.sha(D/'approval_records.json'))
        for row in self.receipt['assignments']:
            self.assert_screening_matches(actual['scores'][row['list']], row['screening'])
    def test_original_blank_records_preserved(self):
        self.assertEqual(gate.sha(D/'approval_records_before.json'),gate.sha(gate.DEFAULT_RECORDS))
        old=json.loads(gate.DEFAULT_RECORDS.read_text())
        self.assertEqual(old['history'],[])
        self.assertEqual(old['assignments']['Long']['selected_foil'],'')

if __name__=='__main__':unittest.main()
