"""Prepare evidence for approval worksheets, without assigning or approving foils."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from tools.propose_week6_foils import ROOT, OUT, SEED, sha, normalize

PACKAGE = OUT / 'final_human_review'
DEST = PACKAGE / 'approval_worksheet'
REJECTIONS = {'Pen':'jay','Rough':'filed','Spider':'jumped','Wish':'cent',
              'Soft':'loan','Sweet':'grand','High':'lord'}


def read(name):
    with (PACKAGE / name).open() as stream:
        return list(csv.DictReader(stream))


def main():
    DEST.mkdir(exist_ok=True)
    rows = read('comparison_all_51.csv')
    reviews = {(r['list'],r['proposed_foil']):r for r in read('pair_review_all_54.csv')}
    baseline_hash = sha(OUT/'inventory_and_proposed_foils.csv')
    source_hash = sha(OUT/'alternative_search_all_lists.csv')
    worksheet=[]; flags=[]
    for row in rows:
        name=row['list']; foil=row['proposed_foil']; r=reviews[(name,foil)]
        rejected=REJECTIONS.get(name,'')
        historical=bool(rejected and rejected!=foil)
        priority='PRIORITY' if name in {'Long','Man'} or r['recommendation']=='REJECT' else 'REVIEW' if r['recommendation']=='MANUAL REVIEW' else 'ROUTINE'
        rejection_flag=('HISTORICAL ONLY: Wish-cent; proposed foil is blog' if historical else f'RECOMMENDED REJECTION: {name}-{foil}' if rejected else '')
        worksheet.append({'DRM list':name,'Critical lure':r['critical_lure'],'Proposed foil':foil,
            'Automatic recommendation':r['recommendation'],'My decision':'','My explanation':'',
            'Review priority':priority,'Length difference (letters)':abs(int(r['foil_length'])-int(r['lure_length'])),
            'Frequency difference (Zipf, absolute)':float(r['absolute_zipf_difference']),
            'Maximum cosine similarity':float(r['max_cosine']),'Mean cosine similarity':float(r['mean_cosine']),
            'All 15 studied words (published order)':r['studied_words_in_order'],
            'Recommendation explanation':r['recommendation_reason'],'Rejection flag':rejection_flag,
            'Priority concern':r['recommendation_reason'] if name in {'Long','Man'} else '',
            'Lure length (letters)':int(r['lure_length']),'Foil length (letters)':int(r['foil_length']),
            'Lure frequency (Zipf)':float(r['lure_zipf']),'Foil frequency (Zipf)':float(r['foil_zipf']),
            'Status':'PROPOSED','Approval status':'NOT APPROVED'})
        if rejected:
            rr=reviews[(name,rejected)]
            flags.append({'DRM list':name,'Rejected pairing':f'{name}-{rejected}',
                'Scope':'ORIGINAL ONLY; NOT THE PROPOSED 0.80 ASSIGNMENT' if historical else 'CURRENT PROPOSED 0.80 PAIRING',
                'Current proposed foil':foil,'Recommendation':'REJECT','Explanation':rr['recommendation_reason'],
                'My decision':'','My explanation':'','Status':'PROPOSED','Approval status':'NOT APPROVED'})
    # The exact previously proposed pool, without any additional lexical rule.
    pool=dict(json.loads((OUT/'foil_candidate_pool.json').read_text()))
    extra=json.loads((OUT/'sensitivity_lexical_exclusions.json').read_text())['excluded']
    pool={w:f for w,f in pool.items() if w not in extra}
    reserved={r['proposed_foil'] for r in rows}
    targets={r['DRM list'] for r in worksheet if r['Automatic recommendation']!='ACCEPT'} | {'Wish'}
    reference_cache=np.load(OUT/'proposed_foil_vectors.npz',allow_pickle=False)
    references=dict(zip(reference_cache['tokens'],reference_cache['vectors']))
    needed=set()
    for name in targets:
        r=next(x for x in worksheet if x['DRM list']==name)
        needed.update(w for w,f in pool.items() if w not in reserved and abs(len(w)-r['Lure length (letters)'])<=1 and round(abs(f-r['Lure frequency (Zipf)']),6)<=.8)
    vectors={}
    vector_path=ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt'
    with vector_path.open() as stream:
        for line in stream:
            word,_,raw=line.partition(' ')
            if word not in needed:continue
            v=np.fromstring(raw,sep=' ',dtype=np.float64)
            if len(v)==300 and np.isfinite(v).all() and np.linalg.norm(v)>0:
                vectors[word]=v/np.linalg.norm(v)
    alternatives=[]; counts={}; top_tokens=set()
    for name in sorted(targets,key=str.casefold):
        row=next(r for r in worksheet if r['DRM list']==name)
        refwords=[row['Critical lure']]+[normalize(w) for w in row['All 15 studied words (published order)'].split(' | ')]
        lf=row['Lure frequency (Zipf)']
        matched=[w for w,f in sorted(pool.items()) if w not in reserved and abs(len(w)-row['Lure length (letters)'])<=1 and round(abs(f-lf),6)<=.8]
        covered=[w for w in matched if w in vectors]
        scores=np.array([vectors[w] for w in covered])@np.array([references[w] for w in refwords]).T if covered else np.empty((0,16))
        eligible=[]
        for word,values in zip(covered,scores):
            mx=float(values.max()); mean=float(values.mean())
            if mx<=.2 and mean<=.1:
                eligible.append((word,values,mx,mean))
        eligible.sort(key=lambda item:(abs(len(item[0])-row['Lure length (letters)']),round(abs(pool[item[0]]-lf),6),item[2],hashlib.sha256(f'{SEED}|{name}|{item[0]}'.encode()).hexdigest(),item[0]))
        counts[name]={'length_frequency_matches_excluding_current_51':len(matched),'vector_covered':len(covered),'eligible_alternatives':len(eligible)}
        for rank,(word,values,mx,mean) in enumerate(eligible[:10],1):
            top_tokens.add(word)
            alternatives.append({'DRM list':name,'Critical lure':row['Critical lure'],'Current proposed foil':row['Proposed foil'],
                'Current recommendation':row['Automatic recommendation'],'Alternative rank':rank,'Alternative candidate':word,
                'My decision':'','My explanation':'','Lure length (letters)':row['Lure length (letters)'],'Alternative length (letters)':len(word),
                'Length difference (letters)':abs(len(word)-row['Lure length (letters)']),'Lure frequency (Zipf)':lf,'Alternative frequency (Zipf)':pool[word],
                'Frequency difference (Zipf, absolute)':round(abs(pool[word]-lf),6),'Maximum cosine similarity':mx,'Mean cosine similarity':mean,
                'Closest reference':refwords[int(values.argmax())],
                'All 16 cosine comparisons (JSON)':json.dumps([{'reference':w,'cosine':float(v)} for w,v in zip(refwords,values)],separators=(',',':')),
                'Eligible alternative count':len(eligible),'Lexical concerns':'PENDING DESK REVIEW',
                'Shared with other alternative shortlists':'','Global assignment':'SHORTLIST ONLY; NOT JOINTLY ASSIGNED',
                'Status':'PROPOSED ALTERNATIVE','Approval status':'NOT APPROVED'})
    duplicates=Counter(r['Alternative candidate'] for r in alternatives)
    for r in alternatives:
        if duplicates[r['Alternative candidate']]>1:
            r['Shared with other alternative shortlists']=', '.join(sorted(x['DRM list'] for x in alternatives if x['Alternative candidate']==r['Alternative candidate'] and x['DRM list']!=r['DRM list']))
    kept=sorted(set(references)|top_tokens)
    np.savez_compressed(DEST/'alternative_review_vectors.npz',tokens=np.array(kept),vectors=np.array([references[w] if w in references else vectors[w] for w in kept]))
    payload={'worksheet':worksheet,'rejections':flags,'alternatives':alternatives,
        'summary':{'status':'PROPOSED','approval_status':'NOT APPROVED','targets':sorted(targets),'counts':counts,
            'no_eligible_alternatives':[n for n,c in counts.items() if not c['eligible_alternatives']],
            'shortlist_rows':len(alternatives),'length_tolerance':1,'zipf_tolerance':.8,'max_cosine_threshold':.2,'mean_cosine_threshold':.1,'seed':SEED,
            'inventory_sha256':baseline_hash,'scenario_source_sha256':source_hash,'code_sha256':sha(Path(__file__)),
            'pool_sha256':sha(OUT/'foil_candidate_pool.json'),'lexical_policy_sha256':{p:sha(OUT/p) for p in ['foil_lexical_exclusions.json','sensitivity_lexical_exclusions.json']},
            'ranking':'length gap, Zipf gap, max cosine, SHA256(seed|list|candidate), spelling',
            'collision_policy':'All 51 currently proposed foil words excluded from alternatives; alternative shortlists are not a joint matching and may overlap.'}}
    assert baseline_hash==sha(OUT/'inventory_and_proposed_foils.csv') and source_hash==sha(OUT/'alternative_search_all_lists.csv')
    (DEST/'approval_data.json').write_text(json.dumps(payload,indent=2)+'\n')
    print(json.dumps({'counts':counts,'shortlists':{n:[r['Alternative candidate'] for r in alternatives if r['DRM list']==n] for n in counts}},indent=2))

if __name__=='__main__':main()
