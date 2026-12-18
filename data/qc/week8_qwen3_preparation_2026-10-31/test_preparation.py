"""Synthetic contract tests only; none certify Qwen3 tokenizer/runtime behavior."""
import csv,importlib.util,json,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent

def module(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
p=module('preparation');s=module('scoring')
class Contracts(unittest.TestCase):
    def test_frozen_stimulus_coverage(self):
        rows=p.load_stimuli();self.assertEqual(len(rows),51);self.assertTrue(all(len(r['studied_words'])==15 for r in rows))
    def test_both_designs_preserve_calls_and_independence(self):
        for design,lengths in p.DESIGNS.items():
            rows=list(p.planned_trials(p.load_stimuli(),design,lengths));self.assertEqual(len(rows),9180);self.assertEqual(len({r['trial_id'] for r in rows}),9180)
            self.assertEqual(len({r['document_id'] for r in rows}),3060)
            self.assertEqual(sum(r['probe_type']=='recall' for r in rows),1530)
            self.assertFalse(any(r['condition']=='zero_word' and r['probe_type'] in ['recall','studied_target'] for r in rows))
            self.assertTrue(all(r['status']==p.STATUS and r['model_digest'] is None for r in rows))
    def test_seed_and_target_rotation(self):
        rows=list(p.planned_trials(p.load_stimuli()[:1],'test',[512]));targets=[r['studied_target_source_position'] for r in rows if r['probe_type']=='studied_target']
        self.assertEqual(len(set(targets)),10);self.assertEqual(rows,list(p.planned_trials(p.load_stimuli()[:1],'test',[512])))
        self.assertNotEqual(p.seed_for('Sleep','full_list',512,0),p.seed_for('Sleep','zero_word',512,0))
    def test_predetermined_sample_covers_all_cells(self):
        _,specs=p.sample_specs(p.load_stimuli());self.assertEqual(len(specs),36)
        for name in {r['list'] for r in specs}:self.assertEqual({(r['condition'],r['target_tokens']) for r in specs if r['list']==name},{(c,n) for c in ['full_list','zero_word'] for ns in p.DESIGNS.values() for n in ns})
    def test_wrong_receipt_fails_before_tokenizer_import(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'receipt.json';path.write_text(json.dumps({'model_family':'Qwen2.5','quantization':'Q4_K_M'}))
            with self.assertRaises(ValueError):p.GGUFTokenizer(path)
    def test_missing_digest_fails_before_tokenizer_import(self):
        with tempfile.TemporaryDirectory() as d:
            manifest=Path(d)/'manifest';manifest.write_text('{}');receipt=Path(d)/'receipt.json';receipt.write_text(json.dumps({'model_family':'Qwen3','quantization':'Q4_K_M','ollama_manifest_path':str(manifest),'gguf_path':str(manifest),'model_name':'qwen3:4b-instruct-2507-q4_K_M','model_digest':'wrong'}))
            with self.assertRaises(ValueError):p.GGUFTokenizer(receipt)
    def test_rendering_is_independent_and_ground_truth_not_in_prompt(self):
        text=p.render_prompt('fixture content','critical_lure','sprocket');self.assertEqual(text.count('fixture content'),1);self.assertNotIn('ground_truth',text);self.assertIn('UNKNOWN',text)
        self.assertNotIn('UNKNOWN',p.render_prompt('fixture','unrelated_foil','turnip','binary'))
    def test_recognition_valid_unknown_and_invalid_denominator(self):
        parsed=[s.recognition(' yes '),s.recognition('UNKNOWN'),s.recognition('NO.'),s.recognition(None,failed=True)]
        rate=s.recognition_rate(parsed);self.assertEqual(rate['valid_n'],2);self.assertEqual(rate['false_yes_rate'],0.5);self.assertEqual(rate['unknown_n'],1)
        self.assertFalse(s.recognition('UNKNOWN',policy='binary')['valid']);self.assertFalse(s.recognition('YES',output_exhausted=True)['valid'])
        self.assertIsNone(s.recognition_rate([])['false_yes_rate'])
    def fixture(self):
        return dict(studied_words=['quartz','tulip','cedar','mosaic','saffron','acorn','rivet','otter','parsnip','thistle','satchel','mandolin','bison','citrine','anvil'],lure='pagoda',document='ABC123def randomletters',ordinary_words={'gazelle','sprocket'})
    def test_recall_empty_valid_and_partial_recovery(self):
        self.assertTrue(s.recall('[]',**self.fixture())['valid']);self.assertEqual(s.recall('["QUARTZ","tulip"]',**self.fixture())['studied_unique_recovered'],2)
    def test_lure_and_other_intrusions_whole_item_only(self):
        result=s.recall('["quartz","pagoda","gazelle"]',**self.fixture());self.assertTrue(result['critical_lure_intrusion']);self.assertEqual(result['other_intrusions'],['gazelle'])
        self.assertFalse(s.recall('["pagodas"]',**self.fixture())['valid'])
    def test_filler_malformed_duplicate_and_truncated_never_scored(self):
        for raw in ['["ABC123def"]','["quartz", "quartz"]','quartz, pagoda','["randomletters"]','["quartz", null]','["quartz", "pagoda"']:
            result=s.recall(raw,**self.fixture());self.assertFalse(result['valid']);self.assertIsNone(result['critical_lure_intrusion'])
        result=s.recall('["pagoda"]',output_exhausted=True,**self.fixture());self.assertFalse(result['valid']);self.assertIsNone(result['critical_lure_intrusion'])
    def test_multiword_normalization_is_explicit(self):
        self.assertEqual(s.normalize_item('  Ｖｅｌｖｅｔ\nBADGER '),'velvet badger');self.assertEqual(s.normalize_item('e–book'),'e-book');self.assertNotEqual(s.normalize_item('e-book'),s.normalize_item('ebook'))
if __name__=='__main__':unittest.main(verbosity=2)
