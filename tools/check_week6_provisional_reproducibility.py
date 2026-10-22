"""Rebuild only new proposed artifacts; exercise synthetic document gates twice."""
import json
import subprocess
import sys
from tools.prepare_week6_provisional_manifest import DEST,ROOT
from tools.propose_week6_foils import sha
from tools.document_contamination import load_policy,assemble,validate_document,VERSION

def synthetic_report():
    policy=load_policy(ROOT,DEST/'foil_manifest_51.csv');results=[]
    for name,words in sorted(policy['lists'].items()):
        parts=[{'text':'zqxv ; '}]
        for pos,w in enumerate(words,1):parts.extend([{'text':w,'position':pos},{'text':' ; zqxv ; '}])
        text,spans=assemble(parts)
        for condition,doc,insertions in [('full_list',text,spans),('zero_word','zqxv ; zqxv',[]),('zero_word','app',[])]:
            results.append({'list':name,'condition':condition,'expected_clean':doc!='app',
                'validation':validate_document(doc,name,condition,insertions,policy)})
    assert all(r['expected_clean']==r['validation']['passed'] for r in results)
    return {'kind':'SYNTHETIC VALIDATOR FIXTURES ONLY; NOT GENERATED QWEN DOCUMENTS',
        'clean_fixture_checks':102,'intentionally_contaminated_fixture_checks':51,'all_expected_results':True,
        'code_sha256':sha(ROOT/'tools/document_contamination.py'),'policy_version':VERSION,'input_sha256':policy['input_sha256'],'results':results}

def main():
    report=DEST/'synthetic_contamination_checks.json'
    report.write_text(json.dumps(synthetic_report(),indent=2)+'\n')
    names=['manifest_data.json','validation_summary.json','foil_manifest_51.csv','synthetic_contamination_checks.json']
    before={n:sha(DEST/n) for n in names}
    subprocess.run([sys.executable,'-B','-m','tools.prepare_week6_provisional_manifest'],check=True,stdout=subprocess.DEVNULL)
    node=ROOT.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
    subprocess.run([str(node),'tools/build_week6_provisional_manifest.mjs'],check=True,stdout=subprocess.DEVNULL)
    report.write_text(json.dumps(synthetic_report(),indent=2)+'\n')
    files={n:{'before':before[n],'after':sha(DEST/n)} for n in names}
    passed=all(r['before']==r['after'] for r in files.values())
    (DEST/'reproducibility.json').write_text(json.dumps({'all_equal':passed,'files':files,
        'scope':'New manifest typed data + authored CSV + summary + synthetic validator reports; previous all51 policy search reproduction retained separately.'},indent=2)+'\n')
    assert passed

if __name__=='__main__':main()
