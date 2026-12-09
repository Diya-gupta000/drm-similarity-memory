"""Independent saved-file audit of planning records; no model or responses."""
import csv,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('preparation',HERE/'preparation.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
checks={};stimuli=p.load_stimuli()
for design,lengths in p.DESIGNS.items():
    path=HERE/f'run_manifest_{design}.jsonl';rows=[json.loads(line) for line in path.read_text().splitlines()]
    bydoc={}
    for r in rows:bydoc.setdefault(r['document_id'],[]).append(r)
    assert len(rows)==9180 and len(bydoc)==3060 and len({r['trial_id'] for r in rows})==9180
    assert len({r['list'] for r in rows})==51
    assert {r['document_length'] for r in rows}==set(lengths)
    assert all(len(v)==(4 if v[0]['condition']=='full_list' else 2) for v in bydoc.values())
    assert all(len({r['filler_seed'] for r in v})==1 for v in bydoc.values())
    assert all(r['model_digest'] is None and r['document_sha256'] is None and r['prompt_sha256'] is None and not r['model_name_verified'] for r in rows)
    required={'trial_id','model_name','model_digest','list','condition','document_length','filler_seed','probe_type','target_word','prompt_template_version','expected_ground_truth_label','document_sha256','prompt_sha256','output_token_limit','planned_decoding'}
    assert all(required<=set(r) for r in rows)
    rebuilt=''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in p.planned_trials(stimuli,design,lengths))
    assert rebuilt==path.read_text()
    checks[design]={'planning_checks':'PASS','calls':len(rows),'documents':len(bydoc),'regenerated_planning_file_sha256':hashlib.sha256(rebuilt.encode()).hexdigest(),'identical_replanned_bytes':True,'execution_readiness':'BLOCKED','reason':'All model digests and document/prompt checksums/counts absent; scientific settings unapproved'}
with (HERE/'human_review_worksheet.csv').open() as f:worksheet=list(csv.DictReader(f))
assert len(worksheet)==180 and all(not r['judgment'] and not r['notes'] and not r['reviewer'] and not r['date'] for r in worksheet)
checks['human_review']={'blank_rows':len(worksheet),'blank_integrity':'PASS','actual_review':'BLOCKED: no Qwen3 contexts'}
p.write_json(HERE/'independent_plan_verification.json',checks)
print(json.dumps(checks))
