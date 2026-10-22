"""Pre-outcome POS sensitivity audit; no approvals, models or frozen-data writes."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from prepare_week6_noun_revision import ROOT,Q,WN,wordnet,protected_words,csv_rows,sha

SOURCE=Q/'noun_only_2026-10-21'
DEST=Q/'pos_matching_2026-10-21'
SEED=20261019
ADJECTIVES={'Beautiful','Bitter','Black','Cold','High','Long','Rough','Slow','Soft','Sweet'}
AMBIGUOUS={'Command','Sleep','Smell','Smoke','Whistle','Wish','Swift'}
GENERAL_USE={
    'Anger':'Primarily the emotion noun; a common causative verb also exists.',
    'Black':'Color adjective and color noun are both ordinary; a verb also exists. Context favors the property reading.',
    'Cold':'Ordinary temperature adjective; the illness noun is also common but not the main list theme.',
    'Command':'Common noun and verb; no corpus-based predominance is asserted.',
    'Sleep':'Common state/activity noun and intransitive verb; isolated list does not fix grammatical use.',
    'Smell':'Common odor noun and perception/emission verb; no unique predominant POS is established here.',
    'Smoke':'Common substance noun and activity/emission verb; no unique predominant POS is established here.',
    'Whistle':'Common sound/instrument noun and action verb; no unique predominant POS is established here.',
    'Wish':'Very common desire verb and established desire noun; the mixed list does not uniquely fix one.',
    'Swift':'Ordinary speed adjective, bird noun and proper surname; list explicitly cues both speed and the author.',
}
# Labels are contextual desk interpretations, NOT recovered syntactic gold labels.
INTENT={
    'Anger':('noun','emotion/state; rage, wrath and emotion favor the noun over the causative verb'),
    'Beautiful':('adj','aesthetic quality; ugly, pretty, homely, lovely and gorgeous are adjective associates'),
    'Bitter':('adj','taste/emotional quality; sour, sweet, angry and mad support adjective readings'),
    'Black':('adj','color/dark quality; white, dark and charred favor an adjective; the color noun remains possible'),
    'Bread':('noun','food substance/loaf; flour, dough and crust, not the culinary verb to bread'),
    'Butterfly':('noun','insect; moth, cocoon and wing; stomach also cues the figurative noun'),
    'Cabbage':('noun','vegetable; lettuce, sauerkraut and slaw, not an unusual verb'),
    'Car':('noun','vehicle; automobile, sedan, van and taxi'),
    'Carpet':('noun','floor covering; rug, floor and wool, not the verb to carpet'),
    'Chair':('noun','seat/furniture; stool, recliner and bench, not the meeting-chair verb'),
    'Cold':('adj','temperature quality; hot, warm, frigid and chilly, not the illness noun'),
    'Command':('noun','working reading: an order; order/officer/army coexist with obey/do/tell/shout, so noun versus verb is not uniquely recoverable'),
    'Cottage':('noun','dwelling; cabin, house and hut; cheese cues the same noun in a compound'),
    'Cup':('noun','vessel; mug, saucer and goblet, not the hand-shaping verb'),
    'Doctor':('noun','medical professional; nurse, physician and surgeon, not the alteration verb'),
    'Flag':('noun','banner/emblem; stripes, pole and national, not the decline/mark verb'),
    'Foot':('noun','body part/measurement unit; toe, ankle, inch and yard, not paying a bill'),
    'Fruit':('noun','produce; apple, pear, berry and ripe, not the fruiting verb'),
    'Girl':('noun','person; boy, daughter and sister'),
    'Health':('noun','condition/wellbeing; sickness, disease and vigor'),
    'High':('adj','height/elevation; low, tall, above, sky and cliff, not intoxication or a high-point noun'),
    'Justice':('noun','fairness/legal concept; law, courts, jury and fair, not a proper-name interpretation'),
    'King':('noun','monarch/chess piece; queen, throne, crown and chess, not the uncommon crowning verb'),
    'Lamp':('noun','lighting object; bulb, shade and cord'),
    'Lion':('noun','animal; tiger, mane, cub and feline'),
    'Long':('adj','extent/duration; short, narrow, far, hair, road and distance; John/island/underwear cue compounds, not the desire verb long for'),
    'Man':('noun','person/adult male; husband, father, beard and person, not the staffing verb'),
    'Mountain':('noun','landform; hill, summit, peak and steep'),
    'Music':('noun','musical sound/activity; melody, orchestra and rhythm'),
    'Mutton':('noun','meat; lamb, sheep, chops and stew'),
    'Needle':('noun','sewing/medical object; thread, pin, syringe and thimble, not the teasing verb'),
    'Pen':('noun','writing implement; pencil, quill and marker, not the writing/confining verb'),
    'River':('noun','watercourse; stream, creek and brook'),
    'Rough':('adj','uneven/coarse quality; smooth, bumpy, jagged and coarse; riders also cues a nominalized phrase'),
    'Shirt':('noun','garment; blouse, sleeves, collar and cuffs'),
    'Sleep':('noun','working reading: state/activity; bed/rest/slumber coexist with wake/snore/doze, so noun versus verb remains ambiguous'),
    'Slow':('adj','speed/tempo quality; fast, lethargic, sluggish and quick, with possible verb/adverb senses'),
    'Smell':('noun','working reading: odor/sensation; aroma/scent/stench coexist with sniff/breathe/hear/see, so verb perception is also salient'),
    'Smoke':('noun','working reading: airborne substance; pollution/ashes/fire coexist with cigarette/pipe/puff, supporting both noun substance and verb activity'),
    'Soft':('adj','texture/intensity quality; hard, plush, fluffy and tender; loud also cues sound quality'),
    'Spider':('noun','animal; arachnid, web and tarantula'),
    'Stove':('noun','heating/cooking appliance; oven, kitchen and furnace'),
    'Sweet':('adj','taste/pleasant quality; sour, bitter, nice and good; candy can also cue a count noun sweet'),
    'Swift':('adj','working reading: fast/rapid; Jonathan, Gulliver and author simultaneously cue the proper noun Jonathan Swift; bird noun is possible in the dictionary but not clearly supported by this list'),
    'Thief':('noun','person; robber, crook, burglar and bandit'),
    'Trash':('noun','waste; garbage, rubbish, landfill and debris, not the destruction/criticism verb'),
    'Trouble':('noun','problem/difficulty; problem, difficulty, danger and sorrow, not the bothering verb'),
    'Whiskey':('noun','alcoholic drink; liquor, bourbon, scotch and rye'),
    'Whistle':('noun','working reading: sound/signal/instrument; train/noise/sound coexist with blow/sing/lips, supporting both noun and verb'),
    'Window':('noun','opening/architectural object; pane, sill, sash and shutter'),
    'Wish':('noun','working reading: desire; thought/star/bone/well coexist with want/hope/think/for, supporting both noun and verb'),
}

# Manually reviewed alternatives, before any response collection. Numerical
# ranking is applied within the same qualitative tier, not used as semantic proof.
OPTIONS={
    'Beautiful':{'strategic':0,'automatic':1,'permanent':1},
    'Bitter':{'binary':0,'mutual':1,'indoor':1},
    'Black':{'global':0,'stable':1,'honest':1},
    'Cold':{'wise':0,'dual':1,'legal':2},
    'High':{'frank':0,'dear':2,'weird':2},
    'Long':{'okay':0},
    'Rough':{'valid':0,'solar':1,'noble':1},
    'Slow':{'bare':0,'lone':1,'epic':1},
    'Soft':{'dual':0,'epic':1,'naval':1},
    'Sweet':{'naval':0,'solar':1,'exact':1},
    'Swift':{'vague':0,'blank':2,'cruel':2},
    'King':{'fuel':0,'tube':1,'mile':1},
}
CONCERNS={
    ('Beautiful','strategic'):'Ordinary adjective about planning; no salient aesthetic/list association identified. Relational rather than strongly gradable: coarse POS match only.',
    ('Beautiful','automatic'):'Established adjective; automatic camera modes provide a generic picture/scene link.',
    ('Beautiful','permanent'):'Established adjective; permanent makeup/hair treatment gives an indirect beauty/girls/woman link.',
    ('Bitter','binary'):'Established technical adjective; no salient taste/anger association found. Usually non-gradable, unlike bitter; review coarse POS and familiarity.',
    ('Bitter','mutual'):'Ordinary adjective; mutual anger/hatred is a possible emotional link to angry/mad.',
    ('Bitter','indoor'):'Ordinary adjective; indoor versus cold/outdoor environments is an indirect studied-cold link.',
    ('Black','global'):'Ordinary adjective; no direct color/darkness relation found. Mean cosine is close to 0.10; general global-coal/environment links remain possible.',
    ('Black','stable'):'Common adjective plus noun/verb; stable colors/inks is a weak indirect connection.',
    ('Black','honest'):'Common adjective; moral black/white versus honesty is an indirect sense relationship.',
    ('Cold','wise'):'Common adjective about judgment; no salient temperature/list association identified. Wise is also a surname, but the ordinary adjective use is well established.',
    ('Cold','dual'):'Established adjective; generic dual heating/cooling systems give a broad indirect link.',
    ('Cold','legal'):'DO NOT PREFER: cold case is an established legal-investigation association, despite intended temperature sense.',
    ('High','frank'):'Common candid/honest adjective; no salient elevation/list association identified. Also a frequent personal name; lowercase dictionary adjective reading needs explicit review, no name-only exception is adopted.',
    ('High','dear'):'DO NOT PREFER: dear meaning expensive overlaps high prices in an alternative high sense.',
    ('High','weird'):'DO NOT PREFER: altered behavior/intoxication links weird to high, analogous to the rejected funny pairing.',
    ('Long','okay'):'CONDITIONAL: common satisfactory adjective, but also conversational response/interjection; earlier avoid-conversational-foils preference is not silently waived. Needs a uniform lexical-policy decision and review of its mainly predicative use.',
    ('Rough','valid'):'Ordinary adjective about validity; no salient texture/list link found. Fixed degree/gradable syntax is not matched by the coarse POS rule.',
    ('Rough','solar'):'Ordinary adjective; solar roads/solar heat on sand are possible broad indirect studied-road/sand links.',
    ('Rough','noble'):'Ordinary adjective and noun; noble/rugged character can be an indirect narrative association.',
    ('Slow','bare'):'Common adjective about uncovered/empty state, also a verb; no salient speed/list relationship found. A genuine adjective, not a past-participle rescue.',
    ('Slow','lone'):'Common adjective, mostly attributive; broader syntactic distribution differs from slow. No salient pace/list relation found.',
    ('Slow','epic'):'Common adjective/noun; long epic narratives can be slow, an indirect duration/pace link.',
    ('Soft','dual'):'Established adjective about twofold nature; no salient texture/intensity link found. Often technical/attributive and non-gradable; human syntax review needed.',
    ('Soft','epic'):'Common adjective/noun; generally unrelated, but intensity/evaluative reading is broader than softness.',
    ('Soft','naval'):'Ordinary relational adjective; soft power versus naval power gives a possible indirect alternative-sense link.',
    ('Sweet','naval'):'Ordinary military adjective; no salient taste/food/list link found. Relational adjective differs from gradable sweet; coarse POS match only.',
    ('Sweet','solar'):'Ordinary relational adjective; plant sugar/photosynthesis is a broad indirect sun-food link.',
    ('Sweet','exact'):'Ordinary adjective; exact sugar measurements in cake recipes are a generic indirect connection.',
    ('Swift','vague'):'Ordinary adjective; no salient speed/list phrase identified. This matches only the proposed fast/rapid reading, not Jonathan Swift as a proper noun; human sense adjudication required.',
    ('Swift','blank'):'DO NOT PREFER: Blank Space is a Taylor Swift song; an alternative proper-name association can contaminate this pairing.',
    ('Swift','cruel'):'DO NOT PREFER: Cruel Summer is a Taylor Swift song; an alternative proper-name association can contaminate this pairing.',
    ('King','fuel'):'Common mass noun plus verb; no salient monarch/chess/list link found. Previously rejected Music-fuel advice/decisions do not constitute approval or rejection of this different pairing.',
    ('King','tube'):'Common singular noun/verb; no salient royal/chess link found; incidental product/place names cannot be exhaustively excluded.',
    ('King','mile'):'Common unit noun; no salient royal/chess link found; unit versus person difference remains beyond coarse POS matching.',
}


def dump(name,value):
    (DEST/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')


def rank(name,stat,tier):
    tie=hashlib.sha256(f'{SEED}|{name}|{stat["candidate"]}'.encode()).hexdigest()
    return (tier,stat['length_gap'],stat['zipf_gap'],stat['max_cosine'],tie,stat['candidate'])


def main():
    DEST.mkdir(exist_ok=True)
    previous=json.loads((SOURCE/'noun_manifest_data.json').read_text())
    ix,definitions,_=wordnet()
    pool=json.load(gzip.open(Q/'policy_comparison_2026-10-20/numerical_candidates_100.json.gz','rt'))
    by_word={name:{s['candidate']:s for s in ss} for name,ss in pool.items()}
    frequencies=dict(json.loads((Q/'foil_candidate_pool.json').read_text()))
    vc=np.load(Q/'final_resolution_2026-10-20/vectors.npz',allow_pickle=False)
    vectors=dict(zip(vc['tokens'],vc['vectors']))
    refs_by_name={r['DRM list']:[r['Critical lure']]+[s.casefold() for s in r['All 15 studied words'].split(' | ')] for r in previous}
    forbidden=protected_words()
    source_a=defaultdict(list)
    for r in csv_rows(ROOT/'data/v1.0/appendix_a.csv'):
        source_a[r['list']].append((int(r['position']),r['word']))
    lures={r['critical_item'] for r in csv_rows(ROOT/'data/v1.0/appendix_b.csv')}
    assert {r['DRM list'] for r in previous}==set(source_a)-{'Army','Citizen','City','Rubber'}
    assert set(INTENT)=={r['DRM list'] for r in previous}
    audit,manifest,screening,alternatives=[],[],{},[]
    chosen={}
    for r in previous:
        name=r['DRM list'];target,intent=INTENT[name];old=r['Proposed foil']
        assert r['Critical lure']==name.casefold() in lures
        assert r['All 15 studied words'].split(' | ')==[w for _,w in sorted(source_a[name])]
        assert len(r['All 15 studied words'].split(' | '))==15
        category='AMBIGUOUS' if name in AMBIGUOUS else 'ADJECTIVE' if name in ADJECTIVES else 'NOUN'
        old_compatible=bool(old and (old in ix[target] or (target=='noun' and old=='ebook')))
        audit.append({
            'DRM list':name,'Critical lure':r['Critical lure'],'All 15 studied words':r['All 15 studied words'],
            'Contextual category':category,'Intended POS (working interpretation)':target,
            'General grammatical use (desk, not measured frequency)':GENERAL_USE.get(name,'Ordinary primary '+target+' reading; alternative dictionary POS are listed separately.'),
            'Predominant/contextual interpretation':intent,
            'Dictionary POS alternatives':'; '.join(p for p in ix if r['Critical lure'] in ix[p]),
            'POS/sense confidence':'AMBIGUOUS; explicit human choice needed' if name in AMBIGUOUS else 'Context favors working reading; isolated words do not uniquely encode syntax',
            'Previous noun-only foil':old,'Previous foil dictionary POS':'; '.join(p for p in ix if old in ix[p]) if old!='ebook' else 'noun (Cambridge)',
            'Previous POS compatibility':'COMPATIBLE conditional on intended reading' if old_compatible and name in AMBIGUOUS else 'COMPATIBLE' if old_compatible else 'MISMATCH' if old else 'UNRESOLVED',
            'Dictionary resource':'Princeton WordNet 3.0; intended sense inferred from all 15 published associates, not empirical POS frequency',
            'Human interpretation status':'PROPOSED; NOT APPROVED',
        })
        if name in OPTIONS:
            ordered=sorted(OPTIONS[name],key=lambda w:rank(name,by_word[name][w],OPTIONS[name][w]))
            word=ordered[0]
            assert OPTIONS[name][word]==0
        else:
            word=old
        assert word in by_word[name]
        assert word not in forbidden
        assert word in ix[target] or (target=='noun' and word=='ebook')
        assert word not in chosen.values()
        chosen[name]=word
        stats=by_word[name][word]
        values=np.array([vectors[word]@vectors[ref] for ref in refs_by_name[name]])
        assert abs(float(values.max())-stats['max_cosine'])<1e-12
        assert abs(float(values.mean())-stats['mean_cosine'])<1e-12
        assert stats['length_gap']<=1 and stats['zipf_gap']<=1 and values.max()<=.2 and values.mean()<=.1
        # Original decisions remain tied to the original PDF foil, never transferred.
        if word==r['PDF reviewed foil']:
            assert 'reject' not in [r['Original Phoebe decision'],r['Original Diya decision']]
        flags=CONCERNS.get((name,word),r['Lexical/semantic concerns'])
        if name in AMBIGUOUS:
            flags+=' Ambiguous lure: working '+target+' interpretation requires joint scientific confirmation.'
        boundary=stats['max_cosine']>=.19 or stats['mean_cosine']>=.09
        if boundary:
            flags+=' Near an unchanged semantic cutoff; passed without rounding or relaxing it.'
        review=(name in AMBIGUOUS or name in {'Black','Bread','Bitter','Foot','Girl','High','Music','Mutton','Soft','Stove','Sweet','Trash'} or boundary)
        recommendation='UNRESOLVED' if name=='Long' else 'NEEDS HUMAN REVIEW' if review else 'ACCEPT RECOMMENDATION'
        rationale=('New common '+target+' proposal under the POS-matching refinement; '+intent+'.' if name in OPTIONS
                   else 'Retain the existing noun-eligible proposal under the documented '+target+' reading; '+intent+'.')
        if name=='Long':
            rationale+=' CONDITIONAL alternative only: do not activate under the earlier conversational-word preference until jointly decided.'
        manifest.append({
            'DRM list':name,'All 15 studied words':r['All 15 studied words'],'Critical lure':r['Critical lure'],
            'Critical-lure part of speech':category,'Intended lure POS':target,
            'Proposed foil':word,'Foil part of speech':target,
            'Foil dictionary POS alternatives':'; '.join(p for p in ix if word in ix[p]) if word!='ebook' else 'noun (Cambridge supplement)',
            'Part-of-speech compatibility':'COMPATIBLE WITH WORKING READING; LURE AMBIGUOUS' if name in AMBIGUOUS else 'COMPATIBLE WITH WORKING READING',
            'Word-length difference':stats['length_gap'],'Zipf frequency difference':stats['zipf_gap'],
            'Lure Zipf':stats['lure_zipf'],'Foil Zipf':stats['candidate_zipf'],
            'Maximum GloVe cosine':stats['max_cosine'],'Mean GloVe cosine':stats['mean_cosine'],
            'Lexical concerns':flags,'Selection rationale':rationale,'Recommendation':recommendation,
            'Scientific approval status':'PROPOSED, NOT APPROVED, NOT FROZEN',
            'Operational eligibility':'UNRESOLVED LEXICAL-POLICY DECISION; CONDITIONAL CANDIDATE ONLY' if name=='Long' else 'PROPOSED under working POS policy; human review pending',
            'Previous noun-only foil':old,'Original PDF-reviewed foil':r['PDF reviewed foil'],
            'Original Phoebe decision':r['Original Phoebe decision'],'Original Diya decision':r['Original Diya decision'],
            'New Phoebe approval':'','New Phoebe notes':'','New Diya approval':'','New Diya notes':'',
        })
        screening[name]=dict(stats,all_16_cosines=[dict(reference=ref,cosine=float(s)) for ref,s in zip(refs_by_name[name],values)])
        for w,tier in OPTIONS.get(name,{}).items():
            stat=by_word[name][w]
            assert w in ix[target] and w not in forbidden
            alternatives.append(dict(list=name,target_POS=target,**stat,qualitative_tier=tier,
                selected=w==word,review=CONCERNS[(name,w)],seed_tie_sha256=rank(name,stat,tier)[4],
                status='COUNTERFACTUAL / DO NOT PREFER' if tier==2 else 'CONDITIONAL REVIEW' if name=='Long' else 'ALTERNATIVE PROPOSAL; NOT APPROVED'))
    assert len(chosen)==len(set(chosen.values()))==51
    window=[]
    for w in ['skill','skills','salary']:
        vals=np.array([vectors[w]@vectors[ref] for ref in refs_by_name['Window']])
        gap=round(abs(frequencies[w]-by_word['Window']['salary']['lure_zipf']),6)
        window.append(dict(candidate=w,length_gap=abs(len(w)-len('window')),zipf_gap=gap,
            candidate_zipf=frequencies[w],max_cosine=float(vals.max()),mean_cosine=float(vals.mean()),
            closest_reference=refs_by_name['Window'][int(vals.argmax())],
            numerical_pass=bool(abs(len(w)-6)<=1 and gap<=1 and vals.max()<=.2 and vals.mean()<=.1)))
    categories=Counter(a['Contextual category'] for a in audit)
    counts=dict(contextual_categories={k:categories[k] for k in ['NOUN','ADJECTIVE','VERB','AMBIGUOUS','OTHER']},
        working_POS=dict(Counter(a['Intended POS (working interpretation)'] for a in audit)),
        previous_compatible=sum(a['Previous POS compatibility'].startswith('COMPATIBLE') for a in audit),
        previous_mismatch=sum(a['Previous POS compatibility']=='MISMATCH' for a in audit),
        previous_unresolved=sum(a['Previous POS compatibility']=='UNRESOLVED' for a in audit),
        working_POS_compatible=len(manifest),remaining_working_POS_mismatches=0,
        ambiguous_lure_rows=len(AMBIGUOUS),unique_numerical_review_candidates=len(chosen),
        strict_lexical_policy_proposals=50,lexical_policy_unresolved=['Long'],
        changed_existing=sum(bool(r['Previous noun-only foil']) and r['Previous noun-only foil']!=r['Proposed foil'] for r in manifest),
        filled_conditionally=['Long'],recommendations=dict(Counter(r['Recommendation'] for r in manifest)),
        ready_to_freeze=False,ready_for_unqualified_joint_signoff=False)
    dump('critical_lure_pos_data.json',audit)
    dump('proposed_pos_matched_data.json',manifest)
    dump('selected_screening.json',screening)
    dump('alternatives.json',alternatives)
    dump('window_version_validation.json',window)
    dump('long_complete_numerical_pool.json',pool['Long'])
    dump('strict_lexical_manifest_50.json',[r for r in manifest if r['DRM list']!='Long'])
    dump('candidate_POS_counts.json',{n:dict(numerical=len(pool[n]),target_POS=INTENT[n][0],dictionary_POS_candidates=sum(s['candidate'] in ix[INTENT[n][0]] for s in pool[n])) for n in INTENT})
    dump('summary.json',counts)
    dump('lure_dictionary_senses.json',{r['Critical lure']:{p:[definitions[p][o] for o in ix[p].get(r['Critical lure'],[])] for p in ix} for r in previous})
    protected=json.loads((SOURCE/'preservation_baseline.json').read_text())
    protected.update({str(p.relative_to(ROOT)):sha(p) for p in SOURCE.rglob('*') if p.is_file()})
    baseline=DEST/'preservation_baseline.json'
    if not baseline.exists():dump('preservation_baseline.json',protected)
    for filename,digest in json.loads(baseline.read_text()).items():
        p=Path(filename);assert sha(p if p.is_absolute() else ROOT/p)==digest,filename
    resources=[WN,Q/'foil_candidate_pool.json',Q/'foil_lexical_exclusions.json',Q/'sensitivity_lexical_exclusions.json',Q/'policy_comparison_2026-10-20/numerical_candidates_100.json.gz',Q/'final_resolution_2026-10-20/vectors.npz',SOURCE/'noun_manifest_data.json',SOURCE/'reviewer_decisions.json']
    dump('provenance.json',dict(date='2026-10-21',seed=SEED,
        introduced_before_outcomes='POS matching proposed as a methodological refinement before Qwen outcomes were collected in this workflow; no response-generation call is made.',
        POS_policy='PROPOSED strict common POS for a documented intended reading. Ambiguous source readings need human adjudication. No noun/other-POS fallback to fill a gap.',
        lexical_policy='Existing hard exclusion files unchanged. Long-okay is a separately flagged conditional interpretation of the prior avoid-conversational-foils preference; absent from strict manifest until human decision.',
        selection='Retain compatible existing proposals except flagged King-cool; inspect complete existing numerical pools for POS candidates, record qualitative tiers, then sort (tier, length_gap, Zipf_gap, max_cosine, sha256(seed|list|candidate), spelling). One tier-0 preferred candidate per changed list; check global uniqueness. This is reproducible curated selection, not random or statistically optimal selection.',
        resources='Existing wordfreq 3.1.1 English large top-50000, Zipf>=3; GloVe 6B 300d normalized float64 cache; Princeton WordNet 3.0 via NLTK. No new resource downloads.',
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in resources},
        dictionary_caveats='Dictionary POS membership does not establish contemporary predominance/commonness. Contextual intended labels and common-use judgments are desk inferences, not source-supplied annotations, modern corpus probabilities, or human approvals.',
        sources=['https://wordnet.princeton.edu/documentation/wn1wn','https://dictionary.cambridge.org/dictionary/english/ok','https://dictionary.cambridge.org/dictionary/english/swift?topic=other-wild-birds','https://artists.spotify.com/songwriter/1AHTiowIWg25JvwX4wr1MR']))
    print(json.dumps(counts,indent=2))


if __name__=='__main__':main()
