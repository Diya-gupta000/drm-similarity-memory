"""Independently screen both proposed frequency policies; never adopt or approve."""
import csv
import gzip
import hashlib
import json
import statistics
from pathlib import Path
import numpy as np
from tools.propose_week6_foils import ROOT, OUT, SEED, normalize, select, sha

BASE=OUT/'final_resolution_2026-10-20'
DEST=OUT/'policy_comparison_2026-10-20'
SOURCES={
 'long_click':'https://developer.android.com/reference/android/view/View.OnLongClickListener',
 'app':'https://dictionary.cambridge.org/us/dictionary/english/app'}
REVIEWS={
 'Long':{'click':('REJECT','Established long-click UI gesture activates duration, with long, short and time among the references. Also click can mean a sound or an immediate personal connection; proper-name uses are secondary. Ordinary spelling/base form alone does not clear the conventional phrase. This is a conservative independent desk recommendation, not association-norm evidence.'),
         'app':('ACCEPT','Conventional dictionary-listed count noun for application, with a secondary informal appetizer sense. Neither software nor appetizers has a specific relation to the 15 words or the lure; no salient name or conversational reading identified. Acceptance is conditional on explicitly allowing lexicalized shortenings, not general acronyms/abbreviations.'),
         'dude':('REJECT','Informal person/address noun relates to studied fellow and John and can be conversational; not a preferable independent foil.'),
         'okay':('REJECT','Conversational/affirmative response; do not rehabilitate it to fill the set.'),
         'hey':('REJECT','Conversational interjection; unsuitable as an unrelated content-word control.'),
         'wow':('REJECT','Conversational/exclamatory response, not an ordinary content-word control.')},
 'Man':{'cent':('ACCEPT','Ordinary singular monetary-unit noun; no specific connection to woman, husband, uncle, lady, mouse, male, father, strong, friend, beard, person, handsome, muscle, suit or old. Cent is homophonous with scent/sent, neither of which is studied here. Surname/acronym readings are not salient ordinary meanings. Requires moving cent away from Slow.'),
        'mid':('REJECT','Primarily a positional modifier/prefix or informal evaluative slang; midlife/midlife man introduces an age link to old. Not a clearer stand-alone control than cent.'),
        'wow':('REJECT','Exclamation; conversational form rejected consistently.'),
        'okay':('REJECT','Affirmative response and conversational form rejected consistently.')},
 'Slow':{'hall':('ACCEPT','Ordinary room/corridor noun; incidental Hall surname and homophone haul are secondary. Movement through a hall is generic and does not form a distinctive slow/fast/snail/turtle association. Traffic in a hallway is possible but not a specific speed phrase. Prefer this to reusing cent in two lists.')}
}

def dump(name,value):
    raw=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode()
    (DEST/name).write_bytes(gzip.compress(raw,mtime=0) if name.endswith('.gz') else raw)

def main():
    DEST.mkdir(exist_ok=True)
    rows=json.loads((BASE/'manifest_data.json').read_text())
    independent={r['DRM list']:r for r in json.loads((OUT/'independent_review/source_rows.json').read_text())}
    adjudications={r['DRM list']:r for r in json.loads((BASE/'adjudications_all51.json').read_text())}
    oldstats=json.loads((BASE/'selected_screening.json').read_text())
    worksheet={r['DRM list']:r for r in csv.DictReader((OUT/'final_human_review/approval_worksheet/approval_51_zipf080.csv').open())}
    pool=dict(json.loads((OUT/'foil_candidate_pool.json').read_text()))
    extra=set(json.loads((OUT/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    pool={w:f for w,f in pool.items() if w not in extra}
    needed=set(pool)
    for r in rows:
        needed.add(r['Critical lure']);needed.update(normalize(w) for w in r['All 15 studied words (published order)'].split(' | '))
    path=ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt'
    assert sha(path)=='91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed'
    vectors={}
    with path.open() as stream:
        for line in stream:
            w,_,raw=line.partition(' ')
            if w not in needed:continue
            v=np.fromstring(raw,sep=' ',dtype=np.float64)
            if len(v)==300 and np.isfinite(v).all() and np.linalg.norm(v)>0:vectors[w]=v/np.linalg.norm(v)
    all_options={};selected={};counts={}
    for r in rows:
        name=r['DRM list'];lure=r['Critical lure'];lf=float(worksheet[name]['Lure frequency (Zipf)'])
        refs=[lure]+[normalize(w) for w in r['All 15 studied words (published order)'].split(' | ')]
        candidates=[w for w in sorted(pool) if w in vectors and abs(len(w)-len(lure))<=1 and round(abs(pool[w]-lf),6)<=1]
        values=np.array([vectors[w] for w in candidates])@np.array([vectors[t] for t in refs]).T
        passing=[]
        for w,s in zip(candidates,values):
            if s.max()<=.2 and s.mean()<=.1:
                passing.append(dict(candidate=w,length_gap=abs(len(w)-len(lure)),zipf_gap=round(abs(pool[w]-lf),6),
                    lure_zipf=lf,candidate_zipf=pool[w],max_cosine=float(s.max()),mean_cosine=float(s.mean()),closest_reference=refs[int(s.argmax())]))
        passing.sort(key=lambda s:(s['length_gap'],s['zipf_gap'],s['max_cosine'],hashlib.sha256(f'{SEED}|{name}|{s["candidate"]}'.encode()).hexdigest(),s['candidate']))
        all_options[name]=passing
        counts[name]={'numerical_080':sum(s['zipf_gap']<=.8 for s in passing),'numerical_100':len(passing)}
    dump('numerical_candidates_100.json.gz',all_options)
    # Preserve 48 reviewed assignments; reserve cent for Man by moving Slow to hall.
    options={r['DRM list']:[r['Proposed final foil']] for r in rows if r['Proposed final foil']}
    options.update(Long=['app'],Man=['cent'],Slow=['hall'])
    assigned=select(options)
    assert len(assigned)==len(set(assigned.values()))==51
    click_assignment=dict(assigned,Long='click')
    assert len(set(click_assignment.values()))==51
    comparison=[];pair_review=[];scores={};retained=[]
    for r in rows:
        name=r['DRM list'];w=assigned[name];old=r['Proposed final foil'];lure=r['Critical lure']
        s=next(x for x in all_options[name] if x['candidate']==w)
        refs=[lure]+[normalize(t) for t in r['All 15 studied words (published order)'].split(' | ')]
        cosine=np.array([vectors[w]@vectors[t] for t in refs])
        scores[name]=dict(s,all_16_cosines=[dict(reference=t,cosine=float(v)) for t,v in zip(refs,cosine)])
        if name in REVIEWS:rec,explanation=REVIEWS[name][w]
        else:rec,explanation='ACCEPT',r['Explanation for selection']
        concern=('Lexicalized shortening requires explicit policy approval; check both application and appetizer senses.' if name=='Long' else
            'Frequency gap 0.99; cent must not remain assigned to Slow.' if name=='Man' else
            'Confirm ordinary hall rather than surname; no policy exception needed.' if name=='Slow' else
            'Earlier lexical judgment retained; filler/template occurrences remain unchecked.' )
        comparison.append({'DRM list':name,'Critical lure':lure,'All 15 studied words':r['All 15 studied words (published order)'],
            'Current ±0.80 proposed foil':old,'Earlier ±1.00 click-scenario foil':click_assignment[name],
            'Preferred ±1.00 proposed foil':w,'Assignment change':'NEWLY FILLED' if not old else 'REASSIGNED' if old!=w else 'UNCHANGED',
            '±0.80 word-length difference':r['Word-length difference'],'±0.80 Zipf frequency difference':r['Zipf frequency difference'],
            '±0.80 maximum GloVe cosine':r['Maximum GloVe cosine'],'±0.80 mean GloVe cosine':r['Mean GloVe cosine'],
            '±1.00 word-length difference':s['length_gap'],'±1.00 Zipf frequency difference':s['zipf_gap'],
            '±1.00 maximum GloVe cosine':s['max_cosine'],'±1.00 mean GloVe cosine':s['mean_cosine'],
            'Lexical concerns':concern,'Independent desk recommendation':rec,
            'Explanation':explanation,'Original independent recommendation (original foil only)':independent[name]['Independent review recommendation'],
            'Original independent foil':independent[name]['Proposed foil'],
            'Final human approval':'','Final human explanation':'','Status':'SENSITIVITY PROPOSAL; POLICY NOT ADOPTED; NOT APPROVED'})
        if old==w:retained.append(name)
    for name,words in REVIEWS.items():
        for w,(rec,reason) in words.items():
            s=next(x for x in all_options[name] if x['candidate']==w)
            source=next(r for r in rows if r['DRM list']==name)
            refs=[source['Critical lure']]+[normalize(t) for t in source['All 15 studied words (published order)'].split(' | ')]
            pair_review.append(dict(s,list=name,studied_words=source['All 15 studied words (published order)'],critical_lure=source['Critical lure'],
                recommendation=rec,reason=reason,all_16_cosines=[dict(reference=t,cosine=float(vectors[w]@vectors[t])) for t in refs],
                status='INDEPENDENT DESK ADVICE; NOT HUMAN APPROVAL'))
    dump('comparison_data.json',comparison);dump('pair_reviews.json',pair_review);dump('selected_scores.json',scores)
    dump('matching_options.json',options);dump('click_scenario_assignment.json',click_assignment)
    dump('candidate_counts_all51.json',counts)
    tokens={str(t) for r in rows for t in [r['Critical lure']]+[normalize(w) for w in r['All 15 studied words (published order)'].split(' | ')]}
    tokens.update(assigned.values());tokens.update(r['candidate'] for r in pair_review)
    np.savez_compressed(DEST/'vectors.npz',tokens=np.array(sorted(tokens)),vectors=np.array([vectors[w] for w in sorted(tokens)]))
    def summarize(gaps):return {'n':len(gaps),'mean':statistics.mean(gaps),'median':statistics.median(gaps),'maximum':max(gaps)}
    current=[r['Zipf frequency difference'] for r in rows if r['Proposed final foil']]
    full=[s['zipf_gap'] for s in scores.values()]
    click_gaps=[next(x['zipf_gap'] for x in all_options[n] if x['candidate']==w) for n,w in click_assignment.items()]
    summary={'status':'COMPARISON ONLY; NO POLICY ADOPTION OR FOIL APPROVAL','seed':SEED,
        'current_nonempty':49,'preferred_nonempty':51,'preferred_unique':len(set(assigned.values())),
        'unchanged_assignments':retained,'changed_rows':['Long','Man','Slow'],'changed_existing_assignments':['Slow'],'newly_filled':['Long','Man'],
        'frequency_gap_summary':{'current_080_nonempty':summarize(current),'preferred_100_all51':summarize(full),'earlier_click_100_all51':summarize(click_gaps),
            'paired_49_before':summarize(current),'paired_49_after':summarize([scores[r['DRM list']]['zipf_gap'] for r in rows if r['Proposed final foil']])},
        'lexical_caveat':'App is a conventional noun formed by shortening application, also appetizer. It is not in either explicit exclusion file; admitting lexicalized shortenings must be approved explicitly if a broader abbreviation prohibition was intended.',
        'policy_recommendation':'Conditionally recommend uniform ±1.00 and app/cent/hall, preserving the other 48 reviewed assignments; reject click for Long. If conventional shortenings are prohibited, no fully recommended assignment is demonstrated under ±1.00.',
        'sources':SOURCES,'protocol':{'lists':51,'conditions':{'full_list':{'studied_words':15,'recall_calls_per_document':1,'recognition_calls_per_document':3},'zero_word':{'studied_words':0,'recall_calls_per_document':0,'recognition_calls_per_document':2}},'document_tokens':[512,2048,4096],'filler_versions':10,'documents_per_condition':1530,'full_list_calls':6120,'zero_word_calls':3060,'recognition_calls':7650,'recall_calls':1530,'total_calls':9180,'authority':'Explicit current user request; separate revised schedule file unavailable'},
        'input_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [BASE/'manifest_data.json',BASE/'adjudications_all51.json',BASE/'long_man_sensitivity.json',OUT/'proposed_final_51_foils.csv',OUT/'foil_candidate_pool.json',OUT/'foil_lexical_exclusions.json',OUT/'sensitivity_lexical_exclusions.json',ROOT/'data/v1.0/appendix_a.csv',ROOT/'data/v1.0/appendix_b.csv']},
        'glove_sha256':sha(path),'code_sha256':sha(Path(__file__))}
    dump('summary.json',summary)
    print(json.dumps({k:summary[k] for k in ['changed_rows','frequency_gap_summary','policy_recommendation']},indent=2))

if __name__=='__main__':
    import sys
    if '--reproduce' in sys.argv:
        import subprocess
        names=['numerical_candidates_100.json.gz','comparison_data.json','pair_reviews.json','selected_scores.json','matching_options.json','click_scenario_assignment.json','candidate_counts_all51.json','vectors.npz','summary.json']
        before={n:sha(DEST/n) for n in names}
        subprocess.run([sys.executable,'-B','-m','tools.compare_week6_foil_policies'],check=True,stdout=subprocess.DEVNULL)
        results={n:{'before':before[n],'after':sha(DEST/n)} for n in names}
        dump('reproducibility.json',{'files':results,'all_equal':all(r['before']==r['after'] for r in results.values()),'scope':'Fresh pinned GloVe read, full51 numerical policy search, fixed lexical decisions, deterministic matching and score reconstruction.'})
        assert all(r['before']==r['after'] for r in results.values())
    else:main()
