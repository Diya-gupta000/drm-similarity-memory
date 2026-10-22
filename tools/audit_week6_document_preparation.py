"""Record mock integration evidence and actual-Qwen blockers without inference."""
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path
from tools.propose_week6_foils import ROOT,OUT,sha
from tools.prepare_week6_approval_document import main as approval

D=OUT/'approval_and_integration_2026-10-20'

def main():
    approval()
    spec=importlib.util.spec_from_file_location('document_preparation_fixtures',ROOT/'tests/test_transformer_document_preparation.py')
    fixtures=importlib.util.module_from_spec(spec);spec.loader.exec_module(fixtures)
    policy=fixtures.get_policy();results=[]
    for name in ['Long','Man','Slow']:
        for condition in ['full_list','zero_word']:
            for length in [512,2048,4096]:
                first=fixtures.run(policy,name,condition,length);second=fixtures.run(policy,name,condition,length)
                assert first==second
                digest=hashlib.sha256(json.dumps(first,sort_keys=True,separators=(',',':')).encode()).hexdigest()
                results.append({'list':name,'condition':condition,'target_fake_tokens':length,
                    'observed_fake_document_tokens':first['document_token_count'],
                    'intentional_study_occurrences':first['attempts'][-1]['lexical']['intentional_occurrences'],
                    'prompt_budgets':first['attempts'][-1]['prompt_budgets'],'repeat_equal':True,'repeat_sha256':digest})
    path=D/'mock_document_preparation_checks.json'
    content={'kind':'MOCK CHARACTER-TOKENIZER FIXTURES ONLY — NOT QWEN DOCUMENTS OR QWEN TOKEN COUNTS',
        'fixture_count':18,'all_repeat_equal':True,'results':results,
        'input_manifest_sha256':sha(OUT/'provisional_51_2026-10-20/foil_manifest_51.csv'),
        'code_sha256':{p:sha(ROOT/p) for p in ['tools/prepare_transformer_documents.py','tools/document_contamination.py','experiments/transformer_comparison.py','tests/test_transformer_document_preparation.py']}}
    raw=json.dumps(content,indent=2,ensure_ascii=False)+'\n'
    path.write_text(raw)
    assert json.dumps(content,indent=2,ensure_ascii=False)+'\n'==raw
    deps={m:bool(importlib.util.find_spec(m)) for m in ['transformers','tokenizers','torch']}
    file_list=subprocess.run(['rg','--files','--hidden','-g','!.git/**','-g','!.venv/**'],cwd=ROOT,text=True,capture_output=True,check=True).stdout.splitlines()
    assets=[p for p in file_list if 'qwen' in p.lower() and Path(p).name in ['tokenizer.json','tokenizer_config.json','config.json']]
    report={'integration_before':'No document generator or validator call in transformer placeholder.',
        'integration_after':'Transformer entry point delegates to mandatory data-only preparation gate; mock-tested. Filler/placement factory, actual tokenizer and prompt configuration must still be supplied.',
        'project_runtime_dependencies':deps,'repository_qwen_tokenizer_asset_paths':assets,
        'default_huggingface_hub_exists':(Path.home()/'.cache/huggingface/hub').exists(),
        'actual_qwen_documents_generated':0,'qwen_responses_collected':0,
        'actual_document_tests':{name:'BLOCKED / NOT RUN' for name in ['qwen_tokenizer_lengths','decoded_qwen_study_order','actual_document_contamination','actual_chat_prompt_token_counts','actual_generation_capacity','actual_qwen_tokenizer_repeatability']},
        'blockers':['No Qwen tokenizer package/assets in inspected project/runtime/default cache; no pinned local revision supplied.',
            'No implemented/selected natural filler source and placement factory.',
            'No finalized recognition/recall prompt wording, studied-target rotation, actual model context limit or per-call generation reservations.',
            'Foils and uniform ±1.00 / shortening policy remain unapproved; latest revised ASI schedule file unavailable.'],
        'mock_fixture_report':str(path.relative_to(ROOT)),
        'multiword_scope':'Current 51 lists contain single-token study entries. Original excluded-list phrases and components are protected globally; adversarial phrase/boundary tests reject them. No expanded dataset or intentional multiword-list support is claimed.',
        'human_approval':'NONE; blank Phoebe/Diya fields for 9 decisions and 51 assignments',
        'sources':{'chat_template_API':'https://huggingface.co/docs/transformers/chat_templating'},
        'preserved_manifest_sha256':sha(OUT/'provisional_51_2026-10-20/foil_manifest_51.csv')}
    (D/'integration_report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('18 mock preparation checks reproduce; actual Qwen-tokenizer sample BLOCKED, zero actual documents/responses.')

if __name__=='__main__':
    import sys
    if '--reproduce' in sys.argv:
        names=['scientific_approval_sheet.md','mock_document_preparation_checks.json','integration_report.json']
        before={n:sha(D/n) for n in names}
        subprocess.run([sys.executable,'-B','-m','tools.audit_week6_document_preparation'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
        files={n:{'before':before[n],'after':sha(D/n)} for n in names}
        result={'all_equal':all(r['before']==r['after'] for r in files.values()),'files':files,
            'scope':'Blank approval document and mock-tokenizer/availability reports. No actual Qwen tokenizer or generated-document validation.'}
        (D/'reproducibility.json').write_text(json.dumps(result,indent=2)+'\n')
        assert result['all_equal']
    else:main()
