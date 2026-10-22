"""POS policy, known counterexamples, preservation and full-precision screening."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from prepare_week6_pos_matching import DEST,SOURCE,ADJECTIVES,AMBIGUOUS,INTENT,OPTIONS,rank
from prepare_week6_noun_revision import Q,wordnet,protected_words,csv_rows,sha


class POSMatchingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=csv_rows(DEST/'proposed_pos_matched_51.csv')
        cls.audit=csv_rows(DEST/'critical_lure_pos_audit_51.csv')
        cls.previous={r['DRM list']:r for r in json.loads((SOURCE/'noun_manifest_data.json').read_text())}
        cls.ix,_,_=wordnet()

    def test_exact_source_mappings_and_studied_order(self):
        a=defaultdict(list)
        for r in csv_rows(ROOT/'data/v1.0/appendix_a.csv'):
            a[r['list']].append((int(r['position']),r['word']))
        lures={r['critical_item'] for r in csv_rows(ROOT/'data/v1.0/appendix_b.csv')}
        self.assertEqual(len(self.rows),51)
        self.assertEqual({r['DRM list'] for r in self.rows},set(a)-{'Army','Citizen','City','Rubber'})
        for r in self.rows:
            self.assertEqual(r['Critical lure'],r['DRM list'].casefold())
            self.assertIn(r['Critical lure'],lures)
            self.assertEqual(r['All 15 studied words'].split(' | '),[w for _,w in sorted(a[r['DRM list']])])
            self.assertEqual(len(r['All 15 studied words'].split(' | ')),15)

    def test_dictionary_pos_and_explicit_contextual_ambiguity(self):
        categories=Counter(r['Contextual category'] for r in self.audit)
        self.assertEqual(categories,{'NOUN':34,'ADJECTIVE':10,'AMBIGUOUS':7})
        for r in self.rows:
            w=r['Proposed foil'];p=r['Intended lure POS']
            self.assertEqual(p,INTENT[r['DRM list']][0])
            self.assertTrue(w in self.ix[p] or (w=='ebook' and p=='noun'))
            if r['DRM list'] in AMBIGUOUS:
                self.assertIn('LURE AMBIGUOUS',r['Part-of-speech compatibility'])
                self.assertEqual(r['Recommendation'],'NEEDS HUMAN REVIEW')
        swift=next(r for r in self.audit if r['DRM list']=='Swift')
        self.assertIn('proper noun',swift['Predominant/contextual interpretation'])

    def test_previous_noun_only_errors_are_detected(self):
        self.assertEqual({r['DRM list'] for r in self.audit if r['Previous POS compatibility']=='MISMATCH'},(ADJECTIVES-{'Long'})|{'Swift'})
        self.assertEqual(sum(r['Previous POS compatibility'].startswith('COMPATIBLE') for r in self.audit),40)
        self.assertEqual(sum(r['Previous POS compatibility']=='UNRESOLVED' for r in self.audit),1)

    def test_uniqueness_and_all55_global_variant_exclusions(self):
        words=[r['Proposed foil'] for r in self.rows]
        self.assertEqual(len(set(words)),51)
        self.assertFalse(set(words)&protected_words())
        for r in self.rows:
            self.assertNotIn(r['Proposed foil'],[s.casefold() for s in r['All 15 studied words'].split(' | ')])

    def test_every_numerical_guard_recomputed_against_all16(self):
        cache=np.load(Q/'final_resolution_2026-10-20/vectors.npz',allow_pickle=False)
        v=dict(zip(cache['tokens'],cache['vectors']))
        frequencies=dict(json.loads((Q/'foil_candidate_pool.json').read_text()))
        screening=json.loads((DEST/'selected_screening.json').read_text())
        for r in self.rows:
            word=r['Proposed foil'];lure=r['Critical lure']
            refs=[lure]+[s.casefold() for s in r['All 15 studied words'].split(' | ')]
            scores=np.array([v[word]@v[ref] for ref in refs])
            self.assertEqual(len(screening[r['DRM list']]['all_16_cosines']),16)
            self.assertEqual(abs(len(word)-len(lure)),int(r['Word-length difference']))
            self.assertLessEqual(int(r['Word-length difference']),1)
            self.assertEqual(frequencies[word],float(r['Foil Zipf']))
            self.assertAlmostEqual(abs(float(r['Lure Zipf'])-frequencies[word]),float(r['Zipf frequency difference']),12)
            self.assertLessEqual(float(r['Zipf frequency difference']),1)
            self.assertLessEqual(scores.max(),.2)
            self.assertLessEqual(scores.mean(),.1)
            self.assertAlmostEqual(scores.max(),float(r['Maximum GloVe cosine']),12)
            self.assertAlmostEqual(scores.mean(),float(r['Mean GloVe cosine']),12)

    def test_long_is_adjective_but_not_silently_cleared(self):
        pool=json.loads((DEST/'long_complete_numerical_pool.json').read_text())
        self.assertEqual({r['candidate'] for r in pool if r['candidate'] in self.ix['adj']},{'okay'})
        long=next(r for r in self.rows if r['DRM list']=='Long')
        self.assertEqual(long['Proposed foil'],'okay')
        self.assertEqual(long['Intended lure POS'],'adj')
        self.assertEqual(long['Recommendation'],'UNRESOLVED')
        self.assertIn('CONDITIONAL',long['Operational eligibility'])
        strict=json.loads((DEST/'strict_lexical_manifest_50.json').read_text())
        self.assertEqual(len(strict),50)
        self.assertNotIn('Long',{r['DRM list'] for r in strict})

    def test_window_singular_cannot_be_silently_substituted(self):
        versions={r['candidate']:r for r in json.loads((DEST/'window_version_validation.json').read_text())}
        self.assertFalse(versions['skill']['numerical_pass'])
        self.assertGreater(versions['skill']['max_cosine'],.2)
        self.assertEqual(versions['skill']['closest_reference'],'screen')
        self.assertTrue(versions['skills']['numerical_pass'])
        self.assertTrue(versions['salary']['numerical_pass'])
        window=next(r for r in self.rows if r['DRM list']=='Window')
        self.assertEqual(window['Proposed foil'],'salary')
        self.assertEqual(window['Original PDF-reviewed foil'],'skill')
        self.assertEqual(window['Original Phoebe decision'],'reject')

    def test_king_common_noun_replacement_and_lure_semantics(self):
        king=next(r for r in self.rows if r['DRM list']=='King')
        self.assertEqual(king['Previous noun-only foil'],'cool')
        self.assertEqual(king['Proposed foil'],'fuel')
        self.assertEqual(king['Intended lure POS'],'noun')
        self.assertIn('fuel',self.ix['noun'])
        self.assertIn('cool',self.ix['noun']) # not falsely called adjective-only

    def test_historical_decisions_never_transfer_or_change(self):
        for r in self.rows:
            source=self.previous[r['DRM list']]
            for new,old in [('Original PDF-reviewed foil','PDF reviewed foil'),('Original Phoebe decision','Original Phoebe decision'),('Original Diya decision','Original Diya decision')]:
                self.assertEqual(r[new],source[old])
            for key in ['New Phoebe approval','New Phoebe notes','New Diya approval','New Diya notes']:
                self.assertEqual(r[key],'')
            self.assertIn('NOT APPROVED',r['Scientific approval status'])
            if 'reject' in [r['Original Phoebe decision'],r['Original Diya decision']]:
                self.assertNotEqual(r['Proposed foil'],r['Original PDF-reviewed foil'])

    def test_review_flags_and_no_semantic_proof_claim(self):
        report=(DEST/'pos_matching_review.md').read_text()
        for flag in ['before Qwen outcomes','not modern corpus POS probabilities','King of Cool','cold-case','Blank Space','Cruel Summer','No semantic-relatedness PASS','strict_lexical_manifest_50.json']:
            self.assertIn(flag,report)
        alternatives=json.loads((DEST/'alternatives.json').read_text())
        for r in alternatives:
            self.assertTrue(r['review'])
            if r['qualitative_tier']==2:
                self.assertFalse(r['selected'])

    def test_seed_tie_breaks_and_fixed_preference_tiers(self):
        for r in json.loads((DEST/'alternatives.json').read_text()):
            self.assertEqual(r['seed_tie_sha256'],hashlib.sha256(f'20261019|{r["list"]}|{r["candidate"]}'.encode()).hexdigest())
            self.assertEqual(r['qualitative_tier'],OPTIONS[r['list']][r['candidate']])
            if r['selected']:
                self.assertEqual(r['qualitative_tier'],0)
        provenance=json.loads((DEST/'provenance.json').read_text())
        self.assertIn('strict',provenance['POS_policy'])
        self.assertIn('CONDITIONAL',next(r for r in self.rows if r['DRM list']=='Long')['Lexical concerns'])

    def test_previous_package_frozen_data_and_results_hashes(self):
        baseline=json.loads((DEST/'preservation_baseline.json').read_text())
        self.assertTrue(any('noun_only_2026-10-21/scientific_approval_sheet' in p for p in baseline))
        for filename,digest in baseline.items():
            p=Path(filename)
            self.assertEqual(sha(p if p.is_absolute() else ROOT/p),digest,filename)

    def test_csv_round_trip_and_scientific_sheet_fields(self):
        expected=json.loads((DEST/'proposed_pos_matched_data.json').read_text())
        for actual,wanted in zip(self.rows,expected):
            for key,value in wanted.items():
                if isinstance(value,(int,float)):
                    self.assertEqual(float(actual[key]),value)
                else:self.assertEqual(actual[key],value)
        sheet=(DEST/'scientific_approval_sheet.md').read_text()
        self.assertEqual(sheet.count('Phoebe: [ ] Approve; notes: ______'),61)
        self.assertEqual(sheet.count('Diya: [ ] Approve; notes: ______'),61)
        self.assertNotIn('[x]',sheet.lower())

    def test_status_totals_and_conditional_completeness(self):
        counts=Counter(r['Recommendation'] for r in self.rows)
        self.assertEqual(counts,{'ACCEPT RECOMMENDATION':30,'NEEDS HUMAN REVIEW':20,'UNRESOLVED':1})
        summary=json.loads((DEST/'summary.json').read_text())
        self.assertFalse(summary['ready_to_freeze'])
        self.assertEqual(summary['remaining_working_POS_mismatches'],0)
        self.assertEqual(summary['ambiguous_lure_rows'],7)


if __name__=='__main__':unittest.main()
