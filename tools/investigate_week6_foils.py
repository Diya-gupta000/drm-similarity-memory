"""Diagnose failed foil searches and run isolated, unapproved sensitivity analyses."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np

from tools.propose_week6_foils import ROOT, OUT, normalize, select, sha, SEED


def write_csv(path, rows):
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    sys.path.insert(0,str(ROOT/'data/embeddings/.cache/week6-wordfreq/packages'))
    import wordfreq
    inventory=list(csv.DictReader((OUT/'inventory_and_proposed_foils.csv').open()))
    original_hash=sha(OUT/'inventory_and_proposed_foils.csv')
    lexical=json.loads((OUT/'foil_lexical_exclusions.json').read_text())
    forbidden=set()
    for filename,column in [('appendix_a.csv','word'),('appendix_b.csv','critical_item')]:
        forbidden.update(normalize(r[column]) for r in csv.DictReader((ROOT/'data/v1.0'/filename).open()))
    forbidden.update(w for p in list(forbidden) for w in p.split())
    variants=set(forbidden)
    for w in forbidden:
        variants.update([w+'s',w+'es'])
        if w.endswith('y'):variants.add(w[:-1]+'ies')
    for w,forms in lexical['irregular_variants'].items():
        if w in forbidden:variants.update(forms)
    denied=variants|set(lexical['excluded'])
    full=list(wordfreq.iter_wordlist('en',wordlist='large'))
    top=set(full[:50000])
    freq={w:wordfreq.zipf_frequency(w,'en',wordlist='large') for w in full if re.fullmatch('[a-z]{3,12}',w)}
    valid={w:f for w,f in freq.items() if f>=3 and w not in denied}
    vectors={}
    # GloVe-first is a second unchanged-threshold search: query wordfreq for every
    # admissible GloVe token rather than assuming the vocabulary export is exhaustive.
    with (ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt').open() as f:
        for line in f:
            word,_,raw=line.partition(' ')
            if not re.fullmatch('[a-z]{3,12}',word) and word not in forbidden:continue
            if word not in freq:freq[word]=wordfreq.zipf_frequency(word,'en',wordlist='large')
            if (freq[word]>=3 and word not in denied) or word in forbidden:
                vector=np.fromstring(raw,sep=' ',dtype=np.float64)
                if len(vector)==300 and np.isfinite(vector).all() and np.linalg.norm(vector)>0:
                    vectors[word]=vector/np.linalg.norm(vector)
    glove_pool={w:freq[w] for w in vectors if w not in denied and freq.get(w,0)>=3}
    scenarios={};records={};diagnosis=[];near=[];lexical_rejections=[];waterfall=[]
    for row in inventory:
        name=row['list'];lure=row['critical_lure'];lf=float(row['lure_frequency'])
        refs=[lure]+[normalize(w) for w in row['studied_words_in_order'].split(' | ')]
        candidates=sorted(w for w in glove_pool if abs(len(w)-len(lure))<=1)
        sims=np.array([vectors[w] for w in candidates])@np.array([vectors[w] for w in refs]).T
        recs=[]
        for word,scores in zip(candidates,sims):
            recs.append(dict(list=name,candidate=word,length_gap=abs(len(word)-len(lure)),lure_zipf=lf,foil_zipf=freq[word],zipf_gap=round(abs(freq[word]-lf),6),max_cosine=float(scores.max()),mean_cosine=float(scores.mean()),closest_reference=refs[int(scores.argmax())],in_top_50000=word in top,in_full_wordfreq=word in valid,status='PROPOSED',approval_status='NOT APPROVED'))
        records[name]=recs
        if name not in ['Health','Long','Man']:continue
        raw=[w for w in top if re.fullmatch('[a-z]{3,12}',w) and freq.get(w,0)>=3 and abs(len(w)-len(lure))<=1 and round(abs(freq[w]-lf),6)<=.5]
        after_source=[w for w in raw if w not in forbidden]
        after_variants=[w for w in after_source if w not in variants]
        after_lexical=[w for w in after_variants if w not in lexical['excluded']]
        waterfall.append(dict(list=name,raw_length_frequency_matches=len(raw),removed_original_words_or_components=len(raw)-len(after_source),removed_derived_variants=len(after_source)-len(after_variants),removed_lexical_exclusions=len(after_variants)-len(after_lexical),remaining_after_exclusions=len(after_lexical),missing_vectors=sum(w not in vectors for w in after_lexical)))
        current=[r for r in recs if r['in_top_50000'] and r['zipf_gap']<=.5]
        mxonly=sum(r['max_cosine']>.2 and r['mean_cosine']<=.1 for r in current)
        meanonly=sum(r['max_cosine']<=.2 and r['mean_cosine']>.1 for r in current)
        both=sum(r['max_cosine']>.2 and r['mean_cosine']>.1 for r in current)
        diag=dict(list=name,lure_zipf=lf,current_length_frequency_vector_matches=len(current),fails_max_only=mxonly,fails_mean_only=meanonly,fails_both=both,passes_both=sum(r['max_cosine']<=.2 and r['mean_cosine']<=.1 for r in current))
        mean_ok=[r for r in current if r['mean_cosine']<=.1]
        diag['smallest_max_cosine_with_mean_held']=min(r['max_cosine'] for r in mean_ok)
        diag['max_only_candidate']=min(mean_ok,key=lambda r:r['max_cosine'])['candidate']
        sem_ok=[r for r in recs if r['max_cosine']<=.2 and r['mean_cosine']<=.1]
        diag['minimum_frequency_gap_with_semantics_held']=min(r['zipf_gap'] for r in sem_ok)
        diagnosis.append(diag)
        for r in sorted(current,key=lambda r:(max(r['max_cosine']/.2,r['mean_cosine']/.1),r['candidate']))[:15]:near.append(r)
        for word,reason in lexical['excluded'].items():
            ff=wordfreq.zipf_frequency(word,'en',wordlist='large')
            if abs(len(word)-len(lure))<=1 and round(abs(ff-lf),6)<=.5:
                lexical_rejections.append(dict(list=name,candidate=word,foil_zipf=ff,zipf_gap=round(abs(ff-lf),6),reason=reason,status='REJECTED LEXICAL FORM; NOT APPROVED'))
    def run(label,band,scope='glove',cap=.2,extra_denied=frozenset()):
        options={};counts={};bykey={}
        for row in inventory:
            n=row['list'];eligible=[r for r in records[n] if r['candidate'] not in extra_denied and r['zipf_gap']<=band and r['max_cosine']<=cap and r['mean_cosine']<=.1 and (scope!='top' or r['in_top_50000']) and (scope!='full' or r['in_full_wordfreq'])]
            eligible.sort(key=lambda r:(r['length_gap'],r['zipf_gap'],r['max_cosine'],hashlib.sha256(f'{SEED}|{n}|{r["candidate"]}'.encode()).hexdigest(),r['candidate']))
            options[n]=[r['candidate'] for r in eligible];counts[n]=len(eligible)
            for r in eligible:bykey[(n,r['candidate'])]=r
        assigned=select(options);out=[]
        for row in inventory:
            n=row['list'];w=assigned.get(n,'');base=dict(scenario=label,list=n,critical_lure=row['critical_lure'],existing_foil=row['proposed_foil'],alternative_foil=w,eligible_count=counts[n],changed_from_existing=w!=row['proposed_foil'],zipf_tolerance=band,max_cosine_threshold=cap,status='PROPOSED SENSITIVITY ONLY',approval_status='NOT APPROVED')
            if w:base.update({k:bykey[(n,w)][k] for k in ['foil_zipf','zipf_gap','max_cosine','mean_cosine','closest_reference']})
            else:base.update({k:'' for k in ['foil_zipf','zipf_gap','max_cosine','mean_cosine','closest_reference']})
            out.append(base)
        scenarios[label]=dict(assigned=len(assigned),unassigned=sorted(set(options)-set(assigned)),changed=sum(r['changed_from_existing'] for r in out),counts=counts)
        return out
    boundary=[]
    for n in ['Health','Long','Man']:
        passing=[r for r in records[n] if r['max_cosine']<=.2 and r['mean_cosine']<=.1]
        passing.sort(key=lambda r:(r['zipf_gap'],r['length_gap'],r['max_cosine'],r['candidate']))
        boundary.extend(passing[:30])
    write_csv(OUT/'frequency_boundary_candidates.csv',boundary)
    comparisons=[]
    comparisons+=run('unchanged_top_50000',.5,'top')
    comparisons+=run('unchanged_full_wordfreq',.5,'full')
    comparisons+=run('unchanged_glove_first',.5)
    for band in [.55,.6,.65,.7,.75,.8,.85,.9,1.0]:comparisons+=run(f'frequency_sensitivity_{band}',band)
    # A count-based diagnostic of the smallest 0.01 Zipf tolerance yielding a
    # complete matching, with every other numerical/lexical rule unchanged.
    minimal=None
    for cents in range(51,151):
        band=cents/100
        if all(any(r['zipf_gap']<=band and r['max_cosine']<=.2 and r['mean_cosine']<=.1 for r in records[row['list']]) for row in inventory):
            candidate=run(f'minimum_frequency_gap_{band}',band)
            if scenarios[f'minimum_frequency_gap_{band}']['assigned']==51:
                minimal=band;comparisons+=candidate;break
    # Separate, explicitly unapproved lexical extension. It is not applied to
    # the inventory or to the unchanged-rule searches above.
    extra_denied={'damn':'profanity','ass':'potential profanity/ambiguous animal sense',
        'lol':'text abbreviation','etc':'abbreviation','inc':'company abbreviation',
        'usa':'country initialism','dont':'missing-apostrophe spelling',
        'gotta':'colloquial contraction','kinda':'colloquial contraction',
        'trump':'ambiguous political proper name / verb',
        'william':'proper name','louis':'proper name','daniel':'proper name',
        'twitter':'platform brand / verb ambiguity','youtube':'platform brand'}
    (OUT/'sensitivity_lexical_exclusions.json').write_text(json.dumps({'status':'PROPOSED SENSITIVITY ONLY','approval_status':'NOT APPROVED','excluded':extra_denied},indent=2)+'\n')
    reviewed_minimum=None
    for cents in range(51,151):
        band=cents/100
        if all(any(r['candidate'] not in extra_denied and r['zipf_gap']<=band and r['max_cosine']<=.2 and r['mean_cosine']<=.1 for r in records[row['list']]) for row in inventory):
            candidate=run(f'lexically_refined_minimum_{band}',band,extra_denied=extra_denied)
            if scenarios[f'lexically_refined_minimum_{band}']['assigned']==51:
                reviewed_minimum=band;comparisons+=candidate;break
    comparisons+=run('proposed_frequency_0.80_lexical_refinement',.8,extra_denied=extra_denied)
    cap=max(d['smallest_max_cosine_with_mean_held'] for d in diagnosis)
    comparisons+=run('max_cosine_sensitivity_keep_mean_and_frequency',.5,cap=round(cap+.000001,6))
    write_csv(OUT/'unresolved_diagnosis.csv',diagnosis)
    write_csv(OUT/'unresolved_constraint_waterfall.csv',waterfall)
    write_csv(OUT/'unresolved_near_misses.csv',near)
    write_csv(OUT/'unresolved_lexical_rejections.csv',lexical_rejections)
    write_csv(OUT/'alternative_search_all_lists.csv',comparisons)
    assert original_hash==sha(OUT/'inventory_and_proposed_foils.csv')
    summary=dict(status='PROPOSED SENSITIVITY ONLY',approval_status='NOT APPROVED',current_inventory_unchanged_sha256=original_hash,full_wordfreq_entries=len(full),valid_full_wordfreq_pool=len(valid),additional_full_wordfreq_tokens_outside_top50000=sum(w not in top for w in valid),glove_first_pool=len(glove_pool),additional_glove_tokens_outside_full_wordfreq=sorted(set(glove_pool)-set(valid)),diagnosis=diagnosis,scenarios=scenarios,minimum_common_zipf_tolerance=minimal,minimum_zipf_with_proposed_lexical_refinement=reviewed_minimum,code_sha256=sha(Path(__file__)),input_sha256={'foil_lexical_exclusions.json':sha(OUT/'foil_lexical_exclusions.json'),'glove.6B.300d.txt':sha(ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt')})
    (OUT/'foil_investigation.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ['full_wordfreq_entries','valid_full_wordfreq_pool','additional_full_wordfreq_tokens_outside_top50000','glove_first_pool','minimum_common_zipf_tolerance','diagnosis']},indent=2))
    print(json.dumps({n:{k:v for k,v in s.items() if k!='counts'} for n,s in scenarios.items()},indent=2))

if __name__=='__main__':main()
