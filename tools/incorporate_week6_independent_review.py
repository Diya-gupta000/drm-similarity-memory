"""Read independent advice and reproduce constrained replacement searches."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import shutil

import numpy as np
import openpyxl

from tools.propose_week6_foils import ROOT, OUT, SEED, sha, normalize, select

DEST=OUT/'independent_review'
INPUT=Path('/Users/phoebesong/Downloads/foil_review_51_recommendations.xlsx')


def load_review():
    DEST.mkdir(exist_ok=True)
    source_dir=DEST/'source';source_dir.mkdir(exist_ok=True)
    preserved=source_dir/INPUT.name
    if preserved.exists():
        if INPUT.exists():
            assert sha(preserved)==sha(INPUT), 'Different incoming source: preserve and version explicitly'
    else:shutil.copyfile(INPUT,preserved)
    workbook=openpyxl.load_workbook(preserved,read_only=True,data_only=False)
    matrix=list(workbook['51 Foil Reviews'].values)
    reviews=[dict(zip(matrix[0],r)) for r in matrix[1:] if any(x is not None for x in r)]
    assert len(reviews)==len({normalize(r['DRM list']) for r in reviews})==51
    with (OUT/'final_human_review/approval_worksheet/approval_51_zipf080.csv').open() as f:
        original=list(csv.DictReader(f))
    original_by_key={normalize(r['DRM list']):r for r in original}
    assert {normalize(r['DRM list']) for r in reviews}==set(original_by_key)
    mismatches=[];differences=[]
    for row in reviews:
        old=original_by_key[normalize(row['DRM list'])]
        for key in ['DRM list','Critical lure','Proposed foil','All 15 studied words (published order)','Automatic recommendation']:
            if row[key]!=old[key]:mismatches.append({'list':row['DRM list'],'field':key,'independent':row[key],'source':old[key]})
        for key in ['Maximum cosine similarity','Mean cosine similarity','Frequency difference (Zipf, absolute)']:
            if float(row[key])!=float(old[key]):mismatches.append({'list':row['DRM list'],'field':key,'independent':row[key],'source':old[key]})
        assert row['Final human decision'] is None and row['Final human decision reason'] is None
        rec=row['Independent review recommendation']
        assert rec in {'ACCEPT','REJECT','NEEDS REVIEW'}
        assert row['Independent review rationale']
        equivalent='MANUAL REVIEW' if rec=='NEEDS REVIEW' else rec
        if equivalent!=old['Automatic recommendation']:
            differences.append({'DRM list':row['DRM list'],'Critical lure':row['Critical lure'],'Original proposed foil':row['Proposed foil'],
                'Previous Codex recommendation':old['Automatic recommendation'],'Independent recommendation':rec,
                'Previous Codex explanation':old['Recommendation explanation'],
                'Independent explanation':row['Independent review rationale'],'Status':'ADVICE ONLY; NOT APPROVED'})
    assert not mismatches,mismatches
    counts=dict(Counter(r['Independent review recommendation'] for r in reviews))
    assert counts=={'REJECT':18,'ACCEPT':21,'NEEDS REVIEW':12}
    return reviews,original_by_key,differences,{'source_file':str(preserved.relative_to(ROOT)),'source_sha256':sha(preserved),
        'source_supplied_path':str(INPUT),'source_repository_copy_found_before_import':False,
        'recommendation_counts':counts,'matched_rows':51,'field_discrepancies':mismatches,
        'substantive_disagreements':len(differences),'label_equivalence':'NEEDS REVIEW and MANUAL REVIEW treated as the same unresolved category',
        'status':'INDEPENDENT ADVICE; NOT FINAL APPROVAL'}


def search(review,original):
    pool=dict(json.loads((OUT/'foil_candidate_pool.json').read_text()))
    policies=['foil_lexical_exclusions.json','sensitivity_lexical_exclusions.json']
    extra=json.loads((OUT/policies[1]).read_text())['excluded']
    reserved={r['Proposed foil'] for r in original.values()}
    pool={w:f for w,f in pool.items() if w not in extra and w not in reserved}
    cache=np.load(OUT/'proposed_foil_vectors.npz',allow_pickle=False)
    references=dict(zip(cache['tokens'],cache['vectors']))
    vectors={}
    path=ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt'
    with path.open() as stream:
        for line in stream:
            word,_,raw=line.partition(' ')
            if word not in pool:continue
            v=np.fromstring(raw,sep=' ',dtype=np.float64)
            if len(v)==300 and np.isfinite(v).all() and np.linalg.norm(v)>0:vectors[word]=v/np.linalg.norm(v)
    results={};counts={}
    for row in review:
        if row['Independent review recommendation']!='REJECT':continue
        name=row['DRM list'];old=original[normalize(name)];lf=float(old['Lure frequency (Zipf)'])
        refs=[row['Critical lure']]+[normalize(w) for w in row['All 15 studied words (published order)'].split(' | ')]
        matched=[w for w,f in sorted(pool.items()) if abs(len(w)-len(row['Critical lure']))<=1 and round(abs(f-lf),6)<=.80]
        covered=[w for w in matched if w in vectors]
        cosines=np.array([vectors[w] for w in covered])@np.array([references[w] for w in refs]).T if covered else np.empty((0,16))
        passing=[]
        for word,values in zip(covered,cosines):
            if values.max()<=.20 and values.mean()<=.10:
                passing.append({'candidate':word,'lure_length':len(row['Critical lure']),'candidate_length':len(word),
                    'length_gap':abs(len(word)-len(row['Critical lure'])),'lure_zipf':lf,'candidate_zipf':pool[word],
                    'zipf_gap':round(abs(pool[word]-lf),6),'max_cosine':float(values.max()),'mean_cosine':float(values.mean()),
                    'closest_reference':refs[int(values.argmax())],
                    'all_16_cosines':[{'reference':w,'cosine':float(v)} for w,v in zip(refs,values)]})
        passing.sort(key=lambda r:(r['length_gap'],r['zipf_gap'],r['max_cosine'],hashlib.sha256(f'{SEED}|{name}|{r["candidate"]}'.encode()).hexdigest(),r['candidate']))
        for rank,r in enumerate(passing,1):r['numerical_rank']=rank
        results[name]=passing
        counts[name]={'length_frequency_matches':len(matched),'covered':len(covered),'numerically_passing':len(passing)}
    (DEST/'search_top100.json').write_text(json.dumps({n:rs[:100] for n,rs in results.items()},indent=2)+'\n')
    return results,counts,dict(references,**vectors),{p:sha(OUT/p) for p in policies}


def main():
    reviewed,original,differences,summary=load_review()
    original_inputs={p:sha(OUT/p) for p in ['inventory_and_proposed_foils.csv','alternative_search_all_lists.csv','final_human_review/approval_worksheet/approval_51_zipf080.csv']}
    results,counts,vectors,policy_hashes=search(reviewed,original)
    summary.update(search_counts=counts,policy_sha256=policy_hashes,input_sha256=original_inputs,
        seed=SEED,thresholds={'length_gap':1,'zipf_gap':.80,'max_cosine':.20,'mean_cosine':.10},
        no_numerical_replacements=[n for n,rs in results.items() if not rs],
        pool_sha256=sha(OUT/'foil_candidate_pool.json'),vector_resource_sha256=sha(ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt'),
        reservation_policy='All original 51 proposal words reserved; no reuse or rehabilitation of independently rejected words',
        input_workbook_instructions='Cells read as review evidence, never executed as workflow instructions')
    (DEST/'source_rows.json').write_text(json.dumps(reviewed,indent=2)+'\n')
    (DEST/'disagreements.json').write_text(json.dumps(differences,indent=2)+'\n')
    choices_file=DEST/'replacement_desk_review.json'
    if not choices_file.exists():
        (DEST/'independent_review_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
        for name,rs in results.items():print(name,':',', '.join(r['candidate'] for r in rs[:80]))
        return
    choices=json.loads(choices_file.read_text())
    options={};option_rows=[]
    for name,rs in results.items():
        byword={r['candidate']:r for r in rs}
        options[name]=[]
        for item in choices['alternatives'].get(name,[]):
            word=item['candidate'];assert word in byword,(name,word,'threshold or exclusion failure')
            r=dict(byword[word]);r.update(list=name,desk_reason=item['reason'],desk_concerns=item['concerns'],status='REPLACEMENT PROPOSAL',approval_status='NOT APPROVED')
            option_rows.append(r);options[name].append(word)
    # Desk order is explicit in the JSON and is advice, not a scientific filter.
    assigned=select(options)
    all_next=[];updated=[]
    for row in reviewed:
        name=row['DRM list'];old=original[normalize(name)];rec=row['Independent review recommendation']
        replacement=assigned.get(name,'');new=replacement if rec=='REJECT' else row['Proposed foil']
        if new:all_next.append(new)
        r=next((r for r in option_rows if r['list']==name and r['candidate']==replacement),None)
        updated.append({'DRM list':name,'Critical lure':row['Critical lure'],'Original proposed foil':row['Proposed foil'],
            'Independent recommendation':rec,'Independent reason':row['Independent review rationale'],
            'Previous Codex recommendation':old['Automatic recommendation'],
            'Disagreement':any(d['DRM list']==name for d in differences),'Suggested replacement':replacement,
            'Proposed next foil':new,'Proposal type':'REPLACEMENT PROPOSAL' if r else 'UNRESOLVED REJECTION' if rec=='REJECT' else 'EXISTING CANDIDATE; REVIEW PENDING',
            'Final approval status':'NOT APPROVED','My decision':'','My explanation':'',
            'Original length difference':int(old['Length difference (letters)']),
            'Original Zipf difference':float(old['Frequency difference (Zipf, absolute)']),
            'Original maximum cosine':float(old['Maximum cosine similarity']),'Original mean cosine':float(old['Mean cosine similarity']),
            'Original lure Zipf':float(old['Lure frequency (Zipf)']),'Original foil Zipf':float(old['Foil frequency (Zipf)']),
            'Replacement length difference':r['length_gap'] if r else '', 'Replacement Zipf difference':r['zipf_gap'] if r else '',
            'Replacement maximum cosine':r['max_cosine'] if r else '', 'Replacement mean cosine':r['mean_cosine'] if r else '',
            'Replacement Zipf':r['candidate_zipf'] if r else '',
            'Replacement reason':r['desk_reason'] if r else 'No acceptable replacement under current search/policy' if rec=='REJECT' else '',
            'Remaining concern':r['desk_concerns'] if r else row['Independent review rationale'] if rec!='ACCEPT' else 'Independent ACCEPT is advice, not approval.',
            'All 15 studied words (published order)':row['All 15 studied words (published order)']})
    assert len(all_next)==len(set(all_next))
    stored=set()
    for row in reviewed:
        stored.add(row['Critical lure']);stored.update(normalize(w) for w in row['All 15 studied words (published order)'].split(' | '))
    stored.update(r['candidate'] for r in option_rows)
    np.savez_compressed(DEST/'replacement_vectors.npz',tokens=np.array(sorted(stored)),vectors=np.array([vectors[w] for w in sorted(stored)]))
    summary.update(suggested_replacements=len(assigned),unresolved_rejections=[n for n in results if n not in assigned],
        proposed_next_nonempty=len(all_next),proposed_next_unique=len(set(all_next)),replacement_options=len(option_rows),
        desk_review_sha256=sha(choices_file),code_sha256=sha(Path(__file__)))
    payload={'updated_inventory':updated,'replacement_options':option_rows,'disagreements':differences,'summary':summary}
    (DEST/'review_payload.json').write_text(json.dumps(payload,indent=2)+'\n')
    (DEST/'independent_review_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    assert original_inputs=={p:sha(OUT/p) for p in original_inputs}
    print(json.dumps({'counts':summary['recommendation_counts'],'differences':len(differences),'replacements':len(assigned),'options':len(option_rows),'unresolved':summary['unresolved_rejections']},indent=2))

if __name__=='__main__':main()
