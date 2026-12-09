"""Final desk-review safeguards without collecting any experimental outcomes."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from finalize_week6_pos_review import DEST,SOURCE,AMBIGUOUS,REVIEWS
from prepare_week6_noun_revision import Q,csv_rows,wordnet,protected_words,sha


class FinalPOSReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=csv_rows(DEST/'final_pos_matched_51_proposed.csv')
        cls.by_name={r['DRM list']:r for r in cls.rows}
        cls.previous={r['DRM list']:r for r in json.loads((SOURCE/'proposed_pos_matched_data.json').read_text())}
        cls.ix,_,_=wordnet()

    def test_all51_source_identities_order_and_lures(self):
        a=defaultdict(list)
        for r in csv_rows(ROOT/'data/v1.0/appendix_a.csv'):
            a[r['list']].append((int(r['position']),r['word']))
        b={r['critical_item'] for r in csv_rows(ROOT/'data/v1.0/appendix_b.csv')}
        self.assertEqual(len(self.rows),51)
        self.assertEqual(set(self.by_name),set(a)-{'Army','Citizen','City','Rubber'})
        for r in self.rows:
            self.assertEqual(r['Critical lure'],r['DRM list'].casefold())
            self.assertIn(r['Critical lure'],b)
            words=r['All 15 studied words'].split(' | ')
            self.assertEqual(len(words),15)
            self.assertEqual(words,[w for _,w in sorted(a[r['DRM list']])])

    def test_50_unique_proposals_long_blank_not_forced(self):
        assigned=[r['Proposed foil'] for r in self.rows if r['Proposed foil']]
        self.assertEqual(len(assigned),50)
        self.assertEqual(len(set(assigned)),50)
        self.assertEqual(self.by_name['Long']['Proposed foil'],'')
        self.assertIn('UNRESOLVED',self.by_name['Long']['Assignment status'])
        for key in ['Foil POS','Maximum cosine','Mean cosine','Word-length difference','Zipf frequency difference']:
            self.assertEqual(self.by_name['Long'][key],'')

    def test_protected_variants_and_dictionary_intended_pos(self):
        forbidden=protected_words()
        for r in self.rows:
            w=r['Proposed foil']
            if not w:continue
            self.assertNotIn(w,forbidden)
            target=r['Recommended intended POS']
            self.assertTrue(w in self.ix[target] or (w=='ebook' and target=='noun'))

    def test_all_numerics_from_independent_cache_recalculation(self):
        cache=np.load(Q/'final_resolution_2026-10-20/vectors.npz',allow_pickle=False)
        vectors=dict(zip(cache['tokens'],cache['vectors']))
        frequencies=dict(json.loads((Q/'foil_candidate_pool.json').read_text()))
        screening=json.loads((DEST/'selected_screening.json').read_text())
        self.assertEqual(len(screening),50)
        for r in self.rows:
            w=r['Proposed foil']
            if not w:continue
            refs=[r['Critical lure']]+[s.casefold() for s in r['All 15 studied words'].split(' | ')]
            values=np.array([vectors[w]@vectors[ref] for ref in refs])
            self.assertEqual(len(screening[r['DRM list']]['all_16_cosines']),16)
            self.assertEqual(abs(len(w)-len(r['Critical lure'])),int(r['Word-length difference']))
            self.assertLessEqual(int(r['Word-length difference']),1)
            self.assertEqual(float(r['Foil Zipf']),frequencies[w])
            self.assertAlmostEqual(abs(float(r['Lure Zipf'])-frequencies[w]),float(r['Zipf frequency difference']),12)
            self.assertLessEqual(float(r['Zipf frequency difference']),1)
            self.assertLessEqual(values.max(),.2)
            self.assertLessEqual(values.mean(),.1)
            self.assertAlmostEqual(values.max(),float(r['Maximum cosine']),12)
            self.assertAlmostEqual(values.mean(),float(r['Mean cosine']),12)

    def test_exact20_independent_reviews_and_original_score_preservation(self):
        review=json.loads((DEST/'independent_flagged20_review.json').read_text())
        self.assertEqual(len(review),20)
        self.assertEqual({r['list'] for r in review},{n for n,r in self.previous.items() if r['Recommendation']=='NEEDS HUMAN REVIEW'})
        self.assertEqual(Counter(r['recommendation'] for r in review),{'ACCEPT':9,'REJECT':1,'NEEDS JOINT DECISION':10})
        for r in review:
            self.assertEqual(r['studied_words'],self.previous[r['list']]['All 15 studied words'])
            self.assertEqual(r['max_cosine'],self.previous[r['list']]['Maximum GloVe cosine'])
            self.assertEqual(r['mean_cosine'],self.previous[r['list']]['Mean GloVe cosine'])
            self.assertTrue(r['numerical_pass'])

    def test_rejected_labor_replaced_without_confusing_historical_review(self):
        music=self.by_name['Music']
        self.assertEqual(music['Prior POS proposal foil'],'labor')
        self.assertEqual(music['Prior pairing review outcome'],'REJECT')
        self.assertEqual(music['Proposed foil'],'trust')
        self.assertEqual(music['Review recommendation'],'ACCEPT')
        self.assertIn('work/labor songs',REVIEWS['Music'][1])
        self.assertEqual(music['Original PDF-reviewed foil'],'fuel')

    def test_seven_interpretations_and_one_explicit_proposed_change(self):
        self.assertEqual(set(AMBIGUOUS),{'Command','Sleep','Smell','Smoke','Whistle','Wish','Swift'})
        changed=[r['DRM list'] for r in self.rows if r['Recommended intended POS']!=r['Previously documented intended POS']]
        self.assertEqual(changed,['Wish'])
        wish=self.by_name['Wish']
        self.assertEqual(wish['Recommended intended POS'],'verb')
        self.assertEqual(wish['Previously documented intended POS'],'noun')
        self.assertEqual(wish['Proposed foil'],'blog')
        self.assertIn('PROPOSED',wish['POS interpretation change'])
        self.assertIn('blog',self.ix['verb'])
        self.assertIn('Jonathan',AMBIGUOUS['Swift']['reason'])

    def test_fresh_long_result_and_unadopted_frequency_sensitivity(self):
        current=json.loads((DEST/'long_current_rules.json').read_text())
        self.assertEqual({r['candidate'] for r in current},{'hey','okay','wow','app','click','dude'})
        self.assertEqual({r['candidate'] for r in current if 'adj' in r['dictionary_POS']},{'okay'})
        sensitivity=json.loads((DEST/'long_frequency_sensitivity_NOT_ADOPTED.json').read_text())
        self.assertEqual(sensitivity[0]['candidate'],'dumb')
        self.assertEqual(sensitivity[0]['zipf_gap'],1.27)
        self.assertTrue(all(r['zipf_gap']>1 for r in sensitivity))
        self.assertNotIn('dumb',{r['Proposed foil'] for r in self.rows})
        source=json.loads((DEST/'long_search_provenance.json').read_text())
        self.assertEqual(source['canonical_glove_sha256'],'91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed')

    def test_global_matching_certificate_has_empty_long_neighborhood(self):
        proof=json.loads((DEST/'global_matching_certificate.json').read_text())
        self.assertEqual(proof['maximum_matching'],50)
        self.assertEqual(proof['unmatched_lists'],['Long'])
        self.assertEqual(proof['options_per_list']['Long'],0)
        self.assertTrue(all(count>0 for n,count in proof['options_per_list'].items() if n!='Long'))

    def test_independent_window_king_accept_advice_only(self):
        for name,word in [('Window','salary'),('King','fuel')]:
            r=self.by_name[name]
            self.assertEqual(r['Proposed foil'],word)
            self.assertEqual(r['Review recommendation'],'ACCEPT')
            self.assertIn('Independent ACCEPT recommendation',r['Lexical/semantic concerns and rationale'])
            self.assertIn('NOT APPROVED',r['Assignment status'])

    def test_original_decisions_preserved_and_all_final_fields_blank(self):
        for r in self.rows:
            old=self.previous[r['DRM list']]
            for key in ['Original PDF-reviewed foil','Original Phoebe decision','Original Diya decision']:
                self.assertEqual(r[key],old[key])
            for key in ['Final Phoebe approval','Final Phoebe notes','Final Diya approval','Final Diya notes']:
                self.assertEqual(r[key],'')
            self.assertIn('NOT APPROVED',r['Assignment status'])
            if 'reject' in [r['Original Phoebe decision'],r['Original Diya decision']]:
                self.assertNotEqual(r['Proposed foil'],r['Original PDF-reviewed foil'])

    def test_frozen_data_results_and_prior_packages_hashes(self):
        preserved=json.loads((DEST/'preservation_baseline.json').read_text())
        self.assertTrue(any('pos_matching_2026-10-21/scientific_approval_sheet.md' in p for p in preserved))
        for filename,digest in preserved.items():
            p=Path(filename)
            self.assertEqual(sha(p if p.is_absolute() else ROOT/p),digest,filename)

    def test_csv_roundtrip_and_scientific_decision_blanks(self):
        expected=json.loads((DEST/'final_manifest_data.json').read_text())
        for actual,original in zip(self.rows,expected):
            for key,value in original.items():
                if isinstance(value,(int,float)):self.assertEqual(float(actual[key]),value)
                else:self.assertEqual(actual[key],value)
        text=(DEST/'final_scientific_decisions.md').read_text()
        self.assertEqual(text.count('Phoebe: [ ] Approve; notes: ______'),9)
        self.assertEqual(text.count('Diya: [ ] Approve; notes: ______'),9)
        self.assertNotIn('[x]',text.lower())
        self.assertIn('before Qwen outcomes',text)
        self.assertIn('NOT ADOPTED',text)

    def test_final_counts_no_approval_or_claim_of_complete_set(self):
        self.assertEqual(Counter(r['Review recommendation'] for r in self.rows),{'ACCEPT':40,'NEEDS JOINT DECISION':11})
        report=json.loads((DEST/'summary.json').read_text())
        self.assertFalse(report['ready_to_freeze'])
        self.assertEqual(report['assigned_proposals'],50)
        self.assertEqual(report['jointly_approved'],0)


if __name__=='__main__':unittest.main()
