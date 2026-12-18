from pathlib import Path
from collections import Counter
import csv, json, hashlib, tempfile, sys, os
os.chdir(Path(__file__).resolve().parent)
v=next(Path('docs').glob('asi_nvidia*v0.1.1*'))
p=next(Path('docs').glob('asi_nvidia_12_list_protocol*'))
phase=next(Path('docs').glob('asi_phase3*'))
nano=Path('results/nvidia_nano_omni_recognition')
light=Path('results/nvidia_tagged_recognition')
raw=Path('results/asi_nvidia_12_list_v1/raw_responses')
def rows(f):
    with f.open(newline='') as s: return list(csv.DictReader(s))
def read(f): return json.loads(f.read_bytes())
def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(d): return sha(json.dumps(d,sort_keys=True).encode())
def check_ledger(d):
    for line in (d/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(maxsplit=1)
        assert sha((d/n).read_bytes())==h,(d,n)
check_ledger(v)
check_ledger(p)
sys.path[:0] = [str((v / "operations").resolve()), str(phase.resolve())]
from parallel_collection import prior_archive
from finalize_remaining import reconcile
from replay import independent
h,s=prior_archive()
with tempfile.TemporaryDirectory(dir='.') as scratch:
    historical,audit=reconcile(Path(scratch))
vm=rows(v/'trial_manifest.csv')
pm=rows(p/'trial_manifest.csv')
nm=read(nano/'manifest.json')['calls']
for m in (vm,pm,nm):
    assert len(m)==len({x['call_id'] for x in m})
def hashes(m): return {x['payload_sha256'] for x in m}
def ids(m): return {x['call_id'] for x in m}
vi={x['call_id']:x for x in vm}
assert len(h)==len(ids(h))==586
assert len(historical)==len(ids(historical))==288
assert ids(pm)<=ids(vm)
same_docs=sum(vi[x['call_id']]['document_sha256']==x['document_sha256'] for x in pm)
assert same_docs==288
for name,m,m2 in [('phase3-lightning',pm,vm),('nano-lightning',nm,vm),('nano-phase3',nm,pm)]:
    print(name,'call_ids',len(ids(m)&ids(m2)),'hashes',len(hashes(m)&hashes(m2)),'documents',len({x['document_sha256'] for x in m}&{x['document_sha256'] for x in m2}))
print('Phase 3 shared IDs among completed Lightning',len(ids(h)&ids(pm)))
print('Phase 3 lists',sorted({x['list_id'] for x in pm}))
print('Lightning slot 587',vm[586]['call_id'])
print('Lightning by length',Counter(vi[x['call_id']]['document_tokens'] for x in h))
print('Lightning by task',Counter(vi[x['call_id']]['task'] for x in h))
print('Pilot lists shared by Lightning',sorted({x['list'] for x in nm}&{x['list_id'] for x in vm}))
print('Pilot lists shared by Phase 3',sorted({x['list'] for x in nm}&{x['list_id'] for x in pm}))
n_byid={x['call_id']:x for x in nm}
for x in nm:
    np=read(nano/'payloads'/f"{x['payload_sha256']}.json")
    lp=read(light/'full/payloads'/f"{x['lightning_payload_sha256']}.json")
    assert canonical(np)==x['payload_sha256'] and canonical(lp)==x['lightning_payload_sha256']
    assert np=={**lp,'model':read(nano/'manifest.json')['model']}
    assert sha(np['messages'][1]['content'].split('STUDY_DOCUMENT_START\n')[1].split('\nSTUDY_DOCUMENT_END')[0].encode())==x['document_sha256']
nr=[json.loads(x) for x in (nano/'raw_responses.jsonl').read_text().splitlines()]
assert len(nr)==len({(x['call_id'],x['attempt']) for x in nr})==417
valid={}
for x in nr:
    assert all(x[k]==value for k,value in n_byid[x['call_id']].items())
    if x.get('http_status')==200:
        body=json.loads(x['raw_body'])
        choice,=body['choices']
        label=choice['message']['content'].strip().upper()
        assert label in ('YES','NO') and choice['finish_reason']=='stop'
        assert body['model']==x['model_id']==read(nano/'manifest.json')['model']
        assert body['usage']['prompt_tokens']==x['prompt_tokens']
        assert x['call_id'] not in valid
        valid[x['call_id']]=label
assert len(valid)==404 and set(n_byid)-valid.keys()=={x['call_id'] for x in nr if x.get('http_status') is None}
print('Nano valid, attempts, failed ID',len(valid),len(nr),set(n_byid)-valid.keys())
print('Pilot prompts',np['messages'][0]['content'], np['messages'][1]['content'].split('STUDY_DOCUMENT_START')[0],np['messages'][1]['content'].split('STUDY_DOCUMENT_END')[-1])
pi={x['call_id']:x for x in pm}
stimuli={x['list_id']:x for x in rows(p/'frozen_12_list_manifest.csv')}
old={x['call_id']:x for x in rows(phase/'completed_results/frozen_analysis/scored_trials.csv')}
assert ids(historical)==set(old)
for x in historical:
    t=pi[x['call_id']]
    score=independent(t,x,stimuli[t['list_id']])
    assert score['status']=='valid'
    assert all(old[x['call_id']][k]==str(z) for k,z in score.items() if k!='other_wordlike')
print('Historical independent scores match')
from collections import defaultdict
from tempfile import TemporaryDirectory
import importlib.util
spec=importlib.util.spec_from_file_location('lightning_analysis',v/'analyze.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
assert [x['call_id'] for x in h]==[x['call_id'] for x in vm[:586]]
with TemporaryDirectory() as d:
    target=Path(d)/'scored'
    module.analyze(h,target)
    scores=rows(target/'trial_scores.csv')
    assert Counter(x['status'] for x in scores)=={'valid':586,'missing':3698}
    lightning_stimuli={x['list_id']:x for x in rows(v/'stimuli.csv')}
    for result,record in zip(scores,h):
        trial=vi[record['call_id']]
        score=independent(trial,record,lightning_stimuli[trial['list_id']])
        assert score['status']==result['status']=='valid'
        if trial['task']=='recall':
            assert all(result[k]==str(score[k]) for k in ('correct','lure_trial','exact_in_order','duplicates','foil_mentions'))
        else:
            assert result['yes']==str(int(score['label']=='YES'))
    assert (target/'trial_scores.csv').read_bytes()==(v/'checkpoint_586_trial_scores.csv').read_bytes()
for x in rows(nano/'trial_scores.csv'):
    assert x['nano_outcome']==('valid' if x['call_id'] in valid else 'failure')
    if x['call_id'] in valid: assert x['nano_label']==valid[x['call_id']]
print('All 586 Lightning and 404 Nano scores match the independent replay.')

superseded = next(Path('docs').glob('asi_nvidia_51_list_seven_lengths_2026*'))
old_manifest = {x['call_id']: x for x in rows(superseded/'trial_manifest.csv')}
matched = {k for k in vi if vi[k]['payload_sha256'] == old_manifest[k]['payload_sha256']}
assert len(matched) == 1071 and all(vi[k]['task'] == 'recall' for k in matched)
assert len(ids(h) & matched) == 148 and not (hashes(old_manifest.values()) & hashes(pm))
print('Superseded v0.1.0 shares exactly 1,071 recall payloads with v0.1.1, of which 148 are completed in v0.1.1.')
