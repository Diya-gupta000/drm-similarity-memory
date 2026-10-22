"""Portable, read-only verification of the frozen Week 6 release (NumPy only).

Uses the compact approved-selection bundle, never candidate searches or Qwen.
Historical full-search tests additionally require documented external resources.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / 'data/qc/week6_2026-10-19'
RELEASE = Q / 'final_release_2026-10-21'
BUNDLE = Q / 'github_submission_2026-10-21'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def verify():
    receipt = read(RELEASE / 'freeze_receipt.json')
    manifest = read(RELEASE / 'approved_foil_manifest.json')
    records = read(RELEASE / 'approval_records.json')
    assert receipt['status'] == 'FROZEN'
    for name, key in [('approved_foil_manifest.json','manifest_sha256'),
                      ('approval_records.json','approval_records_sha256'),
                      ('verification.json','verification_sha256')]:
        assert sha(RELEASE / name) == receipt[key], name
    for who in ['Phoebe','Diya']:
        assert sha(RELEASE / (who.lower()+'_schedule_attestation.md')) == receipt['attestation_sha256'][who]
        assert records['policies']['schedule_verified'][who]['decision'] == 'approve'
    assert sha(ROOT/'docs/schedules/Diya + Phoebe ASI Schedule — revised.pdf') == receipt['source_schedule_sha256']
    for key, name in [('research_plan','project_plan.md'),('transformer_specification','transformer_protocol_review.md')]:
        assert sha(BUNDLE/'approved_source_snapshots'/name) == manifest['schedule_evidence'][key]['sha256']
    assert sha(Q/'final_pos_review_2026-10-21/final_manifest_data.json') == manifest['source_manifest_sha256']
    assert hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest() == manifest['approval_records_sha256']
    for group in ['policies','assignments']:
        for row in records[group].values():
            for who in ['Phoebe','Diya']:
                assert row[who]['decision'] == 'approve' and row[who]['reason']
    evidence = read(BUNDLE/'screening_evidence.json')
    assert sha(BUNDLE/'release_screening_vectors.npz') == evidence['vectors_sha256']
    with np.load(BUNDLE/'release_screening_vectors.npz',allow_pickle=False) as cache:
        vectors = dict(zip(cache['tokens'],cache['vectors']))
    with (ROOT/'data/v1.0/appendix_a.csv').open() as f:
        source_words = list(csv.DictReader(f))
    with (ROOT/'data/v1.0/appendix_b.csv').open() as f:
        forbidden = {r['critical_item'].casefold() for r in csv.DictReader(f)}
    forbidden.update(r['word'].casefold() for r in source_words)
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    variants = set(forbidden)
    for word in forbidden:
        variants.update([word+'s',word+'es'])
        if word.endswith('y'):variants.add(word[:-1]+'ies')
    lexical = read(Q/'foil_lexical_exclusions.json')
    variants.update(lexical['excluded'])
    variants.update(read(Q/'sensitivity_lexical_exclusions.json')['excluded'])
    for singular, forms in lexical['irregular_variants'].items():
        if singular in forbidden:variants.update(forms)
    rows = {r['DRM list']:r for r in read(Q/'final_pos_review_2026-10-21/final_manifest_data.json')}
    foils = [r['foil'] for r in manifest['assignments']]
    assert len(rows) == len(foils) == len(set(foils)) == 51
    assert {r['list'] for r in manifest['assignments']} == set(rows)
    max_delta = 0.0
    for item in manifest['assignments']:
        name, word = item['list'], item['foil']
        row, proof = rows[name], evidence['rows'][name]
        studied = row['All 15 studied words'].split(' | ')
        published = [r['word'] for r in sorted([r for r in source_words if r['list']==name],key=lambda r:int(r['position']))]
        assert len(studied) == 15 and studied == published
        assert word.casefold() not in variants
        assert item['critical_lure'] == row['Critical lure']
        assert item['intended_pos'] == proof['intended_pos'] == row['Recommended intended POS']
        assert proof['foil_in_wordnet_intended_pos'] or (word=='ebook' and item['intended_pos']=='noun' and proof['documented_exception'])
        refs = [row['Critical lure']] + [w.casefold() for w in studied]
        cosines = np.array([vectors[word] @ vectors[t] for t in refs])
        actual = {'length_gap':abs(len(word)-len(refs[0])),
                  'zipf_gap':round(abs(proof['foil_zipf']-proof['lure_zipf']),6),
                  'max_cosine':float(cosines.max()), 'mean_cosine':float(cosines.mean())}
        assert actual['length_gap'] <= 1 and actual['zipf_gap'] <= 1
        assert actual['max_cosine'] <= .20 and actual['mean_cosine'] <= .10
        for key, value in actual.items():
            delta = abs(value-item['scores'][key]);max_delta=max(max_delta,delta)
            assert delta < 1e-10, (name,key)
        assert records['assignments'][name]['selected_foil'] == word
    # Verify only protected human-arm sources/results here; historical package
    # regeneration uses separate resource-dependent tests, not local Downloads.
    count = 0
    for name, expected in read(BUNDLE/'main_human_baseline.json')['sha256'].items():
        if name.startswith(('data/v1.0/','results/')):
            assert sha(ROOT/name) == expected, name
            count += 1
    return {'status':'PASS','unique_approved_foils':51,'protected_human_files_verified':count,
            'maximum_score_difference':max_delta,'frozen_manifest_sha256':receipt['manifest_sha256'],
            'candidate_searches':0,'Qwen_calls':0}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    report=verify()
    if args.report:
        with args.report.open('x') as f:f.write(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
