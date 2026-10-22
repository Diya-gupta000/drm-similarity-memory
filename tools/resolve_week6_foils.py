"""Proposed lexical adjudication and isolated sensitivity; never approves foils."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import numpy as np
from tools.propose_week6_foils import OUT, ROOT, SEED, normalize, select, sha

DEST=OUT/'final_resolution_2026-10-20'
PYTHON_NOTE='Run with bundled Python, OPENBLAS_NUM_THREADS=1 and -B.'

def dump(name,value):
    (DEST/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')

def search():
    DEST.mkdir(exist_ok=True)
    rows=json.loads((OUT/'independent_review/source_rows.json').read_text())
    old={r['DRM list']:r for r in csv.DictReader((OUT/'final_human_review/approval_worksheet/approval_51_zipf080.csv').open())}
    pool=dict(json.loads((OUT/'foil_candidate_pool.json').read_text()))
    extra=set(json.loads((OUT/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    pool={w:f for w,f in pool.items() if w not in extra}
    cache=np.load(OUT/'proposed_foil_vectors.npz',allow_pickle=False)
    vectors=dict(zip(cache['tokens'],cache['vectors']))
    with (ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt').open() as stream:
        for line in stream:
            w,_,raw=line.partition(' ')
            if w in pool:
                v=np.fromstring(raw,sep=' ',dtype=np.float64)
                if len(v)==300 and np.isfinite(v).all() and np.linalg.norm(v)>0:vectors[w]=v/np.linalg.norm(v)
    results={};sensitivity={};diagnostics={};reserved={r['Proposed foil'] for r in rows}
    for row in rows:
        name=row['DRM list']; lure=row['Critical lure']; lf=float(old[name]['Lure frequency (Zipf)'])
        refs=[lure]+[normalize(w) for w in row['All 15 studied words (published order)'].split(' | ')]
        words=[w for w in sorted(pool) if w in vectors and abs(len(w)-len(lure))<=2 and abs(pool[w]-lf)<=1.5+1e-9]
        sims=np.array([vectors[w] for w in words])@np.array([vectors[w] for w in refs]).T
        passing=[]
        for w,values in zip(words,sims):
            if values.max()<=.20 and values.mean()<=.10:
                passing.append(dict(candidate=w,length_gap=abs(len(w)-len(lure)),zipf_gap=round(abs(pool[w]-lf),6),
                    lure_zipf=lf,candidate_zipf=pool[w],max_cosine=float(values.max()),mean_cosine=float(values.mean()),
                    closest_reference=refs[int(values.argmax())],all_16_cosines=[dict(reference=t,cosine=float(v)) for t,v in zip(refs,values)]))
        passing.sort(key=lambda r:(r['length_gap'],r['zipf_gap'],r['max_cosine'],hashlib.sha256(f'{SEED}|{name}|{r["candidate"]}'.encode()).hexdigest(),r['candidate']))
        current=[r for r in passing if r['length_gap']<=1 and r['zipf_gap']<=.8]
        results[name]=current
        if name in ('Long','Man'):
            length=[w for w in pool if abs(len(w)-len(lure))<=1]
            frequency=[w for w in length if round(abs(pool[w]-lf),6)<=.8]
            covered=[w for w in frequency if w in vectors]
            s=np.array([vectors[w] for w in covered])@np.array([vectors[w] for w in refs]).T
            maxfail=s.max(axis=1)>.2; meanfail=s.mean(axis=1)>.1
            diagnostics[name]=dict(pool_after_explicit_exclusions=len(pool),length_pass=len(length),length_and_frequency_pass=len(frequency),vector_covered=len(covered),
                fails_max_only=int(np.sum(maxfail & ~meanfail)),fails_mean_only=int(np.sum(~maxfail & meanfail)),fails_both=int(np.sum(maxfail & meanfail)),
                numerical_pass=len(current),numerical_pass_words=[r['candidate'] for r in current],
                lexical_rejections={r['candidate']:'Conversational interjection/affirmative response' for r in current},acceptable_after_lexical_review=0)
            sensitivity[name]={
                'current_unreserved':current,
                'frequency_only_to_1_50':[r for r in passing if r['length_gap']<=1],
                'length_only_to_2':[r for r in passing if r['zipf_gap']<=.8]}
        if row['Independent review recommendation']=='NEEDS REVIEW':
            print(name, ', '.join(r['candidate'] for r in current if r['candidate'] not in reserved)[:2000])
    dump('numerical_candidates_all51.json',results)
    dump('long_man_sensitivity.json',sensitivity)
    dump('long_man_constraint_counts.json',diagnostics)
    needed={r['candidate'] for rs in results.values() for r in rs}
    needed.update(str(t) for t in cache['tokens'])
    for cases in sensitivity.values():
        for rs in cases.values():needed.update(r['candidate'] for r in rs)
    np.savez_compressed(DEST/'vectors.npz',tokens=np.array(sorted(needed)),vectors=np.array([vectors[w] for w in sorted(needed)]))
    for name,cases in sensitivity.items():
        print(name,{case:[(r['candidate'],r['length_gap'],r['zipf_gap']) for r in rs[:55]] for case,rs in cases.items()})

REJECT={
 'Anger':'Adverb newly is context-dependent as an isolated probe; prefer a content noun rather than imposing noun-only matching on every foil.',
 'Butterfly':'Obtaining is a dependent participial/gerund form rather than a clear lexical noun such as betting; avoids an unnecessary grammatical cue.',
 'Cabbage':'Motions has a bowel-motion sense; food, vegetable, soup and smell make the digestive reading a plausible competing interpretation.',
 'Car':'God has a highly salient religious/name reading. Prefer a secular ordinary noun under the proposed names/title policy; this is a lexical-policy decision, not a numerical failure.',
 'Chair':'Seat is studied; seat of honor supplies a conventional phrase missed by aggregate GloVe screening.',
 'Command':'Ancient army/general/soldier forms a recognizable military-history theme. This is a stronger theme link than a generic possible topic.',
 'Cup':'Past-tense led, uppercase LED and similarity to studied lid combine form and orthographic ambiguity; avoid this short-token confound.',
 'Health':'Health videos are a recognizable information genre; reject for that topical association, not simply for plurality. This precaution is subjective and requires human confirmation.',
 'High':'High lord is a conventional title/phrase; the title reading matters even in lowercase.',
 'Lamp':'Fled is a past-tense inflection with little stand-alone lexical-noun interpretation; prefer an uninflected content word.',
 'Long':'Hey is a conversational interjection; a numerical pass does not justify a response-like foil.',
 'Man':'Okay is a conversational/affirmative response; do not choose it just to complete the inventory.',
 'Mountain':'Religion has salient sacred-mountain/pilgrimage associations with mountain, summit and climb. Conservative thematic rejection; human judgment may differ.',
 'Music':'Needs is ambiguous between a plural abstract noun and a third-person verb; music needs may also invite sentence completion. Prefer a clearer isolated content noun, not a blanket plural ban.',
 'Mutton':'Sepsis is clinical jargon and can evoke food-borne infection through meat/eat; prefer a clearer unrelated object noun.',
 'Pen':'Jay has a salient name reading and a bird-to-quill association to a studied word; numerical screening does not capture this path.',
 'River':'Shall is a modal/function word with prompt-like grammatical behavior rather than an ordinary content probe.',
 'Rough':'Filed can mean smoothing a rough surface, with sandpaper, boards and smooth studied; also an inflected form.',
 'Shirt':'False is a potential recognition truth-value/answer cue. This is a prospective template risk, not an observed contamination result.',
 'Smell':'Faced activates face/nose/nostril anatomy and is an inflected form; reject on both meaning and presentation.',
 'Soft':'Soft loan is an established finance phrase; ordinary noun loan is unsuitable for this particular lure.',
 'Spider':'Jumping spiders and a fright-induced jump directly connect jumped with spider/fright; inflection is an additional concern.',
 'Sweet':'Grand shares positive evaluative meaning with studied good/nice and the evaluative sense of sweet.',
 'Swift':'Bacon has a salient author/surname reading alongside Jonathan, Gulliver and author; the food sense alone does not clear it.',
 'Whiskey':'Jointly is an adverb with little isolated object meaning. Reject primarily for grammatical presentation, not an asserted strong jointly-to-joint association.'}

ACCEPT_NOTES={
 'Bitter':'Meters is a conventional plural unit noun. Plurality alone is not disqualifying; no specific taste/food relation was identified.',
 'Cold':'Text is an ordinary noun/base verb. Cold texting is a niche compositional use, weaker than a salient list theme; inspect eventual instructions for literal text occurrences.',
 'Lion':'Vary is an ordinary base verb without a specific tiger/circus/feline link. No POS-matching requirement exists.',
 'Cottage':'Betting is a lexicalized activity noun with a clear gambling meaning; unlike dependent obtaining, it stands alone. No specific house/cabin/cheese association was identified.',
 'Doctor':'Finish is an ordinary noun/base verb. Completing treatment is a generic event relation applicable to many topics, not a distinctive medicine/cure association.',
 'Foot':'Drug is an ordinary noun. Medical treatment of a body part is a generic possible scenario; the shoe/toe/soccer/unit list does not specifically cue drugs.',
 'Justice':'Species is an ordinary noun with identical singular/plural spelling. Animal-rights reasoning requires an extra thematic bridge; the law/court/jury list contains no animal theme.',
 'Stove':'Ebook is a conventional closed compound, also styled e-book. An ebook can concern any topic; cookbook is not itself studied. Accept the common spelling provisionally and review template occurrences.',
}

PREFERRED={
 'Anger':['pizza','layer','label'], 'Butterfly':['treasurer','recipient','necessity'],
 'Cabbage':['quartet','dialect'], 'Car':['era'], 'Chair':['ocean','logic'],
 'Command':['protein','mixture','ceiling'], 'Cup':['tax','era','age'],
 'Health':['artists','seconds'], 'High':['funny'], 'Lamp':['axis','clan','pity'],
 'Mountain':['database','calendar'], 'Music':['fuel','zone'], 'Mutton':['stylus','canoes','stanza'],
 'Pen':['ton','ore','hop'], 'River':['album','award','novel'], 'Rough':['forum','bonus','clock'],
 'Shirt':['motor','blame','phase'], 'Smell':['logic','forum'], 'Soft':['mile','port','zone'],
 'Spider':['treaty','equity','fiscal'], 'Sweet':['coast','guard','topic'],
 'Swift':['clerk','genes'], 'Whiskey':['penguin','algebra','antenna'], 'Long':[], 'Man':[]}

PREFERENCE_REASONS={
 'Cabbage':'Quartet is a clear group/music noun, without a food/digestion relation; preferred over motions and inflected verbs.',
 'Car':'Era is a clear time-period noun, without a transport relation; avoids a religious/name reading.',
 'Chair':'Ocean is a concrete geographical noun, without a furniture/sitting relation.',
 'Health':'Artists is an ordinary plural role noun without a specific sickness/hospital theme; plurality is allowed consistently with meters and skills.',
 'High':'Funny is a canonical adjective. Humorous/odd are not synonyms for height; an intoxication-to-odd-feeling path is possible but generic, with no mood/humor words studied. This borderline sense judgment deserves personal confirmation.',
 'Mountain':'Database is a clear computing noun, without a distinctive hill/climb/ski relation.',
 'Music':'Fuel is an ordinary substance noun/base verb, without an instrument/melody relation. Music fuels emotion is generic figurative wording, not a specific association.',
 'Mutton':'Stylus is a singular object noun, without a meat/sheep relation; avoids clinical jargon and unnecessary plural ambiguity.',
 'Pen':'Ton is an ordinary unit noun; consistent with accepting meters, and avoids the quill/bird/name issue.',
 'Rough':'Forum is a clear discussion/place noun without texture meaning; prefer it to bonus, whose maximum cosine is close to the cutoff.',
 'Shirt':'Motor is a clear device noun, without a clothing relation; avoids an answer-like truth adjective.',
 'Smell':'Logic is an abstract reasoning noun, without smell/face anatomy; avoids inflection and sensory meanings.',
 'Soft':'Mile is an ordinary distance-unit noun, without a texture relation; fewer competing computer/wine senses than port.',
 'Swift':'Clerk is an ordinary occupation noun, without a speed/water/author relation; avoids a salient author surname.'}

def build():
    rows=json.loads((OUT/'independent_review/source_rows.json').read_text())
    original={r['DRM list']:r for r in csv.DictReader((OUT/'final_human_review/approval_worksheet/approval_51_zipf080.csv').open())}
    numerical=json.loads((DEST/'numerical_candidates_all51.json').read_text())
    previous=json.loads((OUT/'independent_review/review_payload.json').read_text())
    differences={r['DRM list']:r for r in previous['disagreements']}
    desk=json.loads((OUT/'independent_review/replacement_desk_review.json').read_text())
    adjudications=[];alternatives=[];options={};selected_stats={}
    for row in rows:
        name=row['DRM list']; rejected=name in REJECT;old=original[name]
        reason=REJECT.get(name) or ACCEPT_NOTES.get(name) or ('Ordinary content word; '+row['Independent review rationale']+' No salient additional relationship identified on review of the lure and all 15 entries.')
        differing=differences.get(name)
        divergence=(('Earlier Codex advice deferred lexical judgment; independent advice made a firmer decision. ' if differing and differing['Previous Codex recommendation']=='MANUAL REVIEW' else 'Earlier Codex advice accepted the form; independent advice raised its ambiguity. ') + 'The adjudication below uses the same content-word and salient-association standard as the other lists.') if differing else ('Independent uncertainty resolved using the stated lexical standard.' if row['Independent review recommendation']=='NEEDS REVIEW' else 'Earlier recommendations agree; reasons rechecked against all 16 references.')
        adjudications.append(dict(row,**{'Earlier Codex explanation':old['Recommendation explanation'],'Resolution recommendation':'REJECT' if rejected else 'ACCEPT','Resolution reason':reason,'Why reviews differed / resolution basis':divergence,'Disagreement case':bool(differing),'Independent uncertain case':row['Independent review recommendation']=='NEEDS REVIEW','Approval':'NOT APPROVED'}))
        if rejected:
            eligible={r['candidate']:r for r in numerical[name]}
            options[name]=PREFERRED[name]
            for word in options[name]:assert word in eligible,(name,word)
        else:options[name]=[row['Proposed foil']]
    chosen=select(options)
    assert len(chosen)==len(set(chosen.values()))==49
    # Evaluate every earlier shortlisted option, even options not selected below.
    for r in previous['replacement_options']:
        accepted=not (r['list']=='Health' and r['candidate']=='chapter')
        note=('A health-information chapter is the same generic medium concern used to reject videos; prefer artists. This is a conservative thematic recommendation, not a threshold failure.' if not accepted else
              PREFERENCE_REASONS['High'] if r['list']=='High' else
              'Ordinary content word in its common senses. '+r['desk_reason']+' '+r['desk_concerns']+' Generic possible contexts alone do not establish a salient association; no additional decisive link identified against the 16 references.')
        alternatives.append(dict(r,**{'Resolution recommendation':'ACCEPT' if accepted else 'REJECT','Resolution explanation':note,'Selected':chosen.get(r['list'])==r['candidate']}))
    assert len(alternatives)==46
    manifest=[]
    for row,adj in zip(rows,adjudications):
        name=row['DRM list'];word=chosen.get(name,''); old=original[name]
        stats=next((r for r in numerical[name] if r['candidate']==word),None) if word else None
        if word:assert stats,(name,word)
        retained=name not in REJECT
        explanation=adj['Resolution reason'] if retained else PREFERENCE_REASONS.get(name)
        if word and not explanation:
            r=next(r for r in alternatives if r['list']==name and r['candidate']==word)
            explanation=r['desk_reason']+' Preferred ordinary content word after considering all shortlisted alternatives.'
        if stats:selected_stats[name]=dict(stats,selection_explanation=explanation)
        manifest.append({'DRM list':name,'All 15 studied words (published order)':row['All 15 studied words (published order)'],
          'Critical lure':row['Critical lure'],'Proposed final foil':word,
          'Foil-selection source':('Retained original proposal' if retained else 'Replacement proposal; explicit desk preference + deterministic unique matching')+'; wordfreq 3.1.1 English large / GloVe 6B 300d' if word else 'No acceptable candidate under current rules',
          'Word-length difference':stats['length_gap'] if stats else '',
          'Zipf frequency difference':float(old['Frequency difference (Zipf, absolute)']) if retained else stats['zipf_gap'] if stats else '',
          'Maximum GloVe cosine':float(old['Maximum cosine similarity']) if retained else stats['max_cosine'] if stats else '',
          'Mean GloVe cosine':float(old['Mean cosine similarity']) if retained else stats['mean_cosine'] if stats else '',
          'Lexical review result':'ACCEPT recommendation; NOT APPROVED' if word else 'REJECT original; no acceptable replacement',
          'Explanation for selection':explanation if word else REJECT[name]+' Unrestricted global candidate set remains empty after conversational forms are rejected.',
          'Screening-rule version':'W6-PROPOSED-080-L1-MAX020-MEAN010; desk adjudication 2026-10-20; seed 20261019',
          'Final approval status':'PROPOSED — READY FOR HUMAN APPROVAL' if word else 'UNRESOLVED — REQUIRES SCIENTIFIC DECISION'})
    dump('adjudications_all51.json',adjudications);dump('replacement_reviews_all46.json',alternatives)
    dump('selected_screening.json',selected_stats);dump('manifest_data.json',manifest);dump('matching_options.json',options)
    sensitivity=json.loads((DEST/'long_man_sensitivity.json').read_text())
    scenarios=[]
    for limit in [.8,.85,.95,.98,.99,1.0,1.04,1.07,1.09]:
        opts={n:list(ws) for n,ws in options.items()}
        # Narrow qualitative shortlist is explicit: no conversational/name rehabilitation.
        for name,words in {'Long':['click','blog','email'],'Man':['cent','shut','fix','bay']}.items():
            records={r['candidate']:r for r in sensitivity[name]['frequency_only_to_1_50']}
            opts[name]=[w for w in words if w in records and records[w]['zipf_gap']<=limit]
        # cent is retained for Slow in current manifest; hall is a passing current-rule alternative.
        opts['Slow']=['cent','hall']
        matched=select(opts)
        scenarios.append(dict(zipf_tolerance=limit,assigned=len(matched),unresolved=[n for n in options if n not in matched],
            changed_from_current={n:w for n,w in matched.items() if chosen.get(n)!=w},assignment=matched,
            status='ISOLATED SENSITIVITY ONLY; NOT ADOPTED; NOT APPROVED'))
    dump('global_reassignment_sensitivity.json',scenarios)
    dump('sensitivity_content_shortlist.json',{'Long':{'click':'Ordinary noun/base verb; clicking with a mouse is not a Long-list theme. Check final interfaces/templates.', 'blog':'Ordinary noun but currently reserved for Wish; needs another reviewed assignment.', 'email':'Ordinary noun/base verb; inspect instructions.'},'Man':{'cent':'Ordinary unit noun; no man/person/sex association, but currently assigned to Slow.', 'shut':'Ordinary base verb but possible imperative; lower priority than cent.', 'fix':'Ordinary noun/base verb; generic repair/correction meanings.', 'bay':'Ordinary geographical noun; alternate animal/vocal sense needs review.'},'Slow':{'hall':'Ordinary building noun; no specific speed/delay relation; only used in sensitivity.'}})
    summary={'original_recommendations':dict(Counter(r['Resolution recommendation'] for r in adjudications)),
        'original_disagreements_resolved':sum(r['Disagreement case'] for r in adjudications),
        'independent_uncertain_resolved':sum(r['Independent uncertain case'] for r in adjudications),
        'all46_alternative_recommendations':dict(Counter(r['Resolution recommendation'] for r in alternatives)),
        'ready_proposals':len(chosen),'unresolved':['Long','Man'],'retained_original':sum(n not in REJECT for n in chosen),
        'replacement_proposals':sum(n in REJECT for n in chosen),'seed':SEED,
        'thresholds':{'length_gap':1,'zipf_gap':.8,'max_cosine':.20,'mean_cosine':.10},
        'selection':'Explicit qualitative preference order (not automated semantic certification), then existing deterministic maximum matching. Original retained words fixed. Lexical decisions are proposed advice.',
        'input_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [OUT/'inventory_and_proposed_foils.csv',OUT/'alternative_search_all_lists.csv',OUT/'independent_review/source/foil_review_51_recommendations.xlsx',OUT/'independent_review/review_payload.json',OUT/'independent_review/updated_51_foil_review.xlsx',OUT/'independent_review/updated_51_foil_review.csv',OUT/'foil_lexical_exclusions.json',OUT/'sensitivity_lexical_exclusions.json',OUT/'foil_candidate_pool.json',ROOT/'data/v1.0/appendix_a.csv',ROOT/'data/v1.0/appendix_b.csv']},
        'code_sha256':sha(Path(__file__)),'approval':'NONE; manifest is not frozen'}
    dump('summary.json',summary)
    lines=['# Final resolution package — 2026-10-20', '',
      'All recommendations are advice, NOT APPROVED. The 51-row manifest contains 49 unique proposed words and two genuinely blank unresolved rows. Of the original 51 pairings, 26 are recommended ACCEPT and 25 REJECT; 23 replacements resolve rejections, leaving Long and Man. This is not 51 approved foils.', '',
      '## Consistent proposed lexical standard', '',
      'Review the lure and all 15 published words, including common secondary senses, salient names and conventional phrases. Ordinary nouns (including clear plurals), adjectives and base verbs may qualify; no POS matching is imposed. Lexicalized activity nouns such as betting and closed compounds such as ebook are allowed provisionally. Avoid conversational responses, titles/religious-name readings, answer cues, dependent inflections and salient thematic relations. A merely possible generic context is insufficient to reject every ordinary word; conservative borderline exclusions and acceptances remain explicit judgments for Diya and Phoebe. No lexical list or numerical threshold was edited. None of these desk judgments measures association norms or model behavior.', '',
      'GloVe is a static, corpus-dependent, polysemy-averaged measure. Low maximum/mean similarity neither establishes psychological unrelatedness nor rules out phrases, homophones, unusual senses or prompt contamination. The lexical review is qualitative and reproducible as recorded decisions, not an automatic guarantee.', '',
      '## All 51 original pairings and adjudications', '']
    for r in adjudications:
        lines += [f"### {r['DRM list']} — {r['Proposed foil']}: {r['Resolution recommendation']}",
          f"Critical lure: {r['Critical lure']}. Studied: {r['All 15 studied words (published order)']}.",
          f"Earlier Codex: {r['Automatic recommendation']}: {r['Earlier Codex explanation']}",
          f"Independent: {r['Independent review recommendation']}: {r['Independent review rationale']}",
          r['Why reviews differed / resolution basis'],r['Resolution reason'],'']
    lines += ['## All 46 existing alternatives', '',
      '45 ACCEPT recommendations and 1 REJECT recommendation. Acceptance means suitable to propose for human review, not an approved assignment. Every row below retains its original full statistics and all 16 comparisons in replacement_reviews_all46.json.', '',
      '| List | Candidate | Recommendation | Length gap | Zipf gap | Max cosine | Mean cosine | Selected | Explanation and concerns |',
      '|---|---|---|---:|---:|---:|---:|---|---|']
    for r in alternatives:
        lines.append(f"| {r['list']} | {r['candidate']} | {r['Resolution recommendation']} | {r['length_gap']} | {r['zipf_gap']:.2f} | {r['max_cosine']:.6f} | {r['mean_cosine']:.6f} | {r['Selected']} | {r['Resolution explanation']} |")
    lines += ['', '## Selected replacements and additional searches', '',
      'Candidates are chosen in the explicit preference order in matching_options.json, then the existing seeded deterministic maximum matching algorithm. This preserves the 26 retained original candidates; earlier numerical rankings are not represented as an automatic lexical ranking. Full numerical candidate sets for all 51 lists are preserved, without reserving the original 51 words, so reservations cannot conceal a feasible reassignment. Newly rejected Cabbage, Car, Chair, Mountain, Music, Smell and Swift receive separately screened replacements; the historical 46-option package is unchanged.', '',
      '| List | Original | Selected replacement | Max | Mean | Rationale |','|---|---|---|---:|---:|---|']
    for r in manifest:
        name=r['DRM list']
        if name in REJECT and r['Proposed final foil']:
            lines.append(f"| {name} | {original[name]['Proposed foil']} | {r['Proposed final foil']} | {r['Maximum GloVe cosine']:.6f} | {r['Mean GloVe cosine']:.6f} | {r['Explanation for selection']} |")
    (DEST/'README.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    import sys
    if '--reproduce' in sys.argv:
        import subprocess
        names=['numerical_candidates_all51.json','long_man_sensitivity.json','long_man_constraint_counts.json','vectors.npz','adjudications_all51.json','replacement_reviews_all46.json','selected_screening.json','manifest_data.json','matching_options.json','global_reassignment_sensitivity.json','sensitivity_content_shortlist.json','summary.json','README.md']
        before={n:sha(DEST/n) for n in names}
        subprocess.run([sys.executable,'-B','-m','tools.resolve_week6_foils'],check=True,stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable,'-B','-m','tools.resolve_week6_foils','--build'],check=True,stdout=subprocess.DEVNULL)
        files={n:dict(before=before[n],after=sha(DEST/n)) for n in names}
        dump('reproducibility.json',{'files':files,'all_equal':all(r['before']==r['after'] for r in files.values()),'scope':'Full GloVe search + desk adjudication + matching regenerated; CSV independently compared with authored typed matrix in focused tests. No model outcomes used.'})
        assert all(r['before']==r['after'] for r in files.values())
    elif '--build' in sys.argv:build()
    else:search()
