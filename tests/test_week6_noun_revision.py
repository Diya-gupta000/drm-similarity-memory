"""Checks for the noun revision; no experimental response collection."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from prepare_week6_noun_revision import (DEST,Q,PDF,CSV,WN,GRAMMAR_FAIL,
    decisions_from_pdf, protected_words, sha, wordnet, csv_rows)


class NounRevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=csv_rows(DEST/'proposed_noun_only_51.csv')
        cls.audit=csv_rows(DEST/'foil_pos_audit_51.csv')
        cls.old={r['DRM list']:r for r in csv_rows(Q/'provisional_51_2026-10-20/foil_manifest_51.csv')}
        cls.decisions=decisions_from_pdf(PDF)

    def test_exact_51_and_source_mappings(self):
        self.assertEqual(len(self.rows),51)
        self.assertEqual(len(self.audit),51)
        self.assertEqual({r['DRM list'] for r in self.rows},set(self.old))
        for r in self.rows:
            old=self.old[r['DRM list']]
            self.assertEqual(r['Critical lure'],old['Critical lure'])
            self.assertEqual(r['All 15 studied words'],old['All 15 studied words'])
            self.assertEqual(len(r['All 15 studied words'].split(' | ')),15)
            self.assertEqual(r['Original proposed foil'],old['Proposed foil'])

    def test_original_scores_preserved_verbatim(self):
        for r in self.audit:
            old=self.old[r['DRM list']]
            for a,b in [('Original length gap','Word-length difference'),('Original Zipf gap','Zipf frequency difference'),('Original maximum cosine','Maximum GloVe cosine'),('Original mean cosine','Mean GloVe cosine')]:
                self.assertEqual(r[a],old[b])

    def test_actual_separate_decisions_and_blank_new_fields(self):
        for r in self.rows:
            source=self.decisions[r['DRM list']]
            self.assertEqual(r['Original Phoebe decision'],source['phoebe'])
            self.assertEqual(r['Original Diya decision'],source['diya'])
            self.assertEqual(r['PDF reviewed foil'],source['reviewed_foil'])
            for key in ['New Phoebe approval','New Phoebe notes','New Diya approval','New Diya notes']:
                self.assertEqual(r[key],'')
            self.assertIn('NOT APPROVED',r['Final approval status'])
        self.assertEqual(self.decisions['Long']['phoebe'],'accept')
        self.assertEqual(self.decisions['Long']['diya'],'reject')
        self.assertEqual(self.decisions['Stove']['phoebe'],'accept?')
        self.assertEqual(self.decisions['Window']['reviewed_foil'],'skill')
        self.assertEqual(self.decisions['Window']['phoebe'],'reject')
        self.assertEqual(self.decisions['Smoke']['phoebe'],'reject')
        self.assertEqual(self.decisions['High']['phoebe'],'')

    def test_rejected_pairings_not_reselected(self):
        for r in self.rows:
            if 'reject' in [r['Original Phoebe decision'],r['Original Diya decision']]:
                self.assertEqual(r['Replacement needed?'],'Yes')
                self.assertNotEqual(r['Proposed foil'],r['Original proposed foil'])
        self.assertFalse(any(d['phoebe']=='accept' and d['diya']=='accept' for d in self.decisions.values()))

    def test_grammar_failures_replaced_without_rare_noun_rescue(self):
        self.assertEqual({r['Original proposed foil'] for r in self.audit if r['Grammatical replacement needed']=='Yes'},GRAMMAR_FAIL)
        self.assertFalse(GRAMMAR_FAIL & {r['Proposed foil'] for r in self.rows})
        self.assertEqual(len(GRAMMAR_FAIL),7)

    def test_uniqueness_protected_global55_and_noun_dictionary(self):
        indices,_,_=wordnet()
        proposed=[r['Proposed foil'] for r in self.rows if r['Proposed foil']]
        self.assertEqual(len(proposed),50)
        self.assertEqual(len(set(proposed)),50)
        self.assertFalse(set(proposed)&protected_words())
        for w in proposed:
            self.assertTrue(w in indices['noun'] or w in {'ebook'},w)

    def test_numerical_scores_independently_recomputed(self):
        cache=np.load(Q/'final_resolution_2026-10-20/vectors.npz',allow_pickle=False)
        vectors=dict(zip(cache['tokens'],cache['vectors']))
        for r in self.rows:
            w=r['Proposed foil']
            if not w:continue
            self.assertEqual(abs(len(w)-len(r['Critical lure'])),int(r['Word-length gap']))
            self.assertLessEqual(int(r['Word-length gap']),1)
            self.assertAlmostEqual(abs(float(r['Lure Zipf'])-float(r['Foil Zipf'])),float(r['Zipf frequency gap']),12)
            self.assertLessEqual(float(r['Zipf frequency gap']),1)
            refs=[r['Critical lure']]+[w.casefold() for w in r['All 15 studied words'].split(' | ')]
            values=np.array([vectors[w]@vectors[ref] for ref in refs])
            self.assertLessEqual(values.max(),.2)
            self.assertLessEqual(values.mean(),.1)
            self.assertAlmostEqual(values.max(),float(r['Maximum GloVe cosine']),12)
            self.assertAlmostEqual(values.mean(),float(r['Mean GloVe cosine']),12)

    def test_long_exhaustive_pool_and_explicit_unresolved(self):
        pool=json.loads((DEST/'long_all_numerical_candidates.json').read_text())
        self.assertEqual({c['candidate'] for c in pool},{'app','click','dude','hey','okay','wow'})
        long=next(r for r in self.rows if r['DRM list']=='Long')
        self.assertEqual(long['Proposed foil'],'')
        self.assertEqual(long['Candidate origin'],'UNRESOLVED')
        self.assertEqual(long['Maximum GloVe cosine'],'')

    def test_preservation_hashes_and_resources(self):
        for filename,digest in json.loads((DEST/'preservation_baseline.json').read_text()).items():
            path=Path(filename)
            self.assertEqual(sha(path if path.is_absolute() else ROOT/path),digest,filename)
        self.assertEqual(sha(WN),'cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59')
        self.assertEqual(sha(ROOT/'data/v1.0/appendix_a.csv'),'baeed8b26f64f0cfbd52610f783aae703b3fa65364c089bfa2cf28d09f58cea1')
        self.assertEqual(sha(ROOT/'data/v1.0/appendix_b.csv'),'24573e8c448404ee85304a2a83ae861b2ee1b4bb51dc23c6dd6b67a712463f36')

    def test_approval_sheet_separate_and_blank(self):
        sheet=(DEST/'scientific_approval_sheet.md').read_text()
        self.assertEqual(sheet.count('Phoebe: [ ] Approve; notes: ______'),60)
        self.assertEqual(sheet.count('Diya: [ ] Approve; notes: ______'),60)
        self.assertNotIn('[x]',sheet.lower())
        for r in self.rows:
            self.assertIn('## '+r['DRM list']+':',sheet)

    def test_report_semantic_limitations_not_claimed_as_proof(self):
        report=(DEST/'noun_replacement_review.md').read_text()
        for text in ['King of Cool','boot mode','circuit training','long click','not proof','Window','accept?']:
            self.assertIn(text,report)

    def test_seed_and_selection_provenance(self):
        provenance=json.loads((DEST/'provenance.json').read_text())
        self.assertEqual(provenance['seed'],20261019)
        self.assertEqual(provenance['ignored_columns'],['Recommendation','Reason'])
        for a in json.loads((DEST/'replacement_alternatives.json').read_text()):
            self.assertEqual(a['rank_seed_sha256'],hashlib.sha256(f'20261019|{a["list"]}|{a["candidate"]}'.encode()).hexdigest())


if __name__=='__main__':
    unittest.main()
