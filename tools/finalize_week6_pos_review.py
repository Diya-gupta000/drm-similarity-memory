"""Independent final desk review, fresh Long search, and unapproved proposals."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from prepare_week6_noun_revision import ROOT,Q,WN,wordnet,protected_words,csv_rows,sha
from prepare_week6_pos_matching import INTENT
from propose_week6_foils import matching

SOURCE=Q/'pos_matching_2026-10-21'
DEST=Q/'final_pos_review_2026-10-21'
SEED=20261019

AMBIGUOUS={
 'Command':dict(previous='noun',recommended='noun',confidence='MODERATE',
   reason='Order is the leading associate and an object that one obeys; army/officer/general/soldier support an issued order. Do/tell/shout/halt also support the verb, so the source does not uniquely determine syntax.'),
 'Sleep':dict(previous='noun',recommended='noun',confidence='MODERATE',
   reason='Bed, rest, blanket, slumber, nap and peace support the state/activity noun. Wake, snore and doze also support the verb; many associates themselves have both POS. Retain the state noun as a working interpretation, not a uniquely established intention.'),
 'Smell':dict(previous='noun',recommended='noun',confidence='MODERATE',
   reason='Aroma, whiff, scent, stench, fragrance and perfume support an odor/sensation noun. Sniff/breathe/hear/see also support sensory verbs; joint interpretation is still required.'),
 'Smoke':dict(previous='noun',recommended='noun',confidence='HIGH contextual preference; not exclusive',
   reason='Cigarette, blaze, pollution, ashes, chimney, fire, tobacco, lungs and flames strongly support the airborne-substance noun. Puff/billows/stink/stain can also be verbs; that does not erase the concrete noun theme.'),
 'Whistle':dict(previous='noun',recommended='noun',confidence='MODERATE',
   reason='Train, noise, tune, sound, song and call support a signal/sound/instrument noun, including train whistle and wolf whistle. Sing/blow/lips also support the action verb. The noun is defensible but not unambiguous.'),
 'Wish':dict(previous='noun',recommended='verb',confidence='MODERATE; EXPLICIT PROPOSED CHANGE',
   reason='Want, dream, desire, hope, think, get and for support the desire action and wish-for construction. Well/star/bone/ring/true retain noun/compound readings, including wishing well/wishbone and a wish coming true. Recommend the verb as a proposed refinement, not a correction of known source annotations; blog has an established base-verb use.'),
 'Swift':dict(previous='adj',recommended='adj',confidence='LOW for a single exclusive POS; mixed senses explicit',
   reason='Fast/slow/rapid/quick plus river/current/stream/water/run favor the speed adjective. Jonathan/Gulliver/author explicitly cue the proper noun Jonathan Swift. Vague matches the speed reading only; do not remove or reclassify the name cues to claim full disambiguation.'),
}

# Fresh qualitative review of exactly the previous 20 flagged pairings.
REVIEWS={
 'Bitter':('ACCEPT','Binary is a natural base adjective for a two-way system, unrelated to taste or anger in these 15 associates. Technical familiarity and non-gradability remain a coarse-POS limitation, not an unstated exclusion.'),
 'Black':('ACCEPT','Global is an ordinary adjective without a specific color/darkness sense. Global coal/environment language is a broad possible indirect connection, not a close synonym or distinctive list phrase. Mean cosine is near the unchanged cutoff, which it passes; no safety margin is invented.'),
 'Bread':('ACCEPT','Reply has an ordinary response-noun use and no salient food/loaf/flour association. The verb reading is common too. Final instructions must avoid an incidental reply token; no final experimental prompt validation is claimed here.'),
 'Chair':('ACCEPT','Ocean is a natural singular noun. Beach seating provides a generic possible connection, but no beach term is studied and there is no specific relation to swivel/recliner/stool/cushion. The close mean-cosine cutoff is reported rather than tightened post hoc.'),
 'Command':('NEEDS JOINT DECISION','Protein is a natural substance noun without a salient army/order/obey link. It matches the recommended command-as-order noun only; it does not match command as a verb. Confirm the intended lure reading before accepting this pairing.'),
 'Foot':('ACCEPT','Visa has an established lowercase travel-permit noun use. Visa as a card brand is an alternative reading, and travel can involve walking, but neither is a specific foot/shoe/toe/measurement association. Admit common content senses consistently, not name-only tokens.'),
 'Girl':('ACCEPT','East is a natural direction noun, also adjective/adverb. Capitalized region/name readings do not make the ordinary noun unavailable. East Asian girls is a generic combination, not a distinctive relationship to boy/niece/daughter/sister; count versus mass noun is not controlled by the present coarse-POS rule.'),
 'High':('NEEDS JOINT DECISION','Frank is a common candid adjective and numerically valid for the elevation reading. It is also a frequent personal name, and aggregate Zipf frequency does not isolate adjective use. Jointly decide whether that ambiguity is acceptable under a uniform common-content-word rule; do not assert name-independent frequency matching.'),
 'Music':('REJECT','Labor has an established noun use, but work/labor songs are a documented music tradition and link labor to sing, rhythm, melody and art. This is a meaningful indirect association missed by the numerical screen, so recommend replacing labor rather than dismissing it as a generic possibility.'),
 'Mutton':('ACCEPT','Suffix is an ordinary linguistic-unit noun (also a verb), with no salient sheep/meat/chops/stew association. It is technical but recognizable, and its low Zipf frequency closely matches mutton. No familiarity or rare-sense exception is required.'),
 'Sleep':('NEEDS JOINT DECISION','Mayor is a natural public-office noun with no salient bed/dream/slumber association. It matches the state-noun reading of sleep, not its verb reading. The ambiguity belongs to the target interpretation, not a numerically failed or unnatural foil.'),
 'Smell':('NEEDS JOINT DECISION','Logic is a common abstract noun, matching the recommended odor/sensation noun. A figurative smell-test of reasoning is a possible indirect relationship; its strength is uncertain. Confirm both the noun interpretation and whether that reasoning idiom makes logic unsuitable; no empirical association claim is made.'),
 'Smoke':('NEEDS JOINT DECISION','Prize is a natural award noun (also a verb) without a salient cigarette/fire/chimney association. It matches smoke as a substance noun. The noun interpretation is relatively well supported, but must be explicitly adopted rather than assuming the activity verb away.'),
 'Soft':('ACCEPT','Dual is an established adjective about twofold nature; no specific texture, loudness, pillow or fur relationship is evident. It is often technical/non-gradable, so acceptance assumes the uniformly proposed coarse-POS policy rather than identical syntactic distribution.'),
 'Stove':('NEEDS JOINT DECISION','Ebook is a conventional singular digital-book noun with an e-book spelling alias. Cookbooks are an indirect content-based stove/cook/kitchen connection, although ebook does not mean cookbook. Decide shortening/alias policy and whether that content link is too strong; do not promote the original accept? into acceptance.'),
 'Sweet':('ACCEPT','Naval is an ordinary adjective concerning a navy, not a taste/food word. Navy food/rations are a generic connection rather than a salient sweet/candy/sugar/honey relation. This accepts a relational adjective under coarse POS matching, not matched gradability.'),
 'Swift':('NEEDS JOINT DECISION','Vague is a natural adjective with no identified strong speed/list phrase. It matches the recommended speed adjective but cannot match the explicitly cued proper-name sense of Swift. A mixed-sense source needs an explicit human interpretation, not a claim that all senses have been controlled.'),
 'Trash':('NEEDS JOINT DECISION','Comic has common comedian/comic-book noun readings and an adjective reading. Trash/trashy comics and discarded printed material are possible meaningful evaluative/material links to garbage/junk/rubbish. Their strength is uncertain; do not claim an obvious semantic PASS or automatically reject every generic combination.'),
 'Whistle':('NEEDS JOINT DECISION','Terrace is a natural location noun without a salient sound/train/lips/blow association. It matches the recommended signal/instrument noun. Its specialized verb sense is not used to pretend it matches whistle as an ordinary action verb.'),
 'Wish':('NEEDS JOINT DECISION','Blog has an established common base-verb use as well as a noun use. It matches the newly recommended desire verb for wish; the previous noun interpretation is explicitly preserved in history. Jointly decide that POS change and the conventional-shortening policy; no final approval follows from compatibility.'),
}


def dump(name,value):
    (DEST/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')


def fresh_long_scan(frequencies,forbidden,refs,ix,lure_zipf):
    needed={w for w in frequencies if 3<=len(w)<=5 and w not in forbidden}
    needed.update(refs)
    vectors={};hasher=hashlib.sha256()
    with (ROOT/'data/embeddings/.cache/week6-glove-6b/glove.6B.300d.txt').open('rb') as stream:
        for raw in stream:
            hasher.update(raw)
            token,_,numbers=raw.partition(b' ')
            word=token.decode('utf8')
            if word not in needed:continue
            vector=np.fromstring(numbers.decode(),sep=' ',dtype=np.float64)
            norm=np.linalg.norm(vector)
            if len(vector)==300 and np.isfinite(vector).all() and norm>0:vectors[word]=vector/norm
    assert hasher.hexdigest()=='91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed'
    result=[]
    for word in sorted(needed-set(refs)):
        if word not in frequencies or word not in vectors:continue
        scores=np.array([vectors[word]@vectors[ref] for ref in refs])
        if scores.max()>.2 or scores.mean()>.1:continue
        result.append(dict(candidate=word,length_gap=abs(len(word)-4),zipf_gap=round(abs(frequencies[word]-lure_zipf),6),
            lure_zipf=lure_zipf,candidate_zipf=frequencies[word],max_cosine=float(scores.max()),mean_cosine=float(scores.mean()),
            closest_reference=refs[int(scores.argmax())],dictionary_POS=[p for p in ix if word in ix[p]],
            within_current_frequency=round(abs(frequencies[word]-lure_zipf),6)<=1))
    result.sort(key=lambda r:(r['zipf_gap'],r['length_gap'],r['max_cosine'],hashlib.sha256(f'{SEED}|Long|{r["candidate"]}'.encode()).hexdigest(),r['candidate']))
    in_band=[w for w in needed-set(refs) if round(abs(frequencies[w]-lure_zipf),6)<=1]
    dump('long_search_provenance.json',dict(canonical_glove_sha256=hasher.hexdigest(),vocabulary='Entire existing wordfreq 3.1.1 English-large top-50000 filtered pool; ASCII lowercase 3-5 letters, Zipf>=3, both documented exclusions/55-list variants',vocabulary_eligible_before_embedding=len(needed-set(refs)),embedding_available=sum(w in vectors for w in needed-set(refs)),current_frequency_band_before_embedding=len(in_band),current_frequency_band_with_embedding=sum(w in vectors for w in in_band),current_frequency_band_missing_embedding=sorted(w for w in in_band if w not in vectors),semantic_survivors_any_frequency=len(result),status='Current-rule search plus labeled frequency-only sensitivity; no expansion adopted'))
    return result


def main():
    DEST.mkdir(exist_ok=True)
    old=json.loads((SOURCE/'proposed_pos_matched_data.json').read_text())
    ix,_,_=wordnet();forbidden=protected_words()
    frequencies=dict(json.loads((Q/'foil_candidate_pool.json').read_text()))
    pools=json.load(gzip.open(Q/'policy_comparison_2026-10-20/numerical_candidates_100.json.gz','rt'))
    lookup={n:{s['candidate']:s for s in rows} for n,rows in pools.items()}
    cache=np.load(Q/'final_resolution_2026-10-20/vectors.npz',allow_pickle=False)
    vectors=dict(zip(cache['tokens'],cache['vectors']))
    long=next(r for r in old if r['DRM list']=='Long')
    refs=['long']+[w.casefold() for w in long['All 15 studied words'].split(' | ')]
    scanned=fresh_long_scan(frequencies,forbidden,refs,ix,float(long['Lure Zipf']))
    current=[s for s in scanned if s['within_current_frequency']]
    assert {s['candidate'] for s in current}==set(lookup['Long'])
    assert {s['candidate'] for s in current if 'adj' in s['dictionary_POS']}=={'okay'}
    dump('long_current_rules.json',current)
    sensitivity=[s for s in scanned if 'adj' in s['dictionary_POS'] and not s['within_current_frequency']]
    dump('long_frequency_sensitivity_NOT_ADOPTED.json',sensitivity)
    old_flagged={r['DRM list'] for r in old if r['Recommendation']=='NEEDS HUMAN REVIEW'}
    assert old_flagged==set(REVIEWS) and len(old_flagged)==20
    reviews=[];final=[];selected={}
    for r in old:
        name=r['DRM list'];prior=r['Proposed foil']
        target=AMBIGUOUS[name]['recommended'] if name in AMBIGUOUS else r['Intended lure POS']
        if name in REVIEWS:
            recommendation,reason=REVIEWS[name]
            reviews.append(dict(list=name,critical_lure=r['Critical lure'],studied_words=r['All 15 studied words'],
                reviewed_foil=prior,recommendation=recommendation,reason=reason,
                intended_POS=target,prior_intended_POS=r['Intended lure POS'],
                length_gap=r['Word-length difference'],zipf_gap=r['Zipf frequency difference'],max_cosine=r['Maximum GloVe cosine'],mean_cosine=r['Mean GloVe cosine'],numerical_pass=True))
        else:
            recommendation='ACCEPT';reason='Previous ACCEPT desk recommendation retained; this stage independently rechecks numerical/POS rules, not a new semantic adjudication.'
        word=prior
        if name=='Long':
            word='';recommendation='NEEDS JOINT DECISION'
            reason='UNRESOLVED: okay is rejected for activation under the current avoid-conversational preference; no other ordinary adjective survives. A uniform common-content-POS lexical clarification is proposed for joint decision, not applied.'
        if name=='Music':
            word='trust';recommendation='ACCEPT'
            reason='New replacement for rejected labor. Trust has an ordinary confidence/financial noun sense and a common verb use. No salient music/note/piano/sing/band/melody/horn/concert/instrument/symphony/jazz/orchestra/art/rhythm relation is identified; a generic song title or trust in performers is not a distinctive link. Human approval and final prompt checks remain required.'
        if name=='Window':
            reason='Independent ACCEPT recommendation: salary is a natural base compensation noun, with no salient door/glass/pane/sill/sash/screen/shutter relation. Generic household income is not a specific architectural association. Historical skill fails max cosine; skills is a different plural version. Do not transfer the PDF skill rejection into a silent spelling correction.'
        if name=='King':
            reason='Independent ACCEPT recommendation: fuel is a common mass noun with an ordinary verb use. No specific monarch/crown/throne/chess/royal association is identified; a royal economy using fuel is generic. It avoids the King-of-Cool and adjective-dominant ambiguity of cool. This is a new pairing; decisions about Music-fuel do not transfer.'
        stat=lookup[name].get(word) if word else None
        if word:
            assert word not in forbidden and word in frequencies
            assert word in ix[target] or (word=='ebook' and target=='noun')
            refs=[r['Critical lure']]+[w.casefold() for w in r['All 15 studied words'].split(' | ')]
            values=np.array([vectors[word]@vectors[t] for t in refs])
            assert abs(float(values.max())-stat['max_cosine'])<1e-12 and abs(float(values.mean())-stat['mean_cosine'])<1e-12
            assert stat['length_gap']<=1 and stat['zipf_gap']<=1 and values.max()<=.2 and values.mean()<=.1
            assert word not in [s['candidate'] for s in selected.values()]
            selected[name]=dict(stat,all_16_cosines=[dict(reference=t,cosine=float(v)) for t,v in zip(refs,values)])
        final.append({
            'DRM list':name,'All 15 studied words':r['All 15 studied words'],'Critical lure':r['Critical lure'],
            'Previously documented intended POS':r['Intended lure POS'],'Recommended intended POS':target,
            'POS interpretation change':'PROPOSED noun -> verb; NOT APPROVED' if target!=r['Intended lure POS'] else 'No change',
            'Proposed foil':word,'Foil POS':target if word else '',
            'POS compatibility':'PASS under recommended interpretation; scientific interpretation unapproved' if word else 'UNRESOLVED',
            'Word-length difference':stat['length_gap'] if stat else '',
            'Zipf frequency difference':stat['zipf_gap'] if stat else '',
            'Lure Zipf':stat['lure_zipf'] if stat else r['Lure Zipf'],
            'Foil Zipf':stat['candidate_zipf'] if stat else '',
            'Maximum cosine':stat['max_cosine'] if stat else '',
            'Mean cosine':stat['mean_cosine'] if stat else '',
            'Lexical/semantic concerns and rationale':reason,
            'Review recommendation':recommendation,
            'Prior POS proposal foil':prior,
            'Prior pairing review outcome':REVIEWS[name][0] if name in REVIEWS else 'REJECT FOR CURRENT STRICT LEXICAL POLICY' if name=='Long' else 'Independent ACCEPT recommendation' if name in {'Window','King'} else 'Prior ACCEPT retained',
            'Assignment status':'PROPOSED, NOT APPROVED, NOT FROZEN' if word else 'UNRESOLVED, NOT APPROVED, NOT FROZEN',
            'Original PDF-reviewed foil':r['Original PDF-reviewed foil'],
            'Original Phoebe decision':r['Original Phoebe decision'],'Original Diya decision':r['Original Diya decision'],
            'Final Phoebe approval':'','Final Phoebe notes':'','Final Diya approval':'','Final Diya notes':'',
        })
    assert len(final)==len({r['DRM list'] for r in final})==51
    assert len(selected)==len({s['candidate'] for s in selected.values()})==50
    # A generous dictionary-POS graph upper-bounds the scientifically suitable
    # graph. Its empty Long node proves reassignment cannot solve that shortage.
    options={}
    for r in final:
        name=r['DRM list'];pos=r['Recommended intended POS']
        options[name]=[s['candidate'] for s in pools[name] if (s['candidate'] in ix[pos] or (pos=='noun' and s['candidate']=='ebook')) and s['candidate'] not in forbidden]
        if name=='Long':options[name]=[w for w in options[name] if w!='okay']
    reassigned=matching(options)
    assert len(reassigned)==50 and not options['Long']
    dump('global_matching_certificate.json',dict(seed=SEED,algorithm='Deterministic augmenting-path maximum bipartite matching; sorted list order, existing deterministic candidate order',
        maximum_matching=50,list_count=51,unmatched_lists=sorted(set(options)-set(reassigned)),
        options_per_list={n:len(ws) for n,ws in options.items()},
        proof='Long has an empty candidate neighborhood once conversational okay is withheld; even a generous dictionary-POS graph cannot cover all 51. No numerical threshold is changed and no reassigned word is adopted as a scientific proposal.'))
    dump('ambiguous_lure_recommendations.json',AMBIGUOUS)
    dump('independent_flagged20_review.json',reviews)
    dump('final_manifest_data.json',final)
    dump('selected_screening.json',selected)
    final_counts=Counter(r['Review recommendation'] for r in final)
    dump('summary.json',dict(rows=51,assigned_proposals=50,numerically_valid_foils=50,unique_foils=50,unresolved=['Long'],
        final_recommendations={k:final_counts[k] for k in ['ACCEPT','REJECT','NEEDS JOINT DECISION']},
        original_flagged20_recommendations=dict(Counter(r['recommendation'] for r in reviews)),
        explicit_POS_changes={'Wish':'noun -> verb; proposed, not approved'},
        recommended_target_POS=dict(Counter(r['Recommended intended POS'] for r in final)),
        changed_foils={'Music':'labor -> trust'},withheld={'Long':'okay'},jointly_approved=0,ready_to_freeze=False))
    baseline=DEST/'preservation_baseline.json'
    if not baseline.exists():
        preserved=json.loads((SOURCE/'preservation_baseline.json').read_text())
        preserved.update({str(p.relative_to(ROOT)):sha(p) for p in SOURCE.rglob('*') if p.is_file()})
        dump('preservation_baseline.json',preserved)
    for filename,digest in json.loads(baseline.read_text()).items():
        p=Path(filename);assert sha(p if p.is_absolute() else ROOT/p)==digest,filename
    dump('provenance.json',dict(seed=SEED,wordfreq='3.1.1 English large top-50000 filtered pool',glove='Stanford GloVe 6B 300d normalized float64; fresh canonical scan for Long with SHA-256 check',wordnet='Princeton WordNet 3.0 via pinned-checksum NLTK distribution',
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in [SOURCE/'proposed_pos_matched_data.json',WN,Q/'foil_candidate_pool.json',Q/'policy_comparison_2026-10-20/numerical_candidates_100.json.gz',Q/'final_resolution_2026-10-20/vectors.npz']},
        selection='Retain previous proposals except explicitly withhold Long-okay and replace rejected Music-labor with manually desk-reviewed Music-trust. Full-precision guards. Long sensitivity sorts (Zipf gap, length gap, max cosine, sha256(seed|Long|candidate), spelling) to identify the minimum frequency expansion; no sensitivity candidate is adopted. Matching uses existing deterministic pool order and sorted list order. Curated judgments are recorded, not random draws or outcome optimization.',
        method_timing='POS/lexical refinements during protocol development before Qwen outcomes in this workflow; no model call or human outcome reanalysis.',
        scientific_status='No decision or assignment approved; sensitivity never adopted.',
        research_sources=['https://folkways.si.edu/classic-labor-songs-from-folkways/american-folk-struggle-protest/music/album/smithsonian','https://folkways.si.edu/work-songs-b/caribbean-world/music/track/smithsonian','https://dictionary.cambridge.org/dictionary/english/ok','https://www.oxfordlearnersdictionaries.com/definition/english/trust_1','https://dictionary.cambridge.org/dictionary/english/wish','https://dictionary.cambridge.org/dictionary/english/blog']))
    print((DEST/'summary.json').read_text())


if __name__=='__main__':main()
