"""Verify handoff reproducibility and existing evidence without any foil search."""
import json
import subprocess
import sys
from pathlib import Path
from week6_approval import ROOT,Q,SOURCE,HANDOFF,DEFAULT_RECORDS,sha


def main():
    names=['week6_final_approval_for_phoebe_diya.md','week7_technical_handoff.md',
           'how_to_record_approvals.md','approval_records.json','generated_document_checksums.json','preservation_baseline.json']
    before={name:sha(HANDOFF/name) for name in names}
    subprocess.run([sys.executable,'-B','tools/prepare_week6_approval_handoff.py'],cwd=ROOT,capture_output=True,text=True,check=True)
    after={name:sha(HANDOFF/name) for name in names}
    assert before==after,'Handoff or blank approval records changed on regeneration.'
    prior=json.loads((SOURCE.parent/'reproducibility.json').read_text())
    assert prior['byte_identical']
    for name,h in prior['sha256_before'].items():
        assert h==prior['sha256_after'][name]==sha(SOURCE.parent/name),name
    technical_dir=Q/'qwen_technical_preparation_2026-10-20'
    technical=json.loads((technical_dir/'reproducibility.json').read_text())
    assert technical['all_equal']
    for name,h in technical['files'].items():assert h['before']==h['after']==sha(technical_dir/name),name
    protected=json.loads((HANDOFF/'preservation_baseline.json').read_text())
    for name,h in protected.items():
        path=Path(name);assert sha(path if path.is_absolute() else ROOT/path)==h,name
    records=json.loads(DEFAULT_RECORDS.read_text())
    assert not records['history'] and records['schedule_evidence'] is None
    assert all(not row[who]['decision'] for group in ['policies','assignments'] for row in records[group].values() for who in ['Phoebe','Diya'])
    assert not (HANDOFF/'approved_foil_manifest.json').exists()
    report={'status':'PASS','handoff_files_byte_identical':len(names),'sha256_before':before,'sha256_after':after,
        'existing_final_review_artifacts_verified':len(prior['sha256_before']),
        'existing_tokenizer_artifacts_verified':len(technical['files']),
        'preserved_source_file_count':len(protected),'actual_approval_decisions':0,
        'approved_manifest_generated':False,'foil_search_rerun':False,'Qwen_responses_collected':0}
    (HANDOFF/'reproducibility.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if not k.startswith('sha256_')},indent=2))


if __name__=='__main__':main()
